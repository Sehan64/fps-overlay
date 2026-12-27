// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Primary-display focus snapshots from the bounded activity dump.
use std::collections::BTreeSet;
use std::process::Command;
use std::time::{Duration, Instant};

mod command;
pub(crate) use command::reap_timeout;

/// One leg of a layer poll. Pass the exact name as a single argument. On
/// Android 11, --proto must follow the explicitly named service.
pub fn surface_flinger(
    args: &[&str], limit: usize, deadline: Instant, cancel: &std::sync::atomic::AtomicBool,
) -> Result<Vec<u8>, &'static str> {
    let (status, bytes) = command::capture(
        Command::new("/system/bin/dumpsys").args(["-T", "150", "SurfaceFlinger"]).args(args),
        limit, deadline, Some(cancel),
    ).ok_or("SurfaceFlinger timeout or capture failure")?;
    if bytes.starts_with(b"Permission Denial") || bytes.starts_with(b"Permission denied") {
        return Err(crate::layer::DENIED);
    }
    if !status.success() || bytes.is_empty() {
        return Err("SurfaceFlinger dump unavailable");
    }
    Ok(bytes)
}

#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Focus {
    pub root: Option<i32>,
    pub resumed: Option<i32>,
    pub denied: bool,
}

fn task_id(field: &str, marker: char) -> Option<i32> {
    let number = field.strip_prefix(marker)?;
    if !number.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    number.parse().ok().filter(|&id| id > 0)
}

// The hash is hex on older releases and may be decimal on newer ones.
// Accept only complete records, never an ID embedded in a component or title.
fn record<'a>(value: &'a str, prefix: &str) -> Option<std::str::SplitAsciiWhitespace<'a>> {
    let body = value.trim_start().strip_prefix(prefix)?.strip_suffix('}')?;
    if body.contains(['{', '}', '\0', '\u{fffd}']) {
        return None;
    }
    let mut fields = body.split_ascii_whitespace();
    fields.next()?.bytes().all(|b| b.is_ascii_hexdigit()).then_some(fields)
}

fn root_id(value: &str) -> Option<i32> {
    let mut fields = record(value, "Task{")?;
    let id = task_id(fields.next()?, '#')?;
    for field in fields {
        if field.starts_with('#') {
            return None;
        }
        if let Some(stack) = field.strip_prefix("StackId=") {
            if stack.parse::<i32>().ok()? != id {
                return None;
            }
        }
    }
    Some(id)
}

fn activity_id(value: &str) -> Option<i32> {
    let mut fields = record(value, "ActivityRecord{")?;
    let user = fields.next()?.strip_prefix('u')?;
    let (package, class) = fields.next()?.split_once('/')?;
    if !user.bytes().all(|b| b.is_ascii_digit())
        || user.parse::<i32>().is_err()
        || package.is_empty()
        || class.is_empty()
        || class.contains('/')
    {
        return None;
    }
    let id = task_id(fields.next()?, 't')?;
    // Finishing, exiting or removal-pending records are not reliable targets.
    fields.next().is_none().then_some(id)
}

fn agree(slot: &mut Option<i32>, id: i32) -> Option<()> {
    if slot.is_some_and(|old| old != id) {
        return None;
    }
    *slot = Some(id);
    Some(())
}

fn snapshot(text: &str) -> Option<Focus> {
    let mut primary = false;
    let mut root = None;
    let mut leaves = BTreeSet::new();
    let mut focused = None;
    let mut summary = None;
    for line in text.lines().map(str::trim) {
        // RootWindowContainer emits one activities section per display. Its
        // final focused root and ATMS summary can refer to *any* display.
        if line.starts_with("Display #") {
            if primary || line != "Display #0 (activities from top to bottom):" {
                return None;
            }
            primary = true;
        } else if let Some(id) = line.strip_prefix("mTopFocusedDisplayId=") {
            if id != "0" {
                return None;
            }
        } else if let Some(value) = line
            .strip_prefix("topDisplayFocusedStack=")
            .or_else(|| line.strip_prefix("topDisplayFocusedRootTask="))
        {
            agree(&mut root, root_id(value)?)?;
        } else if let Some(value) = line
            .strip_prefix("mResumedActivity:")
            .or_else(|| line.strip_prefix("topResumedActivity="))
        {
            if !primary {
                return None;
            }
            leaves.insert(activity_id(value)?);
            if leaves.len() > 64 {
                // Same upper bound as the Binder child list.
                return None;
            }
        } else if let Some(value) = line.strip_prefix("Resumed:") {
            if !primary {
                return None;
            }
            agree(&mut focused, activity_id(value)?)?;
        } else if let Some(value) = line.strip_prefix("ResumedActivity:") {
            agree(&mut summary, activity_id(value)?)?;
        }
    }
    if !primary {
        return None;
    }
    // Multiple visible tasks may be resumed. Only the task display area's
    // focused activity can disambiguate them. A root ID may name a container.
    let resumed = match leaves.len() {
        0 => None,
        1 => leaves.first().copied(),
        _ => Some(focused.filter(|id| leaves.contains(id))?),
    };
    if (focused.is_some() && focused != resumed) || (summary.is_some() && summary != resumed) {
        return None;
    }
    Some(Focus { root, resumed, denied: false })
}

fn parse_output(text: &str, success: bool) -> Focus {
    if text.contains("Permission Denial")
        || text.contains("Permission denied")
        || text.contains("SecurityException")
    {
        return Focus { denied: true, ..Focus::default() };
    }
    if !success || text.contains("DUMP TIMEOUT") {
        return Focus::default();
    }
    snapshot(text).unwrap_or_default()
}

/// Give dumpsys a small margin beyond its own one-second service timeout.
pub fn run_dumpsys_tasks() -> Focus {
    let Some((status, bytes)) = command::capture(
        Command::new("/system/bin/dumpsys").args(["-t", "1", "activity", "activities"]),
        8 << 20,
        Instant::now() + Duration::from_millis(1200),
        Some(&crate::STOP),
    ) else {
        return Focus::default();
    };
    parse_output(&String::from_utf8_lossy(&bytes), status.success())
}

#[cfg(feature = "graphics")]
pub fn wm_density() -> Option<String> {
    let (status, bytes) = command::capture(
        Command::new("/system/bin/wm").arg("density"),
        16 << 10,
        Instant::now() + Duration::from_secs(1),
        Some(&crate::STOP),
    )?;
    status.success().then(|| String::from_utf8_lossy(&bytes).into_owned())
}

#[cfg(feature = "graphics")]
pub fn input_snapshot(deadline: Instant) -> Option<Vec<u8>> {
    let (status, bytes) = command::capture(
        Command::new("/system/bin/dumpsys").args(["-T", "250", "input"]),
        2 << 20,
        deadline.min(Instant::now() + Duration::from_millis(400)),
        None, // Dispatcher removal must still be confirmed during shutdown.
    )?;
    status.success().then_some(bytes)
}

#[cfg(test)]
mod tests {
    use super::{parse_output, Focus};

    const PRIMARY: &str = "Display #0 (activities from top to bottom):";
    const OTHER: &str = "Display #2 (activities from top to bottom):";
    const ROOT: &str =
        "topDisplayFocusedRootTask=Task{a586af2 #14965 type=standard A=10316:com.termux}";
    const LEAF: &str =
        "topResumedActivity=ActivityRecord{abc u0 com.termux/.TermuxActivity t14965}";

    fn primary(rows: &str) -> Focus {
        parse_output(&format!("{PRIMARY}\n{rows}\n"), true)
    }

    #[test]
    fn stack_and_root_task_dumps_keep_the_resumed_child() {
        // Android 11 ActivityStack and Android 12 Task share the old label.
        for header in [
            "topDisplayFocusedStack=Task{abc #1 visible=true type=home U=0 StackId=1 sz=1}",
            "topDisplayFocusedRootTask=Task{abc #1 type=home U=0 visible=true sz=1}",
        ] {
            let rows = format!(
                "    mResumedActivity: ActivityRecord{{def u0 com.launcher/.Home t2}}\n  {header}"
            );
            assert_eq!(primary(&rows), Focus { root: Some(1), resumed: Some(2), denied: false });
        }
    }

    #[test]
    fn captured_markers_are_independent() {
        assert_eq!(primary(ROOT), Focus { root: Some(14965), ..Focus::default() });
        assert_eq!(primary(LEAF), Focus { resumed: Some(14965), ..Focus::default() });
        let home =
            "topDisplayFocusedRootTask=Task{abc #1 type=standard A=100:com.android.launcher3}\n\
                    topResumedActivity=ActivityRecord{def u0 com.android.launcher3/.Launcher t2}";
        assert_eq!(primary(home), Focus { root: Some(1), resumed: Some(2), denied: false });
        assert_eq!(
            primary(&format!("{LEAF}\n{LEAF}\n{ROOT}")),
            Focus { root: Some(14965), resumed: Some(14965), denied: false }
        );
    }

    #[test]
    fn simultaneous_resumes_need_a_unique_focused_leaf() {
        // Two resumed rows in docs/evidence/prototypes.md. Neither ordering nor
        // an equal root ID proves which activity has focus.
        let a = "ActivityRecord{235658764 u0 example.app3/.MainActivity t15354}";
        let b = "ActivityRecord{180808095 u0 com.termux/.app.TermuxActivity t15352}";
        let leaves = format!("    topResumedActivity={b}\n    topResumedActivity={a}");
        let root = "topDisplayFocusedRootTask=Task{854f65b #15354 type=standard A=10307:example.app3}";
        assert_eq!(primary(&format!("{leaves}\n{root}")), Focus::default());
        let rows = format!("{leaves}\n    Resumed: {a}\n  ResumedActivity: {a}\n  {root}");
        assert_eq!(
            primary(&rows),
            Focus { root: Some(15354), resumed: Some(15354), denied: false }
        );
        for bad in [
            format!("Resumed: {b}\nResumed: {a}"),
            format!("Resumed: {b}\nResumedActivity: {a}"),
            "Resumed: ActivityRecord{abc u0 com.x/.Y t99}".into(),
        ] {
            assert_eq!(primary(&format!("{leaves}\n{bad}\n{root}")), Focus::default());
        }
    }

    #[test]
    fn rejects_wrong_or_unattributed_display() {
        for text in [
            format!("{LEAF}\n{ROOT}"),
            format!("{LEAF}\n{PRIMARY}\n{ROOT}"),
            format!("{OTHER}\n{LEAF}\n{ROOT}"),
            format!("{PRIMARY}\n{LEAF}\n{OTHER}\n{ROOT}"),
            format!("{OTHER}\n{PRIMARY}\n{LEAF}"),
            format!("{PRIMARY}\n{LEAF}\nmTopFocusedDisplayId=1"),
            format!("Display #0x1 (activities from top to bottom):\n{LEAF}"),
        ] {
            assert_eq!(parse_output(&text, true), Focus::default(), "{text}");
        }
    }

    #[test]
    fn malformed_or_conflicting_evidence_invalidates_the_snapshot() {
        for bad in [
            "topResumedActivity=ActivityRecord{abc u0 com.x/.Y t2147483648}",
            "mResumedActivity: ActivityRecord{abc u0 com.x/.Y t12bad}",
            "topResumedActivity=ActivityRecord{abc u0 com.x/.Y t-1}",
            "topResumedActivity=ActivityRecord{abc u0 com.x/.Y t13",
            "topResumedActivity=ActivityRecord{abc u0 com.x/.Y t13 t14965}",
            "ResumedActivity: ActivityRecord{abc u0 com.x/.Y t3}",
            "topDisplayFocusedRootTask=null",
            "topDisplayFocusedRootTask=Task{abc #0}",
            "topDisplayFocusedRootTask=Task{abc #14965 #23}",
            "topDisplayFocusedStack=Task{abc #14965 StackId=3}",
            "topDisplayFocusedRootTask=Task{abc #2 type=home}",
        ] {
            assert_eq!(primary(&format!("{ROOT}\n{LEAF}\n{bad}")), Focus::default(), "{bad}");
        }
        assert_eq!(primary(&format!("history {LEAF}\nextra={ROOT}")), Focus::default());
    }

    #[test]
    fn never_returns_a_partial_or_denied_result() {
        let text = format!("{PRIMARY}\n{LEAF}\n{ROOT}");
        assert_eq!(parse_output(&text, false), Focus::default());
        assert_eq!(parse_output(&format!("{text}\nDUMP TIMEOUT (1s)"), true), Focus::default());
        for error in
            ["Permission Denial: can't dump", "Permission denied", "java.lang.SecurityException"]
        {
            assert_eq!(
                parse_output(&format!("{text}\n{error}"), false),
                Focus { denied: true, ..Focus::default() }
            );
        }
    }
}
