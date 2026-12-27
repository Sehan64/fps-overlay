# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Exercise the watched native draw trial with a temporary DSO and no compositor."""
import os
from pathlib import Path
import shutil
import subprocess

from m5d_device import ROOT
from m5r_session import exchange
from loader_bundle import compile_elf


def check_native(watch: Path, trial: Path, work: Path):
    if not __debug__:
        raise RuntimeError('Native trial checks require Python assertions')
    child = work / 'trial'
    shutil.copy(trial, child)
    compile_elf(work / 'draw.so', '-shared', '-fPIC', '-I', ROOT / 'shim', ROOT / 'tests/m5r_fixture.c')
    trace = work / 'calls'

    def check(case, commands='move\nfinish\n', *, replies=0, calls=()):
        trace.unlink(missing_ok=True)
        result = subprocess.run([watch, child], cwd=work, capture_output=True, text=True,
                                input=commands, timeout=6, env={**os.environ, 'M5R_CASE': case})
        assert trace.exists(), (case, result)
        pid, *observed = trace.read_text().splitlines()
        assert observed == list(calls), (case, observed, result)
        lines = [f'shown pid={pid} sdk=36 variant=2 display=720x1600\n', 'moved\n', 'drained\n']
        assert result.stdout == ''.join(lines[:replies]), (case, result)
        if case == 'success':
            assert result.returncode == 0 and not result.stderr, result
        else:
            # A crash, fixture assertion (111) or watchdog error isn't a clean rejection.
            assert result.returncode == 1 and result.stderr.startswith('draw: '), (case, result)

    shown = ('create', 'present', 'destroy_checked')
    moved = ('create', 'present', 'move', 'destroy_checked')
    check('success', replies=3, calls=moved)
    for case in ('abi', 'size', 'variant', 'input', 'unchecked', 'rotated'):
        check(case)
    check('present', calls=shown)
    check('skipped', calls=shown)
    check('move', replies=1, calls=moved)
    check('drain', replies=2, calls=moved)
    check('eof', '', replies=1, calls=shown)
    check('eof', 'move\n', replies=2, calls=moved)
    check('truncated', 'move', replies=1, calls=shown)
    print('PASS native draw fixture: pixels, move, API rejection, portrait gate, EOF, skip, failed present/move/drain, '
          'exactly one checked teardown per layer', flush=True)
    check_replies(work)


def check_replies(work):
    """Even clean exit and valid prefixes cannot stand in for a complete reply."""
    from contextlib import redirect_stdout
    from io import StringIO
    import sys

    script = """
import sys
print('shown pid=42 sdk=36 variant=2 display=720x1600', flush=True)
assert input() == 'move'
print('moved', flush=True)
assert input() == 'finish'
"""
    for name, end in [('clean', "print('drained')"), ('partial', "print('drain', end='')"),
                      ('late', "print('drained'); sys.exit(17)"), ('extra', "print('drained'); print('extra')")]:
        out = work / name
        out.mkdir()
        phases = []
        with redirect_stdout(StringIO()):
            try:
                size = exchange([sys.executable, '-c', script + end], '36', 2, out,
                                lambda phase, pid, size: phases.append((phase, pid, size)))
            except ValueError:
                assert name != 'clean', name
            else:
                assert name == 'clean' and size == (720, 1600), name
        assert phases == [(phase, 42, (720, 1600)) for phase in ('shown', 'moved')]
    print('PASS M5r handshake: ordered barriers, partial/trailing replies and failure after drain', flush=True)
