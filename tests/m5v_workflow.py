# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Exercise extracted M5v kits using M5u's prepared SDK 33–35 files, without a device."""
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
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
RUN = ('run', '--serial', 'unit', '--kind', 'emulator')

# Only 'version' reaches the real adb executable. A matching fake target accepts
# the identity/Home checks, then denies the first staging operation in each child.
ADB = r'''
echo "$*" >> "$CALLS"
if [ "$*" = version ]; then exec REAL_ADB version; fi
[ "$ANDROID_SERIAL" = unit ] || exit 70
case "$*" in
    get-serialno) echo unit ;;
    'shell getprop ro.build.version.sdk') echo "$FAKE_SDK" ;;
    'shell getprop ro.product.cpu.abi') echo arm64-v8a ;;
    'shell getconf PAGE_SIZE') echo 4096 ;;
    'shell id -u') echo 2000 ;;
    'shell getenforce') echo Enforcing ;;
    'shell getprop ro.build.fingerprint') echo fixture ;;
    'shell getprop ro.build.version.sdk_full') echo "$FAKE_SDK.0" ;;
    'shell dumpsys power '*) echo mWakefulness=Awake ;;
    'shell dumpsys activity '*type=home*) echo 1 ;;
    'shell dumpsys activity '*topResumedActivity*) echo 42 other ;;
    'shell pidof fps-overlay') exit 1 ;;
    'shell mkdir -m 700 '*) echo 'fixture refused staging'; exit 72 ;;
    *) exit 71 ;;
esac
'''


class PortableKit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory(prefix='M5v host ')
        cls.addClassCleanup(tmp.cleanup)
        cls.work = Path(tmp.name).resolve()
        assert ROOT not in cls.work.parents
        cls.tools = cls.work / 'host tools'
        cls.tools.mkdir()
        (cls.tools / 'llvm-readelf').symlink_to(shutil.which('llvm-readelf'))
        adb = cls.tools / 'adb'
        adb.write_text('#!' + shutil.which('sh') + ADB.replace('REAL_ADB', shlex.quote(shutil.which('adb'))))
        adb.chmod(0o755)
        cls.calls = cls.work / 'calls'
        # No build tools, NDK, repository imports or fallback adb in PATH.
        env = {k: v for k, v in os.environ.items() if not k.startswith(('PYTHON', 'FPS_'))}
        cls.env = dict(env, PATH=str(cls.tools), CALLS=str(cls.calls), ANDROID_SERIAL='other',
                       FPS_NDK_TOOLCHAIN=str(cls.work / 'missing'))
        for sdk in ('33', '34', '35'):
            cls.package(sdk, cls.work / f'{sdk}.zip')
        if cls.calls.exists():
            raise AssertionError('packaging invoked adb')

    @classmethod
    def package(cls, sdk, archive, root=ROOT, rc=0):
        result = subprocess.run([sys.executable, '-B', root / 'scripts/m5v_package.py', '--sdk', sdk,
                                 '--output', archive], env=cls.env, cwd=cls.work, capture_output=True, text=True)
        if result.returncode != rc:
            raise AssertionError(result.stdout + result.stderr)

    def setUp(self):
        tmp = TemporaryDirectory(dir=self.work)
        self.addCleanup(tmp.cleanup)
        self.kit = Path(tmp.name)
        self.calls.write_text('')

    def extract(self, sdk='35'):
        with ZipFile(self.work / f'{sdk}.zip') as archive:
            archive.extractall(self.kit)

    def invoke(self, *args, sdk='36', rc=0, **env):
        result = subprocess.run([sys.executable, '-B', self.kit / 'run.py', *args], cwd=self.work,
                                env=dict(self.env, FAKE_SDK=sdk, **env), text=True, capture_output=True, timeout=60)
        self.assertEqual(result.returncode, rc, result.stdout + result.stderr)
        return result.stderr

    def test_reproducible_and_checksum(self):
        copy = self.work / 'second build.zip'
        self.package('35', copy)
        data = copy.read_bytes()
        self.assertEqual(sha256(data).digest(), sha256((self.work / '35.zip').read_bytes()).digest())
        self.assertEqual(Path(str(copy) + '.sha256').read_text().split(maxsplit=1),
                         [sha256(data).hexdigest(), copy.name + '\n'])

    def test_inventory_and_host_preflight(self):
        for sdk in ('33', '34', '35'):
            with self.subTest(sdk=sdk), TemporaryDirectory(dir=self.work) as tmp:
                self.kit = Path(tmp)
                self.extract(sdk)
                manifest = json.loads((self.kit / 'manifest.json').read_text())
                self.assertEqual(manifest['sdk'], sdk)
                hashes = manifest['files']
                with ZipFile(self.work / f'{sdk}.zip') as archive:
                    self.assertCountEqual(archive.namelist(), ['manifest.json', *hashes])
                    for name, digest in hashes.items():
                        self.assertEqual(sha256(archive.read(name)).hexdigest(), digest, name)
                receipt = f'target/m5u/{sdk}.json'
                original = json.loads((ROOT / receipt).read_text())
                prepared = json.loads((self.kit / receipt).read_text())
                self.assertNotIn('evidence', prepared)
                inputs = {}
                for name, stage in original['stages'].items():
                    self.assertEqual(prepared['stages'][name], {k: stage[k] for k in ('status', 'exit', 'hashes')})
                    inputs.update(stage['hashes'])
                self.assertEqual({k: hashes[k] for k in inputs}, inputs)
                self.assertEqual('target/m5n/fps-callbacks' in hashes, sdk == '33')
                for path in set(hashes) - inputs.keys() - {receipt, 'run.py', 'KIT.md'}:
                    self.assertRegex(path, r'^(tests|scripts)/\w+\.py$')
                self.invoke('check')
        self.assertEqual(self.calls.read_text().splitlines(), ['version'] * 3)

    def test_missing_stale_or_substituted_inputs(self):
        self.extract()
        path = self.kit / 'target/m5t/guard.sh'
        path.unlink()
        self.invoke(*RUN, rc=1)
        path.write_text('stale')
        self.invoke(*RUN, rc=1)
        path.unlink()
        path.symlink_to(ROOT / 'target/m5t/guard.sh')
        self.invoke(*RUN, rc=1)
        self.assertFalse(self.calls.read_text())

    def test_wrong_target_rejected_before_staging(self):
        self.extract()
        self.invoke(*RUN, rc=1)
        result, = self.kit.glob('cache/m5u-run-35-*/result.json')
        report = json.loads(result.read_text())
        self.assertIn('got SDK 36', report['error'])
        self.assertTrue(all(stage['status'] == 'blocked' for stage in report['stages'].values()))
        self.assertNotIn('mkdir', self.calls.read_text())
        # A second check must tolerate the M5u lock and evidence from a previous run.
        self.invoke('check')

    def test_missing_host_tools_block_run(self):
        self.extract()
        with TemporaryDirectory(dir=self.work) as tmp:
            for name in ('adb', 'llvm-readelf'):
                link = Path(tmp) / name
                link.symlink_to(self.tools / name)
                self.invoke(*RUN, rc=1, PATH=tmp)
                link.unlink()
        self.assertFalse((self.kit / 'cache').exists())
        self.assertLessEqual(set(self.calls.read_text().splitlines()), {'version'})

    def test_manifest_cannot_change_target_or_drop_files(self):
        self.extract()
        path = self.kit / 'manifest.json'
        manifest = json.loads(path.read_text())
        path.write_text(json.dumps(dict(manifest, sdk='34')))
        self.invoke(*RUN, rc=1)
        del manifest['files']['tests/m5u_device.py']
        (self.kit / 'tests/m5u_device.py').unlink()
        path.write_text(json.dumps(manifest))
        self.invoke(*RUN, rc=1)
        self.assertFalse(self.calls.read_text())

    def test_children_reach_staging_and_record_failure(self):
        self.extract('33')
        self.invoke(*RUN, sdk='33', rc=1)
        result, = self.kit.glob('cache/m5u-run-33-*/result.json')
        report = json.loads(result.read_text())
        self.assertEqual((report['status'], report['kind'], report['fingerprint']), ('failed', 'emulator', 'fixture'))
        for name in ('terminal', 'control', 'switches', 'recovery', 'move'):
            stage = report['stages'][name]
            self.assertEqual(stage['status'], 'failed')
            self.assertIn('fixture refused staging', (self.kit / stage['log']).read_text(), name)
        for name in ('stress', 'rotation'):
            self.assertEqual(report['stages'][name]['status'], 'blocked')
        # Review only the returned evidence against the original, full receipt.
        copied = self.work / 'returned evidence'
        shutil.move(result.parent, copied)
        calls = self.calls.read_text()
        review = subprocess.run([sys.executable, '-B', '-S', ROOT / 'tests/m5w_review.py', copied,
                                 '--sdk', '33', '--serial', 'unit', '--kind', 'emulator'],
                                env=self.env, cwd=self.work, capture_output=True, text=True, timeout=15)
        self.assertEqual(review.returncode, 1, review.stdout + review.stderr)
        self.assertIn('move: failed', review.stdout)
        self.assertIn('stress: blocked', review.stdout)
        self.assertEqual(self.calls.read_text(), calls)

    def test_packager_requires_current_preparation(self):
        self.extract()
        for path in (ROOT / 'scripts').glob('*.py'):
            shutil.copyfile(path, self.kit / 'scripts' / path.name)
        (self.kit / 'docs').mkdir()
        shutil.copyfile(ROOT / 'docs/m5v-kit.md', self.kit / 'docs/m5v-kit.md')
        receipt = Path('target/m5u/35.json')
        shutil.copyfile(ROOT / receipt, self.kit / receipt)
        # Demonstrate the isolated copy is complete before corrupting an input.
        self.package('35', self.work / 'rebuilt.zip', self.kit)
        output = self.work / 'invalid.zip'
        path = self.kit / 'target/m5q/35/trial'
        path.write_bytes(b'stale')
        self.package('35', output, self.kit, rc=1)
        self.assertFalse(output.exists())
        path.unlink()
        self.package('35', output, self.kit, rc=1)
        self.assertFalse(output.exists())
        self.assertFalse(Path(str(output) + '.sha256').exists())

    def test_invalid_cli(self):
        self.extract()
        self.invoke('prepare', rc=2)
        self.invoke('run', '--kind', 'physical', rc=2)
        self.invoke(*RUN, '--sdk', '36', rc=2)
        self.assertFalse(self.calls.read_text())


if __name__ == '__main__':
    unittest.main()
