#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Run only --compat against temporary v1/v2 launcher packages on ARM64 Android."""
from hashlib import sha256
import json
from pathlib import Path
from struct import Struct, pack_into
import subprocess
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1] / 'target'
RELEASE = 'aarch64-linux-android/release/fps-overlay'
CANDIDATE = ROOT / 'm6/candidate'
M5G = '155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0'
ENTRY = Struct('<IIQQ32s')
FOOTER = Struct('<8sIIQ32s')


def seal(data):
    return data[:-32] + sha256(data[:-32]).digest()


def assemble(launcher, modules):
    # Independent writer for validly hashed but structurally incorrect updates.
    buf = bytearray(launcher)
    index = bytearray()
    for key, abi, payload in modules:
        buf.extend(bytes(-len(buf) % 16384))
        index.extend(ENTRY.pack(key, abi, len(buf), len(payload), sha256(payload).digest()))
        buf.extend(payload)
    buf.extend(index)
    buf.extend(FOOTER.pack(b'FPSPACK2', 2, len(modules), len(launcher), bytes(32)))
    return seal(buf)


def split(data, version):
    magic, fmt, count, end, digest = FOOTER.unpack_from(data, -FOOTER.size)
    assert (magic, fmt, count) == (f'FPSPACK{version}'.encode(), version, 13 if version == 2 else 3)
    start = len(data) - FOOTER.size - ENTRY.size * count
    assert digest == sha256(data[0 if version == 2 else start:-32]).digest()
    modules = []
    for i in range(count):
        key, abi, pos, size, checksum = ENTRY.unpack_from(data, start + ENTRY.size * i)
        payload = data[pos:pos + size]
        assert (key, abi) == (1 << i, 4 if i < 11 else 1)
        assert len(payload) == size and sha256(payload).digest() == checksum
        modules.append((key, abi, payload))
    return data[:end], modules


def malformed(data, launcher, modules):
    index = len(data) - FOOTER.size - len(modules) * ENTRY.size
    first = ENTRY.unpack_from(data, index)[2]
    for name, pos in [('index', index), ('payload', first), ('digest', -1)]:
        damaged = bytearray(data)
        damaged[pos] ^= 1
        yield name, damaged, 'index digest mismatch'
    damaged = bytearray(data)
    damaged[first] ^= 1
    yield 'payload hash', seal(damaged), 'payload digest mismatch'
    assert first > len(launcher)
    damaged = bytearray(data)
    damaged[first - 1] = 1
    yield 'padding hash', damaged, 'index digest mismatch'
    yield 'padding', seal(damaged), 'nonzero v2 padding'
    yield 'truncated', data[:-1], 'invalid footer'
    yield 'trailing byte', seal(data[:index] + b'0' + data[index:]), 'unexpected trailing bytes'
    yield 'missing listener', assemble(launcher, modules[:-1]), 'incomplete v2 inventory'
    for name, offset, value, reason in [
            ('version', -48, 3, 'invalid footer'),
            ('empty', -44, 0, 'invalid entry count'),
            ('capacity', -44, 17, 'invalid entry count'),
            ('duplicate', index + ENTRY.size, 1, 'duplicate backend'),
            ('unknown', index, 1 << 31, 'wrong v2 module ID or ABI'),
            ('composite', index, 3, 'wrong v2 module ID or ABI'),
            ('graphics ABI', index + 4, 1, 'wrong v2 module ID or ABI'),
            ('listener ABI', index + 11 * ENTRY.size + 4, 4, 'wrong v2 module ID or ABI')]:
        damaged = bytearray(data)
        pack_into('<I', damaged, offset, value)
        yield name, seal(damaged), reason
    for name, offset, value in [('misaligned', index + 8, first + 1),
                                ('overlap', index + ENTRY.size + 8, first),
                                ('overflow', index + 16, 2**64 - 1)]:
        damaged = bytearray(data)
        pack_into('<Q', damaged, offset, value)
        yield name, seal(damaged), 'invalid payload range'
    yield 'listener SDK swap', assemble(launcher, modules[:-2] + [
        (2048, 1, modules[-1][2]), (4096, 1, modules[-2][2])]), 'wrong v2 module ELF'
    for name, i, old, new in [
            ('class', 0, b'\x7fELF\x02', b'\x7fELF\x01'),
            ('dependency', 1, b'libgui.so\0', b'libbad.so\0'),
            ('SONAME', 3, b'libfps_android15_v4.so\0', b'libfps_android14_v4.so\0'),
            ('query', 12, b'fps_listener_v1\0', b'fps_listener_v2\0')]:
        key, abi, payload = modules[i]
        assert len(old) == len(new) and old in payload
        changed = modules.copy()
        changed[i] = key, abi, payload.replace(old, new)
        yield name, assemble(launcher, changed), ('invalid backend ELF' if name == 'class'
                                                 else 'wrong v2 module ELF')


def check(path, version=None, reason=None):
    p = subprocess.run([path, '--compat'], stdin=subprocess.DEVNULL, capture_output=True,
                       text=True, timeout=10, cwd=path.parent)
    assert p.stdout.startswith('mode=passive ') and 'probe backend=' not in p.stdout, p
    if reason is not None:
        assert p.returncode == 1 and p.stderr.strip() == 'compat: package: ' + reason, p
        return
    assert p.returncode == 0 and not p.stderr, p
    assert f'package={version} abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none' in p.stdout, p
    assert ('inventory=13 eligibleMask=7 offlineMask=8184' in p.stdout) == (version == 2), p
    return p.stdout


def exercise(work):
    original = (ROOT / 'm6' / RELEASE).read_bytes()
    data = (CANDIDATE / 'fps-overlay').read_bytes()
    inv = json.loads((CANDIDATE / 'inventory.json').read_bytes())
    assert len(data) == inv['bytes'] and sha256(data).hexdigest() == inv['sha256']
    launcher, modules = split(data, 2)
    assert sha256(launcher).hexdigest() == inv['launcher_sha256']
    assert [sha256(m[2]).hexdigest() for m in modules] == [m['sha256'] for m in inv['modules']]
    assert assemble(launcher, modules) == data
    split(original, 1)
    installed = work / 'fps-overlay'
    staged = work / 'fps-overlay.next'

    def stage(blob):
        staged.write_bytes(blob)
        staged.chmod(0o700)

    stage(original)
    baseline = check(staged, 1)
    staged.replace(installed)
    stage(data)
    report = check(staged, 2)
    staged.replace(installed)
    print('PASS v1 to v2: complete inventory, eligible mask 7, offline mask 8184')
    for name, blob, reason in malformed(data, launcher, modules):
        stage(blob)
        check(staged, reason=reason)
        print(f'PASS {name}: {reason}')
    stage(data)
    with staged.open('r+b') as file:
        file.truncate((256 << 20) + 1)
    check(staged, reason='invalid package size')
    print('PASS sparse oversize file: invalid package size')
    legacy = ROOT / 'm5g-qualified' / RELEASE
    if legacy.is_file():
        old = legacy.read_bytes()
        assert sha256(old).hexdigest() == M5G
        old_launcher, _ = split(old, 1)
        stage(assemble(old_launcher, modules))
        check(staged, reason='invalid footer')
        print('PASS M5g launcher refuses v2 inventory')
    else:
        print('SKIP M5g launcher: qualified package absent')
    assert installed.read_bytes() == data and check(installed, 2) == report
    stage(original)
    assert check(staged, 1) == baseline
    staged.replace(installed)
    assert installed.read_bytes() == original and check(installed, 1) == baseline
    assert list(work.iterdir()) == [installed]
    print('PASS rejected stages preserved v2; rollback restored v1 and its report; no extraction')


if __name__ == '__main__':
    with TemporaryDirectory(dir=ROOT / 'm6', prefix='bundle-') as tmp:
        exercise(Path(tmp))
