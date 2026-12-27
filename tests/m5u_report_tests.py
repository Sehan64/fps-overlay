# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Exercise M5u report handoff in temporary stage folders, without a device."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from m5u_artifacts import ROOT, paths
from m5u_reports import ARTIFACTS, check


class Reports(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(dir=ROOT)
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.identity = ('fingerprint', 4096, '')
        self.hashes = {str(p.relative_to(ROOT)): p.name for files in paths('33').values() for p in files}

    def stage(self, mode):
        folder = self.folder / f'{mode}-33-new'
        folder.mkdir()
        return folder

    def verify(self, stage):
        check(stage, self.folder, '33', self.identity, self.hashes)

    def imports(self, path, artifact):
        path.write_text(json.dumps(dict(fingerprint='fingerprint', sdk='33', page_size=4096,
                                        artifact_sha256=artifact)))

    def test_terminal(self):
        out = self.stage('m5m')
        for name, path in ARTIFACTS.items():
            self.imports(out / f'{name}.json', path.name)
        for name in ('transaction', 'buffer', 'android13'):
            (out / f'{name}.json').write_text('{"status":"ok"}')
        for name in ('compat.txt', 'default.log', 'default.maps', 'terminal.log', 'terminal.maps'):
            (out / name).write_text('fixture')
        self.verify('terminal')
        self.identity = ('replacement', 4096, '')
        with self.assertRaises(ValueError):
            self.verify('terminal')

    def test_recovery(self):
        out = self.stage('m5n')
        (out / 'build.txt').write_text('fingerprint sdk=33 page=4096 mode=recovery\nprobe sha256=fps-callbacks\n')
        (out / 'killed.trace').write_text('fixture')
        with self.assertRaises(ValueError):
            self.verify('recovery')
        (out / 'restart.trace').write_text('fixture')
        self.verify('recovery')
        self.hashes['target/m5n/fps-callbacks'] = 'different'
        with self.assertRaises(ValueError):
            self.verify('recovery')

    def test_graphics(self):
        exports, factory, out = map(self.stage, ('m5p', 'm5q', 'm5t'))
        self.imports(exports / 'imports.json', 'libfps_android13_v4.so')
        self.imports(factory / 'imports.json', 'trial')
        for path in (exports / 'transaction.json', exports / 'android13.json', exports / 'buffer.json',
                     factory / 'markers.json', out / 'rotation.json'):
            path.write_text('{"fixture":true}')
        trial = dict(identity=self.identity, active=True, manifest=dict(watch='watch', trial='trial', compat='compat'))
        (factory / 'run.json').write_text(json.dumps(trial))
        (factory / 'result.json').write_text(json.dumps(dict(exit=0, stderr='', stdout='fixture')))
        draw = dict(sha256='libfps_android13_v4.so', exports=str(exports.relative_to(ROOT)),
                    factory=str(factory.relative_to(ROOT)))
        native = {name: name for name in ('watch', 'trial', 'guard.sh')}
        run = dict(mode='m5t', identity=self.identity, sdk='33', variant=32, draw=draw, native=native)
        (out / 'run.json').write_text(json.dumps(run))
        (out / 'stdout').write_text('fixture')
        (out / 'stderr').touch()
        with self.assertRaises(ValueError):
            self.verify('rotation')
        (out / 'result.json').write_text(json.dumps(dict(drained=True, restored=True, frames=[0, 1, 0])))
        self.verify('rotation')
        draw['factory'] = 'cache/previous/m5q-33-new'
        (out / 'run.json').write_text(json.dumps(run))
        with self.assertRaises(ValueError):
            self.verify('rotation')


if __name__ == '__main__':
    unittest.main()
