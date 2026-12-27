# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Preflight an extracted qualification kit without contacting a device or executing target code."""
from hashlib import sha256
from importlib import import_module
import os
import shutil
import subprocess


def _tools():
    if not shutil.which('adb'):
        raise ValueError('adb not found; add Android SDK platform-tools to PATH')
    reader = shutil.which(os.environ.get('FPS_LLVM_READELF', 'llvm-readelf'))
    if not reader:
        raise ValueError('llvm-readelf not found; add it to PATH or set FPS_LLVM_READELF')
    # Keep the symlink name: LLVM selects readelf-style output using argv[0].
    # Both ELF readers and the M5u subprocesses must use the same host tool.
    os.environ['FPS_LLVM_READELF'] = os.path.abspath(reader)


def _probe(probe, artifact):
    # The scanner embeds the SHA-256 of the exact ELF used to build its tables.
    if sha256(artifact.read_bytes()).hexdigest().encode() not in probe.read_bytes():
        raise ValueError(f'{probe}: stale passive probe for {artifact.name}')


def check_host(sdk: str) -> None:
    _tools()
    try:
        from m5r_pixels import check_pixels
        check_pixels()
    except (ImportError, OSError, ValueError) as error:
        raise ValueError(f'Pillow with PNG support is required: {error}') from error

    import m5j_device as terminal
    import m5k_checks as adapter
    import m5q_device as factory
    import m5r_device as graphics
    from m5u_artifacts import paths
    from compat_manifest import check_arm64
    from loader_bundle import check_segments

    # Exercise deferred imports here, before a long device run reaches them.
    for name in ('m5u_device', 'm5u_reports', 'm5s_stress', 'm5t_rotation'):
        import_module(name)
    if sdk == '33':
        import_module('m5n_device')

    terminal.check_package()
    for name, artifact in terminal.ARTIFACTS.items():
        _probe(terminal.PROBES / name, artifact)
    candidate = adapter.ADAPTERS[sdk]
    adapter.check_artifacts(candidate)
    _probe(candidate.probe, candidate.candidate)
    directory, _ = factory.artifacts(sdk)
    factory.audit_trial(sdk, directory / 'trial')
    _probe(directory / 'compat', directory / 'trial')
    for mode in graphics.TRIALS:
        graphics.artifacts(mode)

    # The build-time API-stub audit needs the NDK. Recheck architecture and
    # segment alignment here using only the ELFs pinned by the receipt.
    for group in paths(sdk).values():
        for path in group:
            if path.suffix not in ('.sh', '.json'):
                check_arm64(path.read_bytes())
                check_segments(path)

    version = subprocess.check_output(['adb', 'version'], text=True, timeout=10)
    if not version.startswith('Android Debug Bridge version '):
        raise ValueError('unexpected adb version output; check Android SDK platform-tools')
    print(version.splitlines()[0], 'llvm-readelf:', os.environ['FPS_LLVM_READELF'], flush=True)
