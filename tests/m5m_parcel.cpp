// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// SDK 33 wire fixture. Local Binder parcels and the pinned Android 13
// timeline codec only. No libgui, Binder services or private NDK bridge.
#include <binder/IBinder.h>
#include <binder/Parcel.h>
#include <gui/FrameTimelineInfo.h>
#include <cassert>
#include <cstdio>
#include "android13_transaction.h"
#include "android15_transaction.h"

#if defined(NDEBUG) || __ANDROID_API__ != 33
#error Use the API 33 compiler with assertions enabled
#endif

using android::FrameTimelineInfo;
using android::Parcel;

static void checkEmpty13() {
    Parcel p;
    assert(fps13::writeEmpty(p) && p.dataSize() == 104);
    p.setDataPosition(0);
    assert(!p.readUint32() && !p.readUint32());
    for (int i = 0; i < 4; ++i) assert(!p.readBool());
    assert(!p.readInt64() && p.readBool() && p.dataPosition() == 36);

    p.setDataPosition(36);
    assert(p.readInt64() == -1 && !p.readInt32() && !p.readInt64());
    p.setDataPosition(36);
    FrameTimelineInfo timeline{1, 2, 3};
    assert(!timeline.read(p) && p.dataPosition() == 56);
    assert(timeline.vsyncId == -1 && !timeline.inputEventId && !timeline.startTimeNanos);
    android::sp<android::IBinder> token;
    assert(!p.readNullableStrongBinder(&token) && !token && p.dataPosition() == 84);
    for (int i = 0; i < 4; ++i) assert(!p.readInt32());
    assert(!p.readBool() && !p.errorCheck() && p.dataPosition() == p.dataSize());
}

static void checkNewer(const Parcel& p, int32_t timelineBytes) {
    // A successful raw read still consumes the size word as part of vsyncId.
    p.setDataPosition(36);
    assert(p.readInt32() == timelineBytes);
    p.setDataPosition(36);
    FrameTimelineInfo timeline;
    assert(!timeline.read(p) && p.dataPosition() == 56);
    assert(timeline.vsyncId != -1 && timeline.inputEventId != 0);
    assert(p.dataPosition() < 36 + static_cast<size_t>(timelineBytes));
}

int main() {
    checkEmpty13();
    Parcel api34, api35;
    assert(fps14::writeEmpty(api34) && api34.dataSize() == 120);
    assert(fps15::writeEmpty(api35) && api35.dataSize() == 136);
    checkNewer(api34, 28);
    checkNewer(api35, 44);
    puts("PASS SDK 33 raw timeline: 104-byte parcel; SDK 34/35 timelines misdecode as expected");
}
