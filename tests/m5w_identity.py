# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Validate saved M5j preflight transcripts; never execute commands from the log."""
import re
import shlex


def _shell(command):
    return '$ adb shell ' + shlex.quote(command)


def _baseline(lines):
    # M5d prints the quoted awk program across three lines. Match the resumed
    # primary user's task to the exact task used by the following Home query.
    focus = r'''dumpsys activity activities | awk '/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }' '''.strip()
    power = _shell('dumpsys power | grep "^  mWakefulness="')
    if (next(lines, '') != power or next(lines, '').strip() != 'mWakefulness=Awake'
            or next(lines, '') != 'exit=0'):
        raise ValueError('missing awake display check')
    if any(next(lines, '') != line for line in _shell(focus).splitlines()):
        raise ValueError('missing user-0 focus check')
    task = re.fullmatch(r'([0-9]+) other', next(lines, ''))
    if not task or next(lines, '') != 'exit=0':
        raise ValueError('invalid resumed task')
    home = f"dumpsys activity activities | awk '/ #{task[1]} type=home / {{found=1}} END {{print found+0}}'"
    idle = (_shell(home), '1', 'exit=0', _shell('pidof fps-overlay'), 'exit=1')
    if any(next(lines, '') != line for line in idle):
        raise ValueError('missing Home or idle overlay check')


def check_refusal(text, serial, sdk, error):
    """An SDK, ABI or page mismatch ends preflight before a receipt is copied."""
    reason = re.fullmatch(rf'need ARM64 SDK {sdk} and 4/16 KiB pages; got SDK (.*), (.*), page=(\d+)', error)
    if not reason:
        return  # Other failures can stop as early as the first ADB command.
    actual, abi, page = reason.groups()
    if actual == sdk and abi == 'arm64-v8a' and int(page) in (4096, 16384):
        raise ValueError('refusal describes a matching target')
    fields = ('$ adb get-serialno', _shell('getprop ro.build.version.sdk'),
              _shell('getprop ro.product.cpu.abi'), _shell('getconf PAGE_SIZE'))
    expected = ''.join(f'{cmd}\n{value}\nexit=0\n' for cmd, value in zip(fields, (serial, actual, abi, page)))
    if text != expected:
        raise ValueError('preflight refusal contradicts identity.log')


def check_identity(text: str, serial: str, sdk: str, identity: tuple, *, snapshots: int, baseline: bool,
                   stopped=False) -> None:
    """Count complete snapshots, including the initial one in identity.log."""
    fingerprint, page, full = identity
    if (not serial or not fingerprint or page not in (4096, 16384) or full not in ('', sdk + '.0')
            or sdk not in ('33', '34', '35') or snapshots < 1):
        raise ValueError('invalid target identity or snapshot count')
    fields = {
        '$ adb get-serialno': serial,
        _shell('getprop ro.build.version.sdk'): sdk,
        _shell('getprop ro.product.cpu.abi'): 'arm64-v8a',
        _shell('getconf PAGE_SIZE'): str(page),
        _shell('id -u'): '2000',
        _shell('getenforce'): 'Enforcing',
        _shell('getprop ro.build.fingerprint'): fingerprint,
        _shell('getprop ro.build.version.sdk_full'): full,
    }
    # Commands unrelated to identity can occur between snapshots in child
    # logs only. A stray property check must not disappear as ordinary noise.
    lines = iter(text.splitlines())
    count = 0
    for line in lines:
        if not baseline and line not in fields:
            continue
        count += 1
        for index, (command, value) in enumerate(fields.items()):
            actual = next(lines, None) if index else line
            if actual != command or next(lines, None) != value or next(lines, None) != 'exit=0':
                raise ValueError(f'identity snapshot {count}: missing or mismatched {command}')
        if baseline and count == 1:
            _baseline(lines)
        if stopped and count == snapshots:
            # The next identity check can itself be the reason M5u stopped.
            return
    if count != snapshots:
        raise ValueError(f'expected {snapshots} identity snapshots, got {count}')
