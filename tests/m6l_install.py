# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Replay release installation with the real M6k files and a local fake adb."""
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
V2 = Path('target/m6/candidate/fps-overlay')
V1 = Path('target/m6/aarch64-linux-android/release/fps-overlay')
ADB = r'''#!/bin/sh
set -eu
echo "$*" >> "$DEVICE/calls"
stage=/data/local/tmp/fps-install.abcdefgh
case "$1" in
  get-serialno) echo fixture ;;
  wait-for-device) ;;
  push)
    dst="$DEVICE/tmp/${3##*/}"
    cp "$2" "$dst"
    if [ "$FAIL" = "${3##*/}" ]; then echo damaged >> "$dst"; fi ;;
  shell)
    case "$2" in
      'mktemp -d '*) mkdir "$DEVICE/tmp"; echo "$stage" ;;
      'sha256sum '*) sha256sum "$DEVICE/tmp/${2##*/}" ;;
      'chmod 755 '*) ;;
      "$stage/fps-overlay --compat")
        if [ "$FAIL" = compat ]; then exit 7; fi
        if cmp -s "$DEVICE/tmp/fps-overlay" "$DEVICE/../fps-overlay-v1"; then v=1; else v=2; fi
        echo "package=$v abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true"
        if [ "$v" = 2 ] && [ "$FAIL" != inventory ]; then
          echo 'inventory=13 eligibleMask=7 offlineMask=8184'
        fi ;;
      'mv -f '*) mv "$DEVICE/tmp/fps_overlay.sh" "$DEVICE/tmp/fps-overlay" "$DEVICE/" ;;
      'rm -f '*) rm -f "$DEVICE/tmp/fps-overlay" "$DEVICE/tmp/fps_overlay.sh"; rmdir "$DEVICE/tmp" ;;
      "exec '/data/local/tmp/fps-overlay' '--stats'") exit 37 ;;
      *) exit 90 ;;
    esac ;;
  *) exit 91 ;;
esac
'''


class Install(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(prefix='release check ')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.device = self.root / 'device'
        self.device.mkdir()
        self.script = self.root / 'install.sh'
        self.calls = self.device / 'calls'
        for src, dst in [(V2, 'fps-overlay'), (V1, 'fps-overlay-v1'),
                         ('scripts/install_release.sh', 'install.sh'), ('scripts/device_run.sh', 'fps_overlay.sh')]:
            shutil.copyfile(ROOT / src, self.root / dst)
        adb = self.root / 'adb'
        adb.write_text(ADB)
        adb.chmod(0o755)

    def invoke(self, *args, serial='fixture', fail='', rc=0):
        env = dict(PATH=f'{self.root}:{os.environ["PATH"]}', ANDROID_SERIAL=serial,
                   DEVICE=str(self.device), FAIL=fail)
        result = subprocess.run(['sh', self.script, *args], cwd=self.device, env=env,
                                capture_output=True, text=True, timeout=10)
        if rc is None:
            self.assertNotEqual(result.returncode, 0, result)
        else:
            self.assertEqual(result.returncode, rc, result)
        self.assertFalse((self.device / 'tmp').exists(), result)

    def test_install_and_rollback(self):
        for args, binary in [((), V2), (('--rollback',), V1)]:
            self.invoke(*args)
            self.assertEqual((self.device / 'fps-overlay').read_bytes(), (ROOT / binary).read_bytes())
            self.assertEqual((self.device / 'fps_overlay.sh').read_bytes(), (ROOT / 'scripts/device_run.sh').read_bytes())

    def test_local_checks_before_adb(self):
        self.invoke(serial='', rc=2)
        self.invoke('--bad-option', rc=2)
        for name, args in [('fps-overlay', ()), ('fps-overlay-v1', ('--rollback',))]:
            (self.root / name).write_bytes(b'bare launcher')
            self.invoke(*args, rc=1)
        self.assertFalse(self.calls.exists())

    def test_failed_checks_preserve_install(self):
        self.invoke(serial='other', rc=1)
        self.assertEqual(self.calls.read_text(), 'get-serialno\n')
        for fault in ('fps-overlay', 'fps_overlay.sh', 'compat', 'inventory'):
            with self.subTest(fault=fault):
                self.calls.write_text('')
                self.invoke(fail=fault, rc=None)
                self.assertIn('rmdir', self.calls.read_text())
                self.assertNotIn('mv -f', self.calls.read_text())

    def test_repository_commands_and_exit_status(self):
        self.script = self.root / 'scripts/run_adb.sh'
        self.script.parent.mkdir()
        for path in [V1, V2, 'scripts/install_release.sh', 'scripts/device_run.sh', 'scripts/run_adb.sh']:
            dest = self.root / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, dest)
        build = self.root / 'scripts/build.sh'
        build.write_text('#!/bin/sh\nexit 0\n')
        build.chmod(0o755)
        self.invoke('--push-m6k', serial='')
        self.assertEqual((self.device / 'fps-overlay').read_bytes(), (ROOT / V2).read_bytes())
        self.invoke('--stats', rc=37)
        self.assertEqual((self.device / 'fps-overlay').read_bytes(), (ROOT / V1).read_bytes())


if __name__ == '__main__':
    unittest.main(verbosity=2)
