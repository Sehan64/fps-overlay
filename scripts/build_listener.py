#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Build isolated API 31/32 task FPS listeners and optional local Binder fixtures."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from build_backends import HEADERS, LIBS, platform_flags
from compat_manifest import describe
from loader_bundle import BIN, ROOT, check_segments, exports, readelf, symbols

OUTPUT = ROOT / 'target/m6/listener'
SDKS = (31, 32)
SONAME = 'libfps_listener_v1.so'
FIXTURE = 'libfps_listener_fixture.so'
LIBRARIES = ('libgui.so', 'libbinder_ndk.so', 'libbinder.so', 'libutils.so', 'libc++.so')
BRIDGE = '_Z25AIBinder_toPlatformBinderP8AIBinder@LIBBINDER_NDK_PLATFORM'
PROXY = '_ZN7android3gui12IFpsListener11asInterfaceERKNS_2spINS_7IBinderEEE'
METHODS = {
    '_ZN7android21SurfaceComposerClient14addFpsListenerEiRKNS_2spINS_3gui12IFpsListenerEEE',
    '_ZN7android21SurfaceComposerClient17removeFpsListenerERKNS_2spINS_3gui12IFpsListenerEEE',
}
CONTROLS = {'m6d_' + name for name in ('reset', 'fail_add', 'fail_remove', 'adds', 'removes',
                                        'task', 'added', 'removed', 'report', 'release_all')}


def link_inputs():
    pins = {name: digest for digest, name in
            (line.split() for line in (LIBS / 'SHA256SUMS').read_text().splitlines())}
    inputs = {name: sha256((LIBS / name).read_bytes()).hexdigest() for name in LIBRARIES}
    for name, digest in inputs.items():
        if pins.get(name) != digest:
            raise ValueError(f'{name} differs from {LIBS}/SHA256SUMS')
    return inputs


def generate_listener(work):
    # Use the interface shared by both releases. The implementation must
    # come from the platform's libgui, so compile no generated sources.
    relative = 'libs/gui/aidl/android/gui/IFpsListener.aidl'
    aidl = HEADERS / relative
    digest = sha256(aidl.read_bytes()).hexdigest()
    pins = (ROOT / 'tests/fixtures/m6a.sha256').read_text().splitlines()
    for sdk in SDKS:
        if f'{digest}  {sdk}/native/{relative}' not in pins:
            raise ValueError(f'{aidl} differs from pinned API {sdk} listener')
    subprocess.run(['aidl', '--lang=cpp', f'--out={work}', f'--header_out={work}',
                    f'-I{HEADERS}/libs/gui/aidl', aidl], check=True)


def audit_listener(path, sdk, providers, inputs):
    fixture = path.name == FIXTURE
    digest, needed, imports = describe(path)
    dynamic = readelf(path, '-d')
    sonames = re.findall(r'\(SONAME\).*?\[(.*?)\]', dynamic)
    if (sonames != [path.name] or 'BIND_NOW' not in dynamic or 'RPATH' in dynamic or
            'RUNPATH' in dynamic or ('SYMBOLIC' in dynamic) != fixture):
        raise ValueError(f'{path}: unexpected SONAME, binding or search path')
    public = ['libc.so', 'libbinder_ndk.so']
    if fixture:
        public.append('libdl.so')
    if set(needed) != set(LIBRARIES) | set(public):
        raise ValueError(f'{path}: unexpected dependencies {needed}')
    expected = {'fps_listener_v1'} | (CONTROLS if fixture else set())
    if set(symbols(path, False)) != expected:
        raise ValueError(f'{path}: unexpected listener exports')
    note = readelf(path, '--hex-dump=.note.android.ident')
    if not re.search(rf'\b6f696400\s+{sdk.to_bytes(4, "little").hex()}\b', note):
        raise ValueError(f'{path}: expected API {sdk} Android note')
    check_segments(path)

    required = {f'{name}@{version}' if version else name for name, version, _ in imports}
    gui = {PROXY} if fixture else {PROXY, *METHODS}
    if required & providers['libgui.so'] != gui or any(weak for _, _, weak in imports):
        raise ValueError(f'{path}: unexpected GUI or weak imports')
    if BRIDGE not in required or BRIDGE not in providers['libbinder_ndk.so']:
        raise ValueError(f'{path}: missing platform Binder bridge')
    # Only the platform bridge may come from outside the public Binder API.
    available = {BRIDGE}
    for name in needed:
        available.update(exports(name, sdk) if name in public else providers[name])
    missing = required - available
    if missing:
        raise ValueError(f'{path}: imports missing from direct providers {sorted(missing)}')
    manifest = dict(abi=1, sdk=sdk, soname=path.name, sha256=digest, qualified=False,
                    fixture=fixture, needed=needed, imports=sorted(required), link_inputs_sha256=inputs)
    path.with_suffix('.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(f'API {sdk} {path.name}: {len(required)} imports verified, 4/16 KiB OK sha256={digest}',
          flush=True)


def build(fixture=False):
    inputs = link_inputs()
    providers = {name: set(symbols(LIBS / name, False)) for name in LIBRARIES}
    print('API 36 private link fixtures verified. Runtime qualification remains pending.', flush=True)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUTPUT) as tmp:
        work = Path(tmp)
        generate_listener(work)
        maps = {SONAME: ROOT / 'shim/fps_listener.map'}
        if fixture:
            maps[FIXTURE] = work / 'fixture.map'
            maps[FIXTURE].write_text('{ global: fps_listener_v1; m6d_*; local: *; };\n')
        for sdk in SDKS:
            stage = work / str(sdk)
            stage.mkdir()
            cxx = os.environ.get(f'NDK_CLANGXX{sdk}', BIN / f'aarch64-linux-android{sdk}-clang++')
            flags = platform_flags(cxx, overlays=[work], strict=True)
            flags.extend(['-include', ROOT / 'shim/preinclude.h', '-I', ROOT / 'shim', '-fvisibility=hidden'])
            listener = stage / 'listener.o'
            subprocess.run([*flags, '-c', ROOT / 'shim/fps_listener.cpp', '-o', listener], check=True)
            for soname, version_map in maps.items():
                path = stage / soname
                link = [listener]
                if soname == FIXTURE:
                    stub = stage / 'fixture.o'
                    subprocess.run([*flags, '-c', ROOT / 'tests/m6d_fixture.cpp', '-o', stub], check=True)
                    link.extend([stub, '-Wl,-Bsymbolic'])
                subprocess.run([cxx, '-nostdlib++', '-shared', *link,
                                '-Wl,--as-needed,-z,now,-z,defs,-z,max-page-size=16384',
                                f'-Wl,-soname,{soname},--version-script={version_map}',
                                *[LIBS / lib for lib in LIBRARIES], '-o', path], check=True)
                subprocess.run([BIN / 'llvm-strip', '--strip-all', path], check=True)
                audit_listener(path, sdk, providers, inputs)
        for sdk in SDKS:
            directory = OUTPUT / str(sdk)
            directory.mkdir(exist_ok=True)
            for soname in maps:
                path = work / str(sdk) / soname
                for item in (path, path.with_suffix('.json')):
                    item.replace(directory / item.name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fixture', action='store_true', help='also build the local registration stub')
    build(parser.parse_args().fixture)
