# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""SDK 36.0 negative controls and synthetic passive reports; never contact adb."""
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from unittest.mock import patch

from m5h_device import check_manifest, check_providers
from m5j_device import gui_lookups
from m5q_watch import check_watch
import m6f_device as device
from build_android17 import BASE, CONST_GET, MODES, OUTPUT
from build_legacy import APPLY


def reject(func, *args):
    try:
        func(*args)
    except (ValueError, AssertionError):
        return
    raise AssertionError(f'{func.__name__} accepted incompatible evidence')


def replay(revision, host, reports, binder):
    builder = device.family(revision)
    legacy = builder is device.legacy
    identity = (*host[:2], revision + '.0' if legacy else revision)
    target = deepcopy(reports)
    for kind, (imports, symbols) in target.items():
        imports.update(sdk=revision.split('.')[0], uid=2000)
        for item in imports['imports']:
            if item['name'] in builder.gaps(revision, kind):
                item.update(providers=['libgui.so'], status='found')
        symbols['lookups'] = builder.markers(revision)
    with redirect_stdout(StringIO()):
        device.check_reports(revision, identity, target, binder)
        reject(device.check_reports, revision, host, target, binder)
        reject(device.check_reports, revision, identity, reports, binder)

        def invalid(obj, **wrong):
            with patch.dict(obj, wrong):
                reject(device.check_reports, revision, identity, target, binder)

        if legacy:
            device.check_reports(revision, (*identity[:2], ''), target, binder)
            reject(device.check_reports, revision, (*identity[:2], revision + '.1'), target, binder)
            invalid(binder['factory'], build_id='other')
            with patch.dict(binder['factory']['lookups'], ABinderProcess_startThreadPool='absent'):
                invalid(binder['draw']['lookups'], ABinderProcess_startThreadPool='absent')
        else:
            invalid(binder, build_id='other')
            invalid(binder['lookups'], ABinderProcess_startThreadPool='absent')
        for imports, symbols in target.values():
            invalid(imports, artifact_sha256='other')
            invalid(imports, uid=0)
            invalid(imports, fingerprint='other')
            invalid(symbols, build_id='other')
            invalid(symbols, status='unknown')
            invalid(imports['libraries']['libbinder.so'], build_id='other')
            for key, status in symbols['lookups'].items():
                invalid(symbols['lookups'], **{key: 'absent' if status == 'found' else 'found'})
            tokens = ['SurfaceComposerClient', '7android6Parcel']
            if not legacy:
                tokens.append('AParcel_')
            if 'libnativewindow.so' in imports['libraries']:
                tokens.extend(('AHardwareBuffer_', 'LayerMetadata'))
            for token in tokens:
                entry = next(e for e in imports['imports'] if token in e['name'] and not e['weak'])
                invalid(entry, status='found', providers=['libc.so'])
                invalid(entry, status='absent', providers=[])
                invalid(entry, version='mismatch')
    sizes = [(172, 0)] if revision == '37.0' else [(188, 0), (192, 1)]
    if legacy:
        sizes = [(52 if revision == '30' else 96, None)]
    for length, flag in sizes:
        output = f'factory sdk={revision} bytes={length} oopr={flag} cycles=2 destroyed=2\n'
        if legacy:
            output = f'factory sdk={revision} bytes={length} cycles=2 destroyed=2\n'
        wrong = (output.replace(f'bytes={length}', f'bytes={length+4}') if legacy else
                 output.replace(f'oopr={flag}', f'oopr={1-flag}'))
        result = subprocess.CompletedProcess([], 0, output, '')
        device.check_factory(revision, result)
        for attr, value in [('stdout', wrong),
                            ('returncode', 124), ('stderr', 'failure'), ('stdout', output * 2)]:
            with patch.object(result, attr, value):
                reject(device.check_factory, revision, result)
    print(f'PASS {revision} synthetic gate: identity, build IDs, hashes, exports, providers, factory result')


def offline(builder):
    def prop(key):
        return subprocess.check_output(['getprop', 'ro.' + key], text=True, timeout=5).strip()

    host = prop('build.fingerprint'), os.sysconf('SC_PAGESIZE'), prop('build.version.sdk_full')
    if not host[0] or prop('build.version.sdk') != '36' or host[2] != '36.0':
        raise ValueError('need an SDK 36.0 host for the negative controls')
    print('Host:', *host, flush=True)
    legacy = builder is device.legacy
    for revision in builder.REVISIONS:
        directory, _ = device.artifacts(revision)
        reports = {}
        for kind, name in builder.libraries(revision).items():
            scanner = directory / ('compat-' + kind)
            imports, symbols = reports[kind] = [json.loads(subprocess.check_output([scanner, flag], timeout=20))
                                                 for flag in ('--json', device.marker_switch(revision))]
            check_manifest(imports, directory / name, *host[:2], '36', uid=os.getuid())
            check_providers(imports, directory / name, expected_absent=builder.gaps(revision, kind))
            gui = imports['libraries']['libgui.so']['build_id']
            keys = set(builder.markers(revision))
            found = gui_lookups(symbols, gui, keys)
            expected = {BASE, CONST_GET} | ({APPLY + 'b'} if legacy else set())
            assert found == {k: 'found' if k in expected else 'absent' for k in keys}, found
        extra = ' + apply(bool,bool)' if legacy else ''
        print(f'PASS {revision} SDK 36.0 libgui={gui}: base factory + const getId{extra} only')
        for mode in MODES:
            path = directory / mode
            result = subprocess.run([path / 'watch', path / 'trial'], capture_output=True, text=True, timeout=8)
            assert (result.returncode, result.stdout, result.stderr) == (1, '', 'draw: unsupported platform\n'), result
        print(f'PASS {revision} watched factory, movement, stress and rotation refused SDK 36.0')
        binder = json.loads(subprocess.check_output([directory / 'compat-draw', '--binder-symbols'], timeout=20))
        if legacy:
            other = subprocess.check_output([directory / 'compat-factory', '--binder-symbols'], timeout=20)
            binder = dict(draw=binder, factory=json.loads(other))
        replay(revision, host, reports, binder)
    with TemporaryDirectory(dir=OUTPUT) as temp:
        check_watch(directory / 'factory/watch', Path(temp))
