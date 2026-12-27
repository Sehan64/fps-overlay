#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Infinix live M5c regression. Requires an unlocked phone and built artifacts.
Temporarily opens Settings; returns to the initially focused app in finally.
"""
from contextlib import contextmanager
from pathlib import Path
from hashlib import sha256
import os
import re
import secrets
import shlex
import subprocess
from tempfile import mkdtemp
import time

ROOT = Path(__file__).resolve().parents[1]
RELEASE = 'aarch64-linux-android/release/fps-overlay'


def evidence_dir(prefix):
    """Nest each probe's reports under its M5u stage, or cache/ when standalone."""
    cache = ROOT / 'cache'
    stage = os.environ.get('FPS_M5U_EVIDENCE')
    if stage is None:
        cache.mkdir(exist_ok=True)
        parent = cache
    else:
        parent = Path(stage).resolve()
        if not Path(stage).is_absolute() or cache not in parent.parents or not parent.is_dir():
            raise ValueError('FPS_M5U_EVIDENCE must be an existing absolute subdirectory of cache/')
    return Path(mkdtemp(dir=parent, prefix=prefix))


def adb(*args, expect=0):
    print('$', shlex.join(['adb', *args]), flush=True)
    result = subprocess.run(['adb', *args], text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, timeout=20)
    print(result.stdout, end='')
    print('exit=' + str(result.returncode), flush=True)
    assert result.returncode == expect, result.stdout
    return result.stdout.strip()


def shell(command, **kw):
    return adb('shell', command, **kw)


@contextmanager
def staging(prefix, files, *, after=None):
    """Create a private device directory and remove only known test files."""
    if not __debug__:
        raise RuntimeError('Device checks require Python assertions')
    # Choose and validate before creation. Never trust adb output as an rm
    # target. M5f needs this exact path length for its private lock fixture.
    directory = f'/data/local/tmp/{prefix}.{secrets.token_hex(4)}'
    if not re.fullmatch(r'/data/local/tmp/m5[a-z]\.[0-9a-f]{8}', directory):
        raise ValueError('invalid staging directory')
    if not all(re.fullmatch(r'[a-zA-Z0-9_][a-zA-Z0-9_.-]*', name) for name in files):
        raise ValueError('invalid staging filename')
    paths = ' '.join(directory + '/' + name for name in files)
    # No -p: if the directory exists we must neither use nor remove it.
    shell('mkdir -m 700 ' + directory)
    try:
        yield directory
    finally:
        shell('rm -f ' + paths)
        shell('rmdir ' + directory)
        if after is not None:
            after()


def foreground():
    for _ in range(5):
        line = shell('dumpsys activity activities | grep -e topResumedActivity -e topDisplayFocusedRootTask | head -5')
        m = re.search(r' u0 ([\w.$/]+) t(\d+)\b', line)
        if m:
            return m.groups()
        time.sleep(0.4)
    raise AssertionError('start from a normal user-0 activity')


def install(path, remote):
    adb('push', str(path.relative_to(ROOT)), remote)
    shell('chmod 755 ' + remote)
    assert shell('sha256sum '+remote).split()[0] == sha256(path.read_bytes()).hexdigest()


def check_log(log, stack=True):
    assert 'binderPoolStarts=1' in log and not re.search(r'^FAIL ', log, re.M) and 'live unavailable:' not in log
    assert 'live fps task=' in log and 'exiting cleanly' in log
    reg = re.findall(r'FPS callback registered task=(\d+) generation=(\d+)', log)
    unreg = re.findall(r'FPS callback unregistered task=(\d+) generation=(\d+)', log)
    assert reg and reg == unreg
    assert log.count('stack listener registered') == log.count('stack listener unregistered') == int(stack)
    return [task for task, _ in reg]


def switches(term, directory):
    original, a = foreground()
    assert not original.startswith('com.android.settings/'), 'start in an app other than Settings'
    back = 'am start --activity-reorder-to-front -n ' + shlex.quote(original)
    log = directory + '/live.log'
    cmd = term + ' --terminal --decimal --hold-secs 20'
    pid = int(shell(f'nohup {cmd} >{log} 2>&1 </dev/null & echo $!'))
    changed = False
    try:
        time.sleep(2)
        maps = shell(f'cat /proc/{pid}/maps | grep -E "lib(art|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u')
        assert 'libbinder_ndk.so' in maps and not re.search(r'lib(art|android_runtime|gui)[.]so', maps)
        changed = True
        shell('am start -a android.settings.SETTINGS')
        time.sleep(2)
        _, b = foreground()
        assert a != b
        shell(back)
        time.sleep(2)
        assert foreground()[1] == a
        changed = False
    finally:
        if changed:
            shell(back)
        shell(f'kill -TERM {pid}')
        time.sleep(0.5)
        data = shell('cat ' + log)
    tasks = check_log(data)
    assert tasks == [a, b, a], tasks
    sessions = data.split('FPS callback registered task=')[1:]
    for task, session in zip(tasks, sessions):
        assert re.search(rf'live fps task={task} fps=[\d.]+ samples=1 ', session), session
    print('PASS terminal A-B-A, reset, registration balance, maps, SIGTERM')


def main():
    shell('pidof fps-overlay', expect=1)
    with staging('m5c', ('terminal', 'combined', 'live.log')) as directory:
        term = directory + '/terminal'
        full = directory + '/combined'
        install(ROOT / 'target/terminal' / RELEASE, term)
        install(ROOT / 'target' / RELEASE, full)
        shell(term + ' --help')
        shell(term + ' --terminal --synthetic', expect=2)
        switches(term, directory)
        fallback = shell('FPS_OVERLAY_FORCE_NO_STACK=1 FPS_OVERLAY_FORCE_SEED_FAIL=1 ' +
                         term + ' --terminal --hold-secs 2')
        check_log(fallback, stack=False)
        assert 'poller active (500ms)' in fallback and 'children=None' in fallback
        direct = shell('FPS_OVERLAY_FORCE_WI_TIER=invalid ' + full + ' --terminal --hold-secs 2')
        check_log(direct)
        assert 'shimVersion' not in direct and 'display=' not in direct
        combined = shell(full + ' --stats --verbose --hold-secs 4')
        check_log(combined)
        assert 'input attached' in combined
        assert int(re.search(r'presented=(\d+)', combined)[1]) > 1
        assert not shell('dumpsys SurfaceFlinger --list | grep fps_overlay', expect=1)
        assert not shell('dumpsys input | grep fps_overlay', expect=1)
    print('PASS poll fallback, combined terminal, live graphics/input, teardown')


if __name__ == '__main__':
    main()
