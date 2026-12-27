# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Read a pinned AOSP input, optionally seeding the offline cache from Gitiles."""
from base64 import b64decode
from hashlib import sha256
from pathlib import Path
import subprocess
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
NATIVE_14 = 'dac2b8cba53eee8eaafeef667130d82d9e9471fc'
NATIVE_13 = '2fe7eddf185ecb63223eeadc58804f9bf6cbd426'


def pinned(path, source, digest, fetch):
    if path.exists():
        data = path.read_bytes()
    elif fetch:
        with urlopen(f'https://android.googlesource.com/platform/{source}?format=TEXT',
                     timeout=20) as response:
            data = b64decode(response.read(2 << 20), validate=True)
    else:
        raise FileNotFoundError(f'missing {path}; rerun with --fetch once')
    if sha256(data).hexdigest() != digest:
        raise ValueError(f'AOSP checksum mismatch: {path}')
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return data


def stage_native(work, version, revision, cache, fetch):
    # Only verified files go in the include path, never the whole cache.
    for line in (ROOT / f'tests/fixtures/android{version}.sha256').read_text().splitlines():
        digest, name = line.split()
        source = f'frameworks/native/+/{revision}/{name}'
        data = pinned(ROOT / 'cache' / cache / name, source, digest, fetch)
        path = work / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return [work, *(work / 'libs' / lib / 'include' for lib in ('gui', 'ui', 'binder'))]


def android13_overlays(work, fetch=False):
    includes = stage_native(work, 13, NATIVE_13, 'm5m-headers', fetch)
    gui = work / 'libs/gui'
    inputs = work / 'libs/input'
    subprocess.run(['aidl', '--lang=cpp', f'--out={work}', f'--header_out={work}',
                    f'-I{gui}/aidl', f'-I{gui}', f'-I{inputs}',
                    gui / 'aidl/android/gui/ITransactionTraceListener.aidl',
                    *sorted((gui / 'android/gui').glob('I*.aidl')),
                    *sorted((inputs / 'android/os').glob('I*.aidl'))], check=True)
    return includes


def android14_overlays(work, fetch=False):
    includes = stage_native(work, 14, NATIVE_14, 'm5l-native', fetch)
    aidl = work / 'libs/gui/aidl'
    subprocess.run(['aidl', '--lang=cpp', f'--out={work}', f'--header_out={work}',
                    f'-I{aidl}', aidl / 'android/gui/FrameTimelineInfo.aidl'], check=True)
    return includes
