// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! One measurement stream. Focus owns the desired task; this controller owns
//! any registration that still needs removal, even after samples are disabled.
use crate::binder::TxOutcome;
use crate::fps::FpsState;
use std::time::{Duration, Instant};

pub const RETRY: Duration = Duration::from_secs(2);
const IDLE: Duration = Duration::from_secs(3);
const INITIAL: Duration = Duration::from_millis(500);
const MAX_BACKOFF: Duration = Duration::from_secs(8);

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Source {
    WindowManager,
    SurfaceFlinger,
    LayerLatency,
    #[cfg(test)]
    Replay,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Metric {
    TaskFps,
    LayerFps,
}

impl Source {
    pub fn name(self) -> &'static str {
        match self {
            Self::WindowManager => "window_manager",
            Self::SurfaceFlinger => "sf_listener",
            Self::LayerLatency => "sf_latency",
            #[cfg(test)]
            Self::Replay => "replay",
        }
    }

    pub fn metric(self) -> Metric {
        match self {
            Self::LayerLatency => Metric::LayerFps,
            _ => Metric::TaskFps,
        }
    }
}

impl Metric {
    pub fn name(self) -> &'static str {
        match self {
            Self::TaskFps => "task_fps",
            Self::LayerFps => "layer_fps",
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Measurement {
    Waiting(&'static str),
    Active,
    Unavailable(&'static str),
}

impl Measurement {
    pub fn report(self, source: Option<Source>) {
        let name = source.map_or("none", Source::name);
        let metric = source.map_or(Metric::TaskFps, Source::metric).name();
        match self {
            Self::Waiting(reason) => {
                log_line!("measurement source={name} metric={metric} state=waiting reason={reason}")
            }
            Self::Active => log_line!("measurement source={name} metric={metric} state=active"),
            Self::Unavailable(reason) => log_line!(
                "measurement source={name} metric={metric} state=unavailable reason={reason}"
            ),
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct StreamId {
    pub source: Source,
    pub metric: Metric,
    pub task_id: i32,
    pub generation: u64,
}

impl StreamId {
    pub fn new(source: Source, task_id: i32, generation: u64) -> Self {
        Self {
            source,
            metric: source.metric(),
            task_id,
            generation,
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Sample {
    pub id: StreamId,
    pub fps: f32,
    /// Capture time at the provider, not when the UI drains the queue.
    pub at: Instant,
}

/// All methods run on the main thread. Samples and death notices arrive via
/// AppEvent. A failed start leaves no connection. A malformed registration
/// reply may still own a remote callback; remove it before changing targets.
pub trait Provider {
    fn availability(&self) -> Result<Source, &'static str>;
    fn start(&mut self, epoch: usize) -> bool;
    fn set_target(&mut self, id: StreamId) -> TxOutcome;
    fn remove(&mut self) -> TxOutcome;
    fn stop(&mut self);
}

impl Provider for Box<dyn Provider> {
    fn availability(&self) -> Result<Source, &'static str> {
        (**self).availability()
    }
    fn start(&mut self, epoch: usize) -> bool {
        (**self).start(epoch)
    }
    fn set_target(&mut self, id: StreamId) -> TxOutcome {
        (**self).set_target(id)
    }
    fn remove(&mut self) -> TxOutcome {
        (**self).remove()
    }
    fn stop(&mut self) {
        (**self).stop()
    }
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Connection {
    Offline,
    Ready(Source),
    Disabled,
}

pub struct Stream<P: Provider> {
    pub(super) api: P,
    pub state: FpsState,
    connection: Connection,
    epoch: usize,
    generation: u64,
    owned: Option<StreamId>,
    pub(super) layer_id: Option<i32>,
    last_sample: Option<Instant>,
    pub last_log: Option<String>,
    pub(super) measurement: Option<(Option<Source>, Measurement)>,
    retry: Option<Instant>,
    backoff: Duration,
}

impl<P: Provider> Stream<P> {
    pub fn new(api: P) -> Self {
        Self {
            api,
            state: FpsState::default(),
            connection: Connection::Offline,
            epoch: 0,
            generation: 0,
            owned: None,
            layer_id: None,
            last_sample: None,
            last_log: None,
            measurement: None,
            retry: None,
            backoff: INITIAL,
        }
    }

    pub fn disabled(&self) -> bool {
        self.connection == Connection::Disabled
    }

    pub fn next(&self) -> Option<Instant> {
        self.retry
            .into_iter()
            .chain(self.last_sample.map(|at| at + IDLE))
            .min()
    }

    fn report(&mut self, state: Measurement) -> bool {
        // Keep the selected metric even when its worker failed to start.
        let source = match self.connection {
            Connection::Ready(source) => Some(source),
            _ => self.api.availability().ok(),
        };
        if self.measurement == Some((source, state)) {
            return false;
        }
        state.report(source);
        self.measurement = Some((source, state));
        true
    }

    fn unavailable(&mut self, reason: &'static str) {
        self.state.set_unavailable();
        self.layer_id = None;
        self.last_sample = None;
        self.last_log = None;
        if self.report(Measurement::Unavailable(reason)) {
            if matches!(self.measurement, Some((Some(Source::LayerLatency), _))) {
                log_line!("live layer FPS unavailable: {reason}");
            } else {
                log_line!("live unavailable: {reason}");
            }
        }
    }

    fn disable(&mut self, reason: &'static str) {
        self.unavailable(reason);
        self.close();
        self.connection = Connection::Disabled;
    }

    fn disconnected(&mut self, now: Instant) {
        // A dead endpoint cannot retain a registration. Its old events are
        // rejected by epoch (death) or unique stream identity (samples).
        self.unavailable("FPS service disconnected");
        self.close();
        self.retry = Some(now + self.backoff);
        self.backoff = (self.backoff * 2).min(MAX_BACKOFF);
    }

    pub fn died(&mut self, epoch: usize, now: Instant) {
        if epoch == self.epoch && matches!(self.connection, Connection::Ready(_)) {
            self.disconnected(now);
        }
    }

    fn close(&mut self) {
        if matches!(self.connection, Connection::Ready(_)) {
            self.api.stop();
        }
        self.owned = None;
        self.retry = None;
        self.connection = Connection::Offline;
    }

    fn remove(&mut self) -> TxOutcome {
        let Some(old) = self.owned else {
            return TxOutcome::Ok;
        };
        let result = self.api.remove();
        if result == TxOutcome::Ok {
            self.owned = None;
            if old.metric == Metric::TaskFps {
                log_line!(
                    "FPS callback unregistered task={} generation={}",
                    old.task_id, old.generation
                );
            }
        }
        result
    }

    fn retire(&mut self, now: Instant) -> bool {
        match self.remove() {
            TxOutcome::Ok => return true,
            TxOutcome::Security if self.connection == Connection::Ready(Source::SurfaceFlinger) => {
                self.disable("removeFpsListener denied (READ_FRAME_BUFFER)")
            }
            TxOutcome::Security => self.disable("unregisterTaskFpsCallback permission denied"),
            TxOutcome::Failed(st) if st == -libc::EPIPE => self.disconnected(now),
            _ => {
                self.unavailable("FPS unregister failed; retry in 2s");
                self.retry = Some(now + RETRY);
            }
        }
        false
    }

    /// Try the selected provider even before the initial asynchronous seed.
    pub fn start(&mut self, now: Instant) {
        if self.connection != Connection::Offline {
            return;
        }
        let source = match self.api.availability() {
            Ok(source) => source,
            Err(reason) => return self.disable(reason),
        };
        let Some(epoch) = self.epoch.checked_add(1) else {
            return self.disable("FPS connection epoch exhausted");
        };
        self.epoch = epoch;
        if !self.api.start(epoch) {
            return self.disconnected(now);
        }
        self.connection = Connection::Ready(source);
        self.report(Measurement::Waiting("focus"));
    }

    pub fn clear(&mut self, reason: &'static str, now: Instant) {
        if self.disabled() {
            return;
        }
        self.unavailable(reason);
        if self.retry.is_none() {
            self.retire(now);
        }
    }

    /// True only if this focus gain can be retried after backoff. A stale
    /// task must be confirmed again, even if it came from a listener.
    pub fn target(&mut self, task_id: i32, now: Instant) -> bool {
        if self.disabled() || self.retry.is_some() {
            return self.retry.is_some();
        }
        self.start(now);
        let Connection::Ready(source) = self.connection else {
            return self.retry.is_some();
        };
        if self.state.focus_task() == Some(task_id)
            || (source == Source::LayerLatency
                && self.owned.is_some_and(|id| id.task_id == task_id))
        {
            return false;
        }
        self.layer_id = None;
        self.state = FpsState::default();
        self.last_log = None;
        self.last_sample = None;
        if !self.retire(now) {
            return self.retry.is_some();
        }
        let Some(generation) = self.generation.checked_add(1) else {
            self.disable("FPS generation exhausted");
            return false;
        };
        self.generation = generation;
        let id = StreamId::new(source, task_id, generation);
        match self.api.set_target(id) {
            TxOutcome::Ok => {
                self.owned = Some(id);
                self.backoff = INITIAL;
                if id.metric == Metric::LayerFps {
                    self.state.set_unavailable();
                    self.report(Measurement::Waiting("checking layer"));
                    log_line!("live layer FPS task={task_id} generation={generation} unavailable: checking layer");
                } else {
                    self.state.set_focus(task_id);
                    self.report(Measurement::Waiting("first sample"));
                    log_line!("live focus task={task_id} (stats reset)");
                    log_line!("FPS callback registered task={task_id} generation={generation}; waiting for first sample");
                }
            }
            TxOutcome::Security if source == Source::SurfaceFlinger => {
                self.disable("addFpsListener denied (READ_FRAME_BUFFER)")
            }
            TxOutcome::Security => self.disable("registerTaskFpsCallback permission denied"),
            TxOutcome::Failed(st) if st == -libc::EPIPE => self.disconnected(now),
            outcome => {
                if outcome == TxOutcome::BadReply {
                    self.owned = Some(id);
                }
                self.unavailable(if outcome == TxOutcome::IllegalArgument {
                    "stale task; re-seed in 2s"
                } else {
                    "FPS registration failed; re-seed in 2s"
                });
                self.retry = Some(now + RETRY);
                return outcome != TxOutcome::IllegalArgument;
            }
        }
        self.retry.is_some()
    }

    /// A retry needs a pending listener gain or a new snapshot.
    pub fn tick(&mut self, now: Instant) -> bool {
        if self.last_sample.is_some_and(|at| now >= at + IDLE) {
            self.last_sample = None;
            self.last_log = None;
            if self.layer_id.is_some() {
                self.unavailable("idle or no fresh verified presentation interval");
            } else {
                self.state.idle();
                self.report(Measurement::Unavailable(
                    "idle; waiting for a fresh FPS sample",
                ));
                log_line!("live unavailable: idle; waiting for a fresh FPS sample");
            }
        }
        if !self.retry.is_some_and(|at| now >= at) {
            return false;
        }
        self.retry = None;
        self.start(now);
        matches!(self.connection, Connection::Ready(_)) && self.retire(now)
    }

    pub fn layer_denied(&mut self) {
        if self.connection == Connection::Ready(Source::LayerLatency) {
            self.disable(crate::layer::DENIED);
        }
    }

    pub fn layer(&mut self, reading: crate::layer::Reading, now: Instant) -> bool {
        let crate::layer::Reading { id, at, result } = reading;
        if self.owned != Some(id)
            || id.metric != Metric::LayerFps
            || at > now
            || now.duration_since(at) >= IDLE
            || self.last_sample.is_some_and(|last| at <= last)
        {
            return false;
        }
        let (layer, fps) = match result {
            Ok(value) => value,
            Err(reason) => {
                self.unavailable(reason);
                return false;
            }
        };
        if self.layer_id != Some(layer) {
            self.unavailable("waiting for two verified presentation timestamps");
            self.layer_id = Some(layer);
        }
        let Some(fps) = fps else { return false };
        if self.state.focus_task().is_none() {
            self.state.set_focus(id.task_id);
        }
        self.sample(Sample { id, fps, at }, now)
    }

    pub fn sample(&mut self, sample: Sample, now: Instant) -> bool {
        if self.owned != Some(sample.id)
            || self.state.focus_task() != Some(sample.id.task_id)
            || !sample.fps.is_finite()
            || sample.fps <= 0.0
            || sample.at > now
            || now.duration_since(sample.at) >= IDLE
            || self.last_sample.is_some_and(|at| sample.at <= at)
        {
            return false;
        }
        self.last_sample = Some(sample.at);
        self.state.on_fps_sample(sample.fps);
        self.report(Measurement::Active);
        true
    }

    pub fn shutdown(&mut self) {
        if self.owned.is_some() {
            let result = cleanup_tx(|| self.remove());
            if result != TxOutcome::Ok {
                log_line!("WARN FPS unregister {result:?}");
            }
        }
        self.close();
        self.last_sample = None;
        self.state.set_unavailable();
    }
}

pub fn cleanup_tx(mut call: impl FnMut() -> TxOutcome) -> TxOutcome {
    match call() {
        TxOutcome::Failed(st) if st != -libc::EPIPE => call(),
        result => result,
    }
}
