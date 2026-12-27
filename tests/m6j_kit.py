#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Exercise portable M6j kits, transfers and offline review without ADB or an NDK."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import shutil
from struct import pack
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import m6j_run as run
import m6j_kit as kit


def build(folder):
    # Structurally accurate index, tiny inert payloads. ELF checks live in the package tests.
    launcher = b'fixture'
    data = bytearray(launcher)
    index = bytearray()
    modules = []
    for i, sdk in enumerate(run.MODULES):
        data.extend(bytes(-len(data) % 16384))
        key, abi = 1 << i, 4 if i < 11 else 1
        name = f'libfps_{run.NAMES[i]}_v4.so' if abi == 4 else 'libfps_listener_v1.so'
        payload = name.encode()
        digest = sha256(payload)
        index.extend(pack('<IIQQ32s', key, abi, len(data), len(payload), digest.digest()))
        modules.append(dict(id=key, abi=abi, sdk=sdk, soname=name, sha256=digest.hexdigest(),
                            offset=len(data), bytes=len(payload), needed=[], imports=[], gaps=[],
                            role='listener' if abi == 1 else 'full' if not i else 'draw',
                            policy='profile-or-experimental' if i < 2 else 'experimental' if i == 2 else 'offline'))
        data.extend(payload)
    data.extend(index + pack('<8sIIQ', b'FPSPACK2', 2, len(modules), len(launcher)))
    data.extend(sha256(data).digest())
    (folder / 'fps-overlay').write_bytes(data)
    (folder / 'inventory.json').write_bytes(run.encode(dict(
        schema='fps-overlay.inventory.v2', format=2, registry=1, abi='arm64-v8a', modules=modules,
        sha256=sha256(data).hexdigest(), bytes=len(data), launcher_sha256=sha256(launcher).hexdigest())))


class Kits(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(prefix='M6j checks ')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.kits = self.root / 'kits'
        build(self.root)
        with redirect_stdout(StringIO()):
            kit.prepare('all', self.root, self.kits)

    def extract(self, sdk):
        folder = self.root / ('kit ' + sdk)
        with ZipFile(self.kits / f'fps-sdk{sdk}.zip') as archive:
            archive.extractall(folder)
        return folder

    def test_reproducible_and_extractable(self):
        copies = self.root / 'copies'
        with redirect_stdout(StringIO()):
            kit.prepare('all', self.root, copies)
        for item in self.kits.iterdir():
            self.assertEqual(item.read_bytes(), (copies / item.name).read_bytes())
        for sdk in run.SDKS:
            folder = self.extract(sdk)
            self.assertEqual(run.verify(folder)['sdk'], sdk)
            subprocess.run([sys.executable, '-B', '-S', folder / 'run.py', 'check'], check=True,
                           cwd=self.root, env={'PATH': ''}, text=True, capture_output=True, timeout=10)
            (folder / 'fps-overlay').write_bytes(b'wrong')
            with self.assertRaises(ValueError):
                run.verify(folder)

    def collect(self, sdk='35', *, stop='', live=True, rc=0):
        folder = self.extract(sdk)
        prepared = run.verify(folder)
        major, minor = sdk.split('.')[0], sdk if '.' in sdk else ''
        output = self.root / ('runs ' + sdk)
        responses = {'ro.build.version.sdk': major, 'ro.build.version.sdk_full': minor,
                     'ro.product.cpu.abi': 'arm64-v8a', 'ro.build.fingerprint': 'mock'}
        prefix = f'mode=passive sdk={major} fingerprint=mock qualified=false page=4096 sdk_full={minor}\n'
        source, metric = prepared['policy']['provider'], prepared['policy']['metric']
        compat = (prefix + 'package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true\n'
                  'inventory=13 eligibleMask=7 offlineMask=8184\n' +
                  ('registry=1 provider=none metric=none cpu=arm64-v8a\n'
                   'layer FPS source=sf_latency metric=layer_fps optIn=--layer-fps qualified=false activeChecks=none'
                   if sdk == '30' else f'registry=1 provider={source} metric={metric} cpu=arm64-v8a'))
        for name in {'36.0': ['full', 'draw'], '36.1': ['qpr2']}.get(sdk, []):
            compat += f'\ncandidate={name} attestation=failed reason=fixture'
        sample = 'live layer FPS source=sf_latency metric=layer_fps layer=8' if sdk == '30' else 'live fps'
        log = ('presentation mode=terminal downgrade=policy: no qualified backend\n'
               f'measurement source={source} metric={metric} state=active\n'
               f'{sample} task=1 fps=30 samples=1 avg=30 min=30 max=30\nterminal exiting cleanly')
        if stop == 'idle':
            log = ('presentation mode=terminal downgrade=policy\n'
                   f'measurement source={source} metric={metric} state=waiting reason=focus\nterminal exiting cleanly')
        if stop == 'sdk':
            responses['ro.build.version.sdk_full'] = '37.1'

        def fake(argv, **kwargs):
            self.assertEqual(argv[:3], ['adb', '-s', 'unit'])
            args = argv[3:]
            code = 0
            if args == ['get-serialno']:
                text = 'unit'
            elif args[0] == 'push':
                if stop == 'interrupt':
                    raise KeyboardInterrupt
                if stop == 'push':
                    code = 17
                text = ''
            elif args[1] == 'getprop':
                text = responses[args[2]]
            elif args[1] == 'pidof':
                code, text = 1, ''
            elif args[1] == 'sha256sum':
                text = prepared['package'] + '  ' + args[2]
            elif args[1].endswith('/fps-overlay'):
                text = compat if args[-1] == '--compat' else log
            else:
                text = {'id': '2000', 'getenforce': 'Enforcing', 'getconf': '4096', 'chmod': '',
                        'rm': '', 'rmdir': '', 'mktemp': '/data/local/tmp/fps-m6j.abcdefgh'}[args[1]]
            return subprocess.CompletedProcess(argv, code, text + '\n', '')
        with patch.object(subprocess, 'run', fake), redirect_stdout(StringIO()):
            self.assertEqual(run.collect(folder, output, prepared, 'unit', 'physical', live, False), rc)
        dest = self.root / (sdk + ' copied')
        shutil.copytree(next(output.iterdir()), dest, dirs_exist_ok=True)
        return dest

    def review(self, folder, sdk='35', serial='unit', kind='physical'):
        return kit.review(folder, sdk, serial, kind, self.kits / (sdk + '.json'))

    def test_returned_runs(self):
        for sdk in run.SDKS:
            live = sdk not in ('31', '32')
            folder = self.collect(sdk, live=live)
            result = self.review(folder, sdk)
            self.assertEqual(result['status'], 'passed')
            self.assertEqual('live' in result, live)
            if live:
                self.assertEqual(result['live']['metric'], 'layer_fps' if sdk == '30' else 'task_fps')
        for field in [dict(serial='other'), dict(kind='emulator'), dict(sdk='37.0')]:
            with self.assertRaises(ValueError):
                self.review(folder, **dict({'sdk': '37.2'}, **field))

    def test_profile_and_graphics_evidence(self):
        prepared = run.verify(self.extract('36.0'))
        target = dict(sdk='36', fingerprint=run.PROFILES[0], page=4096, sdk_full='36.0')
        compat = (f"mode=passive sdk=36 fingerprint={target['fingerprint']} qualified=true page=4096 sdk_full=36.0\n"
                  'package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true\n'
                  'inventory=13 eligibleMask=7 offlineMask=8184\n'
                  'registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a\n'
                  'candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=aa libc++.so=bb\n'
                  'candidate=draw attestation=failed reason=fixture')
        selected = run.passive(compat, '36.0', target)
        self.assertEqual(selected, dict(profile=True, eligible=['full']))
        with self.assertRaisesRegex(ValueError, 'unexpected profile'):
            run.passive(compat.replace(target['fingerprint'], 'other'), '36.0', dict(target, fingerprint='other'))

        live = ('backend=full abi=4\npresentation mode=full downgrade=none\n'
                'measurement source=window_manager metric=task_fps state=active\n'
                'live fps task=346 fps=17 samples=1 avg=17 min=17 max=17\n')
        clean = 'exiting cleanly pos=(631.5,105.25)'
        draw = live + 'presentation mode=draw-only downgrade=input failed\n'
        terminal = draw + 'presentation mode=terminal downgrade=present failed\nterminal exiting cleanly'
        for mode, log in [('full', live + clean), ('draw-only', draw + clean), ('terminal', terminal)]:
            self.assertEqual(run.live_result(log, prepared, selected, False)['mode'], mode)
        for log in ['backend=full abi=5\n' + terminal, 'presentation mode=full\n' + terminal,
                    live + 'terminal exiting cleanly', terminal.replace('terminal exiting cleanly', clean),
                    live + clean + '\nother', live + clean + '\n' + clean]:
            with self.subTest(log=log), self.assertRaises(ValueError):
                run.live_result(log, prepared, selected, False)

    def test_failures_and_cleanup(self):
        for stop, rc in [('sdk', 1), ('push', 1), ('interrupt', 130), ('idle', 3)]:
            folder = self.collect(stop=stop, rc=rc)
            result = self.review(folder)
            self.assertEqual(run.CODES[result['status']], rc)
            rows = run.decode((folder / 'result.json').read_bytes())['commands']
            self.assertEqual(any('rmdir' in r['argv'] for r in rows), stop != 'sdk')
            shutil.rmtree(self.root / 'runs 35')

    def test_partial_and_damaged(self):
        folder = self.collect()
        with self.assertRaises(ValueError):
            kit.review(folder, '35', 'unit', 'physical', folder / 'preparation.json')
        result = folder / 'result.json'
        raw = result.read_bytes()
        for old, new in [(b'window_manager', b'sf_latency'), (b'passed', b'incomplete'),
                         (b'qualified": false', b'qualified": true')]:
            result.write_bytes(raw.replace(old, new))
            with self.assertRaises(ValueError):
                self.review(folder)
        for case in ('incomplete', 'serial', 'mode', 'provider', 'argv'):
            data = run.decode(raw)
            rows = data['commands']
            if case == 'incomplete':
                del rows[14:]
                data['result'] = dict(status='incomplete')
            elif case == 'serial':
                next(r for r in reversed(rows) if r['argv'][-1] == 'get-serialno')['stdout'] = 'other'
            elif case == 'argv':
                rows[0]['argv'][2] = 'other'
            else:
                for row in rows:
                    old, new = ('mode=terminal', 'mode=full') if case == 'mode' else ('window_manager', 'sf_latency')
                    row['stdout'] = row['stdout'].replace(old, new)
            data['transcript'] = sha256(run.encode(rows)).hexdigest()
            result.write_bytes(run.encode(data))
            if case == 'incomplete':
                self.assertEqual(self.review(folder)['status'], case)
            else:
                with self.assertRaises((ValueError, kit.InvalidTranscript)):
                    self.review(folder)
        result.write_bytes(raw)
        (folder / 'inventory.json').write_bytes(b'{}')
        with self.assertRaises((ValueError, KeyError)):
            self.review(folder)


if __name__ == '__main__':
    unittest.main(verbosity=2)
