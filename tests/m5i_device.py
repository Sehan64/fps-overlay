#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""M5i: qualify QPR2 graphics and 16 KiB loading independently."""
import argparse
from hashlib import sha256
import json
import os
import re
import shlex
import subprocess
import sys
import time

from device_profile import INFINIX, Profile
from m5c_device import ROOT, adb, check_log, install, shell, staging
from m5d_device import (BACKENDS, LAUNCHER, OUTPUT, VARIANTS, background, capture,
                        check_maps, cleanup, pack, portrait_rotation, wait_live)
from m5e_device import stress
from m5h_device import M5G, check_report

QPR2 = BACKENDS / VARIANTS[4]
LOOKUPS = {'_ZN7android21SurfaceComposerClient11Transaction5getIdEv',
           '_ZTVN7android21SurfaceComposerClient11TransactionE'}

GRAPHICS_MODES = {'inspect-36.0': '36.0', 'inspect-36.1': '36.1',
                  'rehearse': '36.0', 'qpr2': '36.1'}


def require_target(mode, sdk, version, page):
    if mode == 'loader-16k':
        if sdk < 33 or page != 16384:
            raise ValueError(f'loader requires API 33+ and 16384-byte pages; got API {sdk}, page={page}')
        return
    expected = GRAPHICS_MODES[mode]
    if sdk != 36 or version != expected or page not in (4096, 16384):
        raise ValueError(f'{mode} requires SDK {expected} with 4 or 16 KiB pages; '
                         f'got SDK {sdk} full={version}, page={page}')


def preflight(serial, mode):
    os.environ['ANDROID_SERIAL'] = serial
    print('ANDROID_SERIAL=' + shlex.quote(serial), flush=True)
    assert adb('get-serialno') == serial
    fingerprint = shell('getprop ro.build.fingerprint')
    sdk = int(shell('getprop ro.build.version.sdk'))
    version = shell('getprop ro.build.version.sdk_full')
    page = int(shell('getconf PAGE_SIZE'))
    assert fingerprint and shell('getprop ro.product.cpu.abi') == 'arm64-v8a'
    assert shell('id').startswith('uid=2000(shell)') and shell('getenforce') == 'Enforcing'
    require_target(mode, sdk, version, page)
    if mode == 'rehearse' and fingerprint != INFINIX.fingerprint:
        raise ValueError('rehearse requires the qualified Infinix firmware')
    return fingerprint, version, page


def passive(directory, fingerprint, version, page):
    payloads = {i: (BACKENDS / name).read_bytes() for i, name in VARIANTS.items()}
    release = OUTPUT.read_bytes()
    assert sha256(release).hexdigest() == M5G, 'expected the previously qualified M5g release'
    assert pack(LAUNCHER.read_bytes(), payloads, abi=4) == release, 'stale components'
    program = directory + '/fps-overlay'
    install(OUTPUT, program)
    fields = dict(item.split('=', 1) for item in shell(program + ' --compat').split())
    assert fields.items() >= dict(mode='passive', sdk='36', sdk_full=version, page=str(page),
                                   fingerprint=fingerprint, package='1', abi='4', qpr2='true',
                                   binderPoolStarts='0', activeChecks='none').items()
    if version == '36.1':
        assert fields['qualified'] == 'false'
    probe = directory + '/compat'
    builds = {}
    methods = None
    for artifact, name in ((OUTPUT, 'm5i-compat'), (QPR2, 'm5i-qpr2-compat')):
        install(BACKENDS.parent / name, probe)
        raw = shell(probe + ' --json')
        (ROOT / 'cache' / f'{name}-{version}.json').write_text(raw + '\n')
        report = json.loads(raw)
        check_report(report, artifact, fingerprint, page, require_all_methods=False)
        if methods is None:
            methods = report['methods']
        assert methods == report['methods']
        for lib, entry in report['libraries'].items():
            assert builds.setdefault(lib, entry['build_id']) == entry['build_id'], lib
    raw = shell(probe + ' --qpr2-symbols')
    (ROOT / 'cache' / f'm5i-lookups-{version}.json').write_text(raw + '\n')
    symbols = json.loads(raw)
    assert symbols['status'] == 'ok' and symbols['library'] == 'libgui.so'
    assert symbols['build_id'] == builds['libgui.so'] and set(symbols['lookups']) == LOOKUPS
    missing = [k for k, v in symbols['lookups'].items() if v != 'found']
    if fingerprint == INFINIX.fingerprint and version == '36.0':
        assert set(symbols['lookups'].values()) == {'absent'}
    print('Unavailable QPR2 transaction lookups:', missing, flush=True)
    return missing


def display_profile(fingerprint, backend):
    def effective(field):
        values = dict(re.findall(rf'^(Physical|Override) {field}: ([0-9x]+)$', shell('wm ' + field), re.M))
        return values.get('Override') or values['Physical']

    width, height = map(int, effective('size').split('x'))
    density = int(effective('density'))
    cell = (56 * density + 80) // 160
    if not (40 + 4 * cell <= width < height and 300 + cell <= height):
        raise ValueError('visual test requires a portrait panel with space for the stats pill')
    return Profile(backend, fingerprint, width, height, density, cell, '', 0)


def draw_only(ctl, pid, profile, y):
    log = shell(ctl + ' --log')
    assert f'backend={profile.name} abi=4' in log and 'WARN draw-only:' in log
    if profile.name == 'qpr2':
        assert 'experimental=true' in log and 'QPR2 touch is unqualified' in log
    assert f'display={profile.width}x{profile.height} orientation=0' in log
    assert f'mode=pill buffer={profile.pill}x{profile.cell} pos=(40,{y})' in log
    assert ' input=false' in log and 'input attached' not in log and 'WARN terminal:' not in log
    check_maps(pid, profile.name)
    no_channel(pid)


def no_channel(pid):
    lines = shell('dumpsys input | grep fps_overlay').splitlines()
    assert len(lines) == 1 and f'ownerPid={pid},' in lines[0], lines
    assert 'inputConfig=NO_INPUT_CHANNEL' in lines[0] and 'touchableRegion=<empty>' in lines[0]
    assert 'channelName=' not in lines[0]


def graphics(directory, ctl, profile):
    prefix = 'm5i-' + profile.name
    args = '--stats --verbose'
    if profile.name == 'qpr2':
        args += ' --experimental'
    else:
        ctl = 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 ' + ctl
    with background(ctl, args + ' --x 40 --y 300', seconds=35) as pid:
        wait_live(ctl, pid)
        draw_only(ctl, pid, profile, 300)
        capture('live', profile, prefix)
    log = shell(ctl + ' --log')
    check_log(log, stack='stack listener registered' in log)
    assert int(re.search(r'loop done presented=(\d+)', log)[1]) > 1
    cleanup()

    # Keep the text constant so the two masked crops can be compared exactly.
    static = args + ' --text 59 --stress-frames 1 --x 40'
    state = directory + '/state'
    end_y = profile.width - profile.cell
    # Stay above portrait navigation, but below the future landscape clamp.
    y = max(end_y + 1, profile.height - 2 * profile.cell)
    with background(ctl, static + f' --y {y} --state {state}', seconds=30) as pid:
        draw_only(ctl, pid, profile, y)
        reference = capture('portrait', profile, prefix, y=y)
        shell('cmd window user-rotation lock 1')
        expected = f'display changed={profile.height}x{profile.width} orientation=1 pos=(40,{end_y})'
        deadline = time.monotonic() + 8
        while expected not in shell(ctl + ' --log'):
            if time.monotonic() >= deadline:
                raise AssertionError('missing ' + expected)
            time.sleep(.4)
        time.sleep(.5)
        no_channel(pid)
        assert capture('landscape', profile, prefix, True) == reference
    assert shell('cat ' + state) == f'40 {end_y}'
    cleanup()
    print('PASS', profile.name, 'live FPS, no input, position, pixel match and saved rotation clamp')


def active(directory, fingerprint, rehearsal, missing):
    assert shell('dumpsys power | grep "^  mWakefulness="') == 'mWakefulness=Awake'
    cleanup()
    install(ROOT / 'scripts/device_run.sh', directory + '/fps_overlay.sh')
    ctl = 'sh ' + directory + '/fps_overlay.sh'
    with background(ctl, '--verbose' + (' --terminal' if rehearsal else ''), seconds=30) as pid:
        wait_live(ctl, pid)
        check_maps(pid, 'terminal')
    log = shell(ctl + ' --log')
    check_log(log, stack='stack listener registered' in log)
    assert f'fps-overlay terminal pid={pid} ' in log and 'backend=' not in log
    cleanup()
    if not rehearsal:
        assert 'WARN terminal: policy: no qualified backend' in log
        if missing:
            raise RuntimeError(f'QPR2 libgui exports missing: {missing}')
    profile = display_profile(fingerprint, 'draw' if rehearsal else 'qpr2')
    with portrait_rotation():
        graphics(directory, ctl, profile)
    if not rehearsal:
        try:
            stress(directory + '/fps-overlay', 'qpr2', 'm5i')
        finally:
            cleanup()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=(*GRAPHICS_MODES, 'loader-16k'))
    parser.add_argument('--serial', required=True, help='exact adb serial or wireless IP:port')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Run without Python optimization; assertions are required')
    os.chdir(ROOT)
    try:
        target = preflight(args.serial, args.mode)
    except ValueError as error:
        parser.error(str(error))
    if args.mode == 'loader-16k':
        cmd = [sys.executable, '-B', 'tests/loader_probe.py', '--device', '--expect-page', '16384']
        print('$', shlex.join(cmd), flush=True)
        subprocess.run(cmd, check=True, timeout=240)
    else:
        (ROOT / 'cache').mkdir(exist_ok=True)
        files = ('fps-overlay', 'compat', 'fps_overlay.sh', 'fps_overlay.log', 'state')
        with staging('m5i', files) as directory:
            missing = passive(directory, *target)
            if args.mode == 'inspect-36.1' and missing:
                raise RuntimeError(f'QPR2 libgui exports missing: {missing}')
            if args.mode in ('qpr2', 'rehearse'):
                active(directory, target[0], args.mode == 'rehearse', missing)
    assert preflight(args.serial, args.mode) == target
    print('PASS M5i', args.mode, 'and cleanup')


if __name__ == '__main__':
    main()
