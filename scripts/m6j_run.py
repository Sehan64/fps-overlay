#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Check an extracted M6j kit, or collect a short smoke test. Never qualifies a build."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import signal
from struct import unpack_from
import subprocess
import sys
from tempfile import mkdtemp

SDKS = ('30', '31', '32', '33', '34', '35', '36.0', '36.1', '37.0', '37.2')
KINDS = ('physical', 'emulator')
CODES = {'passed': 0, 'failed': 1, 'inconclusive': 3, 'incomplete': 4, 'invalid': 5, 'interrupted': 130}
MODULES = ('36.0', '36.0', '36.1', '35', '34', '33', '37.0', '37.2', '30', '31', '32', '31', '32')
NAMES = ('full', 'draw', 'qpr2', 'android15', 'android14', 'android13', 'android17',
         'android17_qpr2', 'android11', 'android12', 'android12l')
MAX_PACKAGE = 256 << 20
# Mirrors select_attach_mode in src/main.rs; a profile is not an M6j qualification.
PROFILES = (
    'Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys',
    'OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys',
)


def require(test, message):
    if not test:
        raise ValueError(message)


def read(path, limit=2 << 20):
    require(not path.is_symlink() and path.is_file() and path.stat().st_size <= limit,
            f'missing, linked or oversized file: {path}')
    return path.read_bytes()


def encode(record):
    return (json.dumps(record, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def decode(data):
    def unique(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs), 'duplicate JSON field')
        return obj
    result = json.loads(data, object_pairs_hook=unique)
    require(isinstance(result, dict), 'expected object')
    encode(result)
    return result


def policy(sdk):
    require(sdk in SDKS, 'unknown SDK')
    listener = sdk in ('31', '32')
    source = 'sf_latency' if sdk == '30' else 'sf_listener' if listener else 'window_manager'
    modes = {'36.0': ['full', 'draw-only', 'terminal'], '36.1': ['draw-only', 'terminal']}
    return dict(provider=source, metric='layer_fps' if sdk == '30' else 'task_fps',
                modes=[] if listener else modes.get(sdk, ['terminal']),
                modules=[1 << i for i, key in enumerate(MODULES) if key == sdk])


def receipt(sdk, inventory, runner, package=None):
    """Build a portable receipt. Review can reconstruct it without the executable."""
    inv = decode(inventory)
    require(inv['schema'] == 'fps-overlay.inventory.v2' and inv['format'] == 2 and inv['registry'] == 1
            and inv['abi'] == 'arm64-v8a' and len(inv['modules']) == len(MODULES)
            and type(inv['bytes']) is int and 0 < inv['bytes'] <= MAX_PACKAGE, 'wrong inventory')
    if package is not None:
        require(len(package) == inv['bytes'] and sha256(package).hexdigest() == inv['sha256']
                and len(package) > 56 * (1 + len(MODULES)), 'wrong package digest or size')
        magic, version, count, end, digest = unpack_from('<8sIIQ32s', package, len(package) - 56)
        require((magic, version, count) == (b'FPSPACK2', 2, len(MODULES)) and 0 < end < len(package)
                and sha256(package[:-32]).digest() == digest
                and sha256(package[:end]).hexdigest() == inv['launcher_sha256'], 'bad footer or launcher')
        index = len(package) - 56 * (count + 1)
    hashes = {}
    for i, (m, revision) in enumerate(zip(inv['modules'], MODULES)):
        key, abi = 1 << i, 4 if i < 11 else 1
        name = 'libfps_listener_v1.so' if abi == 1 else f'libfps_{NAMES[i]}_v4.so'
        role = 'listener' if abi == 1 else 'full' if i == 0 else 'draw'
        gate = 'profile-or-experimental' if i < 2 else 'experimental' if i == 2 else 'offline'
        require((m['id'], m['abi'], m['sdk'], m['role'], m['policy'], m['soname']) ==
                (key, abi, revision, role, gate, name) and type(m['id']) is int
                and re.fullmatch('[0-9a-f]{64}', m['sha256']), 'wrong module or policy')
        hashes[str(key)] = m['sha256']
        if package is not None:
            actual = unpack_from('<IIQQ32s', package, index + 56 * i)
            offset, size = m['offset'], m['bytes']
            require(actual == (key, abi, offset, size, bytes.fromhex(m['sha256']))
                    and offset == (end + 16383) // 16384 * 16384 and not any(package[end:offset])
                    and size > 0 and offset + size <= index
                    and sha256(package[offset:offset + size]).digest() == actual[-1], 'bad payload or index')
            end = offset + size
    if package is not None:
        require(end == index, 'trailing bytes')
    return dict(schema='fps-overlay.preparation.v2', sdk=sdk, package=inv['sha256'],
                launcher=inv['launcher_sha256'], inventory=sha256(inventory).hexdigest(),
                runner=sha256(runner).hexdigest(), hashes=hashes, policy=policy(sdk), qualified=False)


def verify(root):
    expected = {'preparation.json', 'inventory.json', 'run.py', 'fps-overlay'}
    require({p.name for p in root.iterdir()} == expected, 'extract to a fresh directory; keep runs outside it')
    prepared = read(root / 'preparation.json')
    record = receipt(decode(prepared)['sdk'], read(root / 'inventory.json'), read(root / 'run.py'),
                     read(root / 'fps-overlay', MAX_PACKAGE))
    require(prepared == encode(record), 'preparation mismatch')
    return record


def identity(adb, sdk, serial):
    require(adb('get-serialno') == serial, 'wrong serial')

    def prop(key):
        return adb('shell', 'getprop', 'ro.' + key)
    major, minor = prop('build.version.sdk'), prop('build.version.sdk_full')
    require(major == sdk.split('.')[0] and (minor == sdk if '.' in sdk else minor in ('', sdk + '.0')),
            f'need SDK {sdk}, got {major} / {minor}')
    abi, page = prop('product.cpu.abi'), adb('shell', 'getconf', 'PAGE_SIZE')
    uid, selinux = adb('shell', 'id', '-u'), adb('shell', 'getenforce')
    fp = prop('build.fingerprint')
    require(abi == 'arm64-v8a' and page in ('4096', '16384') and uid == '2000'
            and selinux == 'Enforcing' and re.fullmatch(r'\S+', fp), 'unsupported target')
    return dict(sdk=major, sdk_full=minor, fingerprint=fp, page=int(page), abi=abi, uid=2000, selinux=selinux)


def passive(log, sdk, target):
    lines = log.splitlines()
    profile = re.fullmatch(r'mode=passive sdk=(\d+) fingerprint=(\S+) qualified=(true|false) page=(\d+) sdk_full=(\S*)',
                           lines[0] if lines else '')
    require(profile and (profile[1], profile[2], int(profile[4]), profile[5]) ==
            (target['sdk'], target['fingerprint'], target['page'], target['sdk_full']), 'compat target mismatch')
    source, metric = ('none', 'none') if sdk == '30' else (policy(sdk)['provider'], 'task_fps')
    require(lines[1:4] == [
        'package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true',
        'inventory=13 eligibleMask=7 offlineMask=8184',
        f'registry=1 provider={source} metric={metric} cpu=arm64-v8a'], 'wrong passive report')
    qualified = profile[3] == 'true'
    require(qualified == (sdk == '36.0' and target['fingerprint'] in PROFILES), 'unexpected profile')
    if sdk == '30':
        require(lines.pop() == 'layer FPS source=sf_latency metric=layer_fps optIn=--layer-fps qualified=false activeChecks=none',
                'missing layer opt-in')
    names = {'36.0': ['full', 'draw'], '36.1': ['qpr2']}.get(sdk, [])
    require(len(lines) == 4 + len(names), 'missing or extra candidates')
    eligible = []
    for name, line in zip(names, lines[4:]):
        what = 'pinned' if qualified else 'observed'
        ok = rf'ok elf=arm64-v8a ids={what} exports=[1-9]\d*(?: lib[\w+]+\.so=[0-9a-f]{{2,128}})+'
        require(re.fullmatch(rf'candidate={name} attestation=(?:{ok}|failed reason=\S+)', line), 'bad candidate')
        if 'attestation=ok ' in line:
            eligible.append(name)
    return dict(profile=qualified, eligible=eligible)


def live_result(log, prepared, selection, experimental):
    sdk, spec = prepared['sdk'], prepared['policy']
    lines = log.splitlines()
    modes, backend = [], []
    for line in lines:
        if line.startswith('presentation '):
            parsed = re.fullmatch(r'presentation mode=(\S+) downgrade=(.+)', line)
            require(parsed and parsed[1] in spec['modes'], 'wrong presentation')
            modes.append(parsed.groups())
        elif line.startswith('backend='):
            parsed = re.fullmatch(r'backend=(\S+) abi=4', line)
            require(parsed, 'invalid backend or ABI')
            backend.append(parsed[1])
    require(modes, 'missing presentation')
    allowed = selection['eligible'] if experimental or selection['profile'] else []
    require(len(backend) <= 1 and all(name in allowed for name in backend), 'unexpected backend')
    for mode, reason in modes:
        require(mode == 'terminal' or (backend and (mode != 'full' or backend == ['full'])), 'wrong backend')
        require((mode == 'full') == (reason == 'none'), 'missing downgrade')
    exits = [line for line in lines if line.startswith(('exiting cleanly', 'terminal exiting cleanly'))]
    require(exits == [lines[-1]], 'missing or non-final exit')
    if modes[-1][0] == 'terminal':
        require(lines[-1] == 'terminal exiting cleanly', 'wrong terminal exit')
    else:
        require(re.fullmatch(r'exiting cleanly pos=\(-?\d+(?:\.\d+)?,-?\d+(?:\.\d+)?\)', lines[-1]),
                'wrong graphics exit')
    prefix = f"measurement source={spec['provider']} metric={spec['metric']} state="
    sample = r'live layer FPS source=sf_latency metric=layer_fps layer=\d+' if sdk == '30' else 'live fps'
    state, count = None, 0
    for line in lines:
        if line.startswith('measurement '):
            require(line.startswith(prefix), 'wrong provider or metric')
            state = line[len(prefix):]
            require(state == 'active' or re.fullmatch(r'(waiting|unavailable) reason=.+', state), 'bad state')
        elif line.startswith('live ') and ' fps=' in line:
            match = re.fullmatch(sample + r' task=\d+ fps=(\d+) samples=[1-9]\d* avg=\d+ min=\d+ max=\d+', line)
            require(match and state == 'active', 'unexpected or stale sample')
            count += int(match[1]) > 0
    require(state, 'missing measurement')
    return dict(mode=modes[-1][0], downgrade=modes[-1][1], provider=spec['provider'], metric=spec['metric'],
                samples=count, state=state)


def validate_request(prepared, serial, live, experimental):
    sdk = prepared['sdk']
    require(re.fullmatch(r'[^\s-]\S*', serial), 'supply one explicit serial')
    require(type(live) is bool and type(experimental) is bool and (not live or prepared['policy']['modes'])
            and (not experimental or (live and sdk in ('36.0', '36.1'))), 'unsupported live request')


def exercise(invoke, prepared, serial, live, experimental):
    """The offline reviewer supplies recorded replies instead of a subprocess."""
    sdk = prepared['sdk']
    validate_request(prepared, serial, live, experimental)

    def adb(*args, expect=0):
        row = invoke(['adb', '-s', serial, *args])
        if row['exit'] is None:
            raise KeyboardInterrupt
        require(row['exit'] == expect, f'{args[0]} {args[1:]} exited {row["exit"]}')
        return row['stdout'].strip()
    result = {}
    try:
        target = identity(adb, sdk, serial)
        result['target'] = target
        adb('shell', 'pidof', 'fps-overlay', expect=1)
        stage = adb('shell', 'mktemp', '-d', '/data/local/tmp/fps-m6j.XXXXXXXX')
        require(re.fullmatch(r'/data/local/tmp/fps-m6j\.[a-zA-Z0-9]{8}', stage), 'invalid staging path')
        exe = stage + '/fps-overlay'
        try:
            adb('push', 'fps-overlay', exe)
            adb('shell', 'chmod', '700', exe)
            require(adb('shell', 'sha256sum', exe).split() == [prepared['package'], exe], 'wrong staged bytes')
            selection = passive(adb('shell', exe, '--compat'), sdk, target)
            result['passive'] = selection
            if live:
                require(identity(adb, sdk, serial) == target, 'identity changed before launch')
                extra = ['--layer-fps'] if sdk == '30' else ['--experimental'] if experimental else []
                log = adb('shell', exe, '--verbose', '--hold-secs', '4', *extra)
                result['live'] = live_result(log, prepared, selection, experimental)
        finally:
            try:
                adb('shell', 'rm', '-f', exe)
            finally:
                adb('shell', 'rmdir', stage)
        require(identity(adb, sdk, serial) == target, 'identity changed after launch')
        adb('shell', 'pidof', 'fps-overlay', expect=1)
        result['status'] = ('inconclusive' if live and not result['live']['samples'] else 'passed')
    except KeyboardInterrupt:
        result.update(status='interrupted', error='interrupted by signal')
    except ValueError as exc:
        result.update(status='failed', error=str(exc))
    return result


def collect(root, output, prepared, serial, kind, live, experimental, cancelled=lambda: False):
    validate_request(prepared, serial, live, experimental)
    output = output.resolve()
    require(output != root and root not in output.parents, 'keep evidence outside the kit')
    output.mkdir(parents=True, exist_ok=True)
    folder = Path(mkdtemp(dir=output, prefix='m6j-' + prepared['sdk'] + '-'))
    print('Evidence:', folder, flush=True)
    for name in ('preparation.json', 'inventory.json'):
        (folder / name).write_bytes(read(root / name))
    rows = []
    record = dict(schema='fps-overlay.run.v2', qualified=False, sdk=prepared['sdk'], serial=serial,
                  kind=kind, request=dict(live=live, experimental=experimental),
                  preparation=sha256(encode(prepared)).hexdigest())

    def save(result):
        tmp = folder / 'result.tmp'
        tmp.write_bytes(encode(dict(record, result=result, commands=rows,
                                    transcript=sha256(encode(rows)).hexdigest())))
        tmp.replace(folder / 'result.json')

    def invoke(argv):
        try:
            # Do not interrupt mktemp before we know which directory to remove,
            # or leave an untracked foreground child. Finish the bounded call,
            # then record cancellation before the next non-cleanup command.
            if cancelled() and argv[3:5] not in (['shell', 'rm'], ['shell', 'rmdir']):
                raise KeyboardInterrupt
            p = subprocess.run(argv, cwd=root, capture_output=True, text=True, timeout=25,
                               start_new_session=True, errors='replace')
            row = dict(argv=argv, exit=p.returncode, stdout=p.stdout, stderr=p.stderr)
        except KeyboardInterrupt:
            row = dict(argv=argv, exit=None, stdout='', stderr='interrupted by signal')
        except (OSError, subprocess.TimeoutExpired) as exc:
            row = dict(argv=argv, exit=125, stdout='', stderr=str(exc))
        rows.append(row)
        save(dict(status='incomplete'))
        return row
    save(dict(status='incomplete'))
    result = exercise(invoke, prepared, serial, live, experimental)
    save(result)
    print(encode(result).decode(), end='')
    return CODES[result['status']]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    commands.add_parser('check', help='verify files offline; no device or ADB required')
    run = commands.add_parser('run', help='check, then collect --compat on one matching target')
    run.add_argument('--serial', required=True)
    run.add_argument('--kind', required=True, choices=KINDS)
    run.add_argument('--live', action='store_true', help='also collect a four-second live run')
    run.add_argument('--experimental', action='store_true', help='opt into experimental SDK 36 live graphics')
    root = Path(__file__).resolve().parent
    run.add_argument('--output', type=Path, default=root.parent / 'evidence')
    args = parser.parse_args()
    prepared = verify(root)
    print(f"M6j SDK {prepared['sdk']} package {prepared['package']} verified; qualification pending")
    if args.action == 'check':
        return 0
    pending = False

    def cancel(*_):
        nonlocal pending
        pending = True
    for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(sig, cancel)
    return collect(root, args.output, prepared, args.serial, args.kind, args.live, args.experimental, lambda: pending)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as error:
        sys.exit(f'M6j: {error}')
