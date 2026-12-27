#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Replay the pinned InputFlinger channel contracts on a local ARM64 Binder."""
import argparse
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import m6a_sources as sources
from build_backends import BIN, LIBS, ROOT, platform_flags
from build_draw import link_inputs
from compat_manifest import describe

OUTPUT = ROOT / 'target/m6/channel'


def extract(source, pattern):
    hits = re.findall(pattern, source, re.S | re.M)
    if len(hits) != 1:
        raise ValueError(f'expected one definition: {pattern}')
    return hits[0] + '\n'


def generate(work, source):
    # Only the two channel methods are exercised. Use inert declarations for
    # unrelated imports, retaining their methods so ordinals cannot slide.
    interface = source('IInputFlinger.aidl')
    inputs = {'android.os.IInputFlinger': interface}
    for name in re.findall(r'^import ([\w.]+);', interface, re.M):
        package, _, kind = name.rpartition('.')
        if name == 'android.os.InputChannelCore':
            inputs[name] = source('InputChannelCore.aidl')
        elif name == 'android.InputChannel':
            inputs[name] = 'package android; parcelable InputChannel cpp_header "custom.h";'
        elif kind in ('InputWindowInfo', 'WindowInfo', 'FocusRequest'):
            inputs[name] = f'package {package}; parcelable {kind} {{ int unused; }}'
        elif kind == 'ISetInputWindowsListener':
            inputs[name] = f'package {package}; interface {kind} {{}}'
        else:
            raise ValueError(f'unrecognized dependency {name}')
    args = []
    for name, text in inputs.items():
        path = work / (name.replace('.', '/') + '.aidl')
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        if name != 'android.InputChannel':
            args.append(path)
    subprocess.run(['aidl', '--lang=cpp', f'--out={work}', f'--header_out={work}',
                    f'-I{work}', *args], check=True)
    return ''.join(f'#include "{p.relative_to(work)}"\n' for p in sorted(work.rglob('*.cpp')))


def prepare(work, api, pins, fetch):
    def source(name):
        return sources.read_source(*pins[name], fetch)

    transport = source('InputTransport.cpp')
    manager = source('InputManager.cpp')
    dispatcher = source('InputDispatcher.cpp')
    suffix = all(f'name + " ({kind})"' in transport for kind in ('client', 'server'))
    direct = all(f'out{kind}Channel = InputChannel::create(name,' in transport
                 for kind in ('Client', 'Server'))
    if suffix == direct or 'socketpair(AF_UNIX, SOCK_SEQPACKET,' not in transport:
        raise ValueError(f'{api}: unexpected channel creation')
    legacy = api == '30'
    custom = 'InputChannelCore.aidl' not in pins
    if legacy:
        binder = source('IInputFlinger.cpp')
        if ('"android.input.IInputFlinger"' not in binder or
                'mLooper->removeFd(inputChannel->getFd());' not in dispatcher or
                'mConnectionsByFd[fd] = connection;' not in dispatcher or
                'InputManager::unregisterInputChannel' not in manager):
            raise ValueError('unexpected API 30 registration or watch behavior')
        (work / 'ordinals.inc').write_text(extract(source('IInputFlinger.h'), r'    enum \{.*?^    \};'))
        (work / 'cases.inc').write_text(extract(binder, r'^    case REGISTER_INPUT_CHANNEL_TRANSACTION:.*?'
                                                r'case UNREGISTER_INPUT_CHANNEL_TRANSACTION:.*?^    }'))
        methods = extract(transport, r'^status_t InputChannel::write\(.*?^}')
        methods += extract(transport, r'^sp<InputChannel> InputChannel::read\(.*?^}')
        code = ''
    else:
        code = generate(work, source)
        if 'mDispatcher->removeInputChannel(connectionToken);' not in manager:
            raise ValueError(f'{api}: unexpected removal token')
        if custom:
            if '(*channel)->copyTo(*outChannel);' not in manager:
                raise ValueError(f'{api}: unexpected client copy')
            methods = extract(transport, r'^void InputChannel::copyTo\(.*?^}')
            for verb in ('writeToParcel', 'readFromParcel'):
                methods += extract(transport, rf'^status_t InputChannel::{verb}\(.*?^}}')
        else:
            if 'EX_SECURITY' not in manager or 'InputChannel::moveChannel(' not in manager:
                raise ValueError(f'{api}: unexpected client move or denial')
            methods = extract(transport, r'^void InputChannel::moveChannel\(.*?^}')
    (work / 'methods.inc').write_text(methods)
    (work / 'stubs.inc').write_text(code)
    (work / 'custom.h').write_text('#pragma once\n// InputChannel precedes stubs.inc.\n')
    family = 30 if legacy else 31 if custom else 35
    # Reuse the executable only when every extracted method and every generated
    # definition agrees. Generated AIDL banners include temporary source paths.
    def contents(path):
        return re.sub(r'^/\*.*?\*/\s*', '', path.read_text(), count=1, flags=re.S)

    compiled = tuple((p.relative_to(work), contents(p)) for p in sorted(work.rglob('*'))
                     if p.suffix in ('.cpp', '.h', '.inc'))
    return (family, compiled), suffix


def compile_trial(work, family):
    trial = work / 'replay'
    flags = platform_flags(BIN / 'aarch64-linux-android36-clang++', strict=True)
    subprocess.run([*flags, '-O0', '-I', ROOT / 'shim', '-I', work, f'-DFAMILY={family}',
                    ROOT / 'tests/m6h_channel.cpp', '-nostdlib++', '-Wl,--as-needed,-z,defs,-z,now',
                    *[LIBS / f'lib{lib}.so' for lib in ('binder', 'utils', 'log', 'c++')],
                    '-o', trial], check=True)
    _, libs, imports = describe(trial)
    allowed = {'libbinder.so', 'libutils.so', 'liblog.so', 'libc++.so', 'libc.so', 'libdl.so', 'libm.so'}
    if not {'libbinder.so'} <= set(libs) <= allowed or any('ServiceManager' in n for n, _, _ in imports):
        raise ValueError(f'unexpected dependencies or service lookup: {libs}')
    return trial


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='fetch missing pinned Android sources')
    options = parser.parse_args()
    for key, required in [('ro.build.version.sdk', '36'), ('ro.product.cpu.abi', 'arm64-v8a')]:
        if subprocess.check_output(['getprop', key], text=True, timeout=5).strip() != required:
            raise ValueError('local Parcel replay requires an ARM64 SDK 36 host')
    OUTPUT.mkdir(parents=True, exist_ok=True)
    link_inputs(binder_ndk=False)
    with TemporaryDirectory(dir=OUTPUT) as tmp:
        trials = {}
        for api, pins in sources.inventory().items():
            work = Path(tmp) / api
            work.mkdir()
            signature, suffix = prepare(work, api, pins, options.fetch)
            if signature not in trials:
                trials[signature] = compile_trial(work, signature[0])
            subprocess.run([trials[signature], api, str(int(suffix))], check=True, timeout=10)
