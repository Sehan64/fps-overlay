# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""M5q: compare a factory trial ELF and two passive reports before execution."""
from contextlib import redirect_stdout
from io import StringIO
import os

from m5h_device import check_manifest, check_providers
from m5j_device import gui_lookups, LOOKUPS
from m5k_checks import EXPECTED, EXPECTED_33


def _owner(name):
    if 'SurfaceComposerClient11Transaction' in name:
        return 'libgui.so'
    if '7android6Parcel' in name:
        return 'libbinder.so'
    if 'AParcel_' in name:
        return 'libbinder_ndk.so'
    return None


def check_reports(sdk, trial, identity, imports, markers, *, host=False):
    if not __debug__:
        raise RuntimeError('passive checks require Python assertions')
    fingerprint, page, full = identity
    actual = '36' if host else sdk
    if sdk not in ('33', '34', '35') or full not in ('', actual + '.0'):
        raise ValueError(f'unsupported SDK for factory trial: {sdk}, full={full}')
    assert fingerprint and page in (4096, 16384)
    check_manifest(imports, trial, fingerprint, page, actual, uid=os.getuid() if host else 2000)
    libs = imports['libraries']
    gui_id = libs['libgui.so']['build_id']
    lookups = gui_lookups(markers, gui_id, LOOKUPS)
    expected = EXPECTED_33 if sdk == '33' else EXPECTED
    # Offline SDK 36.0 is a negative control only, never a target exception.
    valid = lookups != expected if host else lookups == expected
    if markers['status'] != 'ok' or not valid:
        raise ValueError(f'unexpected SDK {actual} transaction markers: {lookups}')
    for entry in imports['imports']:
        if entry['weak']:
            continue
        providers = entry['providers']
        assert isinstance(providers, list) and providers and set(providers) <= libs.keys(), entry
        assert len(set(providers)) == len(providers), entry
        assert entry['status'] == ('found' if len(providers) == 1 else 'multiple'), entry
        owner = _owner(entry['name'])
        if owner and providers != [owner]:
            raise ValueError(f"{entry['name']} must resolve only in {owner}: {providers}")
    check_providers(imports, trial)
    print('libgui.so', gui_id, lookups, flush=True)


def replay(sdk, trial, identity, imports, markers):
    """Simulate target identity and transaction markers, preserving the real ELF imports."""
    target = (*identity[:2], sdk + '.0')
    report = dict(imports, sdk=sdk, uid=2000)
    symbols = dict(markers, lookups=EXPECTED_33 if sdk == '33' else EXPECTED)

    def reject(data=report, tx=symbols):
        try:
            check_reports(sdk, trial, target, data, tx)
        except (AssertionError, ValueError):
            return
        raise AssertionError('inconsistent factory evidence accepted')

    # Do not print a passive target verdict for synthetic data.
    with redirect_stdout(StringIO()):
        check_reports(sdk, trial, target, report, symbols)
        reject(imports)
        reject(dict(report, artifact_sha256='stale'))
        reject(tx=dict(symbols, build_id='different'))
        for key, status in symbols['lookups'].items():
            wrong = 'absent' if status == 'found' else 'found'
            reject(tx=dict(symbols, lookups={**symbols['lookups'], key: wrong}))
        for owner in ['libgui.so', 'libbinder.so'] + (['libbinder_ndk.so'] if sdk != '33' else []):
            entries = report['imports'].copy()
            i = next(i for i, e in enumerate(entries) if not e['weak'] and _owner(e['name']) == owner)
            entries[i] = dict(entries[i], providers=['libc.so'], status='found')
            reject(dict(report, imports=entries))
            entries[i] = dict(entries[i], providers=[])
            reject(dict(report, imports=entries))
    print(f'PASS SDK {sdk} simulated passive gate: identity, hash, build ID, markers and providers')
