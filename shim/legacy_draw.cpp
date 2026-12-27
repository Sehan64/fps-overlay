// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// M6g: isolated Android 11 / 12 / 12L graphics. One producer per layer.
#include "fps_backend.h"
#include <android/hardware_buffer.h>
#include <gui/ISurfaceComposerClient.h>
#include <gui/SurfaceComposerClient.h>
#include <ui/DisplayState.h>
#include <ui/GraphicBuffer.h>
#include <array>
#include <cmath>
#include <cstring>
#include <climits>
#include <memory>
#include "android13_observer.h"
#include "legacy_transaction.h"
#include "legacy_release.h"

namespace android {
GraphicBuffer* AHardwareBuffer_to_GraphicBuffer(AHardwareBuffer*);
}
using namespace android;

static_assert(sizeof(std::string) == 24 && sizeof(std::vector<int>) == 24);
static_assert(sizeof(TransactionCompletedCallbackTakesContext) == 48);
static_assert(sizeof(SurfaceControlStats) == (FPS_LEGACY == 32 ? 120 : 112));
static_assert(ISurfaceComposerClient::eFXSurfaceBufferState == 0x40000);

extern "C" int fpsi_version() { return FPS_BACKEND_ABI; }

extern "C" int fpsi_display_size(int* width, int* height, int* rotation) try {
    if (!width || !height || !rotation) return -EINVAL;
    auto ids = SurfaceComposerClient::getPhysicalDisplayIds();
    if (ids.size() != 1) return -ENOTSUP;
#if FPS_LEGACY == 32
    PhysicalDisplayId primary{~ids.front().value};
    if (SurfaceComposerClient::getPrimaryPhysicalDisplayId(&primary) || !(primary == ids.front()))
        return -ENOTSUP;
#endif
    auto token = SurfaceComposerClient::getPhysicalDisplayToken(ids.front());
    // Avoid depending on the platform's out-of-line Size::INVALID object.
#if FPS_LEGACY == 30
    ui::DisplayState ds{.viewport = {0, 0}};
#else
    ui::DisplayState ds{.layerStackSpaceRect = {0, 0}};
#endif
    if (!token || SurfaceComposerClient::getDisplayState(token, &ds)) return -EIO;
#if FPS_LEGACY == 30
    const auto size = ds.viewport;
#else
    const auto size = ds.layerStackSpaceRect;
#endif
    if (ds.layerStack != 0 || size.width <= 0 || size.height <= 0 ||
        static_cast<unsigned>(ds.orientation) > 3) return -ENOTSUP;
    *width = size.width;
    *height = size.height;
    *rotation = static_cast<int>(ds.orientation);
    return 0;
} catch (...) { return -ENOMEM; }

namespace {
struct Buffer {
    AHardwareBuffer* handle = nullptr;
    sp<GraphicBuffer> graphic;
    uint64_t id = 0;
    size_t stride = 0;
    Buffer() = default;
    Buffer(const Buffer&) = delete;
    Buffer& operator=(const Buffer&) = delete;
    ~Buffer() {
        graphic.clear();
        if (handle) AHardwareBuffer_release(handle);
    }

    bool allocate(uint32_t w, uint32_t h) {
        AHardwareBuffer_Desc desc{};
        desc.width = w;
        desc.height = h;
        desc.layers = 1;
        desc.format = AHARDWAREBUFFER_FORMAT_R8G8B8A8_UNORM;
        desc.usage = AHARDWAREBUFFER_USAGE_CPU_WRITE_OFTEN |
                     AHARDWAREBUFFER_USAGE_GPU_SAMPLED_IMAGE | AHARDWAREBUFFER_USAGE_COMPOSER_OVERLAY;
        if (AHardwareBuffer_allocate(&desc, &handle) || !handle) return false;
        AHardwareBuffer_describe(handle, &desc);
        if (desc.width != w || desc.height != h || desc.layers != 1 ||
            desc.format != AHARDWAREBUFFER_FORMAT_R8G8B8A8_UNORM || desc.stride < w ||
            desc.stride > SIZE_MAX / sizeof(uint32_t) / h) return false;
        stride = desc.stride;
#if FPS_LEGACY != 30
        if (AHardwareBuffer_getId(handle, &id) || !id) return false;
#endif
        graphic = AHardwareBuffer_to_GraphicBuffer(handle);
        return graphic != nullptr;
    }

    int write(int w, int h, const uint32_t* pixels, LegacyRelease::Reservation* slot = nullptr) {
        void* bits = nullptr;
        const int rc = AHardwareBuffer_lock(handle, AHARDWAREBUFFER_USAGE_CPU_WRITE_OFTEN,
                                            -1, nullptr, &bits);
        if (rc) return rc < 0 ? rc : -EIO;
        if (bits) {
            auto* row = static_cast<uint32_t*>(bits);
            for (int y = 0; y < h; ++y) {
                if (pixels) std::memcpy(row, pixels + size_t(y) * w, w * sizeof(*row));
                else std::memset(row, 0, w * sizeof(*row));
                row += stride;
            }
        }
        if (AHardwareBuffer_unlock(handle, nullptr)) {
            if (slot) slot->unlockFailed();
            return -EIO;
        }
        return bits ? 0 : -EFAULT;
    }
};

bool valid(int w, int h, float x, float y) {
    return w > 0 && h > 0 && std::isfinite(x) && std::isfinite(y) && x >= 0 && y >= 0 &&
           double(x) + w <= INT_MAX && double(y) + h <= INT_MAX;
}
} // namespace

struct fpsi_layer {
    sp<SurfaceComposerClient> client;
    sp<SurfaceControl> layer;
    PlatformTransaction tx;
    std::shared_ptr<LegacyRelease> state = std::make_shared<LegacyRelease>();
    std::array<Buffer, 4> buffers; // Three reusable slots and a dedicated transparent replacement.
    fps13::LegacyRemovalObserver<> observer;
    int w, h;
    uint64_t ticket = 0;

    void position(float x, float y) {
#if FPS_LEGACY == 30
        const int left = std::lround(x), top = std::lround(y);
        tx.get()->setFrame(layer, Rect(left, top, left + w, top + h));
#else
        tx.get()->setPosition(layer, x, y);
#endif
    }
    int apply() {
        const int rc = tx.get()->apply();
        tx.clear_state();
        if (rc) state->retire();
        return rc > 0 ? -EIO : rc;
    }
};

extern "C" fpsi_layer* fpsi_layer_create(int w, int h, const char* name, float x, float y) try {
    if (!name || !*name || std::strchr(name, '\n') || !valid(w, h, x, y)) return nullptr;
    auto l = std::make_unique<fpsi_layer>();
    if (!l->tx.init()) return nullptr;
    l->w = w;
    l->h = h;
    for (auto& buffer : l->buffers) if (!buffer.allocate(w, h)) return nullptr;
    if (l->buffers.back().write(w, h, nullptr)) return nullptr;
    l->client = SurfaceComposerClient::getDefault();
    if (!l->client || l->observer.checkAbsent(name)) return nullptr;
    l->layer = l->client->createSurface(String8(name), w, h, 1,
                                       ISurfaceComposerClient::eFXSurfaceBufferState);
    if (!l->layer) return nullptr;
    auto& tx = *l->tx.get();
    tx.setLayer(l->layer, 2000000).show(l->layer);
    tx.setDataspace(l->layer, ui::Dataspace::V0_SRGB);
#if FPS_LEGACY == 30
    tx.setCrop(l->layer, Rect(0, 0, w, h));
#else
    tx.setBufferCrop(l->layer, Rect(0, 0, w, h));
#endif
    l->position(x, y);
    // These releases append a collision count (#0), not the service layer ID.
    if (l->apply() || l->observer.observe(name, 0)) return nullptr;
    return l.release();
} catch (...) { return nullptr; }

extern "C" int fpsi_layer_present(fpsi_layer* l, const unsigned* rgba, size_t len) try {
    if (!l || !rgba || len != size_t(l->w) * l->h) return -EINVAL;
    LegacyRelease::Reservation r(*l->state, l->ticket + 1);
    if (r.index < 0) return r.index == -EAGAIN ? 1 : r.index;
    ++l->ticket;
    auto& buffer = l->buffers[r.index];
    if (int rc = buffer.write(l->w, l->h, rgba, &r)) return rc;
    if (int rc = l->state->submit(*l->tx.get(), l->layer, buffer.graphic, buffer.id, r)) return rc;
    return l->apply();
} catch (...) {
    l->state->retire();
    return -ENOMEM;
}

extern "C" int fpsi_layer_move(fpsi_layer* l, float x, float y) try {
    if (!l || !valid(l->w, l->h, x, y)) return -EINVAL;
    l->position(x, y);
    return l->apply();
} catch (...) {
    l->state->retire();
    return -ENOMEM;
}

extern "C" void fpsi_layer_set_wake_fd(fpsi_layer* l, int fd) try {
    if (l) l->state->setWake(fd);
} catch (...) { std::terminate(); }

static int destroyChecked(fpsi_layer* layer) try {
    std::unique_ptr<fpsi_layer> l(layer);
    if (!l) return 0;
    l->state->retire();
    l->tx.clear_state();
    const int drain = l->state->drain(*l->tx.get(), l->layer, l->buffers.back().graphic);
    l->tx.clear_state();
    l->tx.get()->hide(l->layer);
    const int hidden = l->apply();
    l->layer.clear();
    auto& observer = l->observer;
    const auto deadline = observer.now() + std::chrono::seconds(1);
    while (observer.now() < deadline) {
        int rc = observer.removed(deadline);
        if (rc < 0) return rc;
        if (rc == 1) return drain ? drain : hidden;
        observer.waitForNextPoll(deadline);
    }
    return -ETIMEDOUT;
} catch (...) { return -ENOMEM; }

extern "C" void fpsi_layer_destroy(fpsi_layer* l) { (void)destroyChecked(l); }

extern "C" __attribute__((visibility("default"))) const FpsBackend* fps_backend_v4() try {
    constexpr uint32_t variants[] = {FPS_ANDROID11_DRAW, FPS_ANDROID12_DRAW, FPS_ANDROID12L_DRAW};
    static constexpr FpsBackend table = {
        FPS_BACKEND_ABI, sizeof(FpsBackend), variants[FPS_LEGACY - 30],
        fpsi_version, fpsi_display_size, fpsi_layer_create, fpsi_layer_present, fpsi_layer_move,
        fpsi_layer_set_wake_fd, fpsi_layer_destroy, nullptr, nullptr, nullptr, destroyChecked, nullptr
    };
    return PlatformTransaction::supported() ? &table : nullptr;
} catch (...) { return nullptr; }
