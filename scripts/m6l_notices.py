# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Assemble the release's third-party notices from checked-in sources."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Keep an explicit inventory so an absent notice fails the release build.
CRATES = (
    'allocator-api2/LICENSE-MIT', 'core_maths/LICENSE', 'equivalent/LICENSE-MIT',
    'foldhash/LICENSE', 'fontdue/LICENSE-MIT', 'hashbrown/LICENSE-MIT',
    'libc/LICENSE-MIT', 'libm/LICENSE.txt', 'ttf-parser/LICENSE-MIT',
)
HEADERS = (
    'aosp-16-qpr2/gui/SurfaceComposerClient.h',
    'aosp-headers/libc/include/android/fdsan.h',
    'libcxx-aosp/override/__config_site',
    'xz-sha256/sha256.c',
)


def _license(name: str) -> str:
    text = (ROOT / 'vendor' / name).read_text(encoding='utf-8').rstrip()
    if not text:
        raise ValueError(f'empty license: {name}')
    return text


def notices() -> bytes:
    sections = ['fps-overlay: third-party notices']
    for name in CRATES:
        sections.append(f'== vendor/{name} ==\n\n{_license(name)}')
    for name in HEADERS:
        text = (ROOT / 'third_party' / name).read_text(encoding='utf-8')
        # These files start with a notice followed by a preprocessor directive.
        header, separator, _ = text.partition('\n\n#')
        if not separator or not header.startswith(('/*', '//')):
            raise ValueError(f'missing source notice: {name}')
        sections.append(f'== third_party/{name} ==\n\n{header}')
    apache = _license('libc/LICENSE-APACHE')
    sections.append(f'== Apache License 2.0 (Android Open Source Project) ==\n\n{apache}')
    return ('\n\n'.join(sections) + '\n').encode('utf-8')
