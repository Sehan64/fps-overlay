#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Correlate SDK 30–32 layer names with live InputDispatcher windows."""
import re

from m5r_observe import PREFIX, poll_snapshots, validate_snapshots


def _dispatcher(inputs):
    # InputDispatcher::dumpDispatchStateLocked prints RecentQueue before
    # Connections on these SDKs. A prior ANR may include a second, stale dump.
    _, header, current = inputs.partition('Input Dispatcher State:\n')
    current = current.partition('\nInput Dispatcher State at time of last ANR:\n')[0]
    windows, recent, rest = current.partition('\n  RecentQueue:')
    _, connections, tail = rest.partition('\n  Connections:')
    if (not header or not windows.startswith('  DispatchEnabled: true\n  DispatchFrozen: false\n')
            or not recent or not connections or '\n  AppSwitch:' not in tail
            or '\n  Configuration:\n    KeyRepeatDelay:' not in tail
            or '\n    KeyRepeatTimeout:' not in tail or 'Input Dispatcher State:' in current):
        raise ValueError('incomplete or inactive legacy input dispatcher')
    _, display, body = windows.partition('\n  Display: 0\n    Windows:\n')
    if not display or not re.match(r'      0: name=', body):
        raise ValueError('missing primary display windows')
    return current, re.split(r'\n  \S', body, maxsplit=1)[0].splitlines()


def _match(sdk, layers, inputs, pid=None, layer_id=None, cycle=1):
    validate_snapshots(layers, inputs)
    names = layers.splitlines()
    # Layer::setBackgroundColor appends the suffix to the parent's full
    # name. Keep the full child name in the collision and removal checks.
    if any(not re.fullmatch(r'.+#[0-9]+(?:BackgroundColorLayer)?', name) for name in names):
        raise ValueError('unrecognized legacy SurfaceFlinger list')
    current, windows = _dispatcher(inputs)
    active = [name for name in names if PREFIX in name]
    if pid is None:
        if active or PREFIX in current:
            raise ValueError('legacy trial layer, window or channel still present')
        return None

    # getUniqueLayerName appends a collision count. The process chooses a
    # new name for every cycle, and the only acceptable suffix is #0.
    name = f'{PREFIX}{pid}_{cycle}#0'
    rows = [row for row in windows if PREFIX in row]
    if active != [name] or len(rows) != 1 or current.count(PREFIX) != 1:
        raise ValueError('expected one matching layer, one primary window and no channel')
    title, *fields = rows[0].split(', ')
    if not re.fullmatch(rf"      [0-9]+: name='{name}'", title):
        raise ValueError('wrong legacy window name')
    values = dict(field.split('=', 1) for field in fields)
    expected = dict(displayId='0', portalToDisplayId='-1', visible='true',
                    ownerPid=str(pid), ownerUid='2000', touchableRegion='<empty>')
    if sdk == '30':
        # Android 11 omits the window ID entirely and prints numeric bitmasks.
        expected.update(inputFeatures='0x00000002', flags='0x00000020', hasFocus='false',
                        canReceiveKeys='false')
        if 'id' in values:
            raise ValueError('unexpected Android 11 window ID')
        found = name
    else:
        expected.update(inputFeatures='NO_INPUT_CHANNEL', flags='NOT_TOUCH_MODAL',
                        focusable='false', hasToken='false')
        if not re.fullmatch('[1-9][0-9]{0,9}', values.get('id', '')):
            raise ValueError('invalid Android 12 window ID')
        found = int(values['id'])
        if found > 0x7fffffff or sum(f', id={found}, ' in row for row in windows) != 1:
            raise ValueError('ambiguous Android 12 window ID')
    if (len(values) != len(fields) or not expected.items() <= values.items()
            or ('displayOrientation' in values) != (sdk == '32')
            or (sdk == '32' and values['displayOrientation'] not in ('0', '3', '4', '7'))):
        raise ValueError('legacy window owner, display or input mismatch')
    if layer_id is not None and layer_id != found:
        raise ValueError('legacy trial layer changed during movement or rotation')
    return found


def observer(sdk):
    if sdk not in ('30', '31', '32'):
        raise ValueError('expected SDK 30, 31 or 32')

    def observe(pid=None, layer_id=None, *, cycle=1):
        found = poll_snapshots(lambda sf, inp: _match(sdk, sf, inp, pid, layer_id, cycle))
        if pid is None:
            print(f'PASS M6g SDK {sdk} no trial layer, window or channel', flush=True)
        else:
            print(f'PASS M6g SDK {sdk} pid={pid} cycle={cycle} layer={found} '
                  'NO_INPUT_CHANNEL touchableRegion=<empty>', flush=True)
        return found

    return observe


def check_sources(fetch=False):
    import m6a_sources as sources
    from aosp_source import ROOT, pinned

    # M6a already pins all three dispatchers and Android 11's Layer.cpp.
    pins = (ROOT / 'tests/fixtures/m6g-observer.sha256').read_text().splitlines()
    extra = {path: digest for digest, path in (line.split() for line in pins)}
    layer = 'services/surfaceflinger/Layer.cpp'
    if len(pins) != 2 or set(extra) != {'31/' + layer, '32/' + layer}:
        raise ValueError('unexpected legacy observer source inventory')
    files = sources.inventory()
    for sdk in ('30', '31', '32'):
        if sdk == '30':
            code = sources.read_source(*files[sdk]['Layer.cpp'], fetch)
        else:
            key = f'{sdk}/{layer}'
            path = ROOT / 'cache/m6g' / key
            if path.resolve() != path:
                raise ValueError(f'linked cache path: {path}')
            source = f'frameworks/native/+/{sources.RELEASES[sdk][2]}/{layer}'
            code = pinned(path, source, extra[key], fetch).decode()
        dump = sources.read_source(*files[sdk]['InputDispatcher.cpp'], fetch)
        feature = 'inputFeatures=0x%08x' if sdk == '30' else 'inputFeatures=%s'
        if ('mName + "BackgroundColorLayer"' not in code or 'NO_INPUT_CHANNEL' not in code
                or 'NOT_TOUCH_MODAL' not in code or "name='%s'" not in dump or feature not in dump
                or 'touchableRegion=' not in dump or '"<empty>"' not in dump
                or ('displayOrientation=%d' in dump) != (sdk == '32')):
            raise ValueError(f'changed SDK {sdk} layer or dispatcher dump format')
    print('PASS M6g Layer and InputDispatcher source pins and dump fields')


def check_observer():
    from contextlib import redirect_stdout
    from io import StringIO
    import subprocess
    from unittest.mock import patch

    def reject(*args):
        try:
            _match(*args)
        except ValueError:
            return
        raise AssertionError('invalid legacy layer lifecycle accepted')

    # Representative fields from InputDispatcher::dumpDispatchStateLocked.
    name = 'fps_m5r_123_1#0'
    absent = 'Other#0\nOther#0BackgroundColorLayer\n'
    collision = name + 'BackgroundColorLayer\n'
    shown = absent + name + '\n'
    empty = ('Input Dispatcher State:\n  DispatchEnabled: true\n  DispatchFrozen: false\n'
             '  Display: 0\n    Windows:\n      0: name=\'Other#0\', displayId=0\n'
             '  RecentQueue: <empty>\n  Connections:\n    4: channelName=\'Other\', status=NORMAL\n'
             '  AppSwitch: not pending\n  Configuration:\n    KeyRepeatDelay: 50ms\n'
             '    KeyRepeatTimeout: 500ms\n')
    channel = empty.replace("channelName='Other'", "channelName='fps_m5r_123_1'")
    fixtures = {}
    for sdk in ('30', '31', '32'):
        row = f"      1: name='{name}', "
        display = 'displayId=0, portalToDisplayId=-1, paused=false, '
        owner = 'ownerPid=123, ownerUid=2000, dispatchingTimeout='
        if sdk == '30':
            row += (display + 'hasFocus=false, hasWallpaper=false, visible=true, canReceiveKeys=false, '
                    'flags=0x00000020, type=0x00000000, frame=[64,192][160,288], '
                    'globalScale=1.000000, windowScale=(1.000000,1.000000), '
                    'touchableRegion=<empty>, inputFeatures=0x00000002, ' + owner + '0ms')
        else:
            row += ('id=91, ' + display + 'focusable=false, hasWallpaper=false, visible=true, '
                    'alpha=1.00, flags=NOT_TOUCH_MODAL, type=UNKNOWN, frame=[64,192][160,288], '
                    'globalScale=1.000000, applicationInfo.name=, applicationInfo.token=<null>, '
                    'touchableRegion=<empty>, inputFeatures=NO_INPUT_CHANNEL, ' + owner +
                    '5000ms, trustedOverlay=false, hasToken=false, touchOcclusionMode=BLOCK_UNTRUSTED')
            if sdk == '32':
                row += ', displayOrientation=4'
        live = fixtures[sdk] = empty.replace('  RecentQueue:', row + '\n  RecentQueue:')
        old = '\nInput Dispatcher State at time of last ANR:\n' + row + '\n'
        identity = name if sdk == '30' else 91
        assert _match(sdk, absent, empty + old) is None
        assert _match(sdk, shown, live, 123) == identity
        assert _match(sdk, shown, live, 123, identity) == identity
        reject(sdk, shown, live, 123, 90)
        reject(sdk, shown, live, 123, None, 2)
        reject(sdk, shown, live, 12)
        reject(sdk, absent, live)
        reject(sdk, shown, empty)
        reject(sdk, absent + collision, empty)
        reject(sdk, shown + collision, live, 123)
        reject(sdk, absent + collision, live, 123)
        reject(sdk, absent + 'Other#0BackgroundColorLayerExtra\n', empty)
        reject(sdk, absent, channel)
        reject(sdk, absent, empty.partition('  Connections:')[0] + old)
        reject(sdk, absent, empty.replace('DispatchFrozen: false', 'DispatchFrozen: true'))
        reject(sdk, 'DUMP TIMEOUT\n', empty)
        reject(sdk, shown * 2, live, 123)
        reject(sdk, shown.rstrip(), live, 123)
        reject(sdk, shown, live + row + '\n', 123)
        reject(sdk, shown.replace('#0', '#1'), live.replace('#0', '#1'), 123)
        for key, wrong in [('ownerPid=123', 'ownerPid=12'), ('ownerUid=2000', 'ownerUid=0'),
                           ('inputFeatures=', 'inputFeatures=OTHER | '), ('Display: 0', 'Display: 1'),
                           ('visible=true', 'visible=false'), ('ownerUid=2000', 'ownerUid=0, ownerUid=2000'),
                           ('touchableRegion=<empty>', 'touchableRegion=[0,0][1,1]'),
                           ("channelName='Other'", f"channelName='{name}'")]:
            reject(sdk, shown, live.replace(key, wrong), 123)
        if sdk != '30':
            reject(sdk, shown, live.replace('NO_INPUT_CHANNEL', "'NO_INPUT_CHANNEL'"), 123)
            reject(sdk, shown, live.replace('NO_INPUT_CHANNEL', '0x00000002'), 123)
            reject(sdk, shown, live.replace('hasToken=false', 'hasToken=true'), 123)
            reject(sdk, shown, live.replace('id=91', 'id=-1'), 123)
            reject(sdk, shown, live.replace("'Other#0'", "'Other#0', id=91"), 123)

        # Interleave stale and current service snapshots at a stress barrier.
        next_name = 'fps_m5r_123_2#0'
        second = live.replace(name, next_name).replace('id=91', 'id=92')
        snapshots = [absent, empty, shown, live, absent, empty, shown.replace(name, next_name),
                     live, shown.replace(name, next_name), second, absent, empty]
        replies = [subprocess.CompletedProcess([], 0, item.encode(), b'') for item in snapshots]
        with patch('subprocess.run', side_effect=replies), patch('time.sleep'), redirect_stdout(StringIO()):
            observe = observer(sdk)
            assert observe() is None and observe(123) == identity and observe() is None
            assert observe(123, cycle=2) == (next_name if sdk == '30' else 92)
            assert observe() is None
    for sdk, live in fixtures.items():
        for other in fixtures.keys() - {sdk}:
            reject(other, shown, live, 123)
    print('PASS M6g observer SDK 30–32 layer names, child collisions, ownership, channel absence, '
          'cycle changes and removal')


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', action='store_true', help='also verify the pinned AOSP dump formats')
    parser.add_argument('--fetch', action='store_true', help='fetch missing sources and verify them')
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit('Python assertions required')
    if args.sources or args.fetch:
        check_sources(args.fetch)
    check_observer()
