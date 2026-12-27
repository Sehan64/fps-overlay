#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Repeat same-process graphics cycles on an awake Android 16 phone."""
import io
import re
import shlex
import subprocess
import sys
import time

from m5c_device import staging
from m5d_device import BACKENDS, OUTPUT, ROOT, VARIANTS, check_maps, cleanup, install, shell


def check_blue(run, bounds, prefix):
    from PIL import Image

    raw = subprocess.check_output(['adb', 'exec-out', 'screencap', '-p'], timeout=10)
    image = Image.open(io.BytesIO(raw)).convert('RGB')
    w, h, x, y = bounds
    # Retain only the interior of the solid color diagnostic frame.
    crop = image.crop((x + 4, y + 4, x + w - 4, y + h - 4))
    count, color = max(crop.getcolors(crop.width * crop.height))
    assert count > crop.width * crop.height * .98 and color[2] >= 245 and max(color[:2]) < 10, color
    out = ROOT / 'cache' / f'{prefix}-{run}.png'
    out.parent.mkdir(exist_ok=True)
    crop.save(out)
    print('adb exec-out screencap -p exit=0', image.size, out.relative_to(ROOT), color, count)


def stress(program, mode, prefix='m5e'):
    # On wireless adb the last screenshot and /proc reads can outlive a
    # two-second hold. Keep the process alive for the entire sample.
    hold = 4
    args = f' --stats --stress-frames 60 --stress-runs 20 --hold-secs {hold} --verbose'
    if mode == 'qpr2':
        args += ' --experimental'
    elif mode == 'draw':
        program = 'env FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 ' + program
    cmd = ['adb', 'shell', f'timeout {20 * hold + 50} ' + program + args]
    print('$', shlex.join(cmd), flush=True)
    pid = None
    samples = []
    runs = 0
    skipped = 0
    lines = []
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) as proc:
        try:
            for line in proc.stdout:
                print(line, end='', flush=True)
                lines.append(line)
                if m := re.search(r'shimVersion=4 pid=(\d+)', line):
                    pid = pid or int(m[1])
                    assert pid == int(m[1])
                if m := re.search(r'buffer=(\d+)x(\d+) pos=\((\d+),(\d+)\)', line):
                    bounds = tuple(map(int, m.groups()))
                if m := re.fullmatch(r'stress presented=60 skipped=(\d+) finalColor=blue\n', line):
                    runs += 1
                    skipped += int(m[1])
                # Touch is attached after the burst. Sample the steady layer,
                # after the short-lived dispatcher inspection has finished.
                if line.startswith('event loop hold=') and runs in (1, 5, 10, 15, 20):
                    time.sleep(0.08)
                    if runs in (1, 20):
                        check_blue(mode + str(runs), bounds, prefix)
                    count = int(shell(f'ls /proc/{pid}/fd | wc -l'))
                    for _ in range(3):
                        mem = shell(f'dumpsys meminfo -s {pid} | sed -n "/TOTAL PSS:/p"')
                        if match := re.search(r'TOTAL PSS:\s+(\d+)', mem):
                            break
                        time.sleep(0.1)
                    else:
                        raise AssertionError(f'missing PSS for {pid}')
                    pss = int(match[1])
                    samples.append((count, pss))
                    check_maps(pid, mode)
        finally:
            if proc.poll() is None and sys.exc_info()[0]:
                # Closing the local adb handle alone can leave the remote
                # overlay alive. Only signal this exact staged executable.
                if pid and shell(f'readlink /proc/{pid}/exe') == program.split()[-1]:
                    shell(f'kill -TERM {pid}')
                else:
                    proc.terminate()
            rc = proc.wait(timeout=5)
            print(f'exit={rc}')
    log = ''.join(lines)
    assert rc == 0 and runs == 20 and len(samples) == 5 and 'FAIL' not in log and 'incomplete' not in log
    assert log.count('probe backend=') == 1 and f'backend={mode} abi=4' in log
    assert log.count(f'event loop hold={hold}s input=true') == (20 if mode == 'full' else 0)
    assert re.findall(r'stress run=(\d+)/20 detached=true drained=true', log) == list(map(str, range(1, 21)))
    # Compare warm measurements; tolerate transient callbacks and PSS accounting noise.
    fds, pss = zip(*samples[1:])
    assert max(fds) - min(fds) <= 3 and pss[-1] <= pss[0] + 2048, samples
    print(f'PASS {mode} pid={pid} 20x60 drained, retries={skipped}, (FD, PSS KiB)={samples}')


def main():
    assert sys.argv[1:] in (['draw'], ['full'], ['qpr2'])
    mode = sys.argv[1]
    cleanup()
    for command in ('id', 'getenforce', 'getconf PAGE_SIZE', 'getprop ro.build.fingerprint',
                    'wm size', 'wm density', 'cmd window user-rotation'):
        shell(command)
    sdk = shell('getprop ro.build.version.sdk_full')
    assert sdk == ('36.1' if mode == 'qpr2' else '36.0')
    with staging('m5e', ('fps-overlay', 'gate', 'qpr2.so'), after=cleanup) as directory:
        program = directory + '/fps-overlay'
        gate, lib = directory + '/gate', directory + '/qpr2.so'
        if mode == 'draw':
            install(ROOT / 'target/qpr2-gate', gate)
            install(BACKENDS / VARIANTS[4], lib)
            assert 'entry refused activation' in shell(gate + ' ' + lib)
        install(OUTPUT, program)
        compat = shell(program + ' --compat')
        assert 'qpr2=true' in compat and 'sdk_full=' + sdk in compat and 'binderPoolStarts=0' in compat
        stress(program, mode)


if __name__ == '__main__':
    main()
