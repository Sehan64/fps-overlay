// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Exercise the Android 14/15 initializer with real local Binder parcels. The
// transaction is a stand-in; no libgui, compositor or Binder service is used.
#include <android/gui/FrameTimelineInfo.h>
#include <binder/IBinder.h>
#include <cassert>
#include <cstdio>
#include <cstring>
#include <memory>
#include <unistd.h>
#include "android15_transaction.h"

#ifdef NDEBUG
#error This fixture requires assertions
#endif

using android::Parcel;
using android::Parcelable;
using android::gui::FrameTimelineInfo;

#if __ANDROID_API__ == 34
namespace adapter = fps14;
constexpr size_t parcelBytes = 120, timelineEnd = 64;
#elif __ANDROID_API__ == 35
namespace adapter = fps15;
constexpr size_t parcelBytes = 136, timelineEnd = 80;
#else
#error Build with API 34 or 35 and the matching generated FrameTimelineInfo
#endif

enum class Fault {
    None, NullFactory, ForeignVtable, ShortRead, BadRoundTrip, BadReset, ZeroCounter, WrongPid, ThrowCtor,
    MutateInput, MutateOnReset, SeekOnly, ShortResetSeek, BadCursor, BadResetCursor,
};

struct Tx : Parcelable {
    static inline Fault fault;
    static inline unsigned attempts, destroyed, clears;
    static inline void* allocation;
    static inline const Parcel* input;
    uint64_t id;

    Tx() {
        id = (uint64_t(getpid()) << 32) | ++attempts;
        if (attempts == 2) {
            assert(this == allocation && destroyed == 1);
            if (fault == Fault::ThrowCtor) throw std::bad_alloc();
            if (fault == Fault::ZeroCounter) id &= ~uint64_t(UINT32_MAX);
            if (fault == Fault::WrongPid) id ^= uint64_t{1} << 32;
        }
    }
    ~Tx() override { ++destroyed; }
    static void mutateInput() {
        input->setDataPosition(parcelBytes - 4);
        assert(!const_cast<Parcel*>(input)->writeUint32(1));
    }
    void clear() { // SDK 34 and 35 preserve the ID.
        ++clears;
        if (fault == Fault::MutateOnReset) mutateInput();
    }

    static std::unique_ptr<Tx> createFromParcel(const Parcel* p) {
        if (fault == Fault::NullFactory) return nullptr;
        auto tx = std::make_unique<Tx>();
        allocation = tx.get();
        input = p;
        assert(tx->readFromParcel(p) == 0);
        if (fault == Fault::MutateInput) mutateInput();
        return tx;
    }

    // Independently consume the dac2b8cb or 9224694e transaction. Use the
    // generated AIDL decoder for the embedded timeline (no presence word).
    android::status_t readFromParcel(const Parcel* p) override {
        assert(p->dataSize() == parcelBytes && p->dataPosition() == 0);
        assert(!p->readUint64(&id) && id == 0);
        assert(p->readUint32() == 0); // nesting
        assert(!p->readBool() && !p->readBool() && !p->readBool());
        assert(p->readInt64() == 0 && p->readBool());
        FrameTimelineInfo timeline;
        assert(!timeline.readFromParcel(p) && timeline == FrameTimelineInfo{});
        assert(p->dataPosition() == timelineEnd);
        android::sp<android::IBinder> token;
        assert(!p->readNullableStrongBinder(&token) && !token);
        assert(p->dataPosition() == timelineEnd + 28);
        for (int i = 0; i < 7; ++i) assert(p->readUint32() == 0);
        assert(p->dataPosition() == parcelBytes);
        if (fault == Fault::ShortRead) p->setDataPosition(parcelBytes - 4);
        return 0;
    }

    android::status_t writeToParcel(Parcel* p) const override {
        assert(p != input && !p->dataSize() && !p->dataPosition());
        assert(clears == attempts - 1);
        if (fault == Fault::SeekOnly || (fault == Fault::ShortResetSeek && attempts == 2)) {
            if (attempts == 2) assert(!p->writeUint64(id));
            p->setDataPosition(parcelBytes);
            return 0;
        }
        const uint32_t prefix[] = {0, 0, 0, 0, 0, 0, 1}; // nesting through auto-timestamp
        uint32_t counts[7]{};
        // Mirror a corrupted input: comparing against the live source alone
        // would let both mutated representations match.
        if (fault == Fault::MutateInput || (fault == Fault::BadRoundTrip && attempts == 1) ||
            ((fault == Fault::MutateOnReset || fault == Fault::BadReset) && attempts == 2))
            counts[6] = 1;
        assert(!p->writeUint64(id) && !p->write(prefix, sizeof(prefix)));
        assert(!FrameTimelineInfo{}.writeToParcel(p));
        assert(!p->writeStrongBinder(android::sp<android::IBinder>{}));
        assert(!p->write(counts, sizeof(counts)));
        if ((fault == Fault::BadCursor && attempts == 1) ||
            (fault == Fault::BadResetCursor && attempts == 2)) p->setDataPosition(parcelBytes - 4);
        return 0;
    }
};

int main() {
    const void* addressPoint;
    {
        Tx sample;
        std::memcpy(&addressPoint, static_cast<const void*>(&sample), sizeof(addressPoint));
    }
    struct Case { Fault fault; unsigned attempts; };
    constexpr Case cases[] = {
        {Fault::NullFactory, 0}, {Fault::ForeignVtable, 1}, {Fault::ShortRead, 1},
        {Fault::BadRoundTrip, 1}, {Fault::MutateInput, 1}, {Fault::SeekOnly, 1},
        {Fault::BadCursor, 1}, {Fault::BadReset, 2}, {Fault::BadResetCursor, 2},
        {Fault::ShortResetSeek, 2}, {Fault::MutateOnReset, 2}, {Fault::ThrowCtor, 2},
        {Fault::ZeroCounter, 2}, {Fault::WrongPid, 2}, {Fault::None, 2},
    };
    for (auto [fault, attempts] : cases) {
        Tx::fault = fault;
        Tx::attempts = Tx::destroyed = Tx::clears = 0;
        Tx::allocation = nullptr;
        std::unique_ptr<Parcelable> owner;
        const void* expected = fault == Fault::ForeignVtable ? &addressPoint : addressPoint;
        assert(adapter::initialize<Tx>(owner, expected) == (fault == Fault::None));
        if (fault == Fault::ForeignVtable) {
            // The adapter may not call even a destructor on an unknown vtable.
            // Only the fixture knows this is a real Tx and can free it safely.
            assert(!owner && Tx::attempts == 1 && Tx::destroyed == 0);
            delete static_cast<Tx*>(Tx::allocation);
            continue;
        }
        if (fault == Fault::None) {
            assert(owner && Tx::destroyed == 1);
            assert(static_cast<Tx*>(owner.get())->id == ((uint64_t(getpid()) << 32) | 2));
            owner.reset();
        } else {
            assert(!owner);
        }
        assert(Tx::attempts == attempts && Tx::destroyed == attempts - (fault == Fault::ThrowCtor));
        assert(Tx::clears == (attempts == 2 && fault != Fault::ThrowCtor));
    }
    std::printf("PASS Android %d fixture: %zu-byte parcel, fresh ID, ownership and rejection paths\n",
                __ANDROID_API__ == 34 ? 14 : 15, parcelBytes);
}
