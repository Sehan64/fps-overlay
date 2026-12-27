#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""M5r–M5t: isolated drawing, stress or rotation outside the launcher."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
from tempfile import TemporaryDirectory
import time

from m5c_device import ROOT, evidence_dir, install, shell, staging
from m5d_device import check_maps
from m5k_checks import target
from m5r_gate import check_gate, qualify
from m5r_observe import check_observer, observe
from m5r_pixels import check_pixels, verify_pixels
from m5r_session import exchange
from loader_bundle import audit, compile_elf


TRIALS = {
    'm5r': (30, [], 'move'),
    'm5s': (120, ['-DFPS_DRAW_STRESS'], '20 × 60 stress'),
    'm5t': (60, ['-DFPS_DRAW_ROTATION'], 'portrait → landscape → portrait'),
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def offline(mode):
    from m5q_watch import check_watch

    output = ROOT / 'target' / mode
    output.mkdir(parents=True, exist_ok=True)
    seconds, flags, _ = TRIALS[mode]
    with TemporaryDirectory(dir=output) as temp:
        work = Path(temp)
        watch, trial = work / 'watch', work / 'trial'
        compile_elf(watch, '-fPIE', '-pie', f'-DTRIAL_SECONDS={seconds}', ROOT / 'probes/transaction_watch.c')
        compile_elf(trial, '-fPIE', '-pie', '-I', ROOT / 'shim', *flags, ROOT / 'probes/draw_trial.c', '-ldl')
        audit(watch, allowed=('libc.so',))
        audit(trial)
        check_gate()
        check_observer()
        check_pixels()
        fixture = work / 'fixture'
        fixture.mkdir()
        artifacts = [watch, trial]
        if mode == 'm5t':
            from m5t_guard import check_guard
            from m5t_native import check_native
            from m5t_replay import check_replies
            from m5t_rotation import check_settings
            guard = work / 'guard.sh'
            shutil.copyfile(ROOT / 'tests/m5t_guard.sh', guard)
            check_guard(work, guard)
            check_settings()
            check_replies(work)
            artifacts.append(guard)
        elif mode == 'm5s':
            from m5s_native import check_native
            from m5s_replay import check_replies
            from m5s_resources import check_resources
            check_resources()
            check_replies(work)
        else:
            from m5r_native import check_native
        if mode == 'm5r':
            check_watch(watch, work, seconds)
        else:
            # Test loader/exit hangs using the same supervisor with a short
            # deadline. The actual watchdog wraps all native fixtures.
            short = work / 'short-watch'
            compile_elf(short, '-fPIE', '-pie', ROOT / 'probes/transaction_watch.c')
            check_watch(short, work)
        check_native(watch, trial, fixture)
        manifest = {path.name: digest(path) for path in artifacts}
        for path in artifacts:
            path.replace(output / path.name)
        (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        print(f'PASS {output.name} offline watchdog={seconds}s sha256:', manifest, flush=True)


def capture(phase, size):
    # Compositor latching is asynchronous. Retry a stale frame, but never
    # store the full screen, or screenshots containing other applications.
    deadline = time.monotonic() + 8
    for delay in (.08, .15, .35):
        time.sleep(delay)
        raw = subprocess.check_output(['adb', 'exec-out', 'screencap', '-p'],
                                      timeout=max(.01, deadline - time.monotonic()))
        try:
            evidence = verify_pixels(raw, size, phase)
        except ValueError as error:
            print('adb exec-out screencap -p exit=0', error, flush=True)
            if delay == .35 or time.monotonic() >= deadline:
                raise
            continue
        print('adb exec-out screencap -p exit=0', evidence, flush=True)
        return evidence


def exercise(sdk, variant, directory, out, mode, *, observe=observe):
    if mode == 'm5t':
        import m5t_rotation
        return m5t_rotation.exercise(sdk, variant, directory, out, capture, observe=observe)
    child = directory + '/trial'
    command = ['adb', 'shell', '-T', 'exec ' + directory + '/watch ' + child]
    if mode == 'm5s':
        import m5s_stress
        return m5s_stress.exercise(command, sdk, variant, child, out, capture, observe=observe)
    layer = None
    pixels = []

    def inspect(phase, pid, size):
        nonlocal layer
        if shell(f'readlink /proc/{pid}/exe') != child:
            raise ValueError('unexpected trial process')
        check_maps(pid, 'draw')
        pixels.append(capture(phase, size))
        layer = observe(pid, layer)

    try:
        size = exchange(command, sdk, variant, out, inspect)
    finally:
        observe()
    pixels.append(capture('removed', size))
    return dict(layer=layer, display=size, screenshots=pixels)


def artifacts(mode):
    output = ROOT / 'target' / mode
    manifest = json.loads((output / 'manifest.json').read_text())
    files = {'watch': output / 'watch', 'trial': output / 'trial'}
    if mode == 'm5t':
        files['guard.sh'] = output / 'guard.sh'
    for name, path in files.items():
        if digest(path) != manifest.get(name):
            raise ValueError(f'stale {mode} {name}; rerun the corresponding offline checks')
    return files, manifest


def run(sdk, serial, mode):
    identity = target(serial, sdk)
    files, manifest = artifacts(mode)
    candidate, variant, evidence = qualify(sdk, serial, identity)
    out = evidence_dir(f'{mode}-{sdk}-')
    print('Evidence:', out.relative_to(ROOT), flush=True)
    info = dict(mode=mode, identity=identity, variant=variant, sdk=sdk, native=manifest, draw=evidence)
    (out / 'run.json').write_text(json.dumps(info, indent=2) + '\n')
    if shell('dumpsys power | grep "^  mWakefulness="') != 'mWakefulness=Awake':
        raise ValueError('keep the display awake in portrait')
    observe()
    files['draw.so'] = candidate
    with staging(mode, files) as directory:
        for name, path in files.items():
            install(path, directory + '/' + name)
            if digest(path) != (evidence['sha256'] if name == 'draw.so' else manifest[name]):
                raise ValueError(f'{name} changed during staging')
        if target(serial, sdk) != identity:
            raise ValueError('target changed before draw trial')
        result = exercise(sdk, variant, directory, out, mode)
    if target(serial, sdk) != identity:
        raise ValueError('target changed during draw trial')
    (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    description = TRIALS[mode][2]
    print(f'PASS {mode.capitalize()} SDK {sdk} variant {variant}: visible pixels, {description}, '
          'no input or ART, drain and removal')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest='action', required=True)
    local = modes.add_parser('offline', help='build and test on the ARM64 SDK 36.0 host without ADB')
    device = modes.add_parser('run', help='run one isolated trial on an awake portrait target')
    for action in (local, device):
        trial = action.add_mutually_exclusive_group()
        trial.add_argument('--stress', dest='mode', action='store_const', const='m5s',
                           help='M5s: 20 cycles of 60 accepted frames')
        trial.add_argument('--rotation', dest='mode', action='store_const', const='m5t',
                           help='M5t: temporarily lock the display in landscape and back to portrait')
        action.set_defaults(mode='m5r')
    device.add_argument('--sdk', choices=('33', '34', '35', '36'), required=True)
    device.add_argument('--serial', required=True, help='exact ADB serial')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Python assertions are required')
    os.chdir(ROOT)
    try:
        if args.action == 'offline':
            offline(args.mode)
        else:
            if args.mode == 'm5t':
                # Give session abort, settings verification and staging cleanup
                # the same opportunity on termination as on Ctrl-C.
                for sig in (signal.SIGHUP, signal.SIGTERM):
                    signal.signal(sig, signal.default_int_handler)
            run(args.sdk, args.serial, args.mode)
    except (ValueError, FileNotFoundError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
