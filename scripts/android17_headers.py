# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Stage pinned Android 17 draw headers and generate the matching timeline codec."""
import os
from pathlib import Path
import re
import subprocess

from aosp_source import ROOT, pinned
from build_backends import BIN, HEADERS, platform_flags

NATIVE = {
    '37.0': 'ae266dcb706d083868578cfedce381ef44488a07',
    '37.2': '593e3052380a5890d9c5fcefcda1e7275f6a2c01',
}
# android-base/result.h includes fmt. Both tags have identical include/fmt trees.
FMTLIB = 'e3bef0ad2e9d4ea38ba3b4b2b59e0514f7025fed'
COUNTS = {'37.0': 42, '37.2': 37, 'fmtlib': 8}
COMPOSER = 'libs/gui/aidl/android/gui/ISurfaceComposer.aidl'
REUSED = (COMPOSER, 'libs/gui/aidl/android/gui/FrameTimelineInfo.aidl',
          'libs/gui/include/gui/SurfaceComposerClient.h', 'libs/gui/include/gui/TransactionState.h',
          'libs/gui/include/gui/WindowInfo.h', 'libs/ui/include/ui/DisplayState.h')


def codec(work: Path):
    return work / 'android/gui/FrameTimelineInfo.cpp'


def inventory(revision):
    if revision not in NATIVE:
        raise ValueError(f'unsupported Android 17 revision: {revision}')
    native = f'frameworks/native/+/{NATIVE[revision]}'
    fixture = ROOT / 'tests/fixtures'
    pins = (fixture / 'm6a.sha256').read_text().splitlines()
    m6a = {name: digest for digest, name in (line.split() for line in pins)}
    inputs = {}
    for path in REUSED:
        key = f'{revision}/native/{path}'
        inputs[path] = (ROOT / 'cache/m6a' / key, f'{native}/{path}', m6a[key])
    # An omitted pin could silently select an older header from the shared tree.
    counts = dict.fromkeys(COUNTS, 0)
    for line in (fixture / 'm6f.sha256').read_text().splitlines():
        digest, key = line.split()
        group, path = key.split('/', 1)
        if (group not in counts or not re.fullmatch(r'[a-f0-9]{64}', digest) or
                not re.fullmatch(r'(?:\w+/)+\w+\.(?:aidl|h)', path)):
            raise ValueError(f'bad pin: {line}')
        counts[group] += 1
        if group not in (revision, 'fmtlib'):
            continue
        if path in inputs:
            raise ValueError(f'duplicate pin: {line}')
        source = f'external/fmtlib/+/{FMTLIB}' if group == 'fmtlib' else native
        inputs[path] = (ROOT / 'cache/m6f' / key, f'{source}/{path}', digest)
    if counts != COUNTS:
        raise ValueError(f'unexpected Android 17 header inventory: {counts}')
    return inputs


def stage(revision, work, fetch):
    aidl = []
    for name, (path, source, digest) in inventory(revision).items():
        if path.resolve() != path:
            raise ValueError(f'linked cache path: {path}')
        data = pinned(path, source, digest, fetch)
        if name == COMPOSER:
            # Only the nested enums are needed by the display event and mode declarations.
            # No Binder methods or service implementation are compiled into the backend.
            enums = re.findall(rb'enum (?:EventRegistration|ModeSpecsUpdateResult)\s*\{[^}]+\}', data)
            if len(enums) != (2 if revision == '37.2' else 1):
                raise ValueError(f'unexpected ISurfaceComposer enums for {revision}')
            data = b'package android.gui;\ninterface ISurfaceComposer {\n' + b'\n'.join(enums) + b'\n}\n'
        dest = work / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        if dest.suffix == '.aidl':
            aidl.append(dest)
    gui = work / 'libs/gui'
    subprocess.run(['aidl', '--lang=cpp', f'--out={work}', f'--header_out={work}',
                    f'-I{gui}/aidl', f'-I{gui}', f'-I{work}/libs/input',
                    f'-I{HEADERS}/libs/gui/aidl', *aidl], check=True)
    libraries = ('gui', 'ui', 'binder', 'nativewindow')
    return [work, work / 'include', *(work / 'libs' / lib / 'include' for lib in libraries)]


def flags(revision: str, work: Path, fetch: bool = False):
    cxx = os.environ.get('NDK_CLANGXX37', BIN / 'aarch64-linux-android37-clang++')
    options = platform_flags(cxx, overlays=stage(revision, work, fetch), strict=True)
    options.extend(['-include', ROOT / 'shim/preinclude.h', '-I', ROOT / 'shim',
                    '-DFPS_ANDROID17', '-DFPS_DRAW_ONLY'])
    if revision == '37.2':
        options.extend(['-DFPS_ANDROID17_QPR2', '-include', 'android/os/FocusDirection.h'])
    return options
