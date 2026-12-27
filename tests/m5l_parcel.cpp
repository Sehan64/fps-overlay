// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Decode the M5k empty parcel using Android 14's generated timeline codec.
// Only local Binder parcels are used; no libgui or service calls.
#include <android/gui/FrameTimelineInfo.h>
#include <binder/IBinder.h>
#include <cassert>
#include <cstdio>
#include <memory>
#include "android15_transaction.h"

#ifdef NDEBUG
#error This fixture requires assertions
#endif

using android::gui::FrameTimelineInfo;

static FrameTimelineInfo decode(const android::Parcel& p, size_t timelineBytes) {
    p.setDataPosition(0);
    assert(p.readUint64() == 0 && p.readUint32() == 0); // ID, nesting
    assert(!p.readBool() && !p.readBool() && !p.readBool());
    assert(p.readInt64() == 0 && p.readBool()); // desired time, auto timestamp
    assert(p.dataPosition() == 36 && p.readUint32() == timelineBytes);
    p.setDataPosition(36);
    FrameTimelineInfo timeline;
    assert(!timeline.readFromParcel(&p) && timeline == FrameTimelineInfo{});
    assert(p.dataPosition() == 36 + timelineBytes);
    android::sp<android::IBinder> token;
    assert(!p.readNullableStrongBinder(&token) && !token);
    assert(p.dataPosition() == 36 + timelineBytes + 28);
    for (int i = 0; i < 7; ++i) assert(p.readUint32() == 0);
    assert(!p.errorCheck() && p.dataPosition() == p.dataSize());
    return timeline;
}

int main() {
    using ParcelPtr = std::unique_ptr<AParcel, decltype(&AParcel_delete)>;
    ParcelPtr src(AParcel_create(), AParcel_delete), dst(AParcel_create(), AParcel_delete);
    assert(src && dst);
    auto* in = AParcel_viewPlatformParcel(src.get());
    auto* out = AParcel_viewPlatformParcel(dst.get());
    assert(in && out && fps15::writeEmpty(*in) && in->dataSize() == 136);

    // AIDL skips the two unknown trailing int64 fields on read, but the
    // Android 14 writer does not reproduce them. Preserve the common prefix.
    const auto timeline = decode(*in, 44);
    assert(!out->write(in->data(), 36) && !timeline.writeToParcel(out));
    assert(!out->writeStrongBinder(android::sp<android::IBinder>{}));
    for (int i = 0; i < 7; ++i) assert(!out->writeUint32(0));
    assert(out->dataSize() == 120 && decode(*out, 28) == timeline);
    puts("PASS SDK 34 timeline: SDK 35 parcel decoded (136 bytes), re-encoded (120 bytes)");
}
