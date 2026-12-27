# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Bind one copied stage to its recorded M5u invocation and probe reports."""
from hashlib import sha256
import json
from pathlib import Path
import shlex

from m5j_device import MILESTONES, REVIEW
from m5k_checks import ADAPTERS
from m5t_rotation import READBACK
from m5u_artifacts import CALLBACKS, ROOT
from m5u_device import CALLBACK_MODES, GRAPHICS, trial_args
from m5u_reports import check
from m5w_fps import check_fps
from m5w_graphics import check_graphics, check_observations
from m5w_identity import check_identity
from m5w_transfers import check_transfers


def _manifest(path, key, expected):
    # M5q and M5r-t copy the original, insertion-ordered manifest into run.json.
    original = json.loads(path.read_text())[key]
    data = (json.dumps(original, indent=2) + '\n').encode()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f'wrong {key} manifest in {path}')


def _graphics(name, sdk, identity, hashes, directories, prefix, lines, builds):
    out, exports, factory = directories
    mode = {'move': 'm5r', 'stress': 'm5s', 'rotation': 'm5t'}[name]
    _manifest(factory / 'run.json', 'manifest', hashes[f'target/m5q/{sdk}/manifest.json'])
    _manifest(out / 'run.json', 'native', hashes[f'target/{mode}/manifest.json'])
    check_graphics(name, out, exports, factory, sdk, identity)
    check_observations(name, out, factory, lines)
    if name == 'rotation':
        saved = json.loads((out / 'rotation.json').read_text())
        restored = tuple(saved[key] for key in READBACK)
        if f'PASS M5t restored: {restored}' not in lines:
            raise ValueError('settings differ from the restoration readback')
    libraries = json.loads((exports / 'imports.json').read_text())['libraries']
    for lib, item in libraries.items():
        if builds.setdefault(lib, item['build_id']) != item['build_id']:
            raise ValueError(f'{lib} changed between graphics stages')

    adapter = ADAPTERS[sdk]
    # M5q alone prints an absolute path. Compare its recorded suffix, never
    # open it or require the old machine's checkout to exist here.
    evidence = [line.removeprefix('Evidence: ') for line in lines if line.startswith('Evidence: ')]
    if (len(evidence) != 3 or evidence[0] != str(prefix / exports.name)
            or not evidence[1].endswith('/' + str(prefix / factory.name))
            or evidence[2] != str(prefix / out.name)):
        raise ValueError('graphics log refers to other reports')
    if (f'PASS {adapter.milestone} passive exports only; graphics untested' not in lines
            or f'PASS M5q SDK {sdk} transaction lifetime only; graphics untested' not in lines
            or not lines[-2].startswith(f'PASS {mode.capitalize()} SDK {sdk} variant {adapter.variant}: ')
            or not lines[-2].endswith('no input or ART, drain and removal')):
        raise ValueError('missing graphics completion markers')


def check_stage(folder, run, name, args, identity, hashes, builds):
    sdk, serial = run['sdk'], run['serial']
    stage = run['stages'][name]
    prefix = Path(run['evidence']) / name
    if stage['log'] != str(prefix / 'command.log'):
        raise ValueError('wrong command log path')
    command = stage['command']
    expected = trial_args(name, args, sdk, serial, hashes)
    if (not isinstance(command, list) or not command or not Path(command[0]).is_absolute()
            or command[1:] != ['-B', '-u', 'tests/' + expected[0], *expected[1:]]):
        raise ValueError('wrong child arguments')
    text = (folder / 'command.log').read_text()
    lines = text.splitlines()
    rc, status = stage['exit'], stage['status']
    if (type(rc) is not int or len(lines) < 2 or lines[0] != '$ ' + shlex.join(command)
            or lines[-1] != f'exit={rc}'):
        raise ValueError('command log header or exit mismatch')
    if status == 'failed':
        # A successful process can still fail M5u's evidence check.
        if rc == 0 and not stage.get('reason'):
            raise ValueError('no reason for failed check after exit 0')
        if rc == 3 and name in CALLBACK_MODES and not ('error' in run and stage.get('reason') == run['error']):
            raise ValueError('callback exit 3 must be inconclusive')
        return

    inconclusive = status == 'inconclusive'
    if rc != (3 if inconclusive else 0) or (inconclusive and name not in CALLBACK_MODES) or 'reason' in stage:
        raise ValueError('status contradicts process result')
    focus_changed = f'M5n {name} SDK 33: inconclusive (foreground task changed during observation)'
    snapshots = 8 if name in GRAPHICS else 2
    if inconclusive and lines[-2] == focus_changed:
        snapshots = 1
    check_identity(text, serial, sdk, identity, snapshots=snapshots, baseline=False)
    check_transfers(name, sdk, hashes, lines)
    idle_recovery = name == 'recovery' and 'recovery inconclusive: no positive callback before forced death' in lines
    if inconclusive and (lines[-2] == focus_changed or idle_recovery):
        # In these early exits M5n never reaches Session.finish(), so there
        # is no completed trace in command.log to analyze.
        out, = folder.glob('m5n-33-*')
        digest = hashes[CALLBACKS.relative_to(ROOT).as_posix()]
        build = f'{identity[0]} sdk=33 page={identity[1]} mode={name}\nprobe sha256={digest}\n'
        trace = out / ('killed.trace' if name == 'recovery' else name + '.trace')
        if (lines[-2] not in (focus_changed, f'M5n {name} SDK 33: inconclusive')
                or not trace.read_text().startswith('ready ')
                or f'Evidence: {prefix / out.name}' not in lines or (out / 'build.txt').read_text() != build):
            raise ValueError('missing inconclusive callback verdict')
        return

    dirs = check(name, folder, sdk, identity, hashes, recorded_folder=prefix)
    # These outputs are recorded twice: as standalone files and verbatim in
    # command.log. Tie the copied reports to this invocation before replay.
    for directory in dirs:
        for file in directory.iterdir():
            if file.name in ('run.json', 'result.json', 'rotation.json', 'stderr', 'cycles.jsonl', 'build.txt'):
                continue
            if not file.is_file() or file.read_text() not in text:
                raise ValueError(f'{file.name} differs from the command log')
    if name in GRAPHICS:
        _graphics(name, sdk, identity, hashes, dirs, prefix, lines, builds)
        return
    out, = dirs
    recorded = prefix / out.name
    callback_result = 'inconclusive' if inconclusive else 'clean'
    if name == 'terminal':
        if 'package sha256=' + REVIEW not in lines:
            raise ValueError('missing review package checksum')
        marker = f'{MILESTONES[sdk]} live finished; review evidence in {recorded}'
        libraries = json.loads((out / 'full.json').read_text())['libraries']
        builds.update({lib: entry['build_id'] for lib, entry in libraries.items() if entry.get('build_id')})
    else:
        marker = f'M5n {name} SDK {sdk}: {callback_result}'
        if name == 'recovery' and 'SIGKILL exit=137; staged process gone' not in lines:
            raise ValueError('no recovery termination confirmation')
    if lines[-2] != marker or f'Evidence: {recorded}' not in lines:
        raise ValueError('wrong report path or missing completion marker')
    check_fps(name, out, sdk, identity, callback_result=callback_result)
