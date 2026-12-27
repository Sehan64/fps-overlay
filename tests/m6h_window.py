#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Build a local, isolated ARM64 Parcel replay per pinned window revision."""
import argparse
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import m6a_sources as sources
import android17_headers
import legacy_headers
from aosp_source import NATIVE_13, pinned, stage_native
from build_backends import (AIDL, ANDROID13, ANDROID14, ANDROID15, BIN, HEADERS, LIBS,
                            ROOT, compiler_flags, platform_flags)
from build_draw import link_inputs
from compat_manifest import describe

OUTPUT = ROOT / 'target/m6/parcel'
APP30 = 'd292eab147352ef9140eeedbcb09193e9e0270cc87aaa46a56cc915a47b5ba92'
# Local ARM64 fixture: Info/Handle sizes, Info within Handle (0 = direct),
# owner PID within Info, active Parcel length. These are not OEM ABI probes.
EXPECTED = {
    '30':   (288,   0,  0, 200, 240),
    '31':   (384, 400, 16, 260, 336),
    '32':   (392, 408, 16, 268, 368),
    '33':   (376, 392, 16, 244, 336),
    '34':   (376, 392, 16, 244, 360),
    '35':   (392, 408, 16, 252, 372),
    '36.0': (432, 448, 16, 292, 376),
    '36.1': (432, 448, 16, 292, 376),
    '37.0': (432, 448, 16, 292, 376),
    '37.2': (544, 560, 16, 304, 408),
}


def definition(text, prefix):
    matches = re.findall('^' + re.escape(prefix) + r'\(.*?^\}', text, re.M | re.S)
    if len(matches) != 1:
        raise ValueError(f'expected a single method: {prefix}')
    return matches[0]


def stage(key, pins, work, fetch):
    def source(name):
        return sources.read_source(*pins[name], fetch)

    sdk = int(key.split('.')[0])
    if sdk <= 32:
        args = legacy_headers.flags(key, work, fetch)
    elif sdk < 36:
        variant = {33: ANDROID13, 34: ANDROID14, 35: ANDROID15}[sdk]
        args = compiler_flags(variant, work=work, fetch=fetch)
    elif sdk == 36:
        args = platform_flags(BIN / 'aarch64-linux-android36-clang++', strict=True)
    else:
        args = android17_headers.flags(key, work, fetch)
    if 33 <= sdk <= 36:
        # Never use the Infinix-specific WindowInfo from the shared tree here.
        (work / 'gui').mkdir(exist_ok=True)
        (work / 'gui/WindowInfo.h').write_text(source('WindowInfo.h'))
        args[1:1] = [f'-isystem{work}', f'-isystem{HEADERS}/libs/gui/include/gui']
    if sdk == 34:
        # The shared headers no longer declare ADISPLAY_ID_NONE. Use the
        # pinned API 33 constants; assert the sentinel in the replay.
        older = work / 'display'
        stage_native(older, 13, NATIVE_13, 'm5m-headers', fetch)
        (work / 'gui/constants.h').write_bytes((older / 'libs/gui/include/gui/constants.h').read_bytes())
    if sdk in (34, 35):
        # The shared generated InputConfig renamed this unused bit (0x10).
        args.append('-DPREVENT_SPLITTING=DEPRECATED_PREVENT_SPLITTING')
    code = key.replace('.', '') if '.' in key else key + '0'
    args += ['-I', work, '-I', ROOT / 'shim', f'-DM6H_WINDOW={code}', '-O0']

    # Only compile pinned window methods. Reuse the local SDK 36 Parcel,
    # Region and Transform implementations; never link libgui or libinput.
    window = 'InputWindow' if sdk <= 31 else 'WindowInfo'
    impl = source(window + '.cpp')
    info = 'InputWindowInfo' if sdk <= 31 else 'WindowInfo'
    handle = 'InputWindowHandle' if sdk <= 31 else 'WindowInfoHandle'
    bodies = []
    if sdk == 30:
        path = 'libs/input/InputApplication.cpp'
        cache = ROOT / 'cache/m6h/30' / path
        if cache.resolve() != cache:
            raise ValueError(f'linked cache path: {cache}')
        app = pinned(cache, f'frameworks/native/+/{legacy_headers.NATIVE[key]}/{path}',
                     APP30, fetch).decode('utf-8')
        bodies += [definition(app, 'InputApplicationInfo InputApplicationInfo::read'),
                   definition(app, 'status_t InputApplicationInfo::write')]
    if sdk >= 37:
        bodies.append(impl[impl.index('constexpr size_t kMaxBytesName'):impl.index('std::ostream&')])
    if sdk >= 36:
        bodies += [definition(impl, 'status_t ' + verb + 'Transform') for verb in ('write', 'read')]
    if sdk >= 33:
        bodies.append(definition(impl, 'void WindowInfo::setInputConfig'))
    start = impl.index('status_t ' + info + '::write')
    last = definition(impl, 'void ' + handle + '::updateFrom')
    bodies.append(impl[start:impl.index(last)] + last)
    (work / 'codec.inc').write_text('\n'.join(bodies) + '\n')

    setter = definition(source('SurfaceComposerClient.cpp'),
                        'SurfaceComposerClient::Transaction& SurfaceComposerClient::Transaction::setInputWindowInfo')
    layer = source('LayerState.cpp')
    if sdk >= 36:
        setter += '\n' + definition(layer, 'void layer_state_t::updateInputWindowInfo')
    (work / 'setter.inc').write_text(setter + '\n')
    if sdk >= 31:
        app = {31: work / 'android/InputApplicationInfo.cpp',
               32: work / 'android/gui/InputApplicationInfo.cpp'}.get(sdk, AIDL / 'android/gui/InputApplicationInfo.cpp')
        args += ['-include', app]
    return args


def replay(key, pins, fetch):
    with TemporaryDirectory(dir=OUTPUT) as tmp:
        work = Path(tmp)
        args = stage(key, pins, work, fetch)
        trial = work / 'window'
        libs = ('ui', 'binder', 'utils', 'log', 'c++')
        subprocess.run([*args, ROOT / 'tests/m6h_window.cpp', '-nostdlib++',
                        '-Wl,--as-needed,-z,defs,-z,now',
                        *[LIBS / f'lib{lib}.so' for lib in libs], '-o', trial], check=True)
        _, needed, _ = describe(trial)
        if not {'libbinder.so', 'libui.so'} <= set(needed) <= {
                f'lib{lib}.so' for lib in (*libs, 'c', 'dl', 'm')}:
            raise ValueError(f'unexpected local dependencies: {needed}')
        measured = tuple(map(int, subprocess.check_output([trial], timeout=10).split()))
        if measured != EXPECTED[key]:
            raise ValueError(f'window {key} local layout mismatch: {measured} != {EXPECTED[key]}')
        size, handle, info_off, pid_off, active = measured
        print(f'PASS {key:4} info={size} handle={handle} offsets={info_off}/{pid_off} '
              f'local-active={active}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='fetch missing pinned AOSP inputs')
    options = parser.parse_args()
    for prop, expected in [('ro.build.version.sdk', '36'), ('ro.product.cpu.abi', 'arm64-v8a')]:
        if subprocess.check_output(['getprop', prop], text=True, timeout=5).strip() != expected:
            raise ValueError('local window replay requires an ARM64 SDK 36 host')
    OUTPUT.mkdir(parents=True, exist_ok=True)
    link_inputs(binder_ndk=False)
    for revision, inputs in sources.inventory().items():
        replay(revision, inputs, options.fetch)
