#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Offline M6j DSO checks. Never load a module, including the modified copies."""
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from m6j_modules import TARGET, audit, collect


def reject(variant, path, expected):
    try:
        audit(variant, path)
    except ValueError as exc:
        if expected not in str(exc):
            raise
    else:
        raise AssertionError(f'{variant} accepted {expected} corruption')


def main():
    modules = collect()
    reject(3, modules[1], 'unknown module')
    reject(2048, modules[4096], 'API 31')
    reject(4096, modules[2048], 'API 32')
    reject(128, modules[64], 'SONAME')
    print('PASS listener API, QPR2 SONAME, composite ID refusals')
    with TemporaryDirectory(dir=TARGET) as directory:
        path = Path(directory) / 'module.so'
        data = modules[2].read_bytes()
        for old, new, message in (
                (b'\x7fELF\x02', b'\x7fELF\x01', 'ARM64'),
                (b'libutils.so\0', b'libother.so\0', 'dependencies'),
                (b'fps_backend_v4\0', b'fps_backend_v3\0', 'exports'),
                (b'LIBNATIVEWINDOW_PLATFORM\0', b'LIBNATIVEWINDOW_VERSIONX\0', 'not provided'),
                (b'AHardwareBuffer_lock\0', b'AHardwareBuffer_lost\0', 'not provided')):
            assert data.count(old) == 1 and len(old) == len(new)
            path.write_bytes(data.replace(old, new))
            reject(2, path, message)
        print('PASS wrong ELF class, dependency, query, GNU version and unavailable symbol')

        # Lower one PT_LOAD alignment, keeping the 4 KiB loader contract.
        payload = bytearray(data)
        phoff, = struct.unpack_from('<Q', data, 32)
        size, count = struct.unpack_from('<HH', data, 54)
        first = next(i for i in range(phoff, phoff + count * size, size)
                     if struct.unpack_from('<I', data, i) == (1,))
        struct.pack_into('<Q', payload, first + 48, 4096)
        path.write_bytes(payload)
        reject(2, path, 'segment')
        print('PASS refusal of a 4 KiB-only PT_LOAD')

        # libc and libdl both advertise LIBC. Change only the version provider
        # for libc's version in .gnu.version_r; a union check would accept this.
        string = data.index(b'libc.so\0') - data.index(b'\0__cxa_finalize\0')
        wrong = data.index(b'libdl.so\0') - data.index(b'\0__cxa_finalize\0')
        original = struct.pack('<HHI', 1, 2, string)
        assert data.count(original) == 1
        path.write_bytes(data.replace(original, struct.pack('<HHI', 1, 2, wrong)))
        reject(2, path, 'not provided')
        print('PASS refusal of a valid version attributed to the wrong direct library')


if __name__ == '__main__':
    main()
