// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Compile the real draw shim against local surfaces, CPU buffers and eventfd
// fences. The .inc files come from verified SDK 37 sources, not from the host.
#include <algorithm>
#include <array>
#include <cassert>
#include <cerrno>
#include <chrono>
#include <climits>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <memory>
#include <mutex>
#include <optional>
#include <string>
#include <sys/eventfd.h>
#include <thread>
#include <unordered_map>
#include <unistd.h>
#include <vector>

#ifdef NDEBUG
#error This fixture requires assertions
#endif

enum Failure { OK, INIT, CLIENT, CREATE, ALLOC, MAP, LOCK, BITS, UNLOCK, APPLY };
static Failure fail;
static int buffers, surfaces, metadata, created, evictions;
static std::function<void()> onDetach;

namespace android {
using status_t = int;
using nsecs_t = int64_t;
using PixelFormat = int;
using String8 = std::string;
struct IBinder {};
struct Rect { int l,t,r,b; };
namespace gui {
struct LayerMetadata {
    LayerMetadata() { ++metadata; }
    LayerMetadata(const LayerMetadata&) = delete;
    ~LayerMetadata() { --metadata; }
};
}
using gui::LayerMetadata;
namespace ui {
enum class Dataspace { V0_SRGB };
struct DisplayState {
    struct { int id; } layerStack;
    int orientation;
    struct { int width, height; } layerStackSpaceRect;
};
}
static std::vector<int> displays{1};
static ui::DisplayState display{{0}, 0, {720, 1600}};

template<class T> struct sp : std::shared_ptr<T> {
    using std::shared_ptr<T>::shared_ptr;
    void clear() { this->reset(); }
    void operator=(T* value) { this->reset(value); }
};
struct Fence {
    int fd = eventfd(0, EFD_CLOEXEC | EFD_NONBLOCK);
    int get() const { return fd; }
    void signal() { assert(eventfd_write(fd, 1) == 0); }
    void expect(uint64_t n) {
        eventfd_t value;
        if (n) assert(eventfd_read(fd, &value) == 0 && value == n);
        else assert(eventfd_read(fd, &value) == -1 && errno == EAGAIN);
    }
    ~Fence() { if (fd >= 0) close(fd); }
};
struct GraphicBuffer {
    uint64_t id;
    uint64_t getId() const { return id; }
};
struct SurfaceControl {
    SurfaceControl() { ++surfaces; }
    ~SurfaceControl() { --surfaces; }
    uint64_t resolveFrameNumber(std::optional<uint64_t> frame) {
        assert(frame && *frame);
        return *frame;
    }
};
struct ReleaseCallbackId {
    uint64_t bufferId, framenumber;
    bool operator==(const ReleaseCallbackId&) const = default;
};
struct ReleaseBufferCallbackIdHash {
    size_t operator()(const ReleaseCallbackId& id) const { return id.bufferId ^ id.framenumber; }
};
#include "callback.inc"
#define GUARDED_BY(x)
#define REQUIRES(x)
struct TransactionCompletedListener {
    std::mutex mMutex;
#include "listener.inc"
    void setReleaseBufferCallback(const ReleaseCallbackId&, ReleaseBufferCallback);
    void onReleaseBuffer(ReleaseCallbackId, sp<Fence>, uint32_t, bool);
};
using ITransactionCompletedListener = TransactionCompletedListener;
static sp<TransactionCompletedListener> listener(new TransactionCompletedListener);
struct IInterface {
    static int asBinder(const sp<TransactionCompletedListener>& l) { assert(l == listener); return 1; }
};
struct BufferData {
    enum BufferDataChange { frameNumberChanged = 1, fenceChanged = 2 };
    sp<GraphicBuffer> buffer;
    struct { uint64_t id; } cachedBuffer;
    uint64_t frameNumber;
    uint32_t producerId, flags;
    nsecs_t dequeueTime;
    sp<Fence> acquireFence;
    int releaseBufferEndpoint;
    sp<ITransactionCompletedListener> releaseBufferListener;
    ReleaseCallbackId generateReleaseCallbackId() const;
};
struct layer_state_t {
    enum { eBufferChanged = 1 };
    int what{};
    std::shared_ptr<BufferData> bufferData;
};
struct SurfaceControlStats {};
static nsecs_t systemTime() { return 1; }

struct SurfaceComposerClient {
    static sp<SurfaceComposerClient> getDefault() {
        if (fail == CLIENT) return nullptr;
        return sp<SurfaceComposerClient>(new SurfaceComposerClient);
    }
    static auto getPhysicalDisplayIds() { return displays; }
    static sp<IBinder> getPhysicalDisplayToken(int) { return sp<IBinder>(new IBinder); }
    static int getDisplayState(const sp<IBinder>&, ui::DisplayState* out) { *out = display; return 0; }
    void removeBufferFromLocalCache(uint64_t) { ++evictions; }
#include "create.inc"
    int createSurfaceChecked(const String8& name, uint32_t w, uint32_t h, PixelFormat format,
                             sp<SurfaceControl>* out, int32_t flags, const sp<IBinder>& parent,
                             const LayerMetadata&, uint32_t* hint) {
        assert(name == "test" && w == 2 && h == 2 && format == 1);
        assert(flags == 0x40000 && !parent && !hint && metadata == 1);
        ++created;
        if (fail == CREATE) return -EPERM;
        *out = new SurfaceControl;
        return 0;
    }
    struct Transaction {
        layer_state_t layer;
        int mStatus{};
        bool mMayContainBuffer{}, hidden{}, completion{};
        struct { bool mIsAutoTimestamp; nsecs_t mDesiredPresentTime; } mState{};
        sp<TransactionCompletedListener> mTransactionCompletedListener = listener;
        layer_state_t* getLayerState(const sp<SurfaceControl>& sc) { assert(sc); return &layer; }
        void releaseBufferIfOverwriting(const layer_state_t& s) { assert(!s.what); }
        void registerSurfaceControlForCallback(const sp<SurfaceControl>&) {}
        template<class T> void addTransactionCompletedCallback(T, void*) { completion = true; }
        void setReleaseBufferCallback(BufferData*, const ReleaseBufferCallback&);
#include "set_buffer.inc"
        void setLayer(const sp<SurfaceControl>&, int) {}
        void show(const sp<SurfaceControl>&) {}
        void hide(const sp<SurfaceControl>&) { hidden = true; }
        void setPosition(const sp<SurfaceControl>&, float, float) {}
        void setBufferCrop(const sp<SurfaceControl>&, Rect) {}
        void setDataspace(const sp<SurfaceControl>&, ui::Dataspace) {}
        int apply() {
            if (layer.what) {
                auto& data = *layer.bufferData;
                assert(mMayContainBuffer && completion);
                if (data.buffer) {
                    assert(!hidden && data.releaseBufferListener == listener);
                    assert(!data.acquireFence && data.producerId == 0 && data.dequeueTime == -1);
                } else {
                    assert(hidden && !data.releaseBufferListener && onDetach);
                    onDetach();
                }
            } else assert(!hidden);
            return fail == APPLY ? -EIO : 0;
        }
    };
};
constexpr int BAD_INDEX = -1;
#define ALOGE(...)
#define ALOGV(...)
#define ALOGW(...)
#include "libgui.inc"
} // namespace android

struct PlatformTransaction {
    android::SurfaceComposerClient::Transaction tx;
    static bool supported() { return true; }
    bool init() { return fail != INIT; }
    auto* get() { return &tx; }
    void clear_state() { tx = {}; }
};

enum {
    AHARDWAREBUFFER_FORMAT_R8G8B8A8_UNORM = 1,
    AHARDWAREBUFFER_USAGE_CPU_WRITE_OFTEN = 2,
    AHARDWAREBUFFER_USAGE_GPU_SAMPLED_IMAGE = 4,
    AHARDWAREBUFFER_USAGE_COMPOSER_OVERLAY = 8,
};
struct AHardwareBuffer_Desc {
    uint32_t width, height, layers, format, stride;
    uint64_t usage;
};
struct AHardwareBuffer {
    AHardwareBuffer_Desc desc;
    uint64_t id;
    std::array<uint32_t, 6> pixels{};
    bool locked = false;
};
static uint64_t nextBuffer = 100;
static int AHardwareBuffer_allocate(const AHardwareBuffer_Desc* desc, AHardwareBuffer** out) {
    if (fail == ALLOC && buffers == 2) return -ENOMEM;
    assert(desc->width == 2 && desc->height == 2 && desc->layers == 1);
    *out = new AHardwareBuffer{*desc, ++nextBuffer};
    (*out)->desc.stride = 3;
    ++buffers;
    return 0;
}
static void AHardwareBuffer_release(AHardwareBuffer* b) {
    assert(!b->locked);
    --buffers;
    delete b;
}
static void AHardwareBuffer_describe(AHardwareBuffer* b, AHardwareBuffer_Desc* desc) {
    *desc = b->desc;
}
static int AHardwareBuffer_getId(AHardwareBuffer* b, uint64_t* id) {
    *id = b->id;
    return 0;
}
static int AHardwareBuffer_lock(AHardwareBuffer* b, uint64_t usage, int fd,
                                const void* region, void** addr) {
    assert(!b->locked && usage == AHARDWAREBUFFER_USAGE_CPU_WRITE_OFTEN && fd == -1 && !region);
    if (fail == LOCK) return -EBUSY;
    b->locked = true;
    *addr = fail == BITS ? nullptr : b->pixels.data();
    return 0;
}
static int AHardwareBuffer_unlock(AHardwareBuffer* b, int* fd) {
    assert(b->locked && !fd);
    b->locked = false;
    return fail == UNLOCK ? -EIO : 0;
}
namespace android {
GraphicBuffer* AHardwareBuffer_to_GraphicBuffer(AHardwareBuffer* b) {
    if (fail == MAP && buffers == 2) return nullptr;
    return new GraphicBuffer{b->id};
}
}

#include "fps_shim.cpp"

static const FpsBackend* api;
static constexpr uint32_t pixels[] = {1, 2, 3, 4};

static void empty() {
    assert(!buffers && !surfaces && !metadata);
    assert(listener->mReleaseBufferCallbacks.empty());
    onDetach = {};
    fail = OK;
}
static fpsi_layer* openLayer() {
    auto* l = api->create(2, 2, "test", 0, 0);
    assert(l && buffers == 3 && surfaces == 1 && metadata == 0);
    onDetach = [state = l->state] { assert(state->acquire(999) == -EIO); };
    return l;
}
static int present(fpsi_layer* l) { return api->present(l, pixels, 4); }
static ReleaseBufferCallback saved(ReleaseCallbackId key) {
    for (const auto& entry : listener->mReleaseBufferCallbacks)
        if (entry.first == key) return entry.second;
    std::abort();
}
static void displayAndCreation() {
    int w = 0, h = 0, o = 0;
    auto query = [&] { return api->display_size(&w, &h, &o); };
    assert(query() == 0 && w == 720 && h == 1600 && o == 0);
    displays.clear();
    assert(query() < 0);
    displays = {1, 2};
    assert(query() < 0);
    displays = {1};
    display = {{1}, 0, {720, 1600}};
    assert(query() < 0);
    display = {{0}, 4, {720, 1600}};
    assert(query() < 0);
    display = {{0}, 0, {0, 1600}};
    assert(query() < 0);
    display = {{0}, 1, {1600, 720}};
    assert(query() == 0 && w == 1600 && h == 720 && o == 1);
    for (Failure f : {INIT, CLIENT, CREATE, ALLOC, MAP, APPLY}) {
        int before = created;
        fail = f;
        assert(!api->create(2, 2, "test", 0, 0));
        assert(created - before == (f != INIT && f != CLIENT));
        empty();
    }
}
static void failures() {
    auto* l = openLayer();
    for (Failure f : {LOCK, BITS, UNLOCK}) {
        fail = f;
        assert(present(l) < 0 && l->state->drained() == 1);
        assert(listener->mReleaseBufferCallbacks.empty());
    }
    fail = OK;
    assert(present(l) == -EIO);
    assert(api->destroy_checked(l) == 0);
    empty();

    l = openLayer();
    fail = APPLY;
    assert(present(l) < 0 && l->state->drained() == 0);
    ReleaseCallbackId id{l->bufferId[0], 1};
    auto late = saved(id);
    auto state = l->state;
    assert(api->destroy_checked(l) == -EIO);
    assert(state->drained() == 0 && state->acquire(2) == -EIO);
    listener->onReleaseBuffer(id, {}, UINT_MAX, false);
    late(id, {}, {});
    assert(state->drained() == 1);
    empty();
}
static void releases() {
    Fence wake;
    auto* l = openLayer();
    api->set_wake_fd(l, wake.get());
    ReleaseCallbackId a{l->bufferId[0], 1}, b{l->bufferId[1], 2}, c{l->bufferId[2], 3};
    assert(present(l) == 0 && present(l) == 0 && present(l) == 0 && present(l) == 1);
    assert((l->ahbs[0]->pixels == std::array<uint32_t, 6>{1, 2, 0, 3, 4, 0}));
    auto copy = saved(b);
    copy({a.bufferId, 2}, {}, {});
    copy({b.bufferId, 3}, {}, {});
    assert(present(l) == 1);
    wake.expect(0);

    // 37.0 replaces the previous registration, 37.2 dispatches all of them.
    // Even with two copies of the real callback, only one ticket can retire.
    int duplicates = 0;
    listener->setReleaseBufferCallback(b, [&](const ReleaseCallbackId& id, const sp<Fence>&,
                                               std::optional<uint32_t> count) {
        assert(id == b && !count);
        ++duplicates;
    });
    listener->setReleaseBufferCallback(b, copy);
    sp<Fence> delayed(new Fence);
    listener->onReleaseBuffer(b, delayed, UINT_MAX, true);
#ifdef FPS_ANDROID17_QPR2
    assert(duplicates == 1);
#else
    assert(duplicates == 0);
#endif
    assert(evictions == 1 && present(l) == 1);
    copy(b, {}, {});
    assert(present(l) == 1);
    wake.expect(1);
    delayed->signal();
    assert(present(l) == 0);
    ReleaseCallbackId next{b.bufferId, 4};
    copy(b, {}, {});
    copy(next, {}, {});
    assert(present(l) == 1);
    wake.expect(0);
    listener->onReleaseBuffer(c, {}, 1, false);
    listener->onReleaseBuffer(a, {}, 1, false);
    wake.expect(2);

    std::thread signal;
    sp<Fence> finalFence(new Fence);
    auto state = l->state;
    onDetach = [&] {
        assert(state->acquire(99) == -EIO);
        listener->onReleaseBuffer(next, finalFence, 1, false);
        assert(state->drained() == 0);
        signal = std::thread([finalFence] {
            std::this_thread::sleep_for(std::chrono::milliseconds(30));
            finalFence->signal();
        });
    };
    assert(api->destroy_checked(l) == 0);
    assert(state->drained() == 1);
    signal.join();
    wake.expect(0);
    empty();
}
static void timeout() {
    Fence wake;
    auto* l = openLayer();
    api->set_wake_fd(l, wake.get());
    assert(present(l) == 0);
    ReleaseCallbackId key{l->bufferId[0], 1};
    std::weak_ptr<FpsBufferState> state = l->state;
    assert(api->destroy_checked(l) == -ETIMEDOUT);
    onDetach = {};
    assert(!state.expired() && state.lock()->drained() == 0);
    listener->onReleaseBuffer(key, {}, 1, false);
    assert(state.expired());
    wake.expect(0);
    empty();

    l = openLayer();
    assert(present(l) == 0);
    listener->onReleaseBuffer({l->bufferId[0], 1}, sp<Fence>(new Fence{-2}), 1, false);
    assert(api->destroy_checked(l) == -EIO);
    empty();
}
int main() {
    api = fps_backend_v4();
    assert(api && api->abi == 4 && api->size == sizeof(FpsBackend));
    assert(!api->input_open && !api->attach && !api->input_close && !api->detach_input);
#ifdef FPS_ANDROID17_QPR2
    assert(api->variant == FPS_ANDROID17_QPR2_DRAW);
#else
    assert(api->variant == FPS_ANDROID17_DRAW);
#endif
    displayAndCreation();
    failures();
    releases();
    timeout();
    std::printf("PASS %s: draw-only shim, display/creation failures, copied callbacks, "
                "cache drop, duplicate and stale IDs, delayed fences, timeout and late release\n",
                api->variant == FPS_ANDROID17_DRAW ? "37.0" : "37.2");
}
