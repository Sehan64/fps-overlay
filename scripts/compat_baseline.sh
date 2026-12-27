#!/system/bin/sh
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

# Run via adb shell sh -s < scripts/compat_baseline.sh. Restarts only the
# default --stats instance and leaves it running after the 10 minute sample.
set -eu
bin=/data/local/tmp/fps-overlay
log=/data/local/tmp/fps_overlay.log
pid=$(pidof fps-overlay)
[ "$(tr '\000' ' ' < /proc/$pid/cmdline)" = "$bin --stats " ] || exit 2
sha256sum "$bin"
getprop ro.build.fingerprint
kill -TERM "$pid"
tries=100
while kill -0 "$pid" 2>/dev/null; do
    tries=$((tries-1))
    [ "$tries" -gt 0 ] || exit 3
    sleep .05
done
read -r started rest < /proc/uptime
nohup "$bin" --stats >> "$log" 2>&1 </dev/null &
pid=$!
tries=200
while ! tail -50 "$log" | grep -A 40 "pid=$pid " | grep -q '^event loop '; do
    kill -0 "$pid"
    tries=$((tries-1))
    [ "$tries" -gt 0 ] || exit 4
    sleep .02
done
read -r ready rest < /proc/uptime
echo "pid=$pid start_uptime=$started ready_uptime=$ready"
echo 'uptime_s Pss_kB FDs threads user_ticks system_ticks'
for sample in 0 1 2 3 4 5 6 7 8 9 10; do
    if [ "$sample" -gt 0 ]; then sleep 60; fi
    read -r now rest < /proc/uptime
    pss=$(awk '/^Pss:/ {print $2}' /proc/$pid/smaps_rollup)
    fds=$(ls /proc/$pid/fd | wc -l)
    awk -v t="$now" -v mem="$pss" -v fds="$fds" '{print t,mem,fds,$20,$14,$15}' /proc/$pid/stat
done
