// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once
#include <binder/IBinder.h>
#include <binder/Parcel.h>
#include <binder/Parcelable.h>
#include <array>
#include <cstring>
#include <memory>
#include <type_traits>

#if __ANDROID_API__ != 33 || !defined(__aarch64__)
#error Only for the isolated ARM64 Android 13 transaction trial
#endif

namespace fps13 {
// frameworks/native 2fe7eddf, SurfaceComposerClient.cpp:768. Use a local
// platform Parcel; SDK 33 does not provide the NDK viewPlatformParcel bridge.
static_assert(sizeof(android::Parcel) == 120 && alignof(android::Parcel) == 8);
constexpr size_t wireBytes = 104;

inline bool complete(const android::Parcel& p) {
    if (p.errorCheck() || p.dataPosition() != wireBytes) return false;
    // SDK 33 dataSize() includes the cursor even if a writer only sought
    // past the payload. Measure at zero before reading any bytes.
    p.setDataPosition(0);
    const bool valid = p.dataSize() == wireBytes && p.data() != nullptr;
    p.setDataPosition(wireBytes);
    return valid;
}

inline bool writeEmpty(android::Parcel& p) {
    // The ID belongs to the factory allocation and is absent from the wire.
    if (p.dataSize() || p.dataPosition() || p.errorCheck() ||
        p.writeUint32(0) || p.writeUint32(0) || p.writeBool(false) || p.writeBool(false) ||
        p.writeBool(false) || p.writeBool(false) || p.writeInt64(0) || p.writeBool(true))
        return false;
    // Raw FrameTimelineInfo (no length), then the null apply token.
    if (p.writeInt64(-1) || p.writeInt32(0) || p.writeInt64(0) ||
        p.writeStrongBinder(android::sp<android::IBinder>{})) return false;
    // Displays, listeners, composer states, focus requests, syncInputWindows.
    return !p.writeUint32(0) && !p.writeUint32(0) && !p.writeUint32(0) &&
           !p.writeInt32(0) && !p.writeBool(false) && complete(p);
}

// A foreign vtable must terminate the isolated trial: there is no safe
// virtual call, even to free that allocation. Never retry in that process.
enum class Init { Ready, Rejected, ForeignVtable };

template<class Tx>
[[nodiscard]] Init initialize(std::unique_ptr<android::Parcelable>& owner,
                              const void* addressPoint) {
    static_assert(std::is_base_of_v<android::Parcelable, Tx> && std::has_virtual_destructor_v<Tx>);
    static_assert(!requires(Tx& t) { t.getId(); }, "wrong transaction family");
    if (owner || !addressPoint) return Init::Rejected;
    android::Parcel in;
    if (!writeEmpty(in)) return Init::Rejected;
    std::array<uint8_t, wireBytes> expected;
    std::memcpy(expected.data(), in.data(), wireBytes);
    in.setDataPosition(0);
    auto* tx = Tx::createFromParcel(&in).release();
    if (!tx) return Init::Rejected;
    const void* vptr;
    std::memcpy(&vptr, static_cast<const void*>(tx), sizeof(vptr));
    if (vptr != addressPoint) return Init::ForeignVtable;

    std::unique_ptr<android::Parcelable> checked(tx);
    const auto exact = [&](const android::Parcel& p) {
        return complete(p) && !std::memcmp(p.data(), expected.data(), wireBytes);
    };
    const auto roundTrip = [&]() {
        android::Parcel out;
        return !checked->writeToParcel(&out) && exact(out);
    };
    if (!exact(in) || !roundTrip()) return Init::Rejected;
    // Unlike SDK 34/35, the factory keeps its generated ID. No placement
    // construction, getter, serialized ID or locally sized Tx allocation.
    tx->clear();
    if (!roundTrip()) return Init::Rejected;
    owner = std::move(checked);
    return Init::Ready;
}
} // namespace fps13
