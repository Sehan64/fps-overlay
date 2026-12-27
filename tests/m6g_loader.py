#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Exercise the watched Android 11, 12 and 12L runners without a compositor."""
import errno
from functools import partial
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from m6f_loader import DRAW_LOADS, FIXTURE, check_draw, check_load
from build_legacy import REVISIONS
from loader_bundle import ROOT, compile_elf

MODES = {'factory': ['-DFPS_FACTORY_ONLY'], 'draw': [],
         'stress': ['-DFPS_DRAW_STRESS'], 'rotation': ['-DFPS_DRAW_ROTATION']}


def exercise(work, env, mode, *, fail_drain=False):
    loads, calls = work / 'loads', work / 'calls'
    loads.unlink(missing_ok=True)
    calls.unlink(missing_ok=True)
    case = 'drain' if fail_drain else 'success'
    commands = 'release\nnext\n' * 20 if mode == 'stress' else 'landscape\nportrait\nfinish\n'
    result = subprocess.run([work / 'watch', work / mode], cwd=work, text=True, capture_output=True,
                            input=commands, timeout=6,
                            env={**os.environ, **env, 'M5R_CASE': case, 'M5S_CASE': case})
    error = f'draw: destroy_checked rc={-errno.ETIMEDOUT}\n' if fail_drain else ''
    assert (result.returncode, result.stderr) == (int(fail_drain), error), result
    assert loads.read_text().splitlines() == DRAW_LOADS
    pid, *events = calls.read_text().splitlines()
    assert int(pid) > 0
    display = f"pid={pid} sdk={env['M6F_SDK']} variant={env['M6F_VARIANT']} display=720x1600"
    if mode == 'stress':
        replies, expected = [], []
        for cycle in range(1, 21):
            skips = 1 if cycle % 2 else 2
            expected.append(f'{cycle} 60 {skips}')
            replies += [f'cycle={cycle} {display} presented=60 skipped={skips}', f'drained={cycle}']
    else:
        replies = [f'shown {display}', 'rotated orientation=1 display=1600x720 pos=1440,464',
                   'rotated orientation=0 display=720x1600 pos=560,1344', 'drained']
        expected = ['create', 'present', 'stale-portrait', 'landscape', 'move-landscape',
                    'stale-landscape', 'portrait', 'move', 'destroy_checked']
    assert events == expected, events
    # A failed final drain must never be reported as a successful barrier.
    if fail_drain:
        replies.pop()
    assert result.stdout == ''.join(line + '\n' for line in replies), result


def check(work, sdk, variant):
    compile_elf(work / 'watch', '-fPIE', '-pie', ROOT / 'probes/transaction_watch.c', api=30)
    flags = ['-I', ROOT / 'shim', f'-DFPS_LEGACY={sdk}']

    def fixture(name, *extra):
        compile_elf(work / (name + '.so'), '-shared', '-fPIC', *flags, *extra,
                    f'-DFIXTURE_{name.upper()}', FIXTURE, api=30)

    env = dict(M6F_SDK=sdk, M6F_FULL='', M5R_CASE='success', M5S_CASE='success', M6F_VARIANT=str(variant))
    for mode, extra in MODES.items():
        compile_elf(work / mode, '-fPIE', '-pie', *flags, *extra, ROOT / 'probes/draw_trial.c',
                    FIXTURE, '-Wl,--wrap=__system_property_get', '-Wl,--wrap=dlopen', '-ldl', api=30)
        run = partial(check_load, work, env, mode)
        for other in ('', '29', '30', '31', '32', '33', '36', '37', '0' + sdk, sdk + '0'):
            if other != sdk:
                run(error='unsupported platform', M6F_SDK=other)
        for minor in (sdk, sdk + '.1', sdk + '.00', sdk + '.0x', '36.0', '37.2'):
            run(error='unsupported platform', M6F_FULL=minor)

        if mode == 'factory':
            fixture('factory')
            run(expected=['factory.so', 'factory'])
            run(expected=['factory.so', 'factory'], M6F_FULL=sdk + '.0')
            run(error='factory round trip or destruction failed', expected=['factory.so', 'factory'],
                M5R_CASE='failure')
            continue

        if mode == 'draw':
            # First the Binder fixture is absent, then the draw DSO exports
            # only the factory. Neither failure may start a pool or a layer.
            run(error='Binder pool unavailable', expected=DRAW_LOADS[:1])
            fixture('binder')
            shutil.copyfile(work / 'factory.so', work / 'draw.so')
            run(error='missing fps_backend_v4', expected=DRAW_LOADS[:2])
        fixture('draw', *extra)
        reject = partial(run, error='incompatible draw-only v4 table', expected=DRAW_LOADS)
        for other in (0, 1, 2, 4, 8, 16, 32, 64, 128, *REVISIONS.values()):
            if other != variant:
                reject(M6F_VARIANT=str(other))
        if mode == 'draw':
            for case in ('abi', 'size', 'input', 'unchecked'):
                reject(M5R_CASE=case)
            check_draw(work, env, sdk, variant, work / 'missing-full')
            check_draw(work, dict(env, M6F_FULL=sdk + '.0'), sdk, variant, work / 'exact-full')
        else:
            exercise(work, env, mode)
            exercise(work, env, mode, fail_drain=True)
    print(f'PASS SDK {sdk} variant {variant} pre-load SDK/minor checks on four runners, '
          'factory and DSO failures, v4 checks, movement, 20 stress cycles and rotation', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Loader checks require Python assertions')
    directory = ROOT / 'target/m6'
    directory.mkdir(parents=True, exist_ok=True)
    for api, tag in REVISIONS.items():
        with TemporaryDirectory(dir=directory) as tmp:
            check(Path(tmp), api, tag)
