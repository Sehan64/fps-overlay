#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""M5n: distinguish unregister acknowledgements from actual callback lifetime."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
import os
import re
import subprocess
import sys
import time

from m5c_device import evidence_dir, install, shell, staging
from m5d_device import ROOT, check_maps, focus, is_home
from m5j_device import preflight
from m5n_trace import DRAIN_MS, analyze, spaced
from m5u_artifacts import CALLBACKS as PROBE
from loader_bundle import audit, compile_elf


class FocusChanged(Exception):
    """No valid comparison is possible when the observed task changes."""


def build():
    PROBE.parent.mkdir(parents=True, exist_ok=True)
    compile_elf(PROBE, '-fPIE', '-pie', '-U_GNU_SOURCE', '-DFPS_NO_MAIN',
                ROOT / 'probes/fps_callbacks.c', ROOT / 'resolver/fps_resolve.c',
                '-lbinder_ndk', '-ldl')
    audit(PROBE, allowed=('libc.so', 'libdl.so', 'libbinder_ndk.so'))
    print('probe sha256=' + sha256(PROBE.read_bytes()).hexdigest(), flush=True)


class Session:
    def __init__(self, process, path, program):
        self.process = process
        self.path = path
        self.program = program
        self.pid = None
        self.tasks = []
        self.removed = {}

    def trace(self):
        return self.path.read_text()

    def until(self, pattern, timeout=6):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            hit = re.search(pattern + r'\n', self.trace(), re.M)
            if hit:
                return hit
            if self.process.poll() is not None:
                break
            time.sleep(.05)
        raise RuntimeError(f'missing {pattern} in {self.path} (exit={self.process.poll()})')

    def send(self, line):
        self.process.stdin.write(line + '\n')
        self.process.stdin.flush()

    def watch(self, task):
        self.tasks.append(int(task))
        gen = len(self.tasks)
        self.send(f'watch {task}')
        self.until(fr'^register {gen} {task} [0-9]+')
        # Give the old stream time to drain, then observe several reporting
        # intervals. Never declare success merely because one sample arrived.
        deadline = time.monotonic() + 8
        time.sleep(4)
        # Slow foregrounds may dispatch far less often than every 500 ms.
        # Extend the observation rather than weakening the replay criteria.
        while time.monotonic() < deadline and self.process.poll() is None:
            readings = re.findall(fr'^sample {gen} {task} ([0-9]+) (\S+)\n', self.trace(), re.M)
            if any(float(fps) > 0 for _, fps in readings):
                if task not in self.removed or spaced(
                    [int(t) for t, _ in readings if int(t) > self.removed[task] + DRAIN_MS]
                ):
                    break
            time.sleep(.2)
        if focus()[0] != task:
            raise FocusChanged('foreground task changed during observation')

    def remove(self):
        self.send('remove')
        task = str(self.tasks[-1])
        reply = self.until(fr'^remove {len(self.tasks)} {task} ([0-9]+)')
        self.removed[task] = int(reply[1])

    def terminate(self):
        # Only signal our staged executable, even if a stale PID was reused.
        assert self.pid and self.process.poll() is None
        shell(f'test "$(readlink /proc/{self.pid}/exe)" = {self.program} && kill -9 {self.pid}')

    def confirm_exit(self):
        if shell(f'if test -e /proc/{self.pid}/exe; then readlink /proc/{self.pid}/exe; fi') == self.program:
            raise RuntimeError('staged diagnostic still running')

    def finish(self):
        # A remote Binder reference can outlive the last delivery. Allow a
        # bounded wait for destruction, with at least 3 s of observation.
        deadline = time.monotonic() + 25
        time.sleep(3)
        while self.process.poll() is None and time.monotonic() < deadline:
            if len(re.findall(r'^released ', self.trace(), re.M)) >= len(self.tasks):
                break
            time.sleep(.25)
        self.send('finish')
        rc = self.process.wait(timeout=5)
        if rc != 0:
            raise RuntimeError(f'probe failed: exit={rc}')
        self.confirm_exit()
        text = self.trace()
        print(text, end='')
        result, lines = analyze(text, self.tasks)
        print(*lines, sep='\n')
        print(f'{self.path.stem} result={result}', flush=True)
        return result


@contextmanager
def session(program, path):
    # ADB shell v2: no terminal echo, distinct stderr and remote exit status.
    with path.open('x') as out, subprocess.Popen(
        ['adb', 'shell', '-T', 'exec ' + program], stdin=subprocess.PIPE, stdout=out, text=True
    ) as process:
        s = Session(process, path, program)
        try:
            s.pid = int(s.until(r'^ready ([1-9][0-9]*)')[1])
            assert shell(f'readlink /proc/{s.pid}/exe') == program
            check_maps(s.pid, 'terminal')
            yield s
        finally:
            # EOF makes the native process attempt unregister on error, too.
            try:
                process.stdin.close()
            except BrokenPipeError:
                pass
            try:
                process.wait(timeout=4)
            except subprocess.TimeoutExpired:
                try:
                    if s.pid:
                        s.terminate()
                finally:
                    process.kill()


def cycle(s, task):
    s.watch(task)
    s.remove()


def switches(s, home):
    cycle(s, home)
    for _ in range(2):
        assert focus() == (home, False)
        try:
            shell('am start -W -a android.settings.SETTINGS')
            task, settings = focus()
            assert settings and task != home
            cycle(s, task)
        finally:
            if focus()[1]:
                shell('input keyevent KEYCODE_HOME')
                time.sleep(.6)
        assert focus() == (home, False)
        cycle(s, home)


def recovery(program, out, task):
    with session(program, out / 'killed.trace') as s:
        s.watch(task)
        samples = re.findall(fr'^sample 1 {task} [0-9]+ (\S+)$', s.trace(), re.M)
        if not any(float(v) > 0 for v in samples):
            print('recovery inconclusive: no positive callback before forced death')
            return 'inconclusive'
        s.terminate()
        status = s.process.wait(timeout=5)
        if status != 137:
            raise RuntimeError(f'unexpected ADB exit after SIGKILL: {status}')
        s.confirm_exit()
        print(s.trace(), end='')
        print('SIGKILL exit=137; staged process gone')
    assert focus()[0] == task
    with session(program, out / 'restart.trace') as s:
        cycle(s, task)
        return s.finish()


def run(mode, serial, sdk, prepared=None):
    digest = sha256(PROBE.read_bytes()).hexdigest()
    if prepared is not None and digest != prepared:
        raise ValueError('prepared callback probe SHA-256 mismatch')
    target = preflight(serial, sdk)
    assert shell('dumpsys power | grep "^  mWakefulness="') == 'mWakefulness=Awake'
    task, settings = focus()
    if mode == 'switches':
        assert not settings and is_home(task), 'start at unlocked user-0 Home'
    out = evidence_dir(f'm5n-{sdk}-')
    print('Evidence:', out.relative_to(ROOT), flush=True)
    (out / 'build.txt').write_text(f'{target[0]} sdk={sdk} page={target[1]} mode={mode}\n'
                                   f'probe sha256={digest}\n')
    with staging('m5n', (PROBE.name,)) as directory:
        program = directory + '/' + PROBE.name
        install(PROBE, program)
        if sha256(PROBE.read_bytes()).hexdigest() != digest:
            raise ValueError('callback probe changed during staging')
        assert focus()[0] == task
        if mode == 'recovery':
            result = recovery(program, out, task)
        else:
            with session(program, out / f'{mode}.trace') as s:
                if mode == 'switches':
                    switches(s, task)
                else:
                    cycle(s, task)
                    cycle(s, task)
                result = s.finish()
    assert preflight(serial, sdk) == target
    print(f'M5n {mode} SDK {sdk}: {result}', flush=True)
    return {'clean': 0, 'persistent': 1, 'inconclusive': 3}[result]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('offline', 'control', 'switches', 'recovery'))
    parser.add_argument('--sdk', choices=('33', '36'))
    parser.add_argument('--serial')
    parser.add_argument('--prepared', metavar='SHA256', help='use the offline probe with this exact hash')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Python assertions required')
    if args.mode != 'offline' and not (args.serial and args.sdk):
        parser.error('specify --serial and --sdk for device runs')
    if args.mode == 'offline' and args.prepared is not None:
        parser.error('--prepared is for device checks only')
    os.chdir(ROOT)
    if args.prepared is None:
        build()
    if args.mode == 'offline':
        subprocess.run([sys.executable, '-B', 'tests/m5n_replay.py'], check=True)
        return 0
    try:
        return run(args.mode, args.serial, args.sdk, args.prepared)
    except FocusChanged as error:
        print(f'M5n {args.mode} SDK {args.sdk}: inconclusive ({error})')
        return 3
    except (ValueError, FileNotFoundError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    sys.exit(main())
