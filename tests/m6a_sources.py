#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Replay the Android 11–17 source comparison without an Android toolchain or device."""
import argparse
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from aosp_source import ROOT, pinned

# API: expected file count, frameworks/base, frameworks/native. Never resolve moving refs.
RELEASES = {
    '30': (38, '34a1b9c951c38537ab96b69bc308f6e0884823f5', 'b8293fd0e0fdf278b0adc7315bf04fafd48b9ca7'),
    '31': (40, 'cebf5c06997b64f4e47a1611edb5f97044509d76', '3e846409f064570d19769748a3050882c29fa999'),
    '32': (40, 'cf4b54771d1781281377ef64bb6f609842f376ba', '89c808424fbce9e40c0d4e0d1920b3c64a191b7f'),
    '33': (39, 'd27f9960456403533af0a0d5d9f14cf71c9c8cf6', '2fe7eddf185ecb63223eeadc58804f9bf6cbd426'),
    '34': (39, '6e47c7075b91983ae501114425ea25e6df7690c8', 'dac2b8cba53eee8eaafeef667130d82d9e9471fc'),
    '35': (40, 'cc8bb19595c661f5cf42f330457000e643c67d1b', '9224694e64b2464dcdc03fe42740d06c08b27a88'),
    '36.0': (42, '99b01a65cc4c104933788b3143285ab6bae65827', '2827a4a16b0340ecd07c2d5a6c89991799b362bb'),
    '36.1': (42, '45034f0663f960d9ee5fb0a101a4732b71f6e2f4', 'fcbde2bcff56ca1d7bec9cabf8bdca5e288bf103'),
    '37.0': (42, '94b4c163b7dfe5ce3607f7bb8456f9573f7de57d', 'ae266dcb706d083868578cfedce381ef44488a07'),
    '37.2': (43, '008444ab4b0b846a884dcbe6de97d8d5cd4e7451', '593e3052380a5890d9c5fcefcda1e7275f6a2c01'),
}
FIXTURE = ROOT / 'tests/fixtures/m6a.sha256'
CACHE = ROOT / 'cache/m6a'


def inventory():
    files = {api: {} for api in RELEASES}
    for line in FIXTURE.read_text().splitlines():
        digest, name = line.split('  ')
        api, repo, path = name.split('/', 2)
        if (not re.fullmatch('[a-f0-9]{64}', digest) or api not in RELEASES or
                repo not in ('base', 'native') or not re.fullmatch(r'[\w./-]+', path) or
                any(part in ('', '.', '..') for part in path.split('/'))):
            raise ValueError(f'bad pin: {line}')
        # All basenames in each comparison are unique, including across repositories.
        key = Path(path).name
        if key in files[api]:
            raise ValueError(f'duplicate input: {name}')
        _, base, native = RELEASES[api]
        commit = base if repo == 'base' else native
        files[api][key] = (name, f'frameworks/{repo}/+/{commit}/{path}', digest)
    for api, entries in files.items():
        if len(entries) != RELEASES[api][0]:
            raise ValueError(f'API {api}: incomplete source inventory')
    return files


def read_source(name, source, digest, fetch):
    path = CACHE / name
    if path.resolve() != path:
        raise ValueError(f'linked cache path: {path}')
    for attempt in range(4):
        try:
            return pinned(path, source, digest, fetch).decode('utf-8')
        except HTTPError as exc:
            if attempt == 3 or (exc.code != 429 and exc.code < 500):
                raise
            time.sleep(3 * (2 ** attempt))


def compare(api, files):
    """Check selected declarations and call sites; not a general C++ or AIDL parser."""
    def check(condition, what):
        if not condition:
            raise ValueError(f'API {api}: unexpected {what}')

    def field(source, pattern):
        hits = re.findall(pattern, files[source])
        check(len(hits) == 1, f'{source}: {pattern}')
        return hits[0]

    exports = set(re.findall(r'^\s*(\w+);', files['libbinder_ndk.map.txt'], re.M))
    check({'ABinderProcess_startThreadPool', 'ABinderProcess_setThreadPoolMaxThreadCount',
           'AServiceManager_checkService', 'AParcel_getDataPosition'} <= exports, 'Binder helpers')
    size = 'AParcel_getDataSize' in exports
    pool = 'ABinderProcess_isThreadPoolStarted' in exports
    focus = field('IActivityTaskManager.aidl', r'getFocused(Stack|RootTask)Info\(\);')
    check('android.permission.READ_FRAME_BUFFER"' in files['AndroidManifest.xml'], 'shell manifest')
    wm = 'android.permission.ACCESS_FPS_COUNTER"' in files['AndroidManifest.xml']
    for src in ('IWindowManager.aidl', 'WindowManagerService.java'):
        for method in ('registerTaskFpsCallback', 'unregisterTaskFpsCallback'):
            check((f'void {method}(' in files[src]) == wm, f'{src}: {method}')

    header = files['SurfaceComposerClient.h']
    client = files['SurfaceComposerClient.cpp']
    service = files['SurfaceFlinger.cpp']
    sf = '-'
    for method in ('addFpsListener', 'removeFpsListener'):
        for src in (header, client, service):
            check((method + '(' in src) == (api != '30'), method)
    if api == '30':
        check('"--latency"' in service and 'actualPresentTime' in files['FrameTracker.cpp'] and
              'getRefreshTimestamp' in files['BufferLayer.cpp'],
              'layer timestamps')
    else:
        routes = re.findall(r'ComposerService(AIDL)?::getComposerService\(\)->(?:add|remove)FpsListener\(',
                            client)
        check(len(routes) == 2 and routes[0] == routes[1], 'SF listener routes')
        sf = routes[0] or 'legacy'
        check('oneway interface IFpsListener' in files['IFpsListener.aidl'] and
              'onFpsReported(mFrameTimeline.computeFps(layerIds))' in files['FpsReporter.cpp'] and
              'METADATA_TASK_ID' in files['Task.java'], 'task metadata or delivery')

    factory = field('SurfaceComposerClient.h', r'createFromParcel(WithoutPresence)?\(const Parcel\*')
    params = field('SurfaceComposerClient.h', r'Transaction& setBuffer\(([^;]+)\);')
    arity = str(params.count(',') + 1) + ('&' if 'ReleaseBufferCallback&' in params else '')
    if 'IInputFlinger.h' in files:
        check('void registerInputChannel(' in files['IInputFlinger.h'] and
              'void unregisterInputChannel(' in files['IInputFlinger.h'], 'channel registration')
        channel = 'pair'
    else:
        channel = field('IInputFlinger.aidl', r'(InputChannel(?:Core)?) createInputChannel\(')
        check('void removeInputChannel(' in files['IInputFlinger.aidl'], 'channel removal')
    return (f'{api:4} {len(files):5} {int(size):4} {int(pool):4} {focus:8} {int(wm):3} {sf:6} '
            f'{arity:6} {factory or "standard":15} {channel}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='download missing pinned AOSP files')
    args = parser.parse_args()
    entries = inventory()
    print('API  files size pool focus    WMS SF     buffer factory         input')
    for api, row in entries.items():
        files = {key: read_source(*pin, args.fetch) for key, pin in row.items()}
        print(compare(api, files), flush=True)
    print(f'Verified {sum(map(len, entries.values()))} files across {len(entries)} source pairs.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f'm6a: {error}')
