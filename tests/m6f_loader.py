#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Run both Android 17 loaders with local property, Binder, factory and draw fixtures."""
from contextlib import chdir, redirect_stdout
from functools import partial
from io import StringIO
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from m5r_session import exchange

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from loader_bundle import ROOT, compile_elf

FIXTURE = ROOT / 'tests/m6f_loader.c'
DRAW_LOADS = ['libbinder_ndk.so', 'draw.so', 'pool', 'draw']


def check_load(work, env, mode, *, error='', expected=(), **overrides):
    """Prove that a rejected loader never reached a layer, even on failed opens."""
    loads, calls = work / 'loads', work / 'calls'
    loads.unlink(missing_ok=True)
    calls.unlink(missing_ok=True)
    result = subprocess.run([work / 'watch', work / mode], cwd=work, capture_output=True,
                            input='', text=True, timeout=6, env={**os.environ, **env, **overrides})
    stderr = f'draw: {error}\n' if error else ''
    assert (result.returncode, result.stdout, result.stderr) == (int(bool(error)), '', stderr), result
    assert (loads.read_text().splitlines() if loads.exists() else []) == list(expected), result
    if expected == DRAW_LOADS:
        # The table was queried, but a wrong variant or an input hook
        # must be rejected before the first layer is created.
        pid, = calls.read_text().splitlines()
        assert int(pid) > 0
    else:
        assert not calls.exists()


def check_draw(work, env, sdk, variant, out):
    # Use the actual host-side handshake to verify the order at both barriers.
    loads, calls = work / 'loads', work / 'calls'
    loads.unlink(missing_ok=True)
    calls.unlink(missing_ok=True)
    out.mkdir()

    def inspect(phase, pid, size):
        trace = [str(pid), 'create', 'present']
        if phase == 'moved':
            trace.append('move')
        assert size == (720, 1600) and calls.read_text().splitlines() == trace

    with chdir(work), patch.dict(os.environ, env), redirect_stdout(StringIO()):
        exchange([str(work / 'watch'), str(work / 'draw')], sdk, variant, out, inspect)
    assert loads.read_text().splitlines() == DRAW_LOADS
    assert calls.read_text().splitlines()[1:] == ['create', 'present', 'move', 'destroy_checked']


def check(work, full, variant, opposite):
    flags = ['-DFPS_ANDROID17']
    if full == '37.2':
        flags.append('-DFPS_ANDROID17_QPR2')
    for mode in ('factory', 'draw'):
        extra = ['-DFPS_FACTORY_ONLY'] if mode == 'factory' else []
        compile_elf(work / mode, '-fPIE', '-pie', '-I', ROOT / 'shim', *flags, *extra,
                    ROOT / 'probes/draw_trial.c', FIXTURE, '-Wl,--wrap=__system_property_get',
                    '-Wl,--wrap=dlopen', '-ldl')

    env = dict(M6F_SDK='37', M6F_FULL=full, M5R_CASE='success', M6F_VARIANT=str(variant))
    run = partial(check_load, work, env)
    for mode in ('factory', 'draw'):
        for minor in ('37.2' if full == '37.0' else '37.0', '', '37', '37.1', '37.02', full + 'x'):
            run(mode, error='unsupported platform', M6F_FULL=minor)
        for sdk in ('36', '38', '037'):
            run(mode, error='unsupported platform', M6F_SDK=sdk)
    run('factory', expected=['factory.so', 'factory'])
    run('factory', expected=['factory.so', 'factory'], M5R_CASE='failure',
        error='factory round trip or destruction failed')
    for other in (opposite, 2, 4):
        run('draw', error='incompatible draw-only v4 table', expected=DRAW_LOADS, M6F_VARIANT=str(other))
    run('draw', error='incompatible draw-only v4 table', expected=DRAW_LOADS, M5R_CASE='input')

    check_draw(work, env, '37', variant, work / full)
    print(f'PASS {full} loader: SDK/minor rejection before dlopen, factory success/failure, '
          f'wrong variant and input rejection, v4 variant={variant} show/move/drain', flush=True)


def main():
    if not __debug__:
        raise RuntimeError('Loader checks require Python assertions')
    directory = ROOT / 'target/m6'
    directory.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory) as tmp:
        work = Path(tmp)
        compile_elf(work / 'watch', '-fPIE', '-pie', ROOT / 'probes/transaction_watch.c')
        for kind in ('binder', 'factory', 'draw'):
            compile_elf(work / (kind + '.so'), '-shared', '-fPIC', '-I', ROOT / 'shim',
                        f'-DFIXTURE_{kind.upper()}', FIXTURE)
        check(work, '37.0', 64, 128)
        check(work, '37.2', 128, 64)


if __name__ == '__main__':
    main()
