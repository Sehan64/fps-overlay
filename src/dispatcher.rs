// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Independent evidence from InputDispatcher. A local WindowInfo parcel
//! round trip is necessary but does not say what the dispatcher installed.
use crate::input::Wire;
use std::time::{Duration, Instant};

#[derive(Clone, Copy)]
pub struct Region {
    pub x: f32,
    pub y: f32,
    pub width: i32,
    pub height: i32,
    pub display_width: i32,
    pub display_height: i32,
    pub rotation: i32,
}

impl Region {
    // Dispatcher reports native panel coordinates. Account for SF rounding
    // subpixel translations (including negative positions in the trial).
    fn matches(self, value: &str) -> bool {
        let Some(coords) = value.strip_prefix('[').and_then(|s| s.strip_suffix(']')) else {
            return false;
        };
        let Some((start, end)) = coords.split_once("][") else {
            return false;
        };
        let pair = |s: &str| -> Option<(i32, i32)> {
            let (x, y) = s.split_once(',')?;
            Some((x.parse().ok()?, y.parse().ok()?))
        };
        let (Some((l, t)), Some((r, b))) = (pair(start), pair(end)) else {
            return false;
        };
        let (x, y, w, h) = (self.x, self.y, self.width as f32, self.height as f32);
        let (dw, dh) = (self.display_width as f32, self.display_height as f32);
        if w <= 0. || h <= 0. || dw <= 0. || dh <= 0. || w > dw || h > dh {
            return false;
        }
        let (left, top, width, height) = match self.rotation {
            0 => (x, y, w, h),
            1 => (dh - y - h, x, h, w),
            2 => (dw - x - w, dh - y - h, w, h),
            3 => (y, dw - x - w, h, w),
            _ => return false,
        };
        r.checked_sub(l) == Some(width as i32)
            && b.checked_sub(t) == Some(height as i32)
            && (l as f32 - left).abs() <= 1.0
            && (t as f32 - top).abs() <= 1.0
    }
}

// Dump grammar follows the selected transport. Never infer a profile from
// the device's output: mismatches must disable touch, including on cleanup.
#[derive(Clone, Copy)]
struct Report {
    sdk: u8,
    monitor: &'static str,
}

impl From<Wire> for Report {
    fn from(wire: Wire) -> Self {
        let sdk = match wire {
            Wire::Sdk36 => 36,
            #[cfg(test)]
            Wire::Sdk30 => 30,
            #[cfg(test)]
            Wire::Sdk31 { .. } => 31,
            #[cfg(test)]
            Wire::Sdk32 { .. } => 32,
            #[cfg(test)]
            Wire::Sdk33 => 33,
            #[cfg(test)]
            Wire::Sdk34 => 34,
            #[cfg(test)]
            Wire::Sdk35 => 35,
            #[cfg(test)]
            Wire::Sdk36Qpr2 => 36,
            #[cfg(test)]
            Wire::Sdk37 | Wire::Sdk37Qpr2 => 37,
        };
        let monitor = if sdk < 36 || wire == Wire::Sdk36 {
            "monitor"
        } else {
            "isFocusMonitor"
        };
        Self { sdk, monitor }
    }
}

fn split_unique<'a>(text: &'a str, sep: &str) -> Option<(&'a str, &'a str)> {
    let (left, right) = text.split_once(sep)?;
    (!right.contains(sep)).then_some((left, right))
}

impl Report {
    fn lists(self, dispatch: &str) -> Option<(&str, &str)> {
        let current = dispatch
            .split("\nInput Dispatcher State at time of last ANR:")
            .next()?;
        if !current.starts_with("  DispatchEnabled: true\n  DispatchFrozen: false\n") {
            return None;
        }
        let (head, tail) = split_unique(current, "\n  Connections:")?;
        let (windows, channels) = if self.sdk >= 36 {
            (head, split_unique(tail, "\n  RecentQueue:")?.0)
        } else {
            let end = if self.sdk == 35 {
                "\n  TouchModePerDisplay:"
            } else {
                "\n  AppSwitch:"
            };
            (
                split_unique(head, "\n  RecentQueue:")?.0,
                split_unique(tail, end)?.0,
            )
        };
        let (_, windows) = windows.split_once("\n    Windows:")?;
        // Require actual list headings and an initial row or explicit empty
        // marker. A truncated dump cannot certify absence.
        let listed = |rows: &str, field: &str| {
            if rows.lines().next() == Some(" <none>") {
                return true;
            }
            rows.starts_with('\n')
                && rows.lines().nth(1).is_some_and(|line| {
                    line.trim_start()
                        .split_once(field)
                        .is_some_and(|(n, _)| n.parse::<u32>().is_ok())
                })
        };
        (listed(windows, ": name=") && listed(channels, ": channelName='"))
            .then_some((windows, channels))
    }

    fn window(self, row: &str, region: Region, owner: (u32, u32)) -> bool {
        let field = |key: &str| {
            let mut values = row.split(", ").filter_map(|s| s.strip_prefix(key));
            let first = values.next()?;
            values.next().is_none().then_some(first)
        };
        if field("displayId=") != Some("0")
            || field("ownerPid=").and_then(|s| s.parse().ok()) != Some(owner.0)
            || field("ownerUid=").and_then(|s| s.parse().ok()) != Some(owner.1)
            || !field("touchableRegion=").is_some_and(|r| region.matches(r))
        {
            return false;
        }
        if self.sdk >= 33 {
            return field("inputConfig=") == Some("NOT_FOCUSABLE")
                && if self.sdk < 35 {
                    field("hasToken=") == Some("true")
                } else {
                    field("token=")
                        .and_then(|s| u64::from_str_radix(s.strip_prefix("0x")?, 16).ok())
                        .is_some_and(|v| v != 0)
                };
        }
        if field("visible=") != Some("true")
            || field("paused=") != Some("false")
            || field("portalToDisplayId=") != Some("-1")
        {
            return false;
        }
        if self.sdk == 30 {
            field("canReceiveKeys=") == Some("false")
                && field("hasFocus=") == Some("false")
                && field("inputFeatures=") == Some("0x00000000")
                && matches!(field("flags="), Some("0x00000028" | "0x00000228"))
        } else {
            field("focusable=") == Some("false")
                && field("hasToken=") == Some("true")
                && matches!(field("inputFeatures="), Some("" | "0x0" | "0"))
                && field("flags=").is_some_and(|flags| {
                    let mut set = flags.split('|').map(str::trim);
                    set.clone().any(|f| f == "NOT_TOUCH_MODAL")
                        && set.all(|f| {
                            matches!(f, "NOT_TOUCH_MODAL" | "NOT_FOCUSABLE" | "LAYOUT_NO_LIMITS")
                        })
                })
        }
    }
}

// Return at most one exact match. Reject unfamiliar suffixes (#<layer-id>
// during removal), duplicate matches and references outside recognized IDs.
fn target<'a>(
    rows: &'a str,
    name: &str,
    prefix: &str,
    suffix: &str,
    server: bool,
) -> Result<Option<(u32, &'a str)>, ()> {
    let mut hit = None;
    for row in rows.lines().filter(|row| row.contains(name)) {
        let (index, fields) = row.trim_start().split_once(prefix).ok_or(())?;
        let index = index.parse::<u32>().map_err(|_| ())?;
        let (id, rest) = fields.split_once(suffix).ok_or(())?;
        let id = if server {
            id.strip_suffix(" (server)").ok_or(())?
        } else {
            id
        };
        if id == name {
            if hit.replace((index, rest)).is_some() {
                return Err(());
            }
        } else if rest.contains(name) || !id.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'_')
        {
            return Err(());
        }
    }
    Ok(hit)
}

fn matches_for(
    wire: Wire,
    text: &str,
    name: &str,
    expected: Option<Region>,
    owner: (u32, u32),
) -> bool {
    if ["DUMP TIMEOUT", "Permission Denial", "SecurityException"]
        .iter()
        .any(|s| text.contains(s))
    {
        return false;
    }
    let report = Report::from(wire);
    // ColorOS can repeat the dispatcher state in one dump. Require every
    // copy to agree, including window identity and the connection fd.
    let mut reports = text.split("Input Dispatcher State:\n").skip(1).peekable();
    let mut first = None;
    reports.peek().is_some()
        && reports.all(|dispatch| {
            let Some((windows, channels)) = report.lists(dispatch) else {
                return false;
            };
            let (prefix, suffix) = if report.sdk < 35 {
                (": name='", "', ")
            } else {
                (": name=", ", ")
            };
            let win = target(windows, name, prefix, suffix, false);
            let chan = target(channels, name, ": channelName='", "', ", report.sdk < 36);
            match (expected, win, chan) {
                (None, Ok(None), Ok(None)) => true,
                (Some(region), Ok(Some((_, win))), Ok(Some((fd, chan)))) => {
                    let identity = (win, fd, chan);
                    if first.get_or_insert(identity) != &identity {
                        return false;
                    }
                    let window = if report.sdk < 35 {
                        format!("windowName='{name}', ")
                    } else {
                        String::new()
                    };
                    report.window(win, region, owner)
                        && chan
                            == format!(
                                "{window}status=NORMAL, {}=false, responsive=true",
                                report.monitor
                            )
                }
                _ => false,
            }
        })
}

fn matches(text: &str, name: &str, expected: Option<Region>) -> bool {
    matches_for(
        Wire::Sdk36,
        text,
        name,
        expected,
        (std::process::id(), unsafe { crate::ffi::getuid() }),
    )
}

// Only during attachment and recovery. Never log the dump: it includes
// windows belonging to other applications.
pub fn verify(name: &str, expected: Option<Region>) -> bool {
    verify_with(name, expected, crate::dumpsys::input_snapshot)
}

fn verify_with(
    name: &str,
    expected: Option<Region>,
    mut snapshot: impl FnMut(Instant) -> Option<Vec<u8>>,
) -> bool {
    // Retries share one budget: never leave an unverified window touchable
    // for three full child timeouts after a transient failure.
    let deadline = Instant::now() + Duration::from_millis(550);
    for delay in [16, 32, 64] {
        let delay = Duration::from_millis(delay);
        if Instant::now() + delay >= deadline {
            break;
        }
        std::thread::sleep(delay);
        let Some(bytes) = snapshot(deadline) else {
            continue;
        };
        if matches(&String::from_utf8_lossy(&bytes), name, expected) {
            return true;
        }
    }
    false
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn require_one_matching_window_and_responsive_channel() {
        let r = Region {
            x: 40.,
            y: 300.,
            width: 500,
            height: 125,
            display_width: 1224,
            display_height: 2720,
            rotation: 0,
        };
        let dump = format!("Input Dispatcher State:\n  DispatchEnabled: true\n  DispatchFrozen: false\n    Windows:\n      0: name=fps_overlay, displayId=0, inputConfig=NOT_FOCUSABLE, touchableRegion=[40,300][540,425], ownerPid={}, ownerUid={}, token=0x2345\n  Connections:\n    1: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true\n  RecentQueue: length=10",std::process::id(),unsafe {crate::ffi::getuid()});
        let attached = |s: &str| matches(s, "fps_overlay", Some(r));
        assert!(attached(&dump));
        assert!(attached(&format!("{dump}\n{dump}")));
        let history = dump
            .split_once('\n')
            .unwrap()
            .1
            .replace("responsive=true", "responsive=false");
        let oppo = format!("{dump}\nInput Dispatcher State at time of last ANR:\n{history}");
        assert!(attached(&format!("{oppo}\n{oppo}")));
        for changed in [
            dump.replace("1: channelName", "2: channelName"),
            dump.replace("token=0x2345", "token=0x1234"),
            dump.replace("fps_overlay", "other"),
        ] {
            let conflict = format!("{dump}\n{changed}");
            assert!(!attached(&conflict));
            assert!(!matches(&conflict, "fps_overlay", None));
        }
        let mut attempts = [None, Some(dump.as_bytes().to_vec())].into_iter();
        assert!(verify_with("fps_overlay", Some(r), |_| attempts
            .next()
            .flatten()));
        assert!(!matches(&dump, "fps_overlay", None));
        assert!(matches(&dump, "another_overlay", None));
        assert!(!matches("Permission Denial", "fps_overlay", None));
        for (from, to) in [
            ("540,425", "541,425"),
            ("[540,425]", "[540,425][0,0][3,3]"),
            ("responsive=true", "responsive=false"),
            ("Frozen: false", "Frozen: true"),
            ("ownerPid=", "unknown="),
            ("RecentQueue:", ""),
            ("0: name=", "1: name=fps_overlay,\n0: name="),
            ("displayId=0", "displayId=1"),
        ] {
            assert!(!attached(&dump.replace(from, to)), "{from}");
        }
        let land = Region {
            rotation: 1,
            display_width: 2720,
            display_height: 1224,
            y: 1099.,
            ..r
        };
        assert!(land.matches("[0,40][125,540]"));
        assert!(!land.matches("[40,1099][540,1224]"));
        assert!(Region { rotation: 2, ..r }.matches("[684,2295][1184,2420]"));
        assert!(Region {
            rotation: 3,
            ..land
        }
        .matches("[1099,2180][1224,2680]"));
    }

    #[test]
    fn removal_distinguishes_other_identifiers_from_renamed_layers() {
        let removed = |window: &str, channel: &str| {
            let dump = format!("Input Dispatcher State:\n  DispatchEnabled: true\n  DispatchFrozen: false\n    Windows:\n      0: name={window}, id=60631, inputConfig=NO_INPUT_CHANNEL\n  Connections:\n    1: channelName='{channel}', status=NORMAL\n  RecentQueue: length=10");
            matches(&dump, "fps_overlay", None)
        };
        assert!(removed("fps_overlay_old", "other_fps_overlay"));
        assert!(!removed("fps_overlay#60631", "unrelated"));
        assert!(!removed("fps_overlay", "unrelated"));
        assert!(!removed("unrelated", "fps_overlay"));
        assert!(!removed("unrelated", "fps_overlay (server)"));
        assert!(!removed("foo, unknown=fps_overlay", "unrelated"));
    }

    #[test]
    fn versioned_dispatcher_requires_both_live_lists_and_one_exact_owner() {
        let region = Region {
            x: 40.,
            y: 300.,
            width: 500,
            height: 125,
            display_width: 1224,
            display_height: 2720,
            rotation: 0,
        };
        // Synthetic rows in the pinned dump formats, not OEM captures.
        for (i, wire) in Wire::all().into_iter().enumerate() {
            let name = if i < 5 {
                "'fps_overlay'"
            } else {
                "fps_overlay"
            };
            let policy = match i {
                0 => "paused=false, visible=true, portalToDisplayId=-1, hasFocus=false, canReceiveKeys=false, flags=0x00000228, inputFeatures=0x00000000",
                1 | 2 => "paused=false, visible=true, portalToDisplayId=-1, focusable=false, flags=NOT_TOUCH_MODAL, inputFeatures=0x0, hasToken=true",
                3 | 4 => "inputConfig=NOT_FOCUSABLE, hasToken=true",
                _ => "inputConfig=NOT_FOCUSABLE, token=0x3445",
            };
            let suffix = if i < 6 { " (server)" } else { "" };
            let window = if i < 5 {
                "windowName='fps_overlay', "
            } else {
                ""
            };
            let monitor = if i < 7 { "monitor" } else { "isFocusMonitor" };
            let win = format!("      0: name={name}, displayId=0, {policy}, touchableRegion=[40,300][540,425], ownerPid=1234, ownerUid=2000");
            let chan = format!("    22: channelName='fps_overlay{suffix}', {window}status=NORMAL, {monitor}=false, responsive=true");
            let recent = "\n  RecentQueue: length=0";
            let end = match i {
                0..=4 => "\n  AppSwitch: not pending",
                5 => "\n  TouchModePerDisplay: <none>",
                _ => recent,
            };
            let dump = format!("Input Dispatcher State:\n  DispatchEnabled: true\n  DispatchFrozen: false\n  Display: 0\n    Windows:\n{win}{}\n  Connections:\n{chan}{end}",if i < 6 {recent} else {""});
            let accepts = |text: &str, expected| {
                matches_for(wire, text, "fps_overlay", expected, (1234, 2000))
            };
            assert!(accepts(&dump, Some(region)), "{wire:?}");
            for change in [
                dump.replace("ownerUid=2000", "ownerUid=0"),
                dump.replace("ownerPid=1234", "ownerPid=1234, ownerPid=1234"),
                dump.replace(&win, &format!("{win}\n{win}")),
                dump.replace(&chan, &format!("{chan}\n{chan}")),
                dump.replace(monitor, "unknown"),
                dump.replace("channelName='fps_overlay", "channelName='fps_overlay_old"),
                dump.replace("responsive=true", "responsive=false"),
            ] {
                assert!(!accepts(&change, Some(region)), "{wire:?}: {change}");
            }
            for row in [&win, &chan] {
                assert!(!accepts(
                    &dump.replace(row, &row.replace("fps_overlay", "other")),
                    None
                ));
            }
            let gone = dump.replace("fps_overlay", "other");
            let stale = format!("{gone}\nInput Dispatcher State at time of last ANR:\n{dump}");
            assert!(!accepts(&stale, Some(region)));
            assert!(accepts(&gone, None));
            assert!(!accepts(gone.strip_suffix(end).unwrap(), None));
        }
    }
}
