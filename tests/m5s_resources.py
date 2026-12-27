# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Measure the same native child after each checked layer drain."""
import re
import subprocess
import time


def sample(pid):
    if type(pid) is not int or pid <= 0:
        raise ValueError('invalid stress PID')
    deadline = time.monotonic() + 5

    def read(*args):
        result = subprocess.run(['adb', 'shell', *args], timeout=max(.01, deadline - time.monotonic()),
                                capture_output=True, text=True, check=True)
        if result.stderr or 'DUMP TIMEOUT' in result.stdout or 'Permission Denial' in result.stdout:
            raise ValueError(f'failed {args[0]} for pid={pid}')
        return result.stdout

    # No shell pipeline: wc could turn a failed ls into a plausible count.
    entries = read('ls', '-1', f'/proc/{pid}/fd').splitlines()
    if not entries or len(entries) != len(set(entries)) or any(not re.fullmatch('[0-9]+', x) for x in entries):
        raise ValueError(f'invalid FD list for pid={pid}')
    for attempt in range(3):
        if attempt:
            time.sleep(.1)
        mem = read('dumpsys', '-t', '2', 'meminfo', '-s', str(pid))
        owners = re.findall(r'MEMINFO in pid ([0-9]+)\b', mem)
        totals = re.findall(r'^\s*TOTAL PSS:[ \t]+([0-9]+)(?=\s|$)', mem, re.M)
        if (owners and owners != [str(pid)]) or len(totals) > 1:
            raise ValueError(f'ambiguous memory report for pid={pid}')
        if totals and int(totals[0]) > 0:
            print(f'pid={pid} fds={len(entries)} pss_kib={totals[0]}', flush=True)
            return len(entries), int(totals[0])
    raise ValueError(f'missing PSS for pid={pid}')


def summarize(samples):
    if len(samples) != 20 or any(len(row) != 2 or any(type(x) is not int or x <= 0 for x in row)
                                for row in samples):
        raise ValueError('need 20 positive FD and PSS samples')
    # M5e thresholds, now applied at every post-drain barrier from cycle 5.
    fds, pss = zip(*samples[4:])
    growth = pss[-1] - pss[0]
    if max(fds) - min(fds) > 3 or growth > 2048:
        raise ValueError(f'warm resource limits exceeded: fds={min(fds)}..{max(fds)}, PSS change={growth} KiB')
    return dict(warm_cycles=[5, 20], fd_min=min(fds), fd_max=max(fds), fd_delta=fds[-1] - fds[0],
                pss_min_kib=min(pss), pss_max_kib=max(pss), pss_delta_kib=growth)


def check_resources():
    from contextlib import redirect_stdout
    from io import StringIO
    from unittest.mock import patch

    def output(text):
        return subprocess.CompletedProcess([], 0, text, '')

    fds = output('0\n1\n2\n7\n')
    mem = output('** MEMINFO in pid 12 [trial] **\n   TOTAL PSS:   1352    TOTAL RSS:   3204\n')
    with patch.object(subprocess, 'run', side_effect=[fds, output(''), mem]), redirect_stdout(StringIO()):
        assert sample(12) == (4, 1352)
    rows = [(50, 1)] * 4 + [(20, 1000)] * 15 + [(23, 3048)]
    assert summarize(rows)['pss_delta_kib'] == 2048
    for fn, arg in [(sample, 13), (summarize, rows[:-1]), (summarize, [(1, 0)] + rows[1:]),
                    (summarize, rows[:-1] + [(24, 1000)]), (summarize, rows[:-1] + [(20, 3049)])]:
        with patch.object(subprocess, 'run', side_effect=[fds, mem]):
            try:
                fn(arg)
            except ValueError:
                continue
            raise AssertionError('invalid resource evidence accepted')
    print('PASS M5s resources: PID, PSS retry, warmup, incomplete samples and FD/PSS limits')
