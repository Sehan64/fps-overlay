# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Select a draw-only DSO for one isolated trial, never for the launcher."""
from hashlib import sha256
from pathlib import Path

from device_profile import INFINIX
import m5k_checks
import m5q_device
from build_backends import BACKENDS, ROOT, VARIANTS


CONTROL = BACKENDS / VARIANTS[2]
CONTROL_SHA = '73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0'


def qualify(sdk: str, serial: str, identity: tuple) -> tuple[Path, int, dict]:
    if not __debug__:
        raise RuntimeError('M5r prerequisite checks require Python assertions')
    if sdk == '36':
        if identity != (INFINIX.fingerprint, 4096, '36.0'):
            raise ValueError('the M5r control requires the pinned SDK 36.0 Infinix firmware')
        if sha256(CONTROL.read_bytes()).hexdigest() != CONTROL_SHA:
            raise ValueError('expected the M5i review draw-only library')
        return CONTROL, 2, dict(sha256=CONTROL_SHA)

    # Both calls run fresh checks, not replays of cached reports. The factory
    # trial imports only a subset of the libraries used for drawing.
    adapter = m5k_checks.ADAPTERS[sdk]
    inspected, draw, exports = m5k_checks.inspect(adapter, serial)
    digest = draw['artifact_sha256']
    if inspected != identity or sha256(adapter.candidate.read_bytes()).hexdigest() != digest:
        raise ValueError('target or adapter changed during export inspection')
    tested, trial, factory = m5q_device.on_device(sdk, serial, True)
    if tested != identity or sha256(adapter.candidate.read_bytes()).hexdigest() != digest:
        raise ValueError('target or adapter changed during factory trial')
    libs = draw['libraries']
    common = libs.keys() & trial['libraries'].keys()
    if not {'libgui.so', 'libbinder.so'} <= common:
        raise ValueError('missing shared factory libraries')
    for name in common:
        if not libs[name]['build_id'] or libs[name]['build_id'] != trial['libraries'][name]['build_id']:
            raise ValueError(f'{name} build changed between inspection and factory trial')
    return adapter.candidate, adapter.variant, dict(
        sha256=digest, exports=str(exports.relative_to(ROOT)), factory=str(factory.relative_to(ROOT)))


def check_gate():
    """No device or cross-version artifacts needed to exercise the handoff."""
    from unittest.mock import patch

    def reject(sdk, identity):
        try:
            qualify(sdk, 'serial', identity)
        except ValueError:
            return
        raise AssertionError('inconsistent draw prerequisites accepted')

    target = ('firmware', 4096, '33.0')
    changed = ('other', *target[1:])
    digest = sha256(b'fixture').hexdigest()
    libs = {'libgui.so': dict(build_id='gui'), 'libbinder.so': dict(build_id='binder')}
    draw = dict(artifact_sha256=digest, libraries=libs)
    trial = dict(libraries=libs)
    with patch.object(m5k_checks, 'inspect') as inspect, patch.object(m5q_device, 'on_device') as run, \
            patch.object(Path, 'read_bytes', return_value=b'fixture') as read:
        reject('36', ('other', 4096, '36.0'))
        reject('36', (INFINIX.fingerprint, 4096, '36.0'))  # Wrong DSO hash.
        inspect.assert_not_called()
        inspect.return_value = changed, draw, ROOT / 'exports'
        reject('33', target)
        inspect.return_value = target, dict(draw, artifact_sha256='stale'), ROOT / 'exports'
        reject('33', target)
        run.assert_not_called()
        inspect.return_value = target, draw, ROOT / 'exports'
        run.side_effect = ValueError('factory failed')
        reject('33', target)
        run.assert_called_once_with('33', 'serial', True)
        run.side_effect = None
        run.return_value = changed, trial, ROOT / 'factory'
        reject('33', target)
        different = {**libs, 'libbinder.so': dict(build_id='different')}
        run.return_value = target, dict(libraries=different), ROOT / 'factory'
        reject('33', target)
        run.return_value = target, trial, ROOT / 'factory'
        read.side_effect = [b'fixture', b'replaced']
        reject('33', target)
        read.side_effect = None
        path, variant, meta = qualify('33', 'serial', target)
        assert path == m5k_checks.SDK33.candidate and variant == 32
        assert meta == dict(sha256=digest, exports='exports', factory='factory')
    print('PASS M5r gate: firmware, DSO hash, active factory, library build IDs and stale evidence')
