#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Replay the two Android 17 transaction protocols with local ARM64 Binder parcels."""
import argparse
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import m6a_sources as sources
from android17_headers import codec, flags
from build_android17 import BUFFER, CREATE, markers
from build_backends import LIBS
from build_draw import link_inputs
from compat_manifest import describe

ROOT = sources.ROOT
OUTPUT = ROOT / 'target/m6/parcel'


def profiles(trial, revision):
    # The passive manifest also checks draw imports. Only the factory
    # markers and flag are looked up dynamically by PlatformTransaction.
    keys = markers(revision)
    expected = {key for key, value in keys.items() if value == 'found'}

    def check(code, *, sdk='37', full=revision, flag='off', symbols=expected):
        result = subprocess.run([trial, sdk, full, flag, *sorted(symbols)], timeout=5)
        if result.returncode != code:
            raise ValueError(f'unexpected native profile decision: {result}')

    check(0)
    check(4, sdk='36')
    for wrong in ('', '37.1', '37.2' if revision == '37.0' else '37.0'):
        check(4, full=wrong)
    for key in set(keys) - {CREATE, BUFFER}:
        check(4, symbols=expected ^ {key})
    if revision == '37.2':
        check(0, flag='on')
        check(4, flag='unstable')
    print(f'PASS {revision} native factory gate: SDK/minor, dynamic exports and flag checks',
          flush=True)


def replay(revision, pins, fetch):
    state = sources.read_source(*pins['TransactionState.cpp'], fetch)
    client = sources.read_source(*pins['SurfaceComposerClient.cpp'], fetch)

    def definition(code, name):
        matches = re.findall('^' + name + r'\(.*?^\}', code, re.M | re.S)
        if len(matches) != 1:
            raise ValueError(f'expected exactly one definition: {name}')
        return matches[0]

    with TemporaryDirectory(dir=OUTPUT) as tmp:
        work = Path(tmp)
        args = flags(revision, work, fetch)
        methods = [definition(state, method) for method in (
            'status_t TransactionState::readFromParcel', 'status_t TransactionState::writeToParcel',
            'void TransactionState::clear')]
        methods.append(definition(client, 'int64_t generateId'))
        (work / 'state.inc').write_text('\n'.join(methods) + '\n')
        trial = work / 'parcel'
        subprocess.run([*args, ROOT / 'tests/m6f_parcel.cpp', codec(work), '-nostdlib++',
                        '-Wl,--as-needed,-z,defs,-z,now',
                        '-Wl,--wrap=dlopen,--wrap=dlsym,--wrap=dlclose,--wrap=__system_property_get',
                        *[LIBS / f'lib{lib}.so' for lib in ('binder_ndk', 'binder', 'utils', 'c++')],
                        '-o', trial], check=True)
        _, libs, _ = describe(trial)
        if not set(libs) <= {'libbinder_ndk.so', 'libbinder.so', 'libutils.so',
                             'libc++.so', 'libc.so', 'libdl.so', 'libm.so'}:
            raise ValueError(f'unexpected local Parcel dependency: {libs}')
        subprocess.run([trial], timeout=15, check=True)
        failed = subprocess.run([trial, '--failed-destructor'], timeout=5)
        if failed.returncode != 71:
            raise ValueError('failed destructor did not terminate the child as expected')
        print(f'PASS {revision} refused 148-byte SDK 36.1 writer; failed destructor child exit=71', flush=True)
        profiles(trial, revision)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='fetch missing pinned Android sources')
    options = parser.parse_args()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    link_inputs()
    inventory = sources.inventory()
    for api in ('37.0', '37.2'):
        replay(api, inventory[api], options.fetch)
