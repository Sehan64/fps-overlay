#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Build isolated Android 17 draw and transaction trials. No launcher, adb or packing."""
import argparse
from contextlib import redirect_stdout
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from android17_headers import flags
from build_backends import BIN, LIBS, ROOT, VARIANTS
from build_draw import link_inputs
from compat_manifest import ANDROID13_GUI, SET_BUFFER_15, describe, manifest
from loader_bundle import audit, check_segments, compile_elf, exports, readelf, symbols

OUTPUT = ROOT / 'target/m6/draw'
REVISIONS = {'37.0': 64, '37.2': 128}
MODES = {'factory': (3, ['-DFPS_FACTORY_ONLY']), 'm5r': (30, []),
         'm5s': (120, ['-DFPS_DRAW_STRESS']), 'm5t': (60, ['-DFPS_DRAW_ROTATION'])}
TX = '7android21SurfaceComposerClient11Transaction'
CREATE = ('_ZN7android21SurfaceComposerClient13createSurfaceERKNS_7String8Ejjii'
          'RKNS_2spINS_7IBinderEEERKNS_3gui13LayerMetadataEPj')
BUFFER = SET_BUFFER_15.replace('ImEEjNSB_', 'ImEEjRKNSB_')
BASE = ANDROID13_GUI['factory']
RAW = '_ZN' + TX + '31createFromParcelWithoutPresenceEPKNS_6ParcelE'
WRITER = '_ZNK' + TX + '28writeToParcelWithoutPresenceEPNS_6ParcelE'
FLAG = 'com_android_graphics_libgui_flags_out_of_process_rendering'
GET = '_ZN' + TX + '5getIdEv'
CONST_GET = '_ZNK' + TX + '5getIdEv'
TABLE = '_ZTVN' + TX + 'E'


def markers(revision):
    # Inspect the opposite factory and the old const getter too. The flag is
    # mandatory only for QPR2; it is not a discriminator for base Android 17.
    expected = {GET, TABLE, CREATE, BUFFER}
    expected.update({RAW, WRITER, FLAG} if revision == '37.2' else {BASE})
    keys = expected | {BASE, RAW, WRITER, CONST_GET}
    return {name: 'found' if name in expected else 'absent' for name in sorted(keys)}


def gaps(revision, kind):
    missing = {RAW, WRITER} if revision == '37.2' else set()
    if kind == 'draw':
        missing.update((CREATE, BUFFER))
    return missing


def libraries(revision):
    suffix = '_qpr2' if revision == '37.2' else ''
    return {'factory': 'factory.so', 'draw': f'libfps_android17{suffix}_v4.so'}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def inspect_elf(path, soname, kind):
    checksum, libs, imports = describe(path)
    dynamic = readelf(path, '-d')
    entry = 'fps_factory_v1' if kind == 'factory' else 'fps_backend_v4'
    if (re.findall(r'\(SONAME\).*?\[(.*?)\]', dynamic) != [soname] or
            'RPATH' in dynamic or 'BIND_NOW' not in dynamic or 'RUNPATH' in dynamic or
            set(symbols(path, False)) != {entry}):
        raise ValueError(f'{path.name}: bad exports, SONAME, search path or binding')
    return checksum, libs, imports


def check_elf(path, revision, kind):
    checksum, libs, imports = inspect_elf(path, libraries(revision)[kind], kind)
    required = {'libgui.so', 'libbinder.so', 'libbinder_ndk.so', 'libc++.so'}
    allowed = required | {'libutils.so', 'libc.so', 'libdl.so', 'libm.so'}
    forbidden = ['__ndk1', 'WindowInfo', 'InputFlinger', 'InputChannel', 'ABinderProcess_',
                 'AServiceManager_', 'ProcessState', TX + 'C', TX + 'D', TX + '5getId', TABLE]
    methods = {ANDROID13_GUI['clear']} | ({RAW, WRITER} if revision == '37.2' else {BASE})
    if kind == 'factory':
        forbidden += ['SurfaceControl', 'AHardwareBuffer', 'GraphicBuffer']
    else:
        allowed.update(('libui.so', 'libnativewindow.so', 'liblog.so'))
        methods.update((CREATE, BUFFER))
    if not required <= set(libs) <= allowed:
        raise ValueError(f'{path.name}: unexpected dependencies {libs}')
    for name, _, _ in imports:
        if any(token in name for token in forbidden):
            raise ValueError(f'{path.name}: unexpected import {name}')
    names = {name for name, _, weak in imports if not weak}
    gui = {name for name, _, _ in imports if 'SurfaceComposerClient' in name and
           (kind == 'factory' or any(x in name for x in (
               'createSurface', '9setBufferE', 'createFromParcel', 'writeToParcel', '5clearE')))}
    parcel = {'AParcel_create', 'AParcel_delete', '_Z26AParcel_viewPlatformParcelP7AParcel'}
    if gui != methods or (methods | parcel) - names:
        raise ValueError(f'{path.name}: wrong transaction or draw imports {gui ^ methods}, '
                         f'missing strong {(methods | parcel) - names}')
    return check_gaps(path, revision, 37, gaps(revision, kind), checksum, libs, imports)


def check_gaps(path, revision, api, expected, checksum, libs, imports):
    providers = set()
    for lib in libs:
        if lib in ('libc.so', 'libm.so', 'libdl.so'):
            providers.update(exports(lib, api))
        else:
            providers.update(symbols(LIBS / lib, False))
    missing = set(symbols(path, True)) - providers
    if missing != expected:
        raise ValueError(f'{path.name}: unexpected fixture gaps: {missing ^ expected}')
    check_segments(path)
    print(f'{revision} {path.name}: {len(imports)} imports, {len(missing)} expected SDK 36 gaps, '
          f'no input, 4/16 KiB OK sha256={checksum}', flush=True)
    return dict(soname=path.name, sha256=checksum, needed=libs, imports=list(map(list, imports)),
                missing_from_link_fixtures=sorted(missing))


def scanner(work, library, path, keys, family, api):
    with (work / 'compat_manifest.h').open('w') as header, redirect_stdout(header):
        manifest(library)
        print(f'#define FPS_{family.upper()}_KEYS 1')
        print(f'static const Import {family}_keys[] = {{')
        for name in keys:
            print('{' + json.dumps(name) + ', "", false},')
        print('};')
    compile_elf(path, '-U_GNU_SOURCE', '-DFPS_NO_MAIN', '-I', work, ROOT / 'probes/compat_probe.c',
                ROOT / 'resolver/fps_resolve.c', '-ldl', '-lz', api=api)
    audit(path, api=api, allowed=('libc.so', 'libdl.so', 'libz.so'))


def trials(revision, directory, legacy, api):
    defines = [f'-DFPS_LEGACY={revision}'] if legacy else ['-DFPS_ANDROID17']
    if revision == '37.2':
        defines.append('-DFPS_ANDROID17_QPR2')
    for mode, (seconds, extra) in MODES.items():
        dest = directory / mode
        dest.mkdir()
        compile_elf(dest / 'watch', '-fPIE', '-pie', f'-DTRIAL_SECONDS={seconds}',
                    ROOT / 'probes/transaction_watch.c', api=api)
        compile_elf(dest / 'trial', '-fPIE', '-pie', '-I', ROOT / 'shim', *defines, *extra,
                    ROOT / 'probes/draw_trial.c', '-ldl', api=api)
        audit(dest / 'watch', api=api, allowed=('libc.so',))
        audit(dest / 'trial', api=api)
        if mode == 'm5t':
            guard = 'm6g_guard30.sh' if revision == '30' else 'm5t_guard.sh'
            shutil.copyfile(ROOT / 'tests' / guard, dest / 'guard.sh')


def build(revision, fetch=False):
    build_family(revision, REVISIONS[revision], flags, check_elf, libraries(revision),
                 markers(revision), fetch=fetch, legacy=False)


def build_family(revision, variant, compiler, check, names, keys, *, fetch, legacy):
    milestone, family, api = ('M6g', 'legacy', 30) if legacy else ('M6f', 'android17', 33)
    if variant in VARIANTS:
        raise ValueError('Draw experiments must stay out of the launcher')
    inputs = link_inputs(binder_ndk=not legacy)
    dest = OUTPUT / revision
    dest.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest) as temp:
        work = Path(temp)
        stage = work / 'artifacts'
        stage.mkdir()
        options = compiler(revision, work, fetch)
        reports = {}
        for kind, name in names.items():
            library = stage / name
            source = ROOT / 'shim' / ('legacy_draw.cpp' if legacy else 'fps_shim.cpp')
            script = ROOT / 'shim/backend.map'
            if kind == 'factory':
                source = ROOT / f'probes/{family}_factory.cpp'
                script = work / 'factory.map'
                script.write_text('{ global: fps_factory_v1; local: *; };\n')
            # The 36.0 fixtures cannot resolve other revisions’ imports. Keep the
            # gaps strong, audit the exact set, and require RTLD_NOW on target.
            subprocess.run([*options, '-nostdlib++', '-shared', '-Wl,--as-needed,-z,now',
                            f'-Wl,-soname,{name},-z,max-page-size=16384',
                            f'-Wl,--version-script={script}', source,
                            *[LIBS / lib for lib in inputs], '-ldl', '-o', library], check=True)
            subprocess.run([BIN / 'llvm-strip', '--strip-all', library], check=True)
            reports[kind] = check(library, revision, kind)
            scanner(work, library, stage / ('compat-' + kind), keys, family, api)
        trials(revision, stage, legacy, api)
        files = {str(f.relative_to(stage)): digest(f) for f in sorted(stage.rglob('*')) if f.is_file()}
        data = dict(sdk=revision, variant=variant, abi=4, qualified=False, link_inputs_sha256=inputs,
                    libraries=reports, files=files)
        for name in files:
            (dest / name).parent.mkdir(exist_ok=True)
            (stage / name).replace(dest / name)
        path = stage / 'manifest.json'
        path.write_text(json.dumps(data, indent=2) + '\n')
        path.replace(dest / path.name)
        print(f'{milestone} {dest.relative_to(ROOT)} manifest sha256={digest(dest / path.name)}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk', choices=REVISIONS, help='default: both revisions')
    parser.add_argument('--fetch', action='store_true', help='fetch missing pinned headers')
    args = parser.parse_args()
    for sdk in [args.sdk] if args.sdk else REVISIONS:
        build(sdk, args.fetch)
