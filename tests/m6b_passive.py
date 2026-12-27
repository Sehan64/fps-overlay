#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Run both API 30 builds locally on Android. Only the launcher has a bundle."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import re
import subprocess
from struct import unpack_from
from tempfile import TemporaryDirectory


SCRATCH = Path(__file__).resolve().parents[1] / 'target/m6'
# Loading libbinder_ndk is expected. Opening a driver, starting a pool or
# exec'ing an off-screen graphics trial would cross the passive boundary.
ACTIVE = re.compile(r'/dev/(?:binderfs/|(?:hw|vnd)?binder\b)|\bBINDER_[A-Z_]+|'
                    r'\b(?:clone3?|fork|vfork)\(|/data/local/tmp/fps_overlay\.lock|'
                    r'\blib(?:ui|input|artd?|android_runtime|fps_\w+)\.so\b')


PRIVATE = re.compile(r'/lib(?:gui|utils|binder(?:_ndk)?|nativewindow|c\+\+|c|dl)\.so\b')
MUTATION = re.compile(
    r'\bO_(?:WRONLY|RDWR|CREAT|TRUNC|APPEND|TMPFILE)\b|'
    r'\b(?:creat|memfd_create|mkdir(?:at)?|mknod(?:at)?|rename(?:at2?)?|(?:un|sym)?link(?:at)?|'
    r'rmdir|f?truncate|copy_file_range|sendfile|splice|vmsplice|tee|pwrite(?:64|v2?)?)\(|'
    r'\bwritev?\((?![12](?:<|,))')


def inventory(binary):
    data = binary.read_bytes()
    magic, version, count, end = unpack_from('<8sIIQ', data, len(data) - 56)
    if (magic, version, count) not in ((b'FPSPACK1', 1, 3), (b'FPSPACK2', 2, 13)):
        raise ValueError('unexpected package inventory')
    index = len(data) - (count + 1) * 56
    start = 0 if version == 2 else index
    if index <= 0 or not 0 < end < index or sha256(data[start:-32]).digest() != data[-32:]:
        raise ValueError('bad package size or digest')
    entries = {}
    for i in range(count):
        key, abi, offset, size, digest = unpack_from('<IIQQ32s', data, index + i * 56)
        if key != 1 << i or abi != (4 if i < 11 else 1):
            raise ValueError('unexpected module ID or ABI')
        if (offset != (end + 16383) & ~16383 or size == 0 or offset + size > index
                or sha256(data[offset:offset + size]).digest() != digest):
            raise ValueError('wrong payload range or digest')
        entries[key] = (size, offset)
        end = offset + size
    if end != index:
        raise ValueError('unexpected trailing bytes')
    return version, len(data), entries


def check_trace(trace, binary, package, status, report):
    # Positive controls catch disabled tracing, truncated output and a launcher
    # that prints a plausible --compat report without ever reading its package.
    if (len(re.findall(r'\bexecve(?:at)?\(', trace)) != 1
            or 'libbinder_ndk.so' not in trace or f'exit_group({status})' not in trace):
        raise ValueError('expected one traced executable, Binder NDK linkage and a clean exit')
    # One full index check; each inspected candidate reopens the package
    # and reads only its own indexed payload. No executable DSO mappings.
    expected = []
    if package:
        version, length, entries = inventory(binary)
        if f'\npackage={version} ' not in report:
            raise ValueError('reported package version disagrees with footer')
        expected.append((length, 0))
        for name in re.findall(r'^candidate=(\w+) ', report, re.M):
            expected.extend([(length, 0), entries[{'full': 1, 'draw': 2, 'qpr2': 4}[name]]])
    observed = []
    for line in trace.splitlines():
        if ACTIVE.search(line) or MUTATION.search(line) or (observed and 'PROT_EXEC' in line):
            raise ValueError(f'unexpected active operation: {line}')
        if not re.search(r'\b(?:mmap|openat2?)\(', line):
            continue
        own = 'mmap(' in line and f'<{binary}>' in line
        # libbinder_ndk brings in libbinder, libc++ and libutils at process
        # startup. After the first package read, even those may only be data.
        if not observed and not own and '/libgui.so' not in line and '/libnativewindow.so' not in line:
            continue
        if not own and not PRIVATE.search(line):
            if observed and '.so' in line:
                raise ValueError(f'unexpected library access: {line}')
            continue
        if package and re.search(r'openat\(.*?, "/system/lib64/[^/]+\.so", O_RDONLY\|O_CLOEXEC\) = ', line):
            continue
        match = re.search(r'mmap\(NULL, (\d+), PROT_READ, MAP_PRIVATE, \d+<([^>]+)>, (0x[0-9a-f]+|0)\) = 0x', line)
        if not package or not match:
            raise ValueError(f'unexpected library or package access: {line}')
        size, path, offset = match.groups()
        mapping = (int(size), int(offset, 0))
        if own:
            observed.append(mapping)
        elif mapping != (Path(path).stat().st_size, 0):
            raise ValueError(f'expected complete read-only library mapping: {line}')
    if observed != expected:
        raise ValueError(f'expected {expected} package reads, got {observed}')
    if report.count(' attestation=ok ') > trace.count('</system/lib64/libgui.so>, 0) = 0x'):
        raise ValueError('missing read-only libgui inspection')


def run(binary, flag, log, status=0):
    result = subprocess.run(
        ['strace', '-f', '-qq', '-y', '-s', '4096', '-o', log,
         '-e', 'trace=%process,%file,ioctl,mmap,mprotect,memfd_create,ftruncate,'
               'write,writev,pwrite64,pwritev,pwritev2,copy_file_range,sendfile,splice,vmsplice,tee',
         '-E', 'LD_PRELOAD',
         '-E', 'LD_LIBRARY_PATH', '--', binary, flag],
        stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=15,
    )
    if result.returncode != status:
        raise ValueError(f'{binary} {flag} exited {result.returncode}: {result.stderr}')
    trace = log.read_text()
    package = flag == '--compat' and status == 0
    check_trace(trace, binary, package, status, result.stdout)
    if package:
        if not re.search(r'\bwritev?\(1[<,]', trace):
            raise ValueError('missing traced report output')
        # The real trace passed. Each injected operation alone must fail.
        for operation in ('openat(AT_FDCWD, "temp", O_WRONLY|O_CREAT, 0600)',
                          'write(3</tmp/temp>, "bytes", 5)', 'renameat(0, "a", 0, "b")',
                          'memfd_create("tmp", 0)', 'mprotect(NULL, 4096, PROT_READ|PROT_EXEC)',
                          'openat(AT_FDCWD, "/dev/binder", O_RDONLY)', 'clone(0)'):
            try:
                check_trace(trace + '\n' + operation, binary, True, status, result.stdout)
            except ValueError:
                continue
            raise ValueError(f'trace accepted active operation: {operation}')
    if result.stderr and not status or result.stdout and status:
        raise ValueError(f'unexpected output stream for {binary} {flag}: {result}')
    return result.stderr if status else result.stdout


def check(binary, launcher, log, sdk):
    usage = run(binary, '--help', log)
    if (usage != run(binary, '-h', log) or not usage.startswith('usage: fps-overlay ')
            or usage.count('\n') != 1 or '--terminal' not in usage or '--help' not in usage
            or '--layer-fps' not in usage or ('--compat' in usage) != launcher):
        raise ValueError(f'wrong help for {binary}: {usage!r}')
    if sdk != '30':
        refusal = run(binary, '--layer-fps', log, status=1)
        if refusal != 'layer FPS unavailable: --layer-fps requires Android 11 (SDK 30)\n':
            raise ValueError(f'wrong layer estimate refusal: {refusal!r}')
        print(f'PASS SDK {sdk}: --layer-fps refused without lock, child process or Binder activity')
    if launcher:
        report = run(binary, '--compat', log)
        version, _, _ = inventory(binary)
        expected = (rf'mode=passive sdk={sdk} fingerprint=\S+ qualified=(?:true|false) '
                    rf'page={os.sysconf("SC_PAGESIZE")} sdk_full=\S*\n'
                    rf'package={version} abi=4 full=true draw=true binderPoolStarts=0 '
                    r'activeChecks=none qpr2=true\n')
        if version == 2:
            expected += r'inventory=13 eligibleMask=7 offlineMask=8184\n'
        expected += r'registry=1 provider=(?:window_manager|sf_listener|none) metric=(?:task_fps|none) cpu=\S+\n'
        if sdk == '36':
            known = ' qualified=true ' in report
            variants = ['qpr2'] if ' sdk_full=36.1\n' in report else (
                ['full', 'draw'] if known or ' sdk_full=36.0\n' in report else [])
            for name in variants:
                ok = (r'ok elf=arm64-v8a ids=' + ('pinned' if known else 'observed') +
                      r' exports=[1-9]\d*(?: lib[\w+]+\.so=[0-9a-f]{2,128})+')
                expected += f'candidate={name} attestation=' + (ok if known else rf'(?:{ok}|failed reason=\S+)') + '\n'
        if sdk == '30':
            expected += 'layer FPS source=sf_latency metric=layer_fps optIn=--layer-fps qualified=false activeChecks=none\n'
        if not re.fullmatch(expected, report):
            raise ValueError(f'unexpected passive report: {report!r}')
        result = f'v{version} package read-only, no extraction'
    else:
        error = run(binary, '--compat', log, status=2)
        if error != 'fps-overlay: --compat requires graphics\n' + usage:
            raise ValueError(f'unexpected terminal rejection: {error!r}')
        result = 'terminal rejected --compat'
    print(f'PASS {binary}: --help, -h, --compat ({result}), no Binder or graphics activity')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('launcher', type=Path, help='three-module v1 or thirteen-module v2 launcher')
    parser.add_argument('terminal', type=Path, help='terminal-only executable')
    args = parser.parse_args()
    sdk = subprocess.check_output(['/system/bin/getprop', 'ro.build.version.sdk'], text=True, timeout=5).strip()
    if not re.fullmatch(r'[0-9]+', sdk):
        raise ValueError('invalid SDK property')
    SCRATCH.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=SCRATCH, prefix='passive-') as work:
        for path, launcher in ((args.launcher, True), (args.terminal, False)):
            check(path.resolve(strict=True), launcher, Path(work) / 'syscalls', sdk)
