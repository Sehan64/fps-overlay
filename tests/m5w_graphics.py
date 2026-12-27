# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Replay graphics evidence after M5u's path, identity and artifact checks."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import re

from m5k_checks import ADAPTERS, check_exports, report_flags
from m5q_device import WIRE
from m5q_reports import _owner
from m5s_resources import summarize
from m5s_stress import CYCLES
from m5t_rotation import READBACK, guard_command
from m5u_reports import _report, _text
from compat_manifest import ANDROID13_GUI


def _imports(data, sdk, identity, *, factory=False):
    if (data['schema'] != 2 or data['abi'] != 'arm64-v8a' or data['uid'] != 2000 or data['sdk'] != sdk
            or (data['fingerprint'], data['page_size']) != identity[:2]):
        raise ValueError('wrong scanner identity')
    libs = data['libraries']
    for lib, info in libs.items():
        if info['status'] != 'ok' or not isinstance(info['build_id'], str) or not info['build_id']:
            raise ValueError(f'missing build ID for {lib}')
    strong = set()
    for entry in data['imports']:
        name, providers = entry['name'], entry['providers']
        if (not isinstance(name, str) or not name or not isinstance(entry['version'], str)
                or not isinstance(entry['weak'], bool) or not isinstance(providers, list)):
            raise ValueError('invalid symbol report')
        if entry['weak'] and not providers and entry['status'] in ('absent', 'version_mismatch'):
            continue
        if (not providers or len(set(providers)) != len(providers) or not set(providers) <= libs.keys()
                or entry['status'] != ('found' if len(providers) == 1 else 'multiple')):
            raise ValueError(f'unresolved or inconsistent import: {name}')
        if not entry['weak']:
            strong.add(name)
            if factory and (owner := _owner(name)) and providers != [owner]:
                raise ValueError(f'wrong provider for {name}')
    if not {ANDROID13_GUI['factory'], ANDROID13_GUI['clear']} <= strong:
        raise ValueError('missing transaction factory or clear import')
    return libs


def _prerequisites(exports, factory, sdk, identity):
    adapter = ADAPTERS[sdk]
    reports = {name: _report(exports / f'{name}.json') for name in report_flags(adapter)}
    draw = _imports(reports['imports'], sdk, identity)
    trial = _imports(_report(factory / 'imports.json'), sdk, identity, factory=True)
    common = draw.keys() & trial.keys()
    if not {'libgui.so', 'libbinder.so'} <= common or any(draw[k] != trial[k] for k in common):
        raise ValueError('adapter and factory library builds differ')
    # Reuse the live marker, symbol and setBuffer checks. They need the report,
    # not the original ELF, and a successful replay isn't a fresh device pass.
    with redirect_stdout(StringIO()):
        check_exports(adapter, reports)
    if _report(factory / 'markers.json') != reports['transaction']:
        raise ValueError('factory and adapter transaction markers differ')
    run = _report(factory / 'run.json', identity=list(identity))
    if run['active'] is not True or run['manifest']['sdk'] != sdk or run['manifest']['qualified'] is not False:
        raise ValueError('missing active factory trial for this SDK')
    expected = f'factory sdk={sdk} bytes={WIRE[sdk]} cycles=2 destroyed=2\n'
    reply = _report(factory / 'result.json', exit=0, stderr='', stdout=expected)
    if type(reply['exit']) is not int:
        raise ValueError('invalid factory exit code')


def _pixels(text, phase, size):
    # Only counts and digests survive M5r's in-memory PNG check. Reapply its
    # per-tile thresholds at both recorded coordinates, never infer new pixels.
    w, h = size
    crop = r'matches=\[([0-9]+, [0-9]+, [0-9]+, [0-9]+)\]/2116 rgba_sha256=[a-f0-9]{64}'
    match = re.fullmatch(rf'{phase}: \(64,192\) {crop} \({w-160},{h-256}\) {crop}', text)
    if not match:
        raise ValueError(f'invalid {phase} pixel evidence')
    expected = 'moved' if phase == 'landscape' else phase
    for label, values in zip(('shown', 'moved'), match.groups()):
        hits = [int(n) for n in values.split(', ')]
        visible = min(hits) >= .98 * 2116
        absent = sum(n >= .5 * 2116 for n in hits) < 2
        if max(hits) > 2116 or not (visible if label == expected else absent):
            raise ValueError(f'{phase}: unexpected pixel counts at {label}')


def _positive(number):
    if type(number) is not int or number <= 0:
        raise ValueError('expected a positive integer for display, PID or layer')
    return number


def _stress(out, result, caption, size):
    cycles = [json.loads(line) for line in _text(out / 'cycles.jsonl').splitlines()]
    layers, samples, replies = set(), [], []
    skipped = 0
    for i, cycle in enumerate(cycles, 1):
        layer = _positive(cycle['layer'])
        count = cycle['skipped']
        if (_positive(cycle['cycle']) != i or cycle['presented'] != 60 or cycle['drained'] is not True
                or type(count) is not int or count < 0 or layer in layers):
            raise ValueError(f'invalid stress cycle {i}')
        layers.add(layer)
        samples.append((cycle['fds'], cycle['pss_kib']))
        skipped += count
        _pixels(cycle['pixels'], 'shown' if i % 2 else 'moved', size)
        replies.append(f'cycle={i} {caption} presented=60 skipped={count}\ndrained={i}\n')
    if (len(cycles) != CYCLES or result['drains'] != CYCLES or result['presented'] != 60 * CYCLES
            or type(result['skipped']) is not int or result['skipped'] != skipped
            or result['resources'] != summarize(samples)):
        raise ValueError('stress totals or resources differ from cycle records')
    return ''.join(replies)


def _rotation(out, result, size):
    saved = _report(out / 'rotation.json')
    guard_command('', tuple(saved[cmd] for cmd in READBACK))  # Reuse the guard's input validation only.
    if set(saved) != set(READBACK) or result['drained'] is not True or result['restored'] is not True:
        raise ValueError('missing rotation settings, drain or restoration')
    frames = result['frames']
    layer = _positive(frames[0]['layer'])
    replies = []
    for index, (frame, angle) in enumerate(zip(frames, (0, 1, 0), strict=True)):
        display = size[::-1] if angle else size
        if (type(frame['orientation']) is not int or frame['orientation'] != angle
                or frame['display'] != display or _positive(frame['layer']) != layer):
            raise ValueError('rotation changed layer, orientation or dimensions')
        _pixels(frame['pixels'], 'landscape' if angle else 'moved', display)
        if index:
            w, h = display
            replies.append(f'rotated orientation={angle} display={w}x{h} pos={w-160},{h-256}\n')
    return ''.join(replies)


def _draw(stage, out, sdk):
    result = _report(out / 'result.json')
    stdout = (out / 'stdout').read_bytes()
    size = result['frames'][0]['display'] if stage == 'rotation' else result['display']
    w, h = map(_positive, size)
    if w < 384 or h < 640 or w >= h:
        raise ValueError('invalid portrait display')
    if stage == 'move':
        # The move summary stores the layer but the PID is only in stdout.
        shown = re.match(rb'shown pid=([1-9][0-9]*) ', stdout)
        if not shown:
            raise ValueError('missing move PID')
        pid = int(shown[1])
        _positive(result['layer'])
        for phase, text in zip(('shown', 'moved', 'removed'), result['screenshots'], strict=True):
            _pixels(text, phase, size)
    else:
        pid = _positive(result['pid'])
        _pixels(result['removed'], 'removed', size)
    caption = f'pid={pid} sdk={sdk} variant={ADAPTERS[sdk].variant} display={w}x{h}'
    if stage == 'stress':
        replies = _stress(out, result, caption, size)
    else:
        middle = 'moved\n' if stage == 'move' else _rotation(out, result, size)
        replies = f'shown {caption}\n{middle}drained\n'
    if stdout != replies.encode() or (out / 'stderr').read_bytes():
        raise ValueError('graphics child output differs from trial results')


def check_observations(stage, out, factory, lines):
    """Bind the replayed results to the successful observations, in order."""
    capture = 'adb exec-out screencap -p exit=0 '
    gone = 'PASS M5r: no trial layer, dispatcher window or channel'
    result = _report(out / 'result.json')
    if stage == 'move':
        pid = _text(out / 'stdout').split()[1].removeprefix('pid=')
        *images, removed = result['screenshots']
        frames = [dict(layer=result['layer'], pixels=image) for image in images]
    else:
        pid, removed = result['pid'], result['removed']
        frames = (result['frames'] if stage == 'rotation' else
                  [json.loads(line) for line in _text(out / 'cycles.jsonl').splitlines()])

    # The child starts with no layer; M5s checks removal again before each
    # resource sample, as well as on exit from the trial.
    expected = [str(_report(factory / 'result.json')), gone]
    for frame in frames:
        expected.append(capture + frame['pixels'])
        expected.append(f"PASS M5r: fps_m5r_{pid}#{frame['layer']} ownerPid={pid} "
                        'NO_INPUT_CHANNEL touchableRegion=<empty>')
        if stage == 'stress':
            expected.append(gone)
            expected.append(f"pid={pid} fds={frame['fds']} pss_kib={frame['pss_kib']}")
    expected.extend((gone, capture + removed))
    # Stale-frame retries print diagnostics, never a complete crop digest.
    actual = [line for line in lines if line.startswith(("{'exit':", 'PASS M5r:', 'pid='))
              or (line.startswith(capture) and 'rgba_sha256=' in line)]
    if actual != expected:
        raise ValueError(f'{stage}: command log and graphics observations disagree')


def check_graphics(stage: str, out: Path, exports: Path, factory: Path, sdk: str, identity: tuple) -> None:
    if stage not in ('move', 'stress', 'rotation'):
        raise ValueError(f'unexpected graphics stage: {stage}')
    if not __debug__:
        raise ValueError('graphics replay requires assertions')
    try:
        _prerequisites(exports, factory, sdk, identity)
        _draw(stage, out, sdk)
    except (AssertionError, AttributeError, KeyError, IndexError, OSError, TypeError) as error:
        raise ValueError(f'invalid {stage} evidence: {error or type(error).__name__}') from error
