# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Exercise the real stress handshake over pipes without a device."""
from contextlib import redirect_stdout
from io import StringIO
import sys


CHILD = """
import sys
case, receipt = sys.argv[1:]
for n in range(1, 21):
    fault = case if n == 2 else None
    if fault == 'missing':
        sys.exit(0)
    pid = 43 if fault == 'pid' else 42
    frames = 59 if fault == 'count' else 60
    width = 800 if fault == 'size' else 720
    print(f'cycle={n} pid={pid} sdk=36 variant=2 display={width}x1600 presented={frames} skipped={n}', flush=True)
    command = input()
    if fault == 'abort':
        with open(receipt, 'w') as log:
            log.write(command)
        sys.exit(1)
    if command != 'release':
        sys.exit(2)
    if fault == 'truncated':
        print('drained=2', end='')
        sys.exit(0)
    print(f'drained={1 if fault == "order" else n}', flush=True)
    if input() != 'next':
        sys.exit(3)
if case == 'extra':
    print('drained=21')
if case == 'late':
    sys.exit(17)
"""


def check_replies(work):
    from m5s_stress import exchange

    script = work / 'replay.py'
    script.write_text(CHILD)
    expected = [event for n in range(1, 21) for event in ((n, 42, (720, 1600), n), (n, 42))]
    for case, steps in [('clean', 40), ('pid', 2), ('size', 2), ('count', 2), ('missing', 2),
                        ('order', 3), ('truncated', 3), ('abort', 3), ('extra', 40), ('late', 40)]:
        out = work / ('reply-' + case)
        out.mkdir()
        receipt = out / 'receipt'
        events = []

        def inspect(n, pid, size, skipped):
            events.append((n, pid, size, skipped))
            if case == 'abort' and n == 2:
                raise RuntimeError('inspection failed')

        with redirect_stdout(StringIO()):
            try:
                exchange([sys.executable, str(script), case, str(receipt)], '36', 2, out, inspect,
                         lambda n, pid: events.append((n, pid)))
            except RuntimeError as error:
                assert case == 'abort' and str(error) == 'inspection failed' and receipt.read_text() == 'abort'
            except ValueError:
                assert case not in ('clean', 'abort'), case
            else:
                assert case == 'clean', case
        assert events == expected[:steps], case
    print('PASS M5s handshake: 20 cycles, identity, counts, drain order, missing/partial/extra replies, abort and late exit')
