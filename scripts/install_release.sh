#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

# Shared by scripts/run_adb.sh and the standalone release (install.sh).
set -eu
M6K_SHA=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
V1_SHA=726a17639f889441214ed1f78ec4346b2a6b73535b9668b499d8bddc54f7428a
BIN_DEV=/data/local/tmp/fps-overlay
LAUNCHER_DEV=/data/local/tmp/fps_overlay.sh

push_package() (
  # Arguments: packaged binary, launcher script, FPSPACK version, optional pin.
  digest=$(sha256sum < "$1")
  digest=${digest%% *}
  if [ -n "${4:-}" ] && [ "$digest" != "$4" ]; then
    if [ "$3" = 2 ]; then label=M6k; else label=Rollback; fi
    echo "$label package hash mismatch: $1" >&2
    exit 1
  fi
  launcher=$(sha256sum < "$2")
  launcher=${launcher%% *}
  if [ -n "${ANDROID_SERIAL:-}" ]; then
    serial=$(adb get-serialno)
    [ "$serial" = "$ANDROID_SERIAL" ] || { echo 'Wrong ADB target' >&2; exit 1; }
  else
    adb wait-for-device
  fi
  stage=$(adb shell 'mktemp -d /data/local/tmp/fps-install.XXXXXXXX')
  case "$stage" in
    /data/local/tmp/fps-install.????????) ;;
    *) echo 'Invalid staging directory' >&2; exit 1 ;;
  esac
  case "${stage#/data/local/tmp/fps-install.}" in *[!a-zA-Z0-9]*) exit 1 ;; esac
  trap 'adb shell "rm -f $stage/fps-overlay $stage/fps_overlay.sh && rmdir $stage"' EXIT
  adb push "$1" "$stage/fps-overlay"
  adb push "$2" "$stage/fps_overlay.sh"
  remote=$(adb shell "sha256sum $stage/fps-overlay")
  [ "${remote%% *}" = "$digest" ] || { echo 'Device copy hash mismatch' >&2; exit 1; }
  remote=$(adb shell "sha256sum $stage/fps_overlay.sh")
  [ "${remote%% *}" = "$launcher" ] || { echo 'Device launcher hash mismatch' >&2; exit 1; }
  adb shell "chmod 755 $stage/fps-overlay $stage/fps_overlay.sh"

  # A raw Cargo launcher runs terminal FPS but cannot pass this inspection.
  report=$(adb shell "$stage/fps-overlay --compat")
  printf '%s\n' "$report"
  printf '%s\n' "$report" | grep -Fxq "package=$3 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true" || {
    echo "Expected a complete FPSPACK$3 package" >&2; exit 1;
  }
  if [ "$3" = 2 ]; then
    printf '%s\n' "$report" | grep -Fxq 'inventory=13 eligibleMask=7 offlineMask=8184' || {
      echo 'Unexpected module inventory' >&2; exit 1;
    }
  fi
  # Rename the executable last. A running instance keeps its original image.
  adb shell "mv -f $stage/fps_overlay.sh $LAUNCHER_DEV && mv -f $stage/fps-overlay $BIN_DEV"
  echo "Installed $BIN_DEV sha256=$digest"
)

# run_adb.sh sources the helper above and handles its own command line.
if [ "${0##*/}" = run_adb.sh ]; then return 0; fi

usage() { echo 'usage: ANDROID_SERIAL=SERIAL sh install.sh [--rollback]'; }
if [ "$#" -gt 1 ]; then usage >&2; exit 2; fi
case "${1:-}" in
  '') binary=fps-overlay; version=2; pin=$M6K_SHA ;;
  --rollback) binary=fps-overlay-v1; version=1; pin=$V1_SHA ;;
  --help|-h) usage; exit 0 ;;
  *) usage >&2; exit 2 ;;
esac
if [ -z "${ANDROID_SERIAL:-}" ]; then usage >&2; exit 2; fi
cd "$(dirname "$0")"
push_package "$binary" fps_overlay.sh "$version" "$pin"
