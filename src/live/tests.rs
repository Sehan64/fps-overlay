// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

use super::*;
use crate::provider::{Sample, Source, StreamId};
use std::cell::Cell;

struct Fake {
    connected: bool,
    task: Option<i32>,
    query_failed: bool,
    dump: Focus,
    async_dump: bool,
    dump_calls: Cell<usize>,
    stack: TxOutcome,
    stack_calls: Cell<usize>,
    stack_balance: Cell<i32>,
}

impl Default for Fake {
    fn default() -> Self {
        Self {
            connected: true,
            task: Some(42),
            query_failed: false,
            dump: Focus::default(),
            async_dump: false,
            dump_calls: Cell::new(0),
            stack: TxOutcome::Ok,
            stack_calls: Cell::new(0),
            stack_balance: Cell::new(0),
        }
    }
}

struct Replay {
    available: Result<Source, &'static str>,
    connected: bool,
    starts: usize,
    stops: usize,
    attempts: usize,
    removals: usize,
    register: TxOutcome,
    unregister: TxOutcome,
    source: Option<StreamId>,
}

impl Default for Replay {
    fn default() -> Self {
        Self {
            available: Ok(Source::WindowManager),
            connected: true,
            starts: 0,
            stops: 0,
            attempts: 0,
            removals: 0,
            register: TxOutcome::Ok,
            unregister: TxOutcome::Ok,
            source: None,
        }
    }
}

impl Provider for Replay {
    fn availability(&self) -> Result<Source, &'static str> {
        self.available
    }
    fn start(&mut self, epoch: usize) -> bool {
        self.starts += 1;
        assert_eq!(epoch, self.starts);
        self.connected
    }
    fn set_target(&mut self, id: StreamId) -> TxOutcome {
        assert!(self.source.is_none(), "overlapping registrations");
        assert_eq!(Ok(id.source), self.available);
        self.attempts += 1;
        let outcome = std::mem::replace(&mut self.register, TxOutcome::Ok);
        if matches!(outcome, TxOutcome::Ok | TxOutcome::BadReply) {
            self.source = Some(id);
        }
        outcome
    }
    fn remove(&mut self) -> TxOutcome {
        self.removals += 1;
        assert!(self.source.is_some());
        let outcome = std::mem::replace(&mut self.unregister, TxOutcome::Ok);
        if outcome == TxOutcome::Ok {
            self.source = None;
        }
        outcome
    }
    fn stop(&mut self) {
        self.stops += 1;
        self.source = None;
    }
}

impl FocusTransport for Fake {
    fn connect(&mut self, _: usize) -> bool {
        self.connected
    }
    fn disconnect(&mut self) {
        assert_eq!(self.stack_balance.get(), 0, "leaked stack registration");
    }
    fn register_stack(&self) -> TxOutcome {
        self.stack_calls.set(self.stack_calls.get() + 1);
        if self.stack == TxOutcome::Ok {
            assert_eq!(self.stack_balance.replace(1), 0);
        }
        self.stack
    }
    fn unregister_stack(&self) -> TxOutcome {
        assert_eq!(self.stack_balance.replace(0), 1);
        TxOutcome::Ok
    }
    fn can_query_focus(&self) -> bool {
        self.connected && self.task.is_some()
    }
    fn focused_children(&self) -> Option<Vec<i32>> {
        if self.query_failed {
            return None;
        }
        self.task.map(|task| vec![task])
    }
    fn request_dump(&mut self) -> Option<Focus> {
        self.dump_calls.set(self.dump_calls.get() + 1);
        (!self.async_dump).then_some(self.dump)
    }
}

fn start(api: Fake, now: Instant) -> Live<Fake, Replay> {
    Live::new(api, Replay::default(), mpsc::channel().1, now)
}
fn focus(task_id: i32) -> AppEvent {
    AppEvent::FocusChanged {
        epoch: 1,
        task_id,
        focused: true,
    }
}
fn sample(id: StreamId, at: Instant) -> AppEvent {
    AppEvent::Fps(Sample { id, fps: 60.0, at })
}

#[test]
fn unavailable_and_unbundled_sources_do_not_start_a_live_session() {
    assert_eq!(
        Live::start(Err("unsupported SDK")).err(),
        Some("unsupported SDK")
    );
    assert_eq!(
        Live::start(Ok(Source::SurfaceFlinger)).err(),
        Some("SurfaceFlinger listener not enabled")
    );
}

#[test]
fn measurement_requires_both_focus_and_a_current_sample() {
    let now = Instant::now();
    let mut live = start(
        Fake {
            task: None,
            async_dump: true,
            ..Fake::default()
        },
        now,
    );
    let status = |state| Some((Some(Source::WindowManager), state));
    assert_eq!(
        live.stream.measurement,
        status(Measurement::Waiting("focus"))
    );
    live.event(focus(42), now);
    let old = live.stream.api.source.unwrap();
    assert_eq!(
        live.stream.measurement,
        status(Measurement::Waiting("first sample"))
    );
    assert!(live.event(sample(old, now), now));
    assert_eq!(live.stream.measurement, status(Measurement::Active));
    live.event(AppEvent::FocusDied(1), now);
    assert_eq!(
        live.stream.measurement,
        status(Measurement::Unavailable("focus service disconnected"))
    );
    live.api.task = Some(42);
    let after = now + POLL;
    live.tick(after);
    assert!(!live.event(sample(old, after), after));
    assert_eq!(
        live.stream.measurement,
        status(Measurement::Waiting("first sample"))
    );
    assert!(live.event(sample(live.stream.api.source.unwrap(), after), after));
    assert_eq!(live.stream.measurement, status(Measurement::Active));
}

#[test]
fn delayed_fps_samples_cannot_cross_registrations() {
    let now = Instant::now();
    let mut l = start(Fake::default(), now);
    let first = sample(l.stream.api.source.unwrap(), now);
    assert!(l.event(first, now));
    l.event(focus(7), now);
    assert!(!l.event(first, now));
    assert!(l.event(sample(l.stream.api.source.unwrap(), now), now));
    l.event(focus(42), now);
    assert!(!l.event(first, now));
    assert_eq!(l.state().stats().count(), 0);
    assert!(l.event(sample(l.stream.api.source.unwrap(), now), now));
    assert_eq!(l.state().stats().avg(), Some(60.0));
    l.event(focus(42), now);
    assert_eq!(l.stream.api.attempts, 3);
    let old = l.stream.api.source.unwrap();
    l.event(
        AppEvent::FocusChanged {
            epoch: 1,
            task_id: 42,
            focused: false,
        },
        now,
    );
    assert_eq!(l.state().fps(), None);
    assert!(l.stream.api.source.is_none());
    assert!(!l.event(sample(old, now), now));
}

#[test]
fn failed_unregister_retains_ownership_but_rejects_samples_until_retry() {
    let now = Instant::now();
    let mut l = start(Fake::default(), now);
    let old = l.stream.api.source.unwrap();
    l.stream.api.unregister = TxOutcome::Failed(-libc::EAGAIN);
    l.api.task = Some(7);
    l.event(focus(7), now);
    assert_eq!(l.stream.api.source, Some(old));
    assert!(!l.event(sample(old, now), now));
    assert!(l.state().unavailable());
    l.tick(now + RETRY);
    assert_eq!(l.stream.api.source.unwrap().task_id, 7);
    assert!(!l.event(sample(old, now), now));
}

#[test]
fn stale_task_reseeds_and_retries_same_focus_after_backoff() {
    let now = Instant::now();
    let mut l = Live::new(
        Fake::default(),
        Replay {
            register: TxOutcome::IllegalArgument,
            ..Replay::default()
        },
        mpsc::channel().1,
        now,
    );
    assert!(l.state().unavailable());
    l.tick(now + POLL);
    assert_eq!(l.stream.api.attempts, 1);
    l.tick(now + RETRY);
    assert_eq!(l.stream.api.source.unwrap().task_id, 42);
    assert_eq!(l.stream.api.attempts, 2);
    assert_eq!(l.state().fps(), None);
    assert!(!l.state().unavailable());
}

#[test]
fn permanent_denial_does_not_retry_on_timer_focus_or_service_death() {
    let now = Instant::now();
    let mut l = Live::new(
        Fake::default(),
        Replay {
            register: TxOutcome::Security,
            ..Replay::default()
        },
        mpsc::channel().1,
        now,
    );
    assert!(!l.stopped && l.state().unavailable());
    l.event(focus(7), now);
    assert_eq!(l.focused, Some(7));
    l.event(AppEvent::FocusDied(1), now);
    l.tick(now + MAX_BACKOFF);
    assert_eq!(l.stream.api.attempts, 1);
    assert_eq!(
        l.stream.measurement,
        Some((
            Some(Source::WindowManager),
            Measurement::Unavailable("registerTaskFpsCallback permission denied")
        ))
    );
    assert_eq!(l.next(), None);
    assert_eq!(l.api.stack_balance.get(), 1);
    l.cleanup();
    assert_eq!(l.api.stack_balance.get(), 0);
}

#[test]
fn missing_optional_methods_use_polling_and_clear_lost_focus() {
    let now = Instant::now();
    let mut l = start(
        Fake {
            stack: TxOutcome::Failed(-libc::ENOSYS),
            task: None,
            dump: Focus {
                resumed: Some(2),
                root: Some(1),
                denied: false,
            },
            ..Fake::default()
        },
        now,
    );
    assert_eq!(l.state().focus_task(), Some(2));
    assert_eq!(l.next(), Some(now + POLL));
    l.api.dump.resumed = Some(7);
    l.tick(now + POLL);
    assert_eq!(l.stream.api.source.unwrap().task_id, 7);
    assert!(l.event(sample(l.stream.api.source.unwrap(), now), now));
    l.api.dump = Focus::default();
    l.tick(now + 2 * POLL);
    assert!(l.state().unavailable());
    assert_eq!(l.state().stats().count(), 0);
    assert!(l.stream.api.source.is_none());
    l.api.dump.denied = true;
    l.tick(now + 3 * POLL);
    assert!(l.stopped && l.next().is_none());
}

#[test]
fn denied_optional_sources_are_latched_across_reconnects() {
    let now = Instant::now();
    let mut l = start(
        Fake {
            stack: TxOutcome::Security,
            dump: Focus {
                denied: true,
                ..Focus::default()
            },
            ..Fake::default()
        },
        now,
    );
    assert_eq!(l.api.dump_calls.get(), 0, "one child needs no dumpsys");
    l.api.query_failed = true;
    l.tick(now + POLL);
    assert!(l.dump_denied);
    l.api.query_failed = false;
    l.event(AppEvent::FocusDied(1), now + POLL);
    l.tick(now + 2 * POLL);
    l.api.query_failed = true;
    l.tick(now + 3 * POLL);
    l.api.query_failed = false;
    l.tick(now + 4 * POLL);
    assert_eq!(l.api.stack_calls.get(), 1);
    assert_eq!(l.api.dump_calls.get(), 1);
    assert_eq!(l.stream.api.source.unwrap().task_id, 42);
}

#[test]
fn superseded_dump_latches_permission_denial_but_not_task() {
    let now = Instant::now();
    let mut live = start(
        Fake {
            task: None,
            async_dump: true,
            ..Fake::default()
        },
        now,
    );
    live.event(focus(7), now);
    live.event(
        AppEvent::FocusDump(Focus {
            denied: true,
            ..Focus::default()
        }),
        now,
    );
    assert_eq!(live.stream.api.source.unwrap().task_id, 7);
    live.event(AppEvent::MovedToFront(1), now);
    live.tick(now + SETTLE);
    assert_eq!(live.api.dump_calls.get(), 1);
    assert!(live.listening && !live.stopped);
}

#[test]
fn late_dump_cannot_override_new_focus_or_a_reconnected_session() {
    let now = Instant::now();
    let mut live = start(
        Fake {
            task: None,
            async_dump: true,
            ..Fake::default()
        },
        now,
    );
    let reply = AppEvent::FocusDump(Focus {
        resumed: Some(42),
        ..Focus::default()
    });
    assert_eq!(live.api.dump_calls.get(), 1);
    live.event(focus(7), now);
    live.event(reply, now);
    assert_eq!(live.stream.api.source.unwrap().task_id, 7);
    live.event(AppEvent::MovedToFront(1), now);
    live.tick(now + SETTLE);
    assert_eq!(live.api.dump_calls.get(), 2);
    live.event(AppEvent::FocusDied(1), now + SETTLE);
    live.tick(now + SETTLE + POLL);
    assert_eq!(live.api.dump_calls.get(), 2, "never overlap dumps");
    live.event(reply, now + SETTLE + POLL);
    assert!(live.stream.api.source.is_none());
    live.tick(now + SETTLE + 2 * POLL);
    assert_eq!(live.api.dump_calls.get(), 3);
    live.event(reply, now + SETTLE + 2 * POLL);
    assert_eq!(live.stream.api.source.unwrap().task_id, 42);
}

#[test]
fn service_death_bounds_backoff_and_invalidates_all_old_events() {
    let mut now = Instant::now();
    let mut l = start(Fake::default(), now);
    let old = sample(l.stream.api.source.unwrap(), now);
    assert!(l.event(old, now));
    l.event(AppEvent::FocusDied(1), now);
    l.api.connected = false;
    for ms in [500, 1000, 2000, 4000, 8000, 8000] {
        assert_eq!(l.state().fps(), None);
        assert_eq!(l.reconnect_at, Some(now + Duration::from_millis(ms)));
        now = l.reconnect_at.unwrap();
        l.tick(now);
    }
    l.api.connected = true;
    now = l.reconnect_at.unwrap();
    l.tick(now);
    for stale in [
        old,
        AppEvent::FocusDied(1),
        focus(7),
        AppEvent::MovedToFront(1),
    ] {
        assert!(!l.event(stale, now));
    }
    assert_eq!(l.next(), None);
    assert_eq!(l.state().focus_task(), Some(42));
    assert_eq!(l.state().stats().count(), 0);
    assert!(l.event(sample(l.stream.api.source.unwrap(), now), now));
    l.stream.api.unregister = TxOutcome::Failed(-libc::EAGAIN);
    l.cleanup();
    assert!(l.stream.api.source.is_none());
}

#[test]
fn missing_provider_keeps_listener_and_asynchronous_dump_independent() {
    let now = Instant::now();
    let unavailable = Replay {
        available: Err("missing protocol"),
        ..Replay::default()
    };
    let mut l = Live::new(
        Fake {
            task: None,
            async_dump: true,
            ..Fake::default()
        },
        unavailable,
        mpsc::channel().1,
        now,
    );
    assert_eq!(l.api.dump_calls.get(), 1);
    assert!(l.listening && l.state().unavailable());
    assert_eq!(
        l.stream.measurement,
        Some((None, Measurement::Unavailable("missing protocol")))
    );
    l.event(
        AppEvent::FocusDump(Focus {
            root: Some(1),
            ..Focus::default()
        }),
        now,
    );
    assert_eq!(
        l.focused, None,
        "a root alone cannot identify the resumed task"
    );
    l.tick(now + RETRY);
    l.event(
        AppEvent::FocusDump(Focus {
            root: Some(1),
            resumed: Some(2),
            denied: false,
        }),
        now + RETRY,
    );
    assert_eq!(l.focused, Some(2));
    l.event(focus(7), now + RETRY);
    assert_eq!(l.focused, Some(7));
    assert!(l.state().unavailable());
    assert_eq!((l.stream.api.starts, l.stream.api.attempts), (0, 0));
    assert_eq!(l.next(), None);
}

#[test]
fn idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps() {
    let now = Instant::now();
    let mut l = start(Fake::default(), now);
    let id = l.stream.api.source.unwrap();
    assert!(!l.state().unavailable());
    assert_eq!(l.next(), None);
    let t = now + POLL;
    assert!(l.event(sample(id, t), t));
    for fps in [0.0, -1.0, f32::NAN, f32::INFINITY] {
        assert!(!l.event(
            AppEvent::Fps(Sample {
                id,
                fps,
                at: t + POLL
            }),
            t + POLL
        ));
    }
    for at in [now, t, t + RETRY] {
        assert!(!l.event(sample(id, at), t + POLL));
    }
    let expires = l.next().unwrap();
    assert_eq!(expires, t + Duration::from_secs(3));
    l.tick(expires);
    assert!(
        matches!(l.stream.measurement, Some((_, Measurement::Unavailable(reason))) if reason.contains("idle"))
    );
    assert_eq!(l.state().fps(), None);
    assert_eq!(l.state().stats().count(), 1);
    assert!(!l.state().unavailable());
    assert!(!l.event(sample(id, t), expires));
    assert!(l.event(sample(id, expires), expires));
    assert_eq!(
        l.stream.measurement,
        Some((Some(id.source), Measurement::Active))
    );
    assert_eq!(l.state().stats().count(), 2);
    assert_eq!(l.stream.api.attempts, 1);
}

#[test]
fn provider_recovers_without_tearing_down_focus_or_accepting_an_old_source() {
    let mut now = Instant::now();
    let mut l = start(Fake::default(), now);
    let old = l.stream.api.source.unwrap();
    assert!(l.event(sample(old, now), now));
    l.event(AppEvent::ProviderDied(1), now);
    assert_eq!(l.focused, Some(42));
    assert!(l.state().unavailable());
    assert_eq!(l.state().fps(), None);
    l.stream.api.connected = false;
    for ms in [500, 1000, 2000, 4000, 8000, 8000] {
        now += Duration::from_millis(ms);
        assert_eq!(l.next(), Some(now));
        l.tick(now);
        assert!(l.listening && l.stream.api.source.is_none());
    }
    l.stream.api.available = Ok(Source::Replay);
    l.stream.api.connected = true;
    now = l.next().unwrap();
    l.tick(now);
    let new = l.stream.api.source.unwrap();
    assert_eq!(new.task_id, old.task_id);
    assert_ne!(new.generation, old.generation);
    assert_eq!(new.source, Source::Replay);
    assert_eq!(l.api.stack_calls.get(), 1);
    assert_eq!(l.state().stats().count(), 0);
    l.event(AppEvent::ProviderDied(1), now);
    for stale in [
        old,
        StreamId {
            source: old.source,
            ..new
        },
    ] {
        assert!(!l.event(sample(stale, now), now));
    }
    assert!(l.event(sample(new, now), now));
}

#[test]
fn malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent() {
    let now = Instant::now();
    let provider = Replay {
        register: TxOutcome::BadReply,
        ..Replay::default()
    };
    let mut l = Live::new(Fake::default(), provider, mpsc::channel().1, now);
    let unconfirmed = l.stream.api.source.unwrap();
    assert!(!l.event(sample(unconfirmed, now), now));
    l.api.task = Some(7);
    l.event(focus(7), now);
    assert_eq!(l.stream.api.attempts, 1);
    l.tick(now + RETRY);
    assert_eq!(l.stream.api.source.unwrap().task_id, 7);
    assert_eq!(l.stream.api.removals, 1);
    l.stop();
    l.cleanup();
    assert_eq!((l.stream.api.removals, l.stream.api.stops), (2, 1));
    assert!(l.stream.api.source.is_none());
    assert_eq!(l.api.stack_balance.get(), 0);
    assert_eq!(l.next(), None);
}

#[test]
fn removal_denial_permanently_disables_only_the_provider() {
    let now = Instant::now();
    let mut l = start(Fake::default(), now);
    let old = l.stream.api.source.unwrap();
    l.stream.api.unregister = TxOutcome::Security;
    l.event(focus(7), now);
    assert!(l.state().unavailable() && l.listening);
    l.event(focus(42), now);
    l.tick(now + MAX_BACKOFF);
    assert_eq!(l.focused, Some(42));
    assert!(!l.event(sample(old, now), now));
    assert_eq!(l.stream.api.attempts, 1);
    assert_eq!(l.stream.api.removals, 1);
}

#[test]
fn transient_focus_lookup_miss_polls_during_backoff_then_subscribes() {
    let now = Instant::now();
    let mut l = start(
        Fake {
            connected: false,
            dump: Focus {
                resumed: Some(7),
                ..Focus::default()
            },
            ..Fake::default()
        },
        now,
    );
    assert_eq!(l.state().focus_task(), Some(7));
    assert!(!l.listening);
    l.tick(now + POLL);
    assert_eq!(l.reconnect_at, Some(now + 3 * POLL));
    l.api.dump.denied = true;
    l.api.dump.resumed = None;
    l.tick(now + 2 * POLL);
    assert!(l.state().unavailable() && !l.stopped);
    l.api.connected = true;
    l.tick(now + 3 * POLL);
    assert_eq!(l.state().focus_task(), Some(42));
    assert!(l.listening && l.next().is_none());
    assert_eq!(l.stream.api.starts, 1);
}

#[test]
fn provider_retry_does_not_accept_a_pre_restart_snapshot() {
    let now = Instant::now();
    let mut l = start(
        Fake {
            task: None,
            async_dump: true,
            ..Fake::default()
        },
        now,
    );
    l.event(AppEvent::ProviderDied(1), now);
    l.tick(now + POLL);
    let reply = |id| {
        AppEvent::FocusDump(Focus {
            resumed: Some(id),
            ..Focus::default()
        })
    };
    l.event(reply(42), now + POLL);
    assert!(l.stream.api.source.is_none());
    l.tick(now + 2 * POLL);
    assert_eq!(l.api.dump_calls.get(), 2);
    l.event(AppEvent::ProviderDied(1), now + 2 * POLL);
    l.event(reply(7), now + 2 * POLL);
    assert_eq!(l.state().focus_task(), Some(7));
}

fn listener_only(now: Instant) -> Live<Fake, Replay> {
    start(
        Fake {
            task: None,
            dump: Focus {
                denied: true,
                ..Focus::default()
            },
            ..Fake::default()
        },
        now,
    )
}

#[test]
fn listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot() {
    let now = Instant::now();
    let mut l = listener_only(now);
    l.event(focus(42), now);
    l.stream.api.unregister = TxOutcome::Failed(-libc::EAGAIN);
    l.event(focus(7), now);
    l.tick(now + RETRY);
    assert_eq!(l.state().focus_task(), Some(7));
    assert_eq!(l.stream.api.attempts, 2);

    // An explicitly rejected task needs a new focus signal, not another retry.
    l.stream.api.register = TxOutcome::IllegalArgument;
    l.event(focus(9), now + RETRY);
    l.tick(now + 2 * RETRY);
    assert!(l.state().unavailable());
    assert_eq!(l.stream.api.attempts, 3);
}

#[test]
fn new_listener_gain_during_removal_backoff_survives_without_snapshot_access() {
    let now = Instant::now();
    let mut l = listener_only(now);
    l.event(focus(42), now);
    l.stream.api.unregister = TxOutcome::BadReply;
    l.event(focus(7), now);
    l.event(focus(8), now + POLL);
    l.tick(now + RETRY);
    assert_eq!(l.state().focus_task(), Some(8));
    assert_eq!(l.stream.api.attempts, 2);
}

#[test]
fn layer_readings_never_cross_layer_or_focus_generations() {
    let now = Instant::now();
    let mut live = Live::new(
        Fake::default(),
        Replay {
            available: Ok(Source::LayerLatency),
            ..Replay::default()
        },
        mpsc::channel().1,
        now,
    );
    let first = live.stream.api.source.unwrap();
    assert_eq!(first.metric, Metric::LayerFps);
    let reading = |id, ms, result| {
        AppEvent::Layer(crate::layer::Reading {
            id,
            at: now + Duration::from_millis(ms),
            result,
        })
    };
    let send = |l: &mut Live<Fake, Replay>, id, ms, result| {
        l.event(reading(id, ms, result), now + Duration::from_millis(ms))
    };
    assert!(live.state().unavailable());
    assert!(!live.event(sample(first, now), now)); // not a callback provider
    assert!(send(&mut live, first, 5, Ok((1, Some(60.0)))));
    assert_eq!(
        live.stream.measurement,
        Some((Some(Source::LayerLatency), Measurement::Active))
    );
    assert!(!send(&mut live, first, 10, Ok((1, None))));
    assert_eq!(live.state().stats().count(), 1);
    assert!(!send(&mut live, first, 15, Ok((2, None))));
    assert!(live.state().unavailable());
    assert_eq!(live.state().stats().count(), 0);
    assert!(send(&mut live, first, 20, Ok((2, Some(30.0)))));
    assert_eq!(live.state().stats().avg(), Some(30.0));
    assert!(!send(&mut live, first, 25, Err("timeout")));
    assert_eq!(
        live.stream.measurement,
        Some((
            Some(Source::LayerLatency),
            Measurement::Unavailable("timeout")
        ))
    );
    assert!(live.state().unavailable());
    live.event(focus(42), now + POLL);
    assert_eq!(live.stream.api.attempts, 1, "let the worker retry");
    live.event(focus(7), now + POLL);
    live.event(focus(42), now + POLL);
    let new = live.stream.api.source.unwrap();
    assert_ne!(new, first);
    assert!(!send(&mut live, first, 600, Ok((2, Some(120.0)))));
    assert!(send(&mut live, new, 650, Ok((2, Some(50.0)))));
    assert_eq!(live.state().stats().avg(), Some(50.0));
    live.tick(now + Duration::from_secs(4));
    assert!(live.state().unavailable());
    assert!(!live.event(
        reading(first, 10, Err(crate::layer::DENIED)),
        now + Duration::from_secs(5)
    ));
    assert!(live.provider_disabled());
    assert_eq!(live.stream.api.stops, 1);
}
