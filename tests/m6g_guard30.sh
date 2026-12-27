#!/system/bin/sh
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

# API 30 has no getters for the fixed policy. Leave it alone. On display 0,
# freeze/thaw persist through these two settings for the current user (0).
[ "$#" -eq 2 ] || { [ "$#" -eq 3 ] && [ "$3" = restore ]; } || exit 2
auto=$1 user=$2
case "$auto:$user" in [01]:[0-3]) ;; *) exit 2 ;; esac

restore() {
    status=$?
    trap - EXIT
    trap '' HUP INT TERM PIPE
    failed=0
    put() {
        timeout -s KILL 2 cmd settings --user 0 put system "$@" </dev/null >/dev/null 2>&1 || failed=1
    }
    put user_rotation "$user"
    put accelerometer_rotation "$auto"
    [ "$status" -ne 0 ] || status=$failed
    exit "$status"
}

trap restore EXIT
trap 'exit 1' HUP INT TERM
[ "$#" -eq 2 ] || exit 0
dir=${0%/*}
"$dir/watch" "$dir/trial"
exit $?
