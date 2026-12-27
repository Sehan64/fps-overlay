#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Assess the review build on ARM64 Android 13–15 without requesting graphics."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import os
import re

from m5c_device import adb, check_log, evidence_dir, install, shell, staging
from m5d_device import (BACKENDS, LAUNCHER, OUTPUT, ROOT, VARIANTS, background,
                        check_maps, cleanup, focus, is_home, pack, wait_live)
from m5h_device import build_probes, check_fps_methods, check_manifest
from compat_manifest import ANDROID13_GUI, SET_BUFFER_14, SET_BUFFER_15
from loader_bundle import check_segments

REVIEW = '72cb061616bc349b51f01940b7ef283abb89b69928371f025f491278154147a8'
MILESTONES = {'33': 'M5m', '34': 'M5l', '35': 'M5j'}
# Probe manifests describe the pinned package, independent of the target SDK.
PROBES = ROOT / 'target/m5j'
ARTIFACTS = {'package': OUTPUT, 'full': BACKENDS / VARIANTS[1], 'draw': BACKENDS / VARIANTS[2]}
LOOKUPS = {'_ZN7android21SurfaceComposerClient11Transaction5getIdEv',
           '_ZNK7android21SurfaceComposerClient11Transaction5getIdEv',
           '_ZTVN7android21SurfaceComposerClient11TransactionE'}


def check_package():
    release = OUTPUT.read_bytes()
    if sha256(release).hexdigest() != REVIEW:
        raise ValueError('expected the M5i review build; leave FPS_TEST_M5G_ARCHIVE unset')
    payloads = {i: (BACKENDS / name).read_bytes() for i, name in VARIANTS.items()}
    assert pack(LAUNCHER.read_bytes(), payloads, abi=4) == release, 'stale components'
    print('package sha256=' + REVIEW, flush=True)


def preflight(serial, expected_sdk='35', *, with_minor=False):
    os.environ['ANDROID_SERIAL'] = serial
    assert adb('get-serialno') == serial
    sdk = shell('getprop ro.build.version.sdk')
    abi = shell('getprop ro.product.cpu.abi')
    page = int(shell('getconf PAGE_SIZE'))
    if sdk != expected_sdk or abi != 'arm64-v8a' or page not in (4096, 16384):
        raise ValueError(f'need ARM64 SDK {expected_sdk} and 4/16 KiB pages; '
                         f'got SDK {sdk}, {abi}, page={page}')
    assert shell('id -u') == '2000' and shell('getenforce') == 'Enforcing'
    fingerprint = shell('getprop ro.build.fingerprint')
    assert fingerprint
    # A nested check must not accept a replacement device as a new baseline.
    pinned = os.environ.get('FPS_M5U_IDENTITY')
    if with_minor or pinned is not None:
        full = shell('getprop ro.build.version.sdk_full')
        if full not in ('', sdk + '.0'):
            raise ValueError(f'unsupported SDK {sdk} minor version: {full}')
        if pinned is not None and json.loads(pinned) != [fingerprint, page, full]:
            raise ValueError('target changed since M5u preflight')
        if with_minor:
            return fingerprint, page, full
    return fingerprint, page


def gui_lookups(data, build_id, keys):
    assert data['library'] == 'libgui.so' and data['build_id'] == build_id
    lookups = data['lookups']
    assert set(lookups) == keys
    allowed = {'found', 'absent'} if data['status'] == 'ok' else {'unknown'}
    assert set(lookups.values()) <= allowed, data
    return lookups


def passive(directory, out, fingerprint, page, sdk):
    probe = directory + '/compat'
    libraries = {}
    reports = {}
    for name, artifact in ARTIFACTS.items():
        install(PROBES / name, probe)
        raw = shell(probe + ' --json')
        (out / (name + '.json')).write_text(raw + '\n')
        report = reports[name] = json.loads(raw)
        check_manifest(report, artifact, fingerprint, page, sdk)
        for lib, entry in report['libraries'].items():
            assert libraries.setdefault(lib, entry) == entry, lib
        # Missing graphics exports are findings, not a reason to skip FPS.
        print(name, 'strong imports:', dict(Counter(e['status'] for e in report['imports']
                                                  if not e['weak'])), flush=True)
    raw = shell(probe + ' --transaction-symbols')
    (out / 'transaction.json').write_text(raw + '\n')
    tx = json.loads(raw)
    gui_id = libraries['libgui.so']['build_id']
    gui_lookups(tx, gui_id, LOOKUPS)
    if sdk == '33':
        raw = shell(probe + ' --android13-symbols')
        (out / 'android13.json').write_text(raw + '\n')
        lookups = gui_lookups(json.loads(raw), gui_id, set(ANDROID13_GUI.values()))
        print('SDK 33 graphics:', {name: lookups[key] for name, key in ANDROID13_GUI.items()})
    if sdk in ('33', '34'):
        raw = shell(probe + ' --buffer-symbols')
        (out / 'buffer.json').write_text(raw + '\n')
        buffer = json.loads(raw)
        lookups = gui_lookups(buffer, gui_id, {SET_BUFFER_14, SET_BUFFER_15})
        print('setBuffer SDK 34:', lookups[SET_BUFFER_14], 'SDK 35:', lookups[SET_BUFFER_15])
    for lib, entry in libraries.items():
        if entry['status'] != 'ok' or not entry['build_id']:
            print('INCOMPLETE export evidence:', lib, entry)
    program = directory + '/fps-overlay'
    install(OUTPUT, program)
    raw = shell(program + ' --compat')
    (out / 'compat.txt').write_text(raw + '\n')
    fields = dict(item.split('=', 1) for item in raw.split())
    assert fields.items() >= dict(mode='passive', sdk=sdk, qualified='false', page=str(page),
                                   fingerprint=fingerprint, package='1', abi='4', full='true',
                                   draw='true', qpr2='true', binderPoolStarts='0',
                                   activeChecks='none').items()
    for report in reports.values():
        assert report['methods'] == reports['package']['methods']
        check_fps_methods(report, require_all_methods=False)


def switch_tasks(ctl, pid, home):
    wait_live(ctl, pid, home)
    assert focus() == (home, False)
    try:
        shell('am start -W -a android.settings.SETTINGS')
        task, settings = focus()
        assert settings and task != home
        wait_live(ctl, pid, task)
    finally:
        if focus()[1]:
            shell('input keyevent KEYCODE_HOME')
    wait_live(ctl, pid, home)
    assert focus() == (home, False)
    return [home, task, home]


def live(directory, out, sdk):
    assert shell('dumpsys power | grep "^  mWakefulness="') == 'mWakefulness=Awake'
    cleanup()
    home, settings = focus()
    assert not settings and is_home(home), 'start on the unlocked user-0 Home screen'
    install(ROOT / 'scripts/device_run.sh', directory + '/fps_overlay.sh')
    ctl = 'sh ' + directory + '/fps_overlay.sh'
    for name, flags in [('default', '--verbose'), ('terminal', '--terminal --verbose')]:
        try:
            with background(ctl, flags, seconds=60) as pid:
                if name == 'default':
                    expected = switch_tasks(ctl, pid, home)
                else:
                    wait_live(ctl, pid)
                libs = check_maps(pid, 'terminal')
                (out / (name + '.maps')).write_text(libs + '\n')
        finally:
            log = shell(ctl + ' --log')
            (out / (name + '.log')).write_text(log + '\n')
            cleanup()
        tasks = check_log(log, stack='stack listener registered' in log)
        assert f'fps-overlay terminal pid={pid} binderPoolStarts=1' in log
        assert not re.search(r'backend=|parentPoolStarts=|input attached|shimVersion=', log)
        if name == 'default':
            assert f'WARN terminal: policy: no qualified backend for SDK {sdk} ' in log
            assert tasks == expected, (tasks, expected)
            assert re.findall(r'^live fps task=([0-9]+) fps=[0-9.]+ samples=1 ', log, re.M) == expected
        else:
            assert 'WARN terminal:' not in log


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('prepare', 'inspect', 'live'))
    parser.add_argument('--sdk', choices=MILESTONES, default='35', help='target API level (default: 35)')
    parser.add_argument('--serial', help='exact adb serial or wireless IP:port for inspect/live')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Python assertions are required')
    if args.mode != 'prepare' and not args.serial:
        parser.error('--serial is required for device checks')
    milestone = MILESTONES[args.sdk]
    os.chdir(ROOT)
    try:
        check_package()
        if args.mode == 'prepare':
            PROBES.mkdir(exist_ok=True)
            build_probes(PROBES, ARTIFACTS)
            for name in ARTIFACTS:
                check_segments(PROBES / name)
            print(f'PASS {milestone} offline preparation')
            return
        target = preflight(args.serial, args.sdk)
    except ValueError as error:
        parser.error(str(error))
    if not all((PROBES / name).is_file() for name in ARTIFACTS):
        parser.error('run prepare first')
    required = {'33': b'--android13-symbols', '34': b'--buffer-symbols'}.get(args.sdk)
    if required and required not in (PROBES / 'draw').read_bytes():
        parser.error(f'stale probe; rerun prepare --sdk {args.sdk}')
    out = evidence_dir(f'{milestone.lower()}-{args.sdk}-')
    print('Evidence:', out.relative_to(ROOT), flush=True)
    files = ('compat', 'fps-overlay', 'fps_overlay.sh', 'fps_overlay.log')
    with staging(milestone.lower(), files) as directory:
        passive(directory, out, *target, args.sdk)
        if args.mode == 'live':
            live(directory, out, args.sdk)
    assert preflight(args.serial, args.sdk) == target
    print(milestone, args.mode, 'finished; review evidence in', out.relative_to(ROOT))


if __name__ == '__main__':
    main()
