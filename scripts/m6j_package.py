#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Build or reproduce the offline FPSPACK2 candidate from audited ARM64 inputs."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from build_backends import RELEASE
from loader_bundle import ALIGN, ENTRY, FOOTER, audit_launcher, pack
from m6j_modules import LISTENERS, REVISIONS, TARGET, audit, collect
from m6j_run import MAX_PACKAGE, encode, read, receipt

CANDIDATE = TARGET / 'candidate'


def assemble(work):
    # Inspect a snapshot. No adjacent manifest and no subsequent read of a
    # build output may substitute a different file for the bytes we audited.
    launcher = read(TARGET / 'launcher' / RELEASE, MAX_PACKAGE)
    base = work / 'launcher'
    base.write_bytes(launcher)
    audit_launcher(base)
    data = bytearray(launcher)
    entries = bytearray()
    records = []
    rollback = {}
    for key, path in collect().items():
        payload = read(path, MAX_PACKAGE)
        offset = (len(data) + ALIGN - 1) // ALIGN * ALIGN
        if offset + len(payload) > MAX_PACKAGE:
            raise ValueError('candidate exceeds size limit')
        obj = work / str(key) / path.name
        obj.parent.mkdir()
        obj.write_bytes(payload)
        info = audit(key, obj)
        if key in (1, 2, 4):
            rollback[key] = payload
        abi = 1 if key in LISTENERS else 4
        role = 'listener' if abi == 1 else 'full' if key == 1 else 'draw'
        policy = {1: 'profile-or-experimental', 2: 'profile-or-experimental',
                  4: 'experimental'}.get(key, 'offline')
        digest = sha256(payload).digest()
        entries.extend(ENTRY.pack(key, abi, offset, len(payload), digest))
        data.extend(bytes(offset - len(data)))
        data.extend(payload)
        records.append(dict(id=key, sdk=REVISIONS[key], abi=abi, role=role, policy=policy,
                            soname=path.name, offset=offset, bytes=len(payload),
                            sha256=digest.hex(), **info))
    if read(TARGET / RELEASE, MAX_PACKAGE) != pack(launcher, rollback, abi=4):
        raise ValueError('v1 rollback package does not match the launcher and active modules')
    data.extend(entries)
    data.extend(FOOTER.pack(b'FPSPACK2', 2, len(records), len(launcher)))
    data.extend(sha256(data).digest())
    manifest = encode(dict(schema='fps-overlay.inventory.v2', format=2, registry=1,
                           abi='arm64-v8a', bytes=len(data), sha256=sha256(data).hexdigest(),
                           launcher_sha256=sha256(launcher).hexdigest(), modules=records))
    # Use the portable reader as an independent index and SDK policy check.
    receipt('36.0', manifest, b'', data)
    binary = work / 'fps-overlay'
    binary.write_bytes(data)
    binary.chmod(0o755)
    audit_launcher(binary)
    result = subprocess.run([binary, '--compat'], capture_output=True, text=True, timeout=15)
    if (result.returncode or result.stderr or 'inventory=13 eligibleMask=7 offlineMask=8184\n'
            not in result.stdout or 'binderPoolStarts=0 activeChecks=none' not in result.stdout):
        raise ValueError(f'candidate inspection failed: {result.stdout} {result.stderr}')
    (work / 'inventory.json').write_bytes(manifest)
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='recreate and compare without publishing')
    args = parser.parse_args()
    with TemporaryDirectory(dir=TARGET, prefix='pack-') as temp:
        work = Path(temp)
        records = assemble(work)
        for name in ('fps-overlay', 'inventory.json'):
            src, dest = work / name, CANDIDATE / name
            data = src.read_bytes()
            if args.check:
                if read(dest, MAX_PACKAGE) != data:
                    raise ValueError(f'non-reproducible {name}')
            else:
                CANDIDATE.mkdir(exist_ok=True)
                src.replace(dest)
            print(f'{name} bytes={len(data)} sha256={sha256(data).hexdigest()}')
        for m in records:
            print(f'{m["id"]:4} SDK {m["sdk"]:4} {m["role"]:8} {m["policy"]:23} '
                  f'imports={len(m["imports"])} fixtureGaps={len(m["gaps"])}')
        print('PASS FPSPACK2', 'byte comparison' if args.check else 'candidate',
              'and matching FPSPACK1 rollback; no qualification')


if __name__ == '__main__':
    main()
