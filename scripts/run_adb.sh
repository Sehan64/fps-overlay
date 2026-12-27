#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

# Build, push, and manage fps-overlay on an attached device via adb (uid 2000).
set -eu
cd "$(dirname "$0")/.."

. ./scripts/install_release.sh
BIN_LOCAL="target/m6/aarch64-linux-android/release/fps-overlay"
LAUNCHER_LOCAL="scripts/device_run.sh"

usage() {
  cat <<'EOF'
usage: scripts/run_adb.sh [COMMAND | OVERLAY_ARGS...]
  --push          build and push binary + launcher only
  --push-m6k      install the tested M6k candidate + launcher without rebuilding
  --loader-probe  test the isolated M5b package, update and rollback on device
  --terminal      build and run the API 30 terminal-only artifact (no shim)
  --bg [args...]  build, push, and start in background via fps_overlay.sh
  --stop          stop overlay on device
  --status        check whether overlay is running on device
  --log           print device overlay log
  -h, --help      show this help
  [args...]       build, push, and run in foreground via adb shell
EOF
}

push_all() {
  ./scripts/build.sh
  push_package "$BIN_LOCAL" "$LAUNCHER_LOCAL" 1
}

quote_args() {
  out=""
  for a in "$@"; do
    esc=$(printf '%s' "$a" | sed "s/'/'\\\\''/g")
    out="$out '$esc'"
  done
  printf '%s' "$out"
}

case "${1:-}" in
  -h|--help)
    usage
    ;;
  --push)
    push_all
    ;;
  --push-m6k)
    push_package target/m6/candidate/fps-overlay "$LAUNCHER_LOCAL" 2 "$M6K_SHA"
    ;;
  --loader-probe)
    exec python3 -B tests/loader_probe.py --device
    ;;
  --terminal)
    ./scripts/build_terminal.sh
    adb push target/m6/terminal/aarch64-linux-android/release/fps-overlay /data/local/tmp/fps-terminal
    adb shell chmod 755 /data/local/tmp/fps-terminal
    q=$(quote_args "$@")
    exec adb shell "/data/local/tmp/fps-terminal$q"
    ;;
  --stop)
    adb shell "sh '$LAUNCHER_DEV' --stop"
    ;;
  --status)
    adb shell "sh '$LAUNCHER_DEV' --status"
    ;;
  --log)
    adb shell "sh '$LAUNCHER_DEV' --log"
    ;;
  --bg)
    shift
    push_all
    q=$(quote_args "$@")
    adb shell "sh '$LAUNCHER_DEV'$q"
    ;;
  *)
    push_all
    q=$(quote_args "$@")
    exec adb shell "exec '$BIN_DEV'$q"
    ;;
esac
