# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""M5t: move a single submitted buffer through two display rotations."""
import json
import re
import shlex
import time

from m5c_device import shell
from m5d_device import check_maps
from m5r_observe import observe
from m5r_session import session


READBACK = ('cmd window user-rotation', 'cmd window fixed-to-user-rotation',
            'cmd settings --user 0 get system accelerometer_rotation',
            'cmd settings --user 0 get system user_rotation')


def snapshot(readback=READBACK):
    # Check the actual timeout syntax used by the device-side guard as well.
    if shell('timeout -s KILL 2 cmd activity get-current-user') != '0':
        raise ValueError('rotation trial requires Android user 0')
    return tuple(shell(command) for command in readback)


def guard_command(directory, saved, *, legacy=False):
    if legacy:
        auto, user = saved
        if auto not in ('0', '1') or user not in ('0', '1', '2', '3'):
            raise ValueError('unsupported Android 11 rotation settings: ' + repr(saved))
        return shlex.join(['exec', 'sh', directory + '/guard.sh', *saved])
    rotation, policy, auto, user = saved
    if (not re.fullmatch(r'lock [0-3]|free', rotation)
            or policy not in ('default', 'enabled', 'disabled', 'enabled_if_no_auto_rotation')
            or auto not in ('0', '1') or user not in ('0', '1', '2', '3')):
        raise ValueError('unsupported rotation settings: ' + repr(saved))
    return shlex.join(['exec', 'sh', directory + '/guard.sh', *saved])


def verify_restored(guard, saved, readback=READBACK):
    # The guard already ran on child exit. Retry just its restore block if
    # the framework did not apply all four writes, then require full readback.
    if snapshot(readback) != saved:
        shell(guard + ' restore')
        time.sleep(.3)
        if (actual := snapshot(readback)) != saved:
            raise ValueError(f'rotation restoration failed: expected {saved}, got {actual}')
    print('PASS M5t restored:', saved, flush=True)


def exchange(command, sdk, variant, out, inspect, rotate):
    # Four device-side restore commands have an individual two-second limit.
    with session(command, out, cleanup_seconds=8) as (receive, send):
        pattern = (fr'shown pid=([1-9][0-9]*) sdk={sdk} variant={variant} '
                   r'display=([1-9][0-9]*)x([1-9][0-9]*)\n')
        pid, w, h = map(int, receive(pattern.encode()).groups())
        if w < 384 or h < 640 or w >= h:
            raise ValueError('invalid initial portrait display')
        inspect(0, pid, (w, h))
        for angle, token, width, height in [(1, b'landscape\n', h, w), (0, b'portrait\n', w, h)]:
            rotate(angle)
            send(token)
            reply = (f'rotated orientation={angle} display={width}x{height} '
                     f'pos={width-160},{height-256}\n')
            receive(reply.encode())
            inspect(angle, pid, (width, height))
        send(b'finish\n')
        receive(b'drained\n', final=True)
    return pid, (w, h)


def exercise(sdk, variant, directory, out, capture, *, observe=observe):
    # Android 11 has setters only. Never change a policy we cannot read back.
    android11 = sdk == '30'
    readback = READBACK[2:] if android11 else READBACK
    saved = snapshot(readback)
    guard = guard_command(directory, saved, legacy=android11)
    (out / 'rotation.json').write_text(json.dumps(dict(zip(readback, saved)), indent=2) + '\n')
    layer = None
    frames = []

    def inspect(angle, pid, size):
        nonlocal layer
        if shell(f'readlink /proc/{pid}/exe') != directory + '/trial':
            raise ValueError('unexpected rotation process')
        check_maps(pid, 'draw')
        if frames:
            time.sleep(.4)  # Let the window manager's rotation animation settle.
        pixels = capture('landscape' if angle else 'moved', size)
        layer = observe(pid, layer)
        frames.append(dict(orientation=angle, display=size, layer=layer, pixels=pixels))

    def rotate(angle):
        if android11:
            shell(f'cmd window set-user-rotation lock {angle}')
            return
        if angle == 1:
            shell('cmd window fixed-to-user-rotation enabled')
        shell(f'cmd window user-rotation lock {angle}')

    try:
        pid, size = exchange(['adb', 'shell', '-T', guard], sdk, variant, out, inspect, rotate)
    finally:
        try:
            verify_restored(guard, saved, readback)
        finally:
            observe()
    removed = capture('removed', size)
    return dict(pid=pid, frames=frames, drained=True, restored=True, removed=removed)


def check_settings():
    from contextlib import redirect_stdout
    from io import StringIO
    from unittest.mock import patch

    saved = ('lock 0', 'default', '0', '0')
    changed = ('lock 1', 'enabled', '0', '1')
    guard = guard_command('/fixture', saved)
    assert shlex.split(guard) == ['exec', 'sh', '/fixture/guard.sh', *saved]
    for index, invalid in enumerate(['lock 4', 'unknown', 'null', '-1']):
        bad = list(saved)
        bad[index] = invalid
        try:
            guard_command('/fixture', bad)
        except ValueError:
            continue
        raise AssertionError('invalid rotation settings accepted')
    for final in (saved, changed):
        with patch(__name__ + '.shell', side_effect=['0', *changed, '', '0', *final]) as run, \
                patch('time.sleep'), redirect_stdout(StringIO()):
            try:
                verify_restored(guard, saved)
            except ValueError:
                assert final == changed
            else:
                assert final == saved
            assert run.call_args_list[5].args == (guard + ' restore',) and run.call_count == 11
    print('PASS M5t settings: validated snapshot, retry after mismatch and failure on missing restoration')
