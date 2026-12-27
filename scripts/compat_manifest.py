#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Emit a probe manifest from the final ARM64 ELF, never the link flags."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

# Passive reference queries. M5l and M5m check the names against ARM64
# objects built from the corresponding AOSP headers.
SET_BUFFER_14 = ('_ZN7android21SurfaceComposerClient11Transaction9setBufferERKNS_2spINS_'
                 '14SurfaceControlEEERKNS2_INS_13GraphicBufferEEERKNSt3__18optionalINS2_INS_5FenceEEEEERKNSC_'
                 'ImEEjNSB_8functionIFvRKNS_17ReleaseCallbackIdERKSE_NSC_IjEEEEE')
SET_BUFFER_15 = SET_BUFFER_14 + 'l'  # trailing nsecs_t dequeueTime
SET_BUFFER_13 = SET_BUFFER_14.replace('ImEEjNSB_', 'ImEENSB_')  # no producerId
CREATE_13 = ('_ZN7android21SurfaceComposerClient13createSurfaceERKNS_7String8Ejjij'
             'RKNS_2spINS_7IBinderEEENS_13LayerMetadataEPj')
LAYER_ID = '_ZNK7android14SurfaceControl10getLayerIdEv'
METADATA_TABLE_13 = '_ZTVN7android13LayerMetadataE'
ANDROID13_GUI = {
    'createSurface': CREATE_13,
    'setBuffer': SET_BUFFER_13,
    'metadata': '_ZN7android13LayerMetadataC1Ev',
    'factory': '_ZN7android21SurfaceComposerClient11Transaction16createFromParcelEPKNS_6ParcelE',
    'clear': '_ZN7android21SurfaceComposerClient11Transaction5clearEv',
}


def check_arm64(data):
    if data[:6] != b'\x7fELF\x02\x01' or data[18:20] != b'\xb7\x00':
        raise ValueError('expected an ARM64 little-endian ELF')


def describe(artifact):
    data = artifact.read_bytes()
    check_arm64(data)
    tool = os.environ.get('FPS_LLVM_READELF', 'llvm-readelf')
    output = subprocess.check_output([tool, '-W', '-d', '--dyn-syms', str(artifact)],
                                     text=True, timeout=20)
    libs = re.findall(r'\(NEEDED\).*?\[([\w.+-]+)\]', output)
    imports = []
    for line in output.splitlines():
        row = line.split()
        if len(row) < 8 or row[6] != 'UND' or row[4] == 'LOCAL':
            continue
        name, _, version = row[7].partition('@')
        imports.append((name, version, int(row[4] == 'WEAK')))
    if not libs or not imports or len(libs) > 64:
        raise ValueError('missing dynamic tables or too many libraries')
    return hashlib.sha256(data).hexdigest(), libs, sorted(imports)


def manifest(artifact):
    digest, libs, imports = describe(artifact)
    print('#define ARTIFACT_SHA256', json.dumps(digest))
    for label, keys in [('buffer', (SET_BUFFER_14, SET_BUFFER_15)),
                        ('android13', ANDROID13_GUI.values())]:
        print('static const Import ' + label + '_keys[] = {')
        for key in sorted(keys):  # scan_exports binary-searches the names
            print('{' + json.dumps(key) + ', "", false},')
        print('};')
    print('static const char *const libraries[] = {')
    for lib in libs:
        print(json.dumps(lib) + ',')
    print('};\nstatic const Import imports[] = {')
    for entry in imports:
        print('{' + ', '.join(map(json.dumps, entry)) + '},')
    print('};')


if __name__ == '__main__':
    manifest(Path(sys.argv[1]))
