# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Verify recorded M5c staging, device-side hashes and cleanup without ADB."""
import re

from m5j_device import ARTIFACTS, MILESTONES, OUTPUT, PROBES
from m5k_checks import ADAPTERS
from m5u_artifacts import CALLBACKS, FACTORIES, ROOT, WATCH, paths
from m5u_device import CALLBACK_MODES


def _batches(stage, sdk):
    if stage == 'terminal':
        # Each passive scanner overwrites the same remote destination.
        yield MILESTONES[sdk].lower(), [*((PROBES / key, 'compat') for key in ARTIFACTS),
                                       (OUTPUT, 'fps-overlay'), (ROOT / 'scripts/device_run.sh', 'fps_overlay.sh')]
    elif stage in CALLBACK_MODES:
        yield 'm5n', [(CALLBACKS, CALLBACKS.name)]
    else:
        adapter = ADAPTERS[sdk]
        yield adapter.milestone.lower(), [(adapter.probe, 'compat')]
        factory = FACTORIES / sdk
        yield 'm5q', [(factory / 'compat', 'compat'), (WATCH, 'watch'), (factory / 'trial', 'trial')]
        files = paths(sdk)[stage]
        yield files[0].parent.name, [(p, p.name) for p in files if p.suffix != '.json'] + [(adapter.candidate, 'draw.so')]


def _commands(lines):
    lines = iter(lines)
    for command in lines:
        if not re.match(r"^\$ adb (?:push |shell '?(?:mkdir|chmod|sha256sum|rm|rmdir) )", command):
            continue
        output = []
        for line in lines:
            if line.startswith(('exit=', '$ ')):
                break
            output.append(line)
        else:
            raise ValueError(f'missing status for {command}')
        if line != 'exit=0':
            raise ValueError(f'failed or incomplete transfer command: {command}')
        yield command, output


def check_transfers(stage, sdk, hashes, lines):
    commands = _commands(lines)

    def expect(command):
        actual, output = next(commands, (None, None))
        if actual != command:
            raise ValueError(f'expected {command}, got {actual}')
        return output

    for prefix, files in _batches(stage, sdk):
        create, _ = next(commands, ('', None))
        match = re.fullmatch(rf"\$ adb shell 'mkdir -m 700 (/data/local/tmp/{prefix}\.[0-9a-f]{{8}})'", create)
        if not match:
            raise ValueError(f'missing or incorrect {prefix} staging directory')
        folder = match[1]
        cleanup = dict.fromkeys(name for _, name in files)
        if stage == 'terminal':
            cleanup['fps_overlay.log'] = None
        for path, name in files:
            source, remote = path.relative_to(ROOT).as_posix(), f'{folder}/{name}'
            expect(f'$ adb push {source} {remote}')  # Progress text varies by ADB version.
            expect(f"$ adb shell 'chmod 755 {remote}'")
            output = expect(f"$ adb shell 'sha256sum {remote}'")
            if len(output) != 1 or output[0].split() != [hashes.get(source), remote]:
                raise ValueError(f'wrong staged digest or destination for {source}')
        names = ' '.join(f'{folder}/{name}' for name in cleanup)
        expect(f"$ adb shell 'rm -f {names}'")
        expect(f"$ adb shell 'rmdir {folder}'")
    if next(commands, None):
        raise ValueError('unexpected additional transfer commands')
