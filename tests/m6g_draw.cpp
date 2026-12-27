// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Exercise the actual C ABI, CPU writer, slot tracking and removal parser.
// Only the platform objects and snapshot transport are local stand-ins.
#include <array>
#include <cassert>
#include <cerrno>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <functional>
#include <memory>
#include <string>
#include <sys/eventfd.h>
#include <unistd.h>
#include <vector>

#ifdef NDEBUG
#error This fixture requires assertions
#endif

enum Failure {
    OK, UNSUPPORTED, INIT, ALLOC, STRIDE, MAP, ID, LOCK, BITS, UNLOCK, CLIENT, CREATE, SHOW,
    OBSERVE, REMOVE, RETRY, MOVE, SUBMIT, SENTINEL, HIDE, TOKEN, DISPLAY, PRIMARY, UNWRITTEN,
    EXISTING, OTHER_COUNT, BAD_CHILD, CHECK_DENIED, COLLISION, TARGET_CHILD, REPLACED
};
static Failure fail;
static int buffers, surfaces, metadata, locks, shows, hides, moves, frames, sentinels;
static int baselinePolls, creationPolls, removalPolls;
static float left, top;
static constexpr uint32_t pad = 0xdecafbad;

static int snapshot(const char* program, std::chrono::steady_clock::time_point deadline,
                    std::string& out) {
    assert(std::string(program) == "/system/bin/dumpsys");
    assert(std::chrono::steady_clock::now() < deadline);
    out = "Home#0\nHome#0BackgroundColorLayer\nlegacyExtra#0\n";
    if (!surfaces && !hides) {
        ++baselinePolls;
        if (fail == EXISTING) out += "legacy#0\n";
        if (fail == OTHER_COUNT) out += "legacy#1\n";
        if (fail == BAD_CHILD) out += "App#3BackgroundColorLayerExtra\n";
        if (fail == CHECK_DENIED) return -EACCES;
    } else if (surfaces) {
        ++creationPolls;
        assert(shows && !hides);
        if (fail == OBSERVE) out += "Permission Denial: SurfaceFlinger\n";
        else if (fail != RETRY || creationPolls > 1) out += "legacy#0\n";
        if (fail == COLLISION) out += "legacy#1\n";
    } else {
        ++removalPolls;
        assert(hides && buffers == 4);
        if (fail == REMOVE) return -EACCES;
        if (fail == RETRY && removalPolls == 1) out += "legacy#0\n";
        if (fail == TARGET_CHILD) out += "legacy#0BackgroundColorLayer\n";
        if (fail == REPLACED) out += "legacy#2\n";
    }
    return 0;
}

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
    std::array<uint32_t, 6> pixels{pad, pad, pad, pad, pad, pad};
    bool locked = false, wrapped = false;
};
static int AHardwareBuffer_allocate(const AHardwareBuffer_Desc* d, AHardwareBuffer** out) {
    if (fail == ALLOC && buffers == 2) return -ENOMEM;
    assert(d->width == 2 && d->height == 2 && d->format == 1 && d->layers == 1 && d->usage == 14);
    *out = new AHardwareBuffer{*d, uint64_t(++buffers)};
    (*out)->desc.stride = fail == STRIDE ? 1 : 3;
    return 0;
}
static void AHardwareBuffer_release(AHardwareBuffer* b) {
    assert(!b->locked && !b->wrapped);
    --buffers;
    delete b;
}
static void AHardwareBuffer_describe(AHardwareBuffer* b, AHardwareBuffer_Desc* desc) {
    *desc = b->desc;
}
#if FPS_LEGACY != 30
static int AHardwareBuffer_getId(AHardwareBuffer* b, uint64_t* id) {
    *id = b->id;
    return fail == ID ? -EIO : 0;
}
#endif
static int AHardwareBuffer_lock(AHardwareBuffer* b, uint64_t usage, int fd,
                                const void* region, void** bits) {
    assert(!b->locked && usage == AHARDWAREBUFFER_USAGE_CPU_WRITE_OFTEN && fd == -1 && !region);
    ++locks;
    if (fail == LOCK) return -EBUSY;
    b->locked = true;
    *bits = fail == BITS ? nullptr : b->pixels.data();
    return 0;
}
static int AHardwareBuffer_unlock(AHardwareBuffer* b, int* fd) {
    assert(b->locked && !fd);
    b->locked = false;
    return fail == UNLOCK ? -EIO : 0;
}

namespace android {
using String8 = std::string;
using PixelFormat = int;
using nsecs_t = int64_t;
struct IBinder {};
struct Rect { int x, y, right, bottom; };
struct ISurfaceComposerClient { enum { eFXSurfaceBufferState = 0x40000 }; };
struct LayerMetadata {
    LayerMetadata() { ++metadata; }
    LayerMetadata(LayerMetadata&&) { ++metadata; }
    ~LayerMetadata() { --metadata; }
};
namespace ui {
enum class Dataspace { V0_SRGB };
struct DisplayState {
    uint32_t layerStack = UINT32_MAX;
    int orientation = 0;
    struct { int width, height; }
#if FPS_LEGACY == 30
        viewport;
#else
        layerStackSpaceRect;
#endif
};
}
struct PhysicalDisplayId {
    uint64_t value;
    bool operator==(const PhysicalDisplayId&) const = default;
};
static std::vector<PhysicalDisplayId> displays{{7}};
static ui::DisplayState display{0, 1, {1600, 720}};
template<class T> struct sp : std::shared_ptr<T> {
    using std::shared_ptr<T>::shared_ptr;
    void clear() { this->reset(); }
    void operator=(T* ptr) { this->reset(ptr); }
};
struct Fence {
    int fd = eventfd(1, EFD_CLOEXEC | EFD_NONBLOCK);
    int get() const { return fd; }
    ~Fence() { close(fd); }
};
struct GraphicBuffer {
    AHardwareBuffer* b;
    ~GraphicBuffer() { b->wrapped = false; }
};
GraphicBuffer* AHardwareBuffer_to_GraphicBuffer(AHardwareBuffer* b) {
    if (fail == MAP && b->id == 3) return nullptr;
    b->wrapped = true;
    return new GraphicBuffer{b};
}
// Local sp uses shared_ptr. Reserve the remaining stats storage here. Only
// production builds with the platform headers validate the actual ABI.
struct FrameEventHistoryStats { uint64_t frameNumber; uint64_t unused[4]{}; };
struct ReleaseCallbackId {
    uint64_t bufferId{}, framenumber{};
    static const ReleaseCallbackId INVALID_ID;
};
const ReleaseCallbackId ReleaseCallbackId::INVALID_ID{};
struct SurfaceControl;
#include "callback.inc"
struct SurfaceControl {
    uint64_t frame{};
#if FPS_LEGACY != 30
    ReleaseCallbackId previous;
    ReleaseBufferCallback release;
#endif
    SurfaceControl() { ++surfaces; }
    ~SurfaceControl() { --surfaces; }
};

struct SurfaceComposerClient {
    static sp<SurfaceComposerClient> getDefault() {
        if (fail == CLIENT) return nullptr;
        return sp<SurfaceComposerClient>(new SurfaceComposerClient);
    }
    static auto getPhysicalDisplayIds() { return displays; }
#if FPS_LEGACY == 32
    static int getPrimaryPhysicalDisplayId(PhysicalDisplayId* out) {
        if (fail != UNWRITTEN) out->value = fail == PRIMARY ? 8 : 7;
        return 0;
    }
#endif
    static sp<IBinder> getPhysicalDisplayToken(PhysicalDisplayId id) {
        assert(id.value == 7);
        if (fail == TOKEN) return nullptr;
        return sp<IBinder>(new IBinder);
    }
    static int getDisplayState(const sp<IBinder>& token, ui::DisplayState* out) {
        assert(token);
        *out = display;
        return fail == DISPLAY ? -EPERM : 0;
    }
#include "create.inc"
    int createSurfaceChecked(const String8& name, uint32_t w, uint32_t h, PixelFormat format,
                             sp<SurfaceControl>* out, uint32_t flags,
#if FPS_LEGACY == 30
                             SurfaceControl* parent,
#else
                             const sp<IBinder>& parent,
#endif
                             LayerMetadata, uint32_t* hint) {
        assert(name == "legacy" && w == 2 && h == 2 && format == 1 && metadata == 2);
        assert(baselinePolls == 1);
        assert(flags == 0x40000 && !parent && !hint);
        if (fail == CREATE) return -EPERM;
        *out = new SurfaceControl;
        return 0;
    }
    struct Transaction {
        sp<SurfaceControl> sc;
        sp<GraphicBuffer> buffer;
        TransactionCompletedCallbackTakesContext complete;
        bool showing{}, hiding{}, positioned{}, cropped{}, srgb{};
#if FPS_LEGACY != 30
        ReleaseCallbackId key;
        ReleaseBufferCallback release;
        uint64_t frame{};
#endif
#include "transaction.inc"
        Transaction& setLayer(const sp<SurfaceControl>& s, int z) {
            assert(s && z == 2000000);
            sc = s;
            return *this;
        }
        void show(const sp<SurfaceControl>& s) { assert(s == sc); showing = true; }
        void hide(const sp<SurfaceControl>& s) { sc = s; hiding = true; }
        void setDataspace(const sp<SurfaceControl>& s, ui::Dataspace d) {
            assert(s == sc && d == ui::Dataspace::V0_SRGB);
            srgb = true;
        }
#if FPS_LEGACY == 30
        void setFrame(const sp<SurfaceControl>& s, Rect r) {
            assert(r.right == r.x + 2 && r.bottom == r.y + 2);
            sc = s; left = r.x; top = r.y; positioned = true;
        }
        void setCrop(const sp<SurfaceControl>& s, Rect r) {
#else
        void setPosition(const sp<SurfaceControl>& s, float x, float y) {
            sc = s; left = x; top = y; positioned = true;
        }
        void setBufferCrop(const sp<SurfaceControl>& s, Rect r) {
#endif
            assert(s == sc && !r.x && !r.y && r.right == 2 && r.bottom == 2);
            cropped = true;
        }
        int apply();
    };
};
#include "factory.inc"
using Tx = SurfaceComposerClient::Transaction;
Tx& Tx::addTransactionCompletedCallback(TransactionCompletedCallbackTakesContext cb, void* ctx) {
    assert(!ctx && !complete && cb);
    complete = std::move(cb);
    return *this;
}
#if FPS_LEGACY == 30
Tx& Tx::setBuffer(const sp<SurfaceControl>& s, const sp<GraphicBuffer>& gb) {
#else
Tx& Tx::setFrameNumber(const sp<SurfaceControl>& s, uint64_t number) {
    assert(s == sc && number);
    frame = number;
    return *this;
}
Tx& Tx::setBuffer(const sp<SurfaceControl>& s, const sp<GraphicBuffer>& gb,
                  const ReleaseCallbackId& id, ReleaseBufferCallback cb) {
    key = id;
    release = std::move(cb);
#endif
    assert(s && gb && !buffer);
    sc = s;
    buffer = gb;
    return *this;
}
int Tx::apply() {
    assert(sc && buffers == 4);
    if (showing) {
        assert(!hiding && !buffer && srgb && cropped && positioned);
        ++shows;
        return fail == SHOW ? -EPERM : 0;
    }
    if (hiding) {
        assert(!buffer && !positioned && (!frames || sentinels == 1));
        ++hides;
        return fail == HIDE ? -EIO : 0;
    }
    if (positioned) {
        assert(!buffer);
        ++moves;
        return fail == MOVE ? -EPERM : 0;
    }
    assert(buffer && complete && !buffer->b->locked);
    const bool final = buffer->b->id == 4;
    if (final) {
        assert(frames && !sentinels);
        ++sentinels;
        assert((buffer->b->pixels == std::array<uint32_t, 6>{0, 0, pad, 0, 0, pad}));
        if (fail == SENTINEL) return -EIO;
    } else {
        ++frames;
    }
    sp<Fence> fence;
    if (sc->frame) fence = new Fence;
#if FPS_LEGACY == 30
    ++sc->frame;
#else
    assert(frame > sc->frame);
    if (final) assert(!release);
    else assert(release && key.bufferId == buffer->b->id && key.framenumber == frame);
    if (sc->release) sc->release(sc->previous, fence, 0, 3);
    sc->frame = frame;
    sc->release = std::move(release);
    sc->previous = key;
#endif
    std::vector<SurfaceControlStats> stats;
#if FPS_LEGACY == 32
    stats.emplace_back(sc, 23, -1, nullptr, fence, 0, FrameEventHistoryStats{sc->frame}, 3);
#else
    stats.emplace_back(sc, 23, -1, nullptr, fence, 0, FrameEventHistoryStats{sc->frame});
#endif
    complete(nullptr, 23, {}, stats);
    // A submission may cross the callback boundary before apply reports an error.
    return !final && fail == SUBMIT ? 1 : 0;
}
} // namespace android

struct PlatformTransaction {
    android::Tx tx;
    static bool supported() { return fail != UNSUPPORTED; }
    bool init() { return fail != INIT; }
    auto* get() { return &tx; }
    void clear_state() { tx = {}; }
};

#include "legacy_draw.cpp"

static const FpsBackend* api;
static constexpr uint32_t pixels[] = {1, 2, 3, 4};

static void reset() {
    assert(!buffers && !surfaces && !metadata);
    shows = hides = moves = frames = sentinels = locks = 0;
    baselinePolls = creationPolls = removalPolls = 0;
    fail = OK;
}
static fpsi_layer* openLayer() {
    auto* l = api->create(2, 2, "legacy", 10, 20);
    assert(l && buffers == 4 && surfaces == 1 && !metadata && locks == 1);
    assert(shows == 1 && creationPolls && left == 10 && top == 20);
    return l;
}
static int present(fpsi_layer* l) { return api->present(l, pixels, 4); }

static void geometry() {
    int w = 0, h = 0, o = 0;
    auto query = [&] { return api->display_size(&w, &h, &o); };
    assert(query() == 0 && w == 1600 && h == 720 && o == 1);
    assert(api->display_size(nullptr, &h, &o) == -EINVAL);
    displays = {};
    assert(query() == -ENOTSUP);
    displays = {{7}, {8}};
    assert(query() == -ENOTSUP);
    displays = {{7}};
#if FPS_LEGACY == 32
    for (Failure f : {PRIMARY, UNWRITTEN}) {
        fail = f;
        assert(query() == -ENOTSUP);
    }
#endif
    for (Failure f : {TOKEN, DISPLAY}) {
        fail = f;
        assert(query() == -EIO);
    }
    fail = OK;
    display = {1, 0, {720, 1600}};
    assert(query() == -ENOTSUP);
    display = {0, 4, {720, 1600}};
    assert(query() == -ENOTSUP);
    display = {0, 0, {720, 0}};
    assert(query() == -ENOTSUP);
    display = {0, 0, {720, 1600}};
    assert(query() == 0 && w == 720 && h == 1600 && !o);
}

static void failures() {
    assert(!api->create(2, 2, "bad\nname", 0, 0));
    assert(!api->create(2, 2, "legacy", NAN, 0));
    for (Failure f : {INIT, ALLOC, STRIDE, MAP, ID, LOCK, BITS, UNLOCK, CLIENT, CREATE, SHOW, OBSERVE}) {
        if (f == ID && FPS_LEGACY == 30) continue;
        fail = f;
        assert(!api->create(2, 2, "legacy", 0, 0));
        assert(creationPolls == (f == OBSERVE));
        reset();
    }
    for (Failure f : {MOVE, SUBMIT, UNLOCK}) {
        auto* l = openLayer();
        assert(present(l) == 0);
        fail = f;
        if (f == MOVE) assert(api->move(l, 3, 5) == -EPERM);
        else assert(present(l) == -EIO);
        fail = OK;
        const int before = locks;
        assert(present(l) == -EIO && locks == before);
        assert(api->destroy_checked(l) == 0);
        assert(frames == 1 + (f == SUBMIT) && sentinels == 1 && hides && removalPolls);
        reset();
    }
    for (Failure f : {REMOVE, SENTINEL, HIDE}) {
        auto* l = openLayer();
        assert(present(l) == 0);
        fail = f;
        assert(api->destroy_checked(l) == (f == REMOVE ? -EACCES : -EIO));
        assert(sentinels && hides && removalPolls);
        reset();
    }
}

static void collisionCounts() {
    using fps13::observation::contains;
    assert(contains("Home#0BackgroundColorLayer\n", "legacy#0") == -EPROTO);
    assert(contains<true>("Home#2BackgroundColorLayer\nlegacy#0\n", "legacy#0") == 1);
    for (const char* list : {"Home#BackgroundColorLayer\n", "Home#1BadSuffix\n",
                             "legacy#0\nlegacy#0\n", "legacy#00\n", "legacy#0#1\n"})
        assert(contains<true>(list, "legacy#0") == -EPROTO);
    for (Failure f : {EXISTING, OTHER_COUNT, BAD_CHILD, CHECK_DENIED, COLLISION}) {
        fail = f;
        assert(!api->create(2, 2, "legacy", 0, 0));
        assert(baselinePolls == 1 && shows == (f == COLLISION));
        reset();
    }
    for (Failure f : {TARGET_CHILD, REPLACED}) {
        auto* l = openLayer();
        fail = f;
        assert(api->destroy_checked(l) == -EPROTO && removalPolls == 1);
        reset();
    }
}

static void draw() {
    auto* l = openLayer();
    api->destroy(l);
    assert(!sentinels && hides && removalPolls);
    reset();

    fail = RETRY;
    l = openLayer();
    assert(creationPolls == 2);
    assert(api->present(l, nullptr, 4) == -EINVAL && api->present(l, pixels, 3) == -EINVAL);
    assert(locks == 1);
    fail = LOCK;
    assert(present(l) == -EBUSY);
    fail = BITS;
    assert(present(l) == -EFAULT);
    assert(!frames && !l->buffers[0].handle->locked);
    fail = OK;
    assert(present(l) == 0);
    assert((l->buffers[0].handle->pixels == std::array<uint32_t, 6>{1, 2, pad, 3, 4, pad}));
    assert(api->move(l, -1, 0) == -EINVAL && api->move(l, INFINITY, 2) == -EINVAL);
    assert(api->move(l, 3.6f, 6.25f) == 0 && moves == 1);
    assert(left == (FPS_LEGACY == 30 ? 4 : 3.6f) && top == (FPS_LEGACY == 30 ? 6 : 6.25f));
    for (int i = 0; i < 5; ++i) assert(present(l) == 0);
    assert(frames == 6 && !sentinels);
    fail = RETRY;
    assert(api->destroy_checked(l) == 0 && removalPolls == 2 && hides == 1 && sentinels == 1);
    reset();
}

int main() {
    fail = UNSUPPORTED;
    assert(!fps_backend_v4());
    fail = OK;
    api = fps_backend_v4();
    assert(api && api->abi == 4 && api->size == sizeof(FpsBackend) && api->version() == 4);
    assert(api->variant == (256u << (FPS_LEGACY - 30)));
    assert(!api->input_open && !api->attach && !api->input_close && !api->detach_input);
    geometry();
    failures();
    collisionCounts();
    draw();
    std::printf("PASS SDK %d: draw ABI, root, display, padded writes, lock retry, retirement, "
                "movement, transparent replacement and observed cleanup\n", FPS_LEGACY);
}
