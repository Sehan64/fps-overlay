// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// The generated .inc files come from the verified M6a native sources. Feed
// their real callback paths with local surfaces, buffers and eventfd fences.
#include <array>
#include <cassert>
#include <cerrno>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <memory>
#include <mutex>
#include <string>
#include <sys/eventfd.h>
#include <thread>
#include <unordered_map>
#include <unistd.h>
#include <vector>

#ifdef NDEBUG
#error This fixture requires assertions
#endif

namespace android {
using status_t = int;
using nsecs_t = int64_t;
enum { OK = 0, BAD_INDEX = -1, BAD_VALUE = -2 };
template<class T> using sp = std::shared_ptr<T>;
#define ALOGE(...) ((void)0)
#define ALOGW(...) ((void)0)
struct SurfaceControl { void setTransformHint(uint32_t) {} };
struct GraphicBuffer {
    uint64_t id;
    uint64_t getId() const { return id; }
};
struct Fence {
    static const sp<Fence> NO_FENCE;
    int fd = eventfd(0, EFD_NONBLOCK | EFD_CLOEXEC);
    int get() const { return fd; }
    bool isValid() const { return fd >= 0; }
    void signal() { assert(eventfd_write(fd, 1) == 0); }
    void expect(uint64_t n) {
        eventfd_t v;
        if (n) assert(eventfd_read(fd, &v) == 0 && v == n);
        else assert(eventfd_read(fd, &v) == -1 && errno == EAGAIN);
    }
    ~Fence() { if (isValid()) close(fd); }
    // The shim accepts one physical display. Merging multiple releases in
    // BufferStateLayer::addReleaseFence is outside this replay.
    enum class Status { Invalid, Unsignaled };
    Status getStatus() const { std::abort(); }
    static sp<Fence> merge(const char*, sp<Fence>, sp<Fence>) { std::abort(); }
};
const sp<Fence> Fence::NO_FENCE(new Fence{-1});
static sp<Fence> signaled() {
    auto f = std::make_shared<Fence>();
    f->signal();
    return f;
}
struct FrameEventHistoryStats { uint64_t frameNumber; };
struct ReleaseCallbackId {
    uint64_t bufferId{}, framenumber{};
    bool operator==(const ReleaseCallbackId&) const = default;
    static const ReleaseCallbackId INVALID_ID;
};
const ReleaseCallbackId ReleaseCallbackId::INVALID_ID{};
struct Hash {
    size_t operator()(const ReleaseCallbackId& id) const { return id.bufferId; }
};
#include "callback.inc"

struct SurfaceStats {
    int surfaceControl = 0;
    nsecs_t acquireTime = -1;
    sp<Fence> previousReleaseFence;
    uint32_t transformHint = 0, currentMaxAcquiredBufferCount = 3;
    FrameEventHistoryStats eventStats;
    ReleaseCallbackId previousReleaseCallbackId;
};
struct TransactionStats {
    nsecs_t latchTime;
    sp<Fence> presentFence = signaled();
    std::vector<SurfaceStats> surfaceStats;
};
struct TransactionCompletedListener {
    static sp<TransactionCompletedListener> getInstance() {
        static auto listener = std::make_shared<TransactionCompletedListener>();
        return listener;
    }
    static auto getIInstance() { return getInstance(); }
#if FPS_LEGACY != 30
    std::mutex mMutex;
    std::unordered_map<ReleaseCallbackId, ReleaseBufferCallback, Hash> mReleaseBufferCallbacks;
    void setReleaseBufferCallback(const ReleaseCallbackId&, ReleaseBufferCallback);
    void removeReleaseBufferCallback(const ReleaseCallbackId&);
    void onReleaseBuffer(ReleaseCallbackId, sp<Fence>, uint32_t, uint32_t);
    ReleaseBufferCallback popReleaseBufferCallbackLocked(const ReleaseCallbackId&);
#endif
    void dispatch(const sp<SurfaceControl>& sc, const TransactionCompletedCallback& callbackFunction,
                  const TransactionStats& transactionStats) {
        struct Translation { std::array<sp<SurfaceControl>, 1> surfaceControls; } callbacksMap[1];
        int callbackId = 0;
        callbacksMap[0].surfaceControls[0] = sc;
#include "dispatch.inc"
    }
};
using ITransactionCompletedListener = TransactionCompletedListener;
static const auto listener = TransactionCompletedListener::getInstance();
struct IInterface {
    static int asBinder(const sp<TransactionCompletedListener>& l) { assert(l == listener); return 9; }
};
struct layer_state_t {
    enum { eBufferChanged = 1, eReleaseBufferListenerChanged = 2, eFrameNumberChanged = 4 };
    uint64_t what{}, frameNumber{};
    int releaseBufferEndpoint{};
    sp<GraphicBuffer> buffer;
    ReleaseCallbackId releaseCallbackId;
    sp<TransactionCompletedListener> releaseBufferListener;
};
#if FPS_LEGACY != 30
static nsecs_t systemTime() { return 1; }
#endif
struct SurfaceComposerClient {
    struct Transaction {
        layer_state_t layer;
        int mStatus{};
        bool mContainsBuffer{}, mIsAutoTimestamp = true;
        nsecs_t mDesiredPresentTime{};
        sp<SurfaceControl> surface;
        TransactionCompletedCallback complete;
        std::function<int()> onApply;
        layer_state_t* getLayerState(const sp<SurfaceControl>& sc) {
            assert(sc && (!surface || surface == sc));
            return &layer;
        }
        void registerSurfaceControlForCallback(const sp<SurfaceControl>& sc) { surface = sc; }
#include "transaction.inc"
#if FPS_LEGACY != 30
        void removeReleaseBufferCallback(layer_state_t*);
        void setReleaseBufferCallback(layer_state_t*, const ReleaseCallbackId&, ReleaseBufferCallback);
#endif
        int apply() {
            assert(!mStatus && surface && complete && mContainsBuffer && layer.buffer);
            assert(layer.what & layer_state_t::eBufferChanged);
#if FPS_LEGACY != 30
            assert((layer.what & layer_state_t::eFrameNumberChanged) && layer.frameNumber);
#endif
#if FPS_LEGACY == 32
            assert(layer.releaseBufferEndpoint == IInterface::asBinder(listener));
#else
            assert(!layer.releaseBufferEndpoint);
#endif
            return onApply ? onApply() : 0;
        }
    };
};
using Tx = SurfaceComposerClient::Transaction;
Tx& Tx::addTransactionCompletedCallback(TransactionCompletedCallbackTakesContext callback, void* ctx) {
    assert(!complete && callback);
    complete = std::bind(callback, ctx, std::placeholders::_1, std::placeholders::_2,
                         std::placeholders::_3);
    return *this;
}
#include "libgui.inc"

struct CallbackHandle {
    uint64_t frameNumber;
    bool releasePreviousBuffer;
    int listener = 9;
    nsecs_t latchTime = -1;
    sp<Fence> previousReleaseFence;
    ReleaseCallbackId previousReleaseCallbackId;

    void deliver(const Tx& tx) const {
        SurfaceStats stat{};
        stat.eventStats.frameNumber = frameNumber;
        stat.previousReleaseFence = previousReleaseFence;
        stat.previousReleaseCallbackId = previousReleaseCallbackId;
        android::listener->dispatch(tx.surface, tx.complete, {latchTime, signaled(), {stat}});
    }
};
struct BufferStateLayer {
    struct {
        std::vector<sp<CallbackHandle>> callbackHandles;
        int releaseBufferEndpoint{};
        uint64_t frameNumber{};
    } mDrawingState;
    ReleaseCallbackId mPreviousReleaseCallbackId;
    sp<Fence> mPreviousReleaseFence;
    uint64_t mPreviousFrameNumber{}, mPreviousReleasedFrameNumber{};
    const std::string mName = "fixture";
    void onLayerDisplayed(const sp<Fence>&);
    status_t addReleaseFence(const sp<CallbackHandle>&, const sp<Fence>&);

    // Model one refresh cycle with zero or one skipped predecessor.
    BufferStateLayer(const Tx* previous, const Tx& current, const sp<Fence>& fence,
                     const Tx* skipped = nullptr, int endpoint = 9) {
        if (previous) mPreviousReleaseCallbackId = previous->layer.releaseCallbackId;
        mDrawingState.frameNumber = current.layer.frameNumber;
        mDrawingState.releaseBufferEndpoint = current.layer.releaseBufferEndpoint;
        auto& handles = mDrawingState.callbackHandles;
        if (skipped) handles.push_back(std::make_shared<CallbackHandle>(
                skipped->layer.frameNumber, previous != nullptr, endpoint));
        handles.push_back(std::make_shared<CallbackHandle>(
                current.layer.frameNumber, previous || skipped, endpoint));
        nsecs_t latchTime = 123;
#include "latch.inc"
        if (fence) onLayerDisplayed(fence);
#if FPS_LEGACY != 30
#include "previous.inc"
#endif
    }
    const CallbackHandle& first() const { return *mDrawingState.callbackHandles.front(); }
    const CallbackHandle& last() const { return *mDrawingState.callbackHandles.back(); }
};
#include "display.inc"
} // namespace android

#include "legacy_release.h"
using namespace android;

struct Trial {
    static sp<GraphicBuffer> buffer(uint64_t id) { return std::make_shared<GraphicBuffer>(id); }
    sp<LegacyRelease> state = std::make_shared<LegacyRelease>();
    sp<SurfaceControl> sc = std::make_shared<SurfaceControl>();
    std::array<sp<GraphicBuffer>, 3> pool{buffer(101), buffer(102), buffer(103)};
    sp<GraphicBuffer> sentinel = buffer(104);
    uint64_t frame{};

    int reserve(uint64_t ticket) { return LegacyRelease::Reservation(*state, ticket).index; }
    Tx submit(uint64_t ticket, int expectedIndex) {
        LegacyRelease::Reservation r(*state, ticket);
        assert(r.index == expectedIndex);
        Tx tx;
        const auto& b = pool[r.index];
        assert(state->submit(tx, sc, b, b->id, r) == 0 && tx.apply() == 0);
        assert(tx.layer.buffer == b && tx.surface == sc);
#if FPS_LEGACY == 30
        tx.layer.frameNumber = ++frame; // BufferStateLayer::setBuffer
#else
        frame = ticket;
        assert((tx.layer.releaseCallbackId == ReleaseCallbackId{b->id, ticket}));
        assert(tx.layer.releaseBufferListener == listener && tx.layer.frameNumber == ticket);
#endif
        return tx;
    }
    int drain(const std::function<int(const Tx&)>& receive) {
        Tx tx;
        tx.onApply = [&] {
            assert(reserve(frame + 2) == -EIO);
            assert(tx.layer.buffer == sentinel && !tx.layer.releaseBufferListener);
#if FPS_LEGACY == 30
            tx.layer.frameNumber = frame + 1;
#else
            assert(tx.layer.frameNumber == frame + 1);
#endif
            return receive(tx);
        };
        state->retire();
        return state->drain(tx, sc, sentinel);
    }
};

static void reservations() {
    Trial t;
    assert(t.reserve(0) == -EOVERFLOW && t.reserve(UINT64_MAX) == -EOVERFLOW);
    assert(t.reserve(1) == 0); // CPU lock failed before handoff
    {
        LegacyRelease::Reservation r(*t.state, 2);
        Tx tx;
        assert(t.state->submit(tx, t.sc, {}, 0, r) == -EINVAL);
        assert(!tx.complete);
    }
    {
        LegacyRelease::Reservation r(*t.state, 3);
        assert(r.index == 0);
        r.unlockFailed();
    }
    assert(t.reserve(4) == -EIO && t.drain({}) == 0);
}

static void first(const Tx& tx) {
    BufferStateLayer(nullptr, tx, {}).last().deliver(tx);
}

static void finish(Trial& t, const Tx& last) {
    auto fence = std::make_shared<Fence>();
    std::thread signal;
    assert(t.drain([&](const Tx& final) {
        BufferStateLayer(&last, final, fence).last().deliver(final);
        signal = std::thread([fence] {
            std::this_thread::sleep_for(std::chrono::milliseconds(15));
            fence->signal();
        });
        return 0;
    }) == 0);
    fence->expect(1); // drain could not finish before the signal
    signal.join();
    assert(t.reserve(99) == -EIO);
    assert(t.drain({}) == -EALREADY);
}

#if FPS_LEGACY == 30
static void replacement() {
    Fence wake;
    Trial t;
    t.state->setWake(wake.get());
    assert(t.reserve(1) == 0);
    auto a = t.submit(2, 0);
    assert(t.reserve(3) == -EAGAIN);
    first(a);
    wake.expect(1);
    assert(t.reserve(2) == -EOVERFLOW);
    auto b = t.submit(3, 1);
    assert(t.reserve(4) == -EAGAIN);
    auto fenceA = std::make_shared<Fence>();
    BufferStateLayer replaceA(&a, b, fenceA);
    replaceA.last().deliver(b);
    wake.expect(1);
    auto c = t.submit(4, 2);
    auto fenceB = std::make_shared<Fence>();
    BufferStateLayer(&b, c, fenceB).last().deliver(c);
    assert(t.reserve(5) == -EAGAIN);
    fenceA->signal();
    auto d = t.submit(5, 0);
    replaceA.last().deliver(b); // stale completion after A's slot was reused
    assert(t.reserve(6) == -EAGAIN);
    BufferStateLayer(&c, d, signaled()).last().deliver(d);
    wake.expect(2);
    assert(t.reserve(6) == 2); // only C is available
    fenceB->signal();
    finish(t, d);
    wake.expect(0);
}

static void skipped() {
    Trial t;
    auto a = t.submit(1, 0);
    first(a);
    auto b = t.submit(2, 1);
    // Inject a coalesced third frame the serialized client could never send.
    Tx c;
    c.layer.frameNumber = 3;
    BufferStateLayer group(&a, c, signaled(), &b);
    assert(group.first().frameNumber == 3 && group.last().frameNumber == 3);
    assert(group.first().previousReleaseFence && !group.last().previousReleaseFence);
    group.first().deliver(b);
    assert(t.reserve(4) == -EIO && t.drain({}) == -EIO);
}
#else
static void replacement() {
    Fence wake;
    Trial t;
    t.state->setWake(wake.get());
    auto a = t.submit(1, 0);
    first(a);
    assert(t.reserve(1) == -EOVERFLOW);
    auto b = t.submit(3, 1); // ticket 2 consumed by a failed CPU lock
    auto c = t.submit(4, 2);
    auto key = b.layer.releaseCallbackId;
    auto saved = listener->mReleaseBufferCallbacks.at(key);
    auto latched = listener->mReleaseBufferCallbacks.at(a.layer.releaseCallbackId);
    latched({key.bufferId, 1}, signaled(), 0, 0);
    latched({a.layer.buffer->getId(), 3}, signaled(), 0, 0);
    assert(t.reserve(5) == -EAGAIN);

    auto fenceA = std::make_shared<Fence>();
    BufferStateLayer other(&a, c, fenceA, &b, 17);
    assert(bool(other.first().previousReleaseFence) == (FPS_LEGACY == 31));
    assert((other.first().previousReleaseCallbackId == a.layer.releaseCallbackId) == (FPS_LEGACY == 31));
    BufferStateLayer group(&a, c, fenceA, &b);
    assert(group.first().latchTime == -1 && group.last().latchTime >= 0);
    assert(group.first().previousReleaseFence == fenceA && !group.last().previousReleaseFence);
    assert(group.first().previousReleaseCallbackId == a.layer.releaseCallbackId);
    // The skipped B is released directly. B's completion carries A's fence.
    callReleaseBufferCallback(b.layer.releaseBufferListener, b.layer.buffer,
                              b.layer.frameNumber, {}, 0, 3);
    assert(t.reserve(5) == -EAGAIN);
    wake.expect(0);
    group.first().deliver(b);
    group.last().deliver(c);
    wake.expect(2);
    auto d = t.submit(5, 1);
    saved(key, signaled(), 0, 0);
    saved(d.layer.releaseCallbackId, signaled(), 0, 0);
    group.first().deliver(b);
    assert(t.reserve(6) == -EAGAIN);
    wake.expect(0);
    fenceA->signal();
    assert(t.reserve(6) == 0);
    BufferStateLayer(&c, d, signaled()).last().deliver(d);
    wake.expect(1);
    finish(t, d);
    wake.expect(0);
    assert(listener->mReleaseBufferCallbacks.empty());
}

static void skipped() {
    Trial t;
    auto a = t.submit(1, 0);
    auto b = t.submit(2, 1);
    BufferStateLayer group(nullptr, b, {}, &a);
    group.first().deliver(a);
    group.last().deliver(b);
    auto delayed = std::make_shared<Fence>();
    callReleaseBufferCallback(listener, a.layer.buffer, 1, delayed, 0, 3);
    assert(t.reserve(3) == 2);
    delayed->signal();
    assert(t.reserve(3) == 0);
    finish(t, b);
    assert(listener->mReleaseBufferCallbacks.empty());
}
#endif

static void invalidProof() {
    enum Fault { Missing, NoFence, Dropped, WrongSurface, Empty, Duplicate, Apply };
    for (auto fault : {Missing, NoFence, Dropped, WrongSurface, Empty, Duplicate, Apply}) {
        Trial t;
        auto a = t.submit(1, 0);
        first(a);
        assert(t.drain([&](const Tx& tx) {
            if (fault == Apply) return -EPERM;
            if (fault == Empty) {
                tx.complete(123, signaled(), {});
                return 0;
            }
            BufferStateLayer group(&a, tx, fault == Missing ? nullptr :
                                   fault == NoFence ? Fence::NO_FENCE : signaled());
            auto handle = group.last();
            if (fault == Dropped) handle.latchTime = -1;
            auto wrong = tx;
            if (fault == WrongSurface) wrong.surface = std::make_shared<SurfaceControl>();
            if (fault == Duplicate) {
                wrong.complete = [&](nsecs_t latch, const sp<Fence>& present,
                                     const std::vector<SurfaceControlStats>& stats) {
                    tx.complete(latch, present, {stats.front(), stats.front()});
                };
            }
            handle.deliver(wrong);
            return 0;
        }) == (fault == Apply ? -EPERM : -EIO));
#if FPS_LEGACY != 30
        listener->removeReleaseBufferCallback(a.layer.releaseCallbackId);
#endif
    }
}

static void stalledFence() {
    Trial t;
    auto a = t.submit(1, 0);
    first(a);
    auto fence = std::make_shared<Fence>();
    assert(t.drain([&](const Tx& tx) {
        BufferStateLayer(&a, tx, fence).last().deliver(tx);
        return 0;
    }) == -ETIMEDOUT);
    fence->signal();
    assert(t.reserve(2) == -EIO && t.drain({}) == -EALREADY);
}

static void late() {
    Fence wake;
    std::weak_ptr<LegacyRelease> retained;
    std::function<void()> afterDestroy;
    {
        Trial t;
        retained = t.state;
        t.state->setWake(wake.get());
        auto a = t.submit(1, 0);
        first(a);
        wake.expect(FPS_LEGACY == 30 ? 1 : 0);
        assert(t.drain([&](const Tx& tx) {
            afterDestroy = [a, tx] {
                BufferStateLayer(&a, tx, signaled()).last().deliver(tx);
            };
            return 0;
        }) == -ETIMEDOUT);
        assert(t.reserve(2) == -EIO);
    }
    assert(!retained.expired());
    afterDestroy();
    afterDestroy = {};
    assert(retained.expired());
    wake.expect(0);
}

int main() {
    reservations();
    replacement();
    skipped();
    invalidProof();
    stalledFence();
    late();
    std::printf("PASS SDK %d: pinned release and completion routing, skipped and stale frames, "
                "delayed fences, single-use replacement, invalid proof, timeout and late delivery\n",
                FPS_LEGACY);
}
