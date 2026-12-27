#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Rebuild and inspect the M6 package inputs without changing any M5 artifacts."""
import argparse
from contextlib import redirect_stdout
from functools import lru_cache
from hashlib import sha256
import io
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import build_android17 as modern
import build_backends as backends
import build_draw as draw
import build_legacy as legacy
import build_listener as listener
from compat_manifest import check_arm64
from loader_bundle import ROOT, check_segments, exports, readelf, symbols

TARGET = ROOT / 'target/m6'
ANDROID13_15 = {adapter.variant: adapter for adapter in (draw.SDK33, draw.SDK34, draw.SDK35)}
LEGACY = {variant: sdk for sdk, variant in legacy.REVISIONS.items()}
MODERN = {variant: sdk for sdk, variant in modern.REVISIONS.items()}
LISTENERS = {2048: '31', 4096: '32'}
REVISIONS = {1: '36.0', 2: '36.0', 4: '36.1',
             **{variant: a.sdk for variant, a in ANDROID13_15.items()},
             **LEGACY, **MODERN, **LISTENERS}


def collect() -> dict[int, Path]:
    modules = {variant: TARGET / 'backends' / name for variant, name in backends.VARIANTS.items()}
    for variant, adapter in ANDROID13_15.items():
        modules[variant] = TARGET / 'draw' / adapter.sdk / backends.SONAMES[variant]
    for family in (legacy, modern):
        for sdk, variant in family.REVISIONS.items():
            modules[variant] = TARGET / 'draw' / sdk / family.libraries(sdk)['draw']
    for variant, sdk in LISTENERS.items():
        modules[variant] = TARGET / 'listener' / sdk / listener.SONAME
    if set(modules) != {1 << i for i in range(13)} or len(set(modules.values())) != 13:
        raise ValueError('ambiguous or incomplete M6 module inventory')
    return dict(sorted(modules.items()))


def build_middle():
    # The Android 13–15 scripts also build scanners and update M5 receipts.
    # Reuse only their compiler and ABI guards in a fresh M6 directory.
    draw.link_inputs()
    for adapter in ANDROID13_15.values():
        dest = collect()[adapter.variant]
        dest.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=dest.parent) as temp:
            path = backends.compile_backend(Path(temp), adapter.variant)
            backends.audit_backend(path, adapter.variant)
            draw.check_transaction(adapter, path)
            path.with_suffix('.json').replace(dest.with_suffix('.json'))
            path.replace(dest)


def dependencies(variant):
    if variant in LISTENERS:
        return [*listener.LIBRARIES, 'libc.so']
    libs = ['libgui.so']
    if variant != 2:
        libs.append('libbinder.so')
    libs += ['libutils.so', 'libnativewindow.so', 'libc++.so']
    if variant in (4, 8, 16, *MODERN):
        libs.append('libbinder_ndk.so')
    return [*libs, 'libdl.so', 'libc.so']


@lru_cache(maxsize=None)
def platform_exports(lib, digest):
    path = backends.LIBS / lib
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'{lib}: unexpected link fixture')
    return set(symbols(path, False))


def providers(libs, api):
    pins = {name: checksum for checksum, name in
            (line.split() for line in (backends.LIBS / 'SHA256SUMS').read_text().splitlines())}
    return {lib: exports(lib, api) if lib in ('libc.so', 'libdl.so') else platform_exports(lib, pins[lib])
            for lib in libs}


def check_versions(path, output, imports, available):
    # libc and libdl share the LIBC version name. Resolve the version index
    # to the declared direct provider instead of taking a union of exports.
    indices = []
    versions = {}
    current = None
    for line in output.splitlines():
        if re.match(r'^\s*[0-9a-f]+:', line):
            # llvm-readelf uses hex here but decimal in the version needs.
            indices.extend(int(number, 16) for number in re.findall(r'([0-9a-f]+) \([^)]*\)', line))
        library = re.search(r'File: (\S+)\s+Cnt:', line)
        if library:
            current = library[1]
            if current not in available:
                raise ValueError(f'{path}: unexpected version provider {current}')
        version = re.search(r'Name: (\S+)\s+Flags: none\s+Version: (\d+)', line)
        if version:
            idx = int(version[2])
            if current is None or idx < 2 or idx in versions:
                raise ValueError(f'{path}: inconsistent version table')
            versions[idx] = (current, version[1])
    # dynsym starts with a null symbol, followed by imports and one query.
    if (len(indices) != len(imports) + 2 or indices[0] != 0 or indices[-1] != 1
            or set(indices[1:-1]) - {1} != versions.keys()):
        raise ValueError(f'{path}: incomplete symbol versions')
    for symbol, idx in zip(imports, indices[1:-1]):
        if idx == 1 and '@' not in symbol:
            continue
        lib, name = versions.get(idx, (None, None))
        if symbol.partition('@')[2] != name or symbol not in available[lib]:
            raise ValueError(f'{path}: {symbol} not provided by {lib}')


def audit(variant: int, path: Path) -> dict[str, list[str]]:
    """Inspect a DSO, not its adjacent build manifest. Never execute it."""
    if type(variant) is not int or variant not in REVISIONS:
        raise ValueError(f'unknown module {variant}')
    revision = REVISIONS[variant]
    api = int(revision.split('.')[0])
    with path.open('rb') as stream:
        header = stream.read(20)
    check_arm64(header)
    if header[16:18] != b'\x03\0':
        raise ValueError(f'{path}: expected ET_DYN')
    dynamic = readelf(path, '-d', '--hex-dump=.note.android.ident')
    needed = re.findall(r'\(NEEDED\).*?\[(.*?)\]', dynamic)
    if (needed != dependencies(variant) or 'BIND_NOW' not in dynamic
            or re.search(r'RPATH|RUNPATH|SYMBOLIC|TEXTREL', dynamic)
            or re.findall(r'\(SONAME\).*?\[(.*?)\]', dynamic) != [collect()[variant].name]):
        raise ValueError(f'{path}: unexpected dependencies, binding or SONAME')
    if re.findall(r'\b6f696400\s+(\w+)\b', dynamic) != [api.to_bytes(4, 'little').hex()]:
        raise ValueError(f'{path}: expected API {api} Android note')
    check_segments(path)
    output = readelf(path, '--dyn-syms', '-V')
    rows = [line.split() for line in output.splitlines() if re.match(r'^\s*[1-9]\d*:\s+', line)]
    query = 'fps_listener_v1' if variant in LISTENERS else 'fps_backend_v4'
    if (len(rows) < 2 or rows[-1][3:6] != ['FUNC', 'GLOBAL', 'DEFAULT']
            or not rows[-1][6].isdigit() or rows[-1][7:] != [query]
            or any(len(r) != 8 or r[4] not in ('GLOBAL', 'WEAK') or r[5:7] != ['DEFAULT', 'UND']
                   for r in rows[:-1])):
        raise ValueError(f'{path}: unexpected exports or bindings')
    imports = [r[7] for r in rows[:-1]]
    weak = {r[7] for r in rows[:-1] if r[4] == 'WEAK'}
    if weak - exports('libc.so', api) or len(imports) != len(set(imports)):
        raise ValueError(f'{path}: unexpected weak or duplicate imports')
    available = providers(needed, api)
    check_versions(path, output, imports, available)
    if any('__ndk1' in name for name in imports) or (variant == 1) != any(
            re.search(r'WindowInfo|InputFlinger|InputChannel', name) for name in imports):
        raise ValueError(f'{path}: incorrect standard library or input capability')
    expected = backends.FIXTURE_GAPS.get(variant, set())
    if variant in MODERN or variant in LEGACY:
        family = modern if variant in MODERN else legacy
        with redirect_stdout(io.StringIO()):
            family.check_elf(path, revision, 'draw')
        expected = family.gaps(revision, 'draw')
    elif variant in ANDROID13_15:
        draw.check_transaction(ANDROID13_15[variant], path)
    elif variant in LISTENERS:
        if (weak or listener.BRIDGE not in imports or
                set(imports) & available['libgui.so'] != {listener.PROXY, *listener.METHODS}):
            raise ValueError(f'{path}: missing listener methods or bridge')
        available['libbinder_ndk.so'] = exports('libbinder_ndk.so', api) | {listener.BRIDGE}
    gaps = set(imports) - set.union(*available.values())
    if expected != gaps:
        raise ValueError(f'{path}: unexpected fixture gaps: {gaps ^ expected}')
    return dict(needed=needed, imports=sorted(imports), gaps=sorted(gaps))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--middle', action='store_true', help='rebuild only SDK 33–35 before audit')
    group.add_argument('--rebuild', action='store_true', help='rebuild all 13 from cached inputs')
    args = parser.parse_args()
    if args.rebuild:
        subprocess.run(['./scripts/build.sh', '--offline'], cwd=ROOT, check=True)
        listener.build()
        for family in (legacy, modern):
            for sdk in family.REVISIONS:
                family.build(sdk)
    if args.rebuild or args.middle:
        build_middle()
    for variant, path in collect().items():
        info = audit(variant, path)
        print(f'PASS {variant} SDK {REVISIONS[variant]} {path.name}: '
              f'{len(info["imports"])} imports, {len(info["gaps"])} expected SDK 36 gaps, '
              f'4/16 KiB OK sha256={sha256(path.read_bytes()).hexdigest()}', flush=True)


if __name__ == '__main__':
    main()
