// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

/// FPS statistics since the last focus/task change. Only positive samples
/// accumulate (the initial 0.000 FPS report must not poison MIN/AVG).
#[derive(Clone, Debug, Default)]
pub struct Stats {
    count: u64,
    sum: f64,
    min: f32,
    max: f32,
}

impl Stats {
    pub fn reset(&mut self) {
        self.count = 0;
        self.sum = 0.0;
        self.min = 0.0;
        self.max = 0.0;
    }
    pub fn observe(&mut self, f: f32) {
        if self.count == 0 {
            self.min = f;
            self.max = f;
        } else {
            if f < self.min {
                self.min = f;
            }
            if f > self.max {
                self.max = f;
            }
        }
        self.count += 1;
        self.sum += f as f64;
    }
    pub fn count(&self) -> u64 {
        self.count
    }
    pub fn avg(&self) -> Option<f32> {
        if self.count == 0 {
            None
        } else {
            Some((self.sum / self.count as f64) as f32)
        }
    }
    pub fn min(&self) -> Option<f32> {
        if self.count == 0 {
            None
        } else {
            Some(self.min)
        }
    }
    pub fn max(&self) -> Option<f32> {
        if self.count == 0 {
            None
        } else {
            Some(self.max)
        }
    }
}

#[derive(Clone, Debug, Default)]
pub struct FpsState {
    focus_task: Option<i32>,
    fps: Option<f32>,
    stats: Stats,
    unavailable: bool,
}

impl FpsState {
    pub fn focus_task(&self) -> Option<i32> {
        self.focus_task
    }
    pub fn fps(&self) -> Option<f32> {
        self.fps
    }
    pub fn stats(&self) -> &Stats {
        &self.stats
    }
    #[cfg(any(feature = "graphics", test))]
    pub fn unavailable(&self) -> bool {
        self.unavailable
    }

    /// Foreground task changed (or first seed): reset stats + current FPS.
    pub fn set_focus(&mut self, task_id: i32) {
        self.focus_task = Some(task_id);
        self.fps = None;
        self.stats.reset();
        self.unavailable = false;
    }

    /// Record an FPS sample. Non-positive/non-finite samples are ignored
    /// entirely (initial 0.000 reports must not display as 0 or poison stats).
    pub fn on_fps_sample(&mut self, f: f32) {
        if !f.is_finite() || f <= 0.0 {
            return;
        }
        self.fps = Some(f);
        self.stats.observe(f);
        self.unavailable = false;
    }

    /// An idle task keeps its registration and positive sample history.
    pub fn idle(&mut self) {
        self.fps = None;
    }

    /// Availability or attribution lost: display shows N/A.
    pub fn set_unavailable(&mut self) {
        *self = Self { unavailable: true, ..Self::default() };
    }
}

/// Java `String.format("%.1f")` uses HALF_UP; Rust `{:.1}` uses ties-to-even.
/// `f32::round` is half-away-from-zero == HALF_UP for %.1f scaling.
/// Integer mode: `f32::round` matches `Math.round` for positive values.
pub fn fmt_fps(v: f32, decimal: bool) -> String {
    if decimal {
        format!("{:.1}", (v * 10.0).round() / 10.0)
    } else {
        format!("{}", v.round() as i64)
    }
}

#[cfg(test)]
mod fmt_tests {
    use super::*;
    #[test]
    fn half_up_ties() {
        // 59.25 is exact in f32: Java %.1f -> "59.3"; Rust {:.1} would give "59.2".
        assert_eq!(fmt_fps(59.25, true), "59.3");
        assert_eq!(fmt_fps(59.15, true), "59.2");
        assert_eq!(fmt_fps(0.05, true), "0.1");
        assert_eq!(fmt_fps(2.675, true), "2.7");
    }
    #[test]
    fn integer_rounding() {
        assert_eq!(fmt_fps(59.5, false), "60");
        assert_eq!(fmt_fps(59.4, false), "59");
        assert_eq!(fmt_fps(0.4, false), "0");
    }
    #[test]
    fn fps_stats_and_focus_reset() {
        let mut m = FpsState::default();
        assert_eq!(m.fps(), None);
        assert_eq!(m.stats().avg(), None);
        m.set_focus(42);
        // Zero/negative/non-finite samples are ignored completely.
        m.on_fps_sample(0.0);
        m.on_fps_sample(-3.0);
        m.on_fps_sample(f32::NAN);
        assert_eq!(m.fps(), None);
        assert_eq!(m.stats().count(), 0);
        m.on_fps_sample(60.0);
        m.on_fps_sample(30.0);
        m.on_fps_sample(90.0);
        assert_eq!(m.fps(), Some(90.0));
        assert_eq!(m.stats().count(), 3);
        assert_eq!(m.stats().avg(), Some(60.0));
        assert_eq!(m.stats().min(), Some(30.0));
        assert_eq!(m.stats().max(), Some(90.0));
        // Focus change resets everything back to placeholders.
        m.set_focus(7);
        assert_eq!(m.focus_task(), Some(7));
        assert_eq!(m.fps(), None);
        assert_eq!(m.stats().count(), 0);
        assert_eq!(m.stats().avg(), None);
        // Unavailable is cleared by the next valid sample / focus.
        m.set_unavailable();
        assert!(m.unavailable());
        m.on_fps_sample(120.0);
        assert!(!m.unavailable());
    }
}
