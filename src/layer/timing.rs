// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Android 11 FrameTracker: the latency dump omits the current ring slot.
//! The refresh fallback and an already-signaled fence look identical. Only
//! processFencesLocked can change a *retained* pending actual to a timestamp.

const ROWS: usize = 128 - 1;
const PENDING: i64 = i64::MAX;
const FRESH_NS: i64 = 1_000_000_000;

struct Frame {
    desired: i64,
    actual: i64,
    ready: i64,
}

impl Frame {
    fn valid(&self) -> bool {
        self.actual > 0 && self.actual != PENDING
    }

    fn retained(&self, old: &Self) -> bool {
        self.desired == old.desired
            && (old.actual == PENDING || self.actual == old.actual)
            && (old.ready == PENDING || self.ready == old.ready)
    }
}

fn number(value: Option<&str>) -> Result<i64, &'static str> {
    value
        .filter(|s| !s.starts_with('+'))
        .and_then(|s| s.parse().ok())
        .ok_or("invalid latency field")
}

fn parse(dump: &str, now_ns: i64) -> Result<Vec<Frame>, &'static str> {
    let mut lines = dump
        .strip_suffix("\n\n")
        .ok_or("incomplete latency dump")?
        .split('\n');
    if !(1..PENDING).contains(&number(lines.next())?) {
        return Err("invalid refresh period");
    }
    let mut rows = Vec::with_capacity(ROWS);
    let mut last = 0;
    for _ in 0..ROWS {
        let mut fields = lines.next().ok_or("short latency history")?.split('\t');
        let row = Frame {
            desired: number(fields.next())?,
            actual: number(fields.next())?,
            ready: number(fields.next())?,
        };
        if fields.next().is_some() {
            return Err("extra latency column");
        }
        if row.valid() {
            if row.actual <= last || row.actual > now_ns {
                return Err("duplicate, regressed or future presentation");
            }
            last = row.actual;
        }
        rows.push(row);
    }
    // SurfaceFlinger appends one history per exact name match.
    if lines.next().is_some() {
        return Err("multiple latency histories");
    }
    Ok(rows)
}

#[derive(Default)]
pub(super) struct Estimator {
    rows: Vec<Frame>,
    poll_ns: i64,
    // Most recent witnessed fence; eligible as the next interval's start.
    anchor: Option<usize>,
}

impl Estimator {
    /// Supply CLOCK_MONOTONIC after the dump. A failed observation discards
    /// the baseline, as must a change of task, layer or focus generation.
    pub(super) fn observe(&mut self, dump: &str, now_ns: i64) -> Result<Option<f32>, &'static str> {
        let old = std::mem::take(self);
        if now_ns <= 0 || now_ns < old.poll_ns {
            return Err("invalid latency clock");
        }
        let mut next = Self {
            rows: parse(dump, now_ns)?,
            poll_ns: now_ns,
            anchor: None,
        };
        let sample = next.compare(&old)?;
        *self = next;
        Ok(sample)
    }

    fn compare(&mut self, old: &Self) -> Result<Option<f32>, &'static str> {
        let cutoff = self.poll_ns - FRESH_NS;
        if old.poll_ns < cutoff {
            return Ok(None);
        }
        // A desired time alone isn't a key (BufferStateLayer allows zero).
        // Strict time order gives a unique shift for the last settled row.
        let Some(pivot) = old.rows.iter().rposition(Frame::valid) else {
            return Ok(None);
        };
        let shift = self
            .rows
            .iter()
            .position(|row| row.actual == old.rows[pivot].actual)
            .and_then(|pos| pivot.checked_sub(pos))
            .ok_or("lost latency history overlap")?;
        let mut first = old
            .anchor
            .and_then(|index| index.checked_sub(shift))
            .filter(|&index| self.rows[index].actual >= cutoff);
        self.anchor = first;
        for (index, (row, prior)) in self.rows.iter().zip(&old.rows[shift..]).enumerate() {
            if !row.retained(prior) {
                return Err("inconsistent latency history");
            }
            if prior.actual == PENDING
                && row.valid()
                && row.actual >= cutoff
                && self.anchor.is_none_or(|start| index > start)
            {
                first.get_or_insert(index);
                self.anchor = Some(index);
            }
        }
        let (Some(start), Some(end)) = (first, self.anchor) else {
            return Ok(None);
        };
        if start == end {
            return Ok(None);
        }
        // Each retained row represents one latch. Count intervals only when
        // every row in the span has a strictly increasing, completed actual.
        // Only the two witnessed fence times enter the elapsed time.
        if !self.rows[start..=end].iter().all(Frame::valid) {
            return Err("incomplete presentation interval");
        }
        let span = self.rows[end].actual - self.rows[start].actual;
        Ok(Some(((end - start) as f64 * 1e9 / span as f64) as f32))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::fmt::Write;

    const MS: i64 = 1_000_000;

    // Desired and ready times intentionally give no useful timing clues.
    fn dump(actual: &[i64]) -> String {
        let mut output = String::from("16666667\n");
        for _ in actual.len()..ROWS {
            output.push_str("0\t0\t0\n");
        }
        for value in actual {
            writeln!(output, "0\t{value}\t1").unwrap();
        }
        output.push('\n');
        output
    }

    #[test]
    fn fence_endpoints_count_latches_across_variable_refresh_once() {
        let mut e = Estimator::default();
        assert_eq!(e.observe(&dump(&[MS, PENDING]), 9 * MS), Ok(None));
        let b = dump(&[MS, 10 * MS, 30 * MS, 40 * MS, PENDING]);
        assert_eq!(e.observe(&b, 41 * MS), Ok(None));
        assert_eq!(e.observe(&b, 45 * MS), Ok(None));
        let c = dump(&[MS, 10 * MS, 30 * MS, 40 * MS, 50 * MS, PENDING])
            .replacen("16666667", "8333333", 1);
        assert_eq!(e.observe(&c, 51 * MS), Ok(Some(75.0)));
        assert_eq!(e.observe(&c, 52 * MS), Ok(None));
        let d = dump(&[MS, 10 * MS, 30 * MS, 40 * MS, 50 * MS, 60 * MS]);
        assert_eq!(e.observe(&d, 63 * MS), Ok(Some(100.0)));
        assert_eq!(e.observe(&d, 64 * MS), Ok(None));
    }

    #[test]
    fn no_fence_evidence_no_sample_even_at_regular_intervals() {
        let mut e = Estimator::default();
        for n in 1..=8 {
            let rows = (1..=n).map(|i| i * 20 * MS).collect::<Vec<_>>();
            assert_eq!(e.observe(&dump(&rows), n * 20 * MS), Ok(None));
        }
        let pending = dump(&[PENDING, PENDING]);
        let mut e = Estimator::default();
        assert_eq!(e.observe(&pending, MS), Ok(None));
        assert_eq!(e.observe(&pending, 2 * MS), Ok(None));
        // No previously settled time to prove the alignment.
        assert_eq!(e.observe(&dump(&[10 * MS, 20 * MS]), 20 * MS), Ok(None));
    }

    #[test]
    fn ring_wrap_retains_a_unique_pivot_and_stable_ready_values() {
        let mut e = Estimator::default();
        let mut rows = (1..=125).map(|n| n * MS).collect::<Vec<_>>();
        rows.extend([PENDING, PENDING]);
        let a = dump(&rows).replacen(
            &format!("{PENDING}\t1"),
            &format!("{PENDING}\t{PENDING}"),
            1,
        );
        assert_eq!(e.observe(&a, 130 * MS), Ok(None));
        let mut b = rows[122..125].to_vec();
        b.extend([140 * MS, 160 * MS]);
        b.extend((161..=282).map(|n| n * MS));
        assert_eq!(e.observe(&dump(&b), 290 * MS), Ok(Some(50.0)));
    }

    #[test]
    fn idle_expires_anchor_and_stale_pending_transitions() {
        let mut e = Estimator::default();
        assert_eq!(e.observe(&dump(&[MS, PENDING]), 5 * MS), Ok(None));
        let b = dump(&[MS, 10 * MS, PENDING]);
        assert_eq!(e.observe(&b, 15 * MS), Ok(None));
        assert_eq!(e.observe(&b, 990 * MS), Ok(None));
        assert_eq!(
            e.observe(&dump(&[MS, 10 * MS, 1100 * MS]), 1110 * MS),
            Ok(None)
        );
        let mut e = Estimator::default();
        let a = dump(&[MS, PENDING, PENDING]);
        assert_eq!(e.observe(&a, 5 * MS), Ok(None));
        assert_eq!(e.observe(&a, 900 * MS), Ok(None));
        assert_eq!(
            e.observe(&dump(&[MS, 10 * MS, 20 * MS]), 1200 * MS),
            Ok(None)
        );
        assert!(e.observe(&a, 1000 * MS).is_err());
    }

    #[test]
    fn replacement_invalid_gaps_and_unstable_fields_cannot_make_endpoints() {
        let a = dump(&[MS, PENDING, PENDING, PENDING]);
        let b = dump(&[MS, 10 * MS, 20 * MS, 30 * MS]);
        for bad in [
            dump(&[2 * MS, 10 * MS, 20 * MS, 30 * MS]),
            dump(&[MS, 10 * MS, 0, 30 * MS]),
            dump(&[MS, 10 * MS, -1, 30 * MS]),
            dump(&[MS, 10 * MS, PENDING, 30 * MS]),
            dump(&[MS, 10 * MS, 10 * MS, 30 * MS]),
            dump(&[MS, 20 * MS, 10 * MS, 30 * MS]),
            dump(&[MS, 10 * MS, 20 * MS, 50 * MS]),
            b.replace("0\t10000000\t1", "7\t10000000\t1"),
            b.replace("0\t10000000\t1", "0\t10000000\t7"),
        ] {
            let mut e = Estimator::default();
            assert_eq!(e.observe(&a, 4 * MS), Ok(None));
            assert!(e.observe(&bad, 40 * MS).is_err());
            assert_eq!(e.observe(&b, 41 * MS), Ok(None));
        }
    }

    #[test]
    fn require_one_complete_well_formed_history() {
        let a = dump(&[MS]);
        for bad in [
            "16666667\n".into(),
            a[..a.len() - 1].to_owned(),
            a.replacen("16666667", "0", 1),
            a.replacen("0\t0\t0\n", "", 1),
            a.replacen("0\t0\t0", "0\t0", 1),
            a.replacen("0\t0\t0", "0\tbad\t0", 1),
            a.replacen("0\t0\t0", "0\t0\t0\t0", 1),
            a.replacen("0\t0\t0", "0\t9223372036854775808\t0", 1),
            format!("{a}{}", a.split_once('\n').unwrap().1),
        ] {
            assert!(Estimator::default().observe(&bad, MS).is_err());
        }
    }
}
