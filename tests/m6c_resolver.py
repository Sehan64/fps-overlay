#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Compare live capabilities and raw diagnostics on the same synthetic framework JARs."""
from ctypes import CDLL, POINTER, c_char_p, c_int, c_int32
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

from m5c_resolver import FPS, ROOT, STACK, WIN, dex, replay as replay_diagnostics

ATM = 'Landroid/app/IActivityTaskManager;'
ROOT_TASK = 'Landroid/app/ActivityTaskManager$RootTaskInfo;'
OLD_STACK = 'Landroid/app/ActivityManager$StackInfo;'
QUERY = 'getFocusedRootTaskInfo'
REGISTER = ('registerTaskStackListener', [STACK], 41)
REMOVE = ('unregisterTaskStackListener', [STACK], 42)
FOCUS = ('onTaskFocusChanged', ['I', 'Z'], 1)
MOVE = ('onTaskMovedToFront', ['Landroid/app/ActivityManager$RunningTaskInfo;'], 2)
ADD_FPS = ('registerTaskFpsCallback', ['I', FPS], 41)
REMOVE_FPS = ('unregisterTaskFpsCallback', [FPS], 42)


def replay(work):
    library = work / 'resolver.so'
    subprocess.run([os.environ.get('CC', 'clang'), '-O2', '-Wall', '-Wextra', '-Werror',
                    '-DFPS_NO_MAIN', '-shared', '-fPIC', ROOT / 'resolver/fps_resolve.c',
                    '-o', library, '-ldl', '-pthread'], check=True)
    resolver = CDLL(str(library))
    live = resolver.fps_resolve_live_codes
    raw = resolver.fps_resolve_codes
    for fn in (live, raw):
        fn.argtypes = [c_char_p, POINTER(c_int32), c_int]
        fn.restype = c_int

    jar = os.fsencode(work / 'test-live.jar')
    codes = (c_int32 * 8)(*([99] * 8))
    empty = [0] * 8
    assert live(jar, codes, 8) == 7 and list(codes) == empty  # missing file

    def check(*entries, rc, expected, diagnostic=None):
        with ZipFile(os.fsdecode(jar), 'w') as archive:
            for i, blob in enumerate(entries):
                name = 'classes.dex' if i == 0 else f'classes{i+1}.dex'
                archive.writestr(name, blob, ZIP_DEFLATED if i % 2 else ZIP_STORED)
        # Reuse one buffer across scans, including raw nonzero error markers.
        assert raw(jar, codes, 8) == rc
        if diagnostic is not None:
            assert list(codes) == diagnostic, (list(codes), diagnostic)
        assert live(jar, codes, 8) == rc
        assert list(codes) == expected, (list(codes), expected)

    def atm(*methods, result=ROOT_TASK, query=43):
        return dex(ATM, [*methods, (QUERY, [], query)], returns={QUERY: result})

    win = dex(WIN, [ADD_FPS, REMOVE_FPS])
    fps = dex(FPS, [('onFpsReported', ['F'], 1)])
    tasks = atm(REGISTER, REMOVE)
    stack = dex(STACK, [FOCUS, MOVE])
    # Equal transaction numbers on different interfaces remain valid.
    full = [41, 42, 41, 42, 43, 1, 1, 2]
    focus = [0, 0, 41, 42, 43, 0, 1, 2]
    listener = [0, 0, 41, 42, 0, 0, 1, 2]
    query = [0, 0, 0, 0, 43, 0, 0, 0]
    wms = [41, 42, 0, 0, 0, 1, 0, 0]
    check(win, fps, tasks, stack, rc=0, expected=full, diagnostic=full)
    check(tasks, stack, rc=5, expected=focus, diagnostic=[-1, -1, 41, 42, 43, -1, 1, 2])
    check(dex(WIN, [('other', [], 41)]), tasks, stack, rc=6, expected=focus)
    check(win, fps, rc=5, expected=wms)
    check(tasks, rc=5, expected=query)
    check(atm(), stack, rc=6, expected=query)
    check(atm(REGISTER), stack, rc=6, expected=query)
    check(atm(REMOVE), stack, rc=6, expected=query)
    check(tasks, dex(STACK, [MOVE]), rc=6, expected=query)
    check(tasks, dex(STACK, [FOCUS]), rc=6, expected=focus[:-1] + [0])
    old = dex(ATM, [REGISTER, REMOVE, ('getFocusedStackInfo', [], 43)],
              returns={'getFocusedStackInfo': OLD_STACK})
    check(old, stack, rc=6, expected=listener)
    check(atm(REGISTER, REMOVE, result=OLD_STACK), stack, rc=6, expected=listener)
    check(win, tasks, stack, rc=5, expected=focus)
    check(dex(WIN, [ADD_FPS]), fps, tasks, stack, rc=6, expected=focus)
    check(dex(WIN, [REMOVE_FPS]), fps, tasks, stack, rc=6, expected=focus)
    check(win, fps, fps, tasks, stack, rc=6, expected=focus,
          diagnostic=[41, 42, 41, 42, 43, -2, 1, 2])
    check(win, fps, tasks, tasks, stack, rc=6, expected=wms)
    check(tasks, dex(STACK, [FOCUS, ('onTaskMovedToFront', ['I'], 2)]),
          rc=6, expected=focus[:-1] + [0])
    check(tasks, dex(STACK, [FOCUS, (MOVE[0], MOVE[1], 1)]), rc=6, expected=query)
    check(tasks, dex(STACK, [FOCUS, MOVE, ('vendor', [], 2)]), rc=6, expected=focus[:-1] + [0])
    check(atm(REGISTER, REMOVE, query=42), stack, rc=6, expected=empty)
    check(atm(REGISTER, REMOVE, ('vendor', [], 43)), stack, rc=6, expected=listener)
    for bad in (0, -1, 0x1000000):
        check(atm(REGISTER, REMOVE, query=bad), stack, rc=6, expected=listener)
    check(win, fps, tasks, stack, b'truncated', rc=7, expected=empty, diagnostic=[-1]*8)
    check(win, fps, tasks, stack, rc=0, expected=full)
    assert live(None, codes, 8) == 1 and list(codes) == empty
    assert live(jar, None, 8) == 1
    codes[:] = full
    assert live(jar, codes, 7) == 1 and list(codes) == [0]*7 + [2]
    print('PASS live resolver: independent query, listener and FPS groups, legacy stack, '
          'invalid codes, collisions, duplicate definitions and incomplete scans')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Python assertions are required')
    scratch = ROOT / 'target/m6'
    scratch.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=scratch, prefix='resolver-') as directory:
        replay_diagnostics(Path(directory))
        replay(Path(directory))
