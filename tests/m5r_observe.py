# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""M5r: correlate the native trial's layer with the live dispatcher snapshot."""
import re
import subprocess
import time

PREFIX = 'fps_m5r_'


def validate_snapshots(layers, inputs):
    # Never publish the dumps: both contain names of unrelated apps.
    errors = ('Permission Denial', 'SecurityException', 'DUMP TIMEOUT',
              'Dumping without lock after timeout:', '\0')
    for dump in (layers, inputs):
        if not dump.endswith('\n') or any(error in dump for error in errors):
            raise ValueError('failed or truncated dumpsys snapshot')


def _match(layers, inputs, pid, layer_id):
    validate_snapshots(layers, inputs)
    # Android 13 prints plain names. Recent releases wrap each layer and
    # append state fields after the sequence number.
    matches = []
    for row in layers.splitlines():
        wrapped = re.fullmatch(r'RequestedLayerState\{(.+#\d+)(?: .*)?\}', row)
        name = wrapped[1] if wrapped else row
        if not re.fullmatch(r'.+#\d+', name):
            raise ValueError('unrecognized SurfaceFlinger layer list')
        if PREFIX in row:
            matches.append(name)
    dispatch = inputs.partition('Input Dispatcher State:\n')[2]
    header, _, body = dispatch.partition('\n    Windows:')
    windows, _, rest = body.partition('\n  Connections:')
    connections, end, _ = rest.partition('\n  RecentQueue:')
    status = {line.strip() for line in header.splitlines()}
    if not end or not {'DispatchEnabled: true', 'DispatchFrozen: false'} <= status:
        raise ValueError('incomplete or inactive input dispatcher')
    wins = [row.strip() for row in windows.splitlines() if PREFIX in row]
    if pid is None:
        if matches or wins or PREFIX in connections:
            raise ValueError('trial layer, window or input channel still present')
        return None
    if len(matches) != 1 or len(wins) != 1 or PREFIX in connections:
        raise ValueError('expected one trial layer, one window and no input channel')
    name, _, number = matches[0].rpartition('#')
    if name != PREFIX + str(pid):
        raise ValueError('unexpected trial layer name')
    found = int(number)
    if layer_id is not None and layer_id != found:
        raise ValueError('layer replaced during move')
    title, *fields = wins[0].split(', ')
    expected = {f'id={found}', f'ownerPid={pid}', 'inputConfig=NO_INPUT_CHANNEL', 'touchableRegion=<empty>'}
    if not re.fullmatch(rf'\d+: name={name}#{found}', title) or not expected <= set(fields):
        raise ValueError('dispatcher identity, input config or region mismatch')
    return found


def poll_snapshots(match):
    """Wait for both independently updated services, under one deadline."""
    deadline = time.monotonic() + 5

    def dump(*args):
        result = subprocess.run(['adb', 'shell', 'dumpsys', '-t', '2', *args], capture_output=True,
                                timeout=max(.01, deadline - time.monotonic()), check=True)
        if result.stderr:
            raise ValueError('dumpsys reported an error')
        return result.stdout.decode(errors='replace')

    delays = iter((.08, .2, .4))
    while True:
        try:
            return match(dump('SurfaceFlinger', '--list'), dump('input'))
        except ValueError:
            delay = next(delays, None)
            if delay is None or time.monotonic() + delay >= deadline:
                raise
            time.sleep(delay)


def observe(pid=None, layer_id=None, *, cycle=1):
    # SDK 33+ uses a unique layer sequence number across cycles.
    found = poll_snapshots(lambda layers, inputs: _match(layers, inputs, pid, layer_id))
    if pid is None:
        print('PASS M5r: no trial layer, dispatcher window or channel', flush=True)
    else:
        print(f'PASS M5r: {PREFIX}{pid}#{found} ownerPid={pid} NO_INPUT_CHANNEL touchableRegion=<empty>',
              flush=True)
    return found


def check_observer():
    surface = 'fps_m5r_123#99\n'
    window = ('\n      0: name=fps_m5r_123#99, id=99, inputConfig=NO_INPUT_CHANNEL, '
              'touchableRegion=<empty>, ownerPid=123, ownerUid=2000')
    base = ('Input Dispatcher State:\n  DispatchEnabled: true\n  DispatchFrozen: false\n'
            '    Windows:\n  Connections:\n  RecentQueue: length=10\n')
    live = base.replace('Windows:', 'Windows:' + window)
    channel = base.replace('Connections:', "Connections:\n    4: channelName='fps_m5r_123', status=NORMAL")
    assert _match('Other#8\n', base, None, None) is None
    assert _match(surface, live, 123, None) == 99
    assert _match('RequestedLayerState{fps_m5r_123#99 z=2000000}\n', live, 123, 99) == 99
    for sf, inp, pid in [
        ('', base, None), ('bad\n', base, None), ('Other#8\n', base.split('  Recent')[0], None),
        (surface, base, None), ('Other#8\n', live, None), ('Other#8\n', channel, None),
        (surface * 2, live, 123), (surface, live, 12), (surface, live.replace('123,', '12,'), 123),
        (surface, live.replace('<empty>', '[0,0][2,2]'), 123), (surface, live.replace('NO_', ''), 123),
        (surface.replace('99', '98'), live.replace('99', '98'), 123),
    ]:
        try:
            _match(sf, inp, pid, 99)
        except ValueError:
            continue
        raise AssertionError('accepted invalid M5r lifecycle evidence')
    print('PASS M5r observer: exact layer ID, owner, empty region, channel absence and removal')
