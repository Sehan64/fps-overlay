#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Compare the exact M5a and M5g artifacts on a pinned adb target."""
import argparse
from functools import partial
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
from tempfile import TemporaryDirectory

from device_profile import INFINIX, OPPO
from m5c_device import adb, install, shell, staging
from m5d_device import (BACKENDS, LAUNCHER, OUTPUT, ROOT, VARIANTS, cleanup, failures,
                        pack, visual)
from compat_manifest import describe
from loader_bundle import check_segments

BASELINE = ROOT / 'target/m5a-v4'
PIXEL_REFERENCE = ROOT / 'target/m5c-v4'
M5A = '9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d'
M5C = 'fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97'
M5G = '155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0'
# Inspect the two eligible SDK 36.0 backends separately from the launcher.
ARTIFACTS = {'baseline': BASELINE, 'package': OUTPUT, 'full': BACKENDS / VARIANTS[1],
             'draw': BACKENDS / VARIANTS[2]}


def check_artifacts():
    for path, expected in ((BASELINE, M5A), (PIXEL_REFERENCE, M5C), (OUTPUT, M5G)):
        digest = sha256(path.read_bytes()).hexdigest()
        print(path.relative_to(ROOT), 'sha256=' + digest, flush=True)
        if digest != expected:
            raise ValueError(f'Expected {expected} for {path}')
        check_segments(path)
    payloads = {i: (BACKENDS / name).read_bytes() for i, name in VARIANTS.items()}
    assert pack(LAUNCHER.read_bytes(), payloads, abi=4) == OUTPUT.read_bytes(), 'stale component files'


def build_probes(work, artifacts=ARTIFACTS):
    for label, path in artifacts.items():
        cmd = ['./scripts/build_compat_probe.sh', str(path.relative_to(ROOT)),
               str((work / label).relative_to(ROOT))]
        print('$', shlex.join(cmd), flush=True)
        result = subprocess.run(cmd, cwd=ROOT)
        print(f'exit={result.returncode}', flush=True)
        result.check_returncode()


def check_fps_methods(report, *, require_all_methods=True):
    # Mirror binder::validated_codes. Missing optional focus methods can
    # fall back to dumpsys, but an incomplete archive scan cannot.
    allowed = (0,) if require_all_methods else (0, 5, 6)
    assert report['resolver_rc'] in allowed, report['resolver_rc']
    methods = report['methods']
    required = [methods[k] for k in ('win_register_fps', 'win_unregister_fps', 'cb_fps_reported')]
    assert all(type(code) is int and 1 <= code <= 0xffffff for code in required), methods
    assert required[0] != required[1], methods


def check_manifest(report, path, fingerprint, page, sdk, *, uid=2000):
    """Verify report identity independently of which imports the device provides."""
    digest, libs, imports = describe(path)
    assert report['schema'] == 2 and report['artifact_sha256'] == digest
    assert report['fingerprint'] == fingerprint and report['page_size'] == page
    assert report['sdk'] == sdk and report['abi'] == 'arm64-v8a' and report['uid'] == uid
    entries = report['imports']
    assert sorted((e['name'], e['version'] or '', e['weak']) for e in entries) == imports
    assert set(report['libraries']) == set(libs)


def check_providers(report, path, *, expected_absent=()):
    entries = report['imports']
    for name, lib in report['libraries'].items():
        assert lib['status'] == 'ok' and lib['build_id'], (name, lib)
    unresolved = [e for e in entries if not e['weak'] and e['status'] not in ('found', 'multiple')]
    assert sorted((e['name'], e['status']) for e in unresolved) == [
        (name, 'absent') for name in sorted(expected_absent)], unresolved
    note = f', {len(unresolved)} expected absent' if unresolved else ''
    print(f"PASS passive {path.name}: {len(entries)} imports, {len(report['libraries'])} libraries{note}", flush=True)


def check_report(report, path, fingerprint, page, *, require_all_methods=True):
    check_manifest(report, path, fingerprint, page, '36')
    check_fps_methods(report, require_all_methods=require_all_methods)
    check_providers(report, path)


def inspect(work, directory, profile, page, prefix):
    builds = {}
    methods = None
    for label, path in ARTIFACTS.items():
        program = directory + '/compat'
        install(work / label, program)
        raw = shell(program + ' --json')
        report_path = ROOT / 'cache' / f'{prefix}-{label}.json'
        report_path.write_text(raw + '\n')
        print('report:', report_path.relative_to(ROOT), flush=True)
        report = json.loads(raw)
        check_report(report, path, profile.fingerprint, page)
        if methods is None:
            methods = report['methods']
        assert methods == report['methods']
        for name, lib in report['libraries'].items():
            assert builds.setdefault(name, lib['build_id']) == lib['build_id'], name
    print('Resolved methods:', methods, flush=True)


def verify_baseline(log, profile):
    # Before M5c, task IDs used Rust's Option formatter on unregister and
    # sample lines; registration logs had no generation counter.
    assert 'shimVersion=4' in log and 'binderPoolStarts=1' in log
    assert f'display={profile.width}x{profile.height} orientation=0' in log
    assert profile.attachment in log and ' input=true' in log
    assert 'live unavailable:' not in log and not re.search(r'^(WARN|FAIL) ', log, re.M)
    assert 'exiting cleanly' in log and int(re.search(r'loop done presented=(\d+)', log)[1]) >= 2
    tasks = re.findall(r'^FPS callback registered task=(\d+)$', log, re.M)
    assert tasks and tasks == re.findall(r'^FPS callback unregistered task=Some\((\d+)\)$', log, re.M)
    assert log.count('stack listener registered') == log.count('stack listener unregistered') == 1
    assert re.search(r'live fps task=Some\((\d+)\) fps=', log)[1] in tasks
    return tasks


def replay_baseline(path, profile, prefix):
    """Accept a completed device measurement only after checking current reports."""
    from m5g_device import analyze

    raw = path.read_text()
    print('Rechecking original baseline:', path, 'sha256=' + sha256(raw.encode()).hexdigest(), flush=True)
    assert raw.startswith('ANDROID_SERIAL=' + shlex.quote(os.environ['ANDROID_SERIAL']) + '\n')
    assert raw.endswith(f'PASS {profile.name} baseline\n'), 'need a successful standalone baseline run'
    before, body = raw.split('M5a original v4 baseline\n', 1)
    for label in ARTIFACTS:
        actual = (ROOT / 'cache' / f'{prefix}-{label}.json').read_text()
        assert actual in before, f'{label}: passive report changed, repeat the baseline'
    staged = re.search(rf'^{M5A}  (/data/local/tmp/m5h\.[a-zA-Z0-9]{{8}})/fps-overlay\nexit=0$', body, re.M)
    assert staged, 'missing remote baseline hash'
    ticks = int(shell('getconf CLK_TCK'))
    assert f"$ adb shell 'getconf CLK_TCK'\n{ticks}\nexit=0\n" in body
    log = body.split(f'$ adb shell sh {staged[1]}/measure.sh soak\n', 1)[1]
    log, end, _ = log.partition('\nexit=0\n')
    assert end and log.endswith('stopped 1 exit=0'), 'incomplete baseline'
    analyze(log, 'soak', ticks, partial(verify_baseline, profile=profile))


def compare(directory, profile, prefix, mode, baseline_log=None):
    from m5g_device import measure, verify_live

    program = directory + '/fps-overlay'
    baseline = partial(verify_baseline, profile=profile)
    release = partial(verify_live, profile=profile)
    if baseline_log is not None:
        replay_baseline(baseline_log, profile, prefix)
    else:
        print('M5a original v4 baseline', flush=True)
        install(BASELINE, program)
        measure(directory, 'smoke' if mode == 'smoke' else 'soak', baseline)
        cleanup()
    if mode == 'baseline':
        return
    print('M5g packaged release', flush=True)
    install(OUTPUT, program)
    passive = shell(program + ' --compat')
    assert 'qualified=true' in passive and 'binderPoolStarts=0' in passive
    assert profile.fingerprint in passive and 'package=1 abi=4 full=true draw=true' in passive
    if mode == 'smoke':
        measure(directory, 'smoke', release)
        return
    measure(directory, 'cold', release)
    cleanup()
    measure(directory, 'soak', release)
    cleanup()
    regression(directory, profile, prefix)


def regression(directory, profile, prefix):
    """Run the interactive and recovery checks after both measured runs."""
    from m5e_device import stress
    import m5f_device
    from m5g_device import ota, switches, visuals

    program = directory + '/fps-overlay'
    ctl = 'sh ' + directory + '/fps_overlay.sh'
    visuals(directory, profile, prefix)
    switches(directory, profile)
    # M5a still replaces --text with live values in a one-frame stress run.
    # M5c is the pre-packaging reference with deterministic --text rendering.
    visual(directory, ctl, program, profile, PIXEL_REFERENCE, prefix)
    for backend in ('full', 'draw'):
        stress(program, backend, prefix)
        cleanup()
    for test in ('routing', 'downgrade'):
        m5f_device.run(test, profile)
    # Only after testing both original binaries, use test-only packages.
    ota(directory, profile)
    # The timeout test checks that an aborted trial never creates a state
    # file. The successful rotation test already saved one in this directory.
    shell('rm -f ' + directory + '/state')
    with TemporaryDirectory(dir=ROOT / 'target') as tmp:
        failures(Path(tmp), directory, ctl, program)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('prepare', 'inspect', 'smoke', 'baseline', 'qualify'))
    parser.add_argument('--serial', help='exact adb serial; required for all device operations')
    parser.add_argument('--baseline-log', type=Path, help='qualify: recheck a successful baseline log for this target')
    parser.add_argument('--reference', action='store_true', help='use the Infinix reference instead of OPPO')
    args = parser.parse_args()
    if args.baseline_log is not None and args.mode != 'qualify':
        parser.error('--baseline-log requires qualify')
    if not __debug__:
        parser.error('Run without Python optimization; assertions are required')
    profile = INFINIX if args.reference else OPPO
    if args.mode != 'prepare':
        if not args.serial:
            parser.error('--serial is required for device operations')
        # All adb calls, including nested subprocesses and screenshots, inherit this target.
        os.environ['ANDROID_SERIAL'] = args.serial
        print('ANDROID_SERIAL=' + shlex.quote(args.serial), flush=True)
        assert adb('get-serialno') == args.serial
        page = profile.preflight()
    check_artifacts()
    with TemporaryDirectory(dir=ROOT / 'target') as tmp:
        work = Path(tmp)
        build_probes(work)
        if args.mode == 'prepare':
            print('PASS pinned M5a and M5g artifacts, package components and passive probe builds')
            return
        prefix = 'm5h-' + profile.name
        (ROOT / 'cache').mkdir(exist_ok=True)
        cleanup()
        files = ('fps-overlay', 'compat', 'measure.sh', 'session.log', 'fps_overlay.sh',
                 'fps_overlay.log', 'state')
        with staging('m5h', files, after=cleanup) as directory:
            inspect(work, directory, profile, page, prefix)
            if args.mode != 'inspect':
                compare(directory, profile, prefix, args.mode, args.baseline_log)
        assert profile.preflight() == page
    print(f'PASS {profile.name} {args.mode}', flush=True)


if __name__ == '__main__':
    main()
