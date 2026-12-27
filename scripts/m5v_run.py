#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Verify or run one prepared fps-overlay Android qualification kit."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys

SDKS = ('33', '34', '35')
SCRIPTS = ('build_backends', 'build_draw', 'build_transaction', 'compat_manifest', 'loader_bundle')
TESTS = ('device_profile', 'm5c_device', 'm5d_device', 'm5h_device', 'm5j_device', 'm5k_checks',
         'm5q_device', 'm5q_reports', 'm5r_device', 'm5r_gate', 'm5r_observe', 'm5r_pixels',
         'm5r_session', 'm5s_stress', 'm5s_resources', 'm5t_rotation', 'm5u_artifacts',
         'm5u_device', 'm5u_reports', 'm5v_host')


def setup(root):
    if os.name != 'posix' or sys.version_info < (3, 10) or not __debug__:
        raise ValueError('use POSIX Python 3.10+ with assertions enabled (no -O)')
    sys.dont_write_bytecode = True
    for key in ('FPS_TEST_M5G_ARCHIVE', 'FPS_M5U_IDENTITY', 'FPS_M5U_EVIDENCE',
                'PYTHONOPTIMIZE', 'PYTHONPATH', 'PYTHONSAFEPATH'):
        os.environ.pop(key, None)
    sys.path[:0] = [str(root / 'tests'), str(root / 'scripts')]


def modules(sdk):
    tests = TESTS + (('m5n_device', 'm5n_trace') if sdk == '33' else ())
    return {*(f'tests/{name}.py' for name in tests), *(f'scripts/{name}.py' for name in SCRIPTS)}


def read(root, name):
    path = root / name
    if path.resolve() != path or not path.is_file():
        raise ValueError(f'missing or linked input: {name}')
    return path.read_bytes()


def encode(record):
    return (json.dumps(record, indent=2, sort_keys=True) + '\n').encode()


def prepared(root, sdk):
    """Snapshot only M5u's named inputs; never follow a path supplied by a receipt."""
    from m5u_artifacts import paths

    groups = paths(sdk)
    receipt = f'target/m5u/{sdk}.json'
    source = json.loads(read(root, receipt))
    stages = source['stages']
    if (source['action'] != 'prepare' or source['sdk'] != sdk or source['status'] != 'passed'
            or set(stages) != set(groups)):
        raise ValueError(f'expected a complete passing M5u preparation for SDK {sdk}')
    # Reconstruct the receipt. Exclude original commands, host paths and evidence.
    clean = dict(action='prepare', sdk=sdk, status='passed', stages={})
    files = {}
    for group, artifacts in groups.items():
        stage = stages[group]
        if stage['status'] != 'passed' or type(stage['exit']) is not int or stage['exit'] != 0:
            raise ValueError(f'{group} not prepared')
        hashes = {}
        for path in artifacts:
            name = path.relative_to(root).as_posix()
            files[name] = read(root, name)
            hashes[name] = sha256(files[name]).hexdigest()
        if hashes != stage['hashes']:
            raise ValueError(f'{group} artifacts changed; prepare again')
        clean['stages'][group] = dict(status='passed', exit=0, hashes=hashes)
    files[receipt] = encode(clean)
    return files


def verify(root):
    manifest = json.loads(read(root, 'manifest.json'))
    sdk, hashes = manifest['sdk'], manifest['files']
    if (set(manifest) != {'format', 'sdk', 'files'} or manifest['format'] != 1
            or sdk not in SDKS or not isinstance(hashes, dict)):
        raise ValueError('unsupported kit format or SDK')
    # Check all packaged code before importing it. Only evidence and the M5u
    # workflow lock may be added between runs in the same extraction.
    expected = modules(sdk) | {'run.py', 'KIT.md'}
    for name in expected:
        if sha256(read(root, name)).hexdigest() != hashes.get(name):
            raise ValueError(f'checksum mismatch: {name}')
    for directory, dirs, files in os.walk(root):
        folder = Path(directory)
        for name in dirs + files:
            if (folder / name).is_symlink():
                raise ValueError(f'unexpected link: {folder / name}')
        if folder == root and 'cache' in dirs:
            dirs.remove('cache')
        for name in files:
            relative = (folder / name).relative_to(root).as_posix()
            if relative in expected or relative in ('manifest.json', 'target/m5u/lock', 'scripts/device_run.sh'):
                continue
            if not relative.startswith('target/') or relative not in hashes:
                raise ValueError(f'unexpected kit file: {relative}')
    payload = prepared(root, sdk)
    receipt = f'target/m5u/{sdk}.json'
    if hashes.keys() != expected | payload.keys() or read(root, receipt) != payload[receipt]:
        raise ValueError('kit inventory or preparation receipt does not match SDK ' + sdk)
    for name, data in payload.items():
        if sha256(data).hexdigest() != hashes[name]:
            raise ValueError(f'checksum mismatch: {name}')
    print(f'M5v SDK {sdk}: verified {len(hashes)} files', flush=True)
    return sdk


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    commands.add_parser('check', help='check host and files without contacting any device')
    live = commands.add_parser('run', help='check first, then run M5u on one matching target')
    live.add_argument('--serial', required=True, help='exact ADB serial')
    live.add_argument('--kind', required=True, choices=('physical', 'emulator'))
    args = parser.parse_args()
    if args.action == 'run' and not args.serial.strip():
        parser.error('an explicit ADB serial is required')
    root = Path(__file__).resolve().parent
    os.chdir(root)
    setup(root)
    sdk = verify(root)
    from m5v_host import check_host
    check_host(sdk)
    print(f'M5v SDK {sdk}: host checks passed', flush=True)
    if args.action == 'run':
        # Preserve M5u's lock, signal handling, exit codes and evidence paths.
        os.execv(sys.executable, [sys.executable, '-B', 'tests/m5u_device.py', 'run', '--sdk', sdk,
                                  '--serial', args.serial, '--kind', args.kind])


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, AssertionError, KeyError, TypeError, ImportError,
            subprocess.SubprocessError) as error:
        sys.exit('M5v: ' + (str(error) or type(error).__name__))
