#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Prepare reproducible M6j kits or review copied results without a device."""
import argparse
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

from m6j_run import (CODES, KINDS, MAX_PACKAGE, SDKS, decode, encode, exercise, read, receipt, require)

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / 'scripts/m6j_run.py'


def prepare(sdk, candidate, output):
    files = {'run.py': read(RUNNER), 'inventory.json': read(candidate / 'inventory.json'),
             'fps-overlay': read(candidate / 'fps-overlay', MAX_PACKAGE)}
    output.mkdir(parents=True, exist_ok=True)
    for key in SDKS if sdk == 'all' else (sdk,):
        record = receipt(key, files['inventory.json'], files['run.py'], files['fps-overlay'])
        files['preparation.json'] = encode(record)
        with TemporaryDirectory(dir=output) as tmp:
            archive = Path(tmp) / f'fps-sdk{key}.zip'
            with ZipFile(archive, 'w') as out:
                for name, data in sorted(files.items()):
                    # ZIP_STORED, fixed metadata: independent of the host zlib version and clock.
                    entry = ZipInfo(name)
                    entry.create_system = 3
                    entry.external_attr = 0o100644 << 16
                    out.writestr(entry, data)
            checksum = archive.with_suffix('.zip.sha256')
            line = f'{sha256(archive.read_bytes()).hexdigest()}  {archive.name}'
            checksum.write_bytes((line + '\n').encode())
            trusted = archive.parent / (key + '.json')
            trusted.write_bytes(files['preparation.json'])
            for item in (archive, checksum, trusted):
                item.replace(output / item.name)
            print(line)


class Incomplete(Exception):
    pass


class InvalidTranscript(Exception):
    pass


def review(folder, sdk, serial, kind, prepared):
    require(folder.is_dir() and not folder.is_symlink() and folder.resolve() not in prepared.resolve().parents,
            'use a separate trusted receipt and a copied evidence directory')
    require({p.name for p in folder.iterdir()} == {'inventory.json', 'preparation.json', 'result.json'},
            'unexpected or missing evidence')
    copy = folder / 'preparation.json'
    expected = receipt(sdk, read(folder / 'inventory.json'), read(RUNNER))
    require(not prepared.samefile(copy) and read(prepared) == read(copy) == encode(expected),
            'preparation, kit version or inventory mismatch')
    run = decode(read(folder / 'result.json'))
    req, result, rows = run['request'], run['result'], run['commands']
    require(isinstance(req, dict) and set(req) == {'live', 'experimental'}
            and isinstance(rows, list) and len(rows) <= 48 and all(isinstance(r, dict) for r in rows)
            and isinstance(result, dict) and serial and kind in KINDS, 'invalid run')
    header = dict(schema='fps-overlay.run.v2', qualified=False, sdk=sdk, serial=serial, kind=kind,
                  request=req, preparation=sha256(encode(expected)).hexdigest(),
                  result=result, commands=rows, transcript=sha256(encode(rows)).hexdigest())
    require(encode(run) == encode(header), 'target, preparation or transcript digest mismatch')
    commands = iter(rows)
    mismatch = False

    def replay(argv):
        nonlocal mismatch
        # The exercise calls this only with its own locally constructed argv.
        # If a snapshot ends early, even finally-block cleanup has no more rows.
        try:
            row = next(commands)
        except StopIteration:
            raise Incomplete from None
        if (set(row) != {'argv', 'exit', 'stdout', 'stderr'} or row['argv'] != argv
                or (row['exit'] is not None and type(row['exit']) is not int)
                or not all(isinstance(row[k], str) for k in ('stdout', 'stderr'))):
            mismatch = True
            raise InvalidTranscript('unexpected command or reply')
        return row
    try:
        replayed = exercise(replay, expected, serial, **req)
    except Incomplete:
        replayed = dict(status='incomplete')
    require(not mismatch and next(commands, None) is None, 'unexpected command or reply')
    require(encode(replayed) == encode(result), 'recorded outcome contradicts evidence')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest='action', required=True)
    make = cmds.add_parser('prepare')
    make.add_argument('--sdk', required=True, choices=(*SDKS, 'all'))
    make.add_argument('--candidate', type=Path, default=ROOT / 'target/m6/candidate')
    make.add_argument('--output', type=Path, default=ROOT / 'target/m6/kits')
    check = cmds.add_parser('review')
    check.add_argument('folder', type=Path)
    check.add_argument('--sdk', choices=SDKS, required=True)
    check.add_argument('--serial', required=True)
    check.add_argument('--kind', choices=KINDS, required=True)
    check.add_argument('--prepared', type=Path, required=True, help='trusted SDK receipt from the build host')
    args = vars(parser.parse_args())
    action = args.pop('action')
    try:
        if action == 'prepare':
            prepare(**args)
            return 0
        result = review(**args)
        print(f"M6j {args['sdk']} {args['kind']} {args['serial']} smoke only; qualification pending")
        print(encode(result).decode(), end='')
        return CODES[result['status']]
    except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError, RecursionError,
            InvalidTranscript) as exc:
        print('M6j invalid input:', exc, file=sys.stderr)
        return CODES['invalid']


if __name__ == '__main__':
    sys.exit(main())
