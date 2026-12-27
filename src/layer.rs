// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Explicit SDK 30 layer estimate. A single worker brackets an exact-name
//! latency query with two independent focused-layer selections. The activity
//! poller owns the target generation; neither thread waits for the other.
use crate::binder::{push_event, AppEvent, TxOutcome};
use crate::provider::{Provider, Source, StreamId};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{mpsc, Arc};
use std::thread;
use std::time::{Duration, Instant};

mod identity;
mod timing;

const POLL: Duration = Duration::from_millis(250);
const BUDGET: Duration = Duration::from_millis(500);
pub const DENIED: &str = "SurfaceFlinger dump permission denied";

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Reading {
    pub id: StreamId,
    pub at: Instant,
    // No number means a valid layer, but no new verified interval.
    pub result: Result<(i32, Option<f32>), &'static str>,
}

#[derive(Default)]
struct Tracker {
    layer: Option<identity::Layer>,
    estimator: timing::Estimator,
}

impl Tracker {
    fn capture(
        &mut self,
        task: i32,
        mut dump: impl FnMut(&[&str], usize) -> Result<Vec<u8>, &'static str>,
        clock: impl FnOnce() -> Option<i64>,
    ) -> Result<(i32, Option<f32>), &'static str> {
        // Move the baseline out first. Any failure, including the trailing
        // identity check, invalidates it before the next poll.
        let mut old = std::mem::take(self);
        let before = identity::select(&dump(&["--proto"], identity::MAX_BYTES)?, task)?;
        let latency = dump(&["--latency", &before.name], 16 << 10)?;
        let after = identity::select(&dump(&["--proto"], identity::MAX_BYTES)?, task)?;
        if before != after {
            return Err("layer changed during capture");
        }
        if old
            .layer
            .as_ref()
            .is_some_and(|previous| previous != &before)
        {
            // The same numeric ID can survive reparenting. Reset the main
            // thread's displayed sample and stats as well as the estimator.
            return Err("layer identity changed between captures");
        }
        let fps = old.estimator.observe(
            std::str::from_utf8(&latency).map_err(|_| "invalid latency text")?,
            clock().ok_or("missing monotonic clock")?,
        )?;
        let id = before.id;
        old.layer = Some(before);
        *self = old;
        Ok((id, fps))
    }
}

fn run(
    targets: mpsc::Receiver<Option<StreamId>>,
    cancel: Arc<AtomicBool>,
    mut dump: impl FnMut(&[&str], usize, Instant, &AtomicBool) -> Result<Vec<u8>, &'static str>,
    mut publish: impl FnMut(Reading),
) {
    let mut current: Option<StreamId> = None;
    let mut tracker = Tracker::default();
    let mut delay = Duration::ZERO;
    while !cancel.load(Ordering::SeqCst) {
        let target = match current {
            None => targets
                .recv()
                .map_err(|_| mpsc::RecvTimeoutError::Disconnected),
            Some(_) => targets.recv_timeout(delay),
        };
        match target {
            Ok(next) => {
                current = next;
                tracker = Tracker::default();
                delay = Duration::ZERO;
            }
            Err(mpsc::RecvTimeoutError::Disconnected) => break,
            Err(mpsc::RecvTimeoutError::Timeout) => {
                let Some(id) = current else { continue };
                let deadline = Instant::now() + BUDGET;
                let mut result = tracker.capture(
                    id.task_id,
                    |args, limit| dump(args, limit, deadline, &cancel),
                    crate::now_ns,
                );
                let at = Instant::now();
                if cancel.load(Ordering::SeqCst) {
                    break;
                }
                if at >= deadline && result.is_ok() {
                    tracker = Tracker::default();
                    result = Err("layer capture expired");
                }
                delay = if result.is_ok() {
                    POLL
                } else {
                    Duration::from_secs(1)
                };
                publish(Reading { id, at, result });
                // Keep the command receiver alive until the controller sees
                // the process-wide denial, even if a focus change raced it.
                if result == Err(DENIED) {
                    while targets.recv().is_ok() {}
                    break;
                }
            }
        }
    }
}

struct Worker {
    targets: mpsc::Sender<Option<StreamId>>,
    cancel: Arc<AtomicBool>,
    thread: thread::JoinHandle<()>,
}

#[derive(Default)]
pub struct Poller(Option<Worker>);

impl Poller {
    fn send(&self, target: Option<StreamId>) -> TxOutcome {
        if self
            .0
            .as_ref()
            .is_some_and(|w| w.targets.send(target).is_ok())
        {
            TxOutcome::Ok
        } else {
            TxOutcome::Failed(-libc::EPIPE)
        }
    }
}

impl Provider for Poller {
    fn availability(&self) -> Result<Source, &'static str> {
        Ok(Source::LayerLatency)
    }
    fn start(&mut self, _: usize) -> bool {
        let (targets, rx) = mpsc::channel();
        let cancel = Arc::new(AtomicBool::new(false));
        let flag = cancel.clone();
        let Ok(thread) = thread::Builder::new()
            .name("layer-fps".into())
            .spawn(move || {
                run(rx, flag, crate::dumpsys::surface_flinger, |r| {
                    push_event(AppEvent::Layer(r))
                })
            })
        else {
            return false;
        };
        self.0 = Some(Worker {
            targets,
            cancel,
            thread,
        });
        true
    }
    fn set_target(&mut self, id: StreamId) -> TxOutcome {
        if id.task_id <= 0
            || id.generation == 0
            || id != StreamId::new(Source::LayerLatency, id.task_id, id.generation)
        {
            return TxOutcome::IllegalArgument;
        }
        self.send(Some(id))
    }
    fn remove(&mut self) -> TxOutcome {
        self.send(None)
    }
    fn stop(&mut self) {
        if let Some(worker) = self.0.take() {
            worker.cancel.store(true, Ordering::SeqCst);
            drop(worker.targets);
            let _ = worker.thread.join();
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::fmt::Write;

    fn history(times: &[i64]) -> Vec<u8> {
        let mut text = String::from("16666667\n");
        text.push_str(&"0\t0\t0\n".repeat(127 - times.len()));
        for time in times {
            writeln!(text, "0\t{time}\t1").unwrap();
        }
        text.push('\n');
        text.into_bytes()
    }

    #[test]
    fn worker_discards_history_after_retarget_and_stops_after_denial() {
        let (tx, rx) = mpsc::channel();
        let (send, replies) = mpsc::channel();
        let first = StreamId::new(Source::LayerLatency, 42, 1);
        let new = StreamId::new(Source::LayerLatency, 42, 3);
        let mut latency = 0;
        let t = thread::spawn(move || {
            run(
                rx,
                Arc::new(AtomicBool::new(false)),
                |args, _, _, _| {
                    if args == ["--proto"] {
                        return Ok(identity::fixture(42, 11));
                    }
                    latency += 1;
                    let now = crate::now_ns().unwrap();
                    match latency {
                        1 => Ok(history(&[1, i64::MAX, i64::MAX])),
                        2 => Ok(history(&[1, now - 20_000_000, now])),
                        3 => Err(DENIED),
                        _ => panic!("polled after denial"),
                    }
                },
                |r| send.send(r).unwrap(),
            );
        });
        let receive = || replies.recv_timeout(Duration::from_secs(3)).unwrap();
        tx.send(Some(first)).unwrap();
        assert_eq!(receive().id, first);
        tx.send(None).unwrap();
        tx.send(Some(new)).unwrap();
        let r = receive();
        assert_eq!(r.id, new);
        assert_eq!(r.result, Ok((11, None)));
        assert_eq!(receive().result, Err(DENIED));
        tx.send(Some(first)).unwrap();
        drop(tx);
        t.join().unwrap();
        assert!(replies.try_recv().is_err());
    }

    #[test]
    fn bracketed_latency_requires_stable_layer_and_unbroken_evidence() {
        const PENDING: i64 = i64::MAX;
        let a = history(&[1, PENDING, PENDING]);
        let b = history(&[1, 20_000_000, 40_000_000]);
        let mut tracker = Tracker::default();
        let mut capture = |before, after: Result<Vec<u8>, &'static str>, latency: &[u8]| {
            let mut replies = [
                Ok(identity::fixture(42, before)),
                Ok(latency.to_vec()),
                after,
            ]
            .into_iter();
            let mut expected = [
                &["--proto"][..],
                &["--latency", "com.example/.Game#0"],
                &["--proto"],
            ]
            .into_iter();
            tracker.capture(
                42,
                |args, _| {
                    assert_eq!(args, expected.next().unwrap());
                    replies.next().unwrap()
                },
                || Some(45_000_000),
            )
        };
        let ok = || Ok(identity::fixture(42, 11));
        assert_eq!(capture(11, ok(), &a), Ok((11, None)));
        assert_eq!(capture(11, ok(), &b), Ok((11, Some(50.0))));
        assert_eq!(capture(11, ok(), &b), Ok((11, None)));
        for fail in [
            Err("timeout"),
            Ok(identity::fixture(7, 11)),
            Ok(identity::fixture(42, 12)),
        ] {
            assert!(capture(11, fail, &b).is_err());
            assert_eq!(capture(11, ok(), &a), Ok((11, None)));
            assert!(capture(11, Err("timeout"), &b).is_err());
            assert_eq!(capture(11, ok(), &b), Ok((11, None)));
        }
        assert!(capture(12, Ok(identity::fixture(42, 12)), &a).is_err());
        assert_eq!(
            capture(12, Ok(identity::fixture(42, 12)), &a),
            Ok((12, None))
        );
        assert!(capture(11, ok(), &b).is_err(), "same name, new layer");
        assert_eq!(capture(11, ok(), &b), Ok((11, None)));
    }
}
