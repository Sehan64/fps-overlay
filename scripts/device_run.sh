#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

# On-device launcher (run on device via adb shell): manages the background
# fps-overlay process with start/stop/status/log/help.
dir=$(cd "$(dirname "$0")" && pwd) || exit 1
BIN=$dir/fps-overlay
LOG=$dir/fps_overlay.log

# Match argv[0] exactly. A probe execs /proc/self/exe under a separate name;
# neither it nor a similarly named test/rollback executable is the daemon.
running() {
  for candidate in $(pidof fps-overlay 2>/dev/null); do
    # A process can disappear between pidof and read. The Android shell's
    # builtin reads just argv[0] and treats EOF/read errors as no match.
    if IFS= read -r -d '' program 2>/dev/null < "/proc/$candidate/cmdline" && [ "$program" = "$BIN" ]; then
      echo "$candidate"
    fi
  done
}

usage() {
  cat <<'EOF'
usage: fps_overlay.sh [COMMAND | OVERLAY_ARGS...]
  --stop          stop running overlay (SIGTERM, wait for teardown)
  --status        print pid, presentation and measurement (exit 1 if stopped)
  --compat        inspect the package in foreground
  --log           print /data/local/tmp/fps_overlay.log
  -h, --help      show this help
  [args...]       start overlay in background, forwarding args
EOF
}

case "${1:-}" in
  -h|--help)
    usage
    ;;
  --compat)
    exec "$BIN" "$@"
    ;;
  --stop)
    pid=$(running)
    if [ -n "$pid" ]; then
      kill -TERM $pid || exit 1
      count=0
      while [ -n "$(running)" ]; do
        count=$((count+1))
        if [ "$count" -ge 50 ]; then echo "still stopping pid=$pid" >&2; exit 1; fi
        sleep 0.1
      done
      echo "stopped"
    else
      echo "not running"
    fi
    ;;
  --status)
    pid=$(running)
    if [ -n "$pid" ]; then
      echo "running pid=$pid log=$LOG"
      if [ -r "$LOG" ]; then
        # Read once: a focus change between separate searches could pair a
        # current state with a sample from an earlier task. Old logs have no
        # measurement record; for those, keep the last legacy line as before.
        awk '
          /^backend=|^WARN terminal:|^fps-overlay terminal |^WARN .*draw-only|^WARN .*SKIPPING input attach|^WARN stack listener/ {
            messages[count++ % 4] = $0
          }
          /^presentation mode=/ { presentation = $0 }
          /^measurement source=/ {
            measurement = $0
            metric = $3
            state = $4
            detail = ""
          }
          /^live unavailable:|^FPS callback registered task=|^live fps task=|^live layer FPS / {
            if (!measurement || (state == "state=waiting" && /^FPS callback registered task=/) ||
                (state == "state=active" && ((metric == "metric=task_fps" && /^live fps task=/) ||
                 (metric == "metric=layer_fps" && /^live layer FPS .* fps=/)))) detail = $0
          }
          END {
            for (i = (count > 4 ? count - 4 : 0); i < count; i++) print messages[i % 4]
            if (presentation) print presentation
            if (measurement) print measurement
            if (detail) print detail
          }
        ' "$LOG"
      fi
      exit 0
    else
      echo "not running"
      exit 1
    fi
    ;;
  --log)
    if [ -f "$LOG" ]; then
      cat "$LOG"
    else
      echo "no log at $LOG" >&2
      exit 1
    fi
    ;;
  *)
    pid=$(running)
    if [ -n "$pid" ]; then
      echo "already running pid=$pid log=$LOG" >&2
      exit 1
    fi
    nohup "$BIN" "$@" > "$LOG" 2>&1 </dev/null &
    echo "started pid=$! log=$LOG"
    ;;
esac
