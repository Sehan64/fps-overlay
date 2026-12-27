#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""M5k/M5l/M5p: check isolated draw builds on SDK 36, or inspect a target passively."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from m5c_device import ROOT, evidence_dir, install, shell, staging
from m5h_device import check_manifest, check_providers
from m5j_device import LOOKUPS, gui_lookups, preflight
from build_backends import AIDL, LIBS, SDK33_MISSING, compiler_flags
from build_draw import SDK33, SDK34, SDK35, build, check_transaction
from compat_manifest import ANDROID13_GUI, LAYER_ID, METADATA_TABLE_13

ADAPTERS = {adapter.sdk: adapter for adapter in (SDK33, SDK34, SDK35)}
# The const getter identifies a different transaction family. Even a matching
# export set is insufficient: SDK 36.1 has a different wire format.
CONST_ID = '_ZNK7android21SurfaceComposerClient11Transaction5getIdEv'
EXPECTED = {key: 'absent' if key == CONST_ID else 'found' for key in LOOKUPS}
EXPECTED_33 = {key: 'found' if key.startswith('_ZTV') else 'absent' for key in LOOKUPS}
REPORTS = {'imports': '--json', 'transaction': '--transaction-symbols', 'buffer': '--buffer-symbols'}


def report_flags(adapter):
    return {**REPORTS, 'android13': '--android13-symbols'} if adapter == SDK33 else REPORTS


def check_artifacts(adapter):
    path = adapter.candidate.with_suffix('.json')
    if not all(p.is_file() for p in (path, adapter.candidate, adapter.probe)):
        raise ValueError(f'build the {adapter.milestone} candidate and probe first')
    manifest = json.loads(path.read_text())
    assert manifest['variant'] == adapter.variant and manifest['sdk'] == int(adapter.sdk)
    assert manifest['qualified'] is False and manifest['soname'] == adapter.candidate.name
    for key, artifact in [('sha256', adapter.candidate), ('probe_sha256', adapter.probe)]:
        if manifest[key] != sha256(artifact.read_bytes()).hexdigest():
            raise ValueError(f'stale {artifact.name}; rebuild the {adapter.milestone} artifacts')
    probe = adapter.probe.read_bytes()
    if any(flag.encode() not in probe for flag in report_flags(adapter).values()):
        raise ValueError('stale passive probe; rebuild before inspection')
    check_transaction(adapter, adapter.candidate)


def check_exports(adapter, reports, *, host=False):
    report = reports['imports']
    gui = report['libraries']['libgui.so']
    assert gui['status'] == 'ok' and gui['build_id'], gui
    tx = gui_lookups(reports['transaction'], gui['build_id'], LOOKUPS)
    buffers = gui_lookups(reports['buffer'], gui['build_id'], {SDK34.buffer, SDK35.buffer})
    assert reports['transaction']['status'] == reports['buffer']['status'] == 'ok'
    print('libgui.so', gui['build_id'], tx, flush=True)
    print('setBuffer SDK 34:', buffers[SDK34.buffer], 'SDK 35:', buffers[SDK35.buffer], flush=True)
    # A host may lack older GUI methods. The actual target must supply every
    # strong import, with the SDK-specific methods in this same libgui build.
    if adapter == SDK33:
        specific = gui_lookups(reports['android13'], gui['build_id'], set(ANDROID13_GUI.values()))
        assert reports['android13']['status'] == 'ok'
        print('SDK 33 graphics:', {k: specific[v] for k, v in ANDROID13_GUI.items()}, flush=True)
        required = set(specific) | {LAYER_ID, METADATA_TABLE_13}
        absent = SDK33_MISSING if host else set()
        expected = EXPECTED_33
    else:
        specific = buffers
        required = {adapter.buffer}
        absent = required if host and adapter == SDK34 and buffers[adapter.buffer] == 'absent' else set()
        expected = EXPECTED
    check_providers(report, adapter.candidate, expected_absent=absent)
    for name in required:
        entry, = (e for e in report['imports'] if e['name'] == name)
        assert not entry['weak'] and ('libgui.so' in entry['providers']) == (name not in absent), entry
        if name in specific:
            assert (specific[name] == 'found') == (name not in absent), name
    if not host and tx != expected:
        raise ValueError(f'SDK {adapter.sdk} transaction exports do not match the candidate')
    return absent


def parcel_checks(adapter, work):
    fixture = work / 'transaction'
    flags = compiler_flags(adapter.variant, work=work)
    aidl = work if adapter == SDK34 else AIDL
    subprocess.run([*flags, '-Ishim', 'tests/android15_transaction.cpp',
                    aidl / 'android/gui/FrameTimelineInfo.cpp', '-nostdlib++',
                    '-Wl,--as-needed,-z,defs,-z,now',
                    *[LIBS / f'lib{name}.so' for name in ('binder_ndk', 'binder', 'utils', 'c++')],
                    '-o', fixture], check=True)
    subprocess.run([fixture], check=True, timeout=15)


def loader_checks(adapter, work, absent):
    gate = work / 'gate'
    cc = ['./scripts/cc-ndk.sh', '-Ishim', '-Wall', '-Wextra', '-Werror',
          'tests/qpr2_gate.c', '-ldl', '-o', gate]
    subprocess.run(cc, check=True)
    if absent:
        failed = subprocess.run([gate, adapter.candidate], capture_output=True, text=True, timeout=15)
        assert failed.returncode == 1 and any(f'cannot locate symbol "{name}"' in failed.stderr
                                              for name in absent), failed
        print('PASS SDK 36 loader rejected SDK', adapter.sdk, 'missing export:', failed.stderr.strip(), flush=True)
        # Only this second test executable satisfies the missing relocations.
        # The candidate and the passive probe contain no substitute exports.
        traps = {adapter.buffer: 'BUFFER', ANDROID13_GUI['createSurface']: 'CREATE',
                 ANDROID13_GUI['metadata']: 'METADATA', METADATA_TABLE_13: 'VTABLE'}
        for name in sorted(absent):
            cc.extend([f'-DFPS_TEST_{traps[name]}_SYMBOL="{name}"', f'-Wl,--export-dynamic-symbol={name}'])
        subprocess.run(cc, check=True)
        print('Testing entry with traps for absent exports:', flush=True)
    subprocess.run([gate, adapter.candidate], check=True, timeout=15)


def offline(adapter, fetch):
    def prop(key):
        return subprocess.check_output(['getprop', key], text=True, timeout=5).strip()

    if prop('ro.build.version.sdk') != '36' or prop('ro.product.cpu.abi') != 'arm64-v8a':
        raise ValueError('offline native checks need an ARM64 SDK 36 host')
    fingerprint = prop('ro.build.fingerprint')
    print('SDK 36 host:', fingerprint, flush=True)
    build(adapter, fetch=fetch)
    check_artifacts(adapter)
    reports = {name: json.loads(subprocess.check_output([adapter.probe, flag], timeout=20))
               for name, flag in report_flags(adapter).items()}
    check_manifest(reports['imports'], adapter.candidate, fingerprint, os.sysconf('SC_PAGESIZE'),
                   '36', uid=os.getuid())
    absent = check_exports(adapter, reports, host=True)
    with TemporaryDirectory(dir=adapter.directory) as tmp:
        if adapter == SDK33:
            # M5o covers platform Parcel and slot ownership. Exercise the
            # candidate's actual list parser and bounded subprocess here.
            observer = Path(tmp) / 'observer'
            subprocess.run(['clang++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-Ishim',
                            'tests/m5p_observer.cpp', '-o', observer], check=True)
            subprocess.run([observer], check=True, timeout=15)
        else:
            parcel_checks(adapter, Path(tmp))
        loader_checks(adapter, Path(tmp), absent)
    print(f'PASS {adapter.milestone} offline; SDK {adapter.sdk} runtime untested')


def target(serial, sdk):
    return preflight(serial, sdk, with_minor=True)


def inspect(adapter, serial):
    identity = target(serial, adapter.sdk)
    check_artifacts(adapter)
    prefix = adapter.milestone.lower()
    out = evidence_dir(f'{prefix}-{adapter.sdk}-')
    print('Evidence:', out.relative_to(ROOT), flush=True)
    # Only the ELF scanner goes to the device, never an isolated candidate.
    with staging(prefix, ('compat',)) as directory:
        probe = directory + '/compat'
        install(adapter.probe, probe)
        for name, flag in report_flags(adapter).items():
            raw = shell(probe + ' ' + flag)
            (out / (name + '.json')).write_text(raw + '\n')
    assert target(serial, adapter.sdk) == identity, 'target changed during inspection'
    reports = {name: json.loads((out / (name + '.json')).read_text()) for name in report_flags(adapter)}
    check_manifest(reports['imports'], adapter.candidate, identity[0], identity[1], adapter.sdk)
    check_exports(adapter, reports)
    print(f'PASS {adapter.milestone} passive exports only; graphics untested')
    return identity, reports['imports'], out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest='mode', required=True)
    local = modes.add_parser('offline', help='build and check on the SDK 36 Termux host, without adb')
    local.add_argument('--fetch', action='store_true', help='download missing SDK 33 or 34 source inputs')
    device = modes.add_parser('inspect', help='compare exports on the selected ARM64 target')
    for mode in (local, device):
        mode.add_argument('--sdk', choices=ADAPTERS, default='35', help='target API level (default: 35)')
    device.add_argument('--serial', required=True, help='exact adb serial or wireless IP:port')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Python assertions are required')
    os.chdir(ROOT)
    try:
        if args.mode == 'offline':
            offline(ADAPTERS[args.sdk], args.fetch)
        else:
            inspect(ADAPTERS[args.sdk], args.serial)
    except ValueError as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
