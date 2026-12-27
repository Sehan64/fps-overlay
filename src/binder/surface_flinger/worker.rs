// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Bounded listener capability trial, not a live FPS stream. The candidate is
//! still unqualified: only the native fixture runner dispatches a worker.
//! A service check alone cannot bound SurfaceComposerClient's waitForService.
//! Each attempt owns one process, one Binder identity and one task. Nothing
//! from a failed attempt, including queued samples, is reused on restart.
use super::*;
use std::io;
use std::os::fd::{FromRawFd, OwnedFd};
use std::os::unix::net::UnixDatagram;
use std::process::{self, Child, Command, ExitStatus, Stdio};
use std::sync::mpsc::Receiver;
use std::time::Duration;

const REAP: Duration = Duration::from_millis(500);
const SAMPLE: Duration = Duration::from_secs(1);
const PARENT: &str = "FPS_LISTENER_PARENT";
const TASK: &str = "FPS_LISTENER_TASK";
const GENERATION: &str = "FPS_LISTENER_GENERATION";

#[derive(Debug, PartialEq)]
pub(super) enum Failure {
    Invalid,
    Denied,
    Disconnected,
    Idle,
    Cleanup,
    Timeout,
    Worker,
    Unreaped,
}

fn wait(child: &mut Child, deadline: Instant) -> io::Result<Option<ExitStatus>> {
    while Instant::now() < deadline {
        match child.try_wait() {
            Ok(None) => std::thread::sleep(Duration::from_millis(5)),
            Err(e) if e.kind() == io::ErrorKind::Interrupted => continue,
            result => return result,
        }
    }
    Ok(None)
}

#[derive(Default)]
pub(super) struct Supervisor {
    // An unknown exit status is terminal even if subsequent service checks
    // succeed. Never start a second registration without proof of death.
    unreaped: bool,
}

impl Supervisor {
    pub(super) fn trial(
        &mut self,
        id: StreamId,
        deadline: Instant,
        configure: impl FnOnce(&mut Command),
    ) -> Result<f32, Failure> {
        if self.unreaped {
            return Err(Failure::Unreaped);
        }
        if pool_starts() != 0
            || id.task_id <= 0
            || id.generation == 0
            || id != StreamId::new(Source::SurfaceFlinger, id.task_id, id.generation)
        {
            return Err(Failure::Invalid);
        }
        let (receiver, sender) = UnixDatagram::pair().map_err(|_| Failure::Worker)?;
        receiver
            .set_nonblocking(true)
            .map_err(|_| Failure::Worker)?;
        let mut command = Command::new("/proc/self/exe");
        configure(&mut command);
        let mut child = command
            .env(PARENT, process::id().to_string())
            .env(TASK, id.task_id.to_string())
            .env(GENERATION, id.generation.to_string())
            .stdin(Stdio::from(OwnedFd::from(sender)))
            .stdout(Stdio::null())
            .stderr(Stdio::null())
            .spawn()
            .map_err(|_| Failure::Worker)?;
        drop(command);
        let status = match wait(&mut child, deadline) {
            Ok(Some(status)) => status,
            Err(e) if e.raw_os_error() == Some(libc::ECHILD) => {
                self.unreaped = true;
                return Err(Failure::Unreaped);
            }
            other => {
                let _ = child.kill();
                if !matches!(wait(&mut child, Instant::now() + REAP), Ok(Some(_))) {
                    self.unreaped = true;
                    return Err(Failure::Unreaped);
                }
                return Err(if other.is_ok() {
                    Failure::Timeout
                } else {
                    Failure::Worker
                });
            }
        };
        // A datagram preserves message boundaries. Read only after a clean
        // exit, with one extra byte to catch an oversized reply. No pipe EOF
        // or unbounded read is required, even if the worker inherited a writer.
        if !status.success() {
            return Err(Failure::Worker);
        }
        let mut record = [0u8; 18];
        if receiver.recv(&mut record).map_err(|_| Failure::Worker)? != 17
            || record[1..5] != id.task_id.to_le_bytes()
            || record[5..13] != id.generation.to_le_bytes()
            || !matches!(receiver.recv(&mut [0]), Err(e) if e.kind() == io::ErrorKind::WouldBlock)
        {
            return Err(Failure::Worker);
        }
        let fps = f32::from_le_bytes(record[13..17].try_into().unwrap());
        match record[0] {
            0 if fps.is_finite() && fps > 0. => Ok(fps),
            1 => Err(Failure::Denied),
            2 => Err(Failure::Disconnected),
            3 => Err(Failure::Idle),
            4 => Err(Failure::Cleanup),
            _ => Err(Failure::Worker),
        }
    }
}

// Establish the parent-death guard before loading any DSO or looking up a
// service. A worker cannot outlive the launcher if it stalls in a constructor.
pub(super) struct Request {
    id: StreamId,
    socket: UnixDatagram,
}

impl Request {
    pub(super) fn receive() -> Result<Self, Failure> {
        let arg = |key| std::env::var(key).map_err(|_| Failure::Invalid);
        let parent: i32 = arg(PARENT)?.parse().map_err(|_| Failure::Invalid)?;
        if parent <= 1
            || unsafe {
                libc::prctl(libc::PR_SET_PDEATHSIG, libc::SIGKILL, 0, 0, 0) != 0
                    || libc::getppid() != parent
            }
        {
            return Err(Failure::Invalid);
        }
        let task: i32 = arg(TASK)?.parse().map_err(|_| Failure::Invalid)?;
        let generation: u64 = arg(GENERATION)?.parse().map_err(|_| Failure::Invalid)?;
        if task <= 0 || generation == 0 {
            return Err(Failure::Invalid);
        }
        let id = StreamId::new(Source::SurfaceFlinger, task, generation);
        let fd = unsafe { libc::fcntl(libc::STDIN_FILENO, libc::F_DUPFD_CLOEXEC, 3) };
        if fd < 0 {
            return Err(Failure::Worker);
        }
        let socket = unsafe { UnixDatagram::from_raw_fd(fd) };
        crate::registry::check_native().map_err(|_| Failure::Invalid)?;
        Ok(Self { id, socket })
    }

    // The caller supplies a verified target-specific implementation. A callback
    // from a previous task or an expired registration is never accepted.
    pub(super) fn serve(
        self,
        mut api: impl Provider,
        events: Receiver<AppEvent>,
        registered: impl FnOnce(),
    ) -> Result<(), Failure> {
        let Self { id, socket } = self;
        if api.availability() != Ok(Source::SurfaceFlinger)
            || crate::registry::check_native().is_err()
        {
            return Err(Failure::Invalid);
        }
        let mut fps = 0.0f32;
        let mut code = if !api.start(1) {
            2
        } else {
            match api.set_target(id) {
                TxOutcome::Security => 1,
                TxOutcome::Ok => {
                    registered();
                    match events.recv_timeout(SAMPLE) {
                        Ok(AppEvent::Fps(sample))
                            if sample.id == id && sample.at.elapsed() < SAMPLE =>
                        {
                            fps = sample.fps;
                            0
                        }
                        Ok(AppEvent::ProviderDied(1)) => 2,
                        Err(std::sync::mpsc::RecvTimeoutError::Timeout) => 3,
                        _ => 5,
                    }
                }
                _ => 5,
            }
        };
        // Includes an ambiguous add: the adapter remembers the exact callback.
        if api.remove() != TxOutcome::Ok {
            code = 4;
        }
        api.stop();
        drop(api);
        crate::registry::check_native().map_err(|_| Failure::Invalid)?;
        let mut packet = [0u8; 17];
        packet[0] = code;
        packet[1..5].copy_from_slice(&id.task_id.to_le_bytes());
        packet[5..13].copy_from_slice(&id.generation.to_le_bytes());
        packet[13..].copy_from_slice(&fps.to_le_bytes());
        socket.send(&packet).map_err(|_| Failure::Worker)?;
        Ok(())
    }
}
