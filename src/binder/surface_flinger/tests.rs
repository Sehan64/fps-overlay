// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

use super::*;
use crate::provider::{Stream, RETRY};
use std::sync::mpsc::{self, Receiver};
use std::time::Duration;

const SCENARIO: &str = "FPS_M6J_LISTENER_CASE";
const SUPERVISED: &str = "binder::surface_flinger::tests::supervised_fixture";
static REAL: OnceLock<Table> = OnceLock::new();

fn phase(name: &str) {
    let dir = std::env::var_os("FPS_M6D_DIR").unwrap();
    std::fs::write(
        std::path::Path::new(&dir).join("phase"),
        format!("{} {name}", std::process::id()),
    )
    .unwrap();
    if std::env::var(SCENARIO).unwrap() == name {
        std::thread::sleep(Duration::from_secs(30));
    }
}

unsafe extern "C" fn delayed_add(handle: *mut c_void, task: i32) -> i32 {
    let result = REAL.get().unwrap().add.unwrap()(handle, task);
    phase("add"); // Service accepted the registration but has not replied.
    result
}

unsafe extern "C" fn delayed_remove(handle: *mut c_void) -> i32 {
    phase("remove");
    REAL.get().unwrap().remove.unwrap()(handle)
}

fn child_trial(case: &str) {
    let request = worker::Request::receive().unwrap();
    let mut f = unsafe { Fixture::open() };
    let report = f.report;
    REAL.set(f.table).ok().unwrap();
    f.table.add = Some(delayed_add);
    f.table.remove = Some(delayed_remove);
    match case {
        "denied" => unsafe { (f.fail_add)(-libc::EPERM) },
        "ambiguous" => unsafe { (f.fail_add)(-libc::EIO) },
        "cleanup" => unsafe { (f.fail_remove)(-libc::EACCES) },
        _ => {}
    }
    let api = SurfaceFlinger::with_watch(&f.sdk, f.table, |epoch| {
        phase("lookup");
        Some(epoch)
    })
    .unwrap();
    request
        .serve(api, f.events, || match case {
            "killed" => unsafe {
                libc::raise(libc::SIGKILL);
            },
            "death" => unsafe {
                provider_died(1usize as *mut c_void);
            },
            "idle" => (),
            _ => assert_eq!(unsafe { report(0, 59.5) }, 0),
        })
        .unwrap();
    unsafe {
        assert_eq!((f.adds)(), 1);
        assert_eq!((f.task)(0), 42);
        assert_eq!((f.removes)(), i32::from(case != "denied"));
        if case != "denied" {
            assert_ne!((f.added)(0), 0);
            assert_eq!((f.added)(0), (f.removed)(0));
        }
        (f.reset)();
    }
    if case == "late-crash" {
        unsafe {
            libc::raise(libc::SIGKILL);
        }
    }
}

#[test]
#[ignore = "use tests/m6j_listener.py: checked local fixture, no platform service"]
fn supervised_fixture() {
    use worker::Failure::*;
    if let Ok(case) = std::env::var(SCENARIO) {
        child_trial(&case);
        return;
    }
    let dir = std::env::var_os("FPS_M6D_DIR").unwrap();
    let marker = std::path::Path::new(&dir).join("phase");
    let mut supervisor = worker::Supervisor::default();
    let mut generation = 0;
    let mut trial = |case, expected| {
        generation += 1;
        let id = StreamId::new(Source::SurfaceFlinger, 42, generation);
        let budget = if expected == Err(Timeout) { 750 } else { 3000 };
        let start = Instant::now();
        let outcome = supervisor.trial(id, start + Duration::from_millis(budget), |command| {
            command
                .env(SCENARIO, case)
                .args(["--ignored", "--exact", SUPERVISED, "--nocapture"]);
        });
        assert_eq!(outcome, expected, "case={case}");
        assert!(start.elapsed() < Duration::from_millis(budget + 1000));
        let phase = std::fs::read_to_string(&marker).unwrap();
        std::fs::remove_file(&marker).unwrap();
        let (pid, reached) = phase.split_once(' ').unwrap();
        if outcome == Err(Timeout) {
            assert_eq!(reached, case);
        }
        let pid = pid.parse::<i32>().unwrap();
        assert_eq!(
            unsafe { libc::waitpid(pid, std::ptr::null_mut(), libc::WNOHANG) },
            -1
        );
        assert_eq!(
            std::io::Error::last_os_error().raw_os_error(),
            Some(libc::ECHILD)
        );
        assert_eq!(pool_starts(), 0);
        assert!(CALLBACKS.get().is_none());
    };
    for (case, error) in [
        ("lookup", Timeout),
        ("add", Timeout),
        ("remove", Timeout),
        ("killed", Worker),
        ("late-crash", Worker),
        ("death", Disconnected),
    ] {
        trial(case, Err(error));
        trial("ok", Ok(59.5));
    }
    trial("denied", Err(Denied));
    trial("cleanup", Err(Cleanup));
    trial("ambiguous", Err(Worker));
    trial("idle", Err(Idle));
    println!(
        "M6j supervised fixture API {}: PASS (16 workers, bounded wait, reaping, recovery)",
        std::env::var("FPS_M6D_API").unwrap()
    );
}

// Only the explicit offline runner supplies a checked, locally bound fixture.
struct Fixture {
    table: Table,
    reset: unsafe extern "C" fn(),
    release: unsafe extern "C" fn(),
    fail_add: unsafe extern "C" fn(i32),
    fail_remove: unsafe extern "C" fn(i32),
    adds: unsafe extern "C" fn() -> i32,
    removes: unsafe extern "C" fn() -> i32,
    task: unsafe extern "C" fn(i32) -> i32,
    added: unsafe extern "C" fn(i32) -> usize,
    removed: unsafe extern "C" fn(i32) -> usize,
    report: unsafe extern "C" fn(i32, f32) -> i32,
    events: Receiver<AppEvent>,
    sdk: String,
}

impl Fixture {
    unsafe fn open() -> Self {
        use std::os::unix::ffi::OsStrExt;
        let path = std::path::PathBuf::from(std::env::var_os("FPS_M6D_DIR").unwrap())
            .join("libfps_listener_fixture.so");
        assert!(path.is_absolute());
        let path = std::ffi::CString::new(path.as_os_str().as_bytes()).unwrap();
        let handle = libc::dlopen(path.as_ptr(), libc::RTLD_NOW | libc::RTLD_LOCAL);
        assert!(!handle.is_null(), "{:?}", CStr::from_ptr(libc::dlerror()));
        macro_rules! bind {
            ($name:literal) => {{
                let slot = libc::dlsym(handle, $name.as_ptr());
                assert!(!slot.is_null(), "missing {:?}", $name);
                std::mem::transmute(slot)
            }};
        }
        assert!(live_helpers().is_ok());
        let (tx, events) = mpsc::channel();
        assert!(CALLBACKS
            .set(Callbacks {
                events: tx,
                codes: [0; 8]
            })
            .is_ok());
        let query: unsafe extern "C" fn() -> *const Table = bind!(c"fps_listener_v1");
        Self {
            sdk: std::env::var("FPS_M6D_API").unwrap(),
            events,
            table: Table::validate(query()).unwrap(),
            release: bind!(c"m6d_release_all"),
            reset: bind!(c"m6d_reset"),
            fail_add: bind!(c"m6d_fail_add"),
            fail_remove: bind!(c"m6d_fail_remove"),
            adds: bind!(c"m6d_adds"),
            removes: bind!(c"m6d_removes"),
            task: bind!(c"m6d_task"),
            added: bind!(c"m6d_added"),
            removed: bind!(c"m6d_removed"),
            report: bind!(c"m6d_report"),
        }
    }

    fn stream(&self) -> Stream<SurfaceFlinger<usize>> {
        let mut stream =
            Stream::new(SurfaceFlinger::with_watch(&self.sdk, self.table, Some).unwrap());
        stream.start(Instant::now());
        stream
    }

    fn sample(&self, index: i32, fps: f32) -> Sample {
        assert_eq!(unsafe { (self.report)(index, fps) }, 0);
        let AppEvent::Fps(sample) = self.events.recv_timeout(Duration::from_secs(1)).unwrap()
        else {
            panic!("wrong event")
        };
        assert_eq!(sample.fps, fps);
        assert_eq!(sample.id.source, Source::SurfaceFlinger);
        sample
    }
}

#[test]
#[ignore = "use tests/m6d_listener.py: requires the isolated native fixture"]
fn native_fixture() {
    unsafe {
        let f = Fixture::open();
        let mut stream = f.stream();
        let now = Instant::now();
        stream.target(42, now);
        assert_eq!((f.task)(0), 42);
        assert_ne!((f.added)(0), 0);
        for fps in [0., -1., f32::NAN, f32::INFINITY] {
            assert_eq!((f.report)(0, fps), 0);
        }
        assert!(f.events.try_recv().is_err());
        let first = f.sample(0, 59.5);
        assert!(stream.sample(first, Instant::now()));
        assert_eq!(stream.state.fps(), Some(59.5));
        stream.target(42, now);
        (f.fail_remove)(-libc::EAGAIN);
        stream.target(7, now);
        assert!(stream.state.unavailable());
        assert_eq!((f.adds)(), 1);
        assert!(stream.tick(now + RETRY));
        stream.target(7, now + RETRY);
        assert_eq!((f.task)(1), 7);
        assert_eq!((f.added)(0), (f.removed)(0));
        assert_eq!((f.added)(0), (f.removed)(1));
        assert_ne!((f.added)(0), (f.added)(1));
        assert!(stream.sample(f.sample(1, 45.), Instant::now()));
        stream.target(42, now + RETRY);
        assert_eq!((f.task)(2), 42);
        assert_eq!((f.removed)(2), (f.added)(1));
        assert_ne!((f.added)(0), (f.added)(2));
        for i in 0..2 {
            assert!(!stream.sample(f.sample(i, 120.), Instant::now()));
        }
        assert_eq!(stream.state.stats().count(), 0);
        let current = f.sample(2, 60.);
        assert_ne!(current.id.generation, first.id.generation);
        assert!(stream.sample(current, Instant::now()));
        stream.shutdown();
        stream.shutdown();
        assert_eq!((f.removes)(), 4);
        assert_eq!((f.removed)(3), (f.added)(2));
        assert!(!stream.sample(f.sample(2, 88.), Instant::now()));
        (f.reset)();

        for (add_error, remove_error) in [(-libc::EPERM, 0), (0, -libc::EACCES)] {
            let mut s = f.stream();
            (f.fail_add)(add_error);
            (f.fail_remove)(remove_error);
            s.target(42, now);
            s.target(7, now);
            assert!(s.disabled() && s.state.unavailable());
            assert!(!s.tick(now + RETRY));
            assert!(!s.sample(f.sample(0, 75.), Instant::now()));
            assert_eq!((f.adds)(), 1);
            assert_eq!((f.removes)(), i32::from(remove_error != 0));
            s.shutdown();
            (f.reset)();
        }
        let mut s = f.stream();
        (f.fail_add)(-libc::EIO);
        s.target(7, now);
        assert!(s.state.unavailable());
        assert!(!s.sample(f.sample(0, 75.), Instant::now()));
        assert!(s.tick(now + RETRY));
        assert_eq!((f.removed)(0), (f.added)(0));
        s.target(7, now + RETRY);
        assert!(s.sample(f.sample(1, 60.), Instant::now()));
        let queued = f.sample(1, 100.);
        (f.release)();
        assert_eq!((f.report)(1, 60.), -libc::EPIPE);
        provider_died(1usize as *mut c_void);
        let AppEvent::ProviderDied(epoch) = f.events.recv_timeout(Duration::from_secs(1)).unwrap()
        else {
            panic!("missing death")
        };
        s.died(epoch, now + RETRY);
        assert!(s.state.unavailable());
        assert!(s.tick(now + RETRY + Duration::from_millis(500)));
        s.target(7, now + 2 * RETRY);
        s.died(epoch, now + 2 * RETRY);
        assert!(!s.sample(queued, Instant::now()));
        assert!(s.sample(f.sample(2, 90.), Instant::now()));
        assert_eq!(s.state.stats().count(), 1);
        s.shutdown();
        (f.reset)();
        println!("M6d native fixture API {}: PASS", f.sdk);
    }
}

#[test]
#[ignore = "use tests/m6d_listener.py: requires the isolated native fixture"]
fn death_fixture() {
    use std::io::Write;
    use std::os::unix::process::ExitStatusExt;
    use std::process::Command;
    if std::env::var_os("FPS_M6D_CHILD").is_some() {
        let f = unsafe { Fixture::open() };
        let mut s = f.stream();
        s.target(7, Instant::now());
        assert!(s.sample(f.sample(0, 60.), Instant::now()));
        println!("fixture child registered and received 60 FPS");
        std::io::stdout().flush().unwrap();
        unsafe {
            libc::raise(libc::SIGKILL);
        }
        panic!("SIGKILL failed");
    }
    let child = Command::new(std::env::current_exe().unwrap())
        .env("FPS_M6D_CHILD", "1")
        .args([
            "--ignored",
            "--exact",
            "binder::surface_flinger::tests::death_fixture",
            "--nocapture",
        ])
        .output()
        .unwrap();
    assert_eq!(child.status.signal(), Some(libc::SIGKILL), "{child:?}");
    assert!(String::from_utf8_lossy(&child.stdout)
        .contains("fixture child registered and received 60 FPS"));
    println!(
        "M6d death fixture API {}: PASS",
        std::env::var("FPS_M6D_API").unwrap()
    );
}

#[test]
fn rejects_bad_tables_and_unsupported_devices_before_service_lookup() {
    unsafe extern "C" fn missing(name: *const libc::c_char) -> *mut ffi::AIBinder {
        if CStr::from_ptr(name) == c"SurfaceFlinger" {
            TRIED.store(true, Ordering::SeqCst);
        }
        std::ptr::null_mut()
    }
    static TRIED: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);
    unsafe extern "C" fn create(_: *mut ffi::AIBinder) -> *mut c_void {
        std::ptr::null_mut()
    }
    unsafe extern "C" fn add(_: *mut c_void, _: i32) -> i32 {
        -1
    }
    unsafe extern "C" fn remove(_: *mut c_void) -> i32 {
        -1
    }
    unsafe extern "C" fn destroy(_: *mut c_void) {}
    let valid = Table {
        abi: 1,
        size: 40,
        create: Some(create),
        add: Some(add),
        remove: Some(remove),
        destroy: Some(destroy),
    };
    unsafe {
        assert!(Table::validate(std::ptr::null()).is_err());
        for t in [
            Table { abi: 2, ..valid },
            Table { size: 32, ..valid },
            Table { size: 48, ..valid },
            Table {
                remove: None,
                ..valid
            },
            Table {
                create: None,
                ..valid
            },
            Table { add: None, ..valid },
            Table {
                destroy: None,
                ..valid
            },
        ] {
            assert!(Table::validate(&t).is_err());
        }
    }
    for sdk in ["", "30", "31.1", "33", "36", "37"] {
        assert!(SurfaceFlinger::new(sdk, valid, missing).is_err());
    }
    assert!(!TRIED.load(Ordering::SeqCst));
    for sdk in ["31", "32"] {
        let mut client = SurfaceFlinger::new(sdk, valid, missing).unwrap();
        assert!(!client.start(1));
        assert!(TRIED.swap(false, Ordering::SeqCst));
    }
}
