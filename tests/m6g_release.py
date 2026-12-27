#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Compile legacy retirement against pinned libgui and SurfaceFlinger release paths."""
import argparse
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import m6a_sources as sources
from compat_manifest import describe

ROOT = sources.ROOT
OUTPUT = ROOT / 'target/m6/legacy-release'


def declarations(work, api, pins, fetch):
    def read(name):
        return sources.read_source(*pins[name], fetch)

    header = read('SurfaceComposerClient.h')
    client = read('SurfaceComposerClient.cpp')
    layer = read('BufferStateLayer.cpp')

    def fragment(code, pattern):
        matches = re.findall(pattern, code, re.MULTILINE | re.DOTALL)
        if len(matches) != 1:
            raise ValueError(f'API {api}, expected exactly one match for {pattern}')
        return matches[0]

    def function(prefix, code=client):
        return fragment(code, '^' + prefix + r'\(.*?^\}')

    def emit(name, *blocks):
        (work / name).write_text('\n'.join(blocks) + '\n')

    callback = fragment(header, r'^struct SurfaceControlStats \{.*?^\};')
    aliases = ['TransactionCompletedCallbackTakesContext', 'TransactionCompletedCallback']
    methods = ['setBuffer', 'addTransactionCompletedCallback']
    tx = 'SurfaceComposerClient::Transaction'
    bodies = [function(tx + '& ' + tx + '::setBuffer')]
    display = [function('void BufferStateLayer::onLayerDisplayed', layer)]
    complete = function('void TransactionCompletedListener::onTransactionCompleted')
    latch = function('status_t BufferStateLayer::updateTexImage', layer)
    emit('latch.inc', fragment(latch, r'^    for \(auto& handle : mDrawingState\.callbackHandles\) \{.*?^    \}'))
    if api != '30':
        aliases.append('ReleaseBufferCallback')
        methods.append('setFrameNumber')
        bodies += [function(tx + '& ' + tx + '::setFrameNumber'),
                   function('void ' + tx + '::removeReleaseBufferCallback'),
                   function('void ' + tx + '::setReleaseBufferCallback'),
                   function('void TransactionCompletedListener::setReleaseBufferCallback'),
                   function('void TransactionCompletedListener::removeReleaseBufferCallback'),
                   function('void TransactionCompletedListener::onReleaseBuffer'),
                   function('ReleaseBufferCallback TransactionCompletedListener::popReleaseBufferCallbackLocked'),
                   function('void callReleaseBufferCallback', layer)]
        display.append(function('status_t BufferStateLayer::addReleaseFence', layer))
        previous = function('void BufferStateLayer::releasePendingBuffer', layer)
        emit('previous.inc', fragment(previous, r'^    for \(auto& handle : mDrawingState\.callbackHandles\) \{.*?^    \}'))
        complete = complete.split('// handle on complete callbacks', 1)[1]

    # Translate a single callback ID. This includes the inline previous-ID
    # dispatch on 31/32 and the differing SurfaceControlStats constructors.
    emit('dispatch.inc', fragment(complete,
         r'^            std::vector<SurfaceControlStats> surfaceControlStats;.*?surfaceControlStats\);'))
    emit('callback.inc', callback, *(fragment(header, '^using ' + name + ' =[^;]+;') for name in aliases))
    emit('transaction.inc', *(fragment(header, '^        Transaction& ' + name + r'\([^;]+;') for name in methods))
    emit('libgui.inc', *bodies)
    emit('display.inc', *display)


def run(api, pins, fetch):
    with TemporaryDirectory(dir=OUTPUT) as temp:
        work = Path(temp)
        declarations(work, api, pins, fetch)
        exe = work / 'release'
        subprocess.run(['clang++', '-std=c++20', '-O2', '-Wall', '-Wextra', '-Werror',
                        f'-DFPS_LEGACY={api}', '-DFPS_DRAW_ONLY', '-I', work, '-I', ROOT / 'shim',
                        ROOT / 'tests/m6g_release.cpp', '-o', exe], check=True)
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
    for sdk in ('30', '31', '32'):
        run(sdk, inventory[sdk], args.fetch)
