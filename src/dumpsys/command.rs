// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Bounded capture for the native focus, display and input commands.
use std::io::{self, Read};
use std::os::fd::AsRawFd;
use std::process::{Child, Command, ExitStatus, Stdio};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Mutex;
use std::time::{Duration, Instant};

// Display/input, focus and layer polling can overlap. Reserve capacity before
// spawn so repeated failures can't accumulate unlimited processes.
const MAX_CHILDREN: usize = 4;
const REAP_GRACE: Duration = Duration::from_millis(10);
const REAP_POLL_MS: i32 = 100;

struct Children {
    active: usize,
    pending: Vec<Child>,
}

static CHILDREN: Mutex<Children> = Mutex::new(Children {
    active: 0,
    pending: Vec::new(),
});

fn reaped(child: &mut Child) -> bool {
    match child.try_wait() {
        Ok(status) => status.is_some(),
        // No longer our child. Never signal this potentially recycled pid.
        Err(err) => err.raw_os_error() == Some(libc::ECHILD),
    }
}

impl Children {
    fn sweep(&mut self) {
        self.pending.retain_mut(|child| !reaped(child));
    }
}

/// Check delayed exits before blocking in either main loop. Only shorten
/// the caller's poll timeout while a child still needs reaping. This needs
/// neither another capture nor a spare thread under resource pressure.
pub(crate) fn reap_timeout(timeout_ms: i32) -> i32 {
    let mut children = CHILDREN.lock().unwrap();
    children.sweep();
    if children.pending.is_empty() || (0..REAP_POLL_MS).contains(&timeout_ms) {
        timeout_ms
    } else {
        REAP_POLL_MS
    }
}

struct Slot(Option<Child>);

impl Slot {
    fn reserve() -> Option<Self> {
        let mut children = CHILDREN.lock().unwrap();
        children.sweep();
        if children.active + children.pending.len() >= MAX_CHILDREN {
            return None;
        }
        children.active += 1;
        Some(Self(None))
    }

    fn reap_after_signal(&mut self, mut child: Child) {
        let until = Instant::now() + REAP_GRACE;
        while !reaped(&mut child) {
            if Instant::now() >= until {
                self.0 = Some(child);
                break;
            }
            std::thread::sleep(Duration::from_millis(1));
        }
    }
}

impl Drop for Slot {
    fn drop(&mut self) {
        let mut children = CHILDREN.lock().unwrap();
        children.active -= 1;
        if let Some(child) = self.0.take() {
            children.pending.push(child);
            // A background dump may finish while terminal poll sleeps forever.
            drop(children);
            crate::wake_main();
        }
    }
}

/// Return only a complete reply and a known exit status. Keep nonzero status
/// separate from capture failure: a complete denial can disable future polls.
pub(super) fn capture(
    command: &mut Command,
    limit: usize,
    deadline: Instant,
    cancel: Option<&AtomicBool>,
) -> Option<(ExitStatus, Vec<u8>)> {
    let remaining = || {
        if cancel.is_some_and(|c| c.load(Ordering::SeqCst)) {
            return None;
        }
        deadline
            .checked_duration_since(Instant::now())
            .filter(|d| !d.is_zero())
    };
    remaining()?;
    let mut slot = Slot::reserve()?;
    remaining()?;
    let mut child = command
        .stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::null())
        .spawn()
        .ok()?;
    let result = collect(&mut child, limit, remaining);
    if result.is_none() && !reaped(&mut child) {
        // The reader is already closed. Don't wait for a writer holding the
        // pipe open, or for the utility to exit voluntarily after stdout EOF.
        let _ = child.kill();
        slot.reap_after_signal(child);
    }
    result
}

fn collect(
    child: &mut Child,
    limit: usize,
    remaining: impl Fn() -> Option<Duration>,
) -> Option<(ExitStatus, Vec<u8>)> {
    let mut out = child.stdout.take()?;
    let mut pipe = libc::pollfd {
        fd: out.as_raw_fd(),
        events: libc::POLLIN,
        revents: 0,
    };
    let mut bytes = Vec::new();
    let mut buf = [0u8; 8192];
    loop {
        // A signal may reach a different thread. Check cancellation every
        // 50ms and recompute the remaining time after every interruption.
        let ms = remaining()?.as_nanos().div_ceil(1_000_000).min(50) as i32;
        let rc = unsafe { libc::poll(&mut pipe, 1, ms) };
        if rc == 0 || (rc < 0 && io::Error::last_os_error().kind() == io::ErrorKind::Interrupted) {
            continue;
        }
        if rc < 0 || pipe.revents & (libc::POLLERR | libc::POLLNVAL) != 0 {
            return None;
        }
        // No other thread reads this pipe. POLLHUP can still have buffered
        // data; require an actual EOF before accepting the output.
        match out.read(&mut buf) {
            Ok(0) => break,
            Ok(n) if n <= limit - bytes.len() => bytes.extend_from_slice(&buf[..n]),
            Err(e) if e.kind() == io::ErrorKind::Interrupted => continue,
            _ => return None,
        }
    }
    while remaining().is_some() {
        match child.try_wait() {
            Ok(Some(status)) => return Some((status, bytes)),
            Ok(None) => std::thread::sleep(Duration::from_millis(1)),
            Err(e) if e.kind() == io::ErrorKind::Interrupted => continue,
            Err(_) => return None,
        }
    }
    None
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn delayed_exit_releases_the_caller_then_the_event_loop_reaps() {
        // Stand in for a failed kill: the child stays alive past the grace
        // period. It exits on its own even if the assertions below fail.
        let mut slot = Slot::reserve().unwrap();
        let child = Command::new("sleep").arg("3").spawn().unwrap();
        let pid = child.id();
        let start = Instant::now();
        slot.reap_after_signal(child);
        drop(slot);
        assert!(start.elapsed() < Duration::from_secs(1));
        assert_eq!(reap_timeout(-1), REAP_POLL_MS);
        assert_eq!(reap_timeout(20), 20);
        {
            let mut children = CHILDREN.lock().unwrap();
            let pending = children.pending.iter_mut().find(|c| c.id() == pid).unwrap();
            pending.kill().unwrap();
        }
        // No additional capture is needed to clean up an exited child.
        let until = Instant::now() + Duration::from_secs(2);
        while reap_timeout(-1) != -1 {
            assert!(Instant::now() < until);
            std::thread::sleep(Duration::from_millis(5));
        }
        let rc = unsafe { libc::waitpid(pid as i32, std::ptr::null_mut(), libc::WNOHANG) };
        assert_eq!(rc, -1);
        assert_eq!(
            io::Error::last_os_error().raw_os_error(),
            Some(libc::ECHILD)
        );
    }

    #[test]
    fn externally_reaped_pid_is_no_longer_ours_to_signal() {
        let mut child = Command::new("sh").args(["-c", "exit 0"]).spawn().unwrap();
        let pid = child.id() as i32;
        assert_eq!(unsafe { libc::waitpid(pid, std::ptr::null_mut(), 0) }, pid);
        assert!(reaped(&mut child));
    }

    #[test]
    fn reject_overflow_instead_of_parsing_a_valid_prefix() {
        let prefix = "topResumedActivity=A{ t42}";
        let run = |text: &str| {
            let mut cmd = Command::new("sh");
            cmd.args(["-c", r#"printf %s "$1""#, "test", text]);
            capture(
                &mut cmd,
                prefix.len(),
                Instant::now() + Duration::from_secs(2),
                None,
            )
        };
        let (status, reply) = run(prefix).unwrap();
        assert!(status.success());
        assert_eq!(reply, prefix.as_bytes());
        assert!(run(&format!("{prefix} DUMP TIMEOUT")).is_none());
    }

    #[test]
    fn deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof() {
        for script in ["exec sleep 3", "exec sleep 3 >&-"] {
            let start = Instant::now();
            let deadline = start + Duration::from_millis(100);
            let mut cmd = Command::new("sh");
            cmd.args(["-c", script]);
            assert!(capture(&mut cmd, 1024, deadline, None).is_none());
            assert!(Instant::now() >= deadline, "{script}");
            assert!(start.elapsed() < Duration::from_secs(2), "{script}");
        }
    }
}
