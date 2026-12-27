// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Fresh-process graphics trials. The caller can only try another candidate
//! after the failed child is gone and its input target is known to be absent.
use super::{FULL, MAX_REPLY, PROBE};
use crate::{binder, dispatcher, STOP};
use std::io::{self, Read};
use std::os::fd::AsRawFd;
use std::os::unix::process::{CommandExt, ExitStatusExt};
use std::process::{self, Child, Command, ExitStatus, Stdio};
use std::sync::atomic::{AtomicBool, Ordering};
use std::time::{Duration, Instant};

const TIMEOUT: Duration = Duration::from_secs(3);
const REAP_TIMEOUT: Duration = Duration::from_millis(500);

#[derive(Debug, PartialEq, Eq)]
pub(super) enum Failure {
    Rejected(String),
    Stop(String),
}

pub(super) fn run(
    variant: u32,
    name: &str,
    experimental: bool,
    verbose: bool,
) -> Result<(), Failure> {
    if binder::pool_starts() != 0 {
        return Err(Failure::Stop("parent Binder pool already started".into()));
    }
    // Pin the executable inode across concurrent installations. The singleton
    // lock is O_CLOEXEC. Only the probe child may load this candidate so far.
    let deadline = Instant::now() + TIMEOUT;
    let child = Command::new("/proc/self/exe")
        .arg0(PROBE)
        .arg(process::id().to_string())
        .arg(name)
        .arg(if experimental {
            "experimental"
        } else {
            "default"
        })
        .stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::null())
        .spawn()
        .map_err(|e| Failure::Rejected(format!("exec: {e}")))?;
    if verbose {
        log_line!(
            "probe backend={name} pid={} parentPoolStarts={}",
            child.id(),
            binder::pool_starts()
        );
    }
    supervise(child, variant, deadline, &STOP, |name| {
        dispatcher::verify(name, None)
    })
}

fn wait(
    child: &mut Child,
    deadline: Instant,
    cancel: Option<&AtomicBool>,
) -> io::Result<Option<ExitStatus>> {
    while Instant::now() < deadline && !cancel.is_some_and(|flag| flag.load(Ordering::SeqCst)) {
        match child.try_wait() {
            Ok(None) => std::thread::sleep(
                deadline
                    .saturating_duration_since(Instant::now())
                    .min(Duration::from_millis(10)),
            ),
            Err(e) if e.kind() == io::ErrorKind::Interrupted => continue,
            result => return result,
        }
    }
    Ok(None)
}

fn supervise(
    mut child: Child,
    variant: u32,
    deadline: Instant,
    cancel: &AtomicBool,
    removed: impl FnOnce(&str) -> bool,
) -> Result<(), Failure> {
    let cause = match wait(&mut child, deadline, Some(cancel)) {
        Ok(Some(status)) => match reply(&mut child, variant, status, deadline) {
            Ok(()) => return Ok(()),
            Err(reason) => reason,
        },
        // An externally reaped pid could already have been reused. Never
        // signal it or certify the trial with an unknown exit status.
        Err(e) if e.raw_os_error() == Some(libc::ECHILD) => {
            return Err(Failure::Stop(format!("reap: {e}")));
        }
        other => {
            let cause = match other {
                Err(e) => format!("wait: {e}"),
                _ if cancel.load(Ordering::SeqCst) => "cancelled".into(),
                _ => "timeout".into(),
            };
            // A racing normal exit can make kill fail. Require positive
            // evidence of death, with a separate bound even after SIGKILL.
            let _ = child.kill();
            match wait(&mut child, Instant::now() + REAP_TIMEOUT, None) {
                Ok(Some(_)) => {}
                Ok(None) => return Err(Failure::Stop(format!("{cause}; reap: timeout"))),
                Err(e) => return Err(Failure::Stop(format!("{cause}; reap: {e}"))),
            }
            cause
        }
    };
    if variant == FULL && !removed(&format!("fps_probe_{}", child.id())) {
        return Err(Failure::Stop(format!("{cause}; input cleanup unconfirmed")));
    }
    if cancel.load(Ordering::SeqCst) {
        return Err(Failure::Stop("cancelled".into()));
    }
    Err(Failure::Rejected(cause))
}

fn reply(
    child: &mut Child,
    variant: u32,
    status: ExitStatus,
    deadline: Instant,
) -> Result<(), String> {
    if let Some(sig) = status.signal() {
        return Err(format!("signal {sig}"));
    }
    // A legitimate reply fits in one pipe write. Read only after exit and
    // require EOF: an inherited writer must neither stall nor forge success.
    let out = child.stdout.take().ok_or("pipe: missing reply")?;
    if unsafe { libc::fcntl(out.as_raw_fd(), libc::F_SETFL, libc::O_NONBLOCK) } < 0 {
        return Err("pipe: nonblocking mode unavailable".into());
    }
    let mut bytes = Vec::new();
    // Concurrent fork/exec can hold a copy of our CLOEXEC writer until
    // exec. Allow that short window, still requiring EOF within the trial.
    let mut limited = out.take(MAX_REPLY as u64 + 1);
    let until = deadline.min(Instant::now() + Duration::from_millis(100));
    loop {
        match limited.read_to_end(&mut bytes) {
            Ok(_) => break,
            Err(e) if e.kind() == io::ErrorKind::WouldBlock && Instant::now() < until => {
                std::thread::sleep(Duration::from_millis(2));
            }
            Err(e) => return Err(format!("pipe: {e}")),
        }
    }
    if bytes.len() > MAX_REPLY {
        return Err("pipe: oversized reply".into());
    }
    if status.success() && bytes == format!("ok:{variant}").as_bytes() {
        return Ok(());
    }
    if status.code() == Some(1) {
        if let Ok(text) = std::str::from_utf8(&bytes) {
            if let Some(detail) = text.strip_prefix("error:") {
                let detail = detail.replace(char::is_control, " ");
                if !detail.trim().is_empty() {
                    return Err(detail);
                }
            }
        }
    }
    Err(format!("invalid reply ({status})"))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn child(script: &str) -> Child {
        Command::new("sh")
            .args(["-c", script])
            .stdin(Stdio::null())
            .stdout(Stdio::piped())
            .stderr(Stdio::null())
            .spawn()
            .unwrap()
    }

    fn assert_reaped(pid: u32) {
        let rc = unsafe { libc::waitpid(pid as i32, std::ptr::null_mut(), libc::WNOHANG) };
        assert_eq!(rc, -1);
        assert_eq!(
            io::Error::last_os_error().raw_os_error(),
            Some(libc::ECHILD)
        );
    }

    fn trial(script: &str, variant: u32) -> Result<(), Failure> {
        let child = child(script);
        let pid = child.id();
        let mut checked = false;
        let result = supervise(
            child,
            variant,
            Instant::now() + TIMEOUT,
            &AtomicBool::new(false),
            |_| {
                checked = true;
                true
            },
        );
        assert_reaped(pid);
        assert!(!checked, "unexpected parent input check: {result:?}");
        result
    }

    #[test]
    fn exact_reply_and_successful_exit_must_agree_with_candidate() {
        assert_eq!(trial("printf ok:1", FULL), Ok(()));
        let draw = super::super::DRAW;
        for script in [
            "printf ok:1",
            "printf ok:2extra",
            "printf ok:2\nexit 1",
            "printf error:denied",
            "printf error:\nexit 1",
            r"printf 'error:\377'
exit 1",
            "exit 0",
        ] {
            let result = trial(script, draw);
            assert!(
                matches!(&result, Err(Failure::Rejected(s)) if s.starts_with("invalid reply")),
                "{script:?}: {result:?}"
            );
        }
        let oversized = format!("printf {}", "x".repeat(MAX_REPLY + 1));
        assert_eq!(
            trial(&oversized, draw),
            Err(Failure::Rejected("pipe: oversized reply".into()))
        );
    }

    #[test]
    fn failed_full_trial_requires_removal_after_death_before_retry() {
        for (script, reason) in [
            ("printf 'error:missing symbol'\nexit 1", "missing symbol"),
            (
                "printf 'error:permission\\ndenied'\nexit 1",
                "permission denied",
            ),
            ("kill -KILL $$", "signal 9"),
        ] {
            for gone in [false, true] {
                let child = child(script);
                let pid = child.id();
                let mut verified = false;
                let result = supervise(
                    child,
                    FULL,
                    Instant::now() + TIMEOUT,
                    &AtomicBool::new(false),
                    |name| {
                        assert_reaped(pid);
                        assert_eq!(name, format!("fps_probe_{pid}"));
                        verified = true;
                        gone
                    },
                );
                assert!(verified);
                let failure = if gone {
                    Failure::Rejected(reason.to_owned())
                } else {
                    Failure::Stop(format!("{reason}; input cleanup unconfirmed"))
                };
                assert_eq!(result, Err(failure));
            }
        }
    }

    #[test]
    fn timeout_and_cancellation_kill_reap_and_check_input_even_after_stdout_eof() {
        for cancel in [false, true] {
            let child = child("exec sleep 4 >&-");
            let pid = child.id();
            let start = Instant::now();
            let mut verified = false;
            let deadline = start + Duration::from_millis(100);
            let result = supervise(child, FULL, deadline, &AtomicBool::new(cancel), |_| {
                assert_reaped(pid);
                verified = true;
                true
            });
            assert!(verified);
            assert!(start.elapsed() < Duration::from_secs(2));
            if cancel {
                assert_eq!(result, Err(Failure::Stop("cancelled".into())));
            } else {
                assert!(Instant::now() >= deadline);
                assert_eq!(result, Err(Failure::Rejected("timeout".into())));
            }
        }
    }

    #[test]
    fn unknown_exit_status_stops_selection() {
        let child = child("printf ok:1");
        let pid = child.id() as i32;
        // Simulate a competing reaper. A missing pid cannot prove success,
        // and checking removal alone cannot qualify another backend here.
        assert_eq!(unsafe { libc::waitpid(pid, std::ptr::null_mut(), 0) }, pid);
        let result = supervise(
            child,
            FULL,
            Instant::now() + TIMEOUT,
            &AtomicBool::new(false),
            |_| true,
        );
        assert!(matches!(result, Err(Failure::Stop(reason)) if reason.starts_with("reap:")));
    }

    #[test]
    fn an_open_writer_cannot_block_or_certify_a_reply_after_exit() {
        // Model an inherited writer without orphaning a grandchild.
        let mut writer = child("printf ok:1\nexec sleep 4");
        let mut exited = child("exit 0");
        exited.stdout = writer.stdout.take();
        let start = Instant::now();
        let result = supervise(
            exited,
            FULL,
            start + TIMEOUT,
            &AtomicBool::new(false),
            |_| true,
        );
        let _ = writer.kill();
        writer.wait().unwrap();
        assert!(start.elapsed() < Duration::from_secs(2));
        assert!(matches!(result, Err(Failure::Rejected(reason)) if reason.starts_with("pipe:")));
    }
}
