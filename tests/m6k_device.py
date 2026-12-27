#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Run one M6k gate on one explicitly named, pinned physical Android 16 target."""
import argparse
from contextlib import contextmanager, nullcontext
from hashlib import sha256
import os
import re
import secrets
import shlex
import subprocess
import threading
import time

from device_profile import INFINIX, OPPO
from m5c_device import ROOT, adb, install, shell
from m5d_device import cleanup
from m6j_run import passive
from m6k_measure import M6J, measure

EXE = ROOT / 'target/m6/candidate/fps-overlay'
FILES = ('fps-overlay', 'measure.sh', 'measure.pid', 'measure.rc', 'measure.log', 'session.log',
         'fps_overlay.sh', 'fps_overlay.log', 'state', 'fps-callbacks')
ACTIONS = ('inspect', 'cold', 'restart', 'soak', 'control', 'switches', 'stress', 'stress-draw',
           'visuals', 'rotation', 'routing', 'modes')


def preflight(serial, profile):
    assert adb('get-serialno') == serial
    assert profile.preflight() == 4096
    assert shell('getprop ro.build.version.sdk_full') == '36.0'
    assert shell('dumpsys window policy | grep "^ *inputRestricted="') == 'inputRestricted=false'
    assert shell('cmd window user-rotation') == 'lock 0'
    cleanup()
    # A failed or empty dumpsys can look like a successful negative grep.
    # Require live data from each service without recording other app names.
    for command, marker in [('SurfaceFlinger --list', 'NF'), ('input', '/^  RecentQueue:/')]:
        assert shell(f"set -o pipefail; dumpsys {command} | awk '"
                     + marker + " {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} "
                     "END {print seen+0, found+0}'") == '1 0'
    return (shell('cmd window fixed-to-user-rotation'), shell('settings get system screen_off_timeout'))


@contextmanager
def stage(profile):
    # Only clean paths generated here, including when a push or verification fails.
    directory = '/data/local/tmp/m6k.' + secrets.token_hex(4)
    exe = directory + '/fps-overlay'
    shell('mkdir -m 700 ' + directory)
    try:
        install(EXE, exe)
        assert shell('sha256sum ' + exe).split() == [M6J, exe]
        target = dict(fingerprint=profile.fingerprint, sdk='36', sdk_full='36.0', page=4096)
        report = passive(shell(exe + ' --compat'), '36.0', target)
        assert report == dict(profile=True, eligible=['full', 'draw']), report
        yield directory
        assert shell('sha256sum ' + exe).split() == [M6J, exe]
    finally:
        # Do not unlink an active worker's script, executable or evidence.
        shell(f'test ! -e {directory}/measure.pid || test -s {directory}/measure.rc')
        shell('rm -f ' + ' '.join(directory + '/' + file for file in FILES))
        shell('rmdir ' + directory)


@contextmanager
def motion(profile, action):
    """Exercise a scrollable list without opening any item. Stop on focus loss."""
    result = shell('am start -W -a android.settings.MANAGE_APPLICATIONS_SETTINGS')
    component = re.search(r'^Activity: (com.android.settings/[\w.$]+)$', result, re.M)
    assert component and 'ManageApplications' in component[1], result
    time.sleep(1)
    focus = shell('dumpsys window | grep mCurrentFocus=')
    focused = re.fullmatch(r'mCurrentFocus=Window[{]\w+ u0 (com.android.settings/[\w.$]+)[}]', focus)
    assert focused and 'ManageApplications' in focused[1], focus
    # Match the component, not the transient window token recreated by Settings.
    guard = 'dumpsys window | grep mCurrentFocus= | grep -F ' + shlex.quote(' u0 ' + focused[1] + '}')
    x, low, high = profile.width // 2, profile.height * 3 // 4, profile.height // 3
    stop = threading.Event()
    failures = []

    def scroll():
        start, end = low, high
        first = time.monotonic()
        try:
            while not stop.is_set():
                cmd = guard + f' >/dev/null && input swipe {x} {start} {x} {end} 640'
                subprocess.run(['adb', 'shell', cmd], check=True, timeout=10)
                start, end = end, start
                if stop.wait(50 if action == 'soak' and time.monotonic() - first > 8 else .15):
                    break
        except Exception as exc:
            failures.append(exc)

    worker = threading.Thread(target=scroll)
    worker.start()
    try:
        yield
    finally:
        stop.set()
        worker.join()
        if ' u0 ' + focused[1] + '}' in shell('dumpsys window | grep mCurrentFocus='):
            shell('input keyevent KEYCODE_BACK')
        if failures:
            raise RuntimeError('controlled scrolling interrupted') from failures[0]


def gate(action, directory, profile):
    if action in ('cold', 'restart', 'soak'):
        measure(directory, profile, action)
    elif action in ('control', 'switches', 'modes', 'stress', 'stress-draw'):
        import m6k_live
        if action == 'control':
            m6k_live.control(directory, profile)
        elif action == 'switches':
            m6k_live.switches(directory, profile)
        elif action == 'modes':
            m6k_live.modes(directory, profile)
        else:
            m6k_live.stress(directory, profile, 'draw' if action == 'stress-draw' else 'full')
    elif action != 'inspect':
        from m6k_interaction import interaction
        interaction(directory, profile, action)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=ACTIONS)
    parser.add_argument('--serial', required=True)
    parser.add_argument('--profile', choices=('infinix', 'oppo'), required=True)
    parser.add_argument('--scroll', action='store_true', help='temporarily scroll Android Settings to generate frames')
    args = parser.parse_args()
    if not __debug__ or not args.serial.strip():
        parser.error('assertions and explicit serial required')
    if args.scroll and args.action not in ('control', 'restart', 'cold', 'soak', 'modes'):
        parser.error('--scroll requires a live measurement')
    profile = OPPO if args.profile == 'oppo' else INFINIX
    assert sha256(EXE.read_bytes()).hexdigest() == M6J
    os.environ['ANDROID_SERIAL'] = args.serial
    print('ANDROID_SERIAL=' + shlex.quote(args.serial), 'kind=physical', 'sha256=' + M6J, flush=True)
    before = preflight(args.serial, profile)
    try:
        with stage(profile) as directory:
            with motion(profile, args.action) if args.scroll else nullcontext():
                gate(args.action, directory, profile)
    finally:
        assert preflight(args.serial, profile) == before, 'display settings changed'
    print('PASS M6k', profile.name, args.action, 'cleanup and display settings verified')


if __name__ == '__main__':
    main()
