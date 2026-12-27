#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Replay the API 31/32 SurfaceComposerClient FPS path from pinned AOSP sources."""
import argparse
from pathlib import Path
import re
import sys
from xml.etree import ElementTree

import m6a_sources as m6a
from aosp_source import ROOT, pinned

# system/tools/aidl at android-12.0.0_r1 and android-12.1.0_r1 respectively.
# Use M6a's frameworks/native revision for each extra Binder source.
AIDL = {
    '31': 'cad0ff52db08839a55117bb28deced183245316b',
    '32': '06f535f23c682a52d4c1215cacfa495d11a92b83',
}
EXTRA = {
    'aidl': ('aidl.cpp', 'aidl_to_cpp.cpp', 'generate_cpp.cpp'),
    'native': ('libs/binder/include/binder/IBinder.h', 'libs/binder/include/binder/IInterface.h',
               'libs/binder/ndk/ibinder.cpp', 'libs/binder/ndk/include_platform/android/binder_libbinder.h'),
}
REUSED = ('SurfaceComposerClient.h', 'SurfaceComposerClient.cpp', 'ISurfaceComposer.h',
          'ISurfaceComposer.cpp', 'SurfaceFlinger.cpp', 'FpsReporter.cpp', 'IFpsListener.aidl',
          'Parcel.cpp', 'libbinder_ndk.map.txt', 'AndroidManifest.xml')
FIXTURE = ROOT / 'tests/fixtures/m6d.sha256'
CACHE = ROOT / 'cache/m6d'
CALLBACK = ROOT / 'src/binder/surface_flinger.rs'
VENDORED = ROOT / 'third_party/aosp-headers/libs/gui/aidl/android/gui/IFpsListener.aidl'


def inventory():
    expected = {f'{api}/{repo}/{path}' for api in AIDL for repo in EXTRA for path in EXTRA[repo]}
    result = {api: {} for api in AIDL}
    for line in FIXTURE.read_text().splitlines():
        digest, name = line.split('  ')
        if name not in expected or not re.fullmatch('[a-f0-9]{64}', digest):
            raise ValueError(f'bad or duplicate pin: {line}')
        expected.remove(name)
        api, repo, path = name.split('/', 2)
        revision = (f'system/tools/aidl/+/{AIDL[api]}' if repo == 'aidl'
                    else f'frameworks/native/+/{m6a.RELEASES[api][2]}')
        result[api][Path(path).name] = (CACHE / name, f'{revision}/{path}', digest)
    if expected:
        raise ValueError(f'missing pins: {sorted(expected)}')
    return result


def sources(api, reused, extra, fetch):
    files = {key: m6a.read_source(*reused[api][key], fetch) for key in REUSED}
    for key, (path, source, digest) in extra[api].items():
        if path.resolve() != path:
            raise ValueError(f'linked cache path: {path}')
        files[key] = pinned(path, source, digest, fetch).decode('utf-8')
    return files


def compact(code):
    # Only parse the pinned declarations and call sites, not arbitrary C++.
    return ' '.join(re.sub(r'//[^\n]*|/\*.*?\*/', ' ', code, flags=re.S).split())


def compare(api, files):
    text = {key: compact(value) for key, value in files.items()}

    def check(ok, label):
        if not ok:
            raise ValueError(f'API {api}: unexpected {label}')

    def contains(key, *parts):
        for part in parts:
            check(part in text[key], f'{key}: {part}')

    def one(key, expression):
        found = re.findall(expression, text[key])
        check(len(found) == 1, f'{key}: {expression}')
        return found[0]

    # Count every enum slot, including deprecated calls. Reject arithmetic,
    # explicit renumbering, macros or a missing/duplicate tag rather than guessing.
    first = int(one('IBinder.h', r'\bFIRST_CALL_TRANSACTION = (0x[0-9a-fA-F]+),'), 16)
    contains('IBinder.h', 'Parcel* reply, uint32_t flags = 0) = 0;')
    tags = one('ISurfaceComposer.h', r'enum ISurfaceComposerTag \{ ([^{}]+) \};')
    names = [item.strip() for item in tags.rstrip(',').split(',')]
    check(names[0] == 'BOOT_FINISHED = IBinder::FIRST_CALL_TRANSACTION' and
          all(re.fullmatch('[A-Z][A-Z0-9_]*', name) for name in names[1:]), 'enum shape')
    names[0] = 'BOOT_FINISHED'
    check(len(names) == len(set(names)), 'duplicate tag')
    add, remove = (first + names.index(op + '_FPS_LISTENER') for op in ('ADD', 'REMOVE'))
    check((add, remove) == (56, 57), 'legacy SurfaceFlinger codes')

    contains('SurfaceComposerClient.cpp', 'const String16 name("SurfaceFlinger"); '
             'mComposerService = waitForService<ISurfaceComposer>(name);')
    ipc = 'ISurfaceComposer.cpp'
    contains(ipc, 'IMPLEMENT_META_INTERFACE(SurfaceComposer, "android.ui.ISurfaceComposer")')
    for op in ('add', 'remove'):
        method = op + 'FpsListener'
        tag = op.upper() + '_FPS_LISTENER'
        args = ('int32_t taskId, ' if op == 'add' else '') + 'const sp<gui::IFpsListener>& listener'
        call = method + ('(taskId, listener)' if op == 'add' else '(listener)')
        contains('SurfaceComposerClient.h', f'static status_t {method}({args});')
        contains('SurfaceComposerClient.cpp', f'status_t SurfaceComposerClient::{method}({args}) '
                 f'{{ return ComposerService::getComposerService()->{call}; }}')
        proxy = one(ipc, rf'virtual status_t {method}\(.*?\) \{{ (.*?) \}} virtual status_t')
        writes = ['writeInterfaceToken, ISurfaceComposer::getInterfaceDescriptor()']
        reads = []
        if op == 'add':
            writes.append('writeInt32, taskId')
            reads.append('readInt32(&taskId)')
        writes.append('writeStrongBinder, IInterface::asBinder(listener)')
        reads.append('readNullableStrongBinder(&listener)')
        check(re.findall(r'SAFE_PARCEL\(data\.(.*?)\);', proxy) == writes and
              f'const status_t error = remote()->transact(BnSurfaceComposer::{tag}, data, &reply);' in proxy
              and 'reply.' not in proxy and proxy.endswith('return error;'), f'{method} proxy')
        stub = one(ipc, rf'case {tag}: \{{ (.*?) \}} case ')
        check(stub.startswith('CHECK_INTERFACE(ISurfaceComposer, data, reply);') and
              re.findall(r'data\.(read\w+\([^;]*\));', stub) == reads and
              'sp<gui::IFpsListener> listener;' in stub and 'reply->' not in stub and
              stub.endswith(f'return {call};'), f'{method} stub')
        reporter = 'addListener(listener, taskId)' if op == 'add' else 'removeListener(listener)'
        contains('SurfaceFlinger.cpp', f'status_t SurfaceFlinger::{method}({args}) '
                 f'{{ if (!listener) {{ return BAD_VALUE; }} mFpsReporter->{reporter}; return NO_ERROR; }}')

    # Both legacy Binder transactions run the permission check before the stub.
    contains('SurfaceFlinger.cpp', 'const String16 sReadFramebuffer("android.permission.READ_FRAME_BUFFER");',
             'status_t credentialCheck = CheckTransactCodeCredentials(code); '
             'if (credentialCheck != OK) { return credentialCheck; } '
             'status_t err = BnSurfaceComposer::onTransact(code, data, reply, flags);')
    gate = one('SurfaceFlinger.cpp', r'SurfaceFlinger::CheckTransactCodeCredentials\(uint32_t code\).*?'
               r'case ADD_FPS_LISTENER: case REMOVE_FPS_LISTENER: (.*?) \} case ')
    check('const int pid = ipc->getCallingPid(); const int uid = ipc->getCallingUid(); '
          'if ((uid != AID_GRAPHICS) && !PermissionCache::checkPermission(sReadFramebuffer, pid, uid)) {'
          in gate and gate.endswith('return PERMISSION_DENIED; } return OK;'), 'READ_FRAME_BUFFER gate')
    manifest = ElementTree.fromstring(files['AndroidManifest.xml'])
    check(any(e.get('{http://schemas.android.com/apk/res/android}name') == 'android.permission.READ_FRAME_BUFFER'
              for e in manifest.findall('uses-permission')), 'Shell permission request')

    # Platform bridge and listener identity. Check the private C++ export map
    # separately from the declaration. Device exports still need inspection.
    bridge = 'android::sp<android::IBinder> AIBinder_toPlatformBinder(AIBinder* binder)'
    contains('binder_libbinder.h', bridge + ';')
    contains('ibinder.cpp', bridge + ' { if (binder == nullptr) return nullptr; return binder->getBinder(); }',
             'if (!data.checkInterface(this)) { return STATUS_BAD_TYPE; } '
             'const AParcel in = AParcel::readOnly(this, &data);', 'getClass()->onTransact(this, code, &in, &out)')
    check(re.search(r'LIBBINDER_NDK_PLATFORM \{ global: [^{}]*extern "C\+\+" \{ [^{}]*'
                    r'AIBinder_toPlatformBinder\*;', text['libbinder_ndk.map.txt']), 'platform export')
    contains('IInterface.h', 'return INTERFACE::asInterface(obj);', 'BpInterface<INTERFACE>::onAsBinder() { return remote(); }')
    contains('FpsReporter.cpp', 'asBinder->linkToDeath(this);',
             'mListeners.emplace(wp<IBinder>(asBinder), TrackedListener{listener, taskId});',
             'mListeners.erase(who);', 'mListeners.erase(wp<IBinder>(IInterface::asBinder(listener)));',
             'currentState.metadata.getInt32(METADATA_TASK_ID, 0)', 'if (listener.taskId == taskId)',
             'listener.listener->onFpsReported(mFrameTimeline.computeFps(layerIds));')

    # No explicit ID. AIDL assigns the first user method the minimum ID,
    # and the C++ generator adds the first Binder transaction offset.
    check(VENDORED.read_bytes() == files['IFpsListener.aidl'].encode(), 'vendored AIDL digest')
    check(text['IFpsListener.aidl'] == 'package android.gui; oneway interface IFpsListener '
          '{ void onFpsReported(float fps); }', 'callback declaration')
    offset = int(one('aidl.cpp', r'const int kMinUserSetMethodId = (\d+);'))
    contains('aidl.cpp', 'int newId = kMinUserSetMethodId;', 'item->SetId(newId++);',
             'check_and_assign_method_ids(interface->GetMethods())')
    contains('generate_cpp.cpp', '"::android::IBinder::FIRST_CALL_TRANSACTION + " << method->GetId()',
             'if (method.IsOneway()) flags.push_back("::android::IBinder::FLAG_ONEWAY");',
             '"%s.writeInterfaceToken", kDataVarName), "getInterfaceDescriptor()"',
             'ParcelWriteMethodOf(a->GetType(), typenames)')
    contains('aidl_to_cpp.cpp', '{"float", "Float"}', 'return "write" + RawParcelMethod(type, typenames, false );')
    contains('Parcel.cpp', 'status_t Parcel::writeFloat(float val) { return writeAligned(val); }')
    callback = first + offset
    rust = compact(CALLBACK.read_text())
    check(re.findall(r'\bconst SF_ON_FPS_REPORTED: u32 = (\d+);', rust) == [str(callback)] and
          'c"android.gui.IFpsListener"' in rust, 'launcher callback ID or descriptor')
    return f'API {api}: add={add} remove={remove} callback={callback} oneway float, READ_FRAME_BUFFER'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='seed missing pinned AOSP files')
    args = parser.parse_args()
    reused, extra = m6a.inventory(), inventory()
    for api in AIDL:
        files = sources(api, reused, extra, args.fetch)
        print(compare(api, files))
    print('PASS static prototypes, platform Binder conversion, synchronous status, listener identity and AIDL')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, ElementTree.ParseError) as error:
        sys.exit(f'm6d: {error}')
