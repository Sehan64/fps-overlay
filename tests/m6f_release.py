#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Exercise the SDK 37 draw shim and pinned libgui release paths without a compositor."""
import argparse
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import m6a_sources as sources
from compat_manifest import describe

ROOT = sources.ROOT
OUTPUT = ROOT / 'target/m6/release'


def declarations(work, pins, fetch):
    def read(name):
        return sources.read_source(*pins[name], fetch)

    header, client = read('SurfaceComposerClient.h'), read('SurfaceComposerClient.cpp')

    def extract(text, pattern):
        hits = re.findall(pattern, text, re.MULTILINE | re.DOTALL)
        if len(hits) != 1:
            raise ValueError(f'expected exactly one pinned declaration: {pattern}')
        return hits[0]

    # Compile the actual factory wrapper, setBuffer and listener operations.
    # No hand-written model of the different 37.0 and 37.2 callback tables.
    def definition(prefix, code=client):
        return extract(code, '^' + prefix + r'\(.*?^\}')

    def emit(name, *items):
        (work / name).write_text('\n'.join(items) + '\n')

    emit('callback.inc', extract(header, r'^using ReleaseBufferCallback =[^;]+;'))
    emit('listener.inc', extract(header, r'^    std::(?:unordered_map<ReleaseCallbackId, '
                                r'ReleaseBufferCallback, ReleaseBufferCallbackIdHash>|'
                                r'vector<std::pair<ReleaseCallbackId, ReleaseBufferCallback>>)'
                                r'\s+mReleaseBufferCallbacks\s+GUARDED_BY\(mMutex\);'),
         extract(header, r'^    (?:std::vector<ReleaseBufferCallback>|ReleaseBufferCallback) '
                         r'popReleaseBufferCallbackLocked\([^;]+;'))
    emit('create.inc', extract(header, r'^    sp<SurfaceControl> createSurface\([^;]+;'))
    emit('set_buffer.inc', extract(header, r'^        Transaction& setBuffer\([^;]+;'))
    emit('libgui.inc', definition('sp<SurfaceControl> SurfaceComposerClient::createSurface'),
         definition('ReleaseCallbackId BufferData::generateReleaseCallbackId', read('LayerState.cpp')),
         definition('void TransactionCompletedListener::setReleaseBufferCallback'),
         definition('void TransactionCompletedListener::onReleaseBuffer'),
         definition('(?:std::vector<ReleaseBufferCallback>|ReleaseBufferCallback) '
                    'TransactionCompletedListener::popReleaseBufferCallbackLocked'),
         definition('void SurfaceComposerClient::Transaction::setReleaseBufferCallback'),
         definition('SurfaceComposerClient::Transaction& SurfaceComposerClient::Transaction::setBuffer'))


def run(revision, pins, fetch):
    with TemporaryDirectory(dir=OUTPUT) as tmp:
        work = Path(tmp)
        declarations(work, pins, fetch)
        # Stage an unmodified copy to intercept only platform includes. The
        # production transaction factory has a separate local Parcel fixture.
        (work / 'fps_shim.cpp').write_bytes((ROOT / 'shim/fps_shim.cpp').read_bytes())
        for name in ['gui/SurfaceComposerClient.h', 'ui/DisplayState.h', 'ui/GraphicBuffer.h',
                     'android/hardware_buffer.h', 'android17_transaction.h']:
            path = work / name
            path.parent.mkdir(exist_ok=True)
            path.touch()
        exe = work / 'release'
        flags = ['-DFPS_ANDROID17_QPR2'] if revision == '37.2' else []
        subprocess.run(['clang++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-O2',
                        '-DFPS_ANDROID17', '-DFPS_DRAW_ONLY', *flags, '-I', work, '-I', ROOT / 'shim',
                        ROOT / 'tests/m6f_release.cpp', '-o', exe], check=True)
        _, libs, _ = describe(exe)
        if set(libs) - {'libc++_shared.so', 'libc.so', 'libdl.so', 'libm.so'}:
            raise ValueError(f'unexpected platform dependency: {libs}')
        subprocess.run([exe], timeout=10, check=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='fetch missing M6a source pins')
    args = parser.parse_args()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    inventory = sources.inventory()
    for api in ('37.0', '37.2'):
        run(api, inventory[api], args.fetch)
