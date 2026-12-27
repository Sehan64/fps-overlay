#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Run the SDK 30–32 draw ABI locally with pinned factory and callback declarations."""
import argparse
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import m6g_release as replay
from compat_manifest import describe

ROOT = replay.ROOT
OUTPUT = ROOT / 'target/m6/legacy-draw'


def run(api, pins, fetch):
    with TemporaryDirectory(dir=OUTPUT) as temp:
        work = Path(temp)
        replay.declarations(work, api, pins, fetch)
        for name, filename, pattern in (
                ('create.inc', 'SurfaceComposerClient.h', r'^    sp<SurfaceControl> createSurface\([^;]+;'),
                ('factory.inc', 'SurfaceComposerClient.cpp',
                 r'^sp<SurfaceControl> SurfaceComposerClient::createSurface\(.*?^\}')):
            text = replay.sources.read_source(*pins[filename], fetch)
            block, = re.findall(pattern, text, re.MULTILINE | re.DOTALL)
            (work / name).write_text(block + '\n')

        # Stage unmodified draw code. Supply local platform services and inject
        # list snapshots via the observer's template parameter. No real dumpsys.
        (work / 'legacy_draw.cpp').write_bytes((ROOT / 'shim/legacy_draw.cpp').read_bytes())
        observer = (ROOT / 'shim/android13_observer.h').read_text()
        default = 'template<auto Capture = observation::capture>'
        if observer.count(default) != 1:
            raise ValueError('unexpected removal observer template')
        (work / 'android13_observer.h').write_text(observer.replace(default, 'template<auto Capture = ::snapshot>'))
        for name in ['android/hardware_buffer.h', 'gui/ISurfaceComposerClient.h',
                     'gui/SurfaceComposerClient.h', 'ui/DisplayState.h', 'ui/GraphicBuffer.h',
                     'legacy_transaction.h']:
            path = work / name
            path.parent.mkdir(exist_ok=True)
            path.touch()
        exe = work / 'draw'
        subprocess.run(['clang++', '-std=c++20', '-O2', '-Wall', '-Wextra', '-Werror',
                        f'-DFPS_LEGACY={api}', '-DFPS_DRAW_ONLY', '-I', work, '-I', ROOT / 'shim',
                        ROOT / 'tests/m6g_draw.cpp', '-o', exe], check=True)
        _, libs, _ = describe(exe)
        if set(libs) - {'libc++_shared.so', 'libc.so', 'libdl.so', 'libm.so'}:
            raise ValueError(f'unexpected platform dependency: {libs}')
        subprocess.run([exe], timeout=10, check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='fetch missing M6a source pins')
    args = parser.parse_args()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    inventory = replay.sources.inventory()
    for sdk in ('30', '31', '32'):
        run(sdk, inventory[sdk], args.fetch)
