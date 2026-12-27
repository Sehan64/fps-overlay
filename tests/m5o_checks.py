#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""M5o: exercise SDK 33 lifetime and teardown offline, without a compositor."""
import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from m5m_graphics import android13, parcel
from build_backends import BIN, ROOT
from compat_manifest import ANDROID13_GUI


def declarations(work, flags):
    obj = work / 'api33.o'
    subprocess.run([*flags, '-I', ROOT / 'shim', '-c', ROOT / 'tests/m5o_api.cpp',
                    '-o', obj], check=True)
    names = set(subprocess.check_output([BIN / 'llvm-nm', '-uj', obj], text=True).splitlines())
    methods = {name for name in names if 'SurfaceComposerClient11Transaction' in name}
    assert methods == {ANDROID13_GUI['factory'], ANDROID13_GUI['clear'],
                       '_ZN7android21SurfaceComposerClient11Transaction4hideERKNS_2spINS_14SurfaceControlEEE',
                       '_ZN7android21SurfaceComposerClient11Transaction5applyEbb'}, methods
    assert {'_ZN7android6ParcelC1Ev', '_ZN7android6ParcelD1Ev'} <= names
    assert not any('AParcel_' in name for name in names)
    print('PASS API 33 declarations: platform Parcel, factory, clear, hide and apply only', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='download missing pinned Android 13 inputs')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Python assertions are required')
    (ROOT / 'target').mkdir(exist_ok=True)
    with TemporaryDirectory(dir=ROOT / 'target') as tmp:
        work = Path(tmp)
        flags = android13(work, args.fetch)
        declarations(work, flags)
        parcel(work, flags, 'm5o_transaction')
        for name in ('release_slots', 'm5o_teardown'):
            exe = work / name
            subprocess.run(['clang++', '-std=c++20', '-Wall', '-Wextra', '-Werror',
                            '-I', ROOT / 'shim', ROOT / 'tests' / (name + '.cpp'),
                            '-o', exe], check=True)
            subprocess.run([exe], check=True, timeout=15)


if __name__ == '__main__':
    main()
