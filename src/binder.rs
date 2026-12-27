// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Live binder integration: plain FFI to `libbinder_ndk` + raw
//! transactions, exactly as proven by `probes/binder_probe.c` (M1a).
//!
//! - Framework transaction codes are resolved once per process start by the adapted
//!   CodeFetcher resolver (`resolver/fps_resolve.c`, linked via build.rs);
//!   never hardcoded, never cached across starts.
//! - Remote-service gotcha (measured M1a): `AIBinder_associateClass` with a
//!   class carrying the *service* descriptor must precede
//!   `AIBinder_prepareTransaction`, else it fails with -38.
//! - Callback Binders (`ITaskFpsCallback`, `ITaskStackListener`) run on
//!   binder-pool threads: they only parse the minimal payload, push an
//!   `AppEvent` into the channel, and write the wake eventfd. They never
//!   draw, lock the surface, or transact.
//! - Each FPS registration owns a distinct callback with immutable task and
//!   generation metadata. Binder owns that metadata until the last callback
//!   reference is released, including any in-flight transactions.

use crate::provider::{Provider, Sample, Source, StreamId};
use std::cell::Cell;
use std::ffi::{c_void, CStr};
use std::sync::atomic::Ordering;
use std::sync::mpsc::Sender;
use std::sync::OnceLock;
use std::time::Instant;

// M6d builds the listener in isolation. M6i owns loading and selection.
#[cfg_attr(not(test), allow(dead_code))]
pub mod surface_flinger;

pub const IDX_WIN_REGISTER: usize = 0;
pub const IDX_WIN_UNREGISTER: usize = 1;
pub const IDX_ATM_REGISTER: usize = 2;
pub const IDX_ATM_UNREGISTER: usize = 3;
pub const IDX_ATM_GET_FOCUSED: usize = 4;
pub const IDX_CB_FPS: usize = 5;
pub const IDX_CB_FOCUS_CHANGED: usize = 6;
pub const IDX_CB_MOVED_TO_FRONT: usize = 7;

const STATUS_OK: i32 = 0;
const EX_SECURITY: i32 = -1;
const EX_ILLEGAL_ARGUMENT: i32 = -3;

#[derive(Debug, Clone, Copy, PartialEq)]
pub enum AppEvent {
    Fps(Sample),
    Layer(crate::layer::Reading),
    FocusChanged {
        epoch: usize,
        task_id: i32,
        focused: bool,
    },
    /// onTaskMovedToFront: payload intentionally unparsed; main re-seeds.
    MovedToFront(usize),
    FocusDied(usize),
    ProviderDied(usize),
    FocusDump(crate::dumpsys::Focus),
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum TxOutcome {
    Ok,
    Security,
    IllegalArgument,
    BadReply,
    Failed(i32),
}

pub fn outcome_from_exception(ex: i32) -> TxOutcome {
    match ex {
        0 => TxOutcome::Ok,
        EX_SECURITY => TxOutcome::Security,
        EX_ILLEGAL_ARGUMENT => TxOutcome::IllegalArgument,
        other => TxOutcome::Failed(other),
    }
}

fn transport_error(status: i32) -> TxOutcome {
    if status == -libc::EPERM || status == -libc::EACCES {
        TxOutcome::Security
    } else {
        TxOutcome::Failed(status)
    }
}

// Publish the sender and protocol together, after all required setup succeeds.
// Overlay and terminal share this one callback stream for the process lifetime.
struct Callbacks {
    events: Sender<AppEvent>,
    codes: [i32; 8],
}
static CALLBACKS: OnceLock<Callbacks> = OnceLock::new();

fn code_at(idx: usize) -> u32 {
    CALLBACKS.get().map(|c| c.codes[idx].max(0) as u32).unwrap_or(0)
}

pub(crate) fn push_event(ev: AppEvent) {
    if let Some(cb) = CALLBACKS.get() {
        let _ = cb.events.send(ev);
    }
    crate::wake_main();
}

/// RootTaskInfo child-task parse (see docs/research/fps.md). The measured
/// reply begins with an object presence flag, bounds presence flag,
/// [bounds Rect: left, top, right, bottom] when present, child-task count,
/// then that many child task ids. E.g. launcher dump:
/// `[1, 1, 0,0,1224,2720, 1, 2, …]` → children [2] (root task is 1,
/// hence dumpsys `#1` vs binder child `2`).
/// Returns None on any structural inconsistency — no guessing fallbacks:
/// callers use dumpsys/FocusChanged instead of a fabricated id.
pub fn parse_child_tasks(ints: &[i32]) -> Option<Vec<i32>> {
    let mut idx = 0usize;
    let take = |ints: &[i32], idx: &mut usize| -> Option<i32> {
        let v = *ints.get(*idx)?;
        *idx += 1;
        Some(v)
    };
    if take(ints, &mut idx)? != 1 {
        return None; // RootTaskInfo parcelable presence flag
    }
    match take(ints, &mut idx)? {
        1 => {
            let left = take(ints, &mut idx)?;
            let top = take(ints, &mut idx)?;
            let right = take(ints, &mut idx)?;
            let bottom = take(ints, &mut idx)?;
            if right < left || bottom < top {
                return None;
            }
        }
        0 => {}
        _ => return None,
    }
    let count = take(ints, &mut idx)?;
    if !(0..=64).contains(&count) {
        return None;
    }
    let mut ids = Vec::with_capacity(count as usize);
    for _ in 0..count {
        let id = take(ints, &mut idx)?;
        if id <= 0 {
            return None;
        }
        if ids.contains(&id) {
            return None;
        }
        ids.push(id);
    }
    // The next array (childTaskNames) must correspond to childTaskIds.
    // This guards against parsing a shifted or truncated prefix as a task.
    if take(ints, &mut idx)? != count {
        return None;
    }
    Some(ids)
}

/// Which child task is focused? Single child: itself. Several children
/// (split-screen): only the dumpsys-resumed task id, and only when it is
/// actually among the children — never assume the first.
pub fn choose_focused_child(children: &[i32], resumed: Option<i32>) -> Option<i32> {
    match children.len() {
        0 => None,
        1 => Some(children[0]),
        _ => resumed.filter(|r| children.contains(r)),
    }
}

#[allow(non_camel_case_types)]
mod ffi {
    use super::c_void;
    #[allow(dead_code)]
    pub enum AIBinder {}
    #[allow(dead_code)]
    pub enum AIBinder_Class {}
    #[allow(dead_code)]
    pub enum AParcel {}
    #[allow(dead_code)]
    pub enum AStatus {}
    pub type OnCreate = unsafe extern "C" fn(*mut c_void) -> *mut c_void;
    pub type OnDestroy = unsafe extern "C" fn(*mut c_void);
    pub type OnTransact = unsafe extern "C" fn(*mut AIBinder, u32, *const AParcel, *mut AParcel) -> i32;
    extern "C" {
        pub fn AIBinder_DeathRecipient_new(died: unsafe extern "C" fn(*mut c_void)) -> *mut c_void;
        pub fn AIBinder_DeathRecipient_delete(recipient: *mut c_void);
        pub fn AIBinder_linkToDeath(
            binder: *mut AIBinder,
            recipient: *mut c_void,
            cookie: *mut c_void,
        ) -> i32;
        pub fn AIBinder_associateClass(binder: *mut AIBinder, clazz: *const AIBinder_Class) -> bool;
        pub fn AIBinder_Class_define(
            descriptor: *const u8,
            on_create: Option<OnCreate>,
            on_destroy: Option<OnDestroy>,
            on_transact: Option<OnTransact>,
        ) -> *mut AIBinder_Class;
        pub fn AIBinder_new(clazz: *const AIBinder_Class, args: *mut c_void) -> *mut AIBinder;
        pub fn AIBinder_getUserData(binder: *mut AIBinder) -> *mut c_void;
        pub fn AIBinder_decStrong(binder: *mut AIBinder);
        pub fn AIBinder_prepareTransaction(binder: *mut AIBinder, in_: *mut *mut AParcel) -> i32;
        pub fn AIBinder_transact(
            binder: *mut AIBinder,
            code: u32,
            in_: *mut *mut AParcel,
            out: *mut *mut AParcel,
            flags: u32,
        ) -> i32;
        pub fn AParcel_delete(parcel: *mut AParcel);
        pub fn AParcel_writeInt32(parcel: *mut AParcel, value: i32) -> i32;
        pub fn AParcel_writeStrongBinder(parcel: *mut AParcel, binder: *mut AIBinder) -> i32;
        pub fn AParcel_readInt32(parcel: *const AParcel, value: *mut i32) -> i32;
        pub fn AParcel_readFloat(parcel: *const AParcel, value: *mut f32) -> i32;
        pub fn AParcel_readStatusHeader(parcel: *const AParcel, status: *mut *mut AStatus) -> i32;
        pub fn AStatus_getExceptionCode(status: *const AStatus) -> i32;
        pub fn AStatus_delete(status: *mut AStatus);
        pub fn AParcel_getDataPosition(parcel: *const AParcel) -> i32;
        pub fn fps_resolve_live_codes(jar: *const u8, codes: *mut i32, n_codes: i32) -> i32;
    }
}

unsafe extern "C" fn noop_create(_args: *mut c_void) -> *mut c_void {
    std::ptr::null_mut()
}

unsafe extern "C" fn noop_destroy(_user_data: *mut c_void) {}

unsafe extern "C" fn fps_create(args: *mut c_void) -> *mut c_void {
    args
}

unsafe extern "C" fn fps_destroy(user_data: *mut c_void) {
    if !user_data.is_null() {
        drop(Box::from_raw(user_data as *mut StreamId));
    }
}

unsafe extern "C" fn dummy_on_transact(
    _binder: *mut ffi::AIBinder,
    _code: u32,
    _in: *const ffi::AParcel,
    _out: *mut ffi::AParcel,
) -> i32 {
    STATUS_OK
}

fn remaining_bytes(size: i32, pos: i32) -> Option<i32> {
    // Every payload we read consists of aligned Binder words. Validate both
    // offsets before subtraction, even if their difference would look valid.
    if pos < 0 || size < pos || pos % 4 != 0 || size % 4 != 0 {
        return None;
    }
    Some(size - pos)
}

unsafe fn remaining(parcel: *const ffi::AParcel) -> Option<i32> {
    if parcel.is_null() {
        return None;
    }
    let data_size = live_helpers().ok()?.data_size;
    remaining_bytes(data_size(parcel), ffi::AParcel_getDataPosition(parcel))
}

unsafe fn reply_status(out: *const ffi::AParcel, void: bool) -> TxOutcome {
    if !remaining(out).is_some_and(|n| n >= 4 && n % 4 == 0) {
        return TxOutcome::BadReply;
    }
    let mut status = std::ptr::null_mut();
    let rc = ffi::AParcel_readStatusHeader(out, &mut status);
    if status.is_null() {
        return TxOutcome::BadReply;
    }
    let result = if rc == STATUS_OK {
        outcome_from_exception(ffi::AStatus_getExceptionCode(status))
    } else {
        TxOutcome::BadReply
    };
    ffi::AStatus_delete(status);
    if void && result == TxOutcome::Ok && remaining(out) != Some(0) {
        TxOutcome::BadReply
    } else {
        result
    }
}

unsafe fn read_child_tasks(out: *const ffi::AParcel) -> Option<Vec<i32>> {
    // At most 64 IDs plus the two markers, Rect and two array counts.
    let nints = ((remaining(out)? / 4) as usize).min(72);
    let mut vals = Vec::with_capacity(nints);
    for _ in 0..nints {
        let mut v = 0;
        if ffi::AParcel_readInt32(out, &mut v) != STATUS_OK {
            return None;
        }
        vals.push(v);
        // Never interpret subsequent UTF-16 text, binders or other
        // TaskInfo fields as integers. Stop at childTaskNames.length.
        let count_at = match vals.get(1) {
            None => continue,
            Some(0) => 2,
            Some(1) => 6,
            _ => return None,
        };
        if let Some(&n) = vals.get(count_at) {
            if !(0..=64).contains(&n) || vals.len() == count_at + n as usize + 2 {
                break;
            }
        }
    }
    parse_child_tasks(&vals)
}

unsafe extern "C" fn fps_on_transact(
    binder: *mut ffi::AIBinder,
    code: u32,
    in_: *const ffi::AParcel,
    _out: *mut ffi::AParcel,
) -> i32 {
    receive_fps(binder, code, in_, code_at(IDX_CB_FPS))
}

unsafe fn receive_fps(
    binder: *mut ffi::AIBinder,
    code: u32,
    in_: *const ffi::AParcel,
    expected: u32,
) -> i32 {
    // Binder thread: parse minimal payload, push event, wake main. No
    // allocation-heavy work, no panicking calls, no surface access.
    if code != 0 && code == expected && remaining(in_) == Some(4) && !binder.is_null() {
        let at = Instant::now();
        let id = ffi::AIBinder_getUserData(binder) as *const StreamId;
        if id.is_null() {
            return STATUS_OK;
        }
        let mut f: f32 = 0.0;
        if ffi::AParcel_readFloat(in_, &mut f) == STATUS_OK && f.is_finite() && f > 0.0 {
            push_event(AppEvent::Fps(Sample { id: *id, fps: f, at }));
        }
    }
    STATUS_OK
}

// Epochs are opaque integer cookies, never dereferenced or freed. Late
// death and focus notifications cannot affect a replacement connection.
unsafe extern "C" fn focus_died(cookie: *mut c_void) {
    push_event(AppEvent::FocusDied(cookie as usize));
}

unsafe extern "C" fn provider_died(cookie: *mut c_void) {
    push_event(AppEvent::ProviderDied(cookie as usize));
}

unsafe extern "C" fn stack_on_transact(
    binder: *mut ffi::AIBinder,
    code: u32,
    in_: *const ffi::AParcel,
    _out: *mut ffi::AParcel,
) -> i32 {
    if binder.is_null() || code == 0 {
        return STATUS_OK;
    }
    let epoch = ffi::AIBinder_getUserData(binder) as usize;
    if code == code_at(IDX_CB_FOCUS_CHANGED) && remaining(in_) == Some(8) {
        let (mut task_id, mut flag) = (0, 0);
        if ffi::AParcel_readInt32(in_, &mut task_id) == STATUS_OK
            && task_id > 0
            && ffi::AParcel_readInt32(in_, &mut flag) == STATUS_OK
            && matches!(flag, 0 | 1)
        {
            push_event(AppEvent::FocusChanged { epoch, task_id, focused: flag == 1 });
        }
    } else if code == code_at(IDX_CB_MOVED_TO_FRONT) && remaining(in_).is_some_and(|n| n >= 8 && n % 4 == 0) {
        let mut present = 0;
        if ffi::AParcel_readInt32(in_, &mut present) == STATUS_OK && present == 1 {
            push_event(AppEvent::MovedToFront(epoch));
        }
    }
    STATUS_OK
}

fn resolve_codes() -> [i32; 8] {
    // The live resolver publishes only complete, verified groups. The query
    // stands alone. A failed archive scan clears every code.
    let mut codes = [0; 8];
    let rc = unsafe {
        ffi::fps_resolve_live_codes(c"/system/framework/framework.jar".as_ptr().cast(), codes.as_mut_ptr(), 8)
    };
    if rc != 0 {
        diagnostic!("[binder] resolver rc={rc} codes={codes:?}");
    }
    // Test hooks can remove capabilities but never supply a transaction number.
    if std::env::var_os("FPS_OVERLAY_FORCE_NO_STACK").is_some() {
        for i in [IDX_ATM_REGISTER, IDX_ATM_UNREGISTER, IDX_CB_FOCUS_CHANGED, IDX_CB_MOVED_TO_FRONT] {
            codes[i] = 0;
        }
    }
    if std::env::var_os("FPS_OVERLAY_FORCE_NO_FPS").is_some() {
        for i in [IDX_WIN_REGISTER, IDX_WIN_UNREGISTER, IDX_CB_FPS] {
            codes[i] = 0;
        }
    }
    codes
}

// libbinder_ndk is already loaded for the API 30 imports. Resolve newer
// public APIs and platform helpers only when their callers need them.
fn symbol(name: &std::ffi::CStr) -> Option<*mut c_void> {
    let p = unsafe { libc::dlsym(libc::RTLD_DEFAULT, name.as_ptr()) };
    (!p.is_null()).then_some(p)
}

static POOL_STARTS: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);
pub fn pool_starts() -> usize {
    POOL_STARTS.load(Ordering::Relaxed)
}

static POOL: OnceLock<Result<(), &'static str>> = OnceLock::new();

pub fn ensure_pool() -> Result<(), &'static str> {
    *POOL.get_or_init(|| unsafe {
        let configure: unsafe extern "C" fn(u32) -> bool = std::mem::transmute(
            symbol(c"ABinderProcess_setThreadPoolMaxThreadCount")
                .ok_or("missing Binder pool configuration")?,
        );
        let start: unsafe extern "C" fn() = std::mem::transmute(
            symbol(c"ABinderProcess_startThreadPool").ok_or("missing Binder pool startup")?,
        );
        if !configure(2) {
            return Err("Binder pool configuration failed");
        }
        start();
        POOL_STARTS.fetch_add(1, Ordering::Relaxed);
        if let Some(p) = symbol(c"ABinderProcess_isThreadPoolStarted") {
            let started: unsafe extern "C" fn() -> bool = std::mem::transmute(p);
            if !started() {
                return Err("Binder pool did not start");
            }
        }
        Ok(())
    })
}

type CheckService = unsafe extern "C" fn(*const libc::c_char) -> *mut ffi::AIBinder;
type ParcelSize = unsafe extern "C" fn(*const ffi::AParcel) -> i32;

#[derive(Clone, Copy)]
struct LiveHelpers {
    data_size: ParcelSize,
    lookup: CheckService,
}

// The resolver must return the named libbinder_ndk functions with process lifetime.
unsafe fn resolve_live_helpers(
    symbol: impl Fn(&std::ffi::CStr) -> Option<*mut c_void>,
) -> Result<LiveHelpers, &'static str> {
    let data_size = symbol(c"AParcel_getDataSize").ok_or("missing Binder parcel size helper")?;
    let lookup = symbol(c"AServiceManager_checkService").ok_or("missing Binder service lookup")?;
    Ok(LiveHelpers {
        data_size: std::mem::transmute::<*mut c_void, ParcelSize>(data_size),
        lookup: std::mem::transmute::<*mut c_void, CheckService>(lookup),
    })
}

fn live_helpers() -> Result<LiveHelpers, &'static str> {
    // Resolve before publishing callbacks so pool threads never enter dlsym.
    // Graphics can still use ensure_pool() without an API 31 parcel reader.
    static HELPERS: OnceLock<Result<LiveHelpers, &'static str>> = OnceLock::new();
    *HELPERS.get_or_init(|| unsafe { resolve_live_helpers(symbol) })
}

// A process owns the class definitions. Each connection owns one remote
// reference and one death recipient. No connection is required for dumpsys.
struct Binding {
    lookup: CheckService,
    class: *mut ffi::AIBinder_Class,
    name: &'static CStr,
    died: unsafe extern "C" fn(*mut c_void),
}

impl Binding {
    fn new(
        lookup: CheckService,
        name: &'static CStr,
        descriptor: &CStr,
        died: unsafe extern "C" fn(*mut c_void),
    ) -> Option<Self> {
        let class = unsafe {
            ffi::AIBinder_Class_define(
                descriptor.as_ptr().cast(),
                Some(noop_create),
                Some(noop_destroy),
                Some(dummy_on_transact),
            )
        };
        (!class.is_null()).then_some(Self { lookup, class, name, died })
    }

    fn attach(&self, epoch: usize) -> Option<Endpoint> {
        unsafe {
            let svc = (self.lookup)(self.name.as_ptr());
            if svc.is_null() {
                return None;
            }
            let remote = StrongBinder(svc);
            if !ffi::AIBinder_associateClass(svc, self.class) {
                return None;
            }
            let death = ffi::AIBinder_DeathRecipient_new(self.died);
            if death.is_null() {
                return None;
            }
            let endpoint = Endpoint { remote, death };
            if ffi::AIBinder_linkToDeath(svc, death, epoch as *mut c_void) != STATUS_OK {
                return None;
            }
            Some(endpoint)
        }
    }
}

struct StrongBinder(*mut ffi::AIBinder);

impl Drop for StrongBinder {
    fn drop(&mut self) {
        // Remote/in-flight references keep a callback and its userdata alive.
        unsafe { ffi::AIBinder_decStrong(self.0) };
    }
}

struct Endpoint {
    remote: StrongBinder,
    death: *mut c_void,
}

impl Drop for Endpoint {
    fn drop(&mut self) {
        // Deleting the recipient unlinks it before the remote reference drops.
        unsafe { ffi::AIBinder_DeathRecipient_delete(self.death) };
    }
}

struct Reply(*mut ffi::AParcel);

impl Drop for Reply {
    fn drop(&mut self) {
        unsafe { ffi::AParcel_delete(self.0) };
    }
}

impl Endpoint {
    fn transact(
        &self,
        code_idx: usize,
        task_id: Option<i32>,
        callback: Option<&StrongBinder>,
    ) -> Result<Reply, TxOutcome> {
        let code = code_at(code_idx);
        if code == 0 {
            return Err(TxOutcome::Failed(-libc::ENOSYS));
        }
        unsafe {
            let mut input = std::ptr::null_mut();
            let st = ffi::AIBinder_prepareTransaction(self.remote.0, &mut input);
            if st != STATUS_OK || input.is_null() {
                return Err(transport_error(st));
            }
            if let Some(tid) = task_id {
                let st = ffi::AParcel_writeInt32(input, tid);
                if st != STATUS_OK {
                    ffi::AParcel_delete(input);
                    return Err(TxOutcome::Failed(st));
                }
            }
            if let Some(cb) = callback {
                let st = ffi::AParcel_writeStrongBinder(input, cb.0);
                if st != STATUS_OK {
                    ffi::AParcel_delete(input);
                    return Err(TxOutcome::Failed(st));
                }
            }
            // AIBinder_transact consumes input, even on transport error.
            let mut out = std::ptr::null_mut();
            let st = ffi::AIBinder_transact(self.remote.0, code, &mut input, &mut out, 0);
            if st != STATUS_OK {
                if !out.is_null() {
                    ffi::AParcel_delete(out);
                }
                return Err(transport_error(st));
            }
            if out.is_null() {
                return Err(TxOutcome::BadReply);
            }
            let reply = Reply(out);
            // The callback registration and removal methods all return void.
            match reply_status(out, callback.is_some()) {
                TxOutcome::Ok => Ok(reply),
                failure => Err(failure),
            }
        }
    }

    fn callback(&self, code_idx: usize, task_id: Option<i32>, binder: &StrongBinder) -> TxOutcome {
        match self.transact(code_idx, task_id, Some(binder)) {
            Ok(_) => TxOutcome::Ok,
            Err(failure) => failure,
        }
    }
}

#[derive(Default)]
pub struct FocusClient {
    binding: Option<Binding>,
    stack_class: *mut ffi::AIBinder_Class,
    endpoint: Option<Endpoint>,
    listener: Option<StrongBinder>,
    seed_denied: Cell<bool>,
    dump_worker: Option<std::thread::JoinHandle<()>>,
}

pub struct WindowManager {
    binding: Result<Binding, &'static str>,
    fps_class: *mut ffi::AIBinder_Class,
    endpoint: Option<Endpoint>,
    callback: Option<StrongBinder>,
}

/// API 30 has no checked parcel-size helper. Only use the asynchronous
/// activity snapshot, even on a vendor build with backported Binder symbols.
pub fn snapshot_focus(tx: Sender<AppEvent>) -> Result<FocusClient, &'static str> {
    CALLBACKS.set(Callbacks { events: tx, codes: [0; 8] }).map_err(|_| "callbacks already initialized")?;
    Ok(FocusClient::default())
}

pub fn init(tx: Sender<AppEvent>) -> Result<(FocusClient, WindowManager), &'static str> {
    static CODES: OnceLock<[i32; 8]> = OnceLock::new();
    let mut codes = *CODES.get_or_init(resolve_codes);
    let lookup = if codes == [0; 8] {
        Err("missing or unverified task FPS protocol")
    } else {
        live_helpers().and_then(|helpers| ensure_pool().map(|()| helpers.lookup))
    };
    if lookup.is_err() {
        codes = [0; 8];
    }
    CALLBACKS.set(Callbacks { events: tx, codes }).map_err(|_| "callbacks already initialized")?;
    Ok(clients(lookup, codes))
}

fn clients(lookup: Result<CheckService, &'static str>, codes: [i32; 8]) -> (FocusClient, WindowManager) {
    let mut focus = FocusClient::default();
    if let Ok(lookup) = lookup {
        if codes[IDX_ATM_REGISTER] != 0 || codes[IDX_ATM_GET_FOCUSED] != 0 {
            focus.binding = Binding::new(lookup, c"activity_task", c"android.app.IActivityTaskManager", focus_died);
        }
        if focus.binding.is_some() && codes[IDX_ATM_REGISTER] != 0 {
            focus.stack_class = unsafe {
                ffi::AIBinder_Class_define(
                    c"android.app.ITaskStackListener".as_ptr().cast(),
                    Some(fps_create),
                    Some(noop_destroy),
                    Some(stack_on_transact),
                )
            };
        }
    }
    let mut fps_class = std::ptr::null_mut();
    let binding = lookup.and_then(|lookup| {
        if codes[IDX_WIN_REGISTER] == 0 {
            return Err("missing or unverified task FPS protocol");
        }
        let service = Binding::new(lookup, c"window", c"android.view.IWindowManager", provider_died)
            .ok_or("Binder class allocation failed")?;
        fps_class = unsafe {
            ffi::AIBinder_Class_define(
                c"android.window.ITaskFpsCallback".as_ptr().cast(),
                Some(fps_create),
                Some(fps_destroy),
                Some(fps_on_transact),
            )
        };
        if fps_class.is_null() {
            return Err("Binder class allocation failed");
        }
        Ok(service)
    });
    (focus, WindowManager { binding, fps_class, endpoint: None, callback: None })
}

impl crate::live::FocusTransport for FocusClient {
    fn request_dump(&mut self) -> Option<crate::dumpsys::Focus> {
        // Live requests another dump only after receiving the previous result.
        if let Some(done) = self.dump_worker.take() {
            let _ = done.join();
        }
        match std::thread::Builder::new().name("focus-dump".into()).spawn(|| {
            push_event(AppEvent::FocusDump(crate::dumpsys::run_dumpsys_tasks()));
        }) {
            Ok(worker) => {
                self.dump_worker = Some(worker);
                None
            }
            Err(_) => Some(crate::dumpsys::Focus::default()),
        }
    }

    fn connect(&mut self, epoch: usize) -> bool {
        self.disconnect();
        self.endpoint = self.binding.as_ref().and_then(|binding| binding.attach(epoch));
        if self.endpoint.is_some() && !self.stack_class.is_null() {
            let binder = unsafe { ffi::AIBinder_new(self.stack_class, epoch as *mut c_void) };
            if !binder.is_null() {
                self.listener = Some(StrongBinder(binder));
            }
        }
        // A configured but temporarily absent service must be retried. With
        // no usable Binder protocol we intentionally stay on snapshots.
        self.binding.is_none() || self.endpoint.is_some()
    }

    fn disconnect(&mut self) {
        self.listener = None;
        self.endpoint = None;
    }

    fn register_stack(&self) -> TxOutcome {
        let (Some(endpoint), Some(listener)) = (&self.endpoint, &self.listener) else {
            return TxOutcome::Failed(-libc::ENOSYS);
        };
        let result = endpoint.callback(IDX_ATM_REGISTER, None, listener);
        if result == TxOutcome::BadReply {
            let _ = self.unregister_stack();
        }
        result
    }

    fn unregister_stack(&self) -> TxOutcome {
        let (Some(endpoint), Some(listener)) = (&self.endpoint, &self.listener) else {
            return TxOutcome::Failed(-libc::ENOSYS);
        };
        endpoint.callback(IDX_ATM_UNREGISTER, None, listener)
    }

    fn can_query_focus(&self) -> bool {
        self.endpoint.is_some() && code_at(IDX_ATM_GET_FOCUSED) != 0 && !self.seed_denied.get()
    }

    fn focused_children(&self) -> Option<Vec<i32>> {
        if !self.can_query_focus() {
            return None;
        }
        if std::env::var_os("FPS_OVERLAY_FORCE_SEED_FAIL").is_some() {
            diagnostic!("[binder] focused_task forced failure (FPS_OVERLAY_FORCE_SEED_FAIL)");
            return None;
        }
        match self.endpoint.as_ref()?.transact(IDX_ATM_GET_FOCUSED, None, None) {
            Ok(reply) => unsafe { read_child_tasks(reply.0) },
            Err(TxOutcome::Security) => {
                self.seed_denied.set(true);
                None
            }
            Err(_) => None,
        }
    }
}

impl Drop for FocusClient {
    fn drop(&mut self) {
        crate::live::FocusTransport::disconnect(self);
        if let Some(worker) = self.dump_worker.take() {
            let _ = worker.join(); // Reap the bounded child before process exit.
        }
    }
}

impl Provider for WindowManager {
    fn availability(&self) -> Result<Source, &'static str> {
        self.binding.as_ref().map(|_| Source::WindowManager).map_err(|&reason| reason)
    }

    fn start(&mut self, epoch: usize) -> bool {
        if self.endpoint.is_none() {
            self.endpoint = self.binding.as_ref().ok().and_then(|binding| binding.attach(epoch));
        }
        self.endpoint.is_some()
    }

    fn set_target(&mut self, id: StreamId) -> TxOutcome {
        let Some(endpoint) = &self.endpoint else {
            return TxOutcome::Failed(-libc::ENOSYS);
        };
        if self.callback.is_some() {
            return TxOutcome::Failed(-libc::EBUSY);
        }
        if id.task_id <= 0 || id != StreamId::new(Source::WindowManager, id.task_id, id.generation) {
            return TxOutcome::IllegalArgument;
        }
        let data = Box::into_raw(Box::new(id));
        let binder = unsafe { ffi::AIBinder_new(self.fps_class, data.cast()) };
        if binder.is_null() {
            unsafe { drop(Box::from_raw(data)) };
            return TxOutcome::Failed(-libc::ENOMEM);
        }
        let callback = StrongBinder(binder);
        let result = endpoint.callback(IDX_WIN_REGISTER, Some(id.task_id), &callback);
        // A malformed success reply does not prove the server rolled back.
        // Retain this Binder for cleanup even though the stream stays inactive.
        if matches!(result, TxOutcome::Ok | TxOutcome::BadReply) {
            self.callback = Some(callback);
        }
        result
    }

    fn remove(&mut self) -> TxOutcome {
        let Some(callback) = &self.callback else { return TxOutcome::Ok };
        let Some(endpoint) = &self.endpoint else { return TxOutcome::Failed(-libc::ENOSYS) };
        let result = endpoint.callback(IDX_WIN_UNREGISTER, None, callback);
        if result == TxOutcome::Ok {
            self.callback = None;
        }
        result
    }

    fn stop(&mut self) {
        self.callback = None;
        self.endpoint = None;
    }
}

#[cfg(test)]
mod tests {
    use super::{choose_focused_child, outcome_from_exception, parse_child_tasks, TxOutcome};

    #[test]
    fn unavailable_binder_keeps_focus_fallback_and_disables_transactions() {
        use super::{clients, Provider, Source, StreamId};
        use crate::live::FocusTransport;
        for error in ["missing Binder parcel size helper", "Binder pool configuration failed"] {
            let (mut focus, mut wm) = clients(Err(error), [138, 139, 46, 47, 31, 1, 23, 11]);
            assert!(focus.connect(1));
            assert_eq!(focus.register_stack(), TxOutcome::Failed(-libc::ENOSYS));
            assert!(!focus.can_query_focus());
            assert_eq!(focus.focused_children(), None);
            assert_eq!(wm.availability(), Err(error));
            assert!(!wm.start(1));
            assert_eq!(wm.set_target(StreamId::new(Source::WindowManager, 42, 1)), TxOutcome::Failed(-libc::ENOSYS));
            assert_eq!(wm.remove(), TxOutcome::Ok);
            wm.stop();
            focus.disconnect();
            wm.stop();
        }
    }

    #[test]
    fn focus_and_window_attach_only_to_their_own_services() {
        use super::{clients, ffi, Provider, Source};
        use crate::live::FocusTransport;
        use std::ffi::CStr;
        use std::sync::atomic::{AtomicUsize, Ordering};

        static ATTEMPTS: AtomicUsize = AtomicUsize::new(0);
        unsafe extern "C" fn missing(name: *const libc::c_char) -> *mut ffi::AIBinder {
            let flag = match CStr::from_ptr(name).to_bytes() {
                b"activity_task" => 1,
                b"window" => 2,
                _ => 4,
            };
            ATTEMPTS.fetch_or(flag, Ordering::SeqCst);
            std::ptr::null_mut()
        }

        let (mut focus, mut wm) = clients(Ok(missing), [0, 0, 46, 47, 31, 0, 23, 11]);
        assert!(wm.availability().is_err());
        assert!(!wm.start(1));
        assert!(!focus.connect(1)); // Transient miss, retry alongside snapshots.
        assert_eq!(ATTEMPTS.swap(0, Ordering::SeqCst), 1);

        let (mut focus, mut wm) = clients(Ok(missing), [138, 139, 0, 0, 0, 1, 0, 0]);
        assert!(focus.connect(2));
        assert_eq!(wm.availability(), Ok(Source::WindowManager));
        assert!(!wm.start(2));
        assert_eq!(ATTEMPTS.load(Ordering::SeqCst), 2);
    }

    #[test]
    fn missing_live_helpers_disable_the_client() {
        // Inject omissions without changing the process-wide helper cache.
        for missing in [c"AParcel_getDataSize", c"AServiceManager_checkService"] {
            let resolved = unsafe {
                super::resolve_live_helpers(|name| {
                    if name == missing { None } else { super::symbol(name) }
                })
            };
            assert!(resolved.is_err(), "accepted missing {missing:?}");
        }
    }

    #[test]
    fn parcel_bounds_reject_impossible_or_misaligned_offsets() {
        use super::remaining_bytes;
        for (size, pos) in [(i32::MIN, 0), (4, -1), (0, 4), (3, 0), (5, 1), (8, 2)] {
            assert_eq!(remaining_bytes(size, pos), None);
        }
        assert_eq!(remaining_bytes(12, 12), Some(0));
        assert_eq!(remaining_bytes(12, 8), Some(4));
        assert_eq!(remaining_bytes(12, 4), Some(8));
    }

    #[test]
    fn bounded_status_and_truncated_focus_replies() {
        use super::ffi::*;
        extern "C" {
            fn AParcel_setDataPosition(p: *const AParcel, pos: i32) -> i32;
        }
        unsafe {
            // A local transaction supplies a real parcel even on API 30. Start
            // the fixture after its interface token, without contacting a service.
            let class = AIBinder_Class_define(
                c"fps.overlay.test.IParcel".as_ptr().cast(),
                Some(super::noop_create),
                Some(super::noop_destroy),
                Some(super::dummy_on_transact),
            );
            assert!(!class.is_null());
            let binder = AIBinder_new(class, std::ptr::null_mut());
            assert!(!binder.is_null());
            let mut p = std::ptr::null_mut();
            assert_eq!(AIBinder_prepareTransaction(binder, &mut p), 0);
            assert!(!p.is_null());
            let start = AParcel_getDataPosition(p);
            assert_eq!(super::reply_status(p, true), TxOutcome::BadReply);
            assert_eq!(AParcel_writeInt32(p, 0), 0);
            assert_eq!(AParcel_setDataPosition(p, start), 0);
            if super::live_helpers().is_err() {
                assert_eq!(super::reply_status(p, true), TxOutcome::BadReply);
                assert_eq!(super::read_child_tasks(p), None);
                assert_eq!(AParcel_getDataPosition(p), start);
            } else {
                assert_eq!(super::reply_status(p, true), TxOutcome::Ok);
                for word in [1, 0, 1, 42] {
                    assert_eq!(AParcel_writeInt32(p, word), 0);
                }
                // Extra data invalidates a void success. As a focus reply this
                // same parcel is truncated just before the name count.
                assert_eq!(AParcel_setDataPosition(p, start), 0);
                assert_eq!(super::reply_status(p, true), TxOutcome::BadReply);
                assert_eq!(AParcel_setDataPosition(p, start), 0);
                assert_eq!(super::reply_status(p, false), TxOutcome::Ok);
                assert_eq!(super::read_child_tasks(p), None);
                assert_eq!(AParcel_writeInt32(p, 1), 0);
                let end = AParcel_getDataPosition(p);
                assert_eq!(AParcel_writeInt32(p, 99), 0);
                assert_eq!(AParcel_setDataPosition(p, start), 0);
                assert_eq!(super::reply_status(p, false), TxOutcome::Ok);
                assert_eq!(super::read_child_tasks(p), Some(vec![42]));
                assert_eq!(AParcel_getDataPosition(p), end);
            }
            AParcel_delete(p);
            AIBinder_decStrong(binder);
        }
    }

    #[test]
    fn fps_callback_owns_immutable_userdata_until_last_reference() {
        use super::{ffi, fps_create, fps_destroy, fps_on_transact, Source, StreamId, StrongBinder};
        use std::sync::atomic::{AtomicUsize, Ordering};
        static DESTROYED: AtomicUsize = AtomicUsize::new(0);
        unsafe extern "C" fn destroy(data: *mut std::ffi::c_void) {
            fps_destroy(data);
            DESTROYED.fetch_add(1, Ordering::SeqCst);
        }
        let class = unsafe {
            ffi::AIBinder_Class_define(
                c"fps.overlay.test.IFpsCallback".as_ptr().cast(),
                Some(fps_create),
                Some(destroy),
                Some(fps_on_transact),
            )
        };
        assert!(!class.is_null());
        let mut callbacks = Vec::new();
        for generation in 1..=2 {
            let source = StreamId::new(Source::WindowManager, 42, generation);
            let data = Box::into_raw(Box::new(source));
            let binder = unsafe { ffi::AIBinder_new(class, data.cast()) };
            assert!(!binder.is_null());
            callbacks.push(StrongBinder(binder));
        }
        assert_ne!(callbacks[0].0, callbacks[1].0);
        for (index, binder) in callbacks.iter().enumerate() {
            let data = unsafe { ffi::AIBinder_getUserData(binder.0) as *const StreamId };
            let id = StreamId::new(Source::WindowManager, 42, index as u64 + 1);
            assert_eq!(unsafe { *data }, id);
        }
        assert_eq!(DESTROYED.load(Ordering::SeqCst), 0);
        callbacks.pop();
        assert_eq!(DESTROYED.load(Ordering::SeqCst), 1);
        drop(callbacks);
        assert_eq!(DESTROYED.load(Ordering::SeqCst), 2);
    }

    #[test]
    fn parse_child_tasks_structured() {
        // On-device launcher dump shape: presence, bounds flag, Rect
        // (0,0,1224,2720), child count 1, child id 2, then string data.
        let dump = [1, 1, 0, 0, 1224, 2720, 1, 2, 1, 75, 7274595, 3014765];
        assert_eq!(parse_child_tasks(&dump), Some(vec![2]));
        // Settings shape: single child == root id.
        let dump = [1, 1, 0, 0, 1224, 2720, 1, 15217, 1, 73, 7274595];
        assert_eq!(parse_child_tasks(&dump), Some(vec![15217]));
        // No bounds rect: flag 0, count follows immediately.
        assert_eq!(parse_child_tasks(&[1, 0, 2, 100, 200, 2]), Some(vec![100, 200]));
        // Zero children is structured-empty, not a guess.
        assert_eq!(parse_child_tasks(&[1, 1, 0, 0, 1224, 2720, 0, 0]), Some(vec![]));
    }

    #[test]
    fn parse_child_tasks_rejects_structural_garbage() {
        assert_eq!(parse_child_tasks(&[1, 0, 2, 42, 42, 2]), None);
        assert_eq!(parse_child_tasks(&[1, 0, 1, 42]), None);
        assert_eq!(parse_child_tasks(&[1, 0, 1, 42, 2]), None);
        assert_eq!(parse_child_tasks(&[1, 1, 100, 100, 10, 10, 1, 42, 1]), None);
        assert_eq!(parse_child_tasks(&[]), None);
        assert_eq!(parse_child_tasks(&[0, 1, 0, 0, 1224, 2720, 1, 2]), None); // presence != 1
        assert_eq!(parse_child_tasks(&[1, 7, 0, 0, 1224, 2720, 1, 2]), None); // bad bounds flag
        assert_eq!(parse_child_tasks(&[1, 1, 0, 0, 1224]), None); // truncated rect
        assert_eq!(parse_child_tasks(&[1, 1, 0, 0, 1224, 2720, 3, 100]), None); // truncated ids
        assert_eq!(parse_child_tasks(&[1, 1, 0, 0, 1224, 2720, 1, 0]), None); // id <= 0
        assert_eq!(parse_child_tasks(&[1, 1, 0, 0, 1224, 2720, -1]), None); // negative count
        assert_eq!(parse_child_tasks(&[1, 1, 0, 0, 1224, 2720, 999, 2]), None); // absurd count
    }

    #[test]
    fn focused_child_selection() {
        assert_eq!(choose_focused_child(&[42], None), Some(42));
        assert_eq!(choose_focused_child(&[], Some(42)), None);
        // Split-screen: only the verified resumed child wins.
        assert_eq!(choose_focused_child(&[10, 20, 30], Some(20)), Some(20));
        assert_eq!(choose_focused_child(&[10, 20, 30], Some(99)), None);
        assert_eq!(choose_focused_child(&[10, 20, 30], None), None);
    }

    #[test]
    fn exception_outcome_mapping() {
        assert_eq!(outcome_from_exception(0), TxOutcome::Ok);
        assert_eq!(outcome_from_exception(-1), TxOutcome::Security);
        assert_eq!(outcome_from_exception(-3), TxOutcome::IllegalArgument);
        assert_eq!(outcome_from_exception(-5), TxOutcome::Failed(-5));
        assert_eq!(super::transport_error(-libc::EPERM), TxOutcome::Security);
        assert_eq!(super::transport_error(-libc::EACCES), TxOutcome::Security);
    }
}
