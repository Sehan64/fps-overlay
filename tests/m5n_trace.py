# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Classify native callback lifetimes from a completed M5n process trace."""
from dataclasses import dataclass, field
import math
import re

DRAIN_MS = 1500
SPACING_MS = 400
TAIL_MS = 2500


@dataclass
class Registration:
    task: int
    start: int = 0
    removed: int = 0
    released: int | None = None
    samples: list[tuple[int, float]] = field(default_factory=list)


def parse(text, tasks):
    lines = text.splitlines()
    if not tasks or any(type(t) is not int or t <= 0 for t in tasks):
        raise ValueError('expected positive task IDs')
    if len(lines) < 2 or not re.fullmatch(r'ready [1-9][0-9]*', lines[0]):
        raise ValueError('missing probe PID')
    end = re.fullmatch(r'finish ([0-9]+)', lines[-1])
    if not end:
        raise ValueError('missing probe finish timestamp')
    finish = int(end[1])
    regs = [Registration(task) for task in tasks]
    # Only control events are serial. A callback can be logged before its
    # registration reply, or its destruction before unregister returns.
    step = 0
    previous = 0
    for line in lines[1:-1]:
        event = re.fullmatch(r'(register|remove|released|sample) ([0-9]+) ([0-9]+) ([0-9]+)'
                             r'(?: ([0-9eE+.-]+))?', line)
        if not event or (event[1] == 'sample') != (event[5] is not None):
            raise ValueError(f'invalid callback event: {line}')
        kind = event[1]
        gen, task, ms = map(int, event.group(2, 3, 4))
        if not 1 <= gen <= len(regs) or task != regs[gen - 1].task or ms > finish:
            raise ValueError(f'unexpected task, generation or timestamp: {line}')
        reg = regs[gen - 1]
        if kind == 'sample':
            fps = float(event[5])
            if not math.isfinite(fps):
                raise ValueError(f'invalid FPS: {line}')
            reg.samples.append((ms, fps))
        elif kind == 'released':
            if reg.released is not None:
                raise ValueError(f'duplicate release: {line}')
            reg.released = ms
        else:
            if gen != step // 2 + 1 or kind != ('register', 'remove')[step % 2] or ms < previous:
                raise ValueError(f'out-of-order registration: {line}')
            if kind == 'register':
                reg.start = ms
            else:
                reg.removed = ms
            previous = ms
            step += 1
    if step != 2 * len(regs):
        raise ValueError('incomplete registration sequence')
    for reg in regs:
        end_ms = reg.released if reg.released is not None else finish
        if end_ms < reg.start or any(not reg.start <= t <= end_ms for t, _ in reg.samples):
            raise ValueError('event outside callback lifetime')
    return regs, finish


def spaced(times):
    return len(times) >= 2 and max(times) - min(times) >= SPACING_MS


def analyze(text: str, tasks: list[int]) -> tuple[str, list[str]]:
    """Use monotonic callback-entry times, never stdout order or unregister alone."""
    regs, finish = parse(text, tasks)
    tail = finish - regs[-1].removed
    enough = tail >= TAIL_MS
    clean = True
    persistent = False
    summaries = []
    for gen, reg in enumerate(regs, 1):
        active = [(ms, fps) for ms, fps in reg.samples if ms < reg.removed]
        positive = sum(fps > 0 for _, fps in active)
        late = [ms for ms, _ in reg.samples if ms > reg.removed + DRAIN_MS]
        drain = len(reg.samples) - len(active) - len(late)
        clean &= reg.released is not None and not late
        enough &= positive > 0
        prior = [old for old in regs[:gen - 1] if old.task == reg.task]
        summary = (f'generation={gen} task={reg.task} active={len(active)} positive={positive} '
                   f'drain={drain} late={len(late)} released={int(reg.released is not None)}')
        if prior:
            cutoff = prior[-1].removed + DRAIN_MS
            fresh = [ms for ms, _ in active if ms > cutoff]
            repeated = spaced(fresh)
            enough &= repeated
            summary += f' fresh={len(fresh)} spaced={int(repeated)}'
            # Keep retired sources distinct: one stray event from each of
            # two callbacks is not repeated delivery from either callback.
            for old in prior:
                stale = [ms for ms, _ in old.samples if reg.start <= ms < reg.removed and ms > cutoff]
                if repeated and spaced(stale) and min(stale) <= max(fresh) and min(fresh) <= max(stale):
                    persistent = True
        summaries.append(summary)
    summaries[-1] += f' tail_ms={tail}'
    if not enough:
        return 'inconclusive', summaries
    if persistent:
        return 'persistent', summaries
    return 'clean' if clean else 'inconclusive', summaries
