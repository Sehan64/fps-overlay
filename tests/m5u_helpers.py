# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Offline checks for M5u's handoff to the individual device runners."""
from contextlib import redirect_stderr
from hashlib import sha256
from io import StringIO
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import m5c_device as shared
import m5j_device as terminal
import m5k_checks as graphics
import m5n_device as callbacks


class Helpers(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.enterContext(patch.object(shared, 'ROOT', self.root))
        self.enterContext(patch.dict(os.environ))
        os.environ.pop('FPS_M5U_EVIDENCE', None)
        self.enterContext(patch('subprocess.Popen', side_effect=AssertionError('unexpected process')))

    def test_evidence_routing(self):
        stage = shared.evidence_dir('m5u-33-')
        self.assertEqual(stage.parent, self.root / 'cache')
        os.environ['FPS_M5U_EVIDENCE'] = str(stage)
        first, second = (shared.evidence_dir('m5q-33-') for _ in range(2))
        self.assertNotEqual(first, second)
        for path in (first, second):
            self.assertEqual(path.parent, stage)
            self.assertTrue(path.is_dir() and path.name.startswith('m5q-33-'))
        escape = stage / 'outside'
        escape.symlink_to(self.root)
        for invalid in ('cache', stage.parent, escape, stage / 'missing'):
            os.environ['FPS_M5U_EVIDENCE'] = str(invalid)
            with self.subTest(path=invalid), self.assertRaises(ValueError):
                shared.evidence_dir('m5q-33-')

    def test_pinned_preflight(self):
        values = {'getprop ro.build.version.sdk': '33', 'getprop ro.product.cpu.abi': 'arm64-v8a',
                  'getconf PAGE_SIZE': '4096', 'id -u': '2000', 'getenforce': 'Enforcing',
                  'getprop ro.build.fingerprint': 'build', 'getprop ro.build.version.sdk_full': '33.0'}
        self.enterContext(patch.object(terminal, 'adb', return_value='serial'))
        self.enterContext(patch.object(terminal, 'shell', side_effect=values.__getitem__))
        identity = ('build', 4096, '33.0')
        os.environ['FPS_M5U_IDENTITY'] = json.dumps(identity)
        self.assertEqual(terminal.preflight('serial', '33'), identity[:2])
        self.assertEqual(graphics.target('serial', '33'), identity)
        for key, change in [('getconf PAGE_SIZE', '16384'), ('getprop ro.build.fingerprint', 'ota'),
                            ('getprop ro.build.version.sdk_full', ''), ('getprop ro.build.version.sdk_full', '33.1')]:
            with self.subTest(key=key, value=change), patch.dict(values, {key: change}):
                for check in (terminal.preflight, graphics.target):
                    with self.assertRaises(ValueError):
                        check('serial', '33')

    def test_stale_callback_probe_before_adb(self):
        probe = self.root / 'fps-callbacks'
        probe.write_bytes(b'replaced')
        argv = ['m5n_device.py', 'control', '--sdk', '33', '--serial', 'serial',
                '--prepared', sha256(b'original').hexdigest()]
        self.enterContext(patch.object(callbacks, 'PROBE', probe))
        self.enterContext(patch.object(sys, 'argv', argv))
        self.enterContext(patch('os.chdir'))
        build = self.enterContext(patch.object(callbacks, 'build'))
        preflight = self.enterContext(patch.object(callbacks, 'preflight'))
        with redirect_stderr(StringIO()) as error, self.assertRaises(SystemExit) as caught:
            callbacks.main()
        self.assertEqual(caught.exception.code, 2)
        self.assertIn('SHA-256 mismatch', error.getvalue())
        build.assert_not_called()
        preflight.assert_not_called()


if __name__ == '__main__':
    unittest.main()
