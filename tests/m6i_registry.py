#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Check the real capability registry, v4 loader and native-only guard locally."""
from pathlib import Path
from shutil import copyfile
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from loader_bundle import ROOT, compile_elf


def main():
    directory = ROOT / 'target/m6'
    directory.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory) as tmp:
        work = Path(tmp)
        host = work / 'registry'
        compile_elf(host, '-U_GNU_SOURCE', '-fPIE', '-pie', '-I', ROOT / 'src',
                    '-I', ROOT / 'shim', '-I', ROOT / 'probes/loader',
                    ROOT / 'src/backend.c', ROOT / 'src/native.c', Path(__file__).resolve().with_suffix('.c'),
                    '-Wl,--export-dynamic-symbol=fps_backend_v4', '-ldl', api=30)
        runtimes = ('libart.so', 'libartd.so', 'libandroid_runtime.so')
        # Copies, not symlinks: the runtime detector inspects actual link-map basenames.
        compile_elf(work / 'empty.so', '-shared', '-fPIC', '-x', 'c', '/dev/null', api=30)
        for name in (*runtimes, 'libart.so.test'):
            copyfile(work / 'empty.so', work / name)

        def run(case, variant=1):
            subprocess.run([host, case, str(variant)], cwd=work, check=True, timeout=5)

        run('registry')
        run('wrong-package-abi')
        print('PASS registry v1: 13 unique IDs, 3 eligible, unknown/composite/reserved IDs and wrong ABI rejected', flush=True)
        for case in (*runtimes, 'runtime-load', 'runtime-query', 'runtime-version'):
            run(case)
        print('PASS native-only: inert runtime names refused before load and during load, query and version', flush=True)
        for variant in (1, 2, 4):
            for case in ('ok', 'v2', 'load-failed', 'missing-entry', 'null', 'wrong-abi', 'short', 'oversized',
                         'misaligned', 'wrong-variant', 'unchecked', 'no-version', 'wrong-version',
                         'input-open', 'attach', 'input-close', 'detach-input'):
                run(case, variant)
        print('PASS FPSPACK2 fixture: all 10 offline IDs and composite requests refused before load')
        print('PASS full/draw/qpr2: exact SONAME, v4 table, input capabilities and single activation after success or failure')


if __name__ == '__main__':
    main()
