# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Verify rotation barriers and failure handling over real pipes, without ADB."""
from contextlib import redirect_stdout
from io import StringIO
import sys


def _child(case, receipt):
    replies = ['shown pid=42 sdk=36 variant=2 display=720x1600',
               'rotated orientation=1 display=1600x720 pos=1440,464',
               'rotated orientation=0 display=720x1600 pos=560,1344']
    for name, step, old, new in [('variant', 0, 'variant=2', 'variant=1'),
                                 ('angle', 1, 'orientation=1', 'orientation=3'),
                                 ('size', 1, '1600x720', '720x1600'),
                                 ('move', 1, '1440,464', '560,1344'),
                                 ('return', 2, '560,1344', '560,1343')]:
        if case == name:
            replies[step] = replies[step].replace(old, new)
    with open(receipt, 'w') as log:
        for line, expected in zip(replies, ['landscape', 'portrait', 'finish']):
            print(line, flush=True)
            command = input()
            print(command, file=log, flush=True)
            if command != expected:
                return 1
    if case == 'truncated':
        print('drained', end='')
    else:
        print('drained')
    if case == 'extra':
        print('drained')
    return 17 if case == 'late' else 0


def check_replies(work):
    from m5t_rotation import exchange

    expected = [(0, 42, (720, 1600)), 1, (1, 42, (1600, 720)), 0, (0, 42, (720, 1600))]
    for case, steps in [('clean', 5), ('variant', 0), ('angle', 2), ('size', 2), ('move', 2),
                        ('return', 4), ('abort', 3), ('truncated', 5), ('extra', 5), ('late', 5)]:
        out = work / ('rotation-' + case)
        out.mkdir()
        receipt = out / 'commands'
        events = []

        def inspect(orientation, pid, size):
            events.append((orientation, pid, size))
            if case == 'abort' and orientation == 1:
                raise RuntimeError('observation failed')

        with redirect_stdout(StringIO()):
            try:
                exchange([sys.executable, __file__, case, str(receipt)], '36', 2, out, inspect, events.append)
            except RuntimeError as error:
                assert case == 'abort' and str(error) == 'observation failed'
                assert receipt.read_text().splitlines() == ['landscape', 'abort']
            except ValueError:
                assert case not in ('clean', 'abort'), case
            else:
                assert case == 'clean', case
        assert events == expected[:steps], case
    print('PASS M5t handshake: rotation order, orientation, dimensions, position, abort, drain and late exit')


if __name__ == '__main__':
    sys.exit(_child(*sys.argv[1:]))
