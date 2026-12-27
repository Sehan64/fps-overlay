#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Check the pinned launcher against AOSP ABI records and matching ARM64 NDK stubs."""
import argparse
from collections import Counter
import json

from m5j_device import OUTPUT, ROOT, check_package
from aosp_source import pinned
from compat_manifest import describe
from loader_bundle import STUBS, symbols

# Android 13 and 14 kept these public libraries in the NDK archive, not platform.
BASE = 'prebuilts/abi-dumps/'
SOURCES = {
    '33': 'ndk/+/a220bdd3cd21d3e2aae6b4a2a99bd3d242fd043c',
    '34': 'ndk/+/27a2e03e2438ab8d3986e1cc9b09a79c742d6fd2',
    '35': 'platform/+/ceb7c01d866a88b18feb36aaa599f241ab09dfa2',
}
CACHES = {
    '33': ROOT / 'cache/m5m-abi33',
    '34': ROOT / 'cache/m5l-abi34',
    '35': ROOT / 'cache/m5j-abi35',
}
DIGESTS = {
    '33': {
        'libbinder_ndk.so': 'a76782769fb79ecd0e7674563fe856a408aa77dc5fb659c8eebd7abdf40ce7d1',
        'libc.so': 'e927ed8709a71fbd858fac4dc6b5ed4b115034684af73514da1a5f8a915cd370',
        'libdl.so': '3f7f0999c840a10b6c9056543f5a26052dadb891b16e1d6bda1d8a607cc0911b',
    },
    '34': {
        'libbinder_ndk.so': '662447f4c15b13062d07f109f8060a31fd7355ac40f0e7118a5f8d7bce1d08a6',
        'libc.so': '11def3d916855f9180c4b633430e7fa3386e41ebcc9c35979f2973b50336b03f',
        'libdl.so': '89b06f6c4cba6e70b1ff7c2c811380511a678d29a514190afb8785fa4402dc31',
    },
    '35': {
        'libbinder_ndk.so': '0c66877cc65d1410cfc707b76238ddd5517619e136002c0972d9fdb36653dc84',
        'libc.so': 'd4b9a8ddda8ad218fcd85f20fde29e22079e58beeaee37065be4e23fcb93a71b',
        'libdl.so': '0e507c87ef64284c9ba57baef334867079f459a259c9e2597f61e4cfc313e71d',
    },
}
# src/binder.rs: dlsym lookups have no UND entries in the executable. The
# ABI dump encodes each type using its Itanium typeinfo name (return first).
HELPERS = {
    'ABinderProcess_setThreadPoolMaxThreadCount': ('_ZTIb', '_ZTIj'),  # bool(uint32_t)
    'ABinderProcess_startThreadPool': ('_ZTIv',),                       # void()
    'AServiceManager_checkService': ('_ZTIP8AIBinder', '_ZTIPKc'),     # AIBinder*(const char*)
    'ABinderProcess_isThreadPoolStarted': ('_ZTIb',),                   # optional bool()
}


def reference(sdk, lib, fetch):
    path = CACHES[sdk] / (lib + '.lsdump')
    source = f'{BASE}{SOURCES[sdk]}/{sdk}/64/arm64/source-based/{path.name}'
    return json.loads(pinned(path, source, DIGESTS[sdk][lib], fetch))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk', choices=SOURCES, default='35', help='Android API level (default: 35)')
    parser.add_argument('--fetch', action='store_true', help='download missing pinned AOSP records')
    if not __debug__:
        parser.error('Python assertions are required')
    args = parser.parse_args()
    sdk = args.sdk
    check_package()
    _, libs, imports = describe(OUTPUT)
    assert set(libs) == set(DIGESTS[sdk]), libs
    dumps = {lib: reference(sdk, lib, args.fetch) for lib in libs}
    names = {lib: {e['name'] for key in ('elf_functions', 'elf_objects') for e in d[key]}
             for lib, d in dumps.items()}
    stubs = {lib: set(symbols(STUBS.parent / sdk / lib, False)) for lib in libs}
    counts = Counter()
    for name, version, _ in imports:
        symbol = name + ('@' + version if version else '')
        matches = [lib for lib in libs if name in names[lib] and symbol in stubs[lib]]
        assert len(matches) == 1, (symbol, matches)
        counts[matches[0]] += 1
    print('Reference matches:', len(imports), dict(counts))
    binder = 'libbinder_ndk.so'
    functions = {f['linker_set_key']: f for f in dumps[binder]['functions']}
    checked = 0
    for name, expected in HELPERS.items():
        # LIBBINDER_NDK34 added this optional post-start check. The launcher
        # still requires the pool configuration, start and service helpers.
        if sdk == '33' and name == 'ABinderProcess_isThreadPoolStarted':
            assert name not in names[binder] and name not in functions, name
            print(f'SDK 33: optional {name} absent as expected')
            continue
        assert name in names[binder], name
        f = functions[name]
        signature = (f['return_type'], *(p['referenced_type'] for p in f.get('parameters', [])))
        assert signature == expected, (name, signature)
        checked += 1
    print(f'PASS SDK {sdk} ARM64 reference:', checked, 'Binder helper signatures; no runtime test')


if __name__ == '__main__':
    main()
