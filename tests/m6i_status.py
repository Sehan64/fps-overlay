# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Offline launcher status replay. No Binder, overlay process or ADB required."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
FULL = 'presentation mode=full downgrade=none'
DRAW = 'presentation mode=draw-only downgrade=input unavailable'
TASK = 'measurement source=window_manager metric=task_fps state='
LAYER = 'measurement source=sf_latency metric=layer_fps state='
SAMPLE = 'live fps task=7 fps=60 samples=1 avg=60 min=60 max=60'
REG = 'FPS callback registered task=9 generation=2; waiting for first sample'


def replay(directory, pid):
    launcher = directory / 'fps_overlay.sh'
    shutil.copyfile(ROOT / 'scripts' / 'device_run.sh', launcher)
    log = directory / 'fps_overlay.log'
    # Stub only pidof; the launcher still checks the process's real argv[0].
    script = 'test_pid=$2; pidof() { echo "$test_pid"; }; . "$0"'
    shell = shutil.which('/system/bin/sh') or shutil.which('bash') or 'sh'

    def check(*expected):
        result = subprocess.run([shell, '-c', script,
                                 str(launcher), '--status', str(pid)],
                                check=True, text=True, stdout=subprocess.PIPE, timeout=3)
        assert result.stdout.splitlines() == [f'running pid={pid} log={log}', *expected], result.stdout

    def add(*lines):
        with log.open('a') as stream:
            print(*lines, sep='\n', file=stream)

    backend = 'backend=full abi=4'
    check()
    add(backend, SAMPLE)
    check(backend, SAMPLE)  # Legacy package logs still work.
    add(FULL, TASK + 'active', SAMPLE)
    check(backend, FULL, TASK + 'active', SAMPLE)
    warn = 'WARN draw-only: input unavailable'
    add(warn, DRAW)
    check(backend, warn, DRAW, TASK + 'active', SAMPLE)
    prefix = (backend, warn, DRAW)
    lost = TASK + 'unavailable reason=focus lost; waiting for next task'
    add(lost, 'live unavailable: focus lost; waiting for next task')
    check(*prefix, lost)
    add(TASK + 'waiting reason=first sample', REG)
    check(*prefix, TASK + 'waiting reason=first sample', REG)
    add(TASK + 'active')
    check(*prefix, TASK + 'active')  # Do not reuse the old reading.
    latest = SAMPLE.replace('task=7', 'task=9')
    add(latest)
    check(*prefix, TASK + 'active', latest)
    layer = 'live layer FPS source=sf_latency metric=layer_fps layer=4 task=9 fps=45'
    add(LAYER + 'active', layer)
    check(*prefix, LAYER + 'active', layer)
    for line in (LAYER + 'unavailable reason=idle', TASK + 'waiting reason=focus',
                 'measurement source=none metric=none state=synthetic',
                 'measurement source=none metric=none state=stress'):
        add(line, SAMPLE, layer)
        check(*prefix, line)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp).resolve()
        # Match the real argv[0] check using a local sleeping process.
        with subprocess.Popen([str(directory / 'fps-overlay'), '-S', '-c',
                               'import time; time.sleep(30)'], executable=sys.executable) as proc:
            try:
                replay(directory, proc.pid)
            finally:
                proc.terminate()
    print('PASS M6i status: independent downgrade, focus, idle, recovery, layer, synthetic and stress')
