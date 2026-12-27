#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Compile the pinned ARM64 InputMessage layouts and check every draw-only ELF."""
import re
import subprocess

from m6a_sources import ROOT, inventory, read_source
from build_android17 import inspect_elf, libraries as modern
from build_legacy import libraries as legacy
from build_draw import SDK33, SDK34, SDK35
from build_backends import VARIANTS
from loader_bundle import BIN

M6 = ROOT / 'target/m6'
DRAW = {a.sdk: a.candidate for a in (SDK33, SDK34, SDK35)}
DRAW.update({'36.0': M6 / 'backends' / VARIANTS[2], '36.1': M6 / 'backends' / VARIANTS[4]})
for key in ('30', '31', '32', '37.0', '37.2'):
    DRAW[key] = M6 / 'draw' / key / (legacy if key < '33' else modern)(key)['draw']


def declarations(key, inputs):
    header, transport = (read_source(*inputs[name], False)
                         for name in ('Input.h', 'InputTransport.h'))
    sdk = int(key.split('.')[0])
    # Keep original member declarations, alignment attributes and size methods.
    # Omit Input.h methods and external enum values unrelated to wire layout.
    parts = [f'namespace api{key.replace(".", "_")} {{',
             'using nsecs_t = int64_t;', 'enum class MotionClassification : uint8_t {};',
             'enum class ToolType {};']
    if 'enum class MotionClassification : uint8_t {' not in header:
        raise ValueError(f'{key}: classification width changed')
    limit = re.search(r'^(?:#define MAX_POINTERS |static constexpr size_t MAX_POINTERS = )16;?$',
                      header, re.M)
    if not limit:
        raise ValueError(f'{key}: pointer limit changed')
    parts.append(limit[0])
    if sdk >= 31:
        start = header.index('enum GraphicsTimeline : size_t {')
        parts.append(header[start:header.index('};', start) + 2])
    for name in ('PointerProperties', 'PointerCoords'):
        start = header.index(f'struct {name} {{')
        parts.append(header[start:header.index('inline void clear()', start)] + '};')
    start = transport.index('struct InputMessage {')
    end = '} __attribute__((aligned(8))) body;'
    parts.append(transport[start:transport.index(end, start) + len(end)] + '\n};')
    count = {30: 136, 31: 152, 32: 156}.get(sdk, 12)
    base = {30: 144, 31: 160, 32: 160}.get(sdk, 168)
    stride = 136 if sdk < 34 else 144
    fields = {'header.type': 0, 'body.motion.pointerCount': count,
              'body.motion.pointers': base, 'body.motion.action': 68,
              'body.motion.source': 28, 'body.motion.displayId': 32}
    lengths = {'Key': 104, 'Finished': 16 if sdk == 30 else 24,
               'Focus': {'30': 24, '37.2': 20}.get(key, 16)}
    if sdk == 30:
        fields.update({'body.motion.xScale': 104, 'body.motion.yOffset': 116,
                       'body.finished.handled': 12})
        fields.update({f'body.{kind}.seq': 8 for kind in ('key', 'motion', 'focus', 'finished')})
    else:
        fields.update({'header.seq': 4, 'body.motion.dsdx': 104, 'body.motion.ty': 124,
                       'body.finished.handled': 8, 'body.finished.consumeTime': 16,
                       'body.timeline.graphicsTimeline': 16})
        lengths.update(Capture=16, Drag=32 if key == '37.2' else 24, Timeline=32)
        if sdk < 33:
            fields.update({'body.motion.displayWidth': count - 8,
                           'body.motion.displayHeight': count - 4})
            if sdk == 32:
                fields['body.motion.displayOrientation'] = 144
        else:
            fields.update({'body.motion.dsdxRaw': 144, 'body.motion.tyRaw': 164})
            lengths['TouchMode'] = 16
    parts.extend(f'static_assert(offsetof(InputMessage, {f}) == {n});' for f, n in fields.items())
    parts.extend(f'static_assert(sizeof(InputMessage::Body::{f}) + 8 == {n});'
                 for f, n in lengths.items())
    parts.extend(['using Record = InputMessage::Body::Motion::Pointer;',
                  'static_assert(offsetof(Record, properties.id) == 0);',
                  'static_assert(offsetof(Record, coords.bits) == 8);',
                  'static_assert(offsetof(Record, coords.values) == 16);',
                  f'static_assert(sizeof(Record) == {stride});',
                  f'static_assert(sizeof(InputMessage) == {base + 16 * stride});'])
    if sdk >= 34:
        parts.append('static_assert(offsetof(Record, coords.isResampled) == 136);')
    parts.extend(['#undef MAX_POINTERS', '}'])
    return '\n'.join(parts)


def check_elf(key, path, *, full=False):
    checksum, libs, imports = inspect_elf(path, path.name, 'draw')
    touch = {name for name, _, _ in imports if re.search(
        'WindowInfo|InputFlinger|InputChannel|InputWindow|InputTransport|InputConsumer', name)}
    if (bool(touch) != full or (not full and 'libinput.so' in libs)):
        raise ValueError(f'{key}: unexpected input dependencies: {libs}, {touch}')
    print(f'{key:4} {path.name}: input={bool(touch)} sha256={checksum}')


def main():
    rows = inventory()
    if DRAW.keys() != rows.keys():
        raise ValueError('draw candidate coverage mismatch')
    program = ['#include <array>', '#include <cstddef>', '#include <cstdint>',
               '#include <android/input.h>', 'static_assert(sizeof(void*) == 8);']
    program.extend(declarations(key, row) for key, row in rows.items())
    subprocess.run([BIN / 'aarch64-linux-android30-clang++', '-std=c++20', '-x', 'c++',
                    '-Wall', '-Wextra', '-Werror', '-fsyntax-only', '-'],
                   input='\n'.join(program), text=True, check=True)
    print(f'PASS ARM64 InputMessage offsets, lengths and strides: {len(rows)} revisions')
    for key in rows:
        check_elf(key, DRAW[key])
    check_elf('36.0', M6 / 'backends' / VARIANTS[1], full=True)
    print('PASS draw-only imports and SDK 36.0 full positive control')


if __name__ == '__main__':
    main()
