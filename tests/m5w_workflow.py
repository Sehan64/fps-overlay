# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Exercise the offline reviewer with relocated M5u and M5v-style evidence."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from m5j_device import MILESTONES, OUTPUT, REVIEW
from m5k_checks import ADAPTERS
from m5t_rotation import READBACK
from m5u_artifacts import ROOT, paths
from m5u_device import GRAPHICS, prerequisites, save, trial_args, trials
from m5w_fps_tests import make_fps
from m5w_graphics_tests import factory_manifest, make_graphics, observations
from m5w_identity_tests import identity_log
from m5w_review import review
from m5w_transfer_tests import transfers


def manifest_sha(data):
    return sha256((json.dumps(data, indent=2) + '\n').encode()).hexdigest()


def prepare(sdk):
    plan = dict(action='prepare', sdk=sdk, status='passed', stages={})
    for group, files in paths(sdk).items():
        hashes = {p.relative_to(ROOT).as_posix(): sha256(str(p).encode()).hexdigest() for p in files}
        if group == 'terminal':
            hashes[OUTPUT.relative_to(ROOT).as_posix()] = REVIEW
        if group == 'factory' or group in GRAPHICS:
            native = {p.name: hashes[p.relative_to(ROOT).as_posix()] for p in files if p.suffix != '.json'}
            manifest = next(k for k in hashes if k.endswith('/manifest.json'))
            hashes[manifest] = manifest_sha(factory_manifest(sdk, hashes) if group == 'factory' else native)
        plan['stages'][group] = dict(exit=0, status='passed', hashes=hashes)
    return plan


def reports(folder, name, sdk, identity, hashes, prefix):
    def report(mode):
        directory = folder / f'{mode.lower()}-{sdk}-fixture'
        directory.mkdir()
        return directory

    if name in GRAPHICS:
        adapter = ADAPTERS[sdk]
        mode = {'move': 'M5r', 'stress': 'M5s', 'rotation': 'M5t'}[name]
        out, exports, factory = report(mode), report(adapter.milestone), report('M5q')
        make_graphics(name, out, exports, factory, sdk, identity, hashes, prefix)
        yield f'Evidence: {prefix / exports.name}'
        yield f'PASS {adapter.milestone} passive exports only; graphics untested'
        yield f'Evidence: /old host/{prefix / factory.name}'
        yield f'PASS M5q SDK {sdk} transaction lifetime only; graphics untested'
        yield f'Evidence: {prefix / out.name}'
        yield from observations(name, out, factory)
        if name == 'rotation':
            saved = json.loads((out / 'rotation.json').read_text())
            yield f'PASS M5t restored: {tuple(saved[key] for key in READBACK)}'
        description = {'move': 'move', 'stress': '20 × 60 stress', 'rotation': 'portrait → landscape → portrait'}
        marker = (f'PASS {mode} SDK {sdk} variant {adapter.variant}: visible pixels, {description[name]}, '
                  'no input or ART, drain and removal')
    else:
        out = report(MILESTONES[sdk] if name == 'terminal' else 'm5n')
        make_fps(name, out, sdk, identity, hashes)
        yield f'Evidence: {prefix / out.name}'
        if name == 'terminal':
            yield 'package sha256=' + REVIEW
            marker = f'{MILESTONES[sdk]} live finished; review evidence in {prefix / out.name}'
        else:
            if name == 'recovery':
                yield 'SIGKILL exit=137; staged process gone'
            marker = f'M5n {name} SDK {sdk}: clean'
    for file in sorted(folder.glob('*/*')):
        if file.name not in ('run.json', 'result.json', 'rotation.json', 'cycles.jsonl', 'build.txt', 'stderr'):
            yield file.read_text().rstrip('\n')
            yield 'exit=0'
    yield marker


def returned(folder, prepared, sdk):
    identity = ('fixture/test', 16384 if sdk == '35' else 4096, '' if sdk == '33' else sdk + '.0')
    prefix = Path(f'cache/m5u-run-{sdk}-a1b2c3d4')
    run = dict(action='run', sdk=sdk, kind='emulator', serial='unit', abi='arm64-v8a',
               fingerprint=identity[0], page_size=identity[1], sdk_full=identity[2],
               evidence=str(prefix), status='passed', stages={})
    plan = prepare(sdk)
    save(folder / 'preparation.json', plan)
    for item in plan['stages'].values():
        item.update(log='cache/old/command.log', command=['/old machine/python3'])
    save(prepared, plan)
    log = identity_log('unit', sdk, identity, snapshots=1 + 2 * len(trials(sdk)), baseline=True)
    (folder / 'identity.log').write_text(log)
    snapshot = identity_log('unit', sdk, identity, snapshots=1)
    for name, args in trials(sdk).items():
        local, recorded = folder / name, prefix / name
        local.mkdir()
        hashes = {k: v for group in prerequisites(name) for k, v in plan['stages'][group]['hashes'].items()}
        argv = trial_args(name, args, sdk, 'unit', hashes)
        command = ['/old machine/python3', '-B', '-u', 'tests/' + argv[0], *argv[1:]]
        run['stages'][name] = dict(command=command, exit=0, hashes=hashes, status='passed',
                                   log=str(recorded / 'command.log'))
        *body, marker = reports(local, name, sdk, identity, hashes, recorded)
        text = ('$ ' + shlex.join(command) + '\n' + snapshot + transfers(name, sdk, hashes)
                + '\n'.join(body) + '\n' + snapshot * (7 if name in GRAPHICS else 1) + marker + '\nexit=0\n')
        (local / 'command.log').write_text(text)
    save(folder / 'result.json', run)
    return run


class ReturnedRun(unittest.TestCase):
    def fixture(self, sdk='35'):
        tmp = TemporaryDirectory(prefix='M5w host ')
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.folder = self.work / 'renamed copy'
        self.folder.mkdir()
        self.prepared = self.work / 'retained receipt.json'
        self.run = returned(self.folder, self.prepared, sdk)

    def cli(self, expected):
        env = {k: v for k, v in os.environ.items() if not k.startswith(('PYTHON', 'FPS_'))}
        env.update(PATH='/missing', FPS_NDK_TOOLCHAIN='/missing')
        cmd = [sys.executable, '-B', '-S', ROOT / 'tests/m5w_review.py', self.folder,
               '--prepared', self.prepared, '--sdk', self.run['sdk'], '--serial', 'unit', '--kind', 'emulator']
        child = subprocess.run(cmd, cwd=self.work, env=env, text=True, capture_output=True, timeout=15)
        self.assertEqual(child.returncode, expected, child.stdout + child.stderr)
        self.assertNotIn('Traceback', child.stderr)
        self.assertIn('invalid evidence' if expected == 5 else self.run['status'], child.stdout + child.stderr)

    def reject(self, **filters):
        with self.assertRaises(ValueError):
            review(self.folder, prepared=self.prepared, **filters)

    def corrupt(self, path, before, after):
        file = self.folder / path
        text = file.read_text()
        self.assertIn(before, text)
        file.write_text(text.replace(before, after, 1))
        try:
            self.reject()
        finally:
            file.write_text(text)

    def test_relocated_pass_without_host_tools(self):
        for sdk in ('33', '34', '35'):
            with self.subTest(sdk=sdk):
                self.fixture(sdk)
                self.cli(0)

    def test_receipt_and_filters(self):
        self.fixture()
        self.reject(sdk='34')
        self.reject(serial='other')
        self.reject(kind='physical')
        with self.assertRaises(ValueError):
            review(self.folder, prepared=self.folder / 'preparation.json')
        self.corrupt('preparation.json', REVIEW, '0' * 64)
        self.corrupt('result.json', REVIEW, '1' * 64)
        self.corrupt('result.json', '"status": "passed"', '"status": "failed"')
        self.corrupt('result.json', 'cache/m5u-run-35-', '../../elsewhere/')
        original = json.loads(self.prepared.read_text())
        original['stages']['rotation']['hashes']['target/m5t/guard.sh'] = '0' * 64
        save(self.prepared, original)
        self.cli(5)

    def test_reject_mixed_or_truncated_reports(self):
        self.fixture()
        self.corrupt('identity.log', 'fixture/test', 'another/build')
        self.corrupt('move/command.log', 'fixture/test', 'another/build')
        self.corrupt('terminal/command.log', '--serial unit', '--serial other')
        self.corrupt('rotation/command.log', 'PASS M5t restored:', 'incomplete')
        self.corrupt('move/m5r-35-fixture/run.json', 'move/m5q', 'stress/m5q')
        self.corrupt('stress/m5s-35-fixture/cycles.jsonl', '"cycle": 2', '"cycle": 1, "cycle": 2')
        self.corrupt('stress/m5q-35-fixture/run.json', 'a' * 64, 'b' * 64)
        self.corrupt('terminal/m5j-35-fixture/default.log', 'fps=42', 'fps=24')
        shutil.copyfile(self.folder / 'move/command.log', self.folder / 'rotation/command.log')
        self.cli(5)

    def test_no_linked_files_or_directories(self):
        self.fixture()
        for name in ('result.json', 'terminal', 'rotation/m5t-35-fixture/stdout'):
            src = self.folder / name
            moved = self.work / src.name
            src.rename(moved)
            src.symlink_to(moved)
            self.reject()
            src.unlink()
            moved.rename(src)
        (self.folder / 'identity.log').unlink()
        self.cli(5)

    def test_damaged_tail_cannot_hide_a_bad_pass(self):
        self.fixture()
        stage = self.run['stages']['rotation']
        stage.update(status='running')
        self.run['status'] = 'incomplete'
        save(self.folder / 'result.json', self.run)
        (self.folder / 'rotation/m5t-35-fixture/result.json').write_text('{"pid":')
        self.cli(4)
        stage.update(status='interrupted', reason='interrupted by signal')
        self.run.update(status='interrupted', error=stage['reason'])
        save(self.folder / 'result.json', self.run)
        self.cli(130)
        self.corrupt('move/command.log', 'exit=0', 'exit=1')
        self.run['stages']['move'].update(status='interrupted', reason=stage['reason'])
        save(self.folder / 'result.json', self.run)
        self.reject()

    def test_inconclusive_is_not_failure_or_pass(self):
        self.fixture('33')
        self.run['status'] = 'inconclusive'
        stage = self.run['stages']['control']
        stage.update(status='inconclusive', exit=3)
        save(self.folder / 'result.json', self.run)
        trace = self.folder / 'control/m5n-33-fixture/control.trace'
        log = self.folder / 'control/command.log'
        idle = trace.read_text().replace(' 20\n', ' 0\n').replace(' 40\n', ' 0\n')
        text = log.read_text().replace(trace.read_text(), idle)
        trace.write_text(idle)
        log.write_text(text.replace('SDK 33: clean\nexit=0', 'SDK 33: inconclusive\nexit=3'))
        self.cli(3)
        self.corrupt('control/m5n-33-fixture/control.trace', 'register 1 10', 'register 1 20')
        self.run['status'] = stage['status'] = 'failed'
        save(self.folder / 'result.json', self.run)
        self.reject()

    def test_focus_change_keeps_partial_trace_inconclusive(self):
        self.fixture('33')
        self.run['status'] = 'inconclusive'
        self.run['stages']['switches'].update(status='inconclusive', exit=3)
        save(self.folder / 'result.json', self.run)
        log = self.folder / 'switches/command.log'
        trace = self.folder / 'switches/m5n-33-fixture/switches.trace'
        trace.write_text('ready 78\nregister 1 10 5000\n')
        log.write_text(log.read_text().split('ready 78')[0] + 'M5n switches SDK 33: inconclusive '
                       '(foreground task changed during observation)\nexit=3\n')
        self.cli(3)
        self.corrupt('switches/command.log', 'foreground task changed', 'different failure')

    def test_failed_move_blocks_remaining_graphics(self):
        self.fixture()
        stages = self.run['stages']
        for name, previous in [('stress', 'move'), ('rotation', 'stress')]:
            stages[name] = dict(status='blocked', reason=previous + ' did not pass')
            shutil.rmtree(self.folder / name)
        self.run['status'] = 'failed'
        stages['move'].update(status='failed', exit=1)
        save(self.folder / 'result.json', self.run)
        log = self.folder / 'move/command.log'
        log.write_text(log.read_text().split('PASS M5r SDK')[0] + 'failed\nexit=1\n')
        identity = ('fixture/test', 16384, '35.0')
        (self.folder / 'identity.log').write_text(identity_log('unit', '35', identity, snapshots=5, baseline=True))
        self.cli(1)
        self.corrupt('move/command.log', 'failed\nexit=1', 'failed\nexit=0')


if __name__ == '__main__':
    unittest.main()
