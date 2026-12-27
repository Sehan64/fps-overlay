#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Export one passing M5u preparation to a portable run-only ZIP."""
import argparse
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from m5v_run import SDKS, encode, modules, prepared, read, setup

ROOT = Path(__file__).resolve().parents[1]


def package(sdk, output):
    setup(ROOT)
    import fcntl

    # Preparation replaces some shared files even when building another SDK.
    # Hash the same bytes we archive, while holding the M5u lock.
    with (ROOT / 'target/m5u/lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        files = prepared(ROOT, sdk)
    for name in modules(sdk):
        files[name] = read(ROOT, name)
    files['run.py'] = read(ROOT, 'scripts/m5v_run.py')
    files['KIT.md'] = read(ROOT, 'docs/m5v-kit.md')
    hashes = {name: sha256(data).hexdigest() for name, data in files.items()}
    files['manifest.json'] = encode(dict(format=1, sdk=sdk, files=hashes))

    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp:
        archive = Path(temp) / output.name
        checksum = archive.with_suffix('.zip.sha256')
        with ZipFile(archive, 'w') as bundle:
            for name, data in sorted(files.items()):
                # Fixed timestamp and permissions; adb sets remote modes after push.
                entry = ZipInfo(name)
                entry.external_attr = 0o100644 << 16
                bundle.writestr(entry, data, compress_type=ZIP_DEFLATED)
        digest = sha256(archive.read_bytes()).hexdigest()
        checksum.write_text(f'{digest}  {output.name}\n')
        archive.replace(output)
        checksum.replace(output.with_suffix('.zip.sha256'))
    print(f'M5v SDK {sdk}: {output} ({len(hashes)} files + manifest)')
    print(f'{digest}  {output.name}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sdk', choices=SDKS, required=True)
    parser.add_argument('--output', type=Path, help='ZIP path (default: target/m5v/fps-qualification-sdkN.zip)')
    args = parser.parse_args()
    output = args.output or ROOT / f'target/m5v/fps-qualification-sdk{args.sdk}.zip'
    if output.suffix != '.zip' or any(c in output.name for c in '\r\n\\'):
        parser.error('expected a .zip output filename suitable for a SHA-256 file')
    try:
        package(args.sdk, output)
    except BlockingIOError:
        sys.exit('M5v: another M5u workflow is running')
    except (OSError, ValueError, KeyError, TypeError, ImportError) as error:
        sys.exit(f'M5v: {error}')


if __name__ == '__main__':
    main()
