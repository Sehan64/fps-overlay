# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Synthetic returned reports for M5w terminal and callback replay, with no native inputs."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from m5j_device import ANDROID13_GUI, ARTIFACTS, SET_BUFFER_14, SET_BUFFER_15
from m5k_checks import EXPECTED, EXPECTED_33
from m5u_artifacts import CALLBACKS, ROOT, paths
from m5w_fps import check_fps


def _terminal(out, sdk, identity, hashes):
    fingerprint, page, full = identity
    (out / 'compat.txt').write_text(
        f'mode=passive sdk={sdk} fingerprint={fingerprint} qualified=false page={page} sdk_full={full}\n'
        'package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true\n')
    methods = dict(win_register_fps=10, win_unregister_fps=11, cb_fps_reported=1,
                   atm_register_stack=22, atm_unregister_stack=23, atm_get_focused=24,
                   cb_focus_changed=2, cb_moved_to_front=3)
    for name, artifact in ARTIFACTS.items():
        libs = ['binder_ndk'] if name == 'package' else ['binder', 'gui']
        libraries = {f'lib{lib}.so': dict(status='ok', build_id=lib) for lib in libs}
        # A missing graphics import does not prevent terminal FPS from passing.
        if name == 'package':
            imports = [dict(name='AIBinder_transact', version='LIBBINDER_NDK', weak=False, status='found',
                            providers=['libbinder_ndk.so'])]
        else:
            imports = [dict(name='fixture_missing_import', version='', weak=False, status='absent', providers=[])]
        report = dict(schema=2, uid=2000, abi='arm64-v8a', fingerprint=fingerprint, sdk=sdk,
                      page_size=page, artifact_sha256=hashes[artifact.relative_to(ROOT).as_posix()],
                      methods=methods, resolver_rc=0, libraries=libraries, imports=imports)
        (out / f'{name}.json').write_text(json.dumps(report) + '\n')
    symbols = {'transaction': EXPECTED_33 if sdk == '33' else EXPECTED}
    if sdk in ('33', '34'):
        symbols['buffer'] = {SET_BUFFER_14: 'found' if sdk == '34' else 'absent', SET_BUFFER_15: 'absent'}
    if sdk == '33':
        symbols['android13'] = dict.fromkeys(ANDROID13_GUI.values(), 'found')
    for name, lookups in symbols.items():
        report = dict(library='libgui.so', build_id='gui', status='ok', lookups=lookups)
        (out / f'{name}.json').write_text(json.dumps(report) + '\n')
    for name, pid, tasks in [('default', 101, (10, 20, 10)), ('terminal', 102, (10,))]:
        (out / f'{name}.maps').write_text('system/lib64/libbinder_ndk.so\n')
        log = []
        if name == 'default':
            log.append(f'WARN terminal: policy: no qualified backend for SDK {sdk} full={full} ({fingerprint})')
        log += [f'fps-overlay terminal pid={pid} binderPoolStarts=1', 'stack listener registered epoch=1']
        for gen, task in enumerate(tasks, 1):
            log += [f'live focus task={task} (stats reset)',
                    f'FPS callback registered task={task} generation={gen}; waiting for first sample',
                    f'live fps task={task} fps=42 samples=1 avg=42 min=42 max=42',
                    f'FPS callback unregistered task={task} generation={gen}']
        log += ['stack listener unregistered', 'terminal exiting cleanly']
        (out / f'{name}.log').write_text('\n'.join(log) + '\n')


def make_fps(stage, out, sdk, identity, hashes):
    if stage == 'terminal':
        _terminal(out, sdk, identity, hashes)
        return
    digest = hashes[CALLBACKS.relative_to(ROOT).as_posix()]
    (out / 'build.txt').write_text(f'{identity[0]} sdk={sdk} page={identity[1]} mode={stage}\n'
                                   f'probe sha256={digest}\n')
    tasks = {'control': [10, 10], 'switches': [10, 20, 10, 21, 10], 'recovery': [10]}[stage]
    if stage == 'recovery':
        (out / 'killed.trace').write_text('ready 77\nregister 1 10 1000\nsample 1 10 2000 20\n')
        stage = 'restart'
    trace = ['ready 78']
    for gen, task in enumerate(tasks, 1):
        start = 5000 * gen
        trace += [f'register {gen} {task} {start}', f'sample {gen} {task} {start + 1000} 20',
                  f'sample {gen} {task} {start + 1600} 40', f'remove {gen} {task} {start + 4000}',
                  f'released {gen} {task} {start + 4100}']
    trace.append(f'finish {start + 7000}')
    (out / f'{stage}.trace').write_text('\n'.join(trace) + '\n')


class FPSReview(unittest.TestCase):
    def prepare(self, stage, sdk='33'):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)
        hashes = {p.relative_to(ROOT).as_posix(): p.name for files in paths(sdk).values() for p in files}
        identity = ('fingerprint', 16384, '' if sdk == '33' else sdk + '.0')
        make_fps(stage, self.out, sdk, identity, hashes)
        self.args = stage, self.out, sdk, identity
        check_fps(*self.args)

    def corrupt(self, name, before, after):
        with self.subTest(name=name, before=before):
            path = self.out / name
            text = path.read_text()
            self.assertIn(before, text)
            path.write_text(text.replace(before, after))
            with self.assertRaises(ValueError):
                check_fps(*self.args)
            path.write_text(text)

    def test_passive_identity_and_resolver(self):
        for sdk in ('33', '34', '35'):
            self.prepare('terminal', sdk)
            self.corrupt('full.json', '"win_register_fps": 10', '"win_register_fps": 11')
            self.corrupt('draw.json', '"cb_fps_reported": 1', '"cb_fps_reported": 3')
            self.corrupt('draw.json', '"resolver_rc": 0', '"resolver_rc": 5')
            self.corrupt('full.json', '"status": "absent"', '"status": "unknown"')
            self.corrupt('package.json', '"providers": ["libbinder_ndk.so"]', '"providers": []')
            self.corrupt('package.json', '"status": "ok"', '"status": "unreadable_or_invalid"')
            self.corrupt('transaction.json', '"gui"', '"other"')
            self.corrupt('compat.txt', 'qualified=false', 'qualified=true')

    def test_terminal_gates_and_stats_reset(self):
        self.prepare('terminal')
        self.corrupt('terminal.maps', 'libbinder_ndk.so', 'libbinder_ndk.so\nlibart.so')
        self.corrupt('default.log', 'SDK 33', 'SDK 35')
        self.corrupt('default.log', 'task=20 fps=42 samples=1', 'task=20 fps=42 samples=2')
        self.corrupt('default.log', 'avg=42', 'avg=30')
        self.corrupt('terminal.log', 'unregistered task=10', 'unregistered task=20')

    def test_idle_home_and_sample_lifetime(self):
        self.prepare('terminal')
        # An idle Home may need a Settings transition in explicit mode.
        log = (self.out / 'default.log').read_text().split('\n', 1)[1]
        log = log.replace('live fps task=10 fps=42 samples=1 avg=42 min=42 max=42\n', '', 1)
        (self.out / 'terminal.log').write_text(log)
        check_fps(*self.args)
        extra = 'live fps task=20 fps=22 samples=2 avg=32 min=22 max=42\n'
        self.corrupt('terminal.log', 'stack listener unregistered', extra + 'stack listener unregistered')
        self.corrupt('terminal.log', 'min=42 max=42\nFPS callback unregistered task=10',
                     'min=42 max=42\n' + extra + 'FPS callback unregistered task=10')

    def test_callback_sequences(self):
        self.prepare('control')
        self.corrupt('control.trace', ' 2 10 ', ' 2 20 ')
        self.corrupt('control.trace', 'released 2 10 14100\n', '')
        self.prepare('switches')
        self.corrupt('switches.trace', ' 5 10 ', ' 5 21 ')
        self.corrupt('switches.trace', 'finish 32000', 'finish 30000')

    def test_recovery(self):
        self.prepare('recovery')
        self.corrupt('killed.trace', ' 10 ', ' 12 ')
        self.corrupt('killed.trace', '2000 20', '2000 0')
        self.corrupt('killed.trace', '2000 20', '2000 1e999')
        self.corrupt('killed.trace', '2000 20', '5100 20')
        self.corrupt('restart.trace', 'ready 78', 'ready 77')
        self.corrupt('restart.trace', 'finish 12000', '')

    def test_pre_kill_callback_timestamps(self):
        self.prepare('recovery')
        (self.out / 'killed.trace').write_text('ready 77\nsample 1 10 1000 20\nregister 1 10 1000\n')
        check_fps(*self.args)
        self.corrupt('killed.trace', '1000 20', '999 20')
        self.corrupt('killed.trace', 'register 1 10 1000', 'register 1 10 1000\nregister 1 10 1000')


if __name__ == '__main__':
    unittest.main()
