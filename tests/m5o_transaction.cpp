// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Exercise only the Android 13 transaction protocol. The factory below is
// local; the real pinned FrameTimelineInfo codec reads and writes its fields.
#include "android13_transaction.h"
#include <gui/FrameTimelineInfo.h>
#include <cassert>
#include <cstdio>

#ifdef NDEBUG
#error Assertions are required
#endif

using android::Parcel;
using android::Parcelable;
using fps13::Init;

enum class Fault {
    None, NullFactory, Foreign, ShortRead, MutateInput, WriteError,
    SeekOnly, ShortWriteSeek, WrongLength, WrongPosition, WrongBytes, BrokenClear, ThrowWrite,
};

struct Tx : Parcelable {
    static inline Fault fault;
    static inline unsigned created, destroyed, writes, clears;
    static inline Tx* allocation;
    const unsigned id = ++created;
    android::FrameTimelineInfo timeline{1, 2, 3};

    ~Tx() override { ++destroyed; }
    static std::unique_ptr<Tx> createFromParcel(const Parcel* p) {
        if (fault == Fault::NullFactory) return nullptr;
        auto tx = std::make_unique<Tx>();
        allocation = tx.get();
        assert(!tx->readFromParcel(p));
        return tx;
    }
    android::status_t readFromParcel(const Parcel* p) override {
        assert(p->dataSize() == 104 && !p->dataPosition());
        for (int i = 0; i < 6; ++i) assert(!p->readUint32());
        assert(!p->readInt64() && p->readBool() && p->dataPosition() == 36);
        assert(!timeline.read(*p) && p->dataPosition() == 56);
        assert(timeline.vsyncId == -1 && !timeline.inputEventId && !timeline.startTimeNanos);
        android::sp<android::IBinder> token;
        assert(!p->readNullableStrongBinder(&token) && !token && p->dataPosition() == 84);
        for (int i = 0; i < 4; ++i) assert(!p->readUint32());
        if (fault == Fault::ShortRead) return 0;
        assert(!p->readBool());
        if (fault == Fault::MutateInput) {
            p->setDataPosition(100);
            assert(!const_cast<Parcel*>(p)->writeBool(true));
        }
        return 0;
    }

    android::status_t writeToParcel(Parcel* p) const override {
        ++writes;
        if (fault == Fault::ThrowWrite) throw std::bad_alloc();
        if (fault == Fault::WriteError) return android::BAD_VALUE;
        if (fault == Fault::SeekOnly || fault == Fault::ShortWriteSeek) {
            if (fault == Fault::ShortWriteSeek) assert(!p->writeUint32(0));
            p->setDataPosition(104);
            return 0;
        }
        const uint32_t prefix[] = {0, 0, 0, 0, 0, 0, 0, 0, 1};
        assert(!p->write(prefix, sizeof(prefix)) && !timeline.write(*p));
        assert(!p->writeStrongBinder(android::sp<android::IBinder>{}));
        const uint32_t counts[4]{};
        assert(!p->write(counts, sizeof(counts)));
        assert(!p->writeBool(fault == Fault::WrongBytes || fault == Fault::MutateInput));
        if (fault == Fault::WrongLength) return p->writeUint32(0);
        if (fault == Fault::WrongPosition) p->setDataPosition(100);
        return 0;
    }
    void clear() {
        ++clears;
        timeline.clear();
        if (fault == Fault::BrokenClear) timeline.vsyncId = 0;
    }
};

int main() {
    const void* addressPoint;
    {
        Tx sample;
        std::memcpy(&addressPoint, static_cast<const void*>(&sample), sizeof(addressPoint));
    }
    std::unique_ptr<Parcelable> owner;
    Parcel occupied;
    assert(!occupied.writeInt32(7) && !fps13::writeEmpty(occupied));
    Tx::created = Tx::destroyed = 0;
    assert(fps13::initialize<Tx>(owner, nullptr) == Init::Rejected && !Tx::created);
    assert(fps13::initialize<Tx>(owner, addressPoint) == Init::Ready);
    assert(owner.get() == Tx::allocation && Tx::created == 1 && !Tx::destroyed);
    assert(Tx::writes == 2 && Tx::clears == 1 && Tx::allocation->id == 1);
    assert(fps13::initialize<Tx>(owner, addressPoint) == Init::Rejected);
    assert(owner.get() == Tx::allocation && Tx::created == 1 && !Tx::destroyed);
    owner.reset();
    assert(Tx::destroyed == 1);

    for (auto fault : {Fault::NullFactory, Fault::ShortRead, Fault::MutateInput, Fault::WriteError,
                       Fault::SeekOnly, Fault::ShortWriteSeek,
                       Fault::WrongLength, Fault::WrongPosition, Fault::WrongBytes,
                       Fault::BrokenClear, Fault::ThrowWrite, Fault::Foreign}) {
        Tx::fault = fault;
        Tx::created = Tx::destroyed = Tx::clears = Tx::writes = 0;
        auto* expected = fault == Fault::Foreign ? &addressPoint : addressPoint;
        try {
            auto status = fps13::initialize<Tx>(owner, expected);
            assert(fault != Fault::ThrowWrite);
            assert(status == (fault == Fault::Foreign ? Init::ForeignVtable : Init::Rejected));
        } catch (const std::bad_alloc&) {
            assert(fault == Fault::ThrowWrite);
        }
        assert(!owner && Tx::created == (fault != Fault::NullFactory));
        if (fault == Fault::Foreign) {
            assert(!Tx::writes && !Tx::destroyed);
            // Only the fixture knows the actual type of this rejected object.
            delete Tx::allocation;
        }
        assert(Tx::destroyed == Tx::created && Tx::clears == (fault == Fault::BrokenClear));
    }
    puts("PASS SDK 33 stand-in: 104-byte round trip, retained ID, virtual destruction and rejection paths");
}
