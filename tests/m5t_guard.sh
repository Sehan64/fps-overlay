#!/system/bin/sh
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

# The host can disappear after forcing landscape. Keep the saved policy on
# the device until the watchdog (and thus the draw trial) has exited.
[ "$#" -eq 4 ] || { [ "$#" -eq 5 ] && [ "$5" = restore ]; } || exit 2
rotation=$1 policy=$2 auto=$3 user=$4
case "$rotation" in free|'lock '[0-3]) ;; *) exit 2 ;; esac
case "$policy" in default|enabled|disabled|enabled_if_no_auto_rotation) ;; *) exit 2 ;; esac
case "$auto:$user" in [01]:[0-3]) ;; *) exit 2 ;; esac

put() {
    # Do not depend on a live ADB pipe, or skip later writes after a failure.
    timeout -s KILL 2 cmd "$@" </dev/null >/dev/null 2>&1 || failed=1
}

restore() {
    status=$?
    trap - EXIT
    trap '' HUP INT TERM PIPE
    failed=0
    if [ "$rotation" = free ]; then
        put window user-rotation free
    else
        put window user-rotation lock "${rotation#lock }"
    fi
    put window fixed-to-user-rotation "$policy"
    put settings --user 0 put system accelerometer_rotation "$auto"
    put settings --user 0 put system user_rotation "$user"
    [ "$status" -ne 0 ] || status=$failed
    exit "$status"
}

trap restore EXIT
trap 'exit 1' HUP INT TERM
[ "$#" -eq 4 ] || exit 0
dir=${0%/*}
"$dir/watch" "$dir/trial"
exit $?
