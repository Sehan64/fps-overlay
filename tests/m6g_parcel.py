#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Replay SDK 30–32 transaction codecs on local ARM64 Binder without libgui."""
import argparse
import errno
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import m6a_sources as sources
from build_backends import BIN, LIBS, ROOT
from build_draw import link_inputs
from build_legacy import TABLE, markers
from compat_manifest import describe
from legacy_headers import flags

OUTPUT = ROOT / 'target/m6/parcel'


def definitions(source, *names):
    parts = []
    for name in names:
        matches = re.findall('^' + re.escape(name) + r'\(.*?^\}', source, re.M | re.S)
        if len(matches) != 1:
            raise ValueError(f'expected one definition of {name}')
        parts.append(matches[0])
    return '\n'.join(parts) + '\n'


def codec(work, sdk, pins, fetch):
    def source(name):
        return sources.read_source(*pins[name], fetch)

    # Rebuild the methods verbatim in a local namespace. Only the empty
    # collection case is supported. No host compositor code may run here.
    header = source('SurfaceComposerClient.h')
    fields = re.findall(r'class Transaction : public Parcelable \{.*?protected:\n(.*?)'
                        r'        int mStatus = NO_ERROR;', header, re.S)
    if len(fields) != 1:
        raise ValueError('unexpected Transaction declaration')
    (work / 'fields.inc').write_text(fields[0])
    client = source('SurfaceComposerClient.cpp')
    layer = source('LayerState.cpp')
    result = 'void' if sdk == '30' else 'status_t'
    commands = definitions(layer, 'void InputWindowCommands::clear',
                           result + ' InputWindowCommands::read', result + ' InputWindowCommands::write')
    (work / 'commands.inc').write_text(commands)
    body = ''
    if sdk != '30':
        (work / 'timeline.inc').write_text(definitions(source('FrameTimelineInfo.cpp'),
            'status_t FrameTimelineInfo::write', 'status_t FrameTimelineInfo::read',
            'void FrameTimelineInfo::clear'))
        constructor = re.findall(r'^std::atomic<uint32_t> SurfaceComposerClient::Transaction::idCounter = 1;\n+'
                                 r'SurfaceComposerClient::Transaction::Transaction\(\) \{.*?^\}',
                                 client, re.M | re.S)
        if len(constructor) != 1:
            raise ValueError('unexpected transaction ID constructor')
        body += constructor[0] + '\n'
        body += definitions(client, 'int64_t SurfaceComposerClient::Transaction::generateId')
    body += definitions(client,
        'std::unique_ptr<SurfaceComposerClient::Transaction>\nSurfaceComposerClient::Transaction::createFromParcel',
        'status_t SurfaceComposerClient::Transaction::readFromParcel',
        'status_t SurfaceComposerClient::Transaction::writeToParcel',
        'void SurfaceComposerClient::Transaction::clear')
    (work / 'methods.inc').write_text(body)


def declarations(work, args, sdk):
    # Compile the positive method markers against this SDK's own headers.
    obj = work / 'api.o'
    subprocess.run([*args, '-DFPS_MARKER_PROBE', '-c', ROOT / 'tests/m6g_parcel.cpp', '-o', obj],
                   check=True)
    names = subprocess.check_output([BIN / 'llvm-nm', '-uj', obj], text=True).splitlines()
    actual = {name for name in names if 'SurfaceComposerClient' in name}
    expected = {key for key, value in markers(sdk).items() if value == 'found'} - {TABLE}
    if actual != expected:
        raise ValueError(f'SDK {sdk} mismatched method symbols: {actual ^ expected}')


def profiles(trial, sdk):
    keys = markers(sdk)
    expected = {key for key, value in keys.items() if value == 'found'}

    def check(code, *, target=sdk, full='', symbols=expected):
        result = subprocess.run([trial, target, full, *sorted(symbols)], timeout=5)
        if result.returncode != code:
            raise ValueError(f'unexpected native profile decision: {result}')

    check(0)
    check(0, full=f'{sdk}.0')
    for wrong in ('', '30', '31', '32', '33', '36', sdk + '0'):
        if wrong != sdk:
            check(4, target=wrong)
    for wrong in (sdk, sdk + '.1', sdk + '.00', '33.0'):
        check(4, full=wrong)
    for key in keys:
        check(4, symbols=expected ^ {key})
    print(f'PASS SDK {sdk} version checks, all eight export markers and isolated terminal failures', flush=True)


def replay(sdk, pins, fetch):
    with TemporaryDirectory(dir=OUTPUT) as tmp:
        work = Path(tmp)
        args = [*flags(sdk, work, fetch), '-I', work]
        declarations(work, args, sdk)
        codec(work, sdk, pins, fetch)
        trial = work / 'parcel'
        subprocess.run([*args, ROOT / 'tests/m6g_parcel.cpp', '-nostdlib++',
                        '-Wl,--as-needed,-z,defs,-z,now',
                        '-Wl,--wrap=dlopen,--wrap=dlsym,--wrap=dlclose,--wrap=__system_property_get',
                        *[LIBS / f'lib{lib}.so' for lib in ('binder', 'utils', 'log', 'c++')],
                        '-o', trial], check=True)
        _, libs, imports = describe(trial)
        allowed = {'libbinder.so', 'libutils.so', 'liblog.so', 'libc++.so',
                   'libc.so', 'libdl.so', 'libm.so'}
        if not {'libbinder.so'} <= set(libs) <= allowed or any('AParcel' in n for n, _, _ in imports):
            raise ValueError(f'unexpected Parcel dependencies: {libs}')
        subprocess.run([trial], check=True, timeout=15)
        for mode, code in [('--failed-destructor', 71), ('--foreign-table', errno.EPROTO)]:
            result = subprocess.run([trial, mode], timeout=5)
            if result.returncode != code:
                raise ValueError(f'unexpected child result: {result}')
        profiles(trial, sdk)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='fetch missing pinned Android sources')
    options = parser.parse_args()
    for key, required in [('ro.build.version.sdk', '36'), ('ro.product.cpu.abi', 'arm64-v8a')]:
        if subprocess.check_output(['getprop', key], text=True, timeout=5).strip() != required:
            raise ValueError('local Parcel replay requires an ARM64 SDK 36 host')
    OUTPUT.mkdir(parents=True, exist_ok=True)
    link_inputs(binder_ndk=False)
    inventory = sources.inventory()
    for api in ('30', '31', '32'):
        replay(api, inventory[api], options.fetch)
