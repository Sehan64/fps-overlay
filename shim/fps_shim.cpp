// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Tiny C++ shim over platform libgui/libbinder (M0 integration skeleton).
// Built with NDK36 clang++ + NDK libc++ headers (__1 override), linked -nostdlib++
// against local copies of /system/lib64 libs (build/full-lib). See scripts/build_backends.py.
#include "fps_backend.h"
#include <gui/SurfaceComposerClient.h>
#include <ui/DisplayState.h>
#include <android/hardware_buffer.h>
#ifndef FPS_DRAW_ONLY
#include <binder/IServiceManager.h>
#include <android/os/IInputFlinger.h>
#include <android/os/BnInputFlinger.h>
#include <sys/socket.h>
#include <fcntl.h>
#include <android/os/InputChannelCore.h>
#include <gui/WindowInfo.h>
#include <ui/Region.h>
#include <binder/Parcel.h>
#include <elf.h>
#endif
#include <atomic>
#include <cerrno>
#include <mutex>
#include <memory>
#include <cmath>
#include <string>
#include <vector>
#include <optional>
#include <functional>
#include <utility>

// Platform libc++ ABI pins (docs/research/graphics.md): sizes measured with
// these exact headers linked against platform libc++.so (__1). A drift in
// NDK/config/include order changes a layout and must fail the build loudly
// instead of corrupting memory silently at the libgui boundary.
static_assert(sizeof(std::string) == 24 && alignof(std::string) == 8,
              "std::string ABI drift vs platform __1 libc++");
static_assert(sizeof(std::vector<int>) == 24 && sizeof(std::vector<void*>) == 24,
              "std::vector ABI drift vs platform __1 libc++");
static_assert(sizeof(std::optional<unsigned>) == 8,
              "std::optional ABI drift vs platform __1 libc++");
static_assert(sizeof(std::function<void()>) == 48,
              "std::function ABI drift vs platform __1 libc++");
#ifndef FPS_DRAW_ONLY
static_assert(sizeof(android::gui::WindowInfo) == 432 && alignof(android::gui::WindowInfo) == 8,
              "gui::WindowInfo layout drift vs platform headers");
static_assert(offsetof(android::gui::WindowInfo, vendorExtra288) == 0x120,
              "gui::WindowInfo vendorExtra288 offset drift");
static_assert(offsetof(android::gui::WindowInfo, touchOcclusionMode) == 0x124,
              "gui::WindowInfo touchOcclusionMode offset drift");
static_assert(offsetof(android::gui::WindowInfo, ownerPid) == 0x128,
              "gui::WindowInfo ownerPid offset drift");
static_assert(offsetof(android::gui::WindowInfo, ownerUid) == 0x12c,
              "gui::WindowInfo ownerUid offset drift");
static_assert(offsetof(android::gui::WindowInfo, packageName) == 0x130,
              "gui::WindowInfo packageName offset drift");

#endif

using namespace android;

extern "C" int fpsi_version(void) { return FPS_BACKEND_ABI; }

extern "C" int fpsi_display_size(int* out_w, int* out_h, int* out_orientation) {
    if (!out_w || !out_h || !out_orientation) return -1;
    try {
        auto ids = SurfaceComposerClient::getPhysicalDisplayIds();
        if (ids.empty()) return -2;
#ifdef FPS_ANDROID17
        // The front internal display may not be the active primary.
        if (ids.size() != 1) return -ENOTSUP;
#endif
        sp<IBinder> tok = SurfaceComposerClient::getPhysicalDisplayToken(ids[0]);
        if (!tok) return -3;
        ui::DisplayState ds{};
        status_t st = SurfaceComposerClient::getDisplayState(tok, &ds);
        if (st != 0) return (int)st;
#ifdef FPS_ANDROID17
        if (ds.layerStack.id != 0 || ds.layerStackSpaceRect.width <= 0 ||
            ds.layerStackSpaceRect.height <= 0 || static_cast<unsigned>(ds.orientation) > 3)
            return -ENOTSUP;
#endif
        *out_w = ds.layerStackSpaceRect.width;
        *out_h = ds.layerStackSpaceRect.height;
        *out_orientation = (int)ds.orientation;
        return 0;
    } catch (...) {
        return -12; // -ENOMEM-ish: allocation failure contained at the C ABI
    }
}

#include <ui/GraphicBuffer.h>
#include <array>
#include <cstring>
#include <thread>
#include <poll.h>
#include <unistd.h>
#include <chrono>
#include <dlfcn.h>

#include "release_slots.h"
using FpsBufferState = ReleaseSlots<sp<Fence>>;

#ifndef FPS_DRAW_ONLY
extern "C" void _ZN7android3gui16WindowInfoHandleC1Ev(void* self);
extern "C" int32_t _ZNK7android3gui16WindowInfoHandle13writeToParcelEPNS_6ParcelE(const void* self, android::Parcel* out);
extern "C" int32_t _ZN7android3gui16WindowInfoHandle14readFromParcelEPKNS_6ParcelE(void* self, const android::Parcel* in);
#endif
namespace android {
// Exported by libnativewindow.so (zero-copy cast to GraphicBuffer*).
// Keeps buffer allocation/locking/release on the stable NDK AHardwareBuffer API
// and avoids direct GraphicBuffer ctor/lock/unlock calls into libui.so.
GraphicBuffer* AHardwareBuffer_to_GraphicBuffer(AHardwareBuffer* buffer);
} // namespace android

#if defined(FPS_ANDROID17_QPR2) && !defined(FPS_ANDROID17)
#error Android 17 QPR2 requires the Android 17 adapter
#endif
#if defined(FPS_ANDROID17)
#if !defined(FPS_DRAW_ONLY) || defined(FPS_QPR2) || defined(FPS_ANDROID13) || defined(FPS_ANDROID14) || defined(FPS_ANDROID15)
#error Android 17 is an isolated draw-only trial
#endif
#include "android17_transaction.h"
#elif defined(FPS_ANDROID13)
#if !defined(FPS_DRAW_ONLY) || defined(FPS_QPR2) || defined(FPS_ANDROID14) || defined(FPS_ANDROID15)
#error Android 13 is an isolated draw-only trial
#endif
#include "android13_backend.h"
#include "android13_observer.h"
#include "android13_teardown.h"
#elif defined(FPS_ANDROID14) || defined(FPS_ANDROID15)
#if !defined(FPS_DRAW_ONLY) || defined(FPS_QPR2) || defined(FPS_ANDROID14) == defined(FPS_ANDROID15)
#error Select exactly one isolated Android 14 or 15 draw-only build
#endif
#include "parcel_backend.h"
#elif defined(FPS_QPR2)
#include "qpr2_transaction.h"
#else
// Only for pre-QPR2 profiles. There is no exported destructor here, and
// generating one against the local headers assumes an OEM-specific layout.
extern "C" void _ZN7android21SurfaceComposerClient11TransactionC1Ev(void* self);
extern "C" void _ZN7android21SurfaceComposerClient11Transaction5clearEv(void* self);
struct PlatformTransaction {
    // clear() resets a transaction; it is not a destructor. Reuse one on
    // the main thread, so listener references and retained capacity don't
    // accumulate on each create/destroy. No transaction spans API calls.
    alignas(16) inline static unsigned char storage[1024]{};
    inline static bool initialized = false;
    static bool supported() {
        void* gui = dlopen("libgui.so", RTLD_NOW | RTLD_NOLOAD);
        if (!gui) return false;
        bool base = dlsym(gui, "_ZNK7android21SurfaceComposerClient11Transaction5getIdEv") &&
                    !dlsym(gui, "_ZTVN7android21SurfaceComposerClient11TransactionE");
        dlclose(gui);
        return base;
    }
    bool init() {
        if (!initialized) {
            memset(storage, 0, sizeof(storage));
            _ZN7android21SurfaceComposerClient11TransactionC1Ev(storage);
            initialized = true;
        }
        return true;
    }
    SurfaceComposerClient::Transaction* get() {
        return reinterpret_cast<SurfaceComposerClient::Transaction*>(storage);
    }
    void clear_state() {
        if (initialized) {
            _ZN7android21SurfaceComposerClient11Transaction5clearEv(storage);
        }
    }
    ~PlatformTransaction() { clear_state(); }
};
#endif

struct fpsi_layer {
    sp<SurfaceComposerClient> client;
    sp<SurfaceControl> layer;
    std::array<AHardwareBuffer*, 3> ahbs{};
    std::array<sp<GraphicBuffer>, 3> bufs;
    std::shared_ptr<FpsBufferState> state = std::make_shared<FpsBufferState>();
    PlatformTransaction tx;
#ifdef FPS_ANDROID13
    fps13::RemovalObserver<> observer;
#endif
    uint64_t frameNo = 0;
    float x = 40.f, y = 300.f;
    std::array<uint32_t, 3> stride{};
    std::array<uint64_t, 3> bufferId{};
    int w = 0, h = 0;

    ~fpsi_layer() {
        // Release sp<GraphicBuffer> wrappers before the owning AHardwareBuffer
        // handles (both share the same underlying refcount).
        for (int i = 0; i < 3; ++i) {
            bufs[i].clear();
            if (ahbs[i]) {
                AHardwareBuffer_release(ahbs[i]);
                ahbs[i] = nullptr;
            }
        }
    }
};

extern "C" fpsi_layer* fpsi_layer_create(int w, int h, const char* name, float x, float y) {
    if (w <= 0 || h <= 0 || !name || !std::isfinite(x) || !std::isfinite(y)) return nullptr;
    fpsi_layer* L = nullptr;
    try {
        L = new fpsi_layer();
        if (!L->tx.init()) { delete L; return nullptr; }
        L->w = w; L->h = h; L->x = x; L->y = y;
        L->client = SurfaceComposerClient::getDefault();
        if (!L->client) { delete L; return nullptr; }
#ifdef FPS_ANDROID17
        const gui::LayerMetadata metadata{};
        L->layer = L->client->createSurface(String8(name), (uint32_t)w, (uint32_t)h,
                                           1, 0x40000, nullptr, metadata, nullptr);
#else
        L->layer = L->client->createSurface(String8(name), (uint32_t)w, (uint32_t)h,
                                           1 /*RGBA_8888*/, 0x40000 /*eFXSurfaceBufferState*/);
#endif
        if (!L->layer) { delete L; return nullptr; }
        AHardwareBuffer_Desc desc{};
        desc.width = static_cast<uint32_t>(w);
        desc.height = static_cast<uint32_t>(h);
        desc.layers = 1;
        desc.format = AHARDWAREBUFFER_FORMAT_R8G8B8A8_UNORM;
        desc.usage = AHARDWAREBUFFER_USAGE_CPU_WRITE_OFTEN |
                     AHARDWAREBUFFER_USAGE_GPU_SAMPLED_IMAGE |
                     AHARDWAREBUFFER_USAGE_COMPOSER_OVERLAY;
        for (int i = 0; i < 3; ++i) {
            if (AHardwareBuffer_allocate(&desc, &L->ahbs[i]) != 0 || !L->ahbs[i]) {
                delete L;
                return nullptr;
            }
            AHardwareBuffer_Desc actual{};
            AHardwareBuffer_describe(L->ahbs[i], &actual);
            if (actual.width != desc.width || actual.height != desc.height ||
                actual.format != desc.format || actual.stride < desc.width ||
                actual.stride > SIZE_MAX / sizeof(uint32_t) / desc.height ||
                AHardwareBuffer_getId(L->ahbs[i], &L->bufferId[i]) != 0) {
                delete L;
                return nullptr;
            }
            L->stride[i] = actual.stride;
            GraphicBuffer* gb = android::AHardwareBuffer_to_GraphicBuffer(L->ahbs[i]);
            if (!gb) { delete L; return nullptr; }
            L->bufs[i] = gb;
        }
        auto* tx = L->tx.get();
        L->tx.clear_state();
        tx->setLayer(L->layer, 2000000);
        tx->show(L->layer);
        tx->setPosition(L->layer, x, y);
        tx->setBufferCrop(L->layer, Rect(0, 0, w, h));
        tx->setDataspace(L->layer, ui::Dataspace::V0_SRGB);
        if (tx->apply() != 0) { L->tx.clear_state(); delete L; return nullptr; }
        L->tx.clear_state();
#ifdef FPS_ANDROID13
        // Missing evidence of creation cannot count as successful removal.
        if (L->observer.observe(name, L->layer->getLayerId()) != 0) { delete L; return nullptr; }
#endif
        return L;
    } catch (...) {
        delete L;
        return nullptr;
    }
}

extern "C" int fpsi_layer_present(fpsi_layer* L, const unsigned int* rgba_premult, size_t len_words) try {
    if (!L || !rgba_premult) return -1;
    // Length contract: caller must hand over exactly w*h words. This turns a
    // Rust/shim dimension desync into a clean error instead of an OOB read.
    if (len_words != (size_t)L->w * (size_t)L->h) return -22; // -EINVAL
    auto state = L->state;
    const uint64_t ticket = L->frameNo + 1;
    FpsBufferState::Reservation reservation(*state, ticket);
    const int idx = reservation.index;
    if (idx == -EAGAIN) return 1;
    if (idx < 0) return idx;
    L->frameNo = ticket;
    void* bits = nullptr;
    int lrc = AHardwareBuffer_lock(L->ahbs[idx], AHARDWAREBUFFER_USAGE_CPU_WRITE_OFTEN,
                                   -1 /*no fence*/, nullptr /*full rect*/, &bits);
    if (lrc != 0) return lrc < 0 ? lrc : -EIO;
    if (bits) {
        for (int row = 0; row < L->h; ++row) {
            uint32_t* dst = (uint32_t*)bits + (size_t)row * L->stride[idx];
            memcpy(dst, rgba_premult + (size_t)row * L->w, (size_t)L->w * sizeof(*dst));
        }
    }
    int urc = AHardwareBuffer_unlock(L->ahbs[idx], nullptr);
    if (urc != 0) {
        reservation.unlockFailed();
        return urc < 0 ? urc : -EIO;
    }
    if (!bits) return -EINVAL;
    // Keep only the shared state alive. A late callback never touches L.
    ReleaseBufferCallback rcb = [state, idx, ticket, buffer = L->bufferId[idx]](
            const ReleaseCallbackId& id, const sp<Fence>& fence, std::optional<uint32_t>) noexcept {
        if (id.bufferId == buffer && id.framenumber == ticket) {
            state->release(idx, ticket, fence);
        }
    };
    auto* tx = L->tx.get();
    L->tx.clear_state();
    // Once setBuffer starts, even a failed submit may trigger a callback.
    reservation.handoff();
#ifdef FPS_ANDROID13
    tx->setBuffer(L->layer, L->bufs[idx], std::nullopt, ticket, std::move(rcb));
#elif defined(FPS_ANDROID17)
    // libgui copies this callback before returning; its captures outlive L.
    tx->setBuffer(L->layer, L->bufs[idx], std::nullopt, ticket, 0, rcb, -1);
#else
    tx->setBuffer(L->layer, L->bufs[idx], std::nullopt, ticket, 0, std::move(rcb));
#endif
    tx->setPosition(L->layer, L->x, L->y);
    status_t st = tx->apply();
    L->tx.clear_state();
    return st > 0 ? -EIO : (int)st;
} catch (...) { return -ENOMEM; }

extern "C" int fpsi_layer_move(fpsi_layer* L, float x, float y) {
    if (!L) return -1;
    if (!std::isfinite(x) || !std::isfinite(y)) return -22; // -EINVAL
    L->x = x; L->y = y;
    try {
        auto* tx = L->tx.get();
        L->tx.clear_state();
        tx->setPosition(L->layer, x, y);
        status_t st = tx->apply();
        L->tx.clear_state();
        return (int)st;
    } catch (...) {
        return -12;
    }
}

static int destroyLayer(fpsi_layer* L, bool check) try {
    if (!L) return -EINVAL;
    std::unique_ptr<fpsi_layer> layer(L);
#ifdef FPS_ANDROID13
    (void)check; // The isolation trial always retires and drains, even on cleanup.
    return fps13::teardown(*L, L->observer);
#else
#ifdef FPS_ANDROID17
    L->state->retire();
    check = true;
#else
    L->state->setWake(-1);
#endif
    auto* tx = L->tx.get();
    L->tx.clear_state();
    // unsetBuffer only cancels a pending change on this transaction.
    // A null buffer explicitly detaches the last submitted frame.
    tx->setBuffer(L->layer, nullptr);
    tx->hide(L->layer);
    status_t st = tx->apply();
    L->tx.clear_state();
    if (st || !check) return st;
    auto deadline = std::chrono::steady_clock::now() + std::chrono::milliseconds(1000);
    for (;;) {
        int rc = L->state->drained();
        if (rc != 0) return rc == 1 ? 0 : rc;
        if (std::chrono::steady_clock::now() >= deadline) return -ETIMEDOUT;
        std::this_thread::sleep_for(std::chrono::milliseconds(2));
    }
#endif
} catch (...) { return -ENOMEM; }

static int destroyChecked(fpsi_layer* L) { return destroyLayer(L, true); }

extern "C" void fpsi_layer_destroy(fpsi_layer* L) {
    (void)destroyLayer(L, false);
}

extern "C" void fpsi_layer_set_wake_fd(fpsi_layer* L, int fd) try {
    if (L && L->state) {
        L->state->setWake(fd);
    }
} catch (...) {
    // Returning without revoking the borrowed fd would allow a late write
    // to a descriptor that the caller is now entitled to reuse.
    std::terminate();
}

#ifndef FPS_DRAW_ONLY
static_assert(os::BnInputFlinger::TRANSACTION_createInputChannel == 1 &&
              os::BnInputFlinger::TRANSACTION_removeInputChannel == 2);
struct fpsi_input {
    std::string name;
    sp<os::IInputFlinger> flinger;
    os::InputChannelCore core;
    size_t submittedOffset = 0;
};

static bool validChannel(const fpsi_input& in) {
    const int fd = in.core.fd.get();
    if (fd < 0 || !in.core.token || in.core.name != in.name) return false;
    const int flags = fcntl(fd, F_GETFL);
    int type = 0;
    socklen_t size = sizeof(type);
    sockaddr_storage peer{};
    socklen_t peerSize = sizeof(peer);
    pollfd pfd{fd, POLLOUT, 0};
    return flags >= 0 && (flags & O_NONBLOCK) &&
           !getsockopt(fd, SOL_SOCKET, SO_TYPE, &type, &size) && size == sizeof(type) &&
           type == SOCK_SEQPACKET && !getpeername(fd, reinterpret_cast<sockaddr*>(&peer), &peerSize) &&
           peer.ss_family == AF_UNIX && poll(&pfd, 1, 0) == 1 && pfd.revents == POLLOUT;
}

extern "C" fpsi_input* fpsi_input_open(const char* name, int* out_fd) {
    fpsi_input* in = nullptr;
    try {
        sp<IServiceManager> sm = defaultServiceManager();
        if (!sm) return nullptr;
        sp<IBinder> b = sm->checkService(String16(u"inputflinger"));
        if (!b) return nullptr;
        in = new fpsi_input();
        in->name = name ? name : "fps_overlay";
        in->flinger = checked_interface_cast<os::IInputFlinger>(b);
        if (!in->flinger) { delete in; return nullptr; }
        binder::Status st = in->flinger->createInputChannel(in->name, &in->core);
        if (!st.isOk() || !validChannel(*in)) { fpsi_input_close(in); return nullptr; }
        // *out_fd is a BORROWED alias of the fd owned by in->core (closed by
        // its unique_fd destructor in fpsi_input_close). Caller must NOT
        // close it; it is valid only until fpsi_input_close. See fps_shim.h.
        if (out_fd) *out_fd = in->core.fd.get();
        return in;
    } catch (...) {
        fpsi_input_close(in);
        return nullptr;
    }
}

// ---- 3-tier WindowInfoHandle layout discovery (Tier 2: ELF, Tier 3: Parcel) ----
namespace {

struct WiResolved {
    size_t info_off = 0;
    int extra_bool = 0; // 0 = AOSP/ColorOS (occl@0x120), 1 = Transsion (vendorExtra288@0x120)
    int tier = 0;       // 1 = Profile, 2 = Elf, 3 = Parcel
};

struct MiniElf {
    std::vector<uint8_t> data;
    const Elf64_Phdr* phdrs = nullptr;
    uint16_t phnum = 0;
    const uint8_t* dynsym_bytes = nullptr;
    size_t dynsym_count = 0;
    const char* dynstr = nullptr;
    size_t dynstr_size = 0;

    // Overflow-safe range checks against the file buffer.
    static bool range_ok(uint64_t off, uint64_t len, size_t limit) {
        return off <= limit && len <= static_cast<uint64_t>(limit) - off;
    }

    bool open(const char* path) {
        FILE* f = fopen(path, "rb");
        if (!f) return false;
        if (fseek(f, 0, SEEK_END) != 0) { fclose(f); return false; }
        long sz = ftell(f);
        if (sz < static_cast<long>(sizeof(Elf64_Ehdr)) || sz > 64 * 1024 * 1024) {
            fclose(f);
            return false;
        }
        rewind(f);
        data.resize(static_cast<size_t>(sz));
        size_t got = fread(data.data(), 1, data.size(), f);
        fclose(f);
        if (got != data.size()) return false;
        const auto* eh = reinterpret_cast<const Elf64_Ehdr*>(data.data());
        if (memcmp(eh->e_ident, ELFMAG, SELFMAG) != 0 ||
            eh->e_ident[EI_CLASS] != ELFCLASS64 ||
            eh->e_machine != EM_AARCH64) {
            return false;
        }
        const uint64_t limit = data.size();
        const uint64_t ph_bytes = static_cast<uint64_t>(eh->e_phnum) * sizeof(Elf64_Phdr);
        const uint64_t sh_bytes = static_cast<uint64_t>(eh->e_shnum) * sizeof(Elf64_Shdr);
        if ((eh->e_phnum != 0 &&
             (eh->e_phentsize != sizeof(Elf64_Phdr) || !range_ok(eh->e_phoff, ph_bytes, limit))) ||
            (eh->e_shnum != 0 &&
             (eh->e_shentsize != sizeof(Elf64_Shdr) || !range_ok(eh->e_shoff, sh_bytes, limit)))) {
            return false;
        }
        phdrs = eh->e_phnum != 0
            ? reinterpret_cast<const Elf64_Phdr*>(data.data() + eh->e_phoff)
            : nullptr;
        phnum = eh->e_phnum;
        if (eh->e_shnum == 0) return false;
        const auto* sh = reinterpret_cast<const Elf64_Shdr*>(data.data() + eh->e_shoff);
        for (uint16_t i = 0; i < eh->e_shnum; ++i) {
            if (sh[i].sh_type != SHT_DYNSYM || sh[i].sh_link >= eh->e_shnum ||
                sh[i].sh_entsize != sizeof(Elf64_Sym)) {
                continue;
            }
            if (!range_ok(sh[i].sh_offset, sh[i].sh_size, limit)) continue;
            const Elf64_Shdr& st = sh[sh[i].sh_link];
            if (st.sh_type != SHT_STRTAB || !range_ok(st.sh_offset, st.sh_size, limit)) continue;
            dynsym_bytes = data.data() + sh[i].sh_offset;
            dynsym_count = static_cast<size_t>(sh[i].sh_size / sizeof(Elf64_Sym));
            dynstr = reinterpret_cast<const char*>(data.data() + st.sh_offset);
            dynstr_size = static_cast<size_t>(st.sh_size);
            return true;
        }
        return false;
    }

    int read_insns(const char* sym, uint32_t* out, int max_n) const {
        if (!sym || !out || max_n <= 0 || !dynsym_bytes || !dynstr) return 0;
        const size_t want = strlen(sym);
        uint64_t va = 0;
        bool found = false;
        for (size_t i = 0; i < dynsym_count; ++i) {
            Elf64_Sym s;
            memcpy(&s, dynsym_bytes + i * sizeof(Elf64_Sym), sizeof(s));
            if (s.st_shndx == SHN_UNDEF || s.st_name >= dynstr_size) continue;
            const size_t avail = dynstr_size - static_cast<size_t>(s.st_name);
            const char* name = dynstr + s.st_name;
            const size_t n = strnlen(name, avail);
            if (n == want && memcmp(name, sym, want) == 0) {
                va = s.st_value;
                found = true;
                break;
            }
        }
        if (!found) return 0;
        for (uint16_t i = 0; i < phnum; ++i) {
            Elf64_Phdr p;
            memcpy(&p, reinterpret_cast<const uint8_t*>(phdrs) + i * sizeof(Elf64_Phdr), sizeof(p));
            if (p.p_type != PT_LOAD || va < p.p_vaddr || va - p.p_vaddr >= p.p_filesz) continue;
            const uint64_t rel = va - p.p_vaddr;
            const uint64_t avail = p.p_filesz - rel;
            uint64_t n = avail / 4;
            if (n > static_cast<uint64_t>(max_n)) n = static_cast<uint64_t>(max_n);
            if (n == 0) continue;
            if (!range_ok(p.p_offset, rel, data.size())) continue;
            const uint64_t file_off = p.p_offset + rel;
            if (!range_ok(file_off, n * 4, data.size())) continue;
            memcpy(out, data.data() + file_off, static_cast<size_t>(n) * 4);
            return static_cast<int>(n);
        }
        return 0;
    }
};

// Guarded 1024 B WindowInfoHandle block: any verified/probed handle fits
// (Transsion 0x1c0 = 448 B; largest candidate 0x80 + 0x1b0 = 0x230), the
// device ctor runs on zeroed memory, and a ctor throw frees the block instead
// of leaking it. sp<> destruction runs RefBase's virtual delete on the block.
sp<gui::WindowInfoHandle> new_wi_handle() {
    void* raw = ::operator new(1024);
    memset(raw, 0, 1024);
    try {
        _ZN7android3gui16WindowInfoHandleC1Ev(raw);
    } catch (...) {
        ::operator delete(raw);
        throw;
    }
    return sp<gui::WindowInfoHandle>(reinterpret_cast<gui::WindowInfoHandle*>(raw));
}

// Write the layout-dependent occupancy block at assumed offsets (see the
// verified profile table in fps_shim.h and the device-measured asserts above).
void store_layout_fields(uint8_t* info_raw, int extra_bool, int32_t occl, int32_t pid, int32_t uid) {
    if (extra_bool) {
        // Transsion-style: bool@0x120 shifts occl/pid/uid to 0x124/0x128/0x12c.
        info_raw[0x120] = 0;
        memcpy(info_raw + 0x124, &occl, 4);
        memcpy(info_raw + 0x128, &pid, 4);
        memcpy(info_raw + 0x12c, &uid, 4);
    } else {
        // Standard AOSP/ColorOS 16: occl/pid/uid at 0x120/0x124/0x128; 0x12c pad.
        int32_t pad0 = 0;
        memcpy(info_raw + 0x120, &occl, 4);
        memcpy(info_raw + 0x124, &pid, 4);
        memcpy(info_raw + 0x128, &uid, 4);
        memcpy(info_raw + 0x12c, &pad0, 4);
    }
}

// Distinct non-default sentinels: the old live-handle self-check reused
// BLOCK_UNTRUSTED (0) + the caller's pid/uid, so a mislabelled layout shifted
// the block and verified itself. 0x1000 > 0xFF cannot alias the Transsion
// 1-byte bool; pid/uid differ from each other and from the values written by
// the shifted layout, so either mislabel reads back different numbers.
constexpr int32_t kSentinelOccl = 0x1000;
constexpr int32_t kSentinelPid = 0x11111111;
constexpr int32_t kSentinelUid = 0x22222222;
constexpr int32_t kSentinelDisplay = 0x0D15B1A7;
constexpr int32_t kSentinelRect[4] = {0x12345678, 0x23456789, 0x13345678, 0x24456789};
constexpr int64_t kDefaultTimeoutNs = 5'000'000'000LL;

// Validation probe on THROWAWAY handles, before any live-handle mutation.
// Phase 1 exercises the device field round-trip for a candidate layout: typed
// name (device writeToParcel early-outs on an empty name), typed displayId,
// sentinel field block, then device writeToParcel -> Parcel -> readFromParcel
// -> fresh handle read back at the assumed offsets. A wrong info_off leaves
// the real name empty (device writes 4 bytes and returns) so no device code
// ever touches an assumed-offset Region. Only after the field layout is
// confirmed does phase 2 exercise typed addTouchableRegion (validates the
// touchableRegion serialization path that the live attach uses).
bool probe_wi_layout(size_t info_off, int extra_bool) {
    try {
        if (info_off < 0x08 || info_off > 0x80 || (info_off & 7) != 0) return false;
        {   // Anchor check BEFORE any write: default dispatchingTimeout (5 s at
            // +0x38) and globalScaleFactor (1.0f at +0x5c) must sit at the
            // candidate offset. A wrong info_off would make the mutations
            // below corrupt unrelated WindowInfo members (sp<> destructor
            // crash), so reject non-anchored candidates without writing.
            sp<gui::WindowInfoHandle> anchor = new_wi_handle();
            const uint8_t* ab = reinterpret_cast<const uint8_t*>(anchor.get());
            int64_t timeout = 0;
            float scale = 0.0f;
            memcpy(&timeout, ab + info_off + 0x38, 8);
            memcpy(&scale, ab + info_off + 0x5c, 4);
            if (timeout != kDefaultTimeoutNs || scale != 1.0f) return false;
        }
        {   // Phase 1: sentinel field + displayId round-trip (no region writes).
            sp<gui::WindowInfoHandle> h1 = new_wi_handle();
            uint8_t* raw1 = reinterpret_cast<uint8_t*>(h1.get());
            gui::WindowInfo* info1 = reinterpret_cast<gui::WindowInfo*>(raw1 + info_off);
            info1->name = "fps_probe";
            info1->displayId = ui::LogicalDisplayId{kSentinelDisplay};
            store_layout_fields(reinterpret_cast<uint8_t*>(info1), extra_bool,
                                kSentinelOccl, kSentinelPid, kSentinelUid);
            Parcel p;
            if (_ZNK7android3gui16WindowInfoHandle13writeToParcelEPNS_6ParcelE(raw1, &p) != 0) {
                return false;
            }
            if (p.dataSize() < 16) return false; // e.g. real name empty -> 4-byte parcel
            p.setDataPosition(0);
            sp<gui::WindowInfoHandle> h2 = new_wi_handle();
            uint8_t* raw2 = reinterpret_cast<uint8_t*>(h2.get());
            if (_ZN7android3gui16WindowInfoHandle14readFromParcelEPKNS_6ParcelE(raw2, &p) != 0) {
                return false;
            }
            if (p.dataPosition() != p.dataSize()) return false;
            const uint8_t* info2 = raw2 + info_off;
            const size_t base = extra_bool ? 0x124 : 0x120;
            int32_t occl = 0, rpid = 0, ruid = 0, rdisp = 0;
            memcpy(&occl, info2 + base, 4);
            memcpy(&rpid, info2 + base + 4, 4);
            memcpy(&ruid, info2 + base + 8, 4);
            memcpy(&rdisp, info2 + 0x14c, 4);
            if (occl != kSentinelOccl || rpid != kSentinelPid ||
                ruid != kSentinelUid || rdisp != kSentinelDisplay) {
                return false;
            }
        }
        {   // Phase 2: touchableRegion must serialize (raw Rect ints in parcel).
            sp<gui::WindowInfoHandle> h3 = new_wi_handle();
            uint8_t* raw3 = reinterpret_cast<uint8_t*>(h3.get());
            gui::WindowInfo* info3 = reinterpret_cast<gui::WindowInfo*>(raw3 + info_off);
            info3->name = "fps_probe";
            info3->addTouchableRegion(Rect(kSentinelRect[0], kSentinelRect[1],
                                           kSentinelRect[2], kSentinelRect[3]));
            Parcel p;
            if (_ZNK7android3gui16WindowInfoHandle13writeToParcelEPNS_6ParcelE(raw3, &p) != 0) {
                return false;
            }
            const size_t parcel_size = p.dataSize();
            const uint8_t* parcel_data = p.data();
            if (!parcel_data || parcel_size < 16) return false;
            bool rect_seen = false;
            for (size_t i = 0; i + 16 <= parcel_size; ++i) {
                if (memcmp(parcel_data + i, kSentinelRect, 16) == 0) { rect_seen = true; break; }
            }
            if (!rect_seen) return false;
        }
        return true;
    } catch (...) {
        return false;
    }
}

bool resolve_wi_elf(WiResolved* out) {
    MiniElf gui;
    if (!gui.open("/system/lib64/libgui.so")) return false;
    uint32_t ins[220];

    // 1. mInfo offset inside WindowInfoHandle
    int n = gui.read_insns("_ZNK7android3gui16WindowInfoHandle13writeToParcelEPNS_6ParcelE", ins, 8);
    int m_info = -1;
    for (int i = 0; i < n; ++i) {
        if ((ins[i] & 0xFFC003FFu) == 0x91000000u) { // add x0, x0, #imm
            m_info = static_cast<int>((ins[i] >> 10) & 0xFFFu);
            break;
        }
    }
    if (m_info < 0x08 || m_info > 0x80 || (m_info & 7) != 0) return false;

    // 2. Sanity-check WindowInfo::addTouchableRegion offset == 0xb8
    n = gui.read_insns("_ZN7android3gui10WindowInfo18addTouchableRegionERKNS_4RectE", ins, 6);
    int reg_off = -1;
    for (int i = 0; i < n; ++i) {
        if ((ins[i] & 0xFFC003FFu) == 0x91000000u) {
            reg_off = static_cast<int>((ins[i] >> 10) & 0xFFFu);
            break;
        }
    }
    if (reg_off != 0xb8) return false;

    // 3. WindowInfo::writeToParcel sequence in 0x118..0x130 (strict match)
    n = gui.read_insns("_ZNK7android3gui10WindowInfo13writeToParcelEPNS_6ParcelE", ins, 220);
    struct Load { bool is_byte; int off; };
    Load seq[4];
    int count = 0;
    for (int i = 0; i < n && count < 4; ++i) {
        uint32_t w = ins[i];
        uint32_t op = w >> 22;
        if (op == 0xE5u) { // ldrb wRt, [xRn, #imm12]
            int off = static_cast<int>((w >> 10) & 0xFFFu);
            if (off >= 0x118 && off <= 0x130) seq[count++] = {true, off};
        } else if (op == 0x2E5u) { // ldr wRt, [xRn, #imm12*4]
            int off = static_cast<int>(((w >> 10) & 0xFFFu) * 4);
            if (off >= 0x118 && off <= 0x130) seq[count++] = {false, off};
        }
    }
    if (count < 3) return false;
    int extra_bool = -1;
    if (seq[0].is_byte && seq[0].off == 0x120 &&
        !seq[1].is_byte && seq[1].off == 0x124 &&
        !seq[2].is_byte && seq[2].off == 0x128) {
        extra_bool = 1; // Transsion-style bool@0x120
    } else if (!seq[0].is_byte && seq[0].off == 0x120 &&
               !seq[1].is_byte && seq[1].off == 0x124 &&
               !seq[2].is_byte && seq[2].off == 0x128) {
        extra_bool = 0; // AOSP/ColorOS-style int@0x120
    } else {
        return false; // ambiguous or unfamiliar layout
    }
    // 4. Device round-trip probe: ELF static analysis alone is not proof.
    if (!probe_wi_layout(static_cast<size_t>(m_info), extra_bool)) return false;
    out->info_off = static_cast<size_t>(m_info);
    out->extra_bool = extra_bool;
    out->tier = 2;
    return true;
}

bool resolve_wi_parcel(WiResolved* out) {
    try {
        // Purely in-memory probe using the device's own WindowInfoHandle ctor.
        sp<gui::WindowInfoHandle> h = new_wi_handle();
        const uint8_t* bytes = reinterpret_cast<const uint8_t*>(h.get());

        // 1. Locate unique dispatchingTimeout = 5s (5_000_000_000 ns) at mInfo + 0x38.
        int hits = 0;
        size_t hit_off = 0;
        for (size_t off = 0x40; off <= 0xC0; off += 8) {
            int64_t v = 0;
            memcpy(&v, bytes + off, 8);
            if (v == kDefaultTimeoutNs) { hit_off = off; ++hits; }
        }
        if (hits != 1) return false;
        size_t m_info = hit_off - 0x38;
        if (m_info < 0x08 || m_info > 0x80 || (m_info & 7) != 0) return false;

        // 2. Sanity-check globalScaleFactor (1.0f at +0x5c) and displayId (-1 at +0x14c).
        float scale = 0.0f;
        int32_t disp = 0;
        memcpy(&scale, bytes + m_info + 0x5c, 4);
        memcpy(&disp, bytes + m_info + 0x14c, 4);
        if (scale != 1.0f || disp != -1) return false;

        // 3. Probe both field layouts with distinct sentinels; exactly one
        // must round-trip (replaces the default-value guess, which could not
        // validate the 0xb8 touchableRegion and false-accepted mislabels).
        const bool ok_aosp = probe_wi_layout(m_info, 0);
        const bool ok_tran = probe_wi_layout(m_info, 1);
        if (ok_aosp == ok_tran) return false; // neither or ambiguous

        out->info_off = m_info;
        out->extra_bool = ok_tran ? 1 : 0;
        out->tier = 3;
        return true;
    } catch (...) {
        return false;
    }
}

} // namespace

extern "C" int fpsi_layer_attach_input(fpsi_layer* L, fpsi_input* in, const char* pkg,
                                       int pid, int uid, int mode, int* out_tier, int* out_layout) {
    if (!L || !in) return -1;
    if (out_tier) *out_tier = 0;
    if (out_layout) *out_layout = -1;
    try {
    WiResolved wi{};
    if (mode == 0) {
        wi = {0x38, 0, 1}; // Tier 1 Profile: ColorOs16
    } else if (mode == 1) {
        wi = {0x10, 1, 1}; // Tier 1 Profile: Transsion16
    } else if (mode == -1) {
        // Auto fallback: Tier 2 (ELF + device probe) -> Tier 3 (Parcel probe).
        // Each resolver validates its candidate on throwaway handles, so a
        // failed Tier 2 probe falls through to Tier 3 before any live mutation.
        if (!resolve_wi_elf(&wi) && !resolve_wi_parcel(&wi)) return -71; // -EPROTO
    } else if (mode == -2) {
        // Test hook: force Tier 3 (Parcel probe) directly.
        if (!resolve_wi_parcel(&wi)) return -71;
    } else if (mode == -3) {
        // Test hook: force Tier 2 (ELF + device probe) only; no fallback.
        if (!resolve_wi_elf(&wi)) return -71;
    } else {
        return -22; // -EINVAL
    }

    if (wi.tier == 1 && !probe_wi_layout(wi.info_off, wi.extra_bool)) {
        if (!resolve_wi_elf(&wi) && !resolve_wi_parcel(&wi)) return -EPROTO;
    }

    // Live handle, allocated/constructed only after the layout is resolved and
    // probed; the probe never touches this handle (typed writes below happen
    // after resolution).
    sp<gui::WindowInfoHandle> handle = new_wi_handle();
    uint8_t* raw_handle = reinterpret_cast<uint8_t*>(handle.get());
    gui::WindowInfo* info = reinterpret_cast<gui::WindowInfo*>(raw_handle + wi.info_off);
    info->token = in->core.token;
    info->name = in->name;
    info->dispatchingTimeout = std::chrono::seconds(5);
    info->alpha = 1.0f;
    info->globalScaleFactor = 1.0f;
    store_layout_fields(reinterpret_cast<uint8_t*>(info), wi.extra_bool,
                        static_cast<int32_t>(gui::TouchOcclusionMode::BLOCK_UNTRUSTED),
                        static_cast<int32_t>(pid), static_cast<int32_t>(uid));
    info->packageName = pkg ? pkg : "";
    info->setInputConfig(gui::WindowInfo::InputConfig::NOT_FOCUSABLE, true);
    info->displayId = ui::LogicalDisplayId{0};
    info->applicationInfo.token = nullptr;
    info->applicationInfo.name = "";
    info->applicationInfo.dispatchingTimeoutMillis = 5000;
    info->layoutParamsType = static_cast<gui::WindowInfo::Type>(2038);
    info->layoutParamsFlags = ftl::Flags<gui::WindowInfo::Flag>(
        static_cast<gui::WindowInfo::Flag>(8 | 32 | 512));
    info->addTouchableRegion(Rect(0, 0, L->w, L->h));

    // Verify the exact live token, name and single region locally before
    // publishing. Sentinel bytes alone cannot prove a bounded region.
    Parcel parcel;
    if (_ZNK7android3gui16WindowInfoHandle13writeToParcelEPNS_6ParcelE(raw_handle, &parcel)) return -EPROTO;
    parcel.setDataPosition(0);
    auto copy = new_wi_handle();
    if (_ZN7android3gui16WindowInfoHandle14readFromParcelEPKNS_6ParcelE(copy.get(), &parcel) ||
        parcel.dataPosition() != parcel.dataSize()) return -EPROTO;
    auto* decoded = reinterpret_cast<const gui::WindowInfo*>(
            reinterpret_cast<const uint8_t*>(copy.get()) + wi.info_off);
    if (decoded->token != in->core.token || decoded->name != in->name ||
        !decoded->touchableRegion.isRect() ||
        decoded->touchableRegion.getBounds() != Rect(0, 0, L->w, L->h)) return -EPROTO;

    auto* tx = L->tx.get();
    L->tx.clear_state();
    in->submittedOffset = wi.info_off; // even an apply error can be ambiguous
    tx->setInputWindowInfo(L->layer, handle);
    tx->setPosition(L->layer, L->x, L->y);
    status_t st = tx->apply();
    L->tx.clear_state();
    if (st == 0) {
        if (out_tier) *out_tier = wi.tier;
        if (out_layout) *out_layout = wi.extra_bool;
    }
    return (int)st;
    } catch (...) {
        return -12;
    }
}

static int detachInput(fpsi_layer* L, fpsi_input* in) {
    if (!in) return 0;
    std::unique_ptr<fpsi_input> owner(in);
    int rc = 0;
    try {
        if (L && in->submittedOffset) {
            auto handle = new_wi_handle();
            auto* empty = reinterpret_cast<gui::WindowInfo*>(
                    reinterpret_cast<uint8_t*>(handle.get()) + in->submittedOffset);
            empty->name = in->name;
            empty->displayId = ui::LogicalDisplayId{0};
            using Config = gui::WindowInfo::InputConfig;
            empty->setInputConfig(Config::NOT_FOCUSABLE, true);
            empty->setInputConfig(Config::NOT_TOUCHABLE, true);
            empty->setInputConfig(Config::NO_INPUT_CHANNEL, true);
            auto* tx = L->tx.get();
            L->tx.clear_state();
            tx->setInputWindowInfo(L->layer, handle);
            rc = tx->apply();
            L->tx.clear_state();
        }
    } catch (...) { rc = -ENOMEM; }
    try {
        if (in->flinger && in->core.token &&
            !in->flinger->removeInputChannel(in->core.token).isOk()) return -EIO;
    } catch (...) { return -EIO; }
    return rc;
}

extern "C" void fpsi_input_close(fpsi_input* in) {
    (void)detachInput(nullptr, in);
}
#endif // !FPS_DRAW_ONLY

extern "C" __attribute__((visibility("default")))
const FpsBackend* fps_backend_v4() noexcept {
    if (!PlatformTransaction::supported()) return nullptr;
    static const FpsBackend api = {
        FPS_BACKEND_ABI, sizeof(FpsBackend),
#if defined(FPS_ANDROID17_QPR2)
        FPS_ANDROID17_QPR2_DRAW,
#elif defined(FPS_ANDROID17)
        FPS_ANDROID17_DRAW,
#elif defined(FPS_ANDROID13)
        FPS_ANDROID13_DRAW,
#elif defined(FPS_ANDROID14)
        FPS_ANDROID14_DRAW,
#elif defined(FPS_ANDROID15)
        FPS_ANDROID15_DRAW,
#elif defined(FPS_QPR2)
        FPS_QPR2_DRAW,
#elif defined(FPS_DRAW_ONLY)
        FPS_DRAW,
#else
        FPS_FULL,
#endif
        fpsi_version, fpsi_display_size, fpsi_layer_create, fpsi_layer_present,
        fpsi_layer_move, fpsi_layer_set_wake_fd, fpsi_layer_destroy,
#ifdef FPS_DRAW_ONLY
        nullptr, nullptr, nullptr,
#else
        fpsi_input_open, fpsi_layer_attach_input, fpsi_input_close,
#endif
        destroyChecked,
#ifdef FPS_DRAW_ONLY
        nullptr,
#else
        detachInput,
#endif
    };
    return &api;
}
