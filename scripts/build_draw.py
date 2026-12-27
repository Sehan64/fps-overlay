#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Build an isolated draw-only candidate and its matching passive probe, without adb."""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from build_backends import (ANDROID13, ANDROID14, ANDROID15, LIBS, PLATFORM, SDK33_MISSING, SONAMES, VARIANTS,
                            audit_backend, compile_backend)
from compat_manifest import ANDROID13_GUI, LAYER_ID, SET_BUFFER_13, SET_BUFFER_14, SET_BUFFER_15, describe
from loader_bundle import ROOT, audit


@dataclass(frozen=True)
class Adapter:
    milestone: str
    sdk: str
    variant: int
    buffer: str

    @property
    def directory(self):
        return ROOT / 'target' / self.milestone.lower()

    @property
    def candidate(self):
        return self.directory / SONAMES[self.variant]

    @property
    def probe(self):
        return self.directory / 'compat'


SDK33 = Adapter('M5p', '33', ANDROID13, SET_BUFFER_13)
SDK34 = Adapter('M5l', '34', ANDROID14, SET_BUFFER_14)
SDK35 = Adapter('M5k', '35', ANDROID15, SET_BUFFER_15)


def link_inputs(*, binder_ndk=True):
    # The release's cached Android 16 libraries are link fixtures only.
    # Validate only the inputs used here; the draw build never needs libinput.
    pins = {name: digest for digest, name in
            (line.split() for line in (LIBS / 'SHA256SUMS').read_text().splitlines())}
    inputs = {}
    for lib in PLATFORM + (['binder_ndk'] if binder_ndk else []):
        name = f'lib{lib}.so'
        digest = sha256((LIBS / name).read_bytes()).hexdigest()
        if digest != pins.get(name):
            raise ValueError(f'{name}: cached input does not match {LIBS}/SHA256SUMS')
        inputs[name] = digest
    return inputs


def check_transaction(adapter, candidate):
    # Require platform allocation. Destruction must be virtual;
    # neither getId nor the vtable should be resolved by the loader at startup.
    tx = '7android21SurfaceComposerClient11Transaction'
    methods = ('5clearEv', '16createFromParcelEPKNS_6ParcelE')
    _, libs, imports = describe(candidate)
    names = {name for name, _, weak in imports if not weak}
    buffers = [(name, weak) for name, _, weak in imports if tx + '9setBufferE' in name]
    if buffers != [(adapter.buffer, 0)]:
        raise ValueError(f'SDK {adapter.sdk}: expected one strong setBuffer import, got {buffers}')
    required = {'_ZN' + tx + suffix for suffix in methods}
    forbidden = {name for name, _, _ in imports if name.startswith(('_ZN' + tx + 'D', '_ZTVN' + tx))
                 or tx + '5getIdEv' in name or '6Parcel11compareData' in name}
    if adapter == SDK33:
        # The SDK 33 factory already owns a generated ID. No constructor
        # replay or AParcel bridge. Require even the fixture gaps to be strong.
        required.update(ANDROID13_GUI.values(), SDK33_MISSING,
                        {'_ZN7android6ParcelC1Ev', '_ZN7android6ParcelD1Ev', LAYER_ID})
        forbidden.update(name for name, _, _ in imports if name.startswith(('_ZN' + tx + 'C', 'AParcel_')))
        if 'libbinder_ndk.so' in libs or 'libbinder.so' not in libs:
            raise ValueError(f'SDK 33 requires platform Parcel only: {libs}')
    else:
        required.add('_ZN' + tx + 'C1Ev')
    missing = required - names
    if missing or forbidden:
        raise ValueError(f'SDK {adapter.sdk} transaction ABI: missing={missing}, forbidden={forbidden}')


def build(adapter, *, fetch=False):
    if adapter.variant in VARIANTS:
        raise ValueError(f'{adapter.milestone} candidate must stay outside the packaged variants')
    inputs = link_inputs(binder_ndk=adapter != SDK33)
    print(f'{adapter.milestone}: Android 16 link fixtures verified; no SDK {adapter.sdk} runtime evidence.', flush=True)
    adapter.directory.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=adapter.directory) as tmp:
        work = Path(tmp)
        candidate = compile_backend(work, adapter.variant, fetch=fetch)
        audit_backend(candidate, adapter.variant)
        check_transaction(adapter, candidate)
        path = candidate.with_suffix('.json')
        manifest = json.loads(path.read_text())
        probe = work / adapter.probe.name
        subprocess.run(['sh', ROOT / 'scripts/build_compat_probe.sh', candidate, probe], check=True)
        audit(probe, allowed=('libc.so', 'libdl.so', 'libz.so'))
        manifest.update(sdk=int(adapter.sdk), qualified=False, link_inputs_sha256=inputs,
                        probe_sha256=sha256(probe.read_bytes()).hexdigest())
        path.write_text(json.dumps(manifest, indent=2) + '\n')
        for item in (candidate, probe, path):
            item.replace(adapter.directory / item.name)
    print(f'{adapter.milestone} artifacts:', adapter.directory.relative_to(ROOT), flush=True)
