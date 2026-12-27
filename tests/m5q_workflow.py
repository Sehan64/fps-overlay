#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""M5q device workflow with the SDK 33 offline artifacts and no ADB connection."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import m5q_device as runner
from m5d_device import ROOT
from m5k_checks import EXPECTED_33

SUCCESS = 'factory sdk=33 bytes=104 cycles=2 destroyed=2\n'
REJECTED = (AssertionError, RuntimeError, ValueError)


class Workflow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Exercise the real report checks, replacing only the target identity
        # and the three transaction markers in the local scanner output.
        probe = ROOT / 'target/m5q/33/compat'
        report = json.loads(subprocess.check_output([probe, '--json'], timeout=20))
        cls.imports = dict(report, sdk='33', uid=2000)
        cls.identity = (report['fingerprint'], report['page_size'], '33.0')
        cls.markers = dict(library='libgui.so', status='ok', lookups=EXPECTED_33,
                           build_id=report['libraries']['libgui.so']['build_id'])

    def setUp(self):
        self.files = {}
        self.remote = None
        self.cleaned = False
        self.enterContext(redirect_stdout(StringIO()))
        out = self.enterContext(TemporaryDirectory(dir=ROOT / 'target'))
        self.enterContext(patch.object(runner, 'evidence_dir', return_value=Path(out)))
        self.enterContext(patch('m5c_device.adb', self.adb))
        self.target = self.enterContext(patch.object(runner, 'target', return_value=self.identity))
        reply = subprocess.CompletedProcess([], 0, SUCCESS, '')
        self.run_trial = self.enterContext(patch.object(runner, 'run_trial', return_value=reply))

    def adb(self, op, command, *args):
        if op == 'push':
            self.files[args[0]] = sha256((ROOT / command).read_bytes()).hexdigest()
            return ''
        if op == 'shell':
            if command.startswith('mkdir -m 700 '):
                self.remote = command.split()[-1]
            elif command.startswith('sha256sum '):
                return self.files[command.split()[-1]]
            elif command.endswith('/compat --json'):
                return json.dumps(self.imports)
            elif command.endswith('/compat --transaction-symbols'):
                return json.dumps(self.markers)
            elif command.startswith('rm -f '):
                self.removed = command.split()[2:]
            elif command == 'rmdir ' + self.remote:
                self.cleaned = True
            elif not command.startswith('chmod 755 '):
                raise OSError(command)
            return ''
        raise OSError(op)

    def check_staging(self, active=False):
        files = ['compat', 'watch', 'trial'] if active else ['compat']
        self.assertCountEqual(self.files, [self.remote + '/' + name for name in files])
        self.assertTrue(self.cleaned and self.files.keys() <= set(self.removed))
        if active:
            self.run_trial.assert_called_once_with('serial', self.remote + '/watch', self.remote + '/trial')
        else:
            self.run_trial.assert_not_called()

    def test_wrong_sdk_before_staging(self):
        self.target.side_effect = ValueError('SDK mismatch')
        with self.assertRaises(ValueError):
            runner.on_device('33', 'serial', True)
        self.assertIsNone(self.remote)

    def test_missing_export(self):
        self.markers = dict(self.markers, lookups=dict.fromkeys(EXPECTED_33, 'absent'))
        with self.assertRaises(REJECTED):
            runner.on_device('33', 'serial', True)
        self.check_staging()

    def test_target_changed_before_trial(self):
        self.target.side_effect = [self.identity, ('other', *self.identity[1:])]
        with self.assertRaises(REJECTED):
            runner.on_device('33', 'serial', True)
        self.check_staging()

    def test_passive_only(self):
        runner.on_device('33', 'serial', False)
        self.check_staging()

    def test_clean_exit(self):
        runner.on_device('33', 'serial', True)
        self.check_staging(active=True)

    def test_truncated_reply(self):
        self.run_trial.return_value.stdout = 'factory sdk=33 bytes=104\n'
        with self.assertRaises(REJECTED):
            runner.on_device('33', 'serial', True)
        self.check_staging(active=True)

    def test_failure_after_success_reply(self):
        self.run_trial.return_value.returncode = 17
        with self.assertRaises(REJECTED):
            runner.on_device('33', 'serial', True)
        self.check_staging(active=True)


if __name__ == '__main__':
    unittest.main()
