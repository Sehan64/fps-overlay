# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Offline graphics report fixtures for the copied M5u evidence tests."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from m5k_checks import ADAPTERS, EXPECTED, EXPECTED_33
from m5t_rotation import READBACK
from m5u_artifacts import ROOT, paths
from m5w_graphics import check_graphics, check_observations
from compat_manifest import ANDROID13_GUI, LAYER_ID, METADATA_TABLE_13


def _save(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n')


def factory_manifest(sdk, hashes):
    return dict(sdk=sdk, qualified=False, trial=hashes[f'target/m5q/{sdk}/trial'],
                compat=hashes[f'target/m5q/{sdk}/compat'], watch=hashes['target/m5q/watch'],
                link_inputs_sha256={'libgui.so': 'a' * 64})


def _passive(exports, factory, sdk, identity, hashes):
    adapter = ADAPTERS[sdk]
    candidate = hashes[adapter.candidate.relative_to(ROOT).as_posix()]
    marker = dict(library='libgui.so', status='ok', build_id='gui')
    tx = dict(marker, lookups=EXPECTED_33 if sdk == '33' else EXPECTED)
    _save(exports / 'transaction.json', tx)
    _save(factory / 'markers.json', tx)
    buffers = {ADAPTERS[key].buffer: 'found' if sdk == key else 'absent' for key in ('34', '35')}
    _save(exports / 'buffer.json', dict(marker, lookups=buffers))
    draw = {adapter.buffer}
    if sdk == '33':
        symbols = dict.fromkeys(ANDROID13_GUI.values(), 'found')
        _save(exports / 'android13.json', dict(marker, lookups=symbols))
        draw.update(symbols, [LAYER_ID, METADATA_TABLE_13])
    manifest = factory_manifest(sdk, hashes)
    _save(factory / 'run.json', dict(identity=identity, active=True, manifest=manifest))
    wire = {'33': 104, '34': 120, '35': 136}[sdk]
    stdout = f'factory sdk={sdk} bytes={wire} cycles=2 destroyed=2\n'
    _save(factory / 'result.json', dict(exit=0, stdout=stdout, stderr=''))
    libraries = {f'lib{name}.so': dict(build_id=name, status='ok') for name in ('gui', 'binder')}
    common = {ANDROID13_GUI['factory'], ANDROID13_GUI['clear']}
    for folder, digest, names in [(exports, candidate, common | draw), (factory, manifest['trial'], common)]:
        imports = [dict(name=name, version='', weak=False, providers=['libgui.so'], status='found')
                   for name in sorted(names)]
        _save(folder / 'imports.json', dict(schema=2, uid=2000, abi='arm64-v8a', sdk=sdk,
                                            fingerprint=identity[0], page_size=identity[1], artifact_sha256=digest,
                                            libraries=libraries, imports=imports))
    return candidate


def _pixels(phase):
    on = 'matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=' + 'a' * 64
    off = 'matches=[0, 0, 0, 0]/2116 rgba_sha256=' + 'b' * 64
    second = '(480,128)' if phase == 'landscape' else '(224,384)'
    return (f"{phase}: (64,192) {on if phase == 'shown' else off} "
            f"{second} {on if phase in ('moved', 'landscape') else off}")


def make_graphics(stage, out, exports, factory, sdk, identity, hashes, recorded_folder):
    candidate = _passive(exports, factory, sdk, identity, hashes)
    variant = ADAPTERS[sdk].variant
    mode = {'move': 'm5r', 'stress': 'm5s', 'rotation': 'm5t'}[stage]
    native = {p.name: hashes[p.relative_to(ROOT).as_posix()] for p in paths(sdk)[stage] if p.suffix != '.json'}
    draw = dict(sha256=candidate, exports=str(recorded_folder / exports.name),
                factory=str(recorded_folder / factory.name))
    _save(out / 'run.json', dict(mode=mode, sdk=sdk, identity=identity, native=native, variant=variant, draw=draw))
    caption = f'pid=123 sdk={sdk} variant={variant} display=384x640'
    if stage == 'move':
        result = dict(layer=75, display=[384, 640], screenshots=[_pixels(p) for p in ('shown', 'moved', 'removed')])
        stdout = f'shown {caption}\nmoved\ndrained\n'
    elif stage == 'stress':
        resources = dict(warm_cycles=[5, 20], fd_min=13, fd_max=13, fd_delta=0,
                         pss_min_kib=3000, pss_max_kib=3000, pss_delta_kib=0)
        result = dict(pid=123, display=[384, 640], presented=1200, drains=20, skipped=40,
                      resources=resources, removed=_pixels('removed'))
        stdout = ''
        with (out / 'cycles.jsonl').open('w') as log:
            for i in range(1, 21):
                stdout += f'cycle={i} {caption} presented=60 skipped=2\ndrained={i}\n'
                print(json.dumps(dict(cycle=i, layer=i+10, presented=60, skipped=2, drained=True, fds=13,
                                      pss_kib=3000, pixels=_pixels('shown' if i % 2 else 'moved'))), file=log)
    else:
        _save(out / 'rotation.json', dict(zip(READBACK, ('lock 0', 'default', '0', '0'))))
        frames = [dict(orientation=angle, display=[640, 384] if angle else [384, 640], layer=87,
                       pixels=_pixels('landscape' if angle else 'moved')) for angle in (0, 1, 0)]
        result = dict(pid=123, frames=frames, drained=True, restored=True, removed=_pixels('removed'))
        stdout = (f'shown {caption}\nrotated orientation=1 display=640x384 pos=480,128\n'
                  'rotated orientation=0 display=384x640 pos=224,384\ndrained\n')
    _save(out / 'result.json', result)
    (out / 'stdout').write_text(stdout)
    (out / 'stderr').write_text('')


def observations(stage, out, factory):
    """Successful M5q and M5r–t log lines emitted for the fixture above."""
    gone = 'PASS M5r: no trial layer, dispatcher window or channel'
    capture = 'adb exec-out screencap -p exit=0 '
    lines = [str(json.loads((factory / 'result.json').read_text())), gone]
    if stage == 'move':
        frames = [(75, 'shown'), (75, 'moved')]
    elif stage == 'rotation':
        frames = [(87, phase) for phase in ('moved', 'landscape', 'moved')]
    else:
        frames = [(11+i, 'moved' if i % 2 else 'shown') for i in range(20)]
    for layer, phase in frames:
        lines.append(capture + _pixels(phase))
        lines.append(f'PASS M5r: fps_m5r_123#{layer} ownerPid=123 NO_INPUT_CHANNEL touchableRegion=<empty>')
        if stage == 'stress':
            lines.extend((gone, 'pid=123 fds=13 pss_kib=3000'))
    return [*lines, gone, capture + _pixels('removed')]


class Graphics(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out, self.exports, self.factory = [Path(tmp.name) / name for name in ('out', 'exports', 'factory')]
        for path in (self.out, self.exports, self.factory):
            path.mkdir()

    def prepare(self, stage, sdk='35'):
        self.args = (stage, self.out, self.exports, self.factory, sdk, ('fixture', 4096, ''))
        hashes = {str(p.relative_to(ROOT)): sha256(p.name.encode()).hexdigest()
                  for group in paths(sdk).values() for p in group}
        make_graphics(*self.args, hashes, Path('cache/example') / stage)
        check_graphics(*self.args)

    def damage(self, path, old, new):
        original = path.read_text()
        self.assertIn(old, original)
        path.write_text(original.replace(old, new, 1))
        with self.assertRaises(ValueError, msg=old):
            check_graphics(*self.args)
        path.write_text(original)

    def test_prerequisites(self):
        self.prepare('move', '33')
        self.damage(self.factory / 'result.json', 'destroyed=2', 'destroyed=1')
        self.damage(self.factory / 'imports.json', '"binder"', '"stale"')
        self.damage(self.factory / 'markers.json', '"found"', '"absent"')
        self.damage(self.exports / 'android13.json', '"found"', '"absent"')
        self.damage(self.exports / 'imports.json', '"weak": false', '"weak": true')

    def test_move(self):
        self.prepare('move', '34')
        self.damage(self.out / 'stdout', 'drained\n', 'drained\nlate\n')
        self.damage(self.out / 'result.json', '2116, 2116', '1900, 2116')
        self.damage(self.out / 'result.json', '0, 0, 0, 0', '2100, 2100, 0, 0')

    def test_stress(self):
        self.prepare('stress')
        self.damage(self.out / 'stdout', 'drained=20', 'drained=19')
        self.damage(self.out / 'result.json', '"skipped": 40', '"skipped": 41')
        for old, new in [('"layer": 11', '"layer": 12'), ('"fds": 13', '"fds": 0'),
                         ('"drained": true', '"drained": false'), ('"cycle": 5', '"cycle": 9')]:
            self.damage(self.out / 'cycles.jsonl', old, new)
        self.damage(self.out / 'result.json', '"pss_delta_kib": 0', '"pss_delta_kib": 1')

    def test_rotation(self):
        self.prepare('rotation')
        self.damage(self.out / 'rotation.json', 'lock 0', 'lock 9')
        self.damage(self.out / 'stdout', 'pos=480,128', 'pos=480,129')
        self.damage(self.out / 'result.json', '"layer": 87', '"layer": 86')
        self.damage(self.out / 'result.json', '"orientation": 1', '"orientation": 0')
        self.damage(self.out / 'result.json', '"restored": true', '"restored": false')

    def test_observations(self):
        for stage in ('move', 'rotation', 'stress'):
            self.prepare(stage)
            args = stage, self.out, self.factory
            lines = observations(*args)
            lines.insert(2, 'adb exec-out screencap -p exit=0 shown: unexpected pixels at (64,192)')
            check_observations(*args, lines)
            for index, line in enumerate(lines):
                if index == 2:
                    continue  # The diagnostic can be absent.
                with self.subTest(stage=stage, index=index), self.assertRaises(ValueError):
                    check_observations(*args, [*lines[:index], line + '0', *lines[index+1:]])


if __name__ == '__main__':
    unittest.main()
