#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Replay the Android 11 layer identity and timing contracts from pinned AOSP sources."""
import argparse
import re
import sys

import m6a_sources as m6a
from aosp_source import ROOT, pinned

FIXTURE = ROOT / 'tests/fixtures/m6e.sha256'
CACHE = ROOT / 'cache/m6e'
REUSED = ('ActivityStack.java', 'Task.java', 'WindowManagerService.java', 'InputWindow.h',
          'SurfaceFlinger.cpp', 'Layer.h', 'Layer.cpp', 'BufferLayer.cpp', 'BufferStateLayer.cpp',
          'FrameTracker.cpp')
EXTRA = {
    'base/core/java/android/view': ('Display.java', 'SurfaceControl.java'),
    'base/services/core/java/com/android/server/display': ('DisplayManagerService.java',),
    'base/services/core/java/com/android/server/wm': ('InputMonitor.java', 'WindowStateAnimator.java',
                                                     'WindowSurfaceController.java'),
    'cmds/dumpsys': ('dumpsys.cpp',),
    'libs/binder': ('Parcel.cpp',),
    'libs/gui': ('LayerMetadata.cpp', 'include/gui/LayerMetadata.h'),
    'libs/ui': ('Fence.cpp', 'FenceTime.cpp', 'include/ui/Fence.h'),
    'services/surfaceflinger': ('BufferQueueLayer.cpp', 'BufferQueueLayer.h', 'BufferStateLayer.h',
                               'ContainerLayer.h', 'DisplayHardware/HWComposer.cpp', 'EffectLayer.h',
                               'FrameTracker.h', 'LayerProtoHelper.cpp', 'SurfaceFlinger.h',
                               'SurfaceTracing.h', 'layerproto/layers.proto'),
    'services/utils': ('PriorityDumper.cpp', 'include/serviceutils/PriorityDumper.h'),
}


def inventory():
    _, base, native = m6a.RELEASES['30']
    expected = {f'{folder}/{path}' for folder, paths in EXTRA.items() for path in paths}
    result = {}
    for line in FIXTURE.read_text().splitlines():
        digest, name = line.split('  ')
        if name not in expected or not re.fullmatch('[a-f0-9]{64}', digest):
            raise ValueError(f'bad or duplicate pin: {line}')
        expected.remove(name)
        path = CACHE / name
        if path.resolve() != path:
            raise ValueError(f'linked cache path: {path}')
        source = (f'frameworks/base/+/{base}/{name[5:]}' if name.startswith('base/')
                  else f'frameworks/native/+/{native}/{name}')
        result[path.name] = (path, source, digest)
    if expected:
        raise ValueError(f'missing pins: {sorted(expected)}')
    return result


def sources(fetch):
    reused = m6a.inventory()['30']
    files = {key: m6a.read_source(*reused[key], fetch) for key in REUSED}
    for key, args in inventory().items():
        files[key] = pinned(*args, fetch).decode('utf-8')
    return files


def compare(files):
    # Check the pinned declarations and call sites, not arbitrary C++ or Java.
    text = {key: ' '.join(re.sub(r'//[^\n]*|/[*].*?[*]/', ' ', code, flags=re.S).split())
            for key, code in files.items()}

    def check(key, *parts):
        for part in parts:
            if part not in text[key]:
                raise ValueError(f'unexpected {key}: {part}')

    # With one explicit service, options after the service name become service
    # args. --proto before the service would not get forwarded on this release.
    check('dumpsys.cpp', 'getopt_long(argc, argv, "+t:T:l", longOptions, &optionIndex)',
          'if (i == optind) { services.add(String16(argv[i])); } else { const String16 arg(argv[i]); args.add(arg);',
          'if (services.empty() || showListOnly) { services = listServices(priorityFlags, asProto); '
          'setServiceArgs(args, asProto, priorityFlags); }', 'service->dump(remote_end.get(), args)')
    check('PriorityDumper.h', 'virtual status_t dumpAll(int fd, const Vector<String16>& args, bool asProto);')
    check('PriorityDumper.cpp', 'PriorityDumper::PROTO_ARG[] = u"--proto";',
          'if (args[argIndex] == PROTO_ARG) { asProto = true;', 'strippedArgs.add(args[argIndex]);',
          'default: status = dumpAll(fd, strippedArgs, asProto);')
    check('SurfaceFlinger.h', 'return priorityDump(fd, args);', 'return doDump(fd, args, asProto);',
          'dumpProtoFromMainThread(uint32_t traceFlags = SurfaceTracing::TRACE_ALL)')
    check('SurfaceTracing.h', 'TRACE_CRITICAL = 1 << 0, TRACE_INPUT = 1 << 1, TRACE_COMPOSITION = 1 << 2, '
          'TRACE_EXTRA = 1 << 3, TRACE_HWC = 1 << 4, TRACE_ALL = 0xffffffff')
    sf = 'SurfaceFlinger.cpp'
    check(sf, 'if ((uid != AID_SHELL) && !PermissionCache::checkPermission(sDump, pid, uid))',
          'const LayersProto layersProto = dumpProtoFromMainThread(); if (asProto) { '
          'result.append(layersProto.SerializeAsString());',
          'const auto display = ON_MAIN_THREAD(getDefaultDisplayDeviceLocked()); LayersProto layersProto; '
          'for (const sp<Layer>& layer : mDrawingState.layersSortedByZ) { '
          'layer->writeToProto(layersProto, traceFlags, display.get());')

    def schema(message, *fields):
        body, = re.findall(r'message ' + message + ' [{] ([^{}]+) [}]', text['layers.proto'])
        for field in fields:
            if field not in body.rstrip(';').split('; '):
                raise ValueError(f'unexpected {message}: {field}')

    schema('LayersProto', 'repeated LayerProto layers = 1')
    schema('LayerProto', 'int32 id = 1', 'string name = 2', 'repeated int32 children = 3', 'string type = 5',
           'RegionProto visible_region = 7', 'uint32 layer_stack = 9', 'uint32 flags = 22', 'int32 parent = 25',
           'ActiveBufferProto active_buffer = 27', 'uint64 curr_frame = 37', 'map<int32, bytes> metadata = 42',
           'InputWindowInfoProto input_window_info = 47')
    schema('RegionProto', 'repeated RectProto rect = 2')
    schema('RectProto', 'int32 left = 1', 'int32 top = 2', 'int32 right = 3', 'int32 bottom = 4')
    schema('ActiveBufferProto', 'uint32 width = 1', 'uint32 height = 2')
    schema('InputWindowInfoProto', 'uint32 layout_params_type = 2', 'bool visible = 6', 'bool has_focus = 8')

    # Type and task live on different nodes. The window owner can also be on
    # a container above the focused buffer when WindowManager uses BLAST.
    for name in ('BufferQueueLayer', 'BufferStateLayer', 'ContainerLayer', 'EffectLayer'):
        check(name + '.h', 'getType() const override { return "' + name + '"; }')
    check('Display.java', 'public static final int DEFAULT_DISPLAY = 0;')
    check('DisplayManagerService.java', 'return isDefault ? Display.DEFAULT_DISPLAY : mNextNonDefaultDisplayId++;',
          'private int assignLayerStackLocked(int displayId) { return displayId; }')
    check('ActivityStack.java', 'class ActivityStack extends Task')
    check('Task.java', 'b.setEffectLayer().setMetadata(METADATA_TASK_ID, mTaskId);',
          'return super.makeAnimationLeash().setMetadata(METADATA_TASK_ID, mTaskId);')
    check('WindowManagerService.java', 'winAnimator.createSurfaceLocked(win.mAttrs.type, win.mOwnerUid);')
    check('WindowStateAnimator.java', 'new WindowSurfaceController(attrs.getTitle().toString(), width, '
          'height, format, flags, this, windowType, ownerUid);')
    check('WindowSurfaceController.java', '.setMetadata(METADATA_WINDOW_TYPE, windowType) '
          '.setMetadata(METADATA_OWNER_UID, ownerUid)', 'if (useBLAST) { b.setContainerLayer(); }',
          'mBLASTSurfaceControl = win.makeSurface() .setParent(mSurfaceControl)',
          'SurfaceControl getClientViewRootSurface() { if (mBLASTSurfaceControl != null) { '
          'return mBLASTSurfaceControl; } return mSurfaceControl; }')
    check('InputWindow.h', 'TYPE_BASE_APPLICATION = 1, TYPE_APPLICATION = 2, TYPE_APPLICATION_STARTING = 3,')
    check('InputMonitor.java', 'final boolean hasFocus = w.isFocused();', 'inputWindowHandle.hasFocus = hasFocus;',
          'mInputTransaction.setInputWindowInfo( w.mWinAnimator.mSurfaceController.getClientViewRootSurface(), '
          'inputWindowHandle);')
    for number, key in enumerate(('OWNER_UID', 'WINDOW_TYPE', 'TASK_ID'), 1):
        check('SurfaceControl.java', f'public static final int METADATA_{key} = {number};')
        check('LayerMetadata.h', f'METADATA_{key} = {number},')
    check('SurfaceControl.java', 'ByteBuffer.allocate(4).order(ByteOrder.nativeOrder()) '
          '.putInt(metadata.valueAt(i)).array()')
    check('LayerMetadata.cpp', 'p.writeInt32(value); data.resize(p.dataSize()); '
          'memcpy(data.data(), p.data(), p.dataSize());')
    check('Parcel.cpp', 'status_t Parcel::writeInt32(int32_t val) { return writeAligned(val); }',
          '*reinterpret_cast<T*>(mData+mDataPos) = val; return finishWrite(sizeof(val));')
    check('Layer.h', 'int32_t sequence{sSequence++};', 'getName() const { return mName; }')
    check('Layer.cpp', 'Layer::sSequence{1};', 'layerInfo->set_id(sequence); layerInfo->set_name(getName().c_str()); '
          'layerInfo->set_type(getType());', 'layerInfo->set_parent(parent->sequence); } else { layerInfo->set_parent(-1);',
          'layerInfo->add_children(child->sequence);', 'layerInfo->set_layer_stack(getLayerStack());',
          'return getDrawingState().layerStack; } return p->getLayerStack();', 'layerInfo->set_curr_frame(mCurrentFrameNumber);',
          'layerInfo->mutable_active_buffer()', 'LayerProtoHelper::writeToProto(getVisibleRegion(display),',
          'return outputLayer ? outputLayer->getState().visibleRegion : Region();',
          'layerInfo->mutable_input_window_info()', 'auto protoMap = layerInfo->mutable_metadata();',
          '(*protoMap)[entry.first] = std::string(entry.second.cbegin(), entry.second.cend());')
    check('LayerProtoHelper.cpp', 'if (region.isEmpty()) { return; }', 'regionProto->add_rect()',
          'activeBufferProto->set_width(buffer->getWidth()); activeBufferProto->set_height(buffer->getHeight());',
          'if (inputInfo.token == nullptr) { return; }', 'proto->set_layout_params_type(inputInfo.layoutParamsType);',
          'proto->set_visible(inputInfo.visible);', 'proto->set_has_focus(inputInfo.hasFocus);')

    # This is a layer history only when the caller supplies the complete name.
    check(sf, '{"--latency"s, argsDumper(&SurfaceFlinger::dumpStatsLocked)}',
          'std::string uniqueName = base::StringPrintf("%s#%u", name, dupeCounter);',
          'StringAppendF(&result, "%" PRId64 "\\n", getVsyncPeriod()); if (args.size() > 1) { '
          'const auto name = String8(args[1]); mCurrentState.traverseInZOrder([&](Layer* layer) { '
          'if (layer->getName() == name.string()) { layer->dumpFrameStats(result); } }); '
          '} else { mAnimFrameTracker.dumpStats(result); }')
    check('Layer.cpp', 'void Layer::dumpFrameStats(std::string& result) const { mFrameTracker.dumpStats(result); }')
    check('FrameTracker.h', 'NUM_FRAME_RECORDS = 128', 'desiredPresentTime(0), frameReadyTime(0), actualPresentTime(0)')
    check('FrameTracker.cpp', 'void FrameTracker::dumpStats(std::string& result) const { Mutex::Autolock lock(mMutex); '
          'processFencesLocked(); const size_t o = mOffset; for (size_t i = 1; i < NUM_FRAME_RECORDS; i++) { '
          'const size_t index = (o+i) % NUM_FRAME_RECORDS; '
          'base::StringAppendF(&result, "%" PRId64 "\\t%" PRId64 "\\t%" PRId64 "\\n", '
          'mFrameRecords[index].desiredPresentTime, mFrameRecords[index].actualPresentTime, '
          'mFrameRecords[index].frameReadyTime); } result.append("\\n"); }')

    # All latched layers share a display fence. The fallback writes an immediate
    # refresh estimate. Only a retained fence can resolve a still-pending historical slot.
    check(sf, 'const auto* display = ON_MAIN_THREAD(getDefaultDisplayDeviceLocked()).get();',
          'mPreviousPresentFences[0] = display ? getHwComposer().getPresentFence(*display->getId()) : Fence::NO_FENCE; '
          'auto presentFenceTime = std::make_shared<FenceTime>(mPreviousPresentFences[0]);',
          'mDrawingState.traverse([&](Layer* layer) { const bool frameLatched = layer->onPostComposition(display, '
          'glCompositionDoneFenceTime, presentFenceTime, compositorTiming);')
    check('BufferQueueLayer.cpp', 'mBufferInfo.mDesiredPresentTime = mConsumer->getTimestamp();')
    check('BufferStateLayer.cpp', 'mBufferInfo.mDesiredPresentTime = s.desiredPresentTime;')
    check('BufferLayer.cpp', 'if (!mBufferInfo.mFrameLatencyNeeded) return false;',
          'mFrameTracker.setDesiredPresentTime(desiredPresentTime);', 'if (presentFence->isValid()) {',
          'mFrameTracker.setActualPresentFence(std::shared_ptr<FenceTime>(presentFence));',
          'const nsecs_t actualPresentTime = mFlinger->getHwComposer().getRefreshTimestamp(*displayId);',
          'mFrameTracker.setActualPresentTime(actualPresentTime); } mFrameTracker.advanceFrame(); '
          'mBufferInfo.mFrameLatencyNeeded = false;')
    check('HWComposer.cpp', 'return mDisplayData.at(displayId).lastPresentFence;',
          'nsecs_t now = systemTime(CLOCK_MONOTONIC); auto vsyncPeriodNanos = getDisplayVsyncPeriod(displayId); '
          'return now - ((now - displayData.lastHwVsync) % vsyncPeriodNanos);')
    check('Fence.h', 'SIGNAL_TIME_PENDING = INT64_MAX;', 'SIGNAL_TIME_INVALID = -1;')
    check('Fence.cpp', 'if (finfo->status != 1) { sync_file_info_free(finfo); return SIGNAL_TIME_PENDING; }',
          'timestamp = pinfo[i].timestamp_ns;', 'return nsecs_t(timestamp);')
    check('FenceTime.cpp', 'signalTime = fence->getSignalTime();',
          'if (signalTime != Fence::SIGNAL_TIME_PENDING) { std::lock_guard<std::mutex> lock(mMutex); mFence.clear();')
    check('FrameTracker.cpp', 'mFrameRecords[mOffset].actualPresentTime = presentTime;',
          'mFrameRecords[mOffset].actualPresentFence = std::move(readyFence);',
          'mOffset = (mOffset+1) % NUM_FRAME_RECORDS;', 'mFrameRecords[mOffset].actualPresentTime = INT64_MAX;',
          'pfence = records[idx].actualPresentFence; if (pfence != nullptr) { '
          'records[idx].actualPresentTime = pfence->getSignalTime(); '
          'if (records[idx].actualPresentTime < INT64_MAX) { records[idx].actualPresentFence = nullptr;')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='seed missing pinned AOSP files')
    files = sources(parser.parse_args().fetch)
    compare(files)
    print(f'API 30: verified {len(files)} sources ({len(REUSED)} M6a, {len(files) - len(REUSED)} M6e)')
    print('PASS SurfaceFlinger --proto, primary stack, task ancestry, window owner and focus')
    print('PASS exact --latency name, period + 127 rows, pending display fence vs refresh fallback')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f'm6e: {error}')
