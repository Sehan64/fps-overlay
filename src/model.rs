// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Pure overlay model: drag/clamp/state (no FFI, no I/O except state file).
//! `on_touch` takes LOGICAL coordinates (after packet-transform conversion).
use std::io::{Read, Write};
use std::os::unix::fs::OpenOptionsExt;
use std::path::Path;

#[derive(Clone, Debug)]
pub struct Model {
    pub x: f32,
    pub y: f32,
    pub w: f32,
    pub h: f32,
    pub disp_w: f32,
    pub disp_h: f32,
    pub slop: f32,
    dragging: bool,
    moved: bool,
    down_x: f32,
    down_y: f32,
    start_x: f32,
    start_y: f32,
    active_pointer: Option<i32>,
}

impl Model {
    pub fn new(x: f32, y: f32, w: f32, h: f32, disp_w: f32, disp_h: f32, slop: f32) -> Self {
        let mut m = Model {
            x, y, w, h, disp_w, disp_h, slop,
            dragging: false, moved: false, down_x: 0.0, down_y: 0.0,
            start_x: x, start_y: y, active_pointer: None,
        };
        let (cx, cy) = m.clamp(x, y);
        m.x = cx; m.y = cy;
        m
    }

    pub fn clamp(&self, x: f32, y: f32) -> (f32, f32) {
        let max_x = (self.disp_w - self.w).max(0.0);
        let max_y = (self.disp_h - self.h).max(0.0);
        // Defense in depth: non-finite input (NaN from a corrupt packet/state)
        // must never reach the shim; f32::clamp propagates NaN.
        let x = if x.is_finite() { x } else { 0.0 };
        let y = if y.is_finite() { y } else { 0.0 };
        (x.clamp(0.0, max_x), y.clamp(0.0, max_y))
    }

    pub fn active_pointer(&self) -> Option<i32> { self.active_pointer }
    /// Refresh logical bounds independently of touch, so a rotated display
    /// cannot strand the overlay outside its new visible area.
    pub fn resize_display(&mut self, w: f32, h: f32) -> Option<(f32, f32)> {
        if !w.is_finite() || !h.is_finite() || w <= 0.0 || h <= 0.0 {
            return None;
        }
        if (self.disp_w, self.disp_h) == (w, h) { return None; }
        self.end_drag(); // the old gesture used a different coordinate space
        self.disp_w = w;
        self.disp_h = h;
        let pos = self.clamp(self.x, self.y);
        if pos == (self.x, self.y) { return None; }
        (self.x, self.y) = pos;
        Some(pos)
    }

    pub fn on_down(&mut self, pointer_id: i32, lx: f32, ly: f32) {
        self.down_x = lx; self.down_y = ly;
        self.start_x = self.x; self.start_y = self.y;
        self.dragging = true; self.moved = false;
        self.active_pointer = Some(pointer_id);
    }

    /// Move with coordinates already resolved for the active pointer
    /// (caller picks them out of a multi-pointer packet). Returns
    /// Some(new_pos) when the drag takes effect (past slop).
    pub fn on_move_active(&mut self, lx: f32, ly: f32) -> Option<(f32, f32)> {
        if !self.dragging || self.active_pointer.is_none() { return None; }
        if !lx.is_finite() || !ly.is_finite() { return None; }
        let dx = lx - self.down_x;
        let dy = ly - self.down_y;
        if !self.moved && (dx * dx + dy * dy).sqrt() < self.slop {
            return None;
        }
        self.moved = true;
        let (nx, ny) = self.clamp(self.start_x + dx, self.start_y + dy);
        self.x = nx; self.y = ny;
        Some((nx, ny))
    }

    /// Move tagged with a pointer id: ignored unless it is the active pointer.
    #[allow(dead_code)] // exercised by unit tests; main uses on_move_active
    pub fn on_move(&mut self, pointer_id: i32, lx: f32, ly: f32) -> Option<(f32, f32)> {
        if self.active_pointer != Some(pointer_id) { return None; }
        self.on_move_active(lx, ly)
    }

    /// The lift can carry the last part of a swipe. Only update an existing
    /// drag: a tap or another finger lifting must never initiate movement.
    pub fn lift_at(&mut self, pointer_id: i32, x: f32, y: f32) -> bool {
        if self.moved && self.active_pointer == Some(pointer_id) {
            self.on_move_active(x, y);
        }
        self.on_pointer_up(pointer_id)
    }

    /// End the drag if `pointer_id` is the active pointer (ACTION_UP or
    /// ACTION_POINTER_UP of the active finger). Returns true if the drag
    /// actually moved (caller saves state then). A non-active pointer
    /// lifting never ends the drag, and moves from other pointers after
    /// the active finger lifts are ignored (active_pointer is cleared).
    pub fn on_pointer_up(&mut self, pointer_id: i32) -> bool {
        if self.active_pointer != Some(pointer_id) { return false; }
        self.end_drag()
    }

    /// ACTION_CANCEL: end any drag regardless of pointer.
    pub fn on_cancel(&mut self) -> bool { self.end_drag() }

    /// Back-compat final-UP without an id (tests); prefer on_pointer_up.
    #[allow(dead_code)]
    pub fn on_up(&mut self) -> bool { self.end_drag() }

    fn end_drag(&mut self) -> bool {
        let m = self.moved;
        self.dragging = false; self.moved = false;
        self.active_pointer = None;
        m
    }

}

pub fn load_state(path: &Path) -> Option<(f32, f32)> {
    // Open before checking the file type, but never wait for a FIFO writer.
    let file = std::fs::OpenOptions::new().read(true)
        .custom_flags(libc::O_NONBLOCK | libc::O_NOFOLLOW | libc::O_NOCTTY)
        .open(path).ok()?;
    const LIMIT: u64 = 256; // Ample room for two decimal f32 coordinates.
    let meta = file.metadata().ok()?;
    if !meta.is_file() || meta.len() > LIMIT { return None; }
    // The file can grow after metadata(); reject a valid-looking prefix too.
    let mut text = String::new();
    file.take(LIMIT + 1).read_to_string(&mut text).ok()?;
    if text.len() as u64 > LIMIT { return None; }
    let mut it = text.split_whitespace();
    let x: f32 = it.next()?.parse().ok()?;
    let y: f32 = it.next()?.parse().ok()?;
    // Reject non-finite values ("nan"/"inf" parse as f32 but are corrupt here).
    if !x.is_finite() || !y.is_finite() { return None; }
    Some((x, y))
}

/// Atomic write: temp file in same dir + rename. Only call when --state given.
/// The temp name carries our pid and is opened with `create_new` (O_EXCL), so
/// a pre-planted symlink at the temp path is never followed/truncated (root
/// launches share /data/local/tmp with shell-uid writers). Mode 0600.
pub fn save_state_atomic(path: &Path, x: f32, y: f32) -> std::io::Result<()> {
    if !x.is_finite() || !y.is_finite() {
        return Err(std::io::Error::new(std::io::ErrorKind::InvalidInput, "non-finite position"));
    }
    let parent = path.parent().filter(|p| !p.as_os_str().is_empty()).unwrap_or(Path::new("."));
    let dir = std::fs::File::open(parent)?;
    for attempt in 0..100u32 {
        let tmp = path.with_extension(format!("tmp{}.{}", std::process::id(), attempt));
        let mut f = match std::fs::OpenOptions::new().write(true).create_new(true).mode(0o600).open(&tmp) {
            Ok(f) => f,
            Err(e) if e.kind() == std::io::ErrorKind::AlreadyExists => continue,
            Err(e) => return Err(e),
        };
        let result = (|| {
            writeln!(f, "{x} {y}")?;
            f.sync_all()?;
            drop(f);
            // A position rejected at startup must not turn an existing FIFO,
            // device, or symlink into a regular file on the first save.
            match std::fs::symlink_metadata(path) {
                Ok(meta) if !meta.is_file() => return Err(std::io::Error::new(
                    std::io::ErrorKind::InvalidInput, "state path is not a regular file")),
                Err(e) if e.kind() != std::io::ErrorKind::NotFound => return Err(e),
                _ => {}
            }
            std::fs::rename(&tmp, path)
        })();
        if let Err(e) = result {
            let _ = std::fs::remove_file(&tmp);
            return Err(e);
        }
        // The rename is already visible; sync the directory to persist it.
        return dir.sync_all();
    }
    Err(std::io::Error::new(std::io::ErrorKind::AlreadyExists, "no unique temp name"))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn mk() -> Model { Model::new(40.0, 300.0, 500.0, 125.0, 1224.0, 2720.0, 18.0) }

    #[test]
    fn slop_boundary() {
        let mut m = mk();
        m.on_down(0, 200.0, 360.0);
        // 17.9 along x: below slop, no move
        assert_eq!(m.on_move(0, 217.9, 360.0), None);
        // exactly 18.0: Java `hypot < slop` skip => 18.0 takes effect
        assert_eq!(m.on_move(0, 218.0, 360.0), Some((58.0, 300.0)));
        assert!(m.on_pointer_up(0));
    }

    #[test]
    fn slop_diagonal_exact() {
        let mut m = mk();
        m.on_down(0, 100.0, 100.0);
        // (10.8, 14.4) hypot == 18.0 (within f32 rounding)
        let r = m.on_move(0, 110.8, 114.4).expect("boundary must move");
        assert!((r.0 - 50.8).abs() < 0.01 && (r.1 - 314.4).abs() < 0.01, "got {:?}", r);
    }

    #[test]
    fn clamp_edges() {
        let mut m = mk();
        m.on_down(0, 200.0, 360.0);
        // far past bottom-right: clamp to (1224-500, 2720-125)
        assert_eq!(m.on_move(0, 5000.0, 9000.0), Some((724.0, 2595.0)));
        let mut m2 = mk();
        m2.on_down(0, 200.0, 360.0);
        assert_eq!(m2.on_move(0, -5000.0, -5000.0), Some((0.0, 0.0)));
    }

    #[test]
    fn rotation_recovers_overlay_without_a_touch() {
        let mut m = Model::new(1099.0, 2595.0, 125.0, 125.0, 1224.0, 2720.0, 18.0);
        assert_eq!(m.resize_display(2720.0, 1224.0), Some((1099.0, 1099.0)));
        assert_eq!(m.resize_display(2720.0, 1224.0), None);
        m.on_down(0, 1100.0, 1100.0);
        assert_eq!(m.resize_display(1224.0, 2720.0), None);
        assert_eq!(m.active_pointer(), None);
        assert_eq!(m.on_move_active(1100.0, 2000.0), None);
        // Draw-only overlays and overlays larger than the display also clamp.
        assert_eq!(m.resize_display(100.0, 100.0), Some((0.0, 0.0)));
        assert_eq!(m.resize_display(0.0, f32::NAN), None);
        assert_eq!((m.disp_w, m.disp_h), (100.0, 100.0));
    }

    #[test]
    fn tap_without_drag() {
        let mut m = mk();
        m.on_down(0, 200.0, 360.0);
        assert_eq!(m.on_move(0, 205.0, 365.0), None);
        assert!(!m.on_up(), "tap must not save state");
    }

    #[test]
    fn state_roundtrip_atomic() {
        let dir = std::env::temp_dir().join("fps_overlay_model_test");
        std::fs::create_dir_all(&dir).unwrap();
        let path = dir.join("state.txt");
        save_state_atomic(&path, 440.0, 590.0).unwrap();
        assert_eq!(load_state(&path), Some((440.0, 590.0)));
        // A fractional drag should survive a restart without losing precision.
        save_state_atomic(&path, 240.66699, 500.667).unwrap();
        assert!(save_state_atomic(&path, f32::NAN, 20.0).is_err());
        assert_eq!(load_state(&path), Some((240.66699, 500.667)));
        // temp file must not linger after successful rename
        let leftovers: Vec<_> = std::fs::read_dir(&dir).unwrap()
            .filter_map(|e| e.ok()).filter(|e| e.file_name().to_string_lossy().contains(".tmp")).collect();
        assert!(leftovers.is_empty(), "temp file must not linger: {:?}", leftovers);
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn state_rejects_oversized_files_even_with_valid_prefixes() {
        let dir = std::env::temp_dir().join(format!("fps_overlay_size_{}", std::process::id()));
        std::fs::create_dir(&dir).unwrap();
        let path = dir.join("state");
        let mut text = format!("{:<256}", "10 20.25\n");
        std::fs::write(&path, &text).unwrap();
        assert_eq!(load_state(&path), Some((10.0, 20.25)));
        text.push(' ');
        std::fs::write(&path, text).unwrap();
        let oversized = load_state(&path);
        std::fs::remove_dir_all(dir).unwrap();
        assert_eq!(oversized, None);
    }

    #[test]
    fn state_does_not_wait_for_a_fifo_writer_or_replace_the_fifo() {
        use std::os::unix::fs::FileTypeExt;
        use std::time::Duration;

        let path = std::env::temp_dir().join(format!("fps_overlay_fifo_{}", std::process::id()));
        let name = std::ffi::CString::new(path.as_os_str().as_encoded_bytes()).unwrap();
        assert_eq!(unsafe { libc::mkfifo(name.as_ptr(), 0o600) }, 0);
        let (tx, rx) = std::sync::mpsc::channel();
        let fifo = path.clone();
        let reader = std::thread::spawn(move || tx.send(load_state(&fifo)).unwrap());
        let result = rx.recv_timeout(Duration::from_secs(2));
        if result.is_err() {
            // If open regresses to blocking, release the reader before failing.
            let writer = std::fs::OpenOptions::new().read(true).write(true).open(&path).unwrap();
            std::fs::remove_file(&path).unwrap();
            drop(writer);
            reader.join().unwrap();
            panic!("state reader waited for a FIFO writer");
        }
        reader.join().unwrap();
        assert_eq!(result.unwrap(), None);
        let saved = save_state_atomic(&path, 10., 20.);
        let kind = path.metadata().unwrap().file_type();
        std::fs::remove_file(path).unwrap();
        assert!(saved.is_err() && kind.is_fifo());
    }

    #[test]
    fn state_does_not_follow_or_replace_symlinks() {
        let dir = std::env::temp_dir().join(format!("fps_overlay_link_{}", std::process::id()));
        std::fs::create_dir(&dir).unwrap();
        let path = dir.join("state");
        let target = dir.join("target");
        std::fs::write(&target, "42 96\n").unwrap();
        std::os::unix::fs::symlink(&target, &path).unwrap();
        let value = load_state(&path);
        let saved = save_state_atomic(&path, 10., 20.);
        let retained = path.is_symlink() && std::fs::read_to_string(target).unwrap() == "42 96\n";
        std::fs::remove_dir_all(dir).unwrap();
        assert_eq!(value, None);
        assert!(saved.is_err() && retained);
    }

    #[test]
    fn rejected_destination_removes_only_our_temp_file() {
        let pid = std::process::id();
        let dir = std::env::temp_dir().join(format!("fps_overlay_rename_test_{pid}"));
        std::fs::create_dir(&dir).unwrap();
        let path = dir.join("state");
        std::fs::create_dir(&path).unwrap(); // Can't replace a directory with a file.
        let existing = path.with_extension(format!("tmp{pid}.0"));
        std::fs::write(&existing, "untouched").unwrap();
        assert!(save_state_atomic(&path, 10.0, 20.0).is_err());
        assert_eq!(std::fs::read_to_string(&existing).unwrap(), "untouched");
        std::fs::remove_file(existing).unwrap();
        std::fs::remove_dir(path).unwrap();
        std::fs::remove_dir(dir).unwrap(); // Fails if an attempted save left debris.
    }

    #[test]
    fn multi_pointer_active_only() {
        let mut m = mk();
        m.on_down(7, 100.0, 360.0);
        // Second finger moves: ignored (not the active pointer).
        assert_eq!(m.on_move(9, 400.0, 360.0), None);
        // Active finger drags past slop.
        assert_eq!(m.on_move(7, 200.0, 360.0), Some((140.0, 300.0)));
        // Second finger lifting must not end the drag.
        assert!(!m.on_pointer_up(9));
        assert_eq!(m.active_pointer(), Some(7));
        // Active finger lifting ends it (moved -> save).
        assert!(m.on_pointer_up(7));
        assert_eq!(m.active_pointer(), None);
        // Remaining finger moving afterwards must not continue the old drag.
        assert_eq!(m.on_move(9, 500.0, 360.0), None);
        assert!(!m.on_pointer_up(9));
        assert_eq!((m.x, m.y), (140.0, 300.0));
    }

    #[test]
    fn nonfinite_state_rejected_and_clamped() {
        let dir = std::env::temp_dir().join("fps_overlay_model_nan_test");
        std::fs::create_dir_all(&dir).unwrap();
        let path = dir.join("state.txt");
        std::fs::write(&path, "nan 10\n").unwrap();
        assert_eq!(load_state(&path), None);
        std::fs::write(&path, "inf 10\n").unwrap();
        assert_eq!(load_state(&path), None);
        let _ = std::fs::remove_dir_all(&dir);
        let m = Model::new(f32::NAN, f32::INFINITY, 125.0, 125.0, 1224.0, 2720.0, 18.0);
        assert!(m.x.is_finite() && m.y.is_finite(), "clamp must sanitize non-finite");
    }

}
