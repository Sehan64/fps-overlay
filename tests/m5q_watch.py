# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Exercise the real M5q watchdog against local native children, without ADB."""
import os
from pathlib import Path
import re
import subprocess
import time

from m5d_device import ROOT
from loader_bundle import compile_elf


def check_watch(watch: Path, work: Path, seconds=3):
    if not __debug__:
        raise RuntimeError('Watchdog tests require Python assertions')
    child = work.resolve() / 'watch-fixture'
    compile_elf(child, '-fPIE', '-pie', ROOT / 'tests/m5q_watch.c')
    for case, code, error in [('success', 0, ''), ('failure', 17, ''),
                              ('signal', 137, 'watch signal=9\n'), ('timeout', 124, 'watch timeout\n')]:
        start = time.monotonic()
        result = subprocess.run([watch, child], text=True, capture_output=True, timeout=seconds+3,
                                env={**os.environ, 'M5Q_WATCH_CASE': case})
        elapsed = time.monotonic() - start
        match = re.fullmatch(r'success pid=([1-9][0-9]*)\n', result.stdout)
        assert match and (result.returncode, result.stderr) == (code, error), (case, result)
        if case == 'timeout':
            assert seconds - .1 <= elapsed < seconds + 2, elapsed
        try:
            os.kill(int(match[1]), 0)  # A zombie is still visible until reaped.
        except ProcessLookupError:
            continue
        raise AssertionError(f'{case}: child {match[1]} still present after watchdog exit')
    print(f'PASS watchdog: success, late failure, SIGKILL, {seconds} s timeout after EOF and reaping', flush=True)
