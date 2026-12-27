#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Replay small synthetic DEX tables. No device or platform JAR is required."""
from pathlib import Path
from struct import pack, pack_into
import os
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
WIN = 'Landroid/view/IWindowManager;'
FPS = 'Landroid/window/ITaskFpsCallback;'
STACK = 'Landroid/app/ITaskStackListener;'


def uleb(value):
    return bytes([value]) if value < 128 else bytes([128 | (value & 127)]) + uleb(value >> 7)


def dex(iface, methods, *, base=0, version=39, returns=None):
    """One interface + Stub. Exercise container-relative offsets for v041."""
    stub = iface[:-1] + '$Stub;'
    returns = returns or {}
    types = sorted({iface, stub, 'I', 'V', *returns.values(), *(t for _, args, _ in methods for t in args)})
    fields = ['TRANSACTION_' + name for name, _, _ in methods]
    strings = sorted({*types, *fields, *(m[0] for m in methods)})
    h = 120 if version == 41 else 112
    data = bytearray(h)
    data[:8] = b'dex\n%03d\0' % version

    def table(index, count, size):
        off = len(data)
        pack_into('<II', data, index, count, base + off)
        data.extend(bytes(count * size))
        return off

    def append(raw):
        start = len(data)
        data.extend(raw)
        return base + start

    sid = table(56, len(strings), 4)
    tid = table(64, len(types), 4)
    proto = table(72, len(methods), 12)
    fid = table(80, len(fields), 8)
    mid = table(88, len(methods), 8)
    cls = table(96, 2, 32)
    for i, s in enumerate(strings):
        off = append(uleb(len(s)) + s.encode() + b'\0')
        pack_into('<I', data, sid + i*4, off)
    for i, t in enumerate(types):
        pack_into('<I', data, tid + i*4, strings.index(t))
    encoded = bytearray(uleb(len(fields)))
    virtual = bytearray([0, 0, 0, len(methods)])
    static = bytearray([len(fields), 0, 0, 0])
    for i, (name, args, code) in enumerate(methods):
        data.extend(bytes(-len(data) % 4))
        off = append(pack('<I', len(args)) + b''.join(pack('<H', types.index(t)) for t in args))
        pack_into('<III', data, proto + i*12, 0, types.index(returns.get(name, 'V')), off)
        pack_into('<HHI', data, mid + i*8, types.index(iface), i, strings.index(name))
        pack_into('<HHI', data, fid + i*8, types.index(stub), types.index('I'), strings.index(fields[i]))
        virtual.extend(uleb(int(i > 0)) + uleb(0x401) + b'\0')
        static.extend([int(i > 0), 0x18])
        encoded.extend(pack('<Bi', 0x64, code))
    for i, (t, flags, raw, values) in enumerate([(iface, 0x601, virtual, None), (stub, 0x401, static, encoded)]):
        off = append(raw)
        voff = append(values) if values else 0
        pack_into('<II16xII', data, cls + i*32, types.index(t), flags, off, voff)
    data.extend(bytes(-len(data) % 4))
    pack_into('<III', data, 32, len(data), h, 0x12345678)
    if version == 41:
        pack_into('<II', data, 112, base + len(data), base)
    return data


def replay(work):
    exe = work / 'resolve'
    subprocess.run([os.environ.get('CC', 'clang'), '-O2', '-Wall', '-Wextra', '-Werror',
                    ROOT / 'resolver/fps_resolve.c', '-o', exe, '-ldl', '-pthread'], check=True)

    def run(*entries, rc=5):
        jar = work / 'test.jar'
        with zipfile.ZipFile(jar, 'w') as archive:
            for i, blob in enumerate(entries):
                archive.writestr('classes' + (str(i+1) if i else '') + '.dex', blob,
                                 zipfile.ZIP_DEFLATED if i % 2 else zipfile.ZIP_STORED)
        r = subprocess.run([exe, jar], text=True, capture_output=True)
        assert r.returncode == rc, (r.stdout, r.stderr)
        return [int(line.split('=')[1]) for line in r.stdout.splitlines()]

    wm = [('registerTaskFpsCallback', ['I', FPS], 89), ('unregisterTaskFpsCallback', [FPS], 90)]
    cb = [('onFpsReported', ['F'], 4)]
    win = dex(WIN, wm)
    fps = dex(FPS, cb)
    expected = [89, 90, -1, -1, -1, 4, -1, -1]
    assert run(win, fps) == expected
    a = dex(WIN, wm, version=41)
    b = dex(FPS, cb, version=41, base=len(a))
    pack_into('<I', a, 112, len(a)+len(b))
    assert run(a+b) == expected
    assert run(win, fps, fps, rc=6)[5] == -2
    wrong = dex(FPS, [('onFpsReported', ['I'], 4)])
    assert run(win, wrong, rc=6)[5] == -2
    optional = dex(STACK, [('onTaskFocusChanged', ['Z', 'I'], 2)])
    assert run(win, fps, optional, rc=6) == expected[:6] + [-2, -1]
    collision = dex(WIN, wm + [('vendorMethod', ['I'], 89)])
    assert run(collision, fps, rc=6)[:2] == [-2, 90]
    assert run(win, fps, b'truncated', rc=7) == [-1]*8
    pack_into('<I', b, 116, 0)
    assert run(a+b, rc=7) == [-1]*8
    assert run(win, fps[:-1], rc=7) == [-1]*8
    print('PASS DEX 039/041, stored/deflated, optional groups, wrong types/order, duplicate, collision, incomplete scans')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as directory:
        replay(Path(directory))
