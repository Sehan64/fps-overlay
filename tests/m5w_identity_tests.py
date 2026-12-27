# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Generate the current M5u preflight transcript without invoking adb."""
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from m5u_device import baseline as preflight, verify_target
from m5w_identity import check_identity


def identity_log(serial, sdk, identity, *, snapshots, baseline=False):
    fingerprint, page, full = identity
    replies = {'get-serialno': serial, 'getprop ro.build.version.sdk': sdk,
               'getprop ro.product.cpu.abi': 'arm64-v8a', 'getconf PAGE_SIZE': str(page),
               'id -u': '2000', 'getenforce': 'Enforcing', 'getprop ro.build.fingerprint': fingerprint,
               'getprop ro.build.version.sdk_full': full,
               'dumpsys power | grep "^  mWakefulness="': '  mWakefulness=Awake'}

    def adb(args, **kwargs):
        command = args[-1]
        if command == 'pidof fps-overlay':
            return subprocess.CompletedProcess(args, 1, '')
        if 'topResumedActivity' in command:
            result = '42 other'
        elif '#42 type=home' in command:
            result = '1'
        else:
            result = replies[command]
        return subprocess.CompletedProcess(args, 0, result + '\n')

    with TemporaryDirectory() as tmp, patch.dict(os.environ), patch('m5c_device.subprocess') as child:
        child.run.side_effect = adb
        os.environ['FPS_M5U_IDENTITY'] = json.dumps(identity)
        out = Path(tmp)
        if baseline:
            preflight(out, sdk, serial)
        for _ in range(snapshots - int(baseline)):
            verify_target(out, dict(serial=serial, sdk=sdk), identity)
        return (out / 'identity.log').read_text()


class Identity(unittest.TestCase):
    def test_baseline(self):
        target = 'unit', '33', ('build', 4096, '')
        log = identity_log(*target, snapshots=3, baseline=True)
        check_identity(log, *target, snapshots=3, baseline=True)
        for old, new in [('Awake', 'Asleep'), ('42 other', '42 settings'), ('#42 ', '#43 '),
                         ('exit=1', 'exit=0'), ('\n\nexit=0', '\nexit=0'), ('/ u0 /', '/ u1 /')]:
            with self.subTest(old=old), self.assertRaises(ValueError):
                check_identity(log.replace(old, new, 1), *target, snapshots=3, baseline=True)

    def test_child_snapshots(self):
        target = 'unit', '35', ('build', 16384, '35.0')
        snapshot = identity_log(*target, snapshots=1)
        body = '$ adb shell getprop\nnoise\nexit=0\n'
        check_identity(body + snapshot + body + snapshot, *target, snapshots=2, baseline=False)
        for old, new in [('unit', 'other'), ('35.0', '35.1'), ('build\n', 'changed\n'),
                         ('16384', '4096'), ('2000', '0'), ('Enforcing', 'Permissive'),
                         ('arm64-v8a', 'x86_64'), ('\n35\n', '\n34\n'), ('exit=0', 'exit=1')]:
            with self.subTest(old=old), self.assertRaises(ValueError):
                check_identity(snapshot + body + snapshot.replace(old, new, 1), *target,
                               snapshots=2, baseline=False)
        for extra in ('', snapshot * 2, snapshot[:-3], snapshot + '$ adb shell getenforce\nPermissive\nexit=0\n'):
            with self.assertRaises(ValueError):
                check_identity(snapshot + extra, *target, snapshots=2, baseline=False)


if __name__ == '__main__':
    unittest.main()
