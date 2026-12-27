#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Prepare isolated Android 13–15 checks offline, or run them against one named target."""
import argparse
from contextlib import redirect_stdout
import fcntl
import json
import os
from pathlib import Path
import shlex
import signal
import subprocess
import sys
from tempfile import mkdtemp

from m5c_device import ROOT, shell
from m5d_device import focus, is_home
from m5k_checks import target
from m5u_artifacts import CALLBACKS, digest, paths


PREPARED = ROOT / 'target/m5u'
GRAPHICS = {'move': [], 'stress': ['--stress'], 'rotation': ['--rotation']}
CALLBACK_MODES = ('control', 'switches', 'recovery')


def builds(sdk):
    commands = {'terminal': ['m5j_device.py', 'prepare', '--sdk', sdk]}
    if sdk == '33':
        commands['callbacks'] = ['m5n_device.py', 'offline']
    commands['adapter'] = ['m5k_checks.py', 'offline', '--sdk', sdk]
    commands['factory'] = ['m5q_device.py', 'offline', '--sdk', sdk]
    for name, flags in GRAPHICS.items():
        commands[name] = ['m5r_device.py', 'offline', *flags]
    return commands


def trials(sdk):
    commands = {'terminal': ['m5j_device.py', 'live']}
    if sdk == '33':
        for mode in CALLBACK_MODES:
            commands[mode] = ['m5n_device.py', mode]
    # Each M5r invocation performs its own fresh passive export inspection and
    # active factory trial. Never substitute an earlier stage's verdict.
    for name, flags in GRAPHICS.items():
        commands[name] = ['m5r_device.py', 'run', *flags]
    return commands


def save(path, data):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, indent=2) + '\n')
    tmp.replace(path)


def execute(folder, command, identity):
    env = dict(os.environ, FPS_M5U_EVIDENCE=str(folder))
    if identity:
        env['FPS_M5U_IDENTITY'] = json.dumps(identity)
    with (folder / 'command.log').open('x') as log:
        print('$', shlex.join(command), file=log, flush=True)
        with subprocess.Popen(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
                              start_new_session=True) as child:
            try:
                rc = child.wait()
            except KeyboardInterrupt:
                # Forward once, allowing the existing finally blocks (especially
                # M5t rotation restoration) to run before releasing the lock.
                child.send_signal(signal.SIGINT)
                child.wait()
                raise
            finally:
                print('exit=' + str(child.returncode), file=log)
        return rc


def run_command(folder, stage, args, identity=None):
    folder.mkdir()
    command = [sys.executable, '-B', '-u', 'tests/' + args[0], *args[1:]]
    # Receipts are copied into target/ and into later device reports. Resolve
    # paths from the checkout, never from the location of a copied receipt.
    stage.update(command=command, log=str((folder / 'command.log').relative_to(ROOT)))
    print('Running:', shlex.join(command), flush=True)
    stage['exit'] = execute(folder, command, identity)
    return stage['exit']


def prepare(out, record):
    sdk = record['sdk']
    files = paths(sdk)
    manifest = PREPARED / f'{sdk}.json'
    # An interrupted rebuild must never reuse a previous preparation receipt.
    manifest.unlink(missing_ok=True)
    for name, command in builds(sdk).items():
        stage = record['stages'][name]
        stage['status'] = 'running'
        save(out / 'result.json', record)
        if run_command(out / name, stage, command):
            stage['status'] = 'failed'
        else:
            stage.update(status='passed', hashes=digest(files[name]))
        print(name, stage['status'], flush=True)
        save(out / 'result.json', record)
    record['status'] = verdict(record)
    save(manifest, record)


def prerequisites(name):
    if name in CALLBACK_MODES:
        return ('callbacks',)
    if name in GRAPHICS:
        return ('adapter', 'factory', name)
    return (name,)


def trial_args(name, args, sdk, serial, hashes):
    if name in CALLBACK_MODES:
        args = [*args, '--prepared', hashes[CALLBACKS.relative_to(ROOT).as_posix()]]
    return [*args, '--sdk', sdk, '--serial', serial]


def required(name, groups, prepared):
    verified = {}
    for group in prerequisites(name):
        result = prepared['stages'][group]
        if result['status'] != 'passed' or result.get('exit') != 0:
            raise ValueError(f'{group} not prepared')
        current = digest(groups[group])
        if current != result.get('hashes'):
            raise ValueError(f'{group} artifacts changed; prepare again')
        verified.update(current)
    return verified


def baseline(out, sdk, serial):
    with (out / 'identity.log').open('x') as log, redirect_stdout(log):
        identity = target(serial, sdk)
        if shell('dumpsys power | grep "^  mWakefulness="') != 'mWakefulness=Awake':
            raise ValueError('keep display awake')
        home, settings = focus()
        if settings or not is_home(home):
            raise ValueError('start on the unlocked primary user’s Home screen')
        try:
            shell('pidof fps-overlay', expect=1)
        except AssertionError as error:
            raise ValueError('cannot confirm idle target; stop any running overlay first') from error
    return identity


def verify_target(out, record, identity):
    with (out / 'identity.log').open('a') as log, redirect_stdout(log):
        if target(record['serial'], record['sdk']) != identity:
            raise ValueError('target changed; stopping qualification')


def device(out, record):
    from m5u_reports import check

    sdk, serial = record['sdk'], record['serial']
    identity = baseline(out, sdk, serial)
    record.update(fingerprint=identity[0], page_size=identity[1], sdk_full=identity[2], abi='arm64-v8a')
    groups = paths(sdk)
    receipt = PREPARED / f'{sdk}.json'
    if not receipt.is_file():
        raise ValueError(f'run prepare --sdk {sdk} first')
    prepared = json.loads(receipt.read_text())
    if (not isinstance(prepared, dict) or prepared.get('sdk') != sdk or prepared.get('action') != 'prepare'
            or prepared.get('status') not in ('passed', 'failed') or set(prepared['stages']) != set(groups)
            or any(item['status'] not in ('passed', 'failed') for item in prepared['stages'].values())
            or verdict(prepared) != prepared['status']):
        raise ValueError('incomplete or mismatched preparation; prepare again')
    save(out / 'preparation.json', prepared)
    previous = None
    for name, args in trials(sdk).items():
        stage = record['stages'][name]
        if name in GRAPHICS and previous and record['stages'][previous]['status'] != 'passed':
            stage.update(status='blocked', reason=f'{previous} did not pass')
        else:
            try:
                stage['hashes'] = required(name, groups, prepared)
            except (ValueError, FileNotFoundError) as error:
                stage.update(status='blocked', reason=str(error))
        if name in GRAPHICS:
            previous = name
        if stage['status'] != 'blocked':
            stage['status'] = 'running'
            save(out / 'result.json', record)
            verify_target(out, record, identity)
            args = trial_args(name, args, sdk, serial, stage['hashes'])
            folder = out / name
            rc = run_command(folder, stage, args, identity)
            verify_target(out, record, identity)
            required(name, groups, prepared)
            if rc == 0:
                try:
                    check(name, folder, sdk, identity, stage['hashes'])
                except ValueError as error:
                    stage.update(status='failed', reason=str(error))
                else:
                    stage['status'] = 'passed'
            elif rc == 3 and name in CALLBACK_MODES:
                stage['status'] = 'inconclusive'
            else:
                stage['status'] = 'failed'
        print(name, stage['status'], *([stage['reason']] if 'reason' in stage else []), flush=True)
        save(out / 'result.json', record)
    record['status'] = verdict(record)


def verdict(record):
    states = {s['status'] for s in record['stages'].values()}
    if states == {'passed'}:
        return 'passed'
    return 'inconclusive' if states <= {'passed', 'inconclusive'} else 'failed'


def workflow(action, sdk, serial=None, kind=None):
    commands = builds(sdk) if action == 'prepare' else trials(sdk)
    stages = {name: dict(status='pending') for name in commands}
    record = dict(action=action, sdk=sdk, serial=serial, kind=kind, status='incomplete', stages=stages)
    cache = ROOT / 'cache'
    cache.mkdir(exist_ok=True)
    out = Path(mkdtemp(dir=cache, prefix=f'm5u-{action}-{sdk}-'))
    record['evidence'] = str(out.relative_to(ROOT))
    print('Evidence:', out.relative_to(ROOT), flush=True)
    save(out / 'result.json', record)
    try:
        if action == 'prepare':
            prepare(out, record)
        else:
            device(out, record)
    except KeyboardInterrupt:
        record.update(status='interrupted', error='interrupted by signal')
    except (OSError, ValueError, AssertionError, KeyError, TypeError, subprocess.SubprocessError) as error:
        record.update(status='failed', error=str(error) or type(error).__name__)
    if 'error' in record:
        print('M5u:', record['error'], file=sys.stderr)
        for stage in stages.values():
            if stage['status'] == 'running':
                stage.update(status=record['status'], reason=record['error'])
            elif stage['status'] == 'pending':
                stage.update(status='blocked', reason='workflow stopped')
    save(out / 'result.json', record)
    print(f"M5u {action} SDK {sdk}: {record['status']}")
    return {'passed': 0, 'failed': 1, 'inconclusive': 3, 'interrupted': 130}[record['status']]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    offline = commands.add_parser('prepare', help='build and exercise offline checks without ADB')
    live = commands.add_parser('run', help='run on one awake, unlocked user-0 Home screen in portrait')
    for command in (offline, live):
        command.add_argument('--sdk', required=True, choices=('33', '34', '35'))
    live.add_argument('--serial', required=True, help='exact ADB serial')
    live.add_argument('--kind', required=True, choices=('physical', 'emulator'))
    args = parser.parse_args()
    if not __debug__ or (args.action == 'run' and not args.serial.strip()):
        parser.error('assertions and an explicit device serial for run are required')
    os.chdir(ROOT)
    PREPARED.mkdir(parents=True, exist_ok=True)
    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, signal.default_int_handler)
    # Preparation shares the M5j, M5q and M5r–t outputs across all SDKs.
    with (PREPARED / 'lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            parser.error('another M5u workflow is running')
        return workflow(**vars(args))


if __name__ == '__main__':
    sys.exit(main())
