// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Validate the one-file package and choose one backend before starting Binder.
mod probe;
use crate::{binder, dispatcher, ffi, property, registry, select_attach_mode, AttachMode, STOP};
use std::ffi::{c_char, CStr, CString};
use std::io::Write;
use std::process;
use std::sync::atomic::Ordering;

const FULL: u32 = 1;
const DRAW: u32 = 2;
const QPR2: u32 = 4;
const BASE: &[(u32, &str)] = &[(FULL, "full"), (DRAW, "draw")];
const QPR2_ONLY: &[(u32, &str)] = &[(QPR2, "qpr2")];
const PROBE: &str = "fps-probe-v4";
const MAX_REPLY: usize = 384;

extern "C" {
    fn fps_package(variant: u32, available: *mut u32) -> *const c_char;
    fn fps_package_version() -> u32;
    fn fps_attest(variant: u32) -> *const c_char;
    fn fps_attest_report() -> *const c_char;
}

// C returns null or a static diagnostic, copied before the next call.
unsafe fn check(error: *const c_char) -> Result<(), String> {
    if error.is_null() {
        Ok(())
    } else {
        Err(CStr::from_ptr(error).to_string_lossy().into_owned())
    }
}

fn attest(id: u32) -> Result<String, String> {
    unsafe {
        check(fps_attest(id))?;
        Ok(CStr::from_ptr(fps_attest_report())
            .to_string_lossy()
            .into_owned())
    }
}

fn package(variant: u32) -> Result<u32, String> {
    let mut mask = 0;
    unsafe {
        check(fps_package(variant, &mut mask))?;
    }
    Ok(mask)
}

#[derive(PartialEq, Eq)]
pub struct Device {
    pub fingerprint: String,
    sdk: String,
    sdk_full: String,
}

impl Device {
    pub fn current() -> Self {
        Self {
            fingerprint: property(c"ro.build.fingerprint"),
            sdk: property(c"ro.build.version.sdk"),
            sdk_full: property(c"ro.build.version.sdk_full"),
        }
    }

    fn qualified(&self) -> bool {
        self.sdk == "36"
            && matches!(self.sdk_full.as_str(), "36.0" | "")
            && matches!(
                select_attach_mode(&self.fingerprint, false, None),
                Ok(AttachMode::ProfileTranssion16 | AttachMode::ProfileColorOs16)
            )
    }

    // The parent and exec'd trial must agree even if invoked independently.
    // Never retry an earlier graphics ABI after a failed QPR2 trial.
    fn candidates(&self, experimental: bool) -> &'static [(u32, &'static str)] {
        if self.qualified() {
            return BASE;
        }
        match (experimental, self.sdk.as_str(), self.sdk_full.as_str()) {
            (true, "36", "36.0") => BASE,
            (true, "36", "36.1") => QPR2_ONLY,
            _ => &[],
        }
    }

    pub fn mode(&self) -> Result<AttachMode, String> {
        let force = std::env::var_os("FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH").is_some();
        let tier = std::env::var("FPS_OVERLAY_FORCE_WI_TIER").ok();
        select_attach_mode(&self.fingerprint, force, tier.as_deref())
    }

    pub fn report(&self) -> Result<(), String> {
        log_line!(
            "mode=passive sdk={} fingerprint={} qualified={} page={} sdk_full={}",
            self.sdk,
            self.fingerprint,
            self.qualified(),
            unsafe { libc::sysconf(libc::_SC_PAGESIZE) },
            self.sdk_full
        );
        let mask = package(0).map_err(|e| format!("package: {e}"))?;
        let version = unsafe { fps_package_version() };
        log_line!(
            "package={version} abi=4 full={} draw={} binderPoolStarts={} activeChecks=none qpr2={}",
            mask & FULL != 0,
            mask & DRAW != 0,
            binder::pool_starts(),
            mask & QPR2 != 0
        );
        if version == 2 {
            log_line!("inventory=13 eligibleMask={mask} offlineMask={}", 8191 ^ mask);
        }
        let provider = registry::measurement(&self.sdk, &self.sdk_full, false);
        let source = provider.map_or("none", |source| source.name());
        let metric = provider.map_or("none", |source| source.metric().name());
        log_line!(
            "registry=1 provider={source} metric={metric} cpu={}",
            property(c"ro.product.cpu.abi")
        );
        for &(id, name) in self.candidates(true) {
            if mask & id == 0 {
                continue;
            }
            match attest(id) {
                Ok(detail) => log_line!(
                    "candidate={name} attestation=ok {}",
                    detail.replacen("abi=", "elf=", 1)
                ),
                Err(reason) => log_line!(
                    "candidate={name} attestation=failed reason={}",
                    reason.replace(char::is_whitespace, "_")
                ),
            }
        }
        if self.sdk == "30" {
            log_line!("layer FPS source=sf_latency metric=layer_fps optIn=--layer-fps qualified=false activeChecks=none");
        }
        Ok(())
    }
}

// A trial exercises real operations on a transparent, off-screen layer. The
// child never enters the CLI, lock, focus, signal or saved-state paths.
fn trial(variant: u32, experimental: bool) -> Result<(), String> {
    let device = Device::current();
    if !device
        .candidates(experimental)
        .iter()
        .any(|&(id, _)| id == variant)
    {
        return Err("unqualified graphics family".into());
    }
    let mode = device.mode()?;
    if variant == FULL && mode == AttachMode::DrawOnly {
        return Err("input disabled".into());
    }
    attest(variant)?;
    package(variant)?;
    binder::ensure_pool().map_err(|e| format!("binder: {e}"))?;
    let (mut w, mut h, mut rotation) = (0, 0, 0);
    let name = CString::new(format!("fps_probe_{}", process::id())).unwrap();
    unsafe {
        let rc = ffi::fpsi_display_size(&mut w, &mut h, &mut rotation);
        if rc != 0 || w <= 0 || h <= 0 {
            return Err(format!("display: rc={rc} {w}x{h}"));
        }
        let layer = ffi::fpsi_layer_create(8, 8, name.as_ptr().cast(), -32., -32.);
        if layer.is_null() {
            return Err("create: no layer".into());
        }
        let mut input = std::ptr::null_mut();
        let result = (|| {
            let pixels = [0u32; 64];
            let rc = ffi::fpsi_layer_present(layer, pixels.as_ptr(), pixels.len());
            if rc != 0 {
                return Err(format!("present: rc={rc}"));
            }
            if variant == FULL {
                let mut fd = -1;
                input = ffi::fpsi_input_open(name.as_ptr().cast(), &mut fd);
                if input.is_null() || fd < 0 {
                    return Err("input: channel unavailable".to_owned());
                }
                let rc = ffi::fpsi_layer_attach_input(
                    layer,
                    input,
                    name.as_ptr().cast(),
                    ffi::getpid(),
                    ffi::getuid() as i32,
                    mode as i32,
                    std::ptr::null_mut(),
                    std::ptr::null_mut(),
                );
                if rc != 0 {
                    return Err(format!("input: attach rc={rc}"));
                }
            }
            let confirm = |pos| {
                if variant == FULL
                    && !dispatcher::verify(
                        name.to_str().unwrap(),
                        Some(dispatcher::Region {
                            x: pos,
                            y: pos,
                            width: 8,
                            height: 8,
                            display_width: w,
                            display_height: h,
                            rotation,
                        }),
                    )
                {
                    return Err(format!(
                        "input: dispatcher did not confirm trial window at {pos}"
                    ));
                }
                Ok(())
            };
            confirm(-32.)?;
            let rc = ffi::fpsi_layer_move(layer, -24., -24.);
            if rc != 0 {
                return Err(format!("move: rc={rc}"));
            }
            confirm(-24.)
        })();
        let removed = if input.is_null() {
            0
        } else {
            ffi::fpsi_input_detach(layer, input)
        };
        let detached = ffi::fpsi_layer_destroy_checked(layer);
        let gone = variant != FULL || dispatcher::verify(name.to_str().unwrap(), None);
        registry::check_native()?;
        if removed != 0 || !gone {
            return Err(format!("input: trial cleanup unconfirmed rc={removed}"));
        }
        if detached != 0 {
            return Err(format!("detach: rc={detached}"));
        }
        result
    }
}

pub fn handle_probe() {
    let mut args = std::env::args();
    if args.next().as_deref() != Some(PROBE) {
        return;
    }
    let parent = args.next().and_then(|v| v.parse::<i32>().ok());
    // Cover parent death both before and after setting the signal.
    unsafe {
        if libc::prctl(libc::PR_SET_PDEATHSIG, libc::SIGKILL, 0, 0, 0) != 0
            || Some(libc::getppid()) != parent
        {
            process::exit(1);
        }
    }
    let variant = match args.next().as_deref() {
        Some("full") => FULL,
        Some("draw") => DRAW,
        Some("qpr2") => QPR2,
        _ => process::exit(2),
    };
    let experimental = args.next().as_deref() == Some("experimental");
    let (reply, code) = match trial(variant, experimental) {
        Ok(()) => (format!("ok:{variant}"), 0),
        Err(e) => (format!("error:{e}"), 1),
    };
    let _ = std::io::stdout()
        .lock()
        .write_all(&reply.as_bytes()[..reply.len().min(MAX_REPLY)]);
    process::exit(code);
}

pub enum SelectionError {
    Unavailable(String),
    Stop(String),
}

impl From<String> for SelectionError {
    fn from(reason: String) -> Self {
        Self::Unavailable(reason)
    }
}

pub struct Selection {
    pub mode: AttachMode,
    pub downgrade: Option<String>,
}

pub fn select(
    device: &Device,
    mode: AttachMode,
    experimental: bool,
    verbose: bool,
) -> Result<Selection, SelectionError> {
    let candidates = device.candidates(experimental);
    if candidates.is_empty() {
        return Err(format!(
            "policy: no qualified backend for SDK {} full={} ({})",
            device.sdk, device.sdk_full, device.fingerprint
        )
        .into());
    }
    if !device.qualified() {
        log_line!(
            "experimental=true sdk={} fingerprint={}",
            device.sdk, device.fingerprint
        );
    }
    let mask = package(0).map_err(|e| format!("package: {e}"))?;
    let mut reasons = Vec::new();
    for &(id, name) in candidates {
        if STOP.load(Ordering::SeqCst) {
            return Err(SelectionError::Stop("cancelled".into()));
        }
        if id == FULL && mode == AttachMode::DrawOnly {
            reasons.push("fingerprint mismatch: SKIPPING input attach".into());
            continue;
        }
        if mask & id == 0 {
            reasons.push(format!("{name} absent"));
            continue;
        }
        let evidence = match attest(id) {
            Ok(evidence) => evidence,
            Err(e) => {
                reasons.push(format!("{name} attestation: {e}"));
                continue;
            }
        };
        if verbose {
            log_line!("attestation backend={name} {evidence}");
        }
        match probe::run(id, name, experimental, verbose) {
            Ok(()) => {}
            Err(probe::Failure::Rejected(e)) => {
                reasons.push(format!("{name} probe: {e}"));
                continue;
            }
            Err(probe::Failure::Stop(e)) => {
                // No Binder startup or fallback while the child or its target
                // may still exist. Parent death also triggers PDEATHSIG.
                return Err(SelectionError::Stop(format!("{name} probe: {e}")));
            }
        }
        if STOP.load(Ordering::SeqCst) {
            return Err(SelectionError::Stop("cancelled".into()));
        }
        if Device::current() != *device || attest(id)? != evidence {
            return Err(format!("{name} activation: device or library identity changed").into());
        }
        // Never try a second variant in this process, even on activation error.
        package(id).map_err(|e| format!("{name} activation: {e}"))?;
        log_line!("backend={name} abi=4");
        if id == FULL {
            return Ok(Selection {
                mode,
                downgrade: None,
            });
        }
        if id == QPR2 {
            reasons.push("QPR2 touch is unqualified".into());
        }
        let reason = reasons.join("; ");
        log_line!("WARN draw-only: {reason}");
        return Ok(Selection {
            mode: AttachMode::DrawOnly,
            downgrade: Some(reason),
        });
    }
    Err(reasons.join("; ").into())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn qualification_is_exact_and_experiments_stop_at_sdk_boundary() {
        let mut device = Device {
            fingerprint:
                "Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys"
                    .into(),
            sdk: "36".into(),
            sdk_full: "36.0".into(),
        };
        assert_eq!(device.candidates(false), BASE);
        // Even a matching profile cannot authorize a different SDK's ABI.
        for sdk in ["33", "34", "35"] {
            device.sdk = sdk.into();
            for full in ["", "33.0", "34.0", "35.0", "36.0", "36.1"] {
                device.sdk_full = full.into();
                assert!(device.candidates(false).is_empty());
                assert!(device.candidates(true).is_empty());
            }
        }
        device.sdk = "36".into();
        device.sdk_full = "36.1".into();
        assert!(device.candidates(false).is_empty());
        assert_eq!(device.candidates(true), &[(4, "qpr2")]);
        device.fingerprint.push_str(".OTA");
        for full in ["", "36", "36.2", "36.10", "36.1 "] {
            device.sdk_full = full.into();
            assert!(device.candidates(true).is_empty());
        }
        device.sdk_full = "36.0".into();
        assert!(device.candidates(false).is_empty());
        assert_eq!(device.candidates(true), BASE);
        device.sdk = "37".into();
        assert!(device.candidates(true).is_empty());
    }
}
