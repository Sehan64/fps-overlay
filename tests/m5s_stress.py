# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""M5s: capture each burst's last frame, then measure the child with no layer."""
import json

from m5c_device import shell
from m5d_device import check_maps
from m5r_observe import observe
from m5r_session import session
from m5s_resources import sample, summarize


CYCLES = 20


def exchange(command, sdk, variant, out, inspect, after):
    identity = None
    with session(command, out) as (receive, send):
        for cycle in range(1, CYCLES + 1):
            expected = (fr'cycle={cycle} pid=([1-9][0-9]*) sdk={sdk} variant={variant} '
                        r'display=([1-9][0-9]*)x([1-9][0-9]*) presented=60 skipped=([0-9]+)\n')
            pid, w, h, skipped = map(int, receive(expected.encode()).groups())
            if identity is not None and identity != (pid, w, h):
                raise ValueError('stress child or display changed')
            identity = pid, w, h
            inspect(cycle, pid, (w, h), skipped)
            send(b'release\n')
            receive(f'drained={cycle}\n'.encode())
            after(cycle, pid)
            send(b'next\n')
    return pid, (w, h)


def exercise(command, sdk, variant, child, out, capture, *, observe=observe):
    cycles, samples = [], []
    seen = set()

    def inspect(cycle, pid, size, skipped):
        if cycle in (1, CYCLES):
            if shell(f'readlink /proc/{pid}/exe') != child:
                raise ValueError('unexpected stress process')
            check_maps(pid, 'draw')
        print(f'cycle={cycle} accepted=60 skipped={skipped}', flush=True)
        pixels = capture('shown' if cycle % 2 else 'moved', size)
        layer = observe(pid, cycle=cycle)
        if layer in seen:
            raise ValueError('reused layer ID across stress cycles')
        seen.add(layer)
        cycles.append(dict(cycle=cycle, layer=layer, presented=60, skipped=skipped, pixels=pixels))

    def after(cycle, pid):
        # The child cannot allocate the next layer until this observation
        # finishes, even on a slow transport. Keep partial evidence on failure.
        observe()
        fds, pss = sample(pid)
        samples.append((fds, pss))
        cycles[-1].update(drained=True, fds=fds, pss_kib=pss)
        with (out / 'cycles.jsonl').open('a') as log:
            log.write(json.dumps(cycles[-1]) + '\n')

    try:
        pid, size = exchange(command, sdk, variant, out, inspect, after)
    finally:
        observe()
    removed = capture('removed', size)
    summary = summarize(samples)
    skipped = sum(c['skipped'] for c in cycles)
    print(f'20 × 60 drained, skips={skipped}, resources={summary}', flush=True)
    return dict(pid=pid, display=size, presented=sum(c['presented'] for c in cycles), skipped=skipped,
                drains=len(samples), resources=summary, removed=removed)
