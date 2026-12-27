#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Review a copied M5u run offline against a separately retained build receipt."""
import argparse
import json
import os
from pathlib import Path
import re
import sys

from m5j_device import MILESTONES, OUTPUT, REVIEW
from m5u_artifacts import ROOT, paths
from m5u_device import GRAPHICS, PREPARED, prerequisites, trials, verdict
from m5w_identity import check_identity, check_refusal
from m5w_stage import check_stage

CODES = {'passed': 0, 'failed': 1, 'inconclusive': 3, 'incomplete': 4, 'invalid': 5, 'interrupted': 130}


def _unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('duplicate JSON key')
    return result


def _object(text):
    data = json.loads(text, object_pairs_hook=_unique, parse_constant=_invalid_number)
    if not isinstance(data, dict):
        raise ValueError('expected a JSON object')
    return data


def _invalid_number(value):
    raise ValueError(f'non-finite JSON number: {value}')


def _inspect(folder, *, strict=False):
    # Only walk the supplied copy; no stored path or command is ever followed.
    for item in folder.iterdir():
        if item.is_symlink() or not (item.is_file() or item.is_dir()):
            raise ValueError(f'linked or non-regular evidence: {item}')
        if item.is_dir():
            _inspect(item, strict=strict)
        elif strict and item.suffix in ('.json', '.jsonl'):
            text = item.read_text()
            for row in text.splitlines() if item.suffix == '.jsonl' else (text,):
                try:
                    _object(row)
                except ValueError as error:
                    raise ValueError(f'{item}: {error}') from error


def _receipt(record, sdk):
    """Compare full M5u and reduced M5v receipts by build outcomes and inputs."""
    groups = paths(sdk)
    stages = record['stages']
    if (record['action'] != 'prepare' or record['sdk'] != sdk or set(stages) != set(groups)
            or record['status'] not in ('passed', 'failed') or record['status'] != verdict(record)):
        raise ValueError('wrong or incomplete preparation')
    result = {}
    for group, files in groups.items():
        stage = stages[group]
        rc = stage['exit']
        if type(rc) is not int or stage['status'] != ('failed' if rc else 'passed'):
            raise ValueError(f'invalid preparation result for {group}')
        hashes = stage.get('hashes', {})
        expected = set() if rc else {p.relative_to(ROOT).as_posix() for p in files}
        if hashes.keys() != expected or not all(re.fullmatch('[0-9a-f]{64}', h) for h in hashes.values()):
            raise ValueError(f'invalid preparation inventory for {group}')
        result[group] = (rc, hashes)
    release = OUTPUT.relative_to(ROOT).as_posix()
    if result['terminal'][1].get(release, REVIEW) != REVIEW:
        raise ValueError('wrong M5i review package')
    return result


def _stages(folder, run, identity, receipts):
    launched = 0
    previous = None
    builds = {}
    tail = None
    for name, args in trials(run['sdk']).items():
        stage = run['stages'][name]
        status = stage['status']
        # The runner is serial. A partial snapshot has at most one running
        # child; on a caught error it blocks every remaining stage instead.
        halted = status == 'blocked' and stage.get('reason') == 'workflow stopped'
        aborted = ('error' in run and status == run['status'] and stage.get('reason') == run['error'])
        if tail and (status != tail or (tail == 'blocked' and not halted)):
            raise ValueError(f'{name}: stage after workflow stopped')
        if halted or aborted:
            if 'error' not in run:
                raise ValueError('missing workflow error')
            tail = 'blocked'
        if name in GRAPHICS:
            if previous and previous != 'passed' and status not in ('blocked', 'pending'):
                raise ValueError(f'{name} started after a failed prerequisite')
            previous = status
        if status == 'blocked':
            if not stage.get('reason') or set(stage) != {'reason', 'status'} or (folder / name).exists():
                raise ValueError(f'contradictory blocked stage: {name}')
            continue
        if status in ('running', 'pending') and run['status'] == 'incomplete':
            if status == 'pending' and (len(stage) != 1 or (folder / name).exists()):
                raise ValueError(f'{name}: unexpected data for pending stage')
            tail = 'pending'
            continue
        if aborted and (status == 'interrupted' or 'exit' not in stage):
            # A target change or signal before/inside Popen can stop the run
            # before a child exit is available. No credit for this stage.
            continue
        if status not in ('passed', 'failed', 'inconclusive'):
            raise ValueError(f'unexpected {name} status: {status}')
        if not receipts or not identity:
            raise ValueError(f'{name}: missing preparation or identity')
        hashes = {}
        for group in prerequisites(name):
            rc, inputs = receipts[group]
            if rc:
                raise ValueError(f'{name}: {group} was not prepared')
            hashes.update(inputs)
        if stage['hashes'] != hashes:
            raise ValueError(f'{name}: wrong input hashes')
        try:
            if status == 'passed':
                _inspect(folder / name, strict=True)
            check_stage(folder / name, run, name, args, identity, hashes, builds)
        except (ValueError, OSError, KeyError, TypeError, IndexError, AttributeError) as error:
            raise ValueError(f'{name}: {error}') from error
        if not aborted:
            launched += 1
    return launched


def review(folder, *, prepared=None, sdk=None, serial=None, kind=None):
    if not __debug__ or os.environ.get('FPS_TEST_M5G_ARCHIVE') == '1':
        raise ValueError('enable assertions and unset FPS_TEST_M5G_ARCHIVE')
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError('supply a copied M5u run directory')
    folder = folder.resolve()
    _inspect(folder)
    run = _object((folder / 'result.json').read_text())
    for field, expected in (('sdk', sdk), ('serial', serial), ('kind', kind)):
        if expected is not None and expected != run[field]:
            raise ValueError(f'unexpected {field}')
    sdk, serial, status = run['sdk'], run['serial'], run['status']
    if (run['action'] != 'run' or sdk not in MILESTONES or run['kind'] not in ('physical', 'emulator')
            or not re.fullmatch(r'\S+', serial) or set(run['stages']) != set(trials(sdk))
            or not re.fullmatch(rf'cache/m5u-run-{sdk}-[a-z0-9_]+', run['evidence'])):
        raise ValueError('wrong workflow, target, evidence prefix or stages')
    partial = status in ('interrupted', 'incomplete')
    stopped = partial or 'error' in run
    if not partial and (status != verdict(run) or (stopped and status != 'failed')):
        raise ValueError('final status contradicts stage outcomes')
    if status == 'interrupted' and run.get('error') != 'interrupted by signal':
        raise ValueError('missing signal record')
    if 'error' in run and (not run['error'] or not isinstance(run['error'], str) or status == 'incomplete'):
        raise ValueError('invalid workflow error')
    receipts = None
    copy = folder / 'preparation.json'
    if copy.exists():
        original = prepared or PREPARED / f'{sdk}.json'
        if folder in original.resolve().parents or original.samefile(copy):
            raise ValueError('use a trusted receipt separate from the returned run')
        receipts = _receipt(_object(original.read_text()), sdk)
        if _receipt(_object(copy.read_text()), sdk) != receipts:
            raise ValueError('returned preparation differs from the trusted build')
    elif not stopped:
        raise ValueError('missing preparation.json')

    identity = None
    if 'fingerprint' in run:
        identity = run['fingerprint'], run['page_size'], run['sdk_full']
        if run['abi'] != 'arm64-v8a' or type(run['page_size']) is not int:
            raise ValueError('invalid ABI or page size')
    launched = _stages(folder, run, identity, receipts)
    if identity:
        check_identity((folder / 'identity.log').read_text(), serial, sdk, identity,
                       snapshots=1 + 2 * launched, baseline=True, stopped=stopped)
    elif not partial:
        check_refusal((folder / 'identity.log').read_text(), serial, sdk, run['error'])
    return run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, help='copied cache/m5u-run-... directory')
    parser.add_argument('--prepared', type=Path, help='trusted original receipt (default: target/m5u/SDK.json)')
    parser.add_argument('--sdk', choices=MILESTONES, help='require this SDK')
    parser.add_argument('--kind', choices=('physical', 'emulator'), help='require this recorded label')
    parser.add_argument('--serial', help='require this exact serial')
    try:
        run = review(**vars(parser.parse_args()))
    except (ValueError, OSError, KeyError, IndexError, TypeError, AssertionError, AttributeError,
            OverflowError, RecursionError) as error:
        print('M5w invalid evidence:', str(error) or type(error).__name__, file=sys.stderr)
        return CODES['invalid']
    status = run['status']
    print(f"M5w SDK {run['sdk']} {run['kind']} {run['serial']}: {status}")
    if 'fingerprint' in run:
        print(f"{run['fingerprint']}  {run['abi']}  page={run['page_size']}")
    for name, result in run['stages'].items():
        print(f"  {name}: {result['status']}")
    if 'error' in run:
        print('Workflow stopped:', run['error'])
    return CODES[status]


if __name__ == '__main__':
    sys.exit(main())
