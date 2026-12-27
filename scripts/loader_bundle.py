#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Build the independent API 33 one-file loading probe. No device libs required."""
from functools import lru_cache
from hashlib import sha256
import os
from pathlib import Path
import re
from struct import Struct
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'probes/loader'
SHA = ROOT / 'third_party/xz-sha256'
NDK = Path(os.environ.get('FPS_NDK_TOOLCHAIN', Path.home() /
           'android-sdk/ndk/android-ndk-r30/toolchains/llvm/prebuilt/linux-aarch64'))
BIN = NDK / 'bin'
STUBS = NDK / 'sysroot/usr/lib/aarch64-linux-android/33'
OUTPUT = ROOT / 'target/loader-probe/fps-loader-probe'
ALIGN = 16384
ENTRY = Struct('<IIQQ32s')
FOOTER = Struct('<8sIIQ')  # followed by SHA-256 of entries + footer fields


def readelf(path, *args):
    tool = os.environ.get('FPS_LLVM_READELF', BIN / 'llvm-readelf')
    return subprocess.check_output([tool, '-W', *args, path], text=True, timeout=20)


def symbols(path, undefined):
    for line in readelf(path, '--dyn-syms').splitlines():
        row = line.split()
        if len(row) >= 8 and row[4] in ('GLOBAL', 'WEAK') and (row[6] == 'UND') == undefined:
            yield row[7].replace('@@', '@')


@lru_cache(maxsize=None)
def exports(lib, api=33):
    return set(symbols(STUBS.parent / str(api) / lib, False))


def audit(path, soname=None, *, allowed=('libc.so', 'libdl.so'), api=33):
    dynamic = readelf(path, '-d')
    needed = re.findall(r'\(NEEDED\).*?\[(.*?)\]', dynamic)
    names = re.findall(r'\(SONAME\).*?\[(.*?)\]', dynamic)
    if names != ([soname] if soname else []) or re.search(r'\((RUNPATH|RPATH)\)', dynamic):
        raise ValueError(f'{path.name}: unexpected SONAME or search path')
    if set(needed) - set(allowed):
        raise ValueError(f'{path.name}: unexpected dependency {needed}')
    required = set(symbols(path, True))
    missing = required - set().union(*(exports(lib, api) for lib in needed))
    if missing:
        raise ValueError(f'{path.name}: symbols outside API {api} stubs: {sorted(missing)}')
    loads = check_segments(path)
    versions = sorted({s.split('@')[1] for s in required if '@' in s})
    print(f'{path.name}: API {api} checked {len(required)} imports {versions}, '
          f'NEEDED={needed}, {len(loads)} LOAD segments 4/16 KiB OK', flush=True)


def audit_launcher(path):
    """Both M6 executables load only public API 30 providers at startup."""
    from compat_manifest import check_arm64
    with path.open('rb') as binary:
        check_arm64(binary.read(20))
    audit(path, api=30, allowed=('libbinder_ndk.so', 'libdl.so', 'libm.so', 'libc.so', 'liblog.so'))


def check_segments(path):
    loads = [line.split() for line in readelf(path, '-l').splitlines()
             if line.strip().startswith('LOAD ')]
    if not loads:
        raise ValueError('no LOAD segments')
    for row in loads:
        offset, addr, align = (int(row[i], 0) for i in (1, 2, -1))
        for page in (4096, ALIGN):
            if align < page or (addr - offset) % page:
                raise ValueError(f'{path.name}: bad segment for {page} byte pages')
    return loads


def compile_elf(path, *args, api=33):
    subprocess.run([BIN / f'aarch64-linux-android{api}-clang', '-std=c11', '-D_GNU_SOURCE',
                    '-Wall', '-Wextra', '-Werror', '-O2', '-fvisibility=hidden',
                    '-Wl,--as-needed,-z,now,-z,max-page-size=16384', *args, '-o', path], check=True)
    subprocess.run([BIN / 'llvm-strip', '--strip-all', path], check=True)


def build_launcher(directory):
    path = directory / 'launcher'
    compile_elf(path, '-fPIE', '-pie', '-I', SHA, SOURCE / 'main.c', SOURCE / 'bundle.c',
                SHA / 'sha256.c', '-ldl')
    audit(path)
    return path.read_bytes()


def build_backend(directory, identity, revision=1, *, test_flags=()):
    path = directory / f'libfps_probe_{identity}.so'
    compile_elf(path, '-shared', '-fPIC', f'-Wl,-soname,{path.name}', f'-DBACKEND_ID={identity}',
                f'-DREVISION={revision}', SOURCE / 'backend.c', *test_flags)
    if not test_flags:  # negative fixtures deliberately break the dependency contract
        audit(path, path.name)
    return path.read_bytes()


def pack(launcher, backends, *, abi=1):
    """Append stripped payloads, then the v1 little-endian index and digest."""
    if not 1 <= len(backends) <= 8:
        raise ValueError('invalid backend count')
    data = bytearray(launcher)
    index = bytearray()
    for identity, payload in backends.items():
        data.extend(bytes(-len(data) % ALIGN))
        index.extend(ENTRY.pack(identity, abi, len(data), len(payload), sha256(payload).digest()))
        data.extend(payload)
    index.extend(FOOTER.pack(b'FPSPACK1', 1, len(backends), len(launcher)))
    data.extend(index)
    data.extend(sha256(index).digest())
    if len(data) > 256 << 20:
        raise ValueError('bundle exceeds launcher size limit')
    return bytes(data)


def build(directory):
    launcher = build_launcher(directory)
    backends = {i: build_backend(directory, i) for i in (1, 2)}
    data = pack(launcher, backends)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUTPUT.parent) as stage:
        path = Path(stage) / OUTPUT.name
        path.write_bytes(data)
        path.chmod(0o755)
        path.replace(OUTPUT)
    print(f'{OUTPUT.relative_to(ROOT)} bytes={len(data)} sha256={sha256(data).hexdigest()}', flush=True)
    return launcher, backends


if __name__ == '__main__':
    with TemporaryDirectory() as work:
        build(Path(work))
