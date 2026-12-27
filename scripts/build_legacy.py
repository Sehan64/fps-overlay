#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Build isolated SDK 30–32 transaction and draw trials outside the launcher."""
import argparse

from build_android17 import (BASE, CONST_GET, GET, TABLE, TX, build_family, check_gaps,
                             inspect_elf)
from legacy_headers import flags
from loader_bundle import exports
from compat_manifest import ANDROID13_GUI, CREATE_13, METADATA_TABLE_13

REVISIONS = {'30': 256, '31': 512, '32': 1024}
CLIENT = '_ZN7android21SurfaceComposerClient'
METHOD = '_ZN' + TX
SURFACE = 'ERKNS_2spINS_14SurfaceControlEEE'
APPLY = METHOD + '5applyEb'
FRAME = METHOD + '14setFrameNumber' + SURFACE + 'm'
PRIMARY = CLIENT + '27getPrimaryPhysicalDisplayIdEPNS_17PhysicalDisplayIdE'


def markers(sdk):
    expected = {TABLE, BASE, APPLY}
    if sdk != '30':
        expected.add(FRAME)
    if sdk == '32':
        expected.add(PRIMARY)
    keys = expected | {GET, CONST_GET, APPLY + 'b', FRAME, PRIMARY}
    return {key: 'found' if key in expected else 'absent' for key in sorted(keys)}

CREATE30 = CREATE_13.replace('RKNS_2spINS_7IBinderEEE', 'PNS_14SurfaceControlE')
TOKEN30 = CLIENT + '23getPhysicalDisplayTokenEm'
BUFFER30 = METHOD + '9setBuffer' + SURFACE + 'RKNS2_INS_13GraphicBufferEEE'
BUFFER31 = BUFFER30 + 'RKNS_17ReleaseCallbackIdENSt3__18functionIFvSD_RKNS2_INS_5FenceEEEjjEEE'
RECT = SURFACE + 'RKNS_4RectE'
SET_FRAME = METHOD + '8setFrame' + RECT


def gaps(sdk, kind):
    if kind == 'factory':
        return set()
    missing = {APPLY, ANDROID13_GUI['metadata'], METADATA_TABLE_13}
    if sdk == '30':
        return missing | {CREATE30, BUFFER30, SET_FRAME, TOKEN30}
    return missing | {CREATE_13, BUFFER31, FRAME} | ({PRIMARY} if sdk == '32' else set())


def libraries(sdk):
    release = {'30': '11', '31': '12', '32': '12l'}[sdk]
    return {'factory': 'factory.so', 'draw': f'libfps_android{release}_v4.so'}


def check_elf(path, sdk, kind):
    checksum, libs, imports = inspect_elf(path, libraries(sdk)[kind], kind)
    required = {'libgui.so', 'libbinder.so', 'libc++.so', 'libdl.so', 'libc.so'}
    if sdk != '30':  # writeStrongBinder uses a real sp<IBinder> starting on 31.
        required.add('libutils.so')
    strong = {name for name, _, weak in imports if not weak}
    forbidden = ['__ndk1', 'WindowInfo', 'InputFlinger', 'InputChannel', 'ABinderProcess_',
                 'AParcel', 'ProcessState', TX + 'C', TX + 'D', TX + '5getId', TABLE]
    missing = gaps(sdk, kind)
    methods = missing | {BASE, ANDROID13_GUI['clear'], '_ZN7android6ParcelC1Ev', '_ZN7android6ParcelD1Ev'}
    if kind == 'factory':
        forbidden += ['SurfaceControl', 'AHardwareBuffer', 'GraphicBuffer']
        if {n for n in strong if 'SurfaceComposerClient' in n} != {BASE, ANDROID13_GUI['clear']}:
            raise ValueError(f'{path.name}: unexpected factory call')
    else:
        required.update(('libutils.so', 'libnativewindow.so'))
        if sdk == '30':
            forbidden += ['AHardwareBuffer_getId', 'ReleaseCallbackId', 'setFrameNumber']
            methods.add(METHOD + '7setCrop' + RECT)
        else:
            methods.update(('AHardwareBuffer_getId', METHOD + '13setBufferCrop' + RECT,
                            METHOD + '11setPosition' + SURFACE + 'ff',
                            CLIENT + '23getPhysicalDisplayTokenENS_17PhysicalDisplayIdE'))
        if len([n for n in strong if TX + '9setBufferE' in n]) != 1:
            raise ValueError(f'{path.name}: unexpected setBuffer overloads')
    if not required <= set(libs) <= required | {'libm.so', 'liblog.so'}:
        raise ValueError(f'{path.name}: unexpected dependencies {libs}')
    # Optional libc shims from the platform headers must exist at the target API.
    libc = {n.split('@')[0] for n in exports('libc.so', int(sdk))}
    for name, _, weak in imports:
        if any(token in name for token in forbidden) or (weak and name not in libc):
            raise ValueError(f'{path.name}: unexpected import {name}')
    if methods - strong:
        raise ValueError(f'{path.name}: missing strong imports {methods - strong}')
    return check_gaps(path, sdk, int(sdk), missing, checksum, libs, imports)


def build(sdk, fetch=False):
    build_family(sdk, REVISIONS[sdk], flags, check_elf, libraries(sdk), markers(sdk),
                 fetch=fetch, legacy=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk', choices=REVISIONS, help='default: all three releases')
    parser.add_argument('--fetch', action='store_true', help='fetch missing pinned headers')
    args = parser.parse_args()
    for revision in [args.sdk] if args.sdk else REVISIONS:
        build(revision, args.fetch)
