#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Verify SDK 30–32 rotation commands and Android 11 default display writes."""
import argparse
import re

import m6a_sources as sources
from aosp_source import ROOT, pinned

WM = 'services/core/java/com/android/server/wm'
SHELL = 'WindowManagerShellCommand.java'
SDKS = ('30', '31', '32')


def body(code, method):
    matches = re.findall(r'^    (?:private int|void) ' + method + r'\(.*?\{(.*?)^    \}',
                         code, re.M | re.S)
    if len(matches) != 1:
        raise ValueError(f'expected one definition of {method}')
    uncommented = re.sub(r'//[^\n]*| */\*.*?\*/', '', matches[0], flags=re.S)
    return ' '.join(uncommented.split())


def check_display(code):
    freeze = body(code, 'freezeRotation')
    thaw = body(code, 'thawRotation')
    setter = body(code, 'setUserRotation')
    default = setter.partition('}')[0].strip()
    writes = re.findall(r'Settings\.System\.putIntForUser\(res, Settings\.System\.(\w+), '
                        r'(\w+), UserHandle\.USER_CURRENT\);', default)
    if (freeze != 'rotation = (rotation == -1) ? mRotation : rotation; '
                  'setUserRotation(WindowManagerPolicy.USER_ROTATION_LOCKED, rotation);'
            or thaw != 'setUserRotation(WindowManagerPolicy.USER_ROTATION_FREE, mUserRotation);'
            or not default.startswith('if (isDefaultDisplay) {') or not default.endswith('return;')
            or 'userRotationMode == WindowManagerPolicy.USER_ROTATION_LOCKED ? 0 : 1;' not in default
            or writes != [('ACCELEROMETER_ROTATION', 'accelerometerRotation'),
                          ('USER_ROTATION', 'userRotation')]
            or default.count('Settings.System.put') != 2 or 'mDisplayWindowSettings' in default):
        raise ValueError('changed SDK 30 default display rotation writes')


def check_shell(sdk, code):
    old = sdk == '30'
    user, fixed = (('set-user-rotation', 'set-fix-to-user-rotation') if old else
                   ('user-rotation', 'fixed-to-user-rotation'))
    commands = dict(re.findall(r'case "([^"]*rotation)":\s+return (\w+)\(pw\);', code))
    if set(commands) != {user, fixed}:
        raise ValueError(f'changed SDK {sdk} rotation commands')
    rotate = body(code, commands[user])
    policy = body(code, commands[fixed])
    default = 'int displayId = Display.DEFAULT_DISPLAY;'
    if (default not in rotate or default not in policy
            or 'if ("free".equals(lockMode)) { mInternal.thawDisplayRotation(displayId);' not in rotate
            or 'mInternal.freezeDisplayRotation(displayId, rotation);' not in rotate
            or 'mInterface.setFixedToUserRotation(displayId, fixedToUserRotation);' not in policy):
        raise ValueError(f'changed SDK {sdk} rotation setters')
    if old:
        if (not rotate.startswith('final String lockMode = getNextArgRequired();')
                or 'if (!lockMode.equals("lock"))' not in rotate
                or 'arg != null ? Integer.parseInt(arg) : Surface.ROTATION_0;' not in rotate
                or 'String arg = getNextArgRequired();' not in policy
                or 'getDisplayUserRotation(' in code or 'getFixedToUserRotation(' in code):
            raise ValueError('expected SDK 30 write-only rotation shell commands')
        return
    read = body(code, 'printDisplayUserRotation')
    read_policy = body(code, 'printFixedToUserRotation')
    if ('if (arg == null) { return printDisplayUserRotation(pw, displayId);' not in rotate
            or 'if (!"lock".equals(lockMode))' not in rotate
            or 'arg != null ? Integer.parseInt(arg) : -1;' not in rotate
            or 'mInternal.getDisplayUserRotation(displayId)' not in read
            or 'if (!mInternal.isDisplayRotationFrozen(displayId)) { pw.println("free");' not in read
            or 'pw.print("lock "); pw.println(displayUserRotation);' not in read
            or 'if (arg == null) { printFixedToUserRotation(pw, displayId);' not in policy
            or 'mInternal.getFixedToUserRotation(displayId)' not in read_policy):
        raise ValueError(f'changed SDK {sdk} rotation readback')
    for mode in ('default', 'enabled', 'disabled'):
        value = 'IWindowManager.FIXED_TO_USER_ROTATION_' + mode.upper()
        if (f'case "{mode}": fixedToUserRotation = {value};' not in policy
                or f'case {value}: pw.println("{mode}");' not in read_policy):
            raise ValueError(f'changed SDK {sdk} fixed rotation mode {mode}')


def check_sources(fetch=False):
    lines = (ROOT / 'tests/fixtures/m6g-rotation.sha256').read_text().splitlines()
    pins = {name: digest for digest, name in (line.split() for line in lines)}
    if len(lines) != 4 or set(pins) != {'30/DisplayRotation.java', *(f'{sdk}/{SHELL}' for sdk in SDKS)}:
        raise ValueError('unexpected legacy rotation source inventory')
    for key, digest in pins.items():
        sdk, name = key.split('/')
        path = ROOT / 'cache/m6g' / key
        if path.resolve() != path:
            raise ValueError(f'linked cache path: {path}')
        source = f'frameworks/base/+/{sources.RELEASES[sdk][1]}/{WM}/{name}'
        code = pinned(path, source, digest, fetch).decode()
        if name == SHELL:
            check_shell(sdk, code)
        else:
            check_display(code)
    print('PASS M6g rotation SDK 30 default display writes and SDK 31/32 policy readback')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='fetch missing pinned framework sources')
    check_sources(parser.parse_args().fetch)
