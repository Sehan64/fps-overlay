#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Compare SDK 34/35 ARM64 graphics declarations without loading either libgui."""
import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from build_backends import ANDROID14, ANDROID15, BIN, LIBS, compiler_flags
from build_draw import link_inputs
from compat_manifest import SET_BUFFER_14, SET_BUFFER_15


def requirements(obj, flags, *, sdk33=False):
    preinclude = [] if sdk33 else ['-include', ROOT / 'shim/preinclude.h']
    subprocess.run([*flags, *preinclude, '-c',
                    ROOT / 'tests/m5l_graphics.cpp', '-o', obj], check=True)
    names = subprocess.check_output([BIN / 'llvm-nm', '-uj', obj], text=True).splitlines()
    methods = {s for s in names if '21SurfaceComposerClient' in s}
    if sdk33:
        assert '_ZN7android13LayerMetadataC1Ev' in names
    assert len(methods) == (15 if sdk33 else 16), methods
    return methods


def compare(work, flags):
    api34 = requirements(work / 'api34.o', flags)
    api35 = requirements(work / 'api35.o', compiler_flags(ANDROID15))
    older, newer = api34 - api35, api35 - api34
    assert older == {SET_BUFFER_14} and newer == {SET_BUFFER_15}, (older, newer)
    print('PASS API 34/35: 15 shared method names; setBuffer differs by dequeueTime', flush=True)


def parcel(work, flags):
    # Run only the generated codec and local Binder test on the Termux host.
    link_inputs()
    exe = work / 'parcel'
    subprocess.run([*flags, '-I', ROOT / 'shim', ROOT / 'tests/m5l_parcel.cpp',
                    work / 'android/gui/FrameTimelineInfo.cpp', '-nostdlib++',
                    '-Wl,--as-needed,-z,defs,-z,now',
                    *[LIBS / f'lib{name}.so' for name in ('binder_ndk', 'binder', 'utils', 'c++')],
                    '-o', exe], check=True)
    subprocess.run([exe], check=True, timeout=15)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='download missing pinned sources')
    parser.add_argument('--parcel', action='store_true', help='also run on the ARM64 Termux host')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Python assertions are required')
    (ROOT / 'target').mkdir(exist_ok=True)
    with TemporaryDirectory(dir=ROOT / 'target') as tmp:
        work = Path(tmp)
        flags = compiler_flags(ANDROID14, work=work, fetch=args.fetch)
        compare(work, flags)
        if args.parcel:
            parcel(work, flags)


if __name__ == '__main__':
    main()
