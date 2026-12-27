# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Compare the watched native stress child's replies with independent DSO observations."""
import os
from pathlib import Path
import shutil
import subprocess
import time

from m5d_device import ROOT
from loader_bundle import compile_elf


def check_native(watch: Path, trial: Path, work: Path):
    if not __debug__:
        raise RuntimeError('Native stress checks require Python assertions')
    child = work / 'trial'
    shutil.copy(trial, child)
    compile_elf(work / 'draw.so', '-shared', '-fPIC', '-I', ROOT / 'shim', ROOT / 'tests/m5s_fixture.c')
    trace = work / 'calls'

    def check(case, replies, commands='release\nnext\n' * 20):
        trace.unlink(missing_ok=True)
        start = time.monotonic()
        result = subprocess.run([watch, child], cwd=work, capture_output=True, text=True,
                                input=commands, timeout=7, env={**os.environ, 'M5S_CASE': case})
        elapsed = time.monotonic() - start
        if case == 'success':
            assert result.returncode == 0 and not result.stderr, result
        else:
            assert result.returncode == 1 and result.stderr, (case, result)
        pid, *checked = trace.read_text().splitlines()
        expected, lines = [], []
        for cycle in range(1, 21):
            skips = 1 if cycle % 2 else 2
            expected.append(f'{cycle} 60 {skips}')
            lines += [f'cycle={cycle} pid={pid} sdk=36 variant=2 display=720x1600 presented=60 skipped={skips}\n',
                      f'drained={cycle}\n']
        assert result.stdout == ''.join(lines[:replies]), (case, result)
        if case == 'stuck':
            assert 2.9 <= elapsed < 6 and len(checked) == 1, (elapsed, checked)
            cycle, accepted, skips = map(int, checked[0].split())
            assert (cycle, accepted) == (1, 0) and skips > 1, checked
        elif case == 'present':
            assert checked == expected[:2] + ['3 12 1'], checked
        else:
            assert checked == expected[:(replies + 1) // 2], (case, checked)

    check('success', 40)
    check('eof', 1, '')
    check('eof', 2, 'release\n')
    check('present', 4)
    check('drain', 39)
    check('stuck', 0)
    print('PASS M5s native: 1200 accepted, 30 retries, 20 checked drains, EOF, failed present, '
          'final drain failure and persistent skips bounded', flush=True)
