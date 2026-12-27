// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! One main-thread session for both front ends. Focus and measurement have
//! independent service epochs, permission latches and schedules.
use crate::binder::{self, choose_focused_child, AppEvent, FocusClient, TxOutcome};
use crate::dumpsys::Focus;
use crate::fps::{fmt_fps, FpsState};
use crate::provider::{cleanup_tx, Measurement, Metric, Provider, Source, Stream, RETRY};
use std::sync::mpsc::{self, Receiver};
use std::time::{Duration, Instant};

const POLL: Duration = Duration::from_millis(500);
const SETTLE: Duration = Duration::from_millis(300);
const MAX_BACKOFF: Duration = Duration::from_secs(8);

pub trait FocusTransport {
    /// False means a transient attach failure. Snapshots remain usable.
    fn connect(&mut self, epoch: usize) -> bool;
    fn disconnect(&mut self);
    fn register_stack(&self) -> TxOutcome;
    fn unregister_stack(&self) -> TxOutcome;
    fn focused_children(&self) -> Option<Vec<i32>>;
    fn can_query_focus(&self) -> bool;
    /// None means one FocusDump event will follow. Only one may be outstanding.
    fn request_dump(&mut self) -> Option<Focus>;
}

#[derive(Default)]
enum DumpState {
    #[default]
    Idle,
    Waiting(Option<Vec<i32>>),
    Superseded,
}

impl DumpState {
    fn invalidate(&mut self) {
        if matches!(self, Self::Waiting(_)) {
            *self = Self::Superseded;
        }
    }
}

pub struct Live<B: FocusTransport = FocusClient, P: Provider = Box<dyn Provider>> {
    api: B,
    events: Receiver<AppEvent>,
    stream: Stream<P>,
    focused: Option<i32>,
    pending_gain: bool,
    epoch: usize,
    connected: bool,
    listening: bool,
    stack_denied: bool,
    dump_denied: bool,
    dump: DumpState,
    pub stopped: bool,
    focus_at: Option<Instant>,
    reconnect_at: Option<Instant>,
    backoff: Duration,
}

impl Live {
    pub fn start(selection: Result<Source, &'static str>) -> Result<Self, &'static str> {
        let source = selection
            .and_then(|source| match source {
                Source::WindowManager | Source::LayerLatency => Ok(source),
                Source::SurfaceFlinger => Err("SurfaceFlinger listener not enabled"),
                #[cfg(test)]
                Source::Replay => Err("replay is not a live provider"),
            })
            .inspect_err(|&reason| Measurement::Unavailable(reason).report(None))?;
        let failed = |&reason: &&'static str| Measurement::Unavailable(reason).report(Some(source));
        let (tx, rx) = mpsc::channel();
        let (focus, provider): (_, Box<dyn Provider>) = if source == Source::LayerLatency {
            log_line!("live layer FPS source=sf_latency metric=layer_fps estimate=true");
            (
                binder::snapshot_focus(tx).inspect_err(failed)?,
                Box::new(crate::layer::Poller::default()),
            )
        } else {
            let (focus, provider) = binder::init(tx).inspect_err(failed)?;
            (focus, Box::new(provider))
        };
        Ok(Self::new(focus, provider, rx, Instant::now()))
    }
}

impl<B: FocusTransport, P: Provider> Live<B, P> {
    fn new(api: B, provider: P, events: Receiver<AppEvent>, now: Instant) -> Self {
        let mut live = Self {
            api,
            events,
            stream: Stream::new(provider),
            focused: None,
            pending_gain: false,
            epoch: 0,
            connected: false,
            listening: false,
            stack_denied: false,
            dump_denied: false,
            dump: DumpState::Idle,
            stopped: false,
            focus_at: None,
            reconnect_at: None,
            backoff: POLL,
        };
        live.stream.start(now);
        live.connect(now);
        live
    }

    pub fn state(&self) -> &FpsState {
        &self.stream.state
    }

    pub fn provider_disabled(&self) -> bool {
        self.stream.disabled()
    }

    pub fn next(&self) -> Option<Instant> {
        self.focus_at
            .into_iter()
            .chain(self.reconnect_at)
            .chain(self.stream.next())
            .min()
    }

    fn stop(&mut self) {
        self.stopped = true;
        self.focus_at = None;
        self.reconnect_at = None;
        self.cleanup();
    }

    fn connect(&mut self, now: Instant) {
        let Some(epoch) = self.epoch.checked_add(1) else {
            self.stream.clear("focus connection epoch exhausted", now);
            return self.stop();
        };
        self.epoch = epoch;
        self.connected = true;
        if !self.api.connect(epoch) {
            self.retry_focus(now);
            return self.seed(now);
        }
        self.reconnect_at = None;
        self.dump.invalidate();
        if !self.stack_denied {
            match self.api.register_stack() {
                TxOutcome::Ok => {
                    self.listening = true;
                    log_line!("stack listener registered epoch={epoch}");
                }
                TxOutcome::Failed(st) if st == -libc::EPIPE => return self.reconnect(now),
                outcome => {
                    self.stack_denied = outcome == TxOutcome::Security;
                    log_line!("WARN stack listener {outcome:?}; focus poller active (500ms)");
                }
            }
        }
        // Subscribe before querying to close the initial focus race.
        self.seed(now);
    }

    fn reconnect(&mut self, now: Instant) {
        self.focused = None;
        self.pending_gain = false;
        self.stream.clear("focus service disconnected", now);
        self.disconnect_focus();
        self.focus_at = None;
        self.retry_focus(now);
    }

    fn retry_focus(&mut self, now: Instant) {
        self.reconnect_at = Some(now + self.backoff);
        self.backoff = (self.backoff * 2).min(MAX_BACKOFF);
    }

    fn seed(&mut self, now: Instant) {
        let children = if self.api.can_query_focus() {
            self.api.focused_children()
        } else {
            None
        };
        // No cross-check is needed for an unambiguous Binder result.
        if self.dump_denied || children.as_ref().is_some_and(|ids| ids.len() == 1) {
            self.dump.invalidate();
            return self.finish_seed(now, children, Focus::default());
        }
        if !matches!(self.dump, DumpState::Idle) {
            self.focus_at = Some(now + POLL);
            return;
        }
        match self.api.request_dump() {
            Some(dump) => self.finish_seed(now, children, dump),
            None => self.dump = DumpState::Waiting(children),
        }
    }

    fn finish_seed(&mut self, now: Instant, children: Option<Vec<i32>>, dump: Focus) {
        self.pending_gain = false;
        self.dump_denied |= dump.denied;
        let task = match children.as_deref() {
            Some(ids) if !ids.is_empty() => choose_focused_child(ids, dump.resumed),
            // A root or stack can contain many leaves. It is not a task sample target.
            _ => dump.resumed,
        };
        if let Some(task) = task {
            if self.focused != Some(task) {
                log_line!(
                    "live seed task={task} (children={children:?} dumpsys_resumed={:?} dumpsys_root={:?})",
                    dump.resumed, dump.root
                );
            }
            self.focus(task, now);
        } else {
            self.focused = None;
            self.stream.clear("no reliable focus source", now);
            if self.dump_denied && !self.api.can_query_focus() {
                self.focus_at = None; // Only a future focus callback can restore service.
                if !self.listening && self.reconnect_at.is_none() {
                    self.stop();
                }
            } else {
                self.focus_at = Some(now + if self.listening { RETRY } else { POLL });
            }
        }
    }

    fn focus(&mut self, task: i32, now: Instant) -> bool {
        self.focus_at = (!self.listening).then_some(now + POLL);
        if self.reconnect_at.is_none() {
            self.backoff = POLL;
        }
        if self.focused != Some(task) && self.stream.disabled() {
            log_line!("focus task={task} (FPS unavailable)");
        }
        self.focused = Some(task);
        self.stream.target(task, now)
    }

    fn event(&mut self, event: AppEvent, now: Instant) -> bool {
        if let AppEvent::Layer(reading) = event {
            // The dump permission belongs to the process, not the old task.
            if reading.result == Err(crate::layer::DENIED) {
                self.stream.layer_denied();
                return false;
            }
        }
        if let AppEvent::FocusDump(result) = event {
            // Permission applies to the process even when the task is stale.
            self.dump_denied |= result.denied;
            // Consume even while disconnected: a late dump must never seed a
            // newer connection or undo an authoritative focus callback.
            if let DumpState::Waiting(children) = std::mem::take(&mut self.dump) {
                if self.connected && !self.stopped {
                    self.finish_seed(now, children, result);
                }
            }
            return false;
        }
        if let AppEvent::ProviderDied(epoch) = event {
            if !self.stopped {
                self.stream.died(epoch, now);
            }
            return false;
        }
        if self.stopped || !self.connected {
            return false;
        }
        match event {
            AppEvent::FocusDied(e) if e == self.epoch => self.reconnect(now),
            AppEvent::FocusChanged {
                epoch,
                task_id,
                focused,
            } if self.listening && epoch == self.epoch => {
                if focused && task_id > 0 {
                    self.dump.invalidate();
                    self.pending_gain = self.focus(task_id, now);
                } else {
                    if matches!(self.dump, DumpState::Waiting(_)) {
                        self.dump.invalidate();
                        self.focus_at = Some(now + SETTLE);
                    }
                    if self.focused == Some(task_id) {
                        self.pending_gain = false;
                        self.focused = None;
                        self.stream.clear("focus lost; waiting for next task", now);
                        self.focus_at = Some(now + SETTLE);
                    }
                }
            }
            AppEvent::MovedToFront(e) if self.listening && e == self.epoch => {
                self.pending_gain = false;
                self.dump.invalidate();
                self.focus_at.get_or_insert(now + SETTLE);
            }
            AppEvent::Layer(reading) if self.focused == Some(reading.id.task_id) => {
                return self.stream.layer(reading, now);
            }
            AppEvent::Fps(sample)
                if self.focused == Some(sample.id.task_id)
                    && sample.id.metric == Metric::TaskFps =>
            {
                return self.stream.sample(sample, now);
            }
            _ => {}
        }
        false
    }

    pub fn update(&mut self, terminal: bool, verbose: bool, decimal: bool) {
        while let Ok(ev) = self.events.try_recv() {
            if self.event(ev, Instant::now())
                && (terminal || verbose || self.stream.last_log.is_none())
            {
                let f = |x| fmt_fps(x, decimal);
                let text = f(self.state().fps().unwrap());
                if terminal || self.stream.last_log.as_ref() != Some(&text) {
                    let stats = self.state().stats();
                    let label = match self.stream.layer_id {
                        Some(layer) => format!(
                            "live layer FPS source=sf_latency metric=layer_fps layer={layer}"
                        ),
                        None => "live fps".into(),
                    };
                    log_line!(
                        "{label} task={} fps={text} samples={} avg={} min={} max={}",
                        self.state().focus_task().unwrap(),
                        stats.count(),
                        f(stats.avg().unwrap()),
                        f(stats.min().unwrap()),
                        f(stats.max().unwrap())
                    );
                    self.stream.last_log = Some(text);
                }
            }
        }
        self.tick(Instant::now());
    }

    fn tick(&mut self, now: Instant) {
        if self.stopped {
            return;
        }
        let retry = self.stream.tick(now);
        if retry {
            self.dump.invalidate();
            // With only a listener and no query, a verified gain may be the
            // only evidence we can obtain until the next app switch.
            if self.pending_gain {
                if let Some(task) = self.focused {
                    self.pending_gain = self.focus(task, now);
                    return;
                }
            }
        }
        if self.reconnect_at.is_some_and(|at| now >= at) {
            self.focus_at = None;
            self.connect(now);
        } else if self.connected && (retry || self.focus_at.is_some_and(|at| now >= at)) {
            self.focus_at = None;
            self.seed(now);
        }
    }

    fn cleanup(&mut self) {
        self.stream.shutdown();
        self.disconnect_focus();
    }

    fn disconnect_focus(&mut self) {
        self.dump.invalidate();
        if !self.connected {
            return;
        }
        self.connected = false;
        if self.listening {
            self.listening = false;
            let result = cleanup_tx(|| self.api.unregister_stack());
            if result == TxOutcome::Ok {
                log_line!("stack listener unregistered");
            } else {
                log_line!("WARN stack unregister {result:?}");
            }
        }
        self.api.disconnect();
    }
}

impl<B: FocusTransport, P: Provider> Drop for Live<B, P> {
    fn drop(&mut self) {
        self.cleanup();
    }
}

#[cfg(test)]
mod tests;
