#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Run the two local Binder tests per SDK after scripts/build_listener.py --fixture."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from build_listener import BRIDGE, CONTROLS, FIXTURE, METHODS, OUTPUT, PROXY, SDKS, SONAME
from compat_manifest import check_arm64
from loader_bundle import ROOT, readelf, symbols


def read_regular(path):
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError(f'expected a regular, unlinked input: {path}')
    return path.read_bytes()


def snapshot(sdk, directory):
    # Inspect the exact bytes the test will load, even across a concurrent rebuild.
    # Only the fixture remains in the private directory when Cargo starts.
    for name in (SONAME, FIXTURE):
        fixture = name == FIXTURE
        source = OUTPUT / str(sdk) / name
        data = read_regular(source)
        check_arm64(data)
        manifest = json.loads(read_regular(source.with_suffix('.json')))
        if (manifest['sdk'] != sdk or manifest['abi'] != 1 or manifest['soname'] != name
                or manifest['fixture'] is not fixture or manifest['sha256'] != sha256(data).hexdigest()):
            raise ValueError(f'{source}: wrong SDK, listener role or digest')

        path = directory / name
        path.write_bytes(data)
        dynamic = readelf(path, '-d')
        note = readelf(path, '--hex-dump=.note.android.ident')
        if (re.findall(r'\(SONAME\).*?\[(.*?)\]', dynamic) != [name]
                or ('SYMBOLIC' in dynamic) != fixture or 'BIND_NOW' not in dynamic
                or not re.search(rf'\b6f696400\s+{sdk.to_bytes(4, "little").hex()}\b', note)):
            raise ValueError(f'{source}: wrong SONAME, local binding or API level')
        expected = {'fps_listener_v1'} | (CONTROLS if fixture else set())
        imports = set(symbols(path, True))
        composer = {s for s in imports if 'SurfaceComposerClient' in s}
        if (set(symbols(path, False)) != expected or not {PROXY, BRIDGE} <= imports
                or composer != (set() if fixture else METHODS)):
            raise ValueError(f'{source}: unexpected listener exports or service imports')
        if not fixture:
            path.unlink()


def run(sdk, directory, case):
    test = f'binder::surface_flinger::tests::{case}_fixture'
    command = ['cargo', 'test', '--offline', '--locked', '--no-default-features',
               '--target-dir', 'target/m6/terminal', '--target', 'aarch64-linux-android',
               test, '--', '--ignored', '--exact', '--nocapture']
    env = dict(os.environ, FPS_M6D_API=str(sdk), FPS_M6D_DIR=str(directory), CARGO_TERM_COLOR='never')
    env.pop('CARGO_TARGET_AARCH64_LINUX_ANDROID_RUNNER', None)
    child = subprocess.Popen(command, cwd=ROOT, env=env, start_new_session=True,
                             stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True)
    try:
        output, _ = child.communicate(timeout=120)
    except BaseException:
        # Cargo may still have a running test binary and a death-test child.
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        child.wait(timeout=5)
        raise
    finally:
        child.stdout.close()
    print(output, end='', flush=True)
    marker = f'M6d {case} fixture API {sdk}: PASS'
    results = [line for line in output.splitlines() if line.startswith('test result:')]
    if (child.returncode or len(results) != 1
            or not results[0].startswith('test result: ok. 1 passed; 0 failed;')
            or output.count(marker) != 1):
        raise ValueError(f'API {sdk} {test}: expected one passing test and {marker!r}')


def main():
    with TemporaryDirectory(dir=OUTPUT, prefix='offline-') as work:
        for sdk in SDKS:
            directory = Path(work) / str(sdk)
            directory.mkdir()
            snapshot(sdk, directory)
            # Separate processes give each test its own callback registry.
            for case in ('native', 'death'):
                run(sdk, directory, case)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        sys.exit(f'M6d: {error}')
