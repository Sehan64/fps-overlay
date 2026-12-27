# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Rebuild M6k in an empty directory without overwriting qualification inputs."""
from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess
import sys

import android17_headers
import legacy_headers
from aosp_source import ROOT, pinned, NATIVE_13, NATIVE_14

# M6k's Rust panic locations and IInputFlinger __FILE__ literal contain this
# path. Map only the release build, without requiring a checkout at this path.
SOURCE_PREFIX = '/data/data/com.termux/files/home/fps-overlay'


def headers():
    inputs = {}
    for family in (legacy_headers, android17_headers):
        for sdk in family.NATIVE:
            for path, source, digest in family.inventory(sdk).values():
                inputs[path] = (source, digest)
    for version, revision, cache in [(13, NATIVE_13, 'm5m-headers'), (14, NATIVE_14, 'm5l-native')]:
        for line in (ROOT / f'tests/fixtures/android{version}.sha256').read_text().splitlines():
            digest, name = line.split()
            inputs[ROOT / 'cache' / cache / name] = (f'frameworks/native/+/{revision}/{name}', digest)
    return inputs


def rebuild(work, fetch=False):
    # Cargo validates every vendored file, including non-code assets.
    for name in ['.cargo', 'vendor', 'src', 'resolver', 'third_party', 'shim', 'tests', 'scripts']:
        shutil.copytree(ROOT / name, work / name, ignore=shutil.ignore_patterns('__pycache__'))
    for source in (ROOT / 'probes').rglob('*'):
        if source.suffix in ('.h', '.c', '.cpp'):
            dest = work / source.relative_to(ROOT)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, dest)
    for name in ['Cargo.toml', 'Cargo.lock', 'build.rs']:
        shutil.copyfile(ROOT / name, work / name)
    libs = Path('build/full-lib')
    (work / libs).mkdir(parents=True)
    shutil.copyfile(ROOT / libs / 'SHA256SUMS', work / libs / 'SHA256SUMS')
    for line in (ROOT / libs / 'SHA256SUMS').read_text().splitlines():
        digest, name = line.split()
        path = libs / name
        data = (ROOT / path).read_bytes()
        if sha256(data).hexdigest() != digest:
            raise ValueError(f'wrong Android 16 link fixture: {path}')
        (work / path).write_bytes(data)
    inputs = headers()
    for path, (source, digest) in inputs.items():
        if path.resolve() != path:
            raise ValueError(f'linked cache path: {path}')
        dest = work / path.relative_to(ROOT)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(pinned(path, source, digest, fetch))
    print(f'Checked link fixtures and {len(inputs)} cached headers; rebuilding in isolation', flush=True)
    env = dict(os.environ, FPS_RELEASE_SOURCE_PREFIX=SOURCE_PREFIX,
               CARGO_ENCODED_RUSTFLAGS=f'--remap-path-prefix={work}={SOURCE_PREFIX}')
    for command in [('m6j_modules.py', '--rebuild'), ('m6j_package.py',)]:
        subprocess.run([sys.executable, '-B', '-S', 'scripts/' + command[0], *command[1:]],
                       cwd=work, check=True, env=env)
    return work / 'target/m6'
