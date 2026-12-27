// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once
#include <android/binder_parcel.h>
#include <binder/Parcel.h>
#include <array>
#include <cstdint>
#include <cstring>
#include <memory>
#include <new>
#include <type_traits>
#include <unistd.h>
#include <utility>

// Private bridge in frameworks/native libs/binder/ndk/include_platform.
// All Parcels stay local and are owned by the NDK, never by this shim.
android::Parcel* AParcel_viewPlatformParcel(AParcel*);

namespace fps_transaction {
template<int Api>
constexpr size_t wireBytes = Api == 34 ? 120 : 136;

template<int Api>
inline bool complete(const android::Parcel& p) {
    if (p.errorCheck() || p.dataPosition() != wireBytes<Api>) return false;
    // dataSize can include a cursor beyond the written payload. Measure
    // from zero before comparing bytes, then restore the caller's cursor.
    p.setDataPosition(0);
    const bool valid = p.dataSize() == wireBytes<Api> && p.data() != nullptr;
    p.setDataPosition(wireBytes<Api>);
    return valid;
}

// frameworks/native: dac2b8cb (SDK 34) and 9224694e (SDK 35) share the
// transaction prefix and suffix, but not the inline FrameTimelineInfo.aidl.
// A zero ID is a local construction sentinel only. Never submit this transaction.
template<int Api>
inline bool writeEmpty(android::Parcel& p) {
    static_assert(Api == 34 || Api == 35);
    if (p.dataSize() || p.dataPosition() || p.errorCheck() ||
        p.writeUint64(0) || p.writeUint32(0) || p.writeBool(false) || p.writeBool(false) ||
        p.writeBool(false) || p.writeInt64(0) || p.writeBool(true)) return false;
    // The length includes itself; there is no presence bit. SDK 35 appends
    // skippedFrameVsyncId and skippedFrameStartTimeNanos.
    constexpr int32_t timelineBytes = Api == 34 ? 28 : 44;
    if (p.writeInt32(timelineBytes) || p.writeInt64(-1) || p.writeInt32(0) ||
        p.writeInt64(0) || p.writeBool(false)) return false;
    if constexpr (Api == 35) {
        if (p.writeInt64(-1) || p.writeInt64(0)) return false;
    }
    if (p.writeStrongBinder(android::sp<android::IBinder>{})) return false;
    // Displays, listeners, composer states, focus requests, window listeners,
    // uncached buffers and merged transaction IDs.
    for (int i = 0; i < 7; ++i) {
        if (p.writeUint32(0)) return false;
    }
    static_assert(wireBytes<Api> == 36 + timelineBytes + 28 + 7 * 4);
    return complete<Api>(p);
}

inline bool matches(const void* tx, const void* addressPoint) {
    if (!tx || !addressPoint) return false;
    const void* vptr;
    std::memcpy(&vptr, tx, sizeof(vptr));
    return vptr == addressPoint;
}

// Tx is supplied by libgui; the offline fixture substitutes a local Parcelable.
template<int Api, class Tx>
bool initialize(std::unique_ptr<android::Parcelable>& owner, const void* addressPoint) {
    static_assert(std::is_base_of_v<android::Parcelable, Tx> &&
                  std::has_virtual_destructor_v<Tx> && alignof(Tx) <= __STDCPP_DEFAULT_NEW_ALIGNMENT__);
    if (!addressPoint || owner) return false;
    using ParcelPtr = std::unique_ptr<AParcel, decltype(&AParcel_delete)>;
    ParcelPtr src(AParcel_create(), AParcel_delete);
    if (!src) return false;
    auto* in = AParcel_viewPlatformParcel(src.get());
    if (!in || !writeEmpty<Api>(*in)) return false;
    std::array<uint8_t, wireBytes<Api>> expected;
    std::memcpy(expected.data(), in->data(), expected.size());
    in->setDataPosition(0);
    auto* tx = Tx::createFromParcel(in).release();
    // Never dispatch through a foreign vtable, including to destroy the object.
    // Such a mismatch must end the isolated trial process.
    if (!matches(tx, addressPoint)) return false;
    std::unique_ptr<android::Parcelable> checked(tx);
    const auto inputIntact = [&]() {
        return complete<Api>(*in) && !std::memcmp(in->data(), expected.data(), expected.size());
    };
    const auto roundTrip = [&](bool freshId) {
        // Use a new destination for each write. A truncated second write
        // must never see the bytes of the first encoding.
        ParcelPtr dst(AParcel_create(), AParcel_delete);
        if (!dst || !inputIntact()) return false;
        auto* out = AParcel_viewPlatformParcel(dst.get());
        if (!out || checked->writeToParcel(out) || !complete<Api>(*out) || !inputIntact())
            return false;
        if (!freshId) return !std::memcmp(out->data(), expected.data(), expected.size());
        // After reconstruction only the first uint64_t may change. Read it
        // from the parcel without importing getId() or accessing Tx fields.
        uint64_t id;
        std::memcpy(&id, out->data(), sizeof(id));
        return (id >> 32) == static_cast<uint32_t>(getpid()) && static_cast<uint32_t>(id) &&
               !std::memcmp(out->data() + sizeof(id), expected.data() + sizeof(id),
                            expected.size() - sizeof(id));
    };
    if (!roundTrip(false)) return false;

    // The factory uses make_unique<Tx>, then overwrites the generated ID with
    // the parcel's ID. Neither SDK's clear() restores it. Reuse the same
    // platform allocation: virtual complete destructor (no free), then the
    // exported default constructor, which owns the process-wide ID sequence.
    void* storage = tx;
    checked.release()->~Parcelable();
    try {
        tx = ::new (storage) Tx();
    } catch (...) {
        ::operator delete(storage);
        return false;
    }
    if (!matches(tx, addressPoint)) return false;
    checked.reset(tx);
    tx->clear();
    if (!roundTrip(true)) return false;
    owner = std::move(checked);
    return true;
}
} // namespace fps_transaction

namespace fps14 {
inline bool writeEmpty(android::Parcel& p) { return fps_transaction::writeEmpty<34>(p); }
template<class Tx>
bool initialize(std::unique_ptr<android::Parcelable>& owner, const void* addressPoint) {
    return fps_transaction::initialize<34, Tx>(owner, addressPoint);
}
} // namespace fps14

namespace fps15 {
inline bool writeEmpty(android::Parcel& p) { return fps_transaction::writeEmpty<35>(p); }
template<class Tx>
bool initialize(std::unique_ptr<android::Parcelable>& owner, const void* addressPoint) {
    return fps_transaction::initialize<35, Tx>(owner, addressPoint);
}
} // namespace fps15
