#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Audit M6 startup imports and runtime lookups separately, without running the ELFs."""
import argparse
from hashlib import sha256
import re
import sys

import m6a_sources as sources
from build_backends import LIBS, RELEASE, VARIANTS
from loader_bundle import ROOT, audit_launcher, check_segments, exports, pack, readelf, symbols

TARGET = ROOT / 'target/m6'
POOL = {'ABinderProcess_setThreadPoolMaxThreadCount', 'ABinderProcess_startThreadPool'}
LOOKUP = 'AServiceManager_checkService'
SIZE = 'AParcel_getDataSize'
STARTED = 'ABinderProcess_isThreadPoolStarted'
BINDER = POOL | {LOOKUP, SIZE, STARTED}
ZLIB = {'inflateInit2_', 'inflate', 'inflateEnd'}
QUERY = 'fps_backend_v4'


def names(symbols):
    return {name.partition('@')[0] for name in symbols}


def check_providers(fetch):
    for revision, row in sources.inventory().items():
        api = int(revision.split('.')[0])
        data = sources.read_source(*row['libbinder_ndk.map.txt'], fetch)
        mapped = set(re.findall(r'^\s*(\w+);', data, re.M)) & BINDER
        expected = POOL | {LOOKUP}
        if api >= 31:
            expected.add(SIZE)
        if api >= 34:
            expected.add(STARTED)
        if mapped != expected:
            raise ValueError(f'{revision}: unexpected platform Binder helpers: {sorted(mapped)}')
        public = {s for s in exports('libbinder_ndk.so', api) if s.partition('@')[0] in BINDER}
        if public != ({SIZE + '@LIBBINDER_NDK31'} if api >= 31 else set()):
            raise ValueError(f'{revision}: unexpected public Binder helpers: {sorted(public)}')
        print(f'API {revision}: platform helpers={len(mapped)} public={len(public)} '
              f'parcelSize={SIZE in mapped} optionalPoolCheck={STARTED in mapped}')
    if not BINDER <= names(symbols(LIBS / 'libbinder_ndk.so', False)):
        raise ValueError('missing Binder helpers in the Android 16 link fixture')
    if not ZLIB <= names(exports('libz.so', 30)):
        raise ValueError('missing resolver helpers in API 30 libz')


def check_executable(path, launcher):
    print(path.relative_to(ROOT), flush=True)
    audit_launcher(path)
    # In .note.android.ident the first little-endian word after "Android\0"
    # is the API selected by the NDK startup object, independent of imports.
    note = readelf(path, '--hex-dump=.note.android.ident')
    if not re.search(r'\b6f696400\s+1e000000\b', note):
        raise ValueError(f'{path}: missing API 30 Android note')
    lookups = BINDER | ZLIB | ({QUERY} if launcher else set())
    data = path.read_bytes()
    missing = {name for name in lookups if name.encode() + b'\0' not in data}
    linked = names(symbols(path, True)) & lookups
    if linked or missing:
        raise ValueError(f'{path}: runtime lookup mismatch: linked={linked}, missing={missing}')
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='fetch missing pinned Binder maps')
    check_providers(parser.parse_args().fetch)
    raw = check_executable(TARGET / 'launcher' / RELEASE, True)
    check_executable(TARGET / 'terminal' / RELEASE, False)
    payloads = {}
    for variant, soname in VARIANTS.items():
        path = TARGET / 'backends' / soname
        check_segments(path)
        if set(symbols(path, False)) != {QUERY}:
            raise ValueError(f'{path}: unexpected backend interface')
        payloads[variant] = path.read_bytes()
    package = TARGET / RELEASE
    audit_launcher(package)
    data = package.read_bytes()
    if data != pack(raw, payloads, abi=4):
        raise ValueError('package differs from audited components')
    print(f'PASS API 30 startup, Binder, zlib and backend lookups; sha256={sha256(data).hexdigest()}')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f'm6b: {error}')
