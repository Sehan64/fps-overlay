#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

# Device libraries below are link inputs for the embedded backends only.
set -eu
cd "$(dirname "$0")/.."
ROOT=$(pwd)
FL="$ROOT/build/full-lib"
case "$*" in
  ''|--offline) ;;
  *) echo 'usage: scripts/build.sh [--offline]' >&2; exit 2 ;;
esac
mkdir -p build/full-lib
# Platform libs live in build/full-lib/ (UNTRACKED proprietary device
# binaries, pulled by this script — never committed; SHA256SUMS records the
# known-good hashes). When a device IS attached, ALWAYS re-pull (overwrite)
# so a different device/OTA can never silently link stale copies; pulls
# retry (a cold adb daemon once failed every pull despite get-state
# succeeding — clean-clone build, 2026-12-21). With no device, pre-populated
# copies are hash-verified against SHA256SUMS before use. Missing = fail:
# a fresh clone therefore needs an attached device (or a seeded full-lib/).
MISSING=""
HAVE_DEVICE=""
if [ "$#" = 0 ] && adb get-state >/dev/null 2>&1; then
  HAVE_DEVICE=1
  adb wait-for-device >/dev/null 2>&1 || true
fi
for l in libgui.so libc++.so libutils.so libui.so libbinder.so libinput.so libnativewindow.so libbinder_ndk.so liblog.so; do
  if [ -n "$HAVE_DEVICE" ]; then
    pulled=""
    for attempt in 1 2 3; do
      if adb pull "/system/lib64/$l" "$FL/$l" >/dev/null 2>&1; then pulled=1; break; fi
      sleep 1
    done
    [ -n "$pulled" ] || MISSING="$MISSING $l"
  elif [ ! -s "$FL/$l" ]; then
    MISSING="$MISSING $l"
  else
    echo "using cached $FL/$l" >&2
  fi
done
if [ -n "$MISSING" ]; then
  echo "FAIL: missing device libraries:$MISSING" >&2
  echo "Attach the device (adb devices) and re-run; libs are pulled from /system/lib64 into build/full-lib/ at build time." >&2
  exit 1
fi
if [ -z "$HAVE_DEVICE" ]; then
  if ! (cd "$FL" && sha256sum -c SHA256SUMS >/dev/null 2>&1); then
    echo "FAIL: cached libs do not match build/full-lib/SHA256SUMS (stale/tampered cache?)" >&2
    exit 1
  fi
  echo "cached libs hash-verified against SHA256SUMS"
fi
export CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER="$ROOT/scripts/cc-ndk.sh"
cargo build --offline --locked --release --target aarch64-linux-android --target-dir target/m6/launcher
python3 -B scripts/build_backends.py
# The launcher ELF cannot describe imports of an embedded backend.
# Keep the passive scanners separate from both the release and the M5 evidence.
sh scripts/build_compat_probe.sh target/m6/aarch64-linux-android/release/fps-overlay target/m6/compat
sh scripts/build_compat_probe.sh target/m6/backends/libfps_qpr2_v4.so target/m6/qpr2-compat
