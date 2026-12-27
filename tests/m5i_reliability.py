#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Inject presentation failures in a temporary full backend on the Infinix."""
from pathlib import Path
from tempfile import TemporaryDirectory

from device_profile import INFINIX
from m5c_device import ROOT, check_log, install, shell, staging
from m5d_device import LAUNCHER, cleanup, compile_backend
from m5f_device import package


def fixture(work):
    shim = (ROOT / 'shim/fps_shim.cpp').read_text()
    marker = 'if (!L || !rgba_premult) return -1;'
    assert shim.count(marker) == 1
    # Always allow the 8x8 probe. Only affect the production-sized layer.
    injected = '''
    if (L->w > 8) {
        const char* test = getenv("M5I_CASE");
        static int calls = 0;
        ++calls;
        if (!test) abort();
        if (!strcmp(test, "late") && calls == 2) return -12;
        if (!strcmp(test, "delayed") && calls <= 200) return 1;
        if ((!strcmp(test, "before") && calls == 1) ||
            (!strcmp(test, "during") && calls == 2)) {
            raise(SIGTERM);
            return 1;
        }
    }'''
    src = work / 'fixture.cpp'
    src.write_text('#include <signal.h>\n' + shim.replace(marker, marker + injected))
    full = compile_backend(work, 1, source=src).read_bytes()
    return package(work, 'present', LAUNCHER.read_bytes(), full)


def run(program, state):
    def launch(case, flags, expect=0):
        log = shell(f'M5I_CASE={case} {program} --state {state} --x 40.25 --y 300.75 ' + flags,
                    expect=expect)
        assert 'backend=full abi=4' in log and 'WARN state save failed:' not in log
        cleanup()
        return log

    shell(f'echo 47.5 314 > {state}')
    for case, total in [('before', 0), ('during', 1)]:
        log = launch(case, '--stress-frames 60 --stress-runs 2')
        assert f'loop done presented={total} ' in log and 'exiting cleanly' in log
        assert not any(msg in log for msg in ('stress incomplete', 'stress run=', 'finalColor=',
                                              'WARN first present', 'input attached'))
        assert shell('cat ' + state) == ('47.5 314' if total == 0 else '40.25 300.75')
    print('PASS SIGTERM before first frame and during burst; no false success or state loss')

    shell('rm ' + state)
    log = launch('late', '--synthetic --stress-frames 1 --stress-runs 2 --hold-secs 2', expect=1)
    assert 'graphics test unavailable: present: rc=-12' in log and 'stress run=' not in log
    assert shell('cat ' + state) == '40.25 300.75'
    print('PASS fatal redraw fails the test and saves fractional state')

    log = launch('late', '--verbose --hold-secs 4')
    check_log(log)
    assert 'input attached' in log and log.count('WARN terminal: present: rc=-12') == 1
    before, terminal = log.split('fps-overlay terminal pid=')
    assert 'FPS callback registered' in before and 'live fps task=' in terminal
    assert 'already initialized' not in log
    print('PASS runtime downgrade preserves Binder session and emits terminal FPS')

    log = launch('delayed', '--synthetic --hold-secs 2')
    assert 'skipped=200 ' in log and log.count('input attached') == 1 and 'dispatcher=verified' in log
    print('PASS delayed first frame attaches exactly one verified channel')


if __name__ == '__main__':
    INFINIX.preflight()
    cleanup()
    with TemporaryDirectory(dir=ROOT / 'target') as tmp:
        binary = fixture(Path(tmp))
        with staging('m5i', ('fps-overlay', 'state'), after=cleanup) as directory:
            install(binary, directory + '/fps-overlay')
            run(directory + '/fps-overlay', directory + '/state')
