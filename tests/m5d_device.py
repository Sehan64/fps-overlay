#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""M5d regression on an awake Infinix X6873. Only a private staging dir is used."""
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

from m5c_device import ROOT, shell, install, check_log, staging
from device_profile import INFINIX

sys.path.insert(0, str(ROOT / 'scripts'))
from build_backends import BACKENDS, LAUNCHER, OUTPUT, VARIANTS, compile_backend, pack

# Historical M5h/M5i runs must retain their pinned package hash after a rebuild.
# Switch the matching component set together, never the production build paths.
if os.environ.get('FPS_TEST_M5G_ARCHIVE') == '1':
    BACKENDS, LAUNCHER, OUTPUT = (
        ROOT / 'target/m5g-qualified' / p.relative_to(ROOT / 'target')
        for p in (BACKENDS, LAUNCHER, OUTPUT)
    )


def fixtures(work):
    launcher = LAUNCHER.read_bytes()
    payloads = {i: (BACKENDS / name).read_bytes() for i, name in VARIANTS.items()}
    assert OUTPUT.read_bytes() == pack(launcher, payloads, abi=4)
    full, draw = payloads[1], payloads[2]

    def emit(name, first, second=draw):
        path = work / name
        path.write_bytes(pack(launcher, {1: first, 2: second}, abi=4))
        return path

    def missing(data, name):
        # Change only the lookup name, then rebuild the valid package index.
        assert data.count(name) == 1
        return data.replace(name, b'X' + name[1:])

    yield emit('input', missing(full, b'WindowInfoHandleC1Ev')), 'draw', 'XindowInfoHandle'
    # Ask for an absent service in this fixture only. Never stop InputFlinger.
    yield emit('service', missing(full, 'inputflinger'.encode('utf-16le'))), 'draw', 'input: channel unavailable'
    yield emit('gui', missing(full, b'createSurface'), missing(draw, b'createSurface')), 'terminal', 'XreateSurface'
    yield emit('variant', draw), 'draw', 'incompatible v4 table'
    # Fail after a layer and a channel exist. Only the fixture DSO changes.
    shim = (ROOT / 'shim/fps_shim.cpp').read_text()
    move = 'extern "C" int fpsi_layer_move(fpsi_layer* L, float x, float y) {'
    assert shim.count(move) == 1
    for label, action, reason in [('crash', '__builtin_trap();', 'signal '),
                                  ('timeout', 'sleep(30);', 'timeout')]:
        src = work / 'fixture.cpp'
        src.write_text(shim.replace(move, move + '\n    ' + action))
        bad = compile_backend(work, 1, source=src).read_bytes()
        yield emit(label, bad), 'draw', reason
    # The probe succeeds; reject only the first production-sized presentation.
    marker = 'if (!L || !rgba_premult) return -1;'
    assert shim.count(marker) == 1
    src.write_text(shim.replace(marker, marker + '\n    if (L->w > 8) return -12;'))
    bad = compile_backend(work, 1, source=src).read_bytes()
    yield emit('present', bad), 'terminal', 'first present: rc=-12'


def cleanup():
    for command in ('dumpsys SurfaceFlinger --list', 'dumpsys input'):
        assert not shell(command + ' | grep -E "fps_overlay|fps_probe_"', expect=1)
    assert not shell('pgrep -f "^fps-probe-v4 "', expect=1)
    assert not shell('pidof fps-overlay', expect=1)


@contextmanager
def background(ctl, args, delay=1.4, seconds=20):
    response = shell(ctl + f' --hold-secs {seconds} ' + args)
    pid = int(re.search(r'started pid=(\d+)', response)[1])
    try:
        time.sleep(delay)
        if '--stress-frames 1' in args:
            wait_static(ctl, pid)
        yield pid
    finally:
        assert shell(ctl + ' --stop') == 'stopped'
        assert shell(ctl + ' --status', expect=1) == 'not running'


def check_maps(pid, mode):
    libs = shell(f'cat /proc/{pid}/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u')
    assert 'libbinder_ndk.so' in libs and not re.search(r'lib(artd?|android_runtime)[.]so', libs)
    assert ('libgui.so' in libs) == (mode != 'terminal')
    return libs


def wait_static(ctl, pid, downgrade=False):
    deadline = time.monotonic() + 6
    while True:
        log = shell(ctl + ' --log')
        if 'event loop hold=' in log and (not downgrade or 'old target removed' in log):
            assert f'pid={pid} uid=2000' in log
            return log
        if time.monotonic() >= deadline or 'FAIL ' in log:
            raise AssertionError(f'static overlay {pid} did not become ready: {log}')
        time.sleep(0.25)


def focus():
    # Only report the task ID and whether it is Settings, never app contents.
    cmd = r'''dumpsys activity activities | awk '/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }' '''.strip()
    fields = shell(cmd).split()
    assert len(fields) == 2 and fields[0].isdigit(), fields
    return fields[0], fields[1] == 'settings'


def is_home(task):
    return shell(f"dumpsys activity activities | awk '/ #{task} type=home / {{found=1}} END {{print found+0}}'") == '1'


def wait_live(ctl, pid, task=None):
    # An idle launcher can take several seconds to deliver the first FPS
    # callback. Only accept a sample from the expected process and task.
    start = time.monotonic()
    deadline = start + 9
    can_refresh = task is None
    while True:
        status = shell(ctl + ' --status')
        assert f'running pid={pid} log=' in status
        latest = re.search(r'^live fps task=(\d+) fps=', status, re.M)
        if latest and (task is None or latest[1] == task):
            return status
        # A stationary Home may submit no frames. Give it one transition,
        # but never add switches to a test counting task registrations.
        if can_refresh and time.monotonic() - start >= 2 and 'FPS callback registered' in status:
            can_refresh = False
            original, _ = focus()
            if is_home(original):
                try:
                    shell('am start -W -a android.settings.SETTINGS')
                    assert focus()[1]
                finally:
                    if focus()[1]:
                        shell('input keyevent KEYCODE_HOME')
                time.sleep(1)
                assert focus() == (original, False)
                task = original
                continue
        if time.monotonic() >= deadline:
            raise AssertionError(f'no live sample for pid={pid}, task={task}: {status}')
        time.sleep(0.4)


def failures(work, directory, ctl, program):
    for path, mode, reason in fixtures(work):
        print('TEST', path.name, flush=True)
        install(path, program)
        assert 'binderPoolStarts=0' in shell(ctl + ' --compat')
        assert 'usage:' in shell(program + ' --help')
        assert 'unknown option' in shell(program + ' --bogus', expect=2)
        state = directory + '/state'
        if path.name == 'gui':
            failed = shell(program + ' --synthetic --hold-secs 1', expect=1)
            assert 'graphics test unavailable:' in failed and 'terminal pid=' not in failed
        if path.name == 'timeout':
            with background(ctl, '--verbose --state ' + state, delay=0.6) as pid:
                status = shell(ctl + ' --status')
                assert f'running pid={pid} log=' in status
                probe = int(re.search(r'probe backend=full pid=(\d+)', shell(ctl + ' --log'))[1])
                assert not shell(f'ls -l /proc/{probe}/fd | grep fps_overlay.lock', expect=1)
                assert 'fps_probe_' + str(probe) in shell('dumpsys input | grep fps_probe_')
                assert 'lock held' in shell(program + ' --terminal --hold-secs 1', expect=1)
                shell('test ! -e ' + state)
            cleanup()
        with background(ctl, '--verbose --stats', delay=5.2 if path.name == 'timeout' else 2.2) as pid:
            status = wait_live(ctl, pid)
            assert reason in status and ('WARN terminal:' if mode == 'terminal' else 'WARN draw-only:') in status
            # An activated library remains mapped through exit, even on error.
            check_maps(pid, 'full' if path.name == 'present' else mode)
            for source in ('dumpsys SurfaceFlinger --list', 'dumpsys input'):
                pattern = 'fps_probe_' if mode == 'draw' else 'fps_probe_|fps_overlay'
                assert not shell(source + ' | grep -E "' + pattern + '"', expect=1)
            assert not shell('pgrep -f "^fps-probe-v4 "', expect=1)
            if mode == 'draw':
                info = shell('dumpsys input | grep fps_overlay')
                assert 'touchableRegion=<empty>' in info and 'channelName=' not in info
        log = shell(ctl + ' --log')
        check_log(log)
        trials = 1 if path.name == 'present' else 2
        assert log.count('parentPoolStarts=0') == trials and 'parentPoolStarts=1' not in log
        assert log.count('probe backend=full') == 1 and log.count('probe backend=draw') == trials - 1
        assert ('backend=draw abi=4' in log) == (mode == 'draw')
        assert ('backend=full abi=4' in log) == (path.name == 'present')
        assert len(re.findall(r'^WARN (draw-only|terminal):', log, re.M)) == 1
        cleanup()
        print('PASS', path.name, mode, flush=True)


def manifests(directory):
    for name in VARIANTS.values():
        path = BACKENDS / name
        wanted = json.loads(path.with_suffix('.json').read_text())
        program = directory + '/compat'
        with TemporaryDirectory(dir=ROOT / 'target') as work:
            probe = Path(work) / 'compat'
            subprocess.run([ROOT / 'scripts/build_compat_probe.sh', path, probe], check=True)
            install(probe, program)
        raw = subprocess.check_output(['adb', 'shell', program, '--json'], timeout=15)
        report = json.loads(raw)
        entries = report['imports']
        assert wanted['sha256'] == report['artifact_sha256'] == sha256(path.read_bytes()).hexdigest()
        assert sorted(e['name'] + ('@' + e['version'] if e['version'] else '') for e in entries) == wanted['imports']
        assert set(wanted['needed']) == set(report['libraries'])
        assert all(e['status'] in ('found', 'multiple') for e in entries)
        print('PASS device exports', name, 'sha256=' + wanted['sha256'], 'matched=', len(entries), flush=True)


def capture(label, profile, prefix, landscape=False, *, y=None):
    if y is None:
        y = profile.width - profile.cell if landscape else 300
    crop = profile.crop(40, y, 4, landscape)
    colors = crop.getcolors(crop.width * crop.height)
    assert sum(n for n, rgb in colors if min(rgb) > 180) > 100
    assert sum(n for n, rgb in colors if rgb == (45, 45, 45)) > .64 * crop.width * crop.height
    path = ROOT / 'cache' / (prefix + '-' + label + '.png')
    path.parent.mkdir(exist_ok=True)
    crop.save(path)
    digest = sha256(crop.tobytes()).hexdigest()
    print('adb exec-out screencap -p exit=0', crop.size, path.relative_to(ROOT), 'masked RGB sha256=' + digest, flush=True)
    return digest


@contextmanager
def portrait_rotation():
    keys = ['cmd window user-rotation', 'cmd window fixed-to-user-rotation',
            'settings get system accelerometer_rotation', 'settings get system user_rotation']
    original = [shell(k) for k in keys]
    rotation, policy, auto, user = original
    assert re.fullmatch('lock [0-3]|free', rotation) and policy in ('default', 'enabled', 'disabled')
    assert auto in ('0', '1') and user in ('0', '1', '2', '3')
    try:
        shell('cmd window fixed-to-user-rotation enabled')
        shell('cmd window user-rotation lock 0')
        time.sleep(1)
        yield
    finally:
        shell('cmd window user-rotation ' + rotation)
        shell('cmd window fixed-to-user-rotation ' + policy)
        shell('settings put system accelerometer_rotation ' + auto)
        shell('settings put system user_rotation ' + user)
        assert [shell(k) for k in keys] == original
        cleanup()


def visual(directory, ctl, program, profile=INFINIX, old=ROOT / 'target/m5c-v4', prefix='m5d'):
    assert old.exists(), old
    profile.preflight()
    cell, pill = profile.cell, profile.pill
    end_y = profile.width - cell
    land_x = profile.height - pill - 220
    state = directory + '/state'
    with portrait_rotation():
        # One initial presentation, no synthetic ticks or live text changes.
        args = '--stats --text 59 --stress-frames 1 --verbose'
        install(old, program)
        with background(ctl, args):
            reference = capture('v4', profile, prefix)
        cleanup()
        install(OUTPUT, program)
        terminal = shell('FPS_OVERLAY_FORCE_WI_TIER=invalid ' + program + ' --terminal --hold-secs 8')
        check_log(terminal)
        assert 'probe backend=' not in terminal and 'shimVersion' not in terminal
        live = shell(program + ' --stats --verbose --hold-secs 8')
        check_log(live)
        assert 'backend=full abi=4' in live and 'input attached fd=' in live
        assert int(re.search(r'presented=(\d+)', live)[1]) > 1
        cleanup()
        with background(ctl, args + ' --state ' + state) as pid:
            assert 'backend=full' in shell(ctl + ' --status')
            check_maps(pid, 'full')
            assert capture('full', profile, prefix) == reference
            info = shell('dumpsys input | grep fps_overlay')
            assert f'touchableRegion=[40,300][{40+pill},{300+cell}]' in info and 'responsive=true' in info
            shell('input swipe 200 360 400 560 300')
            time.sleep(0.5)
            saved = shell('cat ' + state)
            x, y = map(float, saved.split())
            assert abs(x - 240) < 3 and abs(y - 500) < 3
        log = shell(ctl + ' --log')
        assert 'input attached fd=' in log and 'state saved (' in log
        cleanup()
        with background(ctl, args + ' --state ' + state):
            assert 'state loaded (' + saved.replace(' ', ',') + ')' in shell(ctl + ' --log')
        cleanup()
        for mode in ['full', 'draw']:
            command = ctl if mode == 'full' else 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 ' + ctl
            with background(command, args + f' --x 40 --y {profile.height-220} --state ' + state):
                assert 'backend=' + mode in shell(ctl + ' --status')
                shell('cmd window user-rotation lock 1')
                time.sleep(1.8)
                info = shell('dumpsys input | grep fps_overlay')
                assert ('responsive=true' in info) == (mode == 'full')
                assert capture(mode + '-landscape', profile, prefix, True) == reference
            assert f'display changed={profile.height}x{profile.width} orientation=1 pos=(40,{end_y})' in shell(ctl + ' --log')
            assert shell('cat ' + state) == f'40 {end_y}'
            if mode == 'full':
                # Exercise M5f verification at launch, when both the offscreen
                # probe and production bounds need the panel transform.
                with background(ctl, args + f' --x {land_x} --y 300 --state ' + state):
                    assert 'dispatcher=verified' in shell(ctl + ' --log')
                    info = shell('dumpsys input | grep fps_overlay')
                    assert f'touchableRegion=[{end_y-300},{land_x}][{profile.width-300},{land_x+pill}]' in info and 'responsive=true' in info
                    shell(f'input swipe {land_x+160} 360 {land_x+260} 460 300')
                    time.sleep(0.4)
                    x, y = map(float, shell('cat ' + state).split())
                    assert abs(x - land_x - 100) < 3 and abs(y - 400) < 3
                print('PASS landscape launch and drag', flush=True)
            shell('cmd window user-rotation lock 0')
            time.sleep(1)
            cleanup()
        print('PASS v4 pixels, input, restored drag position, full and draw rotation', flush=True)


def main():
    assert sys.argv[1:] in (['failures'], ['visual'], ['manifests'])
    cleanup()
    files = ('fps-overlay', 'fps_overlay.sh', 'fps_overlay.log', 'state', 'compat')
    with staging('m5d', files) as directory:
        program = directory + '/fps-overlay'
        ctl = 'sh ' + directory + '/fps_overlay.sh'
        install(ROOT / 'scripts/device_run.sh', directory + '/fps_overlay.sh')
        if sys.argv[1] == 'failures':
            with TemporaryDirectory(dir=ROOT / 'target') as tmp:
                failures(Path(tmp), directory, ctl, program)
        elif sys.argv[1] == 'manifests':
            manifests(directory)
        else:
            visual(directory, ctl, program)


if __name__ == '__main__':
    main()
