// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Native task FPS for Android 12/12L. The isolated adapter calls the
//! device's own SurfaceComposerClient. No raw ISurfaceComposer code is sent.
use super::*;
use std::ptr::NonNull;

// Sole one-way method in android.gui.IFpsListener (tests/m6d_sources.py).
const SF_ON_FPS_REPORTED: u32 = 1;

unsafe extern "C" fn report(
    binder: *mut ffi::AIBinder,
    code: u32,
    input: *const ffi::AParcel,
    _: *mut ffi::AParcel,
) -> i32 {
    receive_fps(binder, code, input, SF_ON_FPS_REPORTED)
}

// Matches shim/fps_listener.h. Check the prefix before reading any slots.
#[repr(C)]
#[derive(Clone, Copy)]
pub struct Table {
    abi: u32,
    size: u32,
    create: Option<unsafe extern "C" fn(*mut ffi::AIBinder) -> *mut c_void>,
    add: Option<unsafe extern "C" fn(*mut c_void, i32) -> i32>,
    remove: Option<unsafe extern "C" fn(*mut c_void) -> i32>,
    destroy: Option<unsafe extern "C" fn(*mut c_void)>,
}

impl Table {
    // Caller has verified the DSO, including that its query returns a readable
    // header and that the code stays mapped for the whole process lifetime.
    unsafe fn validate(ptr: *const Self) -> Result<Self, &'static str> {
        if ptr.is_null()
            || !ptr.is_aligned()
            || (*ptr).abi != 1
            || (*ptr).size as usize != std::mem::size_of::<Self>()
        {
            return Err("invalid FPS listener ABI");
        }
        let table = *ptr;
        if table.create.is_none()
            || table.add.is_none()
            || table.remove.is_none()
            || table.destroy.is_none()
        {
            return Err("incomplete FPS listener table");
        }
        Ok(table)
    }
}

struct Registration {
    handle: NonNull<c_void>,
    destroy: unsafe extern "C" fn(*mut c_void),
}

impl Drop for Registration {
    fn drop(&mut self) {
        unsafe { (self.destroy)(self.handle.as_ptr()) }
    }
}

// The endpoint supplies service death notices, never transaction numbers.
// Tests substitute a local service lifetime without looking up SurfaceFlinger.
pub(super) struct SurfaceFlinger<E = Endpoint> {
    table: Table,
    class: *mut ffi::AIBinder_Class,
    watch: Box<dyn Fn(usize) -> Option<E>>,
    endpoint: Option<E>,
    registration: Option<Registration>,
}

impl SurfaceFlinger {
    pub(super) fn new(sdk: &str, table: Table, lookup: CheckService) -> Result<Self, &'static str> {
        let binding = Binding::new(
            lookup,
            c"SurfaceFlinger",
            c"android.ui.ISurfaceComposer",
            provider_died,
        )
        .ok_or("missing SurfaceFlinger binding")?;
        Self::with_watch(sdk, table, move |epoch| binding.attach(epoch))
    }
}

impl<E> SurfaceFlinger<E> {
    fn with_watch(
        sdk: &str,
        table: Table,
        watch: impl Fn(usize) -> Option<E> + 'static,
    ) -> Result<Self, &'static str> {
        if !matches!(sdk, "31" | "32") {
            return Err("unsupported native task FPS SDK");
        }
        let class = unsafe {
            ffi::AIBinder_Class_define(
                c"android.gui.IFpsListener".as_ptr().cast(),
                Some(fps_create),
                Some(fps_destroy),
                Some(report),
            )
        };
        if class.is_null() {
            return Err("FPS listener class allocation failed");
        }
        Ok(Self {
            table,
            class,
            watch: Box::new(watch),
            endpoint: None,
            registration: None,
        })
    }
}

impl<E> Provider for SurfaceFlinger<E> {
    fn availability(&self) -> Result<Source, &'static str> {
        Ok(Source::SurfaceFlinger)
    }
    fn start(&mut self, epoch: usize) -> bool {
        if self.endpoint.is_none() {
            self.endpoint = (self.watch)(epoch);
        }
        self.endpoint.is_some()
    }
    fn set_target(&mut self, id: StreamId) -> TxOutcome {
        if self.endpoint.is_none() {
            return TxOutcome::Failed(-libc::ENOTCONN);
        }
        if self.registration.is_some() {
            return TxOutcome::Failed(-libc::EBUSY);
        }
        if id.task_id <= 0
            || id.generation == 0
            || id != StreamId::new(Source::SurfaceFlinger, id.task_id, id.generation)
        {
            return TxOutcome::IllegalArgument;
        }
        let data = Box::into_raw(Box::new(id));
        let binder = unsafe { ffi::AIBinder_new(self.class, data.cast()) };
        if binder.is_null() {
            unsafe {
                drop(Box::from_raw(data));
            }
            return TxOutcome::Failed(-libc::ENOMEM);
        }
        let local = StrongBinder(binder);
        let Some(handle) = NonNull::new(unsafe { (self.table.create.unwrap())(local.0) }) else {
            return TxOutcome::Failed(-libc::EINVAL);
        };
        let registration = Registration {
            handle,
            destroy: self.table.destroy.unwrap(),
        };
        let rc = unsafe { (self.table.add.unwrap())(handle.as_ptr(), id.task_id) };
        match rc {
            0 => {
                self.registration = Some(registration);
                TxOutcome::Ok
            }
            st if st == -libc::EPERM || st == -libc::EACCES || st == -libc::EPIPE => {
                transport_error(st)
            }
            // Ambiguous transport failure: retire this exact callback before
            // registering another one. The old samples are never accepted.
            _ => {
                self.registration = Some(registration);
                TxOutcome::BadReply
            }
        }
    }
    fn remove(&mut self) -> TxOutcome {
        let Some(reg) = &self.registration else {
            return TxOutcome::Ok;
        };
        let rc = unsafe { (self.table.remove.unwrap())(reg.handle.as_ptr()) };
        if rc != STATUS_OK {
            return transport_error(rc);
        }
        self.registration = None;
        TxOutcome::Ok
    }
    fn stop(&mut self) {
        self.registration = None;
        self.endpoint = None;
    }
}

mod worker;

#[cfg(test)]
mod tests;
