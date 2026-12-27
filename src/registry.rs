// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Registry v1: select a measurement protocol without consulting graphics.
//! Only exact SDK keys are recognized. The older releases have no sdk_full.
use crate::provider::Source;
use std::ffi::{c_char, CStr};

extern "C" {
    fn fps_native_check() -> *const c_char;
}

pub fn check_native() -> Result<(), String> {
    // A non-null pointer names a static C string.
    let reason = unsafe { fps_native_check() };
    if reason.is_null() {
        Ok(())
    } else {
        Err(unsafe { CStr::from_ptr(reason) }
            .to_string_lossy()
            .into_owned())
    }
}

pub type Selection = Result<Source, &'static str>;

pub fn measurement(sdk: &str, full: &str, layer: bool) -> Selection {
    let base = full.is_empty() || full.strip_suffix(".0") == Some(sdk);
    match (sdk, full, layer) {
        ("30", _, true) if base => Ok(Source::LayerLatency),
        (_, _, true) => Err("layer FPS requires SDK 30"),
        ("30", _, false) if base => Err("no task FPS on SDK 30; opt in with --layer-fps"),
        // Offline only in FPSPACK2. Live rejects this before any
        // service lookup; never fall through to the WMS callback protocol.
        ("31" | "32", _, false) if base => Ok(Source::SurfaceFlinger),
        ("33" | "34" | "35" | "36", _, false) if base => Ok(Source::WindowManager),
        ("36", "36.1", false) | ("37", "37.0" | "37.2", false) => Ok(Source::WindowManager),
        _ => Err("unknown SDK or minor version"),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn source_does_not_depend_on_graphics_or_guess_at_a_neighbor() {
        assert!(measurement("30", "", false).is_err());
        assert_eq!(measurement("30", "", true), Ok(Source::LayerLatency));
        for sdk in ["31", "32"] {
            assert_eq!(measurement(sdk, "", false), Ok(Source::SurfaceFlinger));
        }
        for (sdk, full) in [
            ("33", ""),
            ("34", ""),
            ("35", "35.0"),
            ("36", "36.0"),
            ("36", "36.1"),
            ("37", "37.0"),
            ("37", "37.2"),
        ] {
            assert_eq!(measurement(sdk, full, false), Ok(Source::WindowManager));
            assert!(measurement(sdk, full, true).is_err());
        }
        for (sdk, full) in [
            ("29", ""),
            ("31", "32.0"),
            ("35", "36.0"),
            ("36", "36.2"),
            ("37", ""),
            ("37", "37.1"),
            ("37", "37.20"),
            ("38", "38.0"),
        ] {
            assert!(measurement(sdk, full, false).is_err());
        }
    }
}
