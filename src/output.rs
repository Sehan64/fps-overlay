// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Logging must never panic: release builds abort, skipping session cleanup.
use std::fmt::Arguments;
use std::io::{self, Write};
use std::process::ExitCode;
use std::sync::OnceLock;

static FAILURE: OnceLock<io::Error> = OnceLock::new();

macro_rules! log_line {
    ($($arg:tt)*) => { $crate::output::line(format_args!($($arg)*)) };
}

macro_rules! diagnostic {
    ($($arg:tt)*) => { $crate::output::diagnostic(format_args!($($arg)*)) };
}

pub fn line(args: Arguments<'_>) {
    if FAILURE.get().is_some() {
        return;
    }
    if let Err(err) = writeln!(io::stdout().lock(), "{args}") {
        if FAILURE.set(err).is_ok() {
            crate::request_stop();
        }
    }
}

pub fn diagnostic(args: Arguments<'_>) {
    let _ = writeln!(io::stderr().lock(), "{args}");
}

// Report only once, after teardown, even when both streams failed.
pub fn status() -> ExitCode {
    if let Some(err) = FAILURE.get() {
        diagnostic!("fps-overlay: stdout: {err}");
        ExitCode::FAILURE
    } else {
        ExitCode::SUCCESS
    }
}
