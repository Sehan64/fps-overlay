# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""M6k release measurements. Caller stages fps-overlay in a fresh private directory.

Remove measure.sh, session.log, measure.log and measure.rc with the stage.
Run with ANDROID_SERIAL set. The 10-minute test can outlive a Wi-Fi dropout.
"""
from functools import partial
import os
import re
import shlex
import subprocess
import time

from device_profile import Profile
from m5c_device import ROOT, adb, install, shell
from m5d_device import check_maps, cleanup
from m5g_device import analyze, verify_live


M6J = '9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324'
METRIC = 'measurement source=window_manager metric=task_fps state='
TRANSIENT = ('idle; waiting for a fresh FPS sample', 'focus lost; waiting for next task')


def checked(log, profile, *, killed=False):
    """Accept normal M6 transitions, but require a real sample from this launch."""
    lines = log.splitlines()
    assert lines.count('presentation mode=full downgrade=none') == 1
    assert sum(line.startswith('presentation ') for line in lines) == 1
    assert sum(line.startswith('attestation backend=full abi=arm64-v8a ids=pinned ')
               for line in lines) == 1
    assert not re.search(r'^(WARN|FAIL) ', log, re.M)
    sample = False
    active = False
    task = None
    for line in lines:
        if line.startswith('measurement '):
            assert line.startswith(METRIC), line
            state = line[len(METRIC):]
            active = state == 'active'
            assert active or state in ('waiting reason=focus', 'waiting reason=first sample') or any(
                state == 'unavailable reason=' + reason for reason in TRANSIENT), state
        elif line.startswith('FPS callback registered task='):
            task = re.match(r'FPS callback registered task=(\d+) generation=\d+;', line)[1]
        elif line.startswith('FPS callback unregistered task='):
            task = None
        # M5g includes the latest value in each resource snapshot *before*
        # the control log and repeats the final value *after* shutdown.
        elif task and line.startswith('live fps task='):
            m = re.fullmatch(r'live fps task=(\d+) fps=(\d+) samples=[1-9]\d* avg=\d+ min=\d+ max=\d+', line)
            assert active and m and m[1] == task, line
            sample |= int(m[2]) > 0
    assert sample, 'no positive FPS sample while registered'
    if killed:
        assert task and active and 'loop done ' not in log
        assert 'backend=full abi=4' in lines and profile.attachment + ' dispatcher=verified' in log
        assert 'event loop hold=20s input=true' in lines
        return
    # M5g predates the intentional idle and focus-loss records.
    expected = {'live unavailable: ' + reason for reason in TRANSIENT}
    return verify_live('\n'.join(line for line in lines if line not in expected), profile)


def forced_death(directory, profile, output):
    exe, log = directory + '/fps-overlay', directory + '/session.log'
    pid = int(shell(f'nohup {exe} --stats --verbose --hold-secs 20 >{log} 2>&1 </dev/null & echo $!'))
    assert pid > 1
    guard = f'test "$(readlink /proc/{pid}/exe)" = {exe}'
    try:
        shell(f'for i in $(seq 1 60); do grep -q "^live fps task=" {log} && exit 0; sleep .1; done; exit 1')
        check_maps(pid, 'full')
        raw = shell('cat ' + log)
        (output / 'killed.log').write_text(raw + '\n')
        assert f'pid={pid} uid=2000' in raw
        checked(raw, profile, killed=True)
        shell(f'{guard} && kill -KILL {pid}')
    except BaseException:
        shell(f'if {guard}; then kill -TERM {pid}; fi')
        raise
    time.sleep(0.6)
    cleanup()
    print('PASS exact staged process killed; dispatcher, layer and probe absent', flush=True)
    return pid


def collect(directory, mode, path):
    """Take incremental snapshots; require the remote exit code even after reconnect."""
    action = 'smoke' if mode == 'restart' else mode
    command = (f'sh measure.sh {action} >measure.log 2>&1 & worker=$!; '
               'echo "$worker" >measure.pid; wait "$worker"; echo $? >measure.rc')
    try:
        shell(f'cd {directory} || exit 1; '
              f'nohup sh -c {shlex.quote(command)} </dev/null >/dev/null 2>&1 & echo $!')
        return poll_measurement(directory, mode, path)
    except BaseException:
        # The detached measurement survives a Wi-Fi dropout. On a host abort,
        # signal only this stage's worker so its EXIT trap can restore the
        # timeout and stop the overlay. The trap may wait for a minute sample.
        shell(f'cd {directory} || exit 1; test -s measure.rc && exit 0; '
              'read -r worker <measure.pid || exit 1; '
              'case "$worker" in ""|*[!0-9]*) exit 1;; esac; '
              'test "$worker" -gt 1 && test "$(readlink /proc/$worker/cwd)" = "$PWD" && '
              f'test "$(tr "\\000" " " </proc/$worker/cmdline)" = "sh measure.sh {action} " && '
              'kill -TERM "$worker"')
        for _ in range(14):
            if shell(f'cd {directory} && (test -s measure.rc || sleep 5); '
                     'if test -s measure.rc; then echo finished; fi') == 'finished':
                break
        raise


def poll_measurement(directory, mode, path):
    # Check for completion before reading the log: a just-finished launch
    # cannot otherwise guarantee that this snapshot contains its final line.
    poll = (f'cd {directory} || exit 1; '
            'if test -s measure.rc; then cat measure.rc; else echo running; fi; cat measure.log')
    print('$', shlex.join(['adb', 'shell', poll]), '(poll until exit)', flush=True)
    deadline = time.monotonic() + {'restart': 35, 'cold': 290, 'soak': 760}[mode]
    previous = ''
    while time.monotonic() < deadline:
        time.sleep(12 if mode == 'soak' and previous else 2)
        try:
            result = subprocess.run(['adb', 'shell', poll], text=True, capture_output=True, timeout=15)
        except subprocess.TimeoutExpired:
            print('poll timed out; retaining previous snapshot', flush=True)
            continue
        if result.returncode:
            print(f'poll exit={result.returncode}: {result.stderr.strip()}', flush=True)
            continue
        rc, sep, current = result.stdout.partition('\n')
        assert sep and current.startswith(previous), 'measurement log changed or truncated'
        if current != previous:
            with path.open('a') as file:
                file.write(current[len(previous):])
            print(current[len(previous):], end='', flush=True)
            previous = current
        if rc != 'running':
            print(f'measure.sh exit={rc}', flush=True)
            path.with_suffix('.rc').write_text(rc + '\n')
            assert rc == '0'
            return current
    raise TimeoutError(f'No completed measurement: {directory}; last snapshot {path}')


def measure(directory: str, profile: Profile, mode: str):
    """Run one M5g-equivalent gate on the exact M6j candidate; return evidence path."""
    if not __debug__ or mode not in ('cold', 'restart', 'soak'):
        raise ValueError('require assertions and cold, restart or soak')
    if not re.fullmatch(r'/data/local/tmp/(?:fps-)?m6k\.[a-zA-Z0-9]{8}', directory):
        raise ValueError('require a private M6k stage')
    serial = os.environ['ANDROID_SERIAL']
    assert serial and adb('get-serialno') == serial
    assert shell('getprop ro.build.fingerprint') == profile.fingerprint
    digest = 'sha256sum ' + directory + '/fps-overlay'
    assert shell(digest).split()[0] == M6J
    cleanup()
    install(ROOT / 'tests/m5g_measure.sh', directory + '/measure.sh')
    ticks = int(shell('getconf CLK_TCK'))
    timeout = shell('settings get system screen_off_timeout')
    assert ticks > 0 and timeout.isdigit()
    evidence = ROOT / 'target/m6/m6k/measure'
    evidence.mkdir(parents=True, exist_ok=True)
    output = evidence / f'{profile.name}-{mode}-{time.time_ns()}'
    output.mkdir()
    print('M6k measurement:', output, flush=True)
    (output / 'target.txt').write_text(f'{serial}\n{profile.fingerprint}\n{directory}\n{M6J}\n'
                                       f'CLK_TCK={ticks}\nscreen_off_timeout={timeout}\n')
    killed = forced_death(directory, profile, output) if mode == 'restart' else None
    raw = collect(directory, mode, output / 'measure.log')
    assert adb('get-serialno') == serial and shell('getprop ro.build.fingerprint') == profile.fingerprint
    assert shell(digest).split()[0] == M6J
    assert shell('settings get system screen_off_timeout') == timeout
    cleanup()
    if killed:
        assert int(re.match(r'launch 1 pid=(\d+) ', raw)[1]) != killed
    analyze(raw, mode, ticks, partial(checked, profile=profile))
    return output
