# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Replay terminal and callback checks for completed M5u stages without a device."""
import math
from pathlib import Path
import re

from m5c_device import check_log
from m5h_device import check_fps_methods
from m5j_device import ANDROID13_GUI, ARTIFACTS, LOOKUPS, SET_BUFFER_14, SET_BUFFER_15, gui_lookups
from m5n_trace import analyze
from m5u_reports import _report, _text


def _passive(out, sdk, identity):
    fingerprint, page, full = identity
    fields = [item.split('=', 1) for item in _text(out / 'compat.txt').split()]
    expected = dict(mode='passive', sdk=sdk, sdk_full=full, fingerprint=fingerprint,
                    page=str(page), qualified='false', package='1', abi='4', full='true',
                    draw='true', qpr2='true', binderPoolStarts='0', activeChecks='none')
    if len(fields) != len(expected) or dict(fields) != expected:
        raise ValueError('inconsistent passive package identity or policy')

    # Missing graphics exports are a valid finding for this stage. The resolver
    # and library identities must still agree across the three passive scans.
    libraries = {}
    resolver = None
    for name in ARTIFACTS:
        report = _report(out / f'{name}.json', schema=2, uid=2000, abi='arm64-v8a',
                         fingerprint=fingerprint, page_size=page, sdk=sdk)
        check_fps_methods(report, require_all_methods=False)
        current = (report['resolver_rc'], report['methods'])
        if type(current[0]) is not int or (resolver is not None and resolver != current):
            raise ValueError('inconsistent resolver results')
        resolver = current
        if not report['libraries']:
            raise ValueError(f'missing passive libraries: {name}')
        incomplete = False
        for lib, entry in report['libraries'].items():
            if not entry['status'] or libraries.setdefault(lib, entry) != entry:
                raise ValueError(f'inconsistent passive library: {lib}')
            incomplete |= entry['status'] != 'ok'
        if not isinstance(report['imports'], list) or not report['imports']:
            raise ValueError(f'missing passive imports: {name}')
        for entry in report['imports']:
            providers = entry['providers']
            if (not isinstance(entry['name'], str) or not entry['name'] or not isinstance(entry['version'], str)
                    or type(entry['weak']) is not bool
                    or not isinstance(providers, list) or len(set(providers)) != len(providers)
                    or any(report['libraries'][lib]['status'] != 'ok' for lib in providers)):
                raise ValueError(f'invalid passive import: {name}')
            allowed = ('unknown',) if incomplete else ('absent', 'version_mismatch')
            if providers:
                allowed = ('found',) if len(providers) == 1 else ('multiple',)
            if entry['status'] not in allowed:
                raise ValueError(f'inconsistent import providers: {name}')
    gui = libraries['libgui.so']['build_id']
    gui_lookups(_report(out / 'transaction.json'), gui, LOOKUPS)
    if sdk in ('33', '34'):
        gui_lookups(_report(out / 'buffer.json'), gui, {SET_BUFFER_14, SET_BUFFER_15})
    if sdk == '33':
        gui_lookups(_report(out / 'android13.json'), gui, set(ANDROID13_GUI.values()))


def _samples(log):
    # Explicit terminal mode may briefly switch away from an idle Home before
    # its first sample. Validate each sample against the active registration.
    active = None
    count = 0
    first = []
    for line in log.splitlines():
        if event := re.match(r'FPS callback registered task=(\d+) generation=([1-9]\d*);', line):
            if active is not None:
                raise ValueError('overlapping FPS registrations')
            active = event.groups()
            count = 0
        elif event := re.fullmatch(r'FPS callback unregistered task=(\d+) generation=(\d+)', line):
            if active != event.groups():
                raise ValueError('unmatched FPS removal')
            active = None
        elif line.startswith('live fps '):
            sample = re.fullmatch(r'live fps task=(\d+) fps=(\d+) samples=(\d+) '
                                  r'avg=(\d+) min=(\d+) max=(\d+)', line)
            if not sample or not active or sample[1] != active[0] or int(sample[3]) != count + 1:
                raise ValueError('unexpected FPS sample or counter')
            count += 1
            if count == 1:
                if not sample[2] == sample[4] == sample[5] == sample[6]:
                    raise ValueError('FPS statistics did not reset')
                first.append(active[0])
    if active is not None or not first:
        raise ValueError('incomplete FPS registration or missing sample')
    return first


def _terminal(out, sdk, identity):
    _passive(out, sdk, identity)
    fingerprint, _, full = identity
    fallback = f'WARN terminal: policy: no qualified backend for SDK {sdk} full={full} ({fingerprint})'
    for name in ('default', 'terminal'):
        libs = _text(out / f'{name}.maps')
        if 'libbinder_ndk.so' not in libs or re.search(r'lib(artd?|android_runtime|gui)[.]so', libs):
            raise ValueError(f'unexpected process maps: {name}')
        log = _text(out / f'{name}.log')
        tasks = check_log(log, stack='stack listener registered' in log)
        if (not re.search(r'^fps-overlay terminal pid=[1-9][0-9]* binderPoolStarts=1$', log, re.M)
                or re.search(r'backend=|parentPoolStarts=|input attached|shimVersion=', log)
                or not log.endswith('terminal exiting cleanly\n')):
            raise ValueError(f'invalid terminal session: {name}')
        warnings = re.findall(r'^WARN terminal: .*$', log, re.M)
        if warnings != ([fallback] if name == 'default' else []):
            raise ValueError(f'unexpected terminal fallback: {name}')
        first = _samples(log)
        if name == 'default' and (len(tasks) != 3 or tasks[0] == tasks[1] or tasks[0] != tasks[2]
                                  or first != tasks):
            raise ValueError('missing Home and Settings transitions or stats reset')


def _killed(text, task, restart):
    # No unregister, release or finish is expected before the forced death.
    ready, *events = text.splitlines()
    if not re.fullmatch(r'ready [1-9][0-9]*', ready) or ready == restart.splitlines()[0]:
        raise ValueError('missing or reused recovery PID')
    # As in M5n, use callback-entry times even if a sample precedes the
    # registration reply in the transcript. Require exactly one registration.
    start = re.search(fr'^register 1 {task} (\d+)$', text, re.M)
    resumed = re.search(fr'^register 1 {task} (\d+)$', restart, re.M)
    if not start or not resumed:
        raise ValueError('missing matching recovery registrations')
    events.remove(start[0])
    positive = False
    for line in events:
        sample = re.fullmatch(fr'sample 1 {task} (\d+) ([0-9eE+.-]+)', line)
        if (not sample or not int(start[1]) <= int(sample[1]) <= int(resumed[1])
                or not math.isfinite(float(sample[2]))):
            raise ValueError('invalid pre-kill callback trace')
        positive |= float(sample[2]) > 0
    if not positive:
        raise ValueError('missing positive callback before forced death')


def _callbacks(stage, out, expected='clean'):
    name = 'restart' if stage == 'recovery' else stage
    text = _text(out / f'{name}.trace')
    tasks = [int(task) for task in re.findall(r'^register \d+ (\d+) ', text, re.M)]
    if stage == 'control':
        valid = len(tasks) == 2 and tasks[0] == tasks[1]
    elif stage == 'switches':
        valid = len(tasks) == 5 and tasks[0] == tasks[2] == tasks[4] and tasks[0] not in tasks[1::2]
    else:
        valid = len(tasks) == 1
    if not valid or analyze(text, tasks)[0] != expected:
        raise ValueError(f'{stage}: callback evidence does not match the {expected} verdict')
    if stage == 'recovery':
        _killed(_text(out / 'killed.trace'), tasks[0], text)


def check_fps(stage: str, out: Path, sdk: str, identity: tuple, *, callback_result='clean') -> None:
    """After M5u provenance checks, replay a completed FPS observation."""
    if not __debug__:
        raise ValueError('M5w replay requires Python assertions')
    try:
        if stage == 'terminal':
            _terminal(out, sdk, identity)
        elif sdk == '33' and stage in ('control', 'switches', 'recovery'):
            _callbacks(stage, out, callback_result)
        else:
            raise ValueError(f'unexpected SDK {sdk} stage: {stage}')
    except (AssertionError, AttributeError, IndexError, KeyError, OSError, TypeError) as error:
        raise ValueError(f'invalid {stage} evidence in {out.name}') from error
