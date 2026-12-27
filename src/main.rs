// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Native overlay and terminal FPS client. The Rust host owns the Binder pool.
#[macro_use]
mod output;
#[cfg(feature = "graphics")]
mod backend;
mod binder;
mod dumpsys;
mod fps;
mod layer;
mod live;
mod provider;
mod registry;
#[cfg(feature = "graphics")]
mod input;
#[cfg(feature = "graphics")]
mod dispatcher;
#[cfg(feature = "graphics")]
mod touch;
#[cfg(feature = "graphics")]
mod model;
#[cfg(feature = "graphics")]
mod render;

use std::ffi::c_void;
use std::sync::atomic::{AtomicBool, Ordering};
use std::time::{Duration, Instant};

static STOP: AtomicBool = AtomicBool::new(false);
static WAKE_FD: std::sync::atomic::AtomicI32 = std::sync::atomic::AtomicI32::new(-1);
/// Async-signal-safe handler: set flag + write wake eventfd ONLY.
/// Never calls into shim/Rust runtime. Main loop does ordered teardown.
extern "C" fn on_signal(_sig: i32) {
    request_stop();
}

fn request_stop() {
    STOP.store(true, Ordering::SeqCst);
    wake_main();
}

fn wake_main() {
    let fd = WAKE_FD.load(Ordering::SeqCst);
    if fd >= 0 {
        let one: u64 = 1;
        let r = unsafe { ffi::sys_write(fd, &one as *const u64 as *const c_void, 8) };
        let _ = r;
    }
}
#[cfg(not(feature = "graphics"))]
pub const USAGE: &str = "usage: fps-overlay [--terminal] [--layer-fps] [--stats] [--decimal] [--verbose] [--hold-secs N] [-h|--help]";
#[cfg(feature = "graphics")]
pub const USAGE: &str = "usage: fps-overlay [--compat | --terminal | --experimental] [--layer-fps] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]";

#[repr(C)]
struct Timespec { tv_sec: i64, tv_nsec: i64 }

#[cfg_attr(not(feature = "graphics"), allow(dead_code))]
#[allow(non_camel_case_types)]
mod ffi {
    use super::c_void;
    #[repr(C)]
    pub struct PollFd { pub fd: i32, pub events: i16, pub revents: i16 }
    #[allow(dead_code)]
    pub enum fpsi_layer {}
    #[allow(dead_code)]
    pub enum fpsi_input {}
    extern "C" {
        pub fn getuid() -> u32;
        pub fn getpid() -> i32;
        pub fn fpsi_version() -> i32;
        pub fn fpsi_display_size(w: *mut i32, h: *mut i32, o: *mut i32) -> i32;
        pub fn fpsi_layer_create(w: i32, h: i32, name: *const u8, x: f32, y: f32) -> *mut fpsi_layer;
        pub fn fpsi_layer_present(layer: *mut fpsi_layer, rgba_premult: *const u32, len_words: usize) -> i32;
        pub fn fpsi_layer_move(layer: *mut fpsi_layer, x: f32, y: f32) -> i32;
        pub fn fpsi_layer_destroy(layer: *mut fpsi_layer);
        pub fn fpsi_layer_destroy_checked(layer: *mut fpsi_layer) -> i32;
        pub fn fpsi_layer_set_wake_fd(layer: *mut fpsi_layer, fd: i32);
        pub fn fpsi_input_open(name: *const u8, out_fd: *mut i32) -> *mut fpsi_input;
        pub fn fpsi_layer_attach_input(
            layer: *mut fpsi_layer,
            input: *mut fpsi_input,
            pkg: *const u8,
            pid: i32,
            uid: i32,
            mode: i32,
            out_tier: *mut i32,
            out_layout: *mut i32,
        ) -> i32;
        pub fn fpsi_input_detach(layer: *mut fpsi_layer, input: *mut fpsi_input) -> i32;
        pub fn eventfd(initval: u32, flags: i32) -> i32;
        pub fn read(fd: i32, buf: *mut c_void, count: usize) -> isize;
        pub fn recv(fd: i32, buf: *mut u8, len: usize, flags: i32) -> isize;
        pub fn poll(fds: *mut PollFd, nfds: u64, timeout: i32) -> i32;
        pub fn signal(signum: i32, handler: usize) -> usize;
        #[link_name = "write"]
        pub fn sys_write(fd: i32, buf: *const c_void, count: usize) -> isize;
        pub fn flock(fd: i32, op: i32) -> i32;
        pub fn fchmod(fd: i32, mode: u32) -> i32;
        #[allow(dead_code)] // test-only (wake_eventfd_is_valid)
        pub fn close(fd: i32) -> i32;
        #[allow(dead_code)] // test-only (pollhup_on_socketpair_peer_close)
        pub fn socketpair(domain: i32, ty: i32, protocol: i32, sv: *mut i32) -> i32;
        pub fn clock_gettime(clk: i32, ts: *mut super::Timespec) -> i32;
        pub fn __system_property_get(name: *const u8, value: *mut u8) -> i32;
    }
}

#[cfg(feature = "graphics")]
/// Attach mode passed to `fpsi_layer_attach_input` (negative values).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum AttachMode {
    /// Verified profile: ColorOS 16 (`mInfo@+0x38`, no bool at `0x120`).
    ProfileColorOs16 = 0,
    /// Verified profile: Transsion/Infinix 16 (`mInfo@+0x10`, `vendorExtra288@0x120`).
    ProfileTranssion16 = 1,
    /// Auto fallback: Tier 2 (ELF `/system/lib64/libgui.so` + probe) -> Tier 3 (Parcel probe).
    AutoElfThenParcel = -1,
    /// Test hook: force Tier 3 (Parcel probe) directly.
    ForceParcel = -2,
    /// Test hook: force Tier 2 (ELF + probe) only, no Tier 3 fallback.
    ForceElf = -3,
    /// Force draw-only (`FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH`).
    DrawOnly = -4,
}

#[cfg(feature = "graphics")]
fn select_attach_mode(fp: &str, force_mismatch: bool, force_tier: Option<&str>) -> Result<AttachMode, String> {
    if force_mismatch {
        return Ok(AttachMode::DrawOnly);
    }
    match force_tier {
        Some("elf") => return Ok(AttachMode::ForceElf),
        Some("parcel") => return Ok(AttachMode::ForceParcel),
        Some(other) => {
            return Err(format!(
                "invalid FPS_OVERLAY_FORCE_WI_TIER value: {} (expected elf or parcel)",
                other
            ))
        }
        None => {}
    }
    Ok(match fp {
        "Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys" => {
            AttachMode::ProfileTranssion16
        }
        "OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys" => {
            AttachMode::ProfileColorOs16
        }
        _ => AttachMode::AutoElfThenParcel,
    })
}

#[cfg(feature = "graphics")]
fn tier_name(tier: i32) -> &'static str {
    match tier {
        1 => "Profile",
        2 => "Elf",
        3 => "Parcel",
        _ => "Unknown",
    }
}

#[cfg(feature = "graphics")]
fn layout_name(layout: i32) -> &'static str {
    match layout {
        0 => "Aosp16/ColorOs16",
        1 => "Transsion16",
        _ => "Unknown",
    }
}

#[cfg(feature = "graphics")]
/// Parse `wm density` output: prefer Override over Physical. Returns dpi.
pub fn parse_wm_density_dpi(out: &str) -> Option<i32> {
    let get = |key: &str| -> Option<i32> {
        for line in out.lines() {
            if let Some(rest) = line.trim().strip_prefix(key) {
                let num: String = rest.chars().skip_while(|c| *c == ' ' || *c == ':').take_while(|c| c.is_ascii_digit()).collect();
                if let Ok(v) = num.parse::<i32>() { return Some(v); }
            }
        }
        None
    };
    get("Override density:").or_else(|| get("Physical density:"))
}

#[cfg(feature = "graphics")]
/// Read density once at startup (slow shell-out, once is fine).
pub fn read_density() -> (f32, String) {
    if let Some(text) = dumpsys::wm_density() {
        if text.contains("Override density:") {
            if let Some(dpi) = parse_wm_density_dpi(&text) {
                return (dpi as f32 / 160.0, "wm-override".into());
            }
        }
        if let Some(dpi) = parse_wm_density_dpi(&text) {
            return (dpi as f32 / 160.0, "wm-physical".into());
        }
    }
    (render::DENSITY, "fallback".into())
}

fn property(key: &std::ffi::CStr) -> String {
    let mut bytes = [0u8; 256];
    let len = unsafe { ffi::__system_property_get(key.as_ptr().cast(), bytes.as_mut_ptr()) };
    String::from_utf8_lossy(&bytes[..len.max(0) as usize]).into_owned()
}

struct Args {
    layer_fps: bool,
    terminal: bool,
    experimental: bool,
    compat: bool,
    pill: bool,
    synthetic: bool,
    decimal: bool,
    color: bool,
    labels: bool,
    help: bool,
    x: Option<f32>,
    y: Option<f32>,
    hold_secs: u64,
    text: String,
    stress: u32,
    stress_runs: u32,
    state: Option<String>,
    verbose: bool,
}

#[cfg(feature = "graphics")]
impl Args {
    fn caption(&self) -> Option<&'static str> {
        if self.layer_fps { Some("layer FPS") }
        else if self.pill || self.labels { Some("FPS") }
        else { None }
    }
}

/// Upper bound for --hold-secs (10 years): larger values would overflow
/// Instant arithmetic and abort instead of being rejected cleanly.
const MAX_HOLD_SECS: u64 = 315_360_000;
#[cfg(feature = "graphics")]
const DISPLAY_REFRESH_INTERVAL: Duration = Duration::from_millis(500);

fn parse_args_from<I: Iterator<Item = String>>(args: I) -> Result<Args, String> {
    let mut a = Args { layer_fps: false, experimental: false, compat: false, terminal: !cfg!(feature = "graphics"), pill: false, synthetic: false, decimal: false, color: false, labels: true, help: false, x: None, y: None, hold_secs: 0, text: "--".into(), stress: 0, stress_runs: 1, state: None, verbose: false };
    let v: Vec<String> = args.collect();
    let mut i = 0;
    let need = |v: &Vec<String>, i: &mut usize, flag: &str| -> Result<String, String> {
        if *i + 1 >= v.len() { return Err(format!("missing value for {}", flag)); }
        *i += 1;
        Ok(v[*i].clone())
    };
    let num = |sval: &str, flag: &str| -> Result<f32, String> {
        let x: f32 = sval.parse().map_err(|_| format!("invalid numeric value for {}: {}", flag, sval))?;
        if !x.is_finite() { return Err(format!("non-finite numeric value for {}: {}", flag, sval)); }
        Ok(x)
    };
    let mut visual_option = None;
    let mut layer_conflict = None;
    while i < v.len() {
        if matches!(v[i].as_str(), "--synthetic" | "--text" | "--stress-frames" | "--stress-runs" | "--no-label") {
            layer_conflict = Some(&v[i]);
        }
        if !matches!(v[i].as_str(), "--terminal" | "--layer-fps" | "--decimal" | "--stats" | "--hold-secs" | "--verbose" | "--help" | "-h") {
            visual_option = Some(&v[i]);
        }
        match v[i].as_str() {
            "--terminal" => a.terminal = true,
            "--layer-fps" => a.layer_fps = true,
            "--experimental" => a.experimental = true,
            "--compat" => a.compat = true,
            "--mode" => {
                let val = need(&v, &mut i, "--mode")?;
                match val.as_str() {
                    "pill" => a.pill = true,
                    "circle" => a.pill = false,
                    _ => return Err(format!("invalid --mode value: {}", val)),
                }
            }
            "--pill" => a.pill = true,
            "--stats" => a.pill = true,
            "--synthetic" => a.synthetic = true,
            "--decimal" => a.decimal = true,
            "--color" => a.color = true,
            "--no-label" => a.labels = false,
            "-h" | "--help" => a.help = true,
            "--x" => { let val = need(&v, &mut i, "--x")?; a.x = Some(num(&val, "--x")?); }
            "--y" => { let val = need(&v, &mut i, "--y")?; a.y = Some(num(&val, "--y")?); }
            "--hold-secs" => {
                let val = need(&v, &mut i, "--hold-secs")?;
                let secs: u64 = val.parse().map_err(|_| format!("invalid numeric value for --hold-secs: {}", val))?;
                if secs > MAX_HOLD_SECS { return Err(format!("--hold-secs too large (max {}): {}", MAX_HOLD_SECS, val)); }
                a.hold_secs = secs;
            }
            "--stress-frames" => { let val = need(&v, &mut i, "--stress-frames")?; a.stress = val.parse().map_err(|_| format!("invalid numeric value for --stress-frames: {}", val))?; }
            "--stress-runs" => {
                let val = need(&v, &mut i, "--stress-runs")?;
                a.stress_runs = val.parse::<u32>().ok().filter(|n| (1..=1000).contains(n))
                    .ok_or_else(|| "--stress-runs must be 1..1000".to_string())?;
            }
            "--text" => { a.text = need(&v, &mut i, "--text")?; }
            "--state" => { a.state = Some(need(&v, &mut i, "--state")?); }
            "--verbose" => a.verbose = true,
            other => return Err(format!("unknown option: {}", other)),
        }
        i += 1;
    }
    if a.compat && v.len() != 1 { return Err("--compat must be used alone".into()); }
    if a.layer_fps {
        if let Some(flag) = layer_conflict { return Err(format!("{flag} conflicts with --layer-fps")); }
    }
    if a.stress_runs > 1 && a.stress == 0 {
        return Err("--stress-runs requires nonzero --stress-frames".into());
    }
    if a.terminal {
        if let Some(flag) = visual_option { return Err(format!("{flag} requires graphics")); }
    }
    Ok(a)
}

fn parse_args() -> Args {
    let argv: Vec<String> = std::env::args().skip(1).collect();
    // -h/--help is matched as a flag token during parsing (not by an argv
    // pre-scan), so `--text -h` keeps "-h" as the text value.
    match parse_args_from(argv.into_iter()) {
        Ok(a) => a,
        Err(e) => {
            diagnostic!("fps-overlay: {}\n{}", e, USAGE);
            std::process::exit(2);
        }
    }
}

/// Wake eventfd with EFD_NONBLOCK|EFD_CLOEXEC from the libc crate
/// (hand-typed values here once used 1048576 = __O_SYNC, which the kernel
/// rejects with EINVAL — see the wakeup correction in docs/evidence/prototypes.md).
fn make_wake_fd() -> i32 {
    unsafe { ffi::eventfd(0, libc::EFD_NONBLOCK | libc::EFD_CLOEXEC) }
}

#[cfg(feature = "graphics")]
/// Poll timeout (ms) for the main loop: exact time to the nearest pending
/// deadline (display refresh / hold expiry / synthetic tick / frame retry),
/// or -1 if none is scheduled. Pure helper so the wakeup-scaling contract is unit
/// tested: idle wakeup rate must equal the redraw/tick rate, not a poll cap
/// (step-4 soak caught a 250 ms cap causing ~4 extra wakeups/s, and -1
/// winning min() against a synthetic tick when no hold deadline is set).
pub fn poll_timeout_ms(pending: bool, ms_to_deadline: Option<i64>, ms_to_tick: Option<i64>) -> i32 {
    let mut t: Option<i64> = None;
    for cand in [ms_to_deadline, ms_to_tick] {
        if let Some(v) = cand {
            t = Some(t.map_or(v, |cur| cur.min(v)));
        }
    }
    if pending {
        t = Some(t.map_or(50, |cur| cur.min(50)));
    }
    match t {
        None => -1,
        Some(v) => v.clamp(0, i32::MAX as i64) as i32,
    }
}

#[cfg(feature = "graphics")]
/// Return the nearest timer, including the display refresh in every mode.
/// Synthetic runs add their render tick and ignore binder retry/poller timers
/// because those handlers are disabled in that mode.
fn next_timer_delay_ms(
    synthetic: bool,
    now: Instant,
    next_tick: Instant,
    next_live_at: Option<Instant>,
    next_display_at: Instant,
) -> Option<i64> {
    let mut nearest: Option<i64> = None;
    let mut consider = |at: Instant| {
        let ms = at.saturating_duration_since(now).as_millis() as i64;
        nearest = Some(nearest.map_or(ms, |cur| cur.min(ms)));
    };
    consider(next_display_at);
    if synthetic {
        consider(next_tick);
    } else {
        if let Some(at) = next_live_at { consider(at); }
    }
    nearest
}

#[cfg(feature = "graphics")]
fn refresh_display_size(
    layer: *mut ffi::fpsi_layer,
    mdl: &mut model::Model,
    dw: &mut i32,
    dh: &mut i32,
    orientation: &mut i32,
) -> std::io::Result<()> {
    let (mut nw, mut nh, mut no) = (*dw, *dh, *orientation);
    if unsafe { ffi::fpsi_display_size(&mut nw, &mut nh, &mut no) } != 0 || nw <= 0 || nh <= 0 {
        return Ok(());
    }
    if (nw, nh, no) == (*dw, *dh, *orientation) { return Ok(()); }
    (*dw, *dh, *orientation) = (nw, nh, no);
    mdl.on_cancel();
    if let Some((x, y)) = mdl.resize_display(nw as f32, nh as f32) {
        let rc = unsafe { ffi::fpsi_layer_move(layer, x, y) };
        if rc != 0 { return Err(std::io::Error::other(format!("resize move rc={rc}"))); }
    }
    log_line!("display changed={}x{} orientation={} pos=({},{})", nw, nh, no, mdl.x, mdl.y);
    Ok(())
}

fn now_ns() -> Option<i64> {
    let mut ts = Timespec { tv_sec: 0, tv_nsec: 0 };
    let rc = unsafe { ffi::clock_gettime(libc::CLOCK_MONOTONIC, &mut ts) };
    if rc != 0 { return None; }
    ts.tv_sec.checked_mul(1_000_000_000)?.checked_add(ts.tv_nsec)
}

#[cfg(feature = "graphics")]
fn render_current(pill: bool, w: u32, h: u32, text: &str, color: u32, caption: Option<&str>, stats: [&str; 3], density: f32, tr: &Option<render::TextRenderer>) -> render::Image {
    let mut img = if pill { render::render_pill(w, h) } else { render::render_circle(w, h) };
    if let Some(tr) = tr {
        tr.draw_cell(&mut img, 0, text, color, caption, density);
        if pill {
            // Stats labels always shown (--no-label hides only the circle caption).
            tr.draw_cell(&mut img, 1, stats[0], render::NUM_COLOR, Some("AVG"), density);
            tr.draw_cell(&mut img, 2, stats[1], render::NUM_COLOR, Some("MIN"), density);
            tr.draw_cell(&mut img, 3, stats[2], render::NUM_COLOR, Some("MAX"), density);
        }
    }
    img
}

#[cfg(feature = "graphics")]
/// Pack CSS `#RRGGBB` (opaque) into RGBA_8888 little-endian word (`0xAABBGGRR`,
/// matching `render.rs` buffer layout where R is in the low byte).
fn fps_color(v: f32) -> u32 {
    if v >= 55.0 {
        0xFF50AF4C // #4CAF50 green
    } else if v >= 30.0 {
        0xFF07C1FF // #FFC107 amber
    } else {
        0xFF3643F4 // #F44336 red
    }
}

#[cfg(feature = "graphics")]
/// Live display texts from model state: (main text, main color, [AVG,MIN,MAX]).
/// Placeholders are "--" until the first valid sample; "N/A" when unavailable.
fn live_texts(mdl: &fps::FpsState, decimal: bool, color: bool) -> (String, u32, [String; 3]) {
    let fmt = |v: Option<f32>| v.map(|x| fps::fmt_fps(x, decimal)).unwrap_or_else(|| "--".to_string());
    if mdl.unavailable() {
        return ("N/A".to_string(), render::NUM_COLOR, ["--".to_string(), "--".to_string(), "--".to_string()]);
    }
    let main_color = match (color, mdl.fps()) {
        (true, Some(f)) => fps_color(f),
        _ => render::NUM_COLOR,
    };
    let stats = [
        fmt(mdl.stats().avg()),
        fmt(mdl.stats().min()),
        fmt(mdl.stats().max()),
    ];
    (fmt(mdl.fps()), main_color, stats)
}

fn main() -> std::process::ExitCode {
    // Get write errors instead of termination, even for help and diagnostics.
    unsafe {
        ffi::signal(libc::SIGPIPE, libc::SIG_IGN as usize);
        ffi::signal(libc::SIGXFSZ, libc::SIG_IGN as usize);
    }
    run();
    output::status()
}

fn run() {
    if let Err(reason) = registry::check_native() {
        diagnostic!("fps-overlay: {reason}");
        std::process::exit(1);
    }
    #[cfg(feature = "graphics")]
    backend::handle_probe();
    let args = parse_args();
    if args.help {
        log_line!("{}", USAGE);
        return;
    }
    let sdk = property(c"ro.build.version.sdk");
    let source = registry::measurement(&sdk, &property(c"ro.build.version.sdk_full"), args.layer_fps);
    if args.layer_fps && sdk != "30" {
        diagnostic!("layer FPS unavailable: --layer-fps requires Android 11 (SDK 30)");
        std::process::exit(1);
    }
    #[cfg(feature = "graphics")]
    let candidate = if args.terminal { None } else {
        let device = backend::Device::current();
        if args.compat {
            if let Err(e) = device.report() {
                diagnostic!("compat: {e}");
                std::process::exit(1);
            }
            return;
        }
        let mode = device.mode().unwrap_or_else(|e| {
            diagnostic!("fps-overlay: {e}");
            std::process::exit(2);
        });
        Some((device, mode))
    };
    unsafe {
        ffi::signal(libc::SIGINT, on_signal as *const () as usize);
        ffi::signal(libc::SIGTERM, on_signal as *const () as usize);
        ffi::signal(libc::SIGHUP, on_signal as *const () as usize); // adb shell end: like SIGTERM
    }
    // Single-instance flock (released automatically on SIGKILL/exit).
    let _lock_file = {
        use std::os::unix::io::AsRawFd; use std::os::unix::fs::OpenOptionsExt;
        // Mode 0666: a root (su) launch must not lock out later shell launches.
        // OpenOptions::mode is still masked by umask (su normally sets 022,
        // yielding 0644 root-owned -> shell launch then fails EACCES), so
        // fchmod(0666) explicitly after open. Non-owner opening an existing
        // 0666 file gets EPERM from fchmod, which is harmless: ignore it.
        // A root launch also self-heals a pre-existing 0644 root-owned file.
        // Symlink hardening: refuse a pre-planted symlink at the lock path
        // (shell-uid writers share /data/local/tmp with a root launch), and
        // open with O_NOFOLLOW (libc::O_NOFOLLOW) so a raced-in
        // symlink fails the open instead of being followed into fchmod/flock.
        if matches!(std::fs::symlink_metadata("/data/local/tmp/fps_overlay.lock"), Ok(m) if m.file_type().is_symlink()) {
            diagnostic!("fps-overlay: lock path /data/local/tmp/fps_overlay.lock is a symlink; refusing (remove it first)");
            std::process::exit(1);
        }
        let f = match std::fs::OpenOptions::new().read(true).write(true).create(true).mode(0o666)
            .custom_flags(libc::O_NOFOLLOW | libc::O_CLOEXEC)
            .open("/data/local/tmp/fps_overlay.lock") {
            Ok(f) => f,
            Err(e) if e.kind() == std::io::ErrorKind::PermissionDenied => {
                diagnostic!("fps-overlay: cannot open lock file /data/local/tmp/fps_overlay.lock: permission denied (lock file is likely root-owned from a previous su launch; remove via su: rm /data/local/tmp/fps_overlay.lock, or make it world-writable: su -c 'chmod 666 /data/local/tmp/fps_overlay.lock')");
                std::process::exit(1);
            }
            Err(e) => {
                diagnostic!("fps-overlay: cannot open lock file /data/local/tmp/fps_overlay.lock: {} (stale root-owned lock? remove via su: rm /data/local/tmp/fps_overlay.lock)", e);
                std::process::exit(1);
            }
        };
        let _ = unsafe { ffi::fchmod(f.as_raw_fd(), 0o666) }; // best-effort, see above
        if unsafe { ffi::flock(f.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) } != 0 {
            log_line!("fps-overlay already running (lock held); exiting");
            std::process::exit(1);
        }
        f // held for process lifetime; released by OS on exit incl. SIGKILL
    };
    if args.stress > 0 {
        log_line!("measurement source=none metric=none state=stress");
    } else if args.synthetic {
        log_line!("measurement source=none metric=none state=synthetic");
    }
    if args.terminal { log_line!("presentation mode=terminal downgrade=none"); }
    if STOP.load(Ordering::SeqCst) { return; }
    #[cfg(feature = "graphics")]
    let attach = candidate.and_then(|(device, mode)| {
        match backend::select(&device, mode, args.experimental, args.verbose) {
            Ok(selected) => Some(selected),
            Err(_) if STOP.load(Ordering::SeqCst) => None,
            Err(backend::SelectionError::Stop(reason)) => {
                diagnostic!("fps-overlay: {reason}");
                std::process::exit(1);
            }
            Err(backend::SelectionError::Unavailable(reason)) => {
                graphics_unavailable(&args, &reason);
                None
            }
        }
    });
    if STOP.load(Ordering::SeqCst) { return; }
    #[cfg(feature = "graphics")]
    if let Err(reason) = registry::check_native() {
        diagnostic!("fps-overlay: {reason}");
        std::process::exit(1);
    }
    // Preserve the receiver, generation counters and eventfd on a graphics
    // downgrade. The process owns this fd: an in-flight signal can still use it.
    let wake_fd = make_wake_fd();
    WAKE_FD.store(wake_fd, Ordering::SeqCst);
    #[cfg(feature = "graphics")]
    let mut session = Session { source, live: None, deadline: None };
    #[cfg(not(feature = "graphics"))]
    let session = Session { source, live: None, deadline: None };
    #[cfg(feature = "graphics")]
    if let Some(attach) = attach {
        if let Err(reason) = binder::ensure_pool() {
            graphics_unavailable(&args, reason);
        } else {
            // Trial dimensions and real allocations can differ. On startup error
            // keep the selected library resident, but never load a second one.
            match run_overlay(&args, attach, wake_fd, &mut session) {
                Ok(()) => return,
                Err(reason) => graphics_unavailable(&args, &reason),
            }
        }
    }
    if STOP.load(Ordering::SeqCst) { return; }
    if let Err(reason) = run_terminal(&args, wake_fd, session) {
        diagnostic!("fps-overlay: {reason}");
        std::process::exit(1);
    }
}

#[cfg(feature = "graphics")]
fn graphics_unavailable(args: &Args, reason: &str) {
    if args.synthetic || args.stress > 0 {
        diagnostic!("graphics test unavailable: {reason}");
        std::process::exit(1);
    }
    log_line!("WARN terminal: {reason}");
    log_line!("presentation mode=terminal downgrade={reason}");
}

struct Session {
    source: registry::Selection,
    live: Option<live::Live>,
    deadline: Option<Instant>,
}

fn run_terminal(args: &Args, fd: i32, session: Session) -> Result<(), &'static str> {
    if fd < 0 { return Err("terminal eventfd unavailable"); }
    let mut live = match session.live {
        Some(live) => live,
        None => live::Live::start(session.source)?,
    };
    log_line!("fps-overlay terminal pid={} binderPoolStarts={}", std::process::id(), binder::pool_starts());
    // A late downgrade must not restart a timed run.
    let deadline = session.deadline.or_else(|| {
        (args.hold_secs != 0).then(|| Instant::now() + Duration::from_secs(args.hold_secs))
    });
    while !STOP.load(Ordering::SeqCst) && !live.stopped && !live.provider_disabled() {
        live.update(true, args.verbose, args.decimal);
        if STOP.load(Ordering::SeqCst) { break; }
        let now = Instant::now();
        if live.stopped || live.provider_disabled() || deadline.is_some_and(|end| end <= now) { break; }
        let timeout = deadline.into_iter().chain(live.next()).min().map_or(-1, |at| {
            at.saturating_duration_since(now).as_nanos().div_ceil(1_000_000).min(i32::MAX as u128) as i32
        });
        let mut pfd = ffi::PollFd { fd, events: libc::POLLIN, revents: 0 };
        let timeout = dumpsys::reap_timeout(timeout);
        let rc = unsafe { ffi::poll(&mut pfd, 1, timeout) };
        if rc < 0 && std::io::Error::last_os_error().kind() == std::io::ErrorKind::Interrupted { continue; }
        if rc < 0 || pfd.revents & (libc::POLLERR | libc::POLLHUP | libc::POLLNVAL) != 0 {
            return Err("terminal eventfd poll failed");
        }
        if rc > 0 {
            let mut counter = 0u64;
            unsafe { ffi::read(fd, (&mut counter as *mut u64).cast(), 8); }
        }
    }
    let failed = live.stopped || live.provider_disabled();
    drop(live);
    WAKE_FD.store(-1, Ordering::SeqCst);
    if failed { return Err("terminal session stopped"); }
    log_line!("terminal exiting cleanly");
    Ok(())
}

#[cfg(feature = "graphics")]
fn run_overlay(args: &Args, selection: backend::Selection, wake_fd: i32, session: &mut Session) -> Result<(), String> {
    for run in 1..=args.stress_runs {
        if STOP.load(Ordering::SeqCst) { break; }
        run_layer(args, &selection, wake_fd, session)?;
        if STOP.load(Ordering::SeqCst) { break; }
        if args.stress_runs > 1 {
            registry::check_native()?;
            log_line!("stress run={run}/{} detached=true drained=true", args.stress_runs);
        }
    }
    Ok(())
}

#[cfg(feature = "graphics")]
fn run_layer(args: &Args, selection: &backend::Selection, wake_fd: i32, session: &mut Session) -> Result<(), String> {
    let attach_mode = selection.mode;
    let live = &mut session.live;
    let ver = unsafe { ffi::fpsi_version() };
    let uid = unsafe { ffi::getuid() };
    let pid = unsafe { ffi::getpid() };
    let starts = binder::pool_starts();
    let (mut dw, mut dh, mut o) = (0, 0, 0);
    let drc = unsafe { ffi::fpsi_display_size(&mut dw, &mut dh, &mut o) };
    if drc != 0 || dw <= 0 || dh <= 0 { return Err(format!("display: rc={drc} {dw}x{dh}")); }
    log_line!("fps-overlay {} shimVersion={} pid={} uid={}", env!("CARGO_PKG_VERSION"), ver, pid, uid);
    log_line!("binderPoolStarts={}", starts);
    log_line!("display={}x{} orientation={}", dw, dh, o);

    let (density, density_src) = read_density();
    log_line!("density={} source={}", density, density_src);

    // Buffer/layer geometry derives from density (docs/research/rendering.md): cell
    // size = round(56*density); pill is 4 cells wide, circle 1 cell.
    let cell = render::cell_size(density).max(1);
    let (w, h) = if args.pill { ((4 * cell) as i32, cell as i32) } else { (cell as i32, cell as i32) };

    // Start position: state file (if --state), then --x/--y overrides, then clamp (in Model::new).
    let mut start_x = 40f32;
    let mut start_y = 300f32;
    if let Some(sp) = &args.state {
        match model::load_state(std::path::Path::new(sp)) {
            Some((sx, sy)) => { start_x = sx; start_y = sy; log_line!("state loaded ({},{})", sx, sy); }
            None => log_line!("state missing/corrupt; using default (40,300)"),
        }
    }
    if let Some(x) = args.x { start_x = x; }
    if let Some(y) = args.y { start_y = y; }
    let mut mdl = model::Model::new(start_x, start_y, w as f32, h as f32, dw as f32, dh as f32, render::slop_px(density));
    start_x = mdl.x; start_y = mdl.y;

    let text_renderer = render::TextRenderer::load_default();
    match &text_renderer {
        Some(tr) => log_line!("font={} numPx={} labelPx={} h0={} hH={}", tr.source(), render::num_px(density), render::label_px(density), tr.glyph_height('0', render::num_px(density)), tr.glyph_height('H', render::label_px(density))),
        None => log_line!("WARN no system font found; shapes only"),
    }
    let mut img = render_current(args.pill, w as u32, h as u32, &args.text, render::NUM_COLOR, args.caption(), ["--", "--", "--"], density, &text_renderer);
    let name = touch::NAME.as_ptr().cast();
    let mut layer = unsafe { ffi::fpsi_layer_create(w, h, name, start_x, start_y) };
    if layer.is_null() {
        return Err(format!("create: no layer for {w}x{h}"));
    }
    log_line!("mode={} buffer={}x{} pos=({},{})", if args.pill { "pill" } else { "circle" }, w, h, start_x, start_y);

    // Wake eventfd (EFD_NONBLOCK|EFD_CLOEXEC): shim writes u64 1 per freed buffer.
    if wake_fd < 0 {
        log_line!("WARN wake eventfd creation failed; buffer-release wakeups disabled (timeout retry only)");
    }
    if wake_fd >= 0 {
        unsafe { ffi::fpsi_layer_set_wake_fd(layer, wake_fd) };
    }
    let drain_wake = |fd: i32| {
        if fd < 0 { return; }
        let mut buf = [0u8; 64];
        loop {
            let n = unsafe { ffi::read(fd, buf.as_mut_ptr() as *mut c_void, buf.len()) };
            if n <= 0 { break; }
        }
    };

    let mut presented = 0u32;
    let mut skipped = 0u32;
    let mut pending = false;

    // An ambiguous input transaction must never leave the old layer as
    // an invisible target. Drop both handles and wait for dispatcher removal
    // before creating a fresh surface with no associated channel.
    let recover = |layer: &mut *mut ffi::fpsi_layer, channel: &mut Option<touch::Channel>,
                   mdl: &mut model::Model, pixels: &[u32], reason: &str| -> Result<(), String> {
        mdl.on_cancel();
        let old = std::mem::replace(layer, std::ptr::null_mut());
        let removed = channel.take().map(|ch| ch.detach(old));
        let destroyed = unsafe { ffi::fpsi_layer_destroy_checked(old) };
        // Binder status alone cannot establish removal. Inspect both lists
        // even if destruction failed; never recreate on a failed drain.
        let gone = dispatcher::verify(touch::NAME.to_str().unwrap(), None);
        if destroyed != 0 || !gone {
            return Err(format!("input cleanup unconfirmed: {reason}; remove={removed:?} destroy={destroyed}"));
        }
        let detail = removed.map(|rc| format!(", detach={rc}")).unwrap_or_default();
        log_line!("WARN draw-only: {reason}; old target removed{detail}");
        *layer = unsafe { ffi::fpsi_layer_create(w, h, name, mdl.x, mdl.y) };
        if layer.is_null() { return Err("draw-only recreation failed".into()); }
        unsafe { ffi::fpsi_layer_set_wake_fd(*layer, wake_fd) };
        let rc = unsafe { ffi::fpsi_layer_present(*layer, pixels.as_ptr(), pixels.len()) };
        if rc != 0 { return Err(format!("draw-only presentation failed: {rc}")); }
        log_line!("presentation mode=draw-only downgrade={reason}");
        Ok(())
    };
    let mut channel = None;

    // First present (retry briefly on skip). A fatal rc breaks to ordered
    // teardown instead of process::exit (which would skip layer/input cleanup).
    let mut failure = None;
    for _ in 0..200 {
        if STOP.load(Ordering::SeqCst) { break; }
        let rc = unsafe { ffi::fpsi_layer_present(layer, img.px.as_ptr(), img.px.len()) };
        if rc == 0 { presented += 1; break; }
        if rc != 1 {
            failure = Some(format!("first present: rc={rc}"));
            break;
        }
        skipped += 1;
        std::thread::sleep(Duration::from_millis(50));
    }
    if presented == 0 && failure.is_none() && !STOP.load(Ordering::SeqCst) {
        // Never gave up silently: the event loop keeps retrying via pending.
        log_line!("WARN first present never succeeded after retries; event loop will keep retrying");
        pending = true;
    }

    if args.stress > 0 && failure.is_none() {
        // Burst with cycling solid colors; retry on wake. Final color must win.
        let palette: [u32; 3] = [0xFF0000FF, 0xFF00FF00, 0xFFFF0000]; // R,G,B (RGBA LE)
        let mut progress = Instant::now();
        while presented < args.stress && !STOP.load(Ordering::Relaxed) {
            if progress.elapsed() >= Duration::from_secs(3) { break; }
            img.px.fill(palette[(presented as usize) % 3]);
            let rc = unsafe { ffi::fpsi_layer_present(layer, img.px.as_ptr(), img.px.len()) };
            if rc == 0 { presented += 1; progress = Instant::now(); }
            else if rc == 1 {
                skipped += 1;
                if wake_fd >= 0 {
                    let mut pfd = ffi::PollFd { fd: wake_fd, events: libc::POLLIN as i16, revents: 0 };
                    unsafe { ffi::poll(&mut pfd, 1, 100) };
                    drain_wake(wake_fd);
                } else { std::thread::sleep(Duration::from_millis(10)); }
            } else {
                failure = Some(format!("stress present rc={rc}"));
                break;
            }
        }
        if presented == args.stress {
            let last_name = if presented == 1 { "initial" } else {
                ["red", "green", "blue"][(presented - 1) as usize % 3]
            };
            log_line!("stress presented={} skipped={} finalColor={}", presented, skipped, last_name);
            pending = false;
        } else if failure.is_none() && !STOP.load(Ordering::SeqCst) {
            failure = Some(format!("stress incomplete: {presented}/{}", args.stress));
        }
    }

    let mut unavailable = fps::FpsState::default();
    unavailable.set_unavailable();
    if !args.synthetic && args.stress == 0 && failure.is_none() && !STOP.load(Ordering::SeqCst) {
        *live = live::Live::start(session.source).map_err(|reason| log_line!("live unavailable: {reason}")).ok();
    }

    // Only the first successful submission (or the completed stress burst)
    // enables input. Never reattach after an intentional draw-only recovery.
    let attach = |layer: &mut *mut ffi::fpsi_layer, channel: &mut Option<touch::Channel>,
                  mdl: &mut model::Model, pixels: &[u32], rotation| -> Result<(), String> {
        if STOP.load(Ordering::SeqCst) { return Ok(()); }
        if attach_mode == AttachMode::DrawOnly {
            log_line!("presentation mode=draw-only downgrade={}", selection.downgrade.as_deref().unwrap_or("none"));
            return Ok(());
        }
        let region = dispatcher::Region { x: mdl.x, y: mdl.y, width:w, height:h,
            display_width:mdl.disp_w as i32, display_height:mdl.disp_h as i32, rotation };
        match touch::Channel::open(*layer, attach_mode, region) {
            Ok(ch) => {
                *channel = Some(ch);
                log_line!("presentation mode=full downgrade=none");
            }
            Err(reason) => return recover(layer, channel, mdl, pixels, &reason),
        }
        Ok(())
    };
    if failure.is_none() && presented > 0 {
        failure = attach(&mut layer, &mut channel, &mut mdl, &img.px, o).err();
    }

    log_line!("event loop hold={}s input={}", args.hold_secs, channel.is_some());
    let deadline = if args.hold_secs > 0 || args.stress_runs > 1 {
        // checked_add: parse already bounds the value, this is belt-and-braces
        // so a huge hold can never panic/abort here.
        Some(Instant::now().checked_add(Duration::from_secs(args.hold_secs))
            .unwrap_or_else(|| Instant::now() + Duration::from_secs(MAX_HOLD_SECS)))
    } else { None };
    session.deadline = deadline;
    let mut wakeups: u64 = 0;
    const SYNTH_VALUES: [f32; 6] = [30.0, 45.0, 59.0, 60.0, 90.0, 120.0];
    let mut synth_idx: usize = 0;
    let mut next_tick = Instant::now() + Duration::from_millis(500);
    let mut next_display_at = Instant::now() + DISPLAY_REFRESH_INTERVAL;
    // Redraw only when the content key
    // (mode, text, color, labels) changes.
    let mut last_key: Option<(bool, String, u32, bool, String, String, String)> =
        Some((args.pill, args.text.clone(), render::NUM_COLOR, args.labels, "--".to_string(), "--".to_string(), "--".to_string()));
    while !STOP.load(Ordering::SeqCst) && failure.is_none() {
        if args.synthetic && Instant::now() >= next_tick {
            let v = SYNTH_VALUES[synth_idx % SYNTH_VALUES.len()];
            synth_idx += 1;
            let txt = fps::fmt_fps(v, args.decimal);
            let color = if args.color { fps_color(v) } else { render::NUM_COLOR };
            let key = (args.pill, txt.clone(), color, args.labels, "--".to_string(), "--".to_string(), "--".to_string());
            if last_key.as_ref() != Some(&key) {
                img = render_current(args.pill, w as u32, h as u32, &txt, color, args.caption(), ["--", "--", "--"], density, &text_renderer);
                pending = true;
                last_key = Some(key);
            }
            next_tick = Instant::now() + Duration::from_millis(500);
        }
        if !args.synthetic && args.stress == 0 {
            if let Some(live) = live.as_mut() { live.update(false, args.verbose, args.decimal); }
            if STOP.load(Ordering::SeqCst) { break; }
            let state = live.as_ref().map_or(&unavailable, |live| live.state());
            let (txt, color, stats) = live_texts(state, args.decimal, args.color);
            let key = (args.pill, txt.clone(), color, args.labels, stats[0].clone(), stats[1].clone(), stats[2].clone());
            if last_key.as_ref() != Some(&key) {
                img = render_current(args.pill, w as u32, h as u32, &txt, color, args.caption(),
                    [stats[0].as_str(), stats[1].as_str(), stats[2].as_str()], density, &text_renderer);
                pending = true;
                last_key = Some(key);
            }
        }
        let now = Instant::now();
        let ms_to_deadline: Option<i64> = match deadline {
            Some(d) => {
                if now >= d { break; }
                Some((d - now).as_millis() as i64)
            }
            None => None,
        };
        // Synthetic mode ignores binder timers because the binder/poller
        // handlers are deliberately disabled in that mode.
        let ms_to_timer = next_timer_delay_ms(
            args.synthetic, now, next_tick, live.as_ref().and_then(|l| l.next()), next_display_at,
        );
        let timeout = dumpsys::reap_timeout(poll_timeout_ms(pending, ms_to_deadline, ms_to_timer));
        let mut fds: Vec<ffi::PollFd> = Vec::new();
        if wake_fd >= 0 { fds.push(ffi::PollFd { fd: wake_fd, events: libc::POLLIN as i16, revents: 0 }); }
        let result = (|| -> std::io::Result<touch::Changes> {
            let mut timeout = timeout;
            if let Some(ch) = &channel {
                let (fd, bounded) = ch.poll(timeout)?;
                timeout = bounded;
                fds.push(fd);
            }
            let pr = unsafe { ffi::poll(fds.as_mut_ptr(), fds.len() as u64, timeout) };
            if pr < 0 {
                let err = std::io::Error::last_os_error();
                if err.kind() != std::io::ErrorKind::Interrupted { return Err(err); }
            }
            if Instant::now() >= next_display_at {
                next_display_at = Instant::now() + DISPLAY_REFRESH_INTERVAL;
                refresh_display_size(layer, &mut mdl, &mut dw, &mut dh, &mut o)?;
            }
            if pr <= 0 { return Ok(Default::default()); }
            wakeups += 1;
            if wake_fd >= 0 {
                let events = fds[0].revents;
                if events & (libc::POLLHUP | libc::POLLERR | libc::POLLNVAL) != 0 {
                    return Err(std::io::Error::other("wake descriptor failed"));
                }
                if events & libc::POLLIN != 0 { drain_wake(wake_fd); }
            }
            let Some(ch) = &mut channel else { return Ok(Default::default()) };
            let changes = ch.service(fds.last().unwrap().revents, &mut mdl, |mdl| {
                refresh_display_size(layer, mdl, &mut dw, &mut dh, &mut o)
            })?;
            if changes.moved {
                let rc = unsafe { ffi::fpsi_layer_move(layer, mdl.x, mdl.y) };
                if rc != 0 { return Err(std::io::Error::other(format!("layer move rc={rc}"))); }
            }
            Ok(changes)
        })();
        match result {
            Ok(changes) if changes.save => {
                if let Some(sp) = &args.state {
                    match model::save_state_atomic(std::path::Path::new(sp), mdl.x, mdl.y) {
                        Ok(()) => log_line!("state saved ({},{})", mdl.x, mdl.y),
                        Err(e) => log_line!("WARN state save failed: {e}"),
                    }
                }
            }
            Ok(_) => {}
            Err(err) => {
                if channel.is_none() { failure = Some(err.to_string()); break; }
                if let Err(e) = recover(&mut layer, &mut channel, &mut mdl, &img.px, &err.to_string()) {
                    failure = Some(e);
                    break;
                }
                pending = false;
                presented += 1;
            }
        }
        if pending {
            let rc = unsafe { ffi::fpsi_layer_present(layer, img.px.as_ptr(), img.px.len()) };
            if rc == 0 {
                pending = false;
                presented += 1;
                if presented == 1 {
                    failure = attach(&mut layer, &mut channel, &mut mdl, &img.px, o).err();
                }
            } else if rc == 1 { skipped += 1; }
            else { failure = Some(format!("present: rc={rc}")); }
        }
    }
    log_line!("loop done presented={} skipped={} wakeups={}", presented, skipped, wakeups);
    // A detach failure can still require the live session in terminal mode.
    if let Some(ch) = channel {
        let rc = ch.detach(layer);
        if rc != 0 { failure.get_or_insert_with(|| format!("input detach: rc={rc}")); }
    }
    // Disable shim callback writes synchronously before layer destruction.
    if wake_fd >= 0 { unsafe { ffi::fpsi_layer_set_wake_fd(layer, -1) }; }
    if args.stress > 0 && !layer.is_null() {
        let rc = unsafe { ffi::fpsi_layer_destroy_checked(layer) };
        if rc != 0 { failure.get_or_insert_with(|| format!("detach: rc={rc}")); }
    } else {
        unsafe { ffi::fpsi_layer_destroy(layer) };
    }
    // Preserve the last displayed position even on runtime failure. Never
    // overwrite a good state file if startup submitted no frames.
    if let Some(sp) = args.state.as_ref().filter(|_| presented != 0) {
        match model::save_state_atomic(std::path::Path::new(sp), mdl.x, mdl.y) {
            Ok(()) => log_line!("state saved on exit ({},{})", mdl.x, mdl.y),
            Err(e) => log_line!("WARN state save failed: {}", e),
        }
    }
    if let Some(reason) = failure { return Err(reason); }
    drop(live.take());
    log_line!("exiting cleanly pos=({},{})", mdl.x, mdl.y);
    Ok(())
}

#[cfg(test)]
#[test]
fn terminal_cli() {
    let run = |v: &[&str]| parse_args_from(v.iter().map(|s| s.to_string()));
    assert!(run(&["--terminal", "--stats", "--decimal"]).unwrap().terminal);
    assert!(run(&["--synthetic", "--terminal"]).is_err());
    assert!(run(&["--terminal", "--stress-frames", "3"]).is_err());
    assert!(run(&["--terminal", "--state", "FILE"]).is_err());
}

#[cfg(test)]
#[test]
fn layer_metric_is_explicit_and_cannot_be_hidden_or_simulated() {
    let parse = |v: &[&str]| parse_args_from(v.iter().map(|s| s.to_string()));
    assert!(!parse(&["--terminal"]).unwrap().layer_fps);
    assert!(parse(&["--terminal", "--layer-fps", "--stats"]).unwrap().layer_fps);
    for flag in ["--synthetic", "--no-label", "--compat"] {
        assert!(parse(&[flag, "--layer-fps"]).is_err());
    }
    for flag in ["--text", "--stress-frames", "--stress-runs"] {
        assert!(parse(&["--layer-fps", flag, "1"]).is_err());
    }
    #[cfg(feature = "graphics")]
    {
        assert_eq!(parse(&["--layer-fps"]).unwrap().caption(), Some("layer FPS"));
        assert_eq!(parse(&["--layer-fps", "--stats"]).unwrap().caption(), Some("layer FPS"));
        assert!(!parse(&["--text", "--layer-fps"]).unwrap().layer_fps);
    }
}

#[cfg(all(test, feature = "graphics"))]
mod tests {
    use super::parse_wm_density_dpi;
    #[test]
    fn wm_density_prefers_override() {
        let s = "Physical density: 480\nOverride density: 356\n";
        assert_eq!(parse_wm_density_dpi(s), Some(356));
        let s2 = "Physical density: 480\n";
        assert_eq!(parse_wm_density_dpi(s2), Some(480));
        assert_eq!(parse_wm_density_dpi("garbage\n"), None);
        assert_eq!(parse_wm_density_dpi(""), None);
    }
    #[test]
    fn cli_edge_cases_exit2() {
        use super::parse_args_from;
        let run = |v: &[&str]| parse_args_from(v.iter().map(|s| s.to_string()));
        assert!(run(&["--x"]).is_err(), "missing value");
        assert!(run(&["--x", "abc"]).is_err(), "non-numeric");
        assert!(run(&["--bogus"]).is_err(), "unknown option");
        assert!(run(&["--mode"]).is_err(), "flag at end missing arg");
        assert!(run(&["--mode", "bogus"]).is_err(), "invalid mode");
        assert!(run(&["positional"]).is_err(), "positional unknown");
        // negative numbers are values, accepted (clamped later by model)
        let a = run(&["--x", "-5", "--y", "-10"]).expect("negatives ok");
        assert_eq!(a.x, Some(-5.0));
        assert_eq!(a.y, Some(-10.0));
        let a = run(&["--mode", "pill", "--state", "/tmp/s.txt"]).expect("valid");
        assert!(a.pill && a.state.as_deref() == Some("/tmp/s.txt"));
    }
    #[test]
    fn pollhup_on_socketpair_peer_close() {
        // Host check: close peer -> poll reports POLLHUP -> clean-exit predicate.
        let mut sv = [0i32; 2];
        let rc = unsafe { super::ffi::socketpair(libc::AF_UNIX, libc::SOCK_SEQPACKET, 0, sv.as_mut_ptr()) };
        assert_eq!(rc, 0);
        unsafe { super::ffi::close(sv[1]) };
        let mut pfd = super::ffi::PollFd { fd: sv[0], events: libc::POLLIN as i16, revents: 0 };
        let pr = unsafe { super::ffi::poll(&mut pfd, 1, 2000) };
        assert!(pr > 0, "poll must return after peer close");
        assert_ne!(pfd.revents & libc::POLLHUP as i16, 0, "POLLHUP expected, got {:#x}", pfd.revents);
        unsafe { super::ffi::close(sv[0]) };
    }
    #[test]
    fn poll_timeout_exact_not_capped() {
        use super::poll_timeout_ms;
        // Synthetic tick 500 ms away, no hold deadline: must wait full 500,
        // not stall forever (-1) and not wake at a 250 ms cap.
        assert_eq!(poll_timeout_ms(false, None, Some(500)), 500);
        // Nearest deadline wins.
        assert_eq!(poll_timeout_ms(false, Some(60_000), Some(500)), 500);
        assert_eq!(poll_timeout_ms(false, Some(300), None), 300);
        // Nothing pending: block indefinitely.
        assert_eq!(poll_timeout_ms(false, None, None), -1);
        // Pending frame retries promptly, capped at 50 ms.
        assert_eq!(poll_timeout_ms(true, None, None), 50);
        assert_eq!(poll_timeout_ms(true, Some(60_000), Some(500)), 50);
        // Tick already due: no busy-wait below 0.
        assert_eq!(poll_timeout_ms(false, None, Some(0)), 0);
    }
    #[test]
    fn synthetic_timer_ignores_expired_binder_timers() {
        use super::next_timer_delay_ms;
        use std::time::{Duration, Instant};
        let now = Instant::now();
        let due = now - Duration::from_secs(1);
        assert_eq!(
            next_timer_delay_ms(true, now, now + Duration::from_millis(500), Some(due), now + Duration::from_secs(1)),
            Some(500),
            "synthetic polling should wake for its next render tick, not stale binder timers"
        );
        assert_eq!(
            next_timer_delay_ms(false, now, now + Duration::from_secs(5), Some(due), now + Duration::from_secs(1)),
            Some(0),
            "live mode must still service an expired retry immediately"
        );
        assert_eq!(
            next_timer_delay_ms(false, now, now + Duration::from_secs(5), None, now + Duration::from_millis(500)),
            Some(500),
            "an idle overlay must still refresh its display bounds"
        );
        assert_eq!(
            next_timer_delay_ms(true, now, now + Duration::from_secs(5), None, now),
            Some(0),
            "display changes must also be handled in synthetic mode"
        );
    }
    #[test]
    fn passive_cli_needs_no_loaded_shim() {
        let parse = |args: &[&str]| super::parse_args_from(args.iter().map(|s| s.to_string()));
        assert!(parse(&["--compat"]).unwrap().compat);
        assert!(parse(&["--compat", "--synthetic"]).is_err());
        assert!(parse(&["--terminal", "--experimental"]).is_err());
        assert_eq!(unsafe { super::ffi::fpsi_version() }, 0);
    }
    #[test]
    fn cli_spec_flags() {
        use super::parse_args_from;
        let run = |v: &[&str]| parse_args_from(v.iter().map(|s| s.to_string()));
        let a = run(&["--stats"]).expect("--stats");
        assert!(a.pill, "--stats selects the 4-cell pill");
        let a = run(&["--color", "--no-label", "--decimal"]).expect("spec flags");
        assert!(a.color && !a.labels && a.decimal);
        let a = run(&[]).expect("defaults");
        assert!(!a.pill && !a.color && a.labels && a.hold_secs == 0, "defaults: circle, no color, labels on, run-until-signal");
    }
    #[test]
    fn cli_rejects_nonfinite_and_huge_hold() {
        use super::parse_args_from;
        let run = |v: &[&str]| parse_args_from(v.iter().map(|s| s.to_string()));
        assert!(run(&["--x", "nan"]).is_err(), "NaN x rejected");
        assert!(run(&["--y", "inf"]).is_err(), "inf y rejected");
        assert!(run(&["--x", "-inf"]).is_err(), "-inf x rejected");
        assert!(run(&["--hold-secs", "18446744073709551615"]).is_err(), "overflow hold rejected");
        assert!(run(&["--hold-secs", "315360001"]).is_err(), "over-max hold rejected");
        assert!(run(&["--hold-secs", "315360000"]).is_ok(), "max hold accepted");
    }
    #[test]
    fn cli_help_is_flag_token_not_value() {
        use super::parse_args_from;
        let run = |v: &[&str]| parse_args_from(v.iter().map(|s| s.to_string()));
        assert!(run(&["--help"]).expect("help").help);
        assert!(run(&["-h"]).expect("-h").help);
        let a = run(&["--text", "-h"]).expect("--text -h");
        assert!(!a.help && a.text == "-h", "-h consumed as a value, not help");
    }
    #[test]
    fn wake_eventfd_is_valid() {
        // Guards the EFD_CLOEXEC flag value: 2048|1048576 fails EINVAL on-device.
        let fd = super::make_wake_fd();
        assert!(fd >= 0, "eventfd creation must succeed, got {}", fd);
        unsafe { super::ffi::close(fd) };
    }
    #[test]
    fn fps_color_rgba_byte_order() {
        let rgb = |c: u32| (c & 0xFF, (c >> 8) & 0xFF, (c >> 16) & 0xFF, (c >> 24) & 0xFF);
        assert_eq!(rgb(super::fps_color(55.0)), (0x4C, 0xAF, 0x50, 0xFF));
        assert_eq!(rgb(super::fps_color(120.0)), (0x4C, 0xAF, 0x50, 0xFF));
        assert_eq!(rgb(super::fps_color(30.0)), (0xFF, 0xC1, 0x07, 0xFF));
        assert_eq!(rgb(super::fps_color(54.9)), (0xFF, 0xC1, 0x07, 0xFF));
        assert_eq!(rgb(super::fps_color(29.9)), (0xF4, 0x43, 0x36, 0xFF));
        assert_eq!(rgb(super::fps_color(1.0)), (0xF4, 0x43, 0x36, 0xFF));
    }
    #[test]
    fn cli_verbose_flag() {
        use super::parse_args_from;
        let run = |v: &[&str]| parse_args_from(v.iter().map(|s| s.to_string()));
        assert!(!run(&[]).expect("default").verbose);
        assert!(run(&["--verbose"]).expect("--verbose").verbose);
    }
    #[test]
    fn window_info_profile_table() {
        use super::{select_attach_mode, AttachMode};
        assert_eq!(
            select_attach_mode("Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys", false, None),
            Ok(AttachMode::ProfileTranssion16)
        );
        assert_eq!(
            select_attach_mode("OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys", false, None),
            Ok(AttachMode::ProfileColorOs16)
        );
        assert_eq!(
            select_attach_mode("Unknown/Device:16/TEST:user/release-keys", false, None),
            Ok(AttachMode::AutoElfThenParcel)
        );
        assert_eq!(
            select_attach_mode("Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys", true, None),
            Ok(AttachMode::DrawOnly)
        );
        assert_eq!(
            select_attach_mode("Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys", false, Some("elf")),
            Ok(AttachMode::ForceElf)
        );
        assert_eq!(
            select_attach_mode("Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys", false, Some("parcel")),
            Ok(AttachMode::ForceParcel)
        );
        assert!(select_attach_mode("Unknown/Device", false, Some("invalid")).is_err());
    }
}
