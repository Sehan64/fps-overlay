# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Replay real ARM64 shared objects on the Termux build host. No device needed."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from compat_manifest import ANDROID13_GUI, SET_BUFFER_14, SET_BUFFER_15

NDK = Path.home() / 'android-sdk/ndk/android-ndk-r30/toolchains/llvm/prebuilt/linux-aarch64/bin'
CC = os.environ.get('NDK_CC', str(NDK / 'aarch64-linux-android24-clang'))


def run(*args, **kwargs):
    return subprocess.check_output(args, text=True, **kwargs)


def library(name, symbol='measure', version='V1'):
    Path('map').write_text(f'{version} {{ global: {symbol}; local: *; }};')
    run(CC, '-nostdlib', '-shared', '-fPIC', '-Wl,--version-script=map',
        '-Wl,--build-id=sha1', '-Wl,-soname,' + name, '-x', 'c', '-', '-o', name,
        input=f'int {symbol}(void) {{return 10;}}')


def report():
    data = json.loads(run('./replay'))
    assert data['schema'] == 2
    assert data['artifact_sha256'] == hashlib.sha256(Path('client.so').read_bytes()).hexdigest()
    assert data['resolver_rc'] == 7 and set(data['methods'].values()) == {'unknown'}
    return data['libraries'], {row['name']: row for row in data['imports']}


def symbol_fixture(names, path='gui.so'):
    if not names:
        Path(path).unlink(missing_ok=True)
        return
    run(CC, '-nostdlib', '-shared', '-fPIC', '-Wl,--build-id=sha1',
        '-x', 'c', '-', '-o', path, input=''.join(f'int {n};' for n in names))


def binder_exports():
    api30 = ['ABinderProcess_setThreadPoolMaxThreadCount', 'ABinderProcess_startThreadPool',
             'AServiceManager_checkService']
    api31 = api30 + ['AParcel_getDataSize']
    full = api31 + ['ABinderProcess_isThreadPoolStarted']
    near = ['AServiceManager_getService', 'AServiceManager_checkServiceAccess', 'AParcel_getDataSizeExtra']
    for names in [[], near, api30, api31, full]:
        symbol_fixture(names, 'binder.so')
        data = json.loads(run('./replay', '--binder-symbols'))
        assert data['library'] == 'libbinder_ndk.so' and bool(data['build_id']) == bool(names)
        assert data['status'] == ('ok' if names else 'unreadable_or_invalid')
        assert data['lookups'] == {key: 'found' if key in names else 'absent' if names else 'unknown'
                                   for key in full}, data
    print('PASS Binder lookups: unreadable, near matches, API 30, API 31 and all five exports')


def transaction_exports():
    get_id = '_ZN7android21SurfaceComposerClient11Transaction5getIdEv'
    const_id = '_ZNK7android21SurfaceComposerClient11Transaction5getIdEv'
    table = '_ZTVN7android21SurfaceComposerClient11TransactionE'
    for names in [[], [table], [get_id, table], [const_id], [get_id, const_id, table]]:
        symbol_fixture(names)
        data = json.loads(run('./replay', '--transaction-symbols'))
        expected = {key: 'found' if key in names else 'absent' if names else 'unknown'
                    for key in (get_id, const_id, table)}
        assert data['lookups'] == expected
        assert bool(data['build_id']) == bool(names)
        assert data['status'] == ('ok' if names else 'unreadable_or_invalid')
        del expected[const_id]
        assert json.loads(run('./replay', '--qpr2-symbols')) == dict(data, lookups=expected)
    print('PASS transaction and QPR2 lookups: unreadable, partial, const and non-const exports')


def buffer_exports():
    # The SDK 34 symbol is a prefix of SDK 35's. Neither a longer overload nor
    # the other signature may be mistaken for an exact match.
    older, newer = SET_BUFFER_14, SET_BUFFER_15
    for names, result in [([], ('unknown', 'unknown')),
                          ([newer + 'i'], ('absent', 'absent')),
                          ([older], ('found', 'absent')),
                          ([newer], ('absent', 'found')),
                          ([older, newer], ('found', 'found'))]:
        symbol_fixture(names)
        data = json.loads(run('./replay', '--buffer-symbols'))
        assert data['lookups'] == {older: result[0], newer: result[1]}, data
        assert data['library'] == 'libgui.so' and bool(data['build_id']) == bool(names)
        assert data['status'] == ('ok' if names else 'unreadable_or_invalid')
        tx = json.loads(run('./replay', '--transaction-symbols'))
        assert tx['build_id'] == data['build_id'] and tx['status'] == data['status']
    print('PASS setBuffer: unreadable, neither, SDK 34 only, SDK 35 only and both exports')


def android13_exports():
    # Only clear and the factory survive across these two libgui families.
    newer = [SET_BUFFER_14, SET_BUFFER_15, ANDROID13_GUI['factory'], ANDROID13_GUI['clear'],
             '_ZN7android3gui13LayerMetadataC1Ev',
             '_ZN7android21SurfaceComposerClient13createSurfaceERKNS_7String8Ejjii'
             'RKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj']
    for names in [[], newer, list(ANDROID13_GUI.values())]:
        symbol_fixture(names)
        data = json.loads(run('./replay', '--android13-symbols'))
        assert data['library'] == 'libgui.so' and bool(data['build_id']) == bool(names)
        assert data['status'] == ('ok' if names else 'unreadable_or_invalid')
        assert data['lookups'] == {key: 'found' if key in names else 'absent' if names else 'unknown'
                                   for key in ANDROID13_GUI.values()}, data
    print('PASS SDK 33 libgui lookups: unreadable, newer overloads and exact matches')


def replay():
    library('first.so')
    library('second.so', 'extra')
    run(CC, '-nostdlib', '-shared', '-fPIC', '-x', 'c', '-', '-x', 'none',
        'first.so', 'second.so', '-o', 'client.so', input='''
        extern int measure(void), extra(void);
        extern int optional(void) __attribute__((weak));
        int call(void) {return measure()+extra()+(optional ? optional() : 0);}
        ''')
    Path('compat_manifest.h').write_text(run('python3', ROOT / 'scripts/compat_manifest.py', 'client.so'))
    Path('replay.c').write_text('''
        #define main original_main
        #include "compat_probe.c"
        #undef main
        // Exercise the CLI flags with separate GUI and Binder fixtures.
        FILE *__real_fopen(const char *, const char *);
        FILE *__wrap_fopen(const char *path, const char *mode) {
            if (!strcmp(path, "/system/lib64/libgui.so")) path = "gui.so";
            if (!strcmp(path, "/system/lib64/libbinder_ndk.so")) path = "binder.so";
            return __real_fopen(path, mode);
        }
        int main(int argc, char **argv) {
            if (argc == 2) return original_main(argc, argv);
            return json_report(".", "missing.jar");
        }
    ''')
    run(CC, '-DFPS_NO_MAIN', '-Wl,--wrap=fopen', '-I.', '-I', ROOT / 'probes', 'replay.c',
        ROOT / 'resolver/fps_resolve.c', '-ldl', '-lz', '-o', 'replay')
    binder_exports()
    transaction_exports()
    buffer_exports()
    android13_exports()
    libs, rows = report()
    assert all(x['build_id'] for x in libs.values())
    assert rows['measure']['providers'] == ['first.so'] and rows['measure']['version'] == 'V1'
    assert rows['optional']['weak'] and rows['optional']['status'] == 'absent'
    assert rows['extra']['status'] == 'found'
    library('second.so')
    _, rows = report()
    assert rows['measure']['status'] == 'multiple' and rows['extra']['status'] == 'absent'
    library('first.so', version='V2')
    library('second.so', 'extra')
    assert report()[1]['measure']['status'] == 'version_mismatch'
    path = Path('first.so')
    original = bytearray(path.read_bytes())
    original[40:48] = bytes(8)  # ELF64 e_shoff
    original[60:64] = bytes(4)  # e_shnum, e_shstrndx
    path.write_bytes(original)
    libs, rows = report()
    assert libs['first.so']['status'] == 'no_dynsym' and rows['measure']['status'] == 'unknown'
    for malformed in [original[:50], original[:40] + b'\xff' * 8 + original[48:], None]:
        if malformed is None:
            path.unlink()
        else:
            path.write_bytes(malformed)
        libs, rows = report()
        assert libs['first.so']['status'] == 'unreadable_or_invalid'
        assert rows['measure']['status'] == 'unknown' and rows['extra']['status'] == 'found'
    print('PASS complete, absent, weak, conflicting providers, version mismatch, stripped, malformed, unreadable')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as directory:
        os.chdir(directory)
        replay()
