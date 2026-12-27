#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""M6f: inspect two private libraries, then run one watched Android 17 trial."""
import argparse
from contextlib import contextmanager
import json
import os
import signal

from m5c_device import ROOT, evidence_dir, install, shell, staging
from m5h_device import check_manifest, check_providers
from m5j_device import gui_lookups, preflight
from m5q_device import run_trial
from build_android17 import MODES, OUTPUT, digest
import build_android17 as android17
import build_legacy as legacy


def family(revision):
    return legacy if revision in legacy.REVISIONS else android17


def marker_switch(revision):
    return '--legacy-symbols' if family(revision) is legacy else '--android17-symbols'


def artifacts(revision):
    directory = OUTPUT / revision
    data = json.loads((directory / 'manifest.json').read_text())
    if (data['sdk'] != revision or data['variant'] != family(revision).REVISIONS[revision] or
            data['qualified'] is not False or data['abi'] != 4):
        raise ValueError('unexpected draw manifest')
    expected = {'m5t/guard.sh'} | {f'{m}/{f}' for m in MODES for f in ('trial', 'watch')}
    for kind, name in family(revision).libraries(revision).items():
        expected.update((name, 'compat-' + kind))
        actual = family(revision).check_elf(directory / name, revision, kind)
        if actual != data['libraries'][kind]:
            raise ValueError(f'stale {kind} ELF manifest')
    if set(data['files']) != expected or any(digest(directory / f) != data['files'][f] for f in expected):
        raise ValueError('changed draw artifacts; rebuild before inspection')
    return directory, data


def check_reports(revision, identity, reports, binder):
    fingerprint, page, full = identity
    valid_full = ('', revision + '.0') if family(revision) is legacy else (revision,)
    if full not in valid_full or not fingerprint or page not in (4096, 16384):
        raise ValueError('wrong target revision or identity')
    common = {}
    expected = family(revision).markers(revision)
    for kind, name in family(revision).libraries(revision).items():
        path = OUTPUT / revision / name
        imports, symbols = reports[kind]
        check_manifest(imports, path, fingerprint, page, revision.split('.')[0])
        libs = imports['libraries']
        for lib, info in libs.items():
            if common.setdefault(lib, info) != info:
                raise ValueError(f'{lib} changed during inspection')
        actual = gui_lookups(symbols, libs['libgui.so']['build_id'], set(expected))
        if actual != expected:
            raise ValueError(f'{revision} libgui markers differ: {actual.items() - expected.items()}')
        check_providers(imports, path)
        for entry in imports['imports']:
            if entry['weak']:
                continue
            providers = entry['providers']
            assert isinstance(providers, list) and providers and set(providers) <= libs.keys(), entry
            assert len(providers) == len(set(providers)), entry
            assert entry['status'] == ('found' if len(providers) == 1 else 'multiple'), entry
            for token, owner in [('SurfaceComposerClient', 'libgui.so'), ('LayerMetadata', 'libgui.so'),
                                 ('7android6Parcel', 'libbinder.so'), ('AParcel_', 'libbinder_ndk.so'),
                                 ('AHardwareBuffer_', 'libnativewindow.so')]:
                if token in entry['name'] and providers != [owner]:
                    raise ValueError(f'wrong provider for {entry["name"]}: {providers}')
    # The draw loader resolves the pool starter itself, outside either ELF's imports.
    if family(revision) is legacy:
        # No Binder NDK dependency in these DSOs. Compare the two independent scans.
        if binder['factory'] != binder['draw']:
            raise ValueError('inconsistent Binder scans')
        binder = binder['draw']
    if (binder['library'] != 'libbinder_ndk.so' or binder['status'] != 'ok' or
            not binder['build_id'] or
            ('libbinder_ndk.so' in common and binder['build_id'] != common['libbinder_ndk.so']['build_id']) or
            binder['lookups'].get('ABinderProcess_startThreadPool') != 'found'):
        raise ValueError('missing or mismatched Binder thread pool export')


def target(serial, revision):
    if family(revision) is legacy:
        return preflight(serial, revision, with_minor=True)
    identity = preflight(serial, '37')
    full = shell('getprop ro.build.version.sdk_full')
    if full != revision:
        raise ValueError(f'need SDK {revision}, got {full!r}')
    return *identity, full


def check_factory(revision, result):
    sizes = [(172, 0)] if revision == '37.0' else [(188, 0), (192, 1)]
    expected = {f'factory sdk={revision} bytes={n} oopr={flag} cycles=2 destroyed=2\n'
                for n, flag in sizes}
    if family(revision) is legacy:
        size = 52 if revision == '30' else 96
        expected = {f'factory sdk={revision} bytes={size} cycles=2 destroyed=2\n'}
    if result.returncode or result.stderr or result.stdout not in expected:
        raise ValueError('factory trial failed; see factory.json')


def run(revision, serial, mode):
    milestone = 'M6g' if family(revision) is legacy else 'M6f'
    directory, manifest = artifacts(revision)
    identity = target(serial, revision)
    out = evidence_dir(f'{milestone.lower()}-{revision}-{mode}-')
    print('Evidence:', out.relative_to(ROOT), flush=True)

    def save(name, data):
        (out / (name + '.json')).write_text(json.dumps(data, indent=2) + '\n')

    def verify_target():
        if target(serial, revision) != identity:
            raise ValueError('target changed during draw trial')

    @contextmanager
    def stage(prefix, files):
        with staging(prefix, files) as remote:
            for name, relative in files.items():
                path = directory / relative
                install(path, remote + '/' + name)
                if digest(path) != manifest['files'][relative]:
                    raise ValueError(f'{relative} changed during staging')
            verify_target()
            yield remote
        verify_target()

    save('run', dict(identity=identity, mode=mode, manifest=manifest))
    names = family(revision).libraries(revision)
    scanners = {'compat-' + kind: 'compat-' + kind for kind in names}
    reports = {}
    with stage('m5q', scanners) as remote:
        for kind in names:
            reports[kind] = []
            for flag in ('--json', marker_switch(revision)):
                raw = shell(f'{remote}/compat-{kind} {flag}')
                label = 'imports' if flag == '--json' else 'markers'
                (out / f'{kind}-{label}.json').write_text(raw + '\n')
                reports[kind].append(json.loads(raw))
        raw = shell(f'{remote}/compat-draw --binder-symbols')
        (out / 'binder.json').write_text(raw + '\n')
        binder = json.loads(raw)
        if family(revision) is legacy:
            raw = shell(f'{remote}/compat-factory --binder-symbols')
            (out / 'binder-factory.json').write_text(raw + '\n')
            binder = dict(draw=binder, factory=json.loads(raw))
    check_reports(revision, identity, reports, binder)
    if mode == 'inspect':
        print(f'PASS {milestone} {revision} passive exports only')
        return
    with stage('m5q', {'watch': 'factory/watch', 'trial': 'factory/trial',
                       'factory.so': names['factory']}) as remote:
        result = run_trial(serial, remote + '/watch', remote + '/trial')
        save('factory', dict(exit=result.returncode, stdout=result.stdout, stderr=result.stderr))
        check_factory(revision, result)
        print(result.stdout, end='', flush=True)
    if mode == 'factory':
        print(f'PASS {milestone} {revision} factory only')
        return
    from m5r_device import TRIALS, exercise, observe
    if shell('dumpsys power | grep "^  mWakefulness="') != 'mWakefulness=Awake':
        raise ValueError('keep the display awake in portrait')
    if family(revision) is legacy:
        from m6g_observe import observer
        observe = observer(revision)
    observe()
    files = {'watch': mode + '/watch', 'trial': mode + '/trial', 'draw.so': names['draw']}
    if mode == 'm5t':
        files['guard.sh'] = 'm5t/guard.sh'
    with stage(mode, files) as remote:
        result = exercise(revision.split('.')[0], family(revision).REVISIONS[revision], remote, out,
                          mode, observe=observe)
    save('result', result)
    print(f'PASS {milestone} {revision} {TRIALS[mode][2]}: pixels, no input or ART, drain and removal')


def main(builder=android17, description=__doc__):
    parser = argparse.ArgumentParser(description=description)
    commands = parser.add_subparsers(dest='action', required=True)
    commands.add_parser('offline', help='exercise the built artifacts on SDK 36.0 without adb')
    inspect = commands.add_parser('inspect')
    active = commands.add_parser('run')
    for cmd in (inspect, active):
        cmd.add_argument('--sdk', choices=builder.REVISIONS, required=True)
        cmd.add_argument('--serial', required=True, help='exact ADB serial')
    modes = {'factory': 'factory', 'move': 'm5r', 'stress': 'm5s', 'rotation': 'm5t'}
    active.add_argument('--trial', choices=modes, default='factory',
                        help='rotation temporarily changes display settings and checks restoration')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Python assertions are required')
    os.chdir(ROOT)
    try:
        if args.action == 'offline':
            from m6f_replay import offline
            offline(builder)
            return
        mode = 'inspect' if args.action == 'inspect' else modes[args.trial]
        if mode == 'm5t':
            for sig in (signal.SIGHUP, signal.SIGTERM):
                signal.signal(sig, signal.default_int_handler)
        run(args.sdk, args.serial, mode)
    except (ValueError, FileNotFoundError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
