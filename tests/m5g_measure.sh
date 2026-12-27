#!/system/bin/sh
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

# Launched in a fresh private adb shell staging directory by m5g_device.py.
# Measure on the phone so host transport time is outside the intervals.
set -eu
cd "$(dirname "$0")"
case "$1" in
    smoke) runs=1; hold=12 ;;
    cold) runs=20; hold=12 ;;
    soak) runs=1; hold=700 ;;
    *) exit 2 ;;
esac
pid=''
original_timeout=''
stop() {
    if [ -n "$original_timeout" ] && [ "$(settings get system screen_off_timeout)" = 1800000 ]; then
        settings put system screen_off_timeout "$original_timeout"
    fi
    if [ -n "$pid" ]; then
        kill -TERM "$pid" 2>/dev/null || true
        wait "$pid" || true
    fi
}
trap stop EXIT
trap 'exit 1' HUP INT TERM

# Leave enough time for all eleven samples, including an idle foreground.
# Restore the original timeout even on a failed sample or transport loss.
if [ "$1" = soak ]; then
    value=$(settings get system screen_off_timeout)
    case "$value" in ''|*[!0-9]*) exit 4 ;; esac
    if [ "$value" -le 700000 ]; then
        original_timeout=$value
        echo "temporary screen_off_timeout $value -> 1800000"
        settings put system screen_off_timeout 1800000
    fi
fi

sample() {
    read -r now rest < /proc/uptime
    mem=$(awk '/^Pss:/ {p=$2} /^Pss_Anon:/ {a=$2} /^Pss_File:/ {f=$2} /^SwapPss:/ {s=$2}
        /^Private_Dirty:/ {d=$2} END {if (!p) exit 1; print p,a+0,f+0,s+0,d+0}' /proc/"$pid"/smaps_rollup)
    fds=$(ls /proc/"$pid"/fd | wc -l)
    awk -v t="$now" -v mem="$mem" -v fds="$fds" '{print "sample",t,mem,fds,$20,$14,$15}' /proc/"$pid"/stat
    grep -E 'lib(artd?|android_runtime|gui|binder_ndk)[.]so' /proc/"$pid"/maps | cut -d/ -f2- | sort -u
    dumpsys input | grep "channelName='fps_overlay'"
    dumpsys power | grep '^  mWakefulness='
    grep '^live fps task=' session.log | tail -1
}

await_line() {
    left=240
    until grep -q "$1" session.log; do
        left=$((left-1))
        if [ "$left" -le 0 ] || ! kill -0 "$pid" 2>/dev/null; then
            cat session.log
            exit 3
        fi
        sleep .02
    done
}

run=1
while [ "$run" -le "$runs" ]; do
    : > session.log
    read -r start rest < /proc/uptime
    ./fps-overlay --stats --verbose --hold-secs "$hold" >session.log 2>&1 </dev/null &
    pid=$!
    await_line '^event loop '
    read -r ready rest < /proc/uptime
    await_line '^live fps task='
    read -r first rest < /proc/uptime
    echo "launch $run pid=$pid start=$start ready=$ready first=$first"
    if [ "$1" = soak ]; then
        echo 'sample uptime_s Pss_kB Anon_kB File_kB SwapPss_kB PrivateDirty_kB FDs threads user_ticks system_ticks'
        sample
        minute=1
        while [ "$minute" -le 10 ]; do
            sleep 60
            sample
            minute=$((minute+1))
        done
    else
        # The log precedes the render. Let a simultaneous focus change
        # settle and the replacement task deliver its first sample, too.
        sleep 1
    fi
    kill -TERM "$pid"
    wait "$pid"
    pid=''
    # Keep the complete control log and first/last FPS lines. Count every
    # change rather than publishing ten minutes of per-value updates.
    awk '/^live fps task=/ {if (++n==1) print; last=$0; next}
        {print} END {if (n>1) print last; print "fps_changes=" n}' session.log
    echo "stopped $run exit=0"
    run=$((run+1))
done
