#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Exercise development binaries on the awake Infinix without changing apps or settings."""
import argparse
import os
from pathlib import Path
import re
import secrets
import shlex

from device_profile import INFINIX
from m5c_device import ROOT, adb, install, shell


def idle():
    assert not shell('pidof fps-overlay', expect=1)
    assert not shell('pgrep -f "^fps-probe-v4 "', expect=1)
    # Require live dumps from both services. Do not log other apps' windows.
    for command, marker in [('SurfaceFlinger --list', 'NF'), ('input', '/^  RecentQueue:/')]:
        assert shell(f"set -o pipefail; dumpsys {command} | awk '"
                     + marker + " {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} "
                     "END {print seen+0, found+0}'") == '1 0'


def closed_pipe(command, marker, error):
    # Stop reading only once resources are live. Keep stderr separate so a
    # failed producer cannot masquerade as a successful sed exit.
    log = shell(f"set -o pipefail; {command} 2>{error} | sed '/^{marker}/q'", expect=1)
    assert log.splitlines()[-1].startswith(marker)
    assert 'stack listener registered epoch=' in log and 'FPS callback registered task=' in log
    diagnostic = shell('cat ' + error)
    assert diagnostic.count('fps-overlay: stdout:') == 1 and 'panicked' not in diagnostic
    idle()
    return log


def full(log):
    assert 'presentation mode=full downgrade=none' in log and ' input=true' in log
    assert INFINIX.attachment + ' dispatcher=verified' in log and 'FAIL ' not in log


def exercise(directory):
    exe, term = directory + '/fps-overlay', directory + '/terminal'
    state, error = directory + '/state', directory + '/stderr'
    live = f'{exe} --verbose --state {state} --hold-secs 3'
    full(closed_pipe(live + ' --x 61.25 --y 330.5', 'event loop hold=', error))
    assert shell('cat ' + state) == '61.25 330.5'

    # A quiet foreground app may have no fresh FPS sample. Require paired
    # callbacks and listener cleanup independently of frame cadence.
    log = shell(live)
    full(log)
    assert 'state loaded (61.25,330.5)' in log and 'exiting cleanly pos=(61.25,330.5)' in log
    registered = re.findall(r'FPS callback registered task=(\d+) generation=(\d+)', log)
    assert registered and registered == re.findall(r'FPS callback unregistered task=(\d+) generation=(\d+)', log)
    assert log.count('stack listener registered') == log.count('stack listener unregistered') == 1
    idle()

    # Leave room for the observed startup log and a little PID/task variation.
    # The next sample or loop summary crosses the file limit before state save.
    cap = directory + '/capped'
    limit = shell('ulimit -f 4 && cat /proc/self/limits | grep "Max file size"')
    budget = int(limit.split()[3])
    marker = 'event loop hold=3s input=true'
    padding = budget - len(log.split(marker)[0].encode()) - len(marker) - 24
    assert 0 < padding < budget <= 8192
    shell(f"printf '%{padding}s' '' >{cap}")
    msg = shell(f'ulimit -f 4 && {live} --x 63.25 --y 331.5 >>{cap}', expect=1)
    assert msg.count('fps-overlay: stdout:') == 1 and '(os error 27)' in msg
    full(shell('cat ' + cap))
    assert int(shell('wc -c <' + cap)) == budget
    assert shell('cat ' + state) == '63.25 331.5'
    idle()

    log = closed_pipe(term + ' --terminal --hold-secs 2', 'fps-overlay terminal pid=', error)
    assert 'presentation mode=terminal downgrade=none' in log

    # This firmware denies shell mkfifo. The Rust regression exercises a real
    # FIFO in Termux; here also check the packaged non-regular destination path.
    special = directory + '/nonregular'
    shell('mkdir ' + special)
    try:
        shell(f"printf '10 20%252s' '' >{state}")  # 257 bytes, valid prefix
        for path in (special, state):
            log = shell(f'timeout -s KILL 10 {exe} --state {path} --synthetic --hold-secs 1')
            full(log)
            assert 'state missing/corrupt' in log and 'exiting cleanly pos=(40,300)' in log
            if path == special:
                assert 'WARN state save failed: state path is not a regular file' in log
            else:
                assert shell('cat ' + state) == '40 300'
            idle()
    finally:
        shell('rmdir ' + special)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--serial', required=True)
    parser.add_argument('package', type=Path)
    parser.add_argument('terminal', type=Path)
    args = parser.parse_args()
    if not __debug__ or not args.serial.strip():
        parser.error('assertions and explicit serial required')
    package, terminal = args.package.resolve(), args.terminal.resolve()
    for path in (package, terminal):
        if not path.is_file() or not path.is_relative_to(ROOT):
            parser.error('expected a built executable in the repository: ' + str(path))
    os.chdir(ROOT)
    os.environ['ANDROID_SERIAL'] = args.serial
    print('ANDROID_SERIAL=' + shlex.quote(args.serial), flush=True)
    assert adb('get-serialno') == args.serial and INFINIX.preflight() == 4096
    assert shell('dumpsys window policy | grep "^ *inputRestricted="') == 'inputRestricted=false'
    idle()
    directory = '/data/local/tmp/m6m.' + secrets.token_hex(4)
    shell('mkdir -m 700 ' + directory)
    try:
        install(package, directory + '/fps-overlay')
        install(terminal, directory + '/terminal')
        exercise(directory)
    finally:
        files = ('fps-overlay', 'terminal', 'state', 'stderr', 'capped')
        shell('rm -f ' + ' '.join(directory + '/' + name for name in files))
        shell('rmdir ' + directory)
    print('PASS M6m full/terminal pipe closure, position restore, callback cleanup, capped log and invalid state')


if __name__ == '__main__':
    main()
