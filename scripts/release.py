#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Build the versioned, byte-pinned M6k release on ARM64 Android, without ADB."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

from build_backends import RELEASE, ROOT
from m6j_run import read, receipt
from m6l_build import rebuild
from m6l_notices import notices

NAME = 'fps-overlay-0.1.0-m6k-arm64'
OUTPUT = ROOT / 'target/releases' / NAME
ARCHIVE = NAME + '.zip'
PINS = {
    'fps-overlay': '9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324',
    'fps-overlay-v1': '726a17639f889441214ed1f78ec4346b2a6b73535b9668b499d8bddc54f7428a',
    'inventory.json': '9e3f20310ddb9c0536b5fb0ccef4187ee71f0ea4dd5c825f8a3ff7f532a3a4cf',
    'install.sh': 'faba87df58f86dafdd663b2e57a9651d8b5c5d5aa085be1a32138b564723eed7',
    'fps_overlay.sh': '2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1',
}
EXECUTABLES = {'fps-overlay', 'fps-overlay-v1', 'fps_overlay.sh', 'install.sh'}


def checksums(files):
    return ''.join(f'{sha256(data).hexdigest()}  {name}\n' for name, data in sorted(files.items())).encode()


def package(binary, rollback, inventory, *, installer, launcher):
    files = {
        'fps-overlay': read(binary), 'fps-overlay-v1': read(rollback), 'inventory.json': read(inventory),
        'install.sh': read(installer), 'fps_overlay.sh': read(launcher),
    }
    for name, expected in PINS.items():
        actual = sha256(files[name]).hexdigest()
        if actual != expected:
            raise ValueError(f'{name} differs from M6k: {actual}; check build inputs and toolchain')
    receipt('36.0', files['inventory.json'], b'', files['fps-overlay'])
    files.update({
        'README.md': read(ROOT / 'docs/m6l-release.md'),
        'THIRD-PARTY.txt': notices(),
    })
    files['SHA256SUMS'] = checksums(files)
    # Fixed metadata and uncompressed entries keep the ZIP independent of
    # the work directory, time, umask, and host compression library.
    buf = BytesIO()
    with ZipFile(buf, 'w') as archive:
        for name, data in sorted(files.items()):
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = (0o100755 if name in EXECUTABLES else 0o100644) << 16
            archive.writestr(entry, data)
    files[ARCHIVE] = buf.getvalue()
    files[ARCHIVE + '.sha256'] = checksums({ARCHIVE: files[ARCHIVE]})
    return files


def published_files(folder):
    # M6k predates the SPDX headers. Verify the exact shipped scripts against
    # their pins even when the development copies have since changed.
    return package(folder / 'fps-overlay', folder / 'fps-overlay-v1', folder / 'inventory.json',
                   installer=folder / 'install.sh', launcher=folder / 'fps_overlay.sh')


def verify(folder, files):
    if folder.is_symlink() or {p.name for p in folder.iterdir()} != files.keys():
        raise ValueError(f'unexpected or missing files in {folder}')
    for name, data in files.items():
        path = folder / name
        if read(path, len(data)) != data or (name in EXECUTABLES and not path.stat().st_mode & 0o100):
            raise ValueError(f'changed release file or missing execute permission: {path}')


def publish(folder, files):
    # Stage the entire release on the same filesystem. A repeat build must
    # agree with a prior publication; never repair or mix versions in place.
    if folder.exists() or folder.is_symlink():
        verify(folder, files)
        return
    with TemporaryDirectory(dir=folder.parent) as tmp:
        stage = Path(tmp) / 'release'
        stage.mkdir()
        for name, data in files.items():
            path = stage / name
            path.write_bytes(data)
            path.chmod(0o755 if name in EXECUTABLES else 0o644)
        verify(stage, files)
        stage.rename(folder)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--check', action='store_true', help='verify a published release without building')
    group.add_argument('--fetch', action='store_true', help='download missing pinned AOSP headers before building')
    args = parser.parse_args()
    if args.check:
        files = published_files(OUTPUT)
        verify(OUTPUT, files)
    else:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=OUTPUT.parent) as tmp:
            build = rebuild(Path(tmp), args.fetch)
            files = package(build / 'candidate/fps-overlay', build / RELEASE, build / 'candidate/inventory.json',
                            installer=ROOT / 'scripts/install_release.sh', launcher=ROOT / 'scripts/device_run.sh')
            publish(OUTPUT, files)
    print(f'PASS {NAME}: M6k executable, matching v1 rollback, inventory and checksums')
    print(files[ARCHIVE + '.sha256'].decode().strip())
    print('Release:', OUTPUT)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f'release: {exc}')
