#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Exercise the read-only gate on Android with local copies of the M6 ELFs."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from build_backends import LIBS, VARIANTS
from loader_bundle import ROOT, SHA, SOURCE, STUBS, compile_elf, pack, readelf

TARGET = ROOT / 'target/m6'
PROFILE = 'Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys'


def patch(data, old, new):
    assert len(old) == len(new) and data.count(old) == 1, old
    return data.replace(old, new)


def check(work):
    fixture = work / 'fixture'
    compile_elf(fixture, '-fPIE', '-pie', '-I', SHA, '-I', SOURCE, '-I', ROOT / 'src',
                '-I', ROOT / 'shim', ROOT / 'src/attest.c', ROOT / 'tests/m6i_attest.c',
                SOURCE / 'bundle.c', SHA / 'sha256.c', '-Wl,--wrap=__system_property_get',
                '-Wl,--wrap=sysconf', '-Wl,--wrap=open', '-ldl', api=30)
    backends = {i: (TARGET / 'backends' / lib).read_bytes() for i, lib in VARIANTS.items()}
    binary = work / 'runner'
    binary.write_bytes(pack(fixture.read_bytes(), backends, abi=4))
    binary.chmod(0o700)

    def run(*variants, fp=PROFILE, sdk='36', full='36.0', page=4096, abi='arm64-v8a'):
        env = {**os.environ, 'ro.build.fingerprint': fp, 'ro.build.version.sdk': sdk,
               'ro.build.version.sdk_full': full, 'TEST_PAGE': str(page), 'ro.product.cpu.abi': abi}
        return subprocess.check_output([binary, *map(str, variants)], cwd=work, env=env,
                                       text=True, timeout=5).splitlines()

    for lib in ('libgui.so', 'libbinder.so', 'libnativewindow.so', 'libutils.so',
                'libc++.so', 'libbinder_ndk.so'):
        shutil.copyfile(LIBS / lib, work / lib)
    # The checked link fixture omits libc and libdl. Give the NDK stubs the
    # M5h test IDs in this temporary directory; no test DSO ever executes.
    for lib, expected in [('libc.so', '689f70e47e9c62113347255e5a7d26d3'),
                          ('libdl.so', '75ace89fd123d9cadc8130779cd80a52')]:
        stub = STUBS.parent / '36' / lib
        current = re.search(r'Build ID: (\w+)', readelf(stub, '-n'))[1]
        (work / lib).write_bytes(patch(stub.read_bytes(), bytes.fromhex(current), bytes.fromhex(expected)))

    full, draw = run(1, 2)
    for i, report in enumerate((full, draw), 1):
        strong = sum(' UND ' in line and ' GLOBAL ' in line
                     for line in readelf(TARGET / 'backends' / VARIANTS[i], '--dyn-syms').splitlines())
        assert report.startswith(f'abi=arm64-v8a ids=pinned exports={strong} '), report
        assert ('libbinder.so=' in report) == (i == 1)
    assert run(1, full='') == [full]
    assert run(1, fp='other', page=16384) == [full.replace('ids=pinned', 'ids=observed')]
    assert run(1, page=16384) == ['unqualified page size']
    assert run(1, page=8192, fp='other') == ['unqualified page size']
    assert run(2, abi='x86_64') == ['unsupported CPU ABI']
    assert run(1, sdk='35') == ['unsupported SDK or missing fingerprint']
    assert run(1, fp='') == ['unsupported SDK or missing fingerprint']
    assert run(1, fp='other', full='') == ['expected SDK 36.0']
    assert run(4) == ['expected SDK 36.1']
    assert run(1, 2, 4, full='36.1') == ['expected SDK 36.0'] * 2 + [
        'libgui.so: incompatible Transaction exports']
    assert run(3, 8, 0) == ['unknown graphics variant'] * 3
    print('PASS packaged ELF import counts, ABI, SDK/minor, page, firmware and Transaction family')

    binder = work / 'libbinder.so'
    before = binder.read_bytes()
    build = bytes.fromhex(re.search(r'libbinder\.so=(\w+)', full)[1])
    binder.write_bytes(patch(before, build, bytes([1]) * len(build)))
    assert run(1, 2) == ['libbinder.so: build ID changed', draw]
    binder.unlink()
    assert run(2, 1) == [draw, 'libbinder.so: cannot open']
    binder.write_bytes(before[:96])
    assert run(1) == ['libbinder.so: invalid ARM64 ELF']
    binder.write_bytes(before)
    assert run(1) == [full]
    print('PASS input-only build ID change, missing or truncated library, draw isolation and rollback')

    for old, new, expected in [
            (b'AHardwareBuffer_lock\0', b'AHardwareBuffer_lost\0', 'missing or incompatible export'),
            (b'LIBNATIVEWINDOW_PLATFORM\0', b'LIBNATIVEWINDOW_VERSIONX\0', 'missing or incompatible export'),
            (b'libnativewindow.so\0', b'libnativewindow.xx\0', 'invalid backend ELF'),
            (b'libfps_draw_v4.so\0', b'libfps_draw_v3.so\0', 'invalid backend ELF'),
            (b'fps_backend_v4\0', b'fps_backend_v3\0', 'missing fps_backend_v4')]:
        changed = patch(backends[2], old, new)
        binary.write_bytes(pack(fixture.read_bytes(), {2: changed}, abi=4))
        result, = run(2)
        assert result.startswith(expected), (old, result)
    print('PASS re-packed missing export, wrong GNU version, dependency, SONAME and query rejection')


if __name__ == '__main__':
    with TemporaryDirectory(dir=TARGET, prefix='attest-') as work:
        check(Path(work))
