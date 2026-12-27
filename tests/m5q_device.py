#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""M5q: isolate empty transaction factory checks from the launcher and compositor."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from m5c_device import ROOT, evidence_dir, install, shell, staging
from m5k_checks import target
from m5q_reports import check_reports, replay
from build_transaction import ADAPTERS, OUTPUT, WATCH, audit_trial, build_trial, build_watch

WIRE = {'33': 104, '34': 120, '35': 136}


def artifacts(sdk):
    directory = OUTPUT / sdk
    path = directory / 'manifest.json'
    if not path.is_file():
        raise ValueError(f'run offline --sdk {sdk} first')
    manifest = json.loads(path.read_text())
    if manifest['sdk'] != sdk or manifest['qualified'] is not False:
        raise ValueError('wrong trial manifest')
    for file in (WATCH, directory / 'trial', directory / 'compat'):
        if sha256(file.read_bytes()).hexdigest() != manifest[file.name]:
            raise ValueError(f'stale {file.name}; rerun offline --sdk {sdk}')
    return directory, manifest


def offline(sdks, fetch):
    from m5q_watch import check_watch

    def prop(name):
        return subprocess.check_output(['getprop', 'ro.' + name], text=True, timeout=5).strip()

    if prop('build.version.sdk') != '36' or prop('product.cpu.abi') != 'arm64-v8a':
        raise ValueError('negative controls need an ARM64 SDK 36.0 host')
    identity = prop('build.fingerprint'), os.sysconf('SC_PAGESIZE'), prop('build.version.sdk_full')
    print('Host:', *identity, flush=True)
    build_watch()
    with TemporaryDirectory(dir=OUTPUT) as tmp:
        check_watch(WATCH, Path(tmp))
    for sdk in sdks:
        build_trial(sdk, fetch)
        directory, manifest = artifacts(sdk)
        trial, probe = directory / 'trial', directory / 'compat'
        print(f"watch={manifest['watch']} compat={manifest['compat']}", flush=True)
        imports, markers = (json.loads(subprocess.check_output([probe, flag], timeout=20))
                            for flag in ('--json', '--transaction-symbols'))
        check_reports(sdk, trial, identity, imports, markers, host=True)
        replay(sdk, trial, identity, imports, markers)
        result = subprocess.run([WATCH, trial], text=True, capture_output=True, timeout=8)
        assert (result.returncode, result.stdout, result.stderr) == (
            4, '', f'refused sdk={sdk}: platform or transaction markers\n'), result
        print(f'PASS SDK {sdk} trial refused SDK 36 before factory; runtime untested', flush=True)


def run_trial(serial, watch, trial):
    # Shell v2 carries the remote exit code and keeps stderr separate. The
    # on-device watchdog enforces three seconds even if ADB disconnects.
    return subprocess.run(['adb', '-s', serial, 'shell', '-T', 'exec ' + watch + ' ' + trial],
                          capture_output=True, text=True, timeout=10)


def on_device(sdk, serial, active):
    identity = target(serial, sdk)
    directory, manifest = artifacts(sdk)
    trial = directory / 'trial'
    audit_trial(sdk, trial)
    out = evidence_dir(f'm5q-{sdk}-')
    print('Evidence:', out, flush=True)
    (out / 'run.json').write_text(json.dumps(dict(identity=identity, active=active,
                                                  manifest=manifest), indent=2) + '\n')
    with staging('m5q', ('compat', 'watch', 'trial')) as remote:
        probe = remote + '/compat'
        install(directory / 'compat', probe)
        reports = []
        for flag, name in [('--json', 'imports'), ('--transaction-symbols', 'markers')]:
            raw = shell(probe + ' ' + flag)
            (out / (name + '.json')).write_text(raw + '\n')
            reports.append(json.loads(raw))
        check_reports(sdk, trial, identity, *reports)
        if target(serial, sdk) != identity:
            raise ValueError('target changed during inspection')
        if active:
            watch, child = remote + '/watch', remote + '/trial'
            install(WATCH, watch)
            install(trial, child)
            if artifacts(sdk)[1] != manifest:
                raise ValueError('trial artifacts changed during inspection')
            result = run_trial(serial, watch, child)
            record = dict(exit=result.returncode, stdout=result.stdout, stderr=result.stderr)
            (out / 'result.json').write_text(json.dumps(record, indent=2) + '\n')
            print(record, flush=True)
            expected = f'factory sdk={sdk} bytes={WIRE[sdk]} cycles=2 destroyed=2\n'
            if result.returncode or result.stderr or result.stdout != expected:
                raise ValueError('factory trial failed; see result.json')
            if target(serial, sdk) != identity:
                raise ValueError('target changed during trial')
    print(f"PASS M5q SDK {sdk} {'transaction lifetime' if active else 'passive exports'} only; graphics untested")
    return identity, reports[0], out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest='mode', required=True)
    local = modes.add_parser('offline', help='build and exercise SDK 36.0 negative controls without adb')
    local.add_argument('--sdk', choices=ADAPTERS, help='default: all three SDKs')
    local.add_argument('--fetch', action='store_true', help='download missing pinned source inputs')
    for name in ('inspect', 'run'):
        mode = modes.add_parser(name)
        mode.add_argument('--sdk', choices=ADAPTERS, required=True)
        mode.add_argument('--serial', required=True, help='exact ADB serial')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Python assertions are required')
    os.chdir(ROOT)
    try:
        if args.mode == 'offline':
            offline([args.sdk] if args.sdk else ADAPTERS, args.fetch)
        else:
            on_device(args.sdk, args.serial, args.mode == 'run')
    except ValueError as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
