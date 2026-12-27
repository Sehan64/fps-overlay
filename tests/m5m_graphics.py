#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Compare Android 13 and 14 ARM64 graphics interfaces without loading libgui."""
import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from m5l_graphics import requirements
from build_backends import ANDROID13, ANDROID14, LIBS, ROOT, compiler_flags
from build_draw import link_inputs
from compat_manifest import ANDROID13_GUI, CREATE_13, SET_BUFFER_13, SET_BUFFER_14, describe


def android13(work, fetch):
    return compiler_flags(ANDROID13, work=work, fetch=fetch)


def compare(work, flags, fetch):
    api33 = requirements(work / 'api33.o', flags, sdk33=True)
    api34 = requirements(work / 'api34.o', compiler_flags(ANDROID14, work=work / 'sdk34', fetch=fetch))
    assert api33 - api34 == {CREATE_13, SET_BUFFER_13}, api33 - api34
    assert {ANDROID13_GUI['factory'], ANDROID13_GUI['clear']} <= api33
    assert api34 - api33 == {
        '_ZN7android21SurfaceComposerClient11Transaction5getIdEv', SET_BUFFER_14,
        '_ZN7android21SurfaceComposerClient13createSurfaceERKNS_7String8Ejjii'
        'RKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj',
    }, api34 - api33
    print('PASS API 33/34: 13 shared methods; createSurface and setBuffer differ; no SDK 33 getId', flush=True)


def parcel(work, flags, fixture='m5m_parcel'):
    # Use the host's libbinder for local parcels only. This test never runs
    # the private SDK 33 compositor interface on a newer Android runtime.
    def prop(key):
        return subprocess.check_output(['getprop', key], text=True, timeout=5).strip()

    if prop('ro.build.version.sdk') != '36' or prop('ro.product.cpu.abi') != 'arm64-v8a':
        raise ValueError('--parcel requires an ARM64 SDK 36 host')
    link_inputs(binder_ndk=False)
    exe = work / fixture
    subprocess.run([*flags, '-I', ROOT / 'shim', ROOT / 'tests' / (fixture + '.cpp'),
                    work / 'libs/gui/FrameTimelineInfo.cpp', '-nostdlib++',
                    '-Wl,--as-needed,-z,defs,-z,now',
                    *[LIBS / f'lib{name}.so' for name in ('binder', 'utils', 'log', 'c++')],
                    '-o', exe], check=True)
    _, libs, imports = describe(exe)
    assert 'libbinder.so' in libs and not {'libgui.so', 'libbinder_ndk.so'}.intersection(libs)
    assert not any('AParcel_viewPlatformParcel' in name for name, _, _ in imports)
    subprocess.run([exe], check=True, timeout=15)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='download missing pinned sources')
    parser.add_argument('--parcel', action='store_true', help='also test local Binder on ARM64 SDK 36')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Python assertions are required')
    (ROOT / 'target').mkdir(exist_ok=True)
    with TemporaryDirectory(dir=ROOT / 'target') as tmp:
        work = Path(tmp)
        flags = android13(work, args.fetch)
        compare(work, flags, args.fetch)
        if args.parcel:
            parcel(work, flags)


if __name__ == '__main__':
    main()
