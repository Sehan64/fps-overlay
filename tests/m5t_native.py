# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Verify native rotation handshakes against a simulated display without ADB."""
import os
from pathlib import Path
import shutil
import subprocess
import time

from m5d_device import ROOT
from loader_bundle import compile_elf


def check_native(watch: Path, trial: Path, work: Path):
    if not __debug__:
        raise RuntimeError('Native rotation checks require Python assertions')
    child = work / 'trial'
    shutil.copy(trial, child)
    compile_elf(work / 'draw.so', '-shared', '-fPIC', '-DFPS_DRAW_ROTATION', '-I', ROOT / 'shim',
                ROOT / 'tests/m5r_fixture.c')
    trace = work / 'calls'
    shown = ['create', 'present']
    landscape = shown + ['stale-portrait', 'landscape', 'move-landscape']
    portrait = landscape + ['stale-landscape', 'portrait', 'move']

    def check(case, replies, calls, commands='landscape\nportrait\nfinish\n'):
        trace.unlink(missing_ok=True)
        start = time.monotonic()
        result = subprocess.run([watch, child], cwd=work, capture_output=True, text=True,
                                input=commands, timeout=8, env={**os.environ, 'M5R_CASE': case})
        elapsed = time.monotonic() - start
        pid, *observed = trace.read_text().splitlines()
        assert observed == calls + ['destroy_checked'], (case, observed, result)
        lines = [f'shown pid={pid} sdk=36 variant=2 display=720x1600\n',
                 'rotated orientation=1 display=1600x720 pos=1440,464\n',
                 'rotated orientation=0 display=720x1600 pos=560,1344\n', 'drained\n']
        assert result.stdout == ''.join(lines[:replies]), (case, result)
        if case == 'success':
            assert result.returncode == 0 and not result.stderr, result
        else:
            assert result.returncode == 1 and result.stderr, (case, result)
        if case == 'timeout':
            assert 3.9 <= elapsed < 7, elapsed

    check('success', 4, portrait)
    check('wrong', 1, landscape[:-1])
    check('size-change', 2, portrait[:-1])
    check('read', 1, shown + ['stale-portrait'])
    check('outbound', 1, landscape)
    check('move', 2, portrait)
    check('abort', 1, shown, 'abort\n')
    check('eof', 2, landscape, 'landscape\n')
    check('abort', 3, portrait, 'landscape\nportrait\nabort\n')
    check('drain', 3, portrait)
    check('timeout', 1, shown + ['stale-portrait'])
    print('PASS M5t native: single submit, two moves, stale samples, wrong orientation/size, '
          'display/move failures, abort, EOF, failed drain and bounded rotation timeout', flush=True)
