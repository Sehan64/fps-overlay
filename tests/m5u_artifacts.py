# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Files consumed by the Android 13–15 device checks, grouped by preparation step."""
from hashlib import sha256
from pathlib import Path

import m5j_device as package
from m5c_device import ROOT
from m5k_checks import ADAPTERS
from build_transaction import OUTPUT as FACTORIES, WATCH

CALLBACKS = ROOT / 'target/m5n/fps-callbacks'


def paths(sdk: str) -> dict[str, tuple[Path, ...]]:
    if sdk not in ADAPTERS:
        raise ValueError(f'unsupported qualification SDK: {sdk}')
    adapter = ADAPTERS[sdk]
    factory = FACTORIES / sdk
    # M5j reconstructs the pinned release from the launcher and all three
    # backends before deploying the package and its passive scanners.
    groups = {'terminal': (
        package.OUTPUT, package.LAUNCHER, ROOT / 'scripts/device_run.sh',
        *(package.BACKENDS / name for name in package.VARIANTS.values()),
        *(package.PROBES / name for name in package.ARTIFACTS),
    )}
    if sdk == '33':
        groups['callbacks'] = (CALLBACKS,)
    groups['adapter'] = (adapter.candidate, adapter.candidate.with_suffix('.json'), adapter.probe)
    groups['factory'] = (WATCH, factory / 'trial', factory / 'compat', factory / 'manifest.json')
    for stage, mode in [('move', 'm5r'), ('stress', 'm5s'), ('rotation', 'm5t')]:
        folder = ROOT / 'target' / mode
        groups[stage] = (folder / 'watch', folder / 'trial', folder / 'manifest.json')
        if mode == 'm5t':
            groups[stage] += (folder / 'guard.sh',)
    return groups


def digest(files) -> dict[str, str]:
    return {path.relative_to(ROOT).as_posix(): sha256(path.read_bytes()).hexdigest() for path in files}
