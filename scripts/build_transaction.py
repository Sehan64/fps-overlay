# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""M5q: build a surface-free native transaction trial and its passive scanner."""
from hashlib import sha256
import json
import subprocess
from tempfile import TemporaryDirectory
from pathlib import Path

from build_backends import BIN, LIBS, ROOT, compiler_flags
from build_draw import SDK33, SDK34, SDK35, link_inputs
from compat_manifest import ANDROID13_GUI, describe
from loader_bundle import audit, check_segments, compile_elf, readelf

ADAPTERS = {adapter.sdk: adapter for adapter in (SDK33, SDK34, SDK35)}
OUTPUT = ROOT / 'target/m5q'
WATCH = OUTPUT / 'watch'


def build_watch():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    compile_elf(WATCH, '-fPIE', '-pie', ROOT / 'probes/transaction_watch.c')
    audit(WATCH, allowed=('libc.so',))


def audit_trial(sdk, trial):
    digest, libs, imports = describe(trial)
    allowed = {'libgui.so', 'libbinder.so', 'libc++.so', 'libutils.so', 'libdl.so', 'libc.so'}
    methods = {ANDROID13_GUI['factory'], ANDROID13_GUI['clear']}
    if sdk == '33':
        parcel = {'_ZN7android6ParcelC1Ev', '_ZN7android6ParcelD1Ev'}
    else:
        allowed.add('libbinder_ndk.so')
        methods.add('_ZN7android21SurfaceComposerClient11TransactionC1Ev')
        parcel = {'AParcel_create', 'AParcel_delete', '_Z26AParcel_viewPlatformParcelP7AParcel'}
    names = {name for name, _, weak in imports if not weak}
    gui = {name for name, _, _ in imports if 'SurfaceComposerClient' in name}
    if gui != methods or (methods | parcel) - names:
        raise ValueError(f'unexpected SDK {sdk} transaction imports: {gui}, missing {(methods | parcel) - names}')
    if set(libs) - allowed or not {'libgui.so', 'libbinder.so', 'libc++.so'} <= set(libs):
        raise ValueError(f'unexpected SDK {sdk} dependencies: {libs}')
    forbidden = ('__ndk1', 'SurfaceControl', 'AHardwareBuffer', 'GraphicBuffer', 'InputFlinger',
                 'ABinderProcess_', 'AServiceManager_', 'ProcessState')
    if any(any(token in name for token in forbidden) for name, _, _ in imports):
        raise ValueError('unexpected graphics, Binder service or C++ runtime import')
    dynamic = readelf(trial, '-d')
    if 'RPATH' in dynamic or 'RUNPATH' in dynamic or 'BIND_NOW' not in dynamic:
        raise ValueError('unexpected runtime search path or lazy binding')
    check_segments(trial)
    print(f'trial SDK {sdk}: {len(imports)} imports, 4/16 KiB OK, NEEDED={libs} sha256={digest}', flush=True)
    return digest


def build_trial(sdk, fetch=False):
    adapter = ADAPTERS[sdk]
    inputs = link_inputs(binder_ndk=adapter != SDK33)
    directory = OUTPUT / sdk
    directory.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory) as tmp:
        work = Path(tmp)
        flags = compiler_flags(adapter.variant, work=work, fetch=fetch)
        if adapter != SDK33:
            flags += ['-include', ROOT / 'shim/preinclude.h']
        trial, probe = work / 'trial', work / 'compat'
        libs = ['gui', 'binder', 'utils', 'c++']
        if adapter != SDK33:
            libs.append('binder_ndk')
        subprocess.run([*flags, '-I', ROOT / 'shim', '-fPIE', '-pie', '-nostdlib++',
                        ROOT / 'probes/transaction_trial.cpp',
                        '-Wl,--as-needed,-z,now,-z,defs,-z,max-page-size=16384',
                        *[LIBS / f'lib{name}.so' for name in libs], '-ldl', '-o', trial], check=True)
        subprocess.run([BIN / 'llvm-strip', '--strip-all', trial], check=True)
        digest = audit_trial(sdk, trial)
        subprocess.run(['sh', ROOT / 'scripts/build_compat_probe.sh', trial, probe],
                       stdout=subprocess.DEVNULL, check=True)
        audit(probe, allowed=('libc.so', 'libdl.so', 'libz.so'))
        manifest = dict(sdk=sdk, qualified=False, trial=digest, compat=sha256(probe.read_bytes()).hexdigest(),
                        watch=sha256(WATCH.read_bytes()).hexdigest(), link_inputs_sha256=inputs)
        for item in (trial, probe):
            item.replace(directory / item.name)
        (directory / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return directory
