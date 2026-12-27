#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Run the actual one-file loader locally or as adb shell, apart from fps-overlay."""
from contextlib import contextmanager
import argparse
from hashlib import sha256
from pathlib import Path
import re
import shlex
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import loader_bundle as bundle


def shell(*args):
    return subprocess.check_output(['adb', 'shell', shlex.join(args)], text=True, timeout=20).strip()


@contextmanager
def destination(work, device):
    if not device:
        directory = work / 'local'
        directory.mkdir()
        yield str(directory / 'probe')
        return
    directory = shell('mktemp', '-d', '/data/local/tmp/fps-loader.XXXXXX')
    if not re.fullmatch(r'/data/local/tmp/fps-loader\.[A-Za-z0-9]{6}', directory):
        raise RuntimeError(f'bad temporary directory: {directory!r}')
    try:
        yield directory + '/probe'
    finally:
        shell('rm', '-f', directory + '/probe', directory + '/probe.next')
        shell('rmdir', directory)


class Runner:
    def __init__(self, work, path, device, expected_page=None):
        self.work = work
        self.path = path
        self.device = device
        self.expected_page = expected_page

    def execute(self, flag, *expected, code=0, staged=False):
        program = self.path + ('.next' if staged else '')
        cmd = ['adb', 'shell', program, flag] if self.device else [program, flag]
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, timeout=20)
        print(f'{flag} exit={proc.returncode} {proc.stdout.strip()}', flush=True)
        if proc.returncode != code or any(item not in proc.stdout for item in expected):
            raise RuntimeError(f'expected exit={code} and {expected}')
        if self.expected_page and code == 0 and flag in ('--compat', '--run'):
            if f'package=1 page={self.expected_page} entries=2 ' not in proc.stdout:
                raise RuntimeError(f'expected {self.expected_page}-byte runtime pages')

    def stage(self, data):
        dest = self.path + '.next'
        if self.device:
            source = self.work / 'upload'
            source.write_bytes(data)
            subprocess.run(['adb', 'push', str(source), dest], check=True,
                           stdout=subprocess.DEVNULL, timeout=20)
            shell('chmod', '755', dest)
            actual = shell('sha256sum', dest).split()[0]
        else:
            path = Path(dest)
            path.write_bytes(data)
            path.chmod(0o755)
            actual = sha256(path.read_bytes()).hexdigest()
        if actual != sha256(data).hexdigest():
            raise RuntimeError('staged artifact digest mismatch')

    def install(self, label, data, revision):
        print(f'{label} sha256={sha256(data).hexdigest()}', flush=True)
        self.stage(data)
        self.execute('--compat', 'entries=2 mode=inspect', staged=True)
        if self.device:
            shell('mv', self.path + '.next', self.path)
        else:
            Path(self.path + '.next').replace(self.path)
        self.verify(revision)

    def verify(self, revision):
        self.execute('--run', 'entries=2 mode=run', f'backend=1 result={10 + revision} local=yes',
                     f'backend=2 result={20 + revision} local=yes')


def malformed(original):
    # Recompute unrelated checksums to test structural checks independently.
    yield original[:-1], 'invalid footer'
    start = len(original) - 32 - bundle.FOOTER.size - 2 * bundle.ENTRY.size
    broken = bytearray(original)
    broken[start] ^= 1
    yield broken, 'index digest mismatch'
    entry = list(bundle.ENTRY.unpack_from(original, start))
    for field, value, reason in [(0, 2, 'duplicate backend'), (1, 9, 'unsupported ABI'),
                                 (2, entry[2] + 1, 'invalid payload range'),
                                 (3, 2**64 - 1, 'invalid payload range')]:
        broken = bytearray(original)
        fields = entry.copy()
        fields[field] = value
        bundle.ENTRY.pack_into(broken, start, *fields)
        broken[-32:] = sha256(broken[start:-32]).digest()
        yield broken, reason
    broken = bytearray(original)
    offset, length = entry[2:4]
    broken[offset + 18] = 3  # e_machine, EM_386
    yield broken, 'payload digest mismatch'
    entry[4] = sha256(broken[offset:offset + length]).digest()
    bundle.ENTRY.pack_into(broken, start, *entry)
    broken[-32:] = sha256(broken[start:-32]).digest()
    yield broken, 'invalid backend ELF'


def exercise(work, runner, launcher, backends):
    original = bundle.OUTPUT.read_bytes()
    runner.install('initial', original, 1)
    updated = bundle.pack(launcher, {i: bundle.build_backend(work, i, 2) for i in backends})
    runner.install('update', updated, 2)
    print('reject corrupt update and keep installed revision', flush=True)
    for data, reason in malformed(original):
        runner.stage(data)
        if reason == 'invalid footer':
            runner.execute('--help', 'usage:', staged=True)
        runner.execute('--run', reason, code=1, staged=True)
    runner.verify(2)

    # A forced DT_NEEDED and a real unresolved relocation exercise distinct
    # linker errors. The second backend must still work after each failure.
    bundle.build_backend(work, 99)
    absent = work / 'libfps_probe_99.so'
    missing = bundle.build_backend(work, 1, test_flags=('-Wl,--no-as-needed', absent))
    absent.unlink()
    runner.stage(bundle.pack(launcher, {1: missing, 2: backends[2]}))
    runner.execute('--help', 'usage:', staged=True)
    runner.execute('--compat', 'mode=inspect', staged=True)
    runner.execute('--run', 'load failed', 'libfps_probe_99.so', 'backend=2 result=21',
                   code=1, staged=True)
    for flags, reason in [(('-DUNRESOLVED_IMPORT', '-Wl,-z,undefs'), 'fps_probe_unavailable'),
                          (('-DTABLE_ABI=2',), 'incompatible table'),
                          (('-DTABLE_SIZE=8',), 'incompatible table')]:
        bad = bundle.build_backend(work, 1, test_flags=flags)
        runner.stage(bundle.pack(launcher, {1: bad, 2: backends[2]}))
        runner.execute('--run', reason, 'backend=2 result=21', code=1, staged=True)
    runner.install('rollback', original, 1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--device', action='store_true')
    parser.add_argument('--expect-page', type=int, choices=(4096, 16384))
    args = parser.parse_args()
    device = args.device
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        launcher, backends = bundle.build(work)
        with destination(work, device) as path:
            exercise(work, Runner(work, path, device, args.expect_page), launcher, backends)
    print('PASS package checks, isolated loads, update, rejection, rollback and cleanup')
