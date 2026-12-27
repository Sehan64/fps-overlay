// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Local ARM64 Binder only. Exercise the production initializer against the
// pinned TransactionState methods and generated FrameTimelineInfo codec.
#include "android17_transaction.h"
#include <android/gui/FrameTimelineInfo.h>
#include <atomic>
#include <cassert>
#include <cstdio>
#include <vector>

#ifdef NDEBUG
#error This fixture requires assertions
#endif

namespace {
using android::IBinder;
using android::NO_ERROR;
using android::Parcel;
using android::Parcelable;
using android::sp;
using android::status_t;
using android::gui::FrameTimelineInfo;
static_assert(sizeof(FrameTimelineInfo) == (fps17::qpr2 ? 88 : 80));

// No surfaces or callbacks are expected. Nonempty vectors on this path
// must fail rather than decode a stand-in for an unknown parcelable.
struct Unexpected : Parcelable {
    status_t writeToParcel(Parcel*) const override { std::abort(); }
    status_t readFromParcel(const Parcel*) override { std::abort(); }
    status_t write(Parcel&) const { std::abort(); }
    status_t read(const Parcel&) { std::abort(); }
};
using ComposerState = Unexpected;
using DisplayState = Unexpected;
struct client_cache_t { android::wp<IBinder> token; uint64_t id; };
namespace gui {
using EarlyWakeupInfo = Unexpected;
struct Pid {
    enum { INVALID = -1 };
    int32_t value;
    Pid(int32_t pid = INVALID) : value(pid) {}
    int32_t val() const { return value; }
};
}

struct EmptyCallbacks {
    void clear() {}
    status_t writeToParcel(Parcel* p) const { return p->writeBool(false) || p->writeUint32(0); }
    status_t readFromParcel(const Parcel* p) { return p->readBool() || p->readUint32(); }
};
struct EmptyInput {
    void clear() {}
    status_t write(Parcel& p) const { return p.writeUint32(0) || p.writeInt32(0); }
    status_t read(const Parcel& p) { return p.readUint32() || p.readInt32(); }
};
struct TransactionState {
    uint64_t mId = 0;
    uint32_t mFlags = 0;
    int64_t mDesiredPresentTime = 0;
    bool mIsAutoTimestamp = true;
    FrameTimelineInfo mFrameTimelineInfo;
    std::vector<client_cache_t> mUncacheBuffers;
    std::vector<uint64_t> mMergedTransactionIds;
    EmptyCallbacks mCallbacks;
    EmptyInput mInputWindowCommands;
    std::vector<Unexpected> mEarlyWakeupInfos, mComposerStates, mDisplayStates, mBarriers;
#ifdef FPS_ANDROID17_QPR2
    std::vector<Unexpected> mOoprTransactions, mScreenCaptureRequests;
    gui::Pid mOriginPidForFrameTimeline{getpid()};
#endif
    status_t writeToParcel(Parcel*) const;
    status_t readFromParcel(const Parcel*);
    void clear();
};

bool oopr;
#ifdef FPS_ANDROID17_QPR2
bool com_android_graphics_libgui_flags_out_of_process_rendering() { return oopr; }
#endif
std::atomic<uint32_t> idCounter = 0;
#define SAFE_PARCEL(fn, ...) do { if (auto rc = fn(__VA_ARGS__)) return rc; } while (false)
#define SAFE_PARCEL_READ_SIZE(fn, ptr, limit) \
    do { SAFE_PARCEL(fn, ptr); if (*(ptr) > (limit)) return -1; } while (false);
#include "state.inc"
#undef SAFE_PARCEL_READ_SIZE
#undef SAFE_PARCEL

enum class Fault {
    None, NullFactory, ForeignTable, ShortRead, MutateInput, Truncated, Trailing, WrongCursor,
    CorruptTimeline, BadPresence, WrongPid, ZeroId, BadClear, BadOrigin, BadMarker, WrongFlag,
    ChangedId, Ambiguous192, Android16Qpr2, FailedDestructor,
};

struct Tx : Parcelable {
    static inline Fault fault;
    static inline unsigned destroyed, writes, clears;
    static inline Tx* allocation;
    TransactionState state;
    bool cleared = false;

    ~Tx() override {
        if (fault == Fault::FailedDestructor) _exit(71);
        ++destroyed;
    }
    void clear() {
        assert(!cleared);
        ++clears;
        cleared = true;
        state.clear();
        state.mId = generateId();
        if (fault == Fault::ZeroId) state.mId &= ~uint64_t(UINT32_MAX);
        if (fault == Fault::WrongPid) state.mId ^= uint64_t{1} << 32;
        if (fault == Fault::BadClear) state.mFlags = 1;
#ifdef FPS_ANDROID17_QPR2
        if (fault == Fault::BadOrigin) state.mOriginPidForFrameTimeline = getpid();
#endif
    }

    static std::unique_ptr<Tx>
#ifdef FPS_ANDROID17_QPR2
    createFromParcelWithoutPresence(const Parcel* p) {
#else
    createFromParcel(const Parcel* p) {
#endif
        if (fault == Fault::NullFactory) return nullptr;
        auto tx = std::make_unique<Tx>();
        allocation = tx.get();
        assert(!tx->readFromParcel(p));
        return tx;
    }

    status_t readFromParcel(const Parcel* p) override {
        const size_t size = fps17::qpr2 ? (oopr ? 192 : 188) : 172;
        assert(!p->dataPosition() && p->dataSize() == size);
        assert(!state.readFromParcel(p) && p->dataPosition() == size - 36);
        assert(!state.mId && !state.mFlags && !state.mDesiredPresentTime && state.mIsAutoTimestamp);
        assert(state.mFrameTimelineInfo == FrameTimelineInfo{});
#ifdef FPS_ANDROID17_QPR2
        assert(state.mOriginPidForFrameTimeline.val() == getpid());
#endif
        assert(!p->readBool());
        sp<IBinder> token;
        assert(!p->readNullableStrongBinder(&token) && !token);
        assert(p->readUint32() == 0 && p->dataPosition() == size);
        if (fault == Fault::ShortRead) p->setDataPosition(size - 4);
        if (fault == Fault::MutateInput) {
            p->setDataPosition(size - 4);
            assert(!const_cast<Parcel*>(p)->writeUint32(1));
        }
        return 0;
    }

    status_t writeToParcel(Parcel* p) const override { return encode(p, fps17::qpr2); }
#ifdef FPS_ANDROID17_QPR2
    status_t writeToParcelWithoutPresence(Parcel* p) const { return encode(p, false); }
#endif
    status_t encode(Parcel* p, bool wrapped) const {
        ++writes;
        assert(!p->dataSize() && !p->dataPosition());
        if (fault == Fault::Android16Qpr2) {
            // A valid 36.1 writer has the same timeline presence word but
            // only six fields. It must never pass as a 37.x transaction.
            assert(!p->writeUint64(0) && !p->writeUint32(0) && !p->writeInt64(0) && p->writeBool(true) == 0);
            assert(!p->writeInt32(1) && !p->writeInt32(44));
            assert(!p->writeInt64(-1) && !p->writeInt32(0) && !p->writeInt64(0) &&
                   !p->writeBool(false) && !p->writeInt64(-1) && !p->writeInt64(0));
            for (int i = 0; i < 10; ++i) assert(!p->writeUint32(0));
            assert(!p->writeBool(false) && !p->writeStrongBinder(sp<IBinder>{}) && !p->writeUint32(0));
            assert(p->dataSize() == 148);
            return 0;
        }
        if (fault == Fault::Truncated) {
            // A seek to the expected end must not hide missing payload.
            assert(!p->writeUint64(0));
            p->setDataPosition(fps17::bodySize(oopr));
            return 0;
        }
        const bool ambiguous = fault == Fault::Ambiguous192 && wrapped != oopr;
        if (ambiguous) {
            // Switch between the two 192-byte forms without changing length.
            assert(fps17::qpr2);
            wrapped = !wrapped;
        }
        if (wrapped) assert(!p->writeInt32(fault == Fault::BadMarker ? 0 : 1));
        const bool swap = fault == Fault::WrongFlag || ambiguous;
        if (swap) oopr = !oopr;
        assert(!state.writeToParcel(p));
        if (swap) oopr = !oopr;
        assert(!p->writeBool(false) && !p->writeStrongBinder(sp<IBinder>{}) && !p->writeUint32(0));
        const size_t end = p->dataPosition();
        if (fault == Fault::Trailing) assert(!p->writeUint32(0));
        if (fault == Fault::WrongCursor) p->setDataPosition(end - 4);
        if (fault == Fault::CorruptTimeline || fault == Fault::BadPresence) {
            p->setDataPosition(fault == Fault::CorruptTimeline ? 28 : 24);
            assert(!p->writeInt32(fault == Fault::CorruptTimeline ? 44 : 0));
            p->setDataPosition(end);
        }
        if (fault == Fault::ChangedId && wrapped && cleared) {
            p->setDataPosition(4);
            assert(!p->writeUint64(state.mId + 1));
            p->setDataPosition(end);
        }
        return 0;
    }
};

void check(const void* point, Fault fault, uint64_t& previous) {
    Tx::fault = fault;
    Tx::allocation = nullptr;
    Tx::destroyed = Tx::writes = Tx::clears = 0;
    fps17::Owner owner;
    uint64_t id = 0;
    const void* expected = fault == Fault::ForeignTable ? &point : point;
    const bool valid = fault == Fault::None || fault == Fault::FailedDestructor;
    assert(fps17::initialize<Tx>(owner, expected, oopr, id) == valid);
    if (valid) {
        assert(owner && !Tx::destroyed && Tx::clears == 1 && Tx::writes == (fps17::qpr2 ? 4 : 2));
        assert(id != previous && id == static_cast<Tx*>(owner.get())->state.mId);
        previous = id;
        owner.reset();
    } else {
        assert(!owner && !id);
        if (fault == Fault::ForeignTable) {
            assert(!Tx::destroyed && !Tx::writes && !Tx::clears);
            delete Tx::allocation; // only this fixture knows the true type
        }
    }
    assert(Tx::destroyed == (fault != Fault::NullFactory));
}
// The actual production profile is cached for the process lifetime. Each
// symbol set is checked by a new child that only fakes property/ELF lookups.
const char* sdk;
const char* full;
const char* flagMode;
char** exports;
const void* table[3];
unsigned flagCalls;
bool flag() {
    ++flagCalls;
    return !std::strcmp(flagMode, "on") ||
           (!std::strcmp(flagMode, "unstable") && flagCalls > 1);
}
} // namespace

extern "C" int __real___system_property_get(const char*, char*);
extern "C" int __wrap___system_property_get(const char* key, char* out) {
    if (sdk && !std::strcmp(key, "ro.build.version.sdk")) return strlcpy(out, sdk, PROP_VALUE_MAX);
    if (full && !std::strcmp(key, "ro.build.version.sdk_full")) return strlcpy(out, full, PROP_VALUE_MAX);
    return __real___system_property_get(key, out);
}
extern "C" void* __wrap_dlopen(const char* name, int mode) {
    assert(!std::strcmp(name, "libgui.so") && mode == (RTLD_NOW | RTLD_NOLOAD));
    assert(!std::strcmp(sdk, "37") && !std::strcmp(full, fps17::qpr2 ? "37.2" : "37.0"));
    return table;
}
extern "C" int __wrap_dlclose(void* handle) {
    assert(handle == table);
    return 0;
}
extern "C" void* __wrap_dlsym(void* handle, const char* name) {
    assert(handle == table);
    for (char** key = exports; *key; ++key) {
        if (std::strcmp(*key, name)) continue;
        if (!std::strcmp(name, "com_android_graphics_libgui_flags_out_of_process_rendering"))
            return reinterpret_cast<void*>(&flag);
        return table;
    }
    return nullptr;
}

int main(int argc, char** argv) {
    const bool failDestruction = argc == 2 && !std::strcmp(argv[1], "--failed-destructor");
    if (argc > 1 && !failDestruction) {
        assert(argc >= 4);
        sdk = argv[1];
        full = argv[2];
        flagMode = argv[3];
        exports = argv + 4;
        if (!PlatformTransaction::supported()) return 4;
        const bool expected = fps17::qpr2 && !std::strcmp(flagMode, "on");
        assert(PlatformTransaction::oopr() == expected);
        assert(PlatformTransaction::wireBytes() == (fps17::qpr2 ? (expected ? 192 : 188) : 172));
        return 0;
    }
    const void* point;
    {
        Tx sample;
        std::memcpy(&point, static_cast<const void*>(&sample), sizeof(point));
    }
    uint64_t previous = 0;
    if (failDestruction) {
        check(point, Fault::FailedDestructor, previous);
        return 1; // the virtual destructor must have terminated this child
    }
    for (bool enabled : {false, true}) {
        oopr = enabled;
        if (!fps17::qpr2 && oopr) {
            fps17::Owner owner;
            assert(!fps17::initialize<Tx>(owner, point, true, previous));
            continue;
        }
        for (Fault fault : {Fault::NullFactory, Fault::ForeignTable, Fault::ShortRead,
                            Fault::MutateInput, Fault::Truncated, Fault::Trailing, Fault::WrongCursor,
                            Fault::CorruptTimeline, Fault::BadPresence, Fault::WrongPid,
                            Fault::ZeroId, Fault::BadClear, Fault::Android16Qpr2}) check(point, fault, previous);
        if (fps17::qpr2) {
            for (Fault fault : {Fault::BadOrigin, Fault::BadMarker, Fault::WrongFlag,
                                Fault::ChangedId, Fault::Ambiguous192}) check(point, fault, previous);
        }
        for (unsigned i = 0; i < 2; ++i) check(point, Fault::None, previous);
        std::printf("PASS 37.%d timeline=%d oopr=%d body=%zu virtual=%zu cycles=2 destroyed=2; "
                    "fresh IDs, framing, cursor, ownership and rejection paths\n",
                    fps17::qpr2 ? 2 : 0, fps17::qpr2 ? 76 : 68, oopr,
                    fps17::bodySize(oopr), fps17::bodySize(oopr) + (fps17::qpr2 ? 4 : 0));
    }
}
