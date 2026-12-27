#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Exercise Android 11 rotation and restoration with no ADB commands."""
import json
from pathlib import Path
import shlex
from tempfile import TemporaryDirectory
from unittest.mock import patch

from m5t_guard import check_guard
import m5t_rotation as rotation


def check(work):
    guard = Path(__file__).resolve().with_name('m6g_guard30.sh')
    check_guard(work, guard, android11=True)
    readback = rotation.READBACK[2:]
    saved = ('1', '3')
    remote = '/fixture'
    command = rotation.guard_command(remote, saved, legacy=True)
    assert shlex.split(command) == ['exec', 'sh', '/fixture/guard.sh', *saved]
    for bad in [('1', 'null'), ('0', '-1'), ('2', '0')]:
        try:
            rotation.guard_command(remote, bad, legacy=True)
        except ValueError:
            continue
        raise AssertionError('accepted invalid saved state')

    def exchange(args, sdk, variant, out, inspect, rotate):
        assert args[-1] == command
        rotate(1)
        rotate(0)
        return 23, (720, 1600)

    for final in (saved, ('0', '1')):
        replies = ['0', *saved, '', '', '0', '0', '0', '', '0', *final]
        with patch.object(rotation, 'shell', side_effect=replies) as run, \
                patch.object(rotation, 'exchange', exchange), patch('time.sleep'):
            try:
                result = rotation.exercise('30', 256, remote, work, lambda phase, size: 'pixels', observe=lambda: None)
            except ValueError as error:
                assert final != saved and 'restoration failed' in str(error)
            else:
                assert result['restored'] and final == saved
        calls = [call.args[0] for call in run.call_args_list]
        query = ['timeout -s KILL 2 cmd activity get-current-user', *readback]
        assert calls == [*query, 'cmd window set-user-rotation lock 1', 'cmd window set-user-rotation lock 0',
                         *query, command + ' restore', *query], calls
        assert json.loads((work / 'rotation.json').read_text()) == dict(zip(readback, saved))
    print('PASS SDK 30 rotation: setters, saved settings, retry, failed restoration and no policy writes')


if __name__ == '__main__':
    with TemporaryDirectory() as temp:
        check(Path(temp))
