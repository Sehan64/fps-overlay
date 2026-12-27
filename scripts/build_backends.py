#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Build Android 16 release variants; isolated adapters reuse the tools separately."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from compat_manifest import ANDROID13_GUI, CREATE_13, METADATA_TABLE_13, SET_BUFFER_13, SET_BUFFER_14
from loader_bundle import BIN, NDK, ROOT, STUBS, audit_launcher, check_segments, pack, readelf, symbols

RELEASE = Path('aarch64-linux-android/release/fps-overlay')
# Historical M5 test modules import these paths to reconstruct the pinned package.
LAUNCHER = ROOT / 'target/launcher' / RELEASE
OUTPUT = ROOT / 'target' / RELEASE
BACKENDS = ROOT / 'target/backends'
LIBS = ROOT / 'build/full-lib'
PLATFORM = ['gui', 'binder', 'utils', 'ui', 'nativewindow', 'c++', 'log']
VARIANTS = {1: 'libfps_full_v4.so', 2: 'libfps_draw_v4.so', 4: 'libfps_qpr2_v4.so'}
# Never add the offline adapters to the set packed by main().
ANDROID15 = 8
ANDROID14 = 16
ANDROID13 = 32
SONAMES = {**VARIANTS, ANDROID15: 'libfps_android15_v4.so', ANDROID14: 'libfps_android14_v4.so',
           ANDROID13: 'libfps_android13_v4.so'}
SDK33_MISSING = {CREATE_13, SET_BUFFER_13, ANDROID13_GUI['metadata'], METADATA_TABLE_13}
FIXTURE_GAPS = {ANDROID13: SDK33_MISSING, ANDROID14: {SET_BUFFER_14}}
QPR2 = ROOT / 'third_party/aosp-16-qpr2'
AIDL = ROOT / 'third_party/aidl-gen'
HEADERS = ROOT / 'third_party/aosp-headers'


def platform_flags(cxx, *, overlays=(), strict=False):
    """Platform libc++ and shared headers for both backend and ABI-only builds."""
    includes = [*overlays, ROOT / 'third_party/libcxx-aosp/ndk-override',
                NDK / 'sysroot/usr/include/c++/v1', AIDL / 'flags', AIDL / 'ndk', AIDL]
    includes.extend(HEADERS / name for name in (
        'libs/gui/include', 'libs/ui/include', 'libs/binder/include', 'include',
        'libs/ftl/include', 'libutils/include', 'libcutils/include', 'libs/math/include',
        'liblog/include', 'libs/binder/ndk/include_cpp', 'libs/nativewindow/include',
        'libs/nativebase/include', 'hidl-gen', 'base/include', '.'))
    flags = [cxx, '-std=c++20', '-fno-rtti', '-fPIC', '-Wno-invalid-specialization', '-O2', '-nostdinc++']
    if prefix := os.environ.get('FPS_RELEASE_SOURCE_PREFIX'):
        # Match the __FILE__ string in the M6k IInputFlinger object.
        flags.append(f'-ffile-prefix-map={ROOT}={prefix}')
    if strict:
        flags.extend(['-Wall', '-Wextra', '-Werror', *[f'-isystem{p}' for p in includes]])
    else:
        flags.extend(['-w', *[f'-I{p}' for p in includes]])
    return flags


def compiler_flags(variant, *, work=None, fetch=False):
    if variant in (ANDROID13, ANDROID14):
        from aosp_source import android13_overlays, android14_overlays

        if work is None:
            raise ValueError('Android 13/14 headers need a temporary build directory')
        sdk, overlays = (33, android13_overlays) if variant == ANDROID13 else (34, android14_overlays)
        cxx = os.environ.get(f'NDK_CLANGXX{sdk}', BIN / f'aarch64-linux-android{sdk}-clang++')
        flags = platform_flags(cxx, overlays=overlays(work, fetch), strict=True)
        flags.append('-DFPS_ANDROID13' if variant == ANDROID13 else '-DFPS_ANDROID14')
    elif variant == ANDROID15:
        cxx = os.environ.get('NDK_CLANGXX35', BIN / 'aarch64-linux-android35-clang++')
        flags = platform_flags(cxx, overlays=[ROOT / 'third_party/aosp-15'], strict=True)
    else:
        cxx = os.environ.get('NDK_CLANGXX', BIN / 'aarch64-linux-android36-clang++')
        flags = platform_flags(cxx)
    if variant != 1:
        flags.append('-DFPS_DRAW_ONLY')
    if variant == ANDROID15:
        flags.append('-DFPS_ANDROID15')
    return flags


def compile_backend(directory, variant, *, source=ROOT / 'shim/fps_shim.cpp', fetch=False):
    path = directory / SONAMES[variant]
    flags = compiler_flags(variant, work=directory, fetch=fetch)
    cxx = flags[0]
    if variant == 4:
        generated = directory / 'qpr2-aidl'
        subprocess.run(['aidl', '--lang=cpp', f'--out={generated}', f'--header_out={generated}',
                        f'-I{QPR2}', f'-I{HEADERS}/libs/gui/aidl',
                        *sorted((QPR2 / 'android/gui').glob('*.aidl'))], check=True)
        flags[1:1] = ['-DFPS_QPR2', f'-I{QPR2}', f'-I{generated}']
    objects = [directory / 'shim.o']
    preinclude = [] if variant == ANDROID13 else ['-include', ROOT / 'shim/preinclude.h']
    subprocess.run([*flags, *preinclude,
                    '-I', ROOT / 'shim', '-c', source, '-o', objects[0]], check=True)
    libs = PLATFORM.copy()
    if variant in (4, ANDROID15, ANDROID14):
        libs.append('binder_ndk')
    if variant == 1:
        libs.append('input')
        for src in ('os/IInputFlinger.cpp', 'os/InputChannelCore.cpp', 'gui/FocusRequest.cpp'):
            obj = directory / (Path(src).stem + '.o')
            subprocess.run([*flags, '-c', AIDL / 'android' / src, '-o', obj], check=True)
            objects.append(obj)
    # Keep the original strong imports in isolated builds. Audit the exact
    # gaps in the SDK 36 fixtures below; never defer binding on the target.
    link = '-Wl,--as-needed,-z,now' if variant in FIXTURE_GAPS else '-Wl,--as-needed,-z,defs,-z,now'
    subprocess.run([cxx, '-nostdlib++', '-shared', link,
                    f'-Wl,-soname,{path.name},-z,max-page-size=16384',
                    f'-Wl,--version-script={ROOT}/shim/backend.map', *objects,
                    *[LIBS / f'lib{lib}.so' for lib in libs], '-ldl', '-o', path], check=True)
    subprocess.run([BIN / 'llvm-strip', '--strip-all', path], check=True)
    return path


def audit_backend(path, variant):
    dynamic = readelf(path, '-d')
    needed = re.findall(r'\(NEEDED\).*?\[(.*?)\]', dynamic)
    names = re.findall(r'\(SONAME\).*?\[(.*?)\]', dynamic)
    if names != [SONAMES[variant]] or re.search(r'\((RUNPATH|RPATH)\)', dynamic):
        raise ValueError(f'{path.name}: unexpected SONAME or search path')
    required = set(symbols(path, True))
    public = set(symbols(path, False))
    if public != {'fps_backend_v4'} or any('__ndk1' in name for name in required):
        raise ValueError(f'{path.name}: bad ABI or exports {public}')
    if not {'libc++.so', 'libgui.so'} <= set(needed):
        raise ValueError(f'{path.name}: missing platform libc++ or GUI')
    has_input = any(re.search('WindowInfo|InputFlinger|InputChannel', name) for name in required)
    if has_input != (variant == 1) or (variant != 1 and 'libinput.so' in needed):
        raise ValueError(f'{path.name}: incorrect input imports')
    providers = {}
    for lib in needed:
        if lib in ('libc.so', 'libm.so', 'libdl.so'):
            sdk = {ANDROID13: '33', ANDROID14: '34', ANDROID15: '35'}.get(variant, '36')
            source = STUBS.parent / sdk / lib
        elif lib in {f'lib{item}.so' for item in [*PLATFORM, 'input', 'binder_ndk']}:
            source = LIBS / lib
        else:
            raise ValueError(f'{path.name}: unexpected dependency {lib}')
        providers[lib] = set(symbols(source, False))
    missing = required - set().union(*providers.values())
    expected = FIXTURE_GAPS.get(variant, set())
    if missing != expected:
        raise ValueError(f'{path.name}: missing direct exports: {sorted(missing)}, expected {expected}')
    check_segments(path)
    manifest = dict(abi=4, variant=variant, soname=path.name, needed=needed,
                    sha256=sha256(path.read_bytes()).hexdigest(), imports=sorted(required))
    if missing:
        manifest['missing_from_link_fixtures'] = sorted(missing)
    path.with_suffix('.json').write_text(json.dumps(manifest, indent=2) + '\n')
    note = f'; {len(missing)} expected absent from link fixtures' if missing else ''
    print(f'{path.name}: {len(required - missing)}/{len(required)} imports verified{note}, input={has_input}, '
          f'NEEDED={needed}, 4/16 KiB OK sha256={manifest["sha256"]}', flush=True)


def main():
    target = ROOT / 'target/m6'
    launcher = target / 'launcher' / RELEASE
    output = target / RELEASE
    backends = target / 'backends'
    audit_launcher(launcher)
    output.parent.mkdir(parents=True, exist_ok=True)
    backends.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        work = Path(tmp)
        payloads = {}
        for variant in VARIANTS:
            path = compile_backend(work, variant)
            audit_backend(path, variant)
            payloads[variant] = path.read_bytes()
        data = pack(launcher.read_bytes(), payloads, abi=4)
        binary = work / output.name
        binary.write_bytes(data)
        binary.chmod(0o755)
        audit_launcher(binary)
        for name in VARIANTS.values():
            for item in (work / name, (work / name).with_suffix('.json')):
                item.replace(backends / item.name)
        binary.replace(output)
        print(f'{output.relative_to(ROOT)} bytes={len(data)} sha256={sha256(data).hexdigest()}')


if __name__ == '__main__':
    main()
