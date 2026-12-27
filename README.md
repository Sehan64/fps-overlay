# fps-overlay

A draggable FPS counter for Android. It shows how often Android presents
frames from the foreground task. Switching apps resets the average, minimum
and maximum. It runs as a native ARM64 executable from `adb shell`, without
an APK, root, Java, ART or `app_process`.

**Start with [0.1.0-m6k](docs/m6l-release.md).** The full overlay passed on
two Android 16 builds: Infinix X6873 and OPPO A6x CPH2819. Both used SDK
36.0, 4 KiB pages and shell UID 2000 with SELinux enforcing. See the
[exact firmware and results](docs/m6k-runtime.md) before assuming a phone
with the same model name will behave the same way.

[Install](#install-and-run) · [Options](#options) · [Troubleshooting](#troubleshooting) ·
[Build](#build-from-source) · [Test a device](docs/qualification.md) · [Roadmap](PLAN.md)

## Install and run

With the release ZIP, check its SHA-256 against the value [below](#verify-the-release),
then extract it into an empty directory. From that directory on a host with
ADB, replace `SERIAL` with the entry for your phone:

```sh
sha256sum -c SHA256SUMS
adb devices -l
export ANDROID_SERIAL=SERIAL
sh install.sh
adb shell sh /data/local/tmp/fps_overlay.sh --compat
```

The installer verifies the files and replaces the executable. An existing
process keeps running the old version until you restart it. The first command
below stops that instance, if present.

```sh
adb shell sh /data/local/tmp/fps_overlay.sh --stop
adb shell sh /data/local/tmp/fps_overlay.sh --stats --color --state /data/local/tmp/fps_overlay.state
adb shell sh /data/local/tmp/fps_overlay.sh --status
```

Scroll in an app for a few seconds. Look for `presentation mode=full` and
`metric=task_fps state=active`. Drag the counter to move it. The example
saves its position on exit. Omit `--stats` for a small circle.

Use `--log` in place of `--status` for the full log and `--stop` to quit.
For the previous package format, follow the [rollback steps](docs/m6l-release.md#roll-back).

## What works on my phone?

| Mode | What you get |
|---|---|
| `full` | A counter on the primary display that you can drag. |
| `draw-only` | A visible counter. Touches pass through to the app. Set its position with `--x` and `--y`. |
| `terminal` | FPS and task changes in the log or terminal, with no layer on screen. |

The launcher tries these modes in order on recognized firmware. On other
builds it defaults to terminal output where a measurement source is available.
For a ten-second foreground reading, stop the background process first, then run:

```sh
adb shell /data/local/tmp/fps-overlay --terminal --decimal --hold-secs 10
```

Android 13–15 and the known Android 17 revisions have unverified terminal
paths. Android 12 and 12L support passive inspection only. On Android 11,
add `--layer-fps` to request an estimate for one visible layer. It measures
a different quantity from task FPS. See [Android 11–17 compatibility](docs/research/compatibility.md)
for the exact version checks and [what the number means](docs/research/fps.md)
for sample timing.

## Options

Pass these to the executable or to `fps_overlay.sh` when starting a session.

| Option | Effect |
|---|---|
| `--stats` | Show FPS, AVG, MIN and MAX side by side. |
| `--decimal` | Show one decimal place instead of a whole number. |
| `--color` | Color the current FPS green at 55 or above, red below 30 and amber in between. |
| `--no-label` | Hide the circle's FPS caption. The four stats labels stay visible. |
| `--x N`, `--y N` | Override the saved position in logical pixels. Defaults: 40, 300. Rotation keeps the counter in view. |
| `--state FILE` | Load and save the position, including fractional coordinates. Without this option the position lasts one session. |
| `--hold-secs N` | Exit after N seconds. Zero, the default, runs until stopped. |
| `--verbose` | Log changes in the displayed reading. Terminal mode already logs each accepted sample. |
| `--terminal` | Skip graphics. Accepts `--stats`, `--decimal`, `--verbose`, `--hold-secs` and the Android 11 estimate. |
| `--layer-fps` | Request the Android 11 layer estimate. |
| `--compat` | Inspect the package and platform libraries without loading a backend or starting Binder. Use alone. |
| `--experimental` | Allow graphics trials on other SDK 36.0 builds or a draw-only trial on 36.1. |

Run `adb shell /data/local/tmp/fps-overlay --help` for the binary's usage.
Invalid arguments exit with status 2. See [manual diagnostics](docs/qualification.md#manual-diagnostics)
for synthetic values, stress tests and forced fallback modes.

## Troubleshooting

- **`package: invalid footer` and FPS in the log.** Measurement can work even
  when the file has no graphics modules. A raw Cargo build produces this
  symptom. Reinstall the complete package, restart it and check `--compat`.
- **No counter, or it won't drag.** Check the mode and downgrade reason in
  `--status`. A recognized profile in [the compatibility report](docs/research/compatibility.md#reading-a-compatibility-report)
  still needs to pass the graphics and input checks at startup.
- **`--` or `N/A`.** A stationary app may stop producing samples. Scroll or
  switch apps. `N/A` means the overlay lost focus or the measurement source.
  A completely blank circle points to [font loading](docs/research/rendering.md#text-and-color).
- **Already running.** Use `--stop` or end a foreground session with Ctrl-C.
  If an old root launch left `/data/local/tmp/fps_overlay.lock` inaccessible,
  confirm the process is gone before removing that stale file as its owner.

## Build from source

Run these commands from the repository root on ARM64 Android in Termux.
Use Rust with the `aarch64-linux-android` target, Android NDK r30, Python 3,
`readelf` and `aidl` with C++ support. Set `FPS_NDK_TOOLCHAIN` to the LLVM
prebuilt directory if it differs from the [linker default](scripts/cc-ndk.sh).
Cargo uses the vendored crates.

### Development builds

```sh
cargo test --offline --locked --target-dir target/m6/launcher --target aarch64-linux-android
cargo test --offline --locked --no-default-features --target-dir target/m6/terminal --target aarch64-linux-android
./scripts/build_terminal.sh
./scripts/build.sh
```

The terminal build needs no device libraries. For graphics, `build.sh`
refreshes the [nine link inputs](build/full-lib/SHA256SUMS) from the selected
Android 16 device. Use `./scripts/build.sh --offline` to require a matching
cache in `build/full-lib/` and skip ADB. The package excludes those libraries.

| Output | File |
|---|---|
| Development overlay (v1, three graphics modules) | `target/m6/aarch64-linux-android/release/fps-overlay` |
| Terminal only | `target/m6/terminal/aarch64-linux-android/release/fps-overlay` |
| [Development v2 package and test kits](docs/qualification.md#build-the-candidate-and-kits) | `target/m6/candidate/fps-overlay` |

With `ANDROID_SERIAL` set, `scripts/run_adb.sh --push` builds and installs v1.
Use `scripts/run_adb.sh --stats --color` to build, install and run in the
foreground, or add `--bg` **before** the overlay options for a background run.
For a terminal build use `scripts/run_adb.sh --terminal --hold-secs 10`.

If you already have the exact M6k candidate, `scripts/run_adb.sh --push-m6k`
checks its hash and installs it without rebuilding. Start it with the
[device launcher](#install-and-run). Using `run_adb.sh --bg` would replace it
with v1. The [M6m development changes](docs/evidence/release.md#m6m-runtime-io-reliability-2026-12-28)
still need full qualification.

### Verify the release

Run `sha256sum fps-overlay-0.1.0-m6k-arm64.zip` before extracting the ZIP.
The output should match this line:

```text
ea3ac30b894b332566f19f049e761021773757fc4b52e1f81126de932e2db30f  fps-overlay-0.1.0-m6k-arm64.zip
```

After extraction, run `sha256sum -c SHA256SUMS` in the extracted directory.
If you have the complete release directory, including the ZIP and its
checksum file, place it at `target/releases/fps-overlay-0.1.0-m6k-arm64/`.
From the repository root, verify all files without rebuilding:

```sh
python3 -B -S scripts/release.py --check
```

This source tree includes changes made after M6k. Use the [development
builds](#development-builds) for current code. Rebuilding the exact release
with `scripts/release.py` requires the archived M6l sources, the [recorded
toolchain](docs/evidence/release.md#m6l-release-stabilization-2026-12-28)
and nine matching device libraries. The script can fetch the 266 pinned
AOSP headers with `--fetch`. It rejects builds that differ from the
[tested hashes](docs/m6j-matrix.md#reproduction-and-rollback).

[How it works](docs/research/README.md) · [Test procedures](docs/qualification.md) ·
[Results and logs](docs/testing.md) · [Next release](PLAN.md)

## Repository layout

| Directory | Contents |
|---|---|
| `src/`, `resolver/`, `shim/` | Rust launcher, native Binder method lookup and C++ graphics adapters. |
| `scripts/`, `probes/` | Build and release tools, device launchers and native probe sources. |
| `tests/` | Host and device checks, [touch fixtures and Android source hashes](tests/fixtures/README.md). |
| `vendor/`, `third_party/` | Pinned Rust dependencies, Android headers and generated bindings. See [licenses and credits](#license-and-credits). |
| `docs/` | Implementation guides, qualification procedures and [sanitized test records](docs/testing.md). |

Keep generated files local. `build/full-lib/` holds device link inputs,
`cache/` holds Android source snapshots and test runs, and `target/` holds
builds, kits and releases. Some tests rely on the exact binaries and receipts
in these directories. To reset a debug build, clean only its debug directory.

## License and credits

Copyright 2026 Sehan64. The original code in fps-overlay is licensed under
the [Apache License, Version 2.0](LICENSE). Third-party components retain
their own licenses and notices.

- The [resolver](resolver/fps_resolve.c) adapts Sehan64’s CodeFetcher DEX
  parser and ZIP reader under the same Apache 2.0 license.
- The [Android headers](third_party/aosp-headers/) and [generated bindings](third_party/aidl-gen/)
  come from AOSP. See the source notices, including the BSD terms in
  [fdsan.h](third_party/aosp-headers/libc/include/android/fdsan.h). The
  [Android 15](third_party/aosp-15/README.md) and [Android 16 QPR2](third_party/aosp-16-qpr2/README.md)
  notes list the revisions and local changes.
- The libc++ configuration headers use the [Apache License 2.0 with LLVM
  Exceptions](third_party/libcxx-aosp/LICENSE.txt). The [SHA-256 implementation](third_party/xz-sha256/sha256.c)
  comes from XZ Utils and is in the public domain.
- Each [vendored Rust crate](vendor/) includes its license files. The
  [release script](scripts/m6l_notices.py) collects the MIT notices, the
  [foldhash Zlib license](vendor/foldhash/LICENSE) and native code notices
  in `THIRD-PARTY.txt`.
