# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Stage Android 11, 12 and 12L graphics headers for isolated ARM64 builds."""
import os
from pathlib import Path
import re
import subprocess

from android17_headers import COUNTS as ANDROID17_COUNTS, FMTLIB
from aosp_source import ROOT, pinned
from build_backends import BIN, HEADERS, platform_flags

NATIVE = {
    '30': 'b8293fd0e0fdf278b0adc7315bf04fafd48b9ca7',
    '31': '3e846409f064570d19769748a3050882c29fa999',
    '32': '89c808424fbce9e40c0d4e0d1920b3c64a191b7f',
}
COUNTS = {'30': 20, '31': 33, '32': 39}
COMMON = ('libs/gui/include/gui/ISurfaceComposer.h', 'libs/gui/include/gui/SurfaceComposerClient.h',
          'libs/ui/include/ui/DisplayState.h')
INPUT = ('include/input/Input.h', 'include/input/InputTransport.h', 'include/input/InputWindow.h')
ANDROID12 = ('libs/gui/aidl/android/gui/IFpsListener.aidl', 'libs/gui/include/gui/FrameTimelineInfo.h',
             'libs/gui/include/gui/LayerState.h')
REUSED = {'30': COMMON + INPUT, '31': COMMON + ANDROID12 + INPUT,
          '32': COMMON + ANDROID12 + ('libs/gui/include/gui/WindowInfo.h',)}


def inventory(sdk):
    if sdk not in NATIVE:
        raise ValueError(f'unsupported legacy SDK: {sdk}')
    native = f'frameworks/native/+/{NATIVE[sdk]}'
    fixture = ROOT / 'tests/fixtures'
    pins = (fixture / 'm6a.sha256').read_text().splitlines()
    m6a = {name: digest for digest, name in (line.split() for line in pins)}
    inputs = {}
    for path in REUSED[sdk]:
        key = f'{sdk}/native/{path}'
        inputs[path] = (ROOT / 'cache/m6a' / key, f'{native}/{path}', m6a[key])
    # Only Android 12's InputTransport pulls in android-base/result.h and fmt.
    if sdk == '31':
        for line in (fixture / 'm6f.sha256').read_text().splitlines():
            digest, key = line.split()
            if key.startswith('fmtlib/'):
                path = key.removeprefix('fmtlib/')
                if not re.fullmatch(r'include/fmt/\w+\.h', path) or path in inputs:
                    raise ValueError(f'bad fmt pin: {line}')
                source = f'external/fmtlib/+/{FMTLIB}/{path}'
                inputs[path] = (ROOT / 'cache/m6f' / key, source, digest)
        if len(inputs) != len(REUSED[sdk]) + ANDROID17_COUNTS['fmtlib']:
            raise ValueError('unexpected fmt header inventory')
    counts = dict.fromkeys(COUNTS, 0)
    for line in (fixture / 'm6g.sha256').read_text().splitlines():
        digest, key = line.split()
        group, path = key.split('/', 1)
        if (group not in counts or not re.fullmatch(r'[a-f0-9]{64}', digest) or
                not re.fullmatch(r'(?:\w+/)+\w+\.(?:aidl|h)', path)):
            raise ValueError(f'bad pin: {line}')
        counts[group] += 1
        if group == sdk:
            if path in inputs:
                raise ValueError(f'duplicate pin: {line}')
            inputs[path] = (ROOT / 'cache/m6g' / key, f'{native}/{path}', digest)
    if counts != COUNTS:
        raise ValueError(f'unexpected legacy header inventory: {counts}')
    return inputs


def stage(sdk, work, fetch):
    aidl = []
    for name, (path, source, digest) in inventory(sdk).items():
        if path.resolve() != path:
            raise ValueError(f'linked cache path: {path}')
        data = pinned(path, source, digest, fetch)
        dest = work / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        if dest.suffix == '.aidl':
            aidl.append(dest)
    if aidl:
        gui = work / 'libs/gui'
        subprocess.run(['aidl', '--lang=cpp', f'--out={work}', f'--header_out={work}',
                        f'-I{gui}/aidl', f'-I{gui}', f'-I{work}/libs/input', *aidl], check=True)
    # Region.h includes "FatVector.h" directly. The shared version adds the
    # allocator rebind declaration required by current libc++ with identical storage.
    libraries = ('gui', 'ui', 'binder')
    return [work, work / 'include', *(work / 'libs' / lib / 'include' for lib in libraries),
            HEADERS / 'libs/ui/include/ui']


def flags(sdk: str, work: Path, fetch: bool = False):
    cxx = os.environ.get(f'NDK_CLANGXX{sdk}', BIN / f'aarch64-linux-android{sdk}-clang++')
    options = platform_flags(cxx, overlays=stage(sdk, work, fetch), strict=True)
    options.extend(['-I', ROOT / 'shim', '-DFPS_DRAW_ONLY', f'-DFPS_LEGACY={sdk}'])
    return options
