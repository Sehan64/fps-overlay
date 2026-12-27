// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Local Binder only. Never link this replay to the host's libgui.
#include "legacy_transaction.h"
#include <atomic>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <vector>

#ifdef NDEBUG
#error This fixture requires assertions
#endif

#ifdef FPS_MARKER_PROBE
using Client = android::SurfaceComposerClient;
auto factory = &Client::Transaction::createFromParcel;
auto apply = &Client::Transaction::apply;
#if FPS_LEGACY >= 31
auto frame = &Client::Transaction::setFrameNumber;
#endif
#if FPS_LEGACY == 32
auto primary = &Client::getPrimaryPhysicalDisplayId;
#endif
#else

#ifdef SAFE_PARCEL
#undef SAFE_PARCEL
#endif
#define SAFE_PARCEL(fn, ...) do { if (auto rc = fn(__VA_ARGS__)) return rc; } while (false)
#if FPS_LEGACY >= 31
namespace android {
// The pinned timeline header duplicates the AIDL default for vendor use.
struct IInputConstants { static constexpr int32_t INVALID_INPUT_EVENT_ID = FrameTimelineInfo{}.inputEventId; };
static_assert(IInputConstants::INVALID_INPUT_EVENT_ID == 0);
#include "timeline.inc"
} // namespace android
#endif

namespace {
using android::BAD_VALUE;
using android::IBinder;
using android::interface_cast;
using android::NO_ERROR;
using android::Parcel;
using android::Parcelable;
using android::sp;
using android::status_t;
#if FPS_LEGACY >= 31
using android::FrameTimelineInfo;
#endif

// Keep the source loops intact. A nonempty collection must never reach
// these stand-ins, which have no implementation for nonempty payloads.
struct Unexpected : Parcelable {
    status_t writeToParcel(Parcel*) const override { std::abort(); }
    status_t readFromParcel(const Parcel*) override { std::abort(); }
    status_t write(Parcel&) const { std::abort(); }
    status_t read(const Parcel&) { std::abort(); }
};
using ComposerState = Unexpected;
using DisplayState = Unexpected;
using CallbackId = std::conditional_t<FPS_LEGACY == 30, int64_t, Unexpected>;
template<class T> struct SortedVector : std::vector<T> {
    void setCapacity(size_t n) { assert(n == 0); }
    void add(const T&) { std::abort(); }
    void insert(const T&) { std::abort(); }
};
struct SurfaceControl : android::RefBase {
    static sp<SurfaceControl> readFromParcel(const Parcel*) { std::abort(); }
    static status_t readFromParcel(const Parcel&, sp<SurfaceControl>*) { std::abort(); }
    status_t writeToParcel(const Parcel*) const { std::abort(); }
    status_t writeToParcel(const Parcel&) const { std::abort(); }
};
struct ITransactionCompletedListener : android::RefBase {
    static sp<ITransactionCompletedListener> asInterface(const sp<IBinder>&) { std::abort(); }
    static sp<IBinder> asBinder(const sp<ITransactionCompletedListener>&) { std::abort(); }
};
struct IBinderHash {
    template<class T> size_t operator()(const sp<T>&) const { std::abort(); }
};
using TCLHash = IBinderHash;
struct CallbackInfo {
    SortedVector<CallbackId> callbackIds;
    SortedVector<sp<SurfaceControl>> surfaceControls;
};
struct InputWindowCommands {
    bool syncInputWindows = false;
#if FPS_LEGACY == 30
    void read(const Parcel&);
    void write(Parcel&) const;
#else
    std::vector<Unexpected> focusRequests;
    status_t read(const Parcel&);
    status_t write(Parcel&) const;
#endif
    void clear();
};
#include "commands.inc"

#if FPS_LEGACY == 31
// The SDK 31 platform can be built both ways. Compile the real alternate
// codec here to check the exact read boundary in addition to the writer.
namespace no_input {
struct InputWindowCommands {
    bool syncInputWindows = false;
    status_t read(const Parcel&);
    status_t write(Parcel&) const;
    void clear();
};
#define NO_INPUT
#include "commands.inc"
#undef NO_INPUT
} // namespace no_input
#endif

struct SurfaceComposerClient {
    struct Transaction : Parcelable {
#include "fields.inc"
#if FPS_LEGACY >= 31
        static std::atomic<uint32_t> idCounter;
        int64_t generateId();
        Transaction();
#endif
        void cacheBuffers() { assert(!mContainsBuffer && mComposerStates.empty()); }
        static std::unique_ptr<Transaction> createFromParcel(const Parcel*);
        status_t readFromParcel(const Parcel*) override;
        status_t writeToParcel(Parcel*) const override;
        void clear();
    };
};
#include "methods.inc"
#undef SAFE_PARCEL

enum class Fault {
    None, Null, Foreign, FailedDestructor, ShortRead, MutateInput, WriteError, Truncated,
    Trailing, WrongCursor, WrongBytes, BadClear, NoInput, LongTimeline,
};

struct Tx : Parcelable {
    using State = SurfaceComposerClient::Transaction;
    static inline Fault fault;
    static inline unsigned created, destroyed, writes, clears;
    std::unique_ptr<State> state;

    ~Tx() override {
        if (fault == Fault::FailedDestructor || fault == Fault::Foreign) _exit(71);
        ++destroyed;
    }
    static std::unique_ptr<Tx> createFromParcel(const Parcel* p) {
        if (fault == Fault::Null) return nullptr;
        assert(!p->dataPosition() && p->dataSize() == (FPS_LEGACY == 30 ? 52 : 96));
        auto tx = std::make_unique<Tx>();
        ++created;
#if FPS_LEGACY >= 31
        const auto next = State::idCounter.load();
#endif
        tx->state = State::createFromParcel(p);
        assert(tx->state && p->dataPosition() == p->dataSize());
        const auto& state = *tx->state;
        assert(!state.mInputWindowCommands.syncInputWindows);
#if FPS_LEGACY == 30
        assert(state.mDesiredPresentTime == -1 && !state.mEarlyWakeup);
#else
        assert(next && state.mId == ((uint64_t{static_cast<uint32_t>(getpid())} << 32) | next));
        assert(State::idCounter.load() == next + 1);
        assert(!state.mDesiredPresentTime && state.mIsAutoTimestamp && !state.mApplyToken);
        assert(state.mFrameTimelineInfo.vsyncId == -1 && !state.mFrameTimelineInfo.inputEventId);
        assert(state.mInputWindowCommands.focusRequests.empty());
#endif
        if (fault == Fault::ShortRead || fault == Fault::MutateInput) {
            p->setDataPosition(p->dataSize() - 4);
            if (fault == Fault::MutateInput) assert(!const_cast<Parcel*>(p)->writeBool(true));
        }
        return tx;
    }
    void clear() {
        ++clears;
#if FPS_LEGACY >= 31
        const uint64_t id = state->mId;
#endif
        state->clear();
#if FPS_LEGACY >= 31
        assert(state->mId == id);
#endif
        if (fault == Fault::BadClear) state->mAnimation = true;
    }
    status_t readFromParcel(const Parcel*) override { std::abort(); }
    status_t writeToParcel(Parcel* p) const override {
        if (fault == Fault::Foreign) _exit(72);
        ++writes;
        assert(p->dataSize() == 0 && p->dataPosition() == 0);
        if (fault == Fault::WriteError) return BAD_VALUE;
        if (fault == Fault::Truncated) {
            assert(!p->writeUint32(0));
            p->setDataPosition(PlatformTransaction::wireBytes());
            return NO_ERROR;
        }
        assert(!state->writeToParcel(p));
        const auto end = p->dataPosition();
        if (fault == Fault::WrongCursor) p->setDataPosition(end - 4);
        if (fault == Fault::Trailing) assert(!p->writeInt32(0));
        if (fault == Fault::WrongBytes) {
            p->setDataPosition(FPS_LEGACY == 30 ? 28 : 36);
            assert(!p->writeInt64(0));
            p->setDataPosition(end);
        }
#if FPS_LEGACY == 31
        if (fault == Fault::NoInput) {
            no_input::InputWindowCommands commands;
            p->setDataPosition(88);
            assert(!commands.read(*p) && p->dataPosition() == 92 && p->dataSize() == 96);
            commands.clear();
            assert(!p->setDataSize(88));
            p->setDataPosition(88);
            assert(!commands.write(*p) && p->dataPosition() == 92 && p->dataSize() == 92);
        }
#endif
#if FPS_LEGACY >= 31
        if (fault == Fault::LongTimeline) {
            // SDK 33 appends startTimeNanos immediately after inputEventId.
            std::array<uint8_t, 48> suffix;
            std::memcpy(suffix.data(), p->data() + 48, suffix.size());
            p->setDataPosition(48);
            assert(!p->writeInt64(0) && !p->write(suffix.data(), suffix.size()));
        }
#endif
        return NO_ERROR;
    }
};

void check(const void* point, Fault fault) {
    Tx::fault = fault;
    Tx::created = Tx::destroyed = Tx::writes = Tx::clears = 0;
    fps_legacy::Owner owner;
    assert(!fps_legacy::initialize<Tx>(owner, nullptr) && !Tx::created);
    auto* expected = fault == Fault::Foreign ? &point : point;
    const bool valid = fault == Fault::None || fault == Fault::FailedDestructor;
    assert(fps_legacy::initialize<Tx>(owner, expected) == valid);
    if (valid) {
        assert(owner && Tx::created == 1 && !Tx::destroyed && Tx::writes == 2 && Tx::clears == 1);
        assert(!fps_legacy::initialize<Tx>(owner, point) && Tx::created == 1);
        owner.reset();
    } else {
        assert(!owner && Tx::clears == (fault == Fault::BadClear));
    }
    assert(Tx::created == (fault != Fault::Null) && Tx::destroyed == Tx::created);
}

const char* sdk;
const char* full;
char** symbols;
const void* table[3];
} // namespace

// Each profile gets a new process because the production lookup is cached.
extern "C" int __real___system_property_get(const char*, char*);
extern "C" int __wrap___system_property_get(const char* key, char* out) {
    if (sdk && !std::strcmp(key, "ro.build.version.sdk")) return strlcpy(out, sdk, PROP_VALUE_MAX);
    if (full && !std::strcmp(key, "ro.build.version.sdk_full")) return strlcpy(out, full, PROP_VALUE_MAX);
    return __real___system_property_get(key, out);
}
extern "C" void* __wrap_dlopen(const char* name, int mode) {
    assert(!std::strcmp(name, "libgui.so") && mode == (RTLD_NOW | RTLD_NOLOAD));
    assert(sdk && std::strlen(sdk) == 2 && std::atoi(sdk) == FPS_LEGACY);
    assert(!*full || (!std::strncmp(full, sdk, 2) && !std::strcmp(full + 2, ".0")));
    return table;
}
extern "C" void* __wrap_dlsym(void* handle, const char* name) {
    assert(handle == table);
    for (char** key = symbols; *key; ++key) {
        if (!std::strcmp(*key, name)) return table;
    }
    return nullptr;
}
extern "C" int __wrap_dlclose(void* handle) {
    assert(handle == table);
    return 0;
}

int main(int argc, char** argv) {
    if (argc >= 3) {
        sdk = argv[1];
        full = argv[2];
        symbols = argv + 3;
        return PlatformTransaction::supported() ? 0 : 4;
    }
    const void* point;
    {
        Tx sample;
        std::memcpy(&point, static_cast<const void*>(&sample), sizeof(point));
    }
    if (argc == 2) {
        if (!std::strcmp(argv[1], "--failed-destructor")) check(point, Fault::FailedDestructor);
        if (!std::strcmp(argv[1], "--foreign-table")) check(point, Fault::Foreign);
        return 1; // Both cases must terminate in the initializer or destructor.
    }
    Parcel occupied;
    assert(!occupied.writeUint32(1) && !fps_legacy::writeEmpty(occupied));
    for (auto fault : {Fault::Null, Fault::ShortRead, Fault::MutateInput, Fault::WriteError,
                       Fault::Truncated, Fault::Trailing, Fault::WrongCursor,
                       Fault::WrongBytes, Fault::BadClear}) check(point, fault);
#if FPS_LEGACY == 31
    check(point, Fault::NoInput);
#endif
#if FPS_LEGACY >= 31
    check(point, Fault::LongTimeline);
#endif
    for (int i = 0; i < 2; ++i) check(point, Fault::None);
    std::printf("PASS SDK %d pinned methods, %zu-byte round trip, two virtual deletions and rejection paths\n",
                FPS_LEGACY, PlatformTransaction::wireBytes());
}
#endif
