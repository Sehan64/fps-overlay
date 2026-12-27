// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// M1c probe: Approach-3 layer + real InputChannel + WindowInfo attach + drag.
// Headers: NDK36 libc++ (__1 override) + generated android/gui+android/os AIDL
// (real generated, stubs replaced) + vendored AOSP android16 gui/ui/binder.
#include <gui/SurfaceComposerClient.h>
#include <gui/SurfaceControl.h>
#include <gui/WindowInfo.h>
#include <ui/GraphicBuffer.h>
#include <ui/Region.h>
#include <ui/DisplayState.h>
#include <binder/ProcessState.h>
#include <binder/IServiceManager.h>
#include <binder/Parcel.h>
#include <android/os/IInputFlinger.h>
#include <android/os/InputChannelCore.h>
#include <utils/String8.h>
#include <utils/String16.h>
#include <csignal>
#include <unwind.h>
#include <dlfcn.h>
#include <atomic>
#include <cerrno>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <functional>
#include <optional>
#include <poll.h>
#include <sys/socket.h>
#include <sys/system_properties.h>
#include <cstdlib>
#include <unistd.h>
#include <vector>

using namespace android;

static std::atomic<int> g_phase{0};
static volatile sig_atomic_t g_stop = 0;
// Async-signal-safe handler: no allocation, no unwinding/backtrace (the old
// std::vector + _Unwind_Backtrace here could deadlock/corrupt the heap
// precisely during a crash). One formatted line + _exit; use debuggerd /
// tombstones for stack traces. Probe-only code: never copy into the shim.
static void crash_handler(int sig, siginfo_t*, void*) {
    char buf[128];
    int n = snprintf(buf, sizeof(buf), "[crash] sig=%d phase=%d\n", sig, g_phase.load());
    if (n > 0) { (void)!write(2, buf, (size_t)n); }
    _exit(128 + sig);
}
static void on_stop(int) { g_stop = 1; }

static_assert(sizeof(std::string) == 24, "std::string size drift");
static_assert(sizeof(std::vector<int>) == 24, "std::vector size drift");
static_assert(sizeof(std::optional<int>) == 8, "optional size drift");
static_assert(sizeof(std::function<void(int)>) == 48, "function size drift");
static_assert(sizeof(gui::InputApplicationInfo) == 48, "InputApplicationInfo layout (vptr+token+string+int64)");

static std::atomic<bool> g_free[3] = {true, true, true};

// Logical display size (rotated space). Queried via SurfaceComposerClient
// getDisplayState; refreshed at startup and on every touch DOWN (M1e follow-up:
// portrait y=2000 is off-screen in landscape, so clamp bounds must re-read).
static float g_dispW = 1224.f, g_dispH = 2720.f;
static int g_orientation = 0; // ui::Rotation: 0,1(90),2(180),3(270); refreshed with size
static bool refreshDisplaySize(const char* tag) {
    auto ids = SurfaceComposerClient::getPhysicalDisplayIds();
    if (ids.empty()) { printf("[m1c] %s display query: no ids\n", tag); fflush(stdout); return false; }
    sp<IBinder> tok = SurfaceComposerClient::getPhysicalDisplayToken(ids[0]);
    ui::DisplayState ds{};
    status_t st = SurfaceComposerClient::getDisplayState(tok, &ds);
    if (st != 0) { printf("[m1c] %s display query st=%d\n", tag, (int)st); fflush(stdout); return false; }
    g_dispW = (float)ds.layerStackSpaceRect.width;
    g_dispH = (float)ds.layerStackSpaceRect.height;
    g_orientation = (int)ds.orientation;
    printf("[m1c] %s displaySize=%dx%d orientation=%d\n", tag,
           ds.layerStackSpaceRect.width, ds.layerStackSpaceRect.height, (int)ds.orientation);
    fflush(stdout);
    return true;
}

static void send_ack(int fd, uint32_t seq, bool handled) {
    uint8_t msg[24]; memset(msg, 0, sizeof(msg));
    uint32_t type = 2; // FINISHED
    memcpy(msg, &type, 4); memcpy(msg + 4, &seq, 4);
    msg[8] = handled ? 1 : 0;
    struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts);
    int64_t consumeNs = (int64_t)ts.tv_sec * 1000000000LL + ts.tv_nsec;
    memcpy(msg + 16, &consumeNs, 8);
    ssize_t sent = 0;
    for (int attempt = 0; attempt < 20 && sent < (ssize_t)sizeof(msg); ++attempt) {
        ssize_t r = ::send(fd, msg + sent, sizeof(msg) - sent, MSG_DONTWAIT);
        if (r > 0) { sent += r; continue; }
        if (r < 0 && (errno == EAGAIN || errno == EWOULDBLOCK)) {
            struct pollfd p{fd, POLLOUT, 0};
            if (::poll(&p, 1, 50) <= 0) break;
            continue;
        }
        break;
    }
}

// Fingerprint guard (degrade, not refuse): WindowInfo vendor pad is
// fingerprint-specific; on mismatch skip ONLY input attach, still draw.
static const char* kKnownFingerprint =
    "Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys";
static bool fingerprint_ok(char* out, size_t cap) {
    char buf[PROP_VALUE_MAX]; buf[0] = 0;
    __system_property_get("ro.build.fingerprint", buf);
    if (out && cap) snprintf(out, cap, "%s", buf);
    if (getenv("FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH")) return false;
    return strcmp(buf, kKnownFingerprint) == 0;
}

static void save_packet(const char* path, const uint8_t* pkt, ssize_t n) {
    int fd = ::open(path, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd < 0) return;
    ssize_t off = 0;
    while (off < n) { ssize_t w = ::write(fd, pkt + off, n - off); if (w <= 0) break; off += w; }
    ::close(fd);
    fprintf(stderr, "[m1c] saved fixture %s (%zd bytes)\n", path, n); fflush(stderr);
}

int main() {
    struct sigaction sa{}; sa.sa_sigaction = crash_handler; sa.sa_flags = SA_SIGINFO;
    sigaction(SIGSEGV, &sa, nullptr); sigaction(SIGABRT, &sa, nullptr);
    struct sigaction ta{}; ta.sa_handler = on_stop; sigaction(SIGTERM, &ta, nullptr); sigaction(SIGINT, &ta, nullptr);

    printf("[m1c] sizeof(WindowInfo)=%zu sizeof(InputApplicationInfo)=%zu sizeof(WindowInfoHandle)=%zu\n",
           sizeof(gui::WindowInfo), sizeof(gui::InputApplicationInfo), sizeof(gui::WindowInfoHandle));
    printf("[m1c] pid=%d uid=%d headers=NDK36-libcxx+generated-AIDL\n", (int)getpid(), (int)getuid());
    fflush(stdout);

    ProcessState::self()->startThreadPool();
    printf("[m1c] binder thread pool started\n"); fflush(stdout);

    sp<SurfaceComposerClient> client = SurfaceComposerClient::getDefault();
    if (!client) { printf("[m1c] FAIL no client\n"); return 1; }
    refreshDisplaySize("startup");

    sp<SurfaceControl> layer = client->createSurface(
        String8("fps_overlay"), 500, 125, /*format=*/1,
        /*flags=*/0x40000 /*eFXSurfaceBufferState*/);
    printf("[m1c] layer=%p id=%d\n", (void*)layer.get(), layer ? layer->getLayerId() : -1);
    fflush(stdout);
    if (!layer) { printf("[m1c] FAIL layer null\n"); return 1; }

    constexpr uint32_t W = 500, H = 125;
    constexpr uint64_t USAGE = GraphicBuffer::USAGE_SW_WRITE_OFTEN | GraphicBuffer::USAGE_HW_COMPOSER | GraphicBuffer::USAGE_HW_TEXTURE;
    sp<GraphicBuffer> bufs[3];
    for (int i = 0; i < 3; ++i) {
        bufs[i] = sp<GraphicBuffer>::make(W, H, PIXEL_FORMAT_RGBA_8888, 1, USAGE, "fps_overlay");
        status_t ic = bufs[i] ? bufs[i]->initCheck() : (status_t)-1;
        printf("[m1c] buf%d initCheck=%d stride=%u\n", i, (int)ic, bufs[i] ? bufs[i]->getStride() : 0);
        fflush(stdout);
        if (!bufs[i] || ic != 0) { printf("[m1c] FAIL buf %d\n", i); return 1; }
    }

    auto present_frame = [&](int idx, uint64_t frameNo, float px, float py, const sp<gui::WindowInfoHandle>& handle) -> int {
        void* bits = nullptr;
        status_t lrc = bufs[idx]->lock(GraphicBuffer::USAGE_SW_WRITE_OFTEN, &bits);
        if (lrc != 0) return (int)lrc;
        uint32_t stride = bufs[idx]->getStride();
        for (uint32_t y = 0; y < H; ++y) {
            uint32_t* row = (uint32_t*)((uint8_t*)bits + (size_t)y * stride * 4);
            for (uint32_t x = 0; x < W; ++x) row[x] = 0xFFFF0000u; // blue RGBA LE
        }
        bufs[idx]->unlock();
        auto cb = [idx](const ReleaseCallbackId&, const sp<Fence>&, std::optional<uint32_t>) { g_free[idx] = true; };
        ReleaseBufferCallback rcb = [cb](const ReleaseCallbackId& id, const sp<Fence>& fence,
                                         std::optional<uint32_t> n) { cb(id, fence, n); };
        SurfaceComposerClient::Transaction tx;
        tx.setLayer(layer, 2000000);
        tx.show(layer);
        tx.setPosition(layer, px, py);
        tx.setBufferCrop(layer, Rect(0, 0, (int32_t)W, (int32_t)H));
        tx.setDataspace(layer, ui::Dataspace::V0_SRGB);
        tx.setBuffer(layer, bufs[idx], std::nullopt, frameNo, 0, rcb);
        if (handle) tx.setInputWindowInfo(layer, handle);
        return (int)tx.apply();
    };

    // First frame without input (visible blue).
    g_free[0] = false;
    int rc0 = present_frame(0, 1, 40.f, 300.f, nullptr);
    printf("[m1c] first present rc=%d\n", rc0); fflush(stdout);
    if (rc0 != 0) { printf("[m1c] FAIL first present\n"); return 1; }

    // Fingerprint guard: mismatch -> draw-only (skip input attach, log clearly).
    {
        char fp[256];
        bool ok = fingerprint_ok(fp, sizeof(fp));
        printf("[m1c] fingerprint=%s known-good=%d\n", fp, (int)ok); fflush(stdout);
        if (!ok) {
            printf("[m1c] WARN fingerprint mismatch: drawing overlay only, SKIPPING input attach\n");
            fflush(stdout);
            g_phase = 2;
            for (int i = 0; i < 40; ++i) { // ~20s draw-only hold
                int idx = -1;
                for (int j = 0; j < 3; ++j) if (g_free[j].load()) { idx = j; break; }
                if (idx >= 0) {
                    g_free[idx] = false;
                    present_frame(idx, 100 + i, 40.f, 300.f, nullptr);
                }
                usleep(500000);
                if (g_stop) break;
            }
            printf("[m1c] draw-only hold done (no input channel created)\n"); fflush(stdout);
            return 0;
        }
    }

    // --- InputChannel via generated BpInputFlinger ---
    sp<IServiceManager> sm = defaultServiceManager();
    sp<IBinder> flingerBinder = sm ? sm->checkService(String16(u"inputflinger")) : nullptr;
    printf("[m1c] inputflinger binder=%p\n", (void*)flingerBinder.get()); fflush(stdout);
    if (!flingerBinder) { printf("[m1c] FAIL no inputflinger service\n"); return 1; }
    sp<os::IInputFlinger> flinger = interface_cast<os::IInputFlinger>(flingerBinder);
    os::InputChannelCore core;
    binder::Status st = flinger->createInputChannel("fps_overlay", &core);
    printf("[m1c] createInputChannel ok=%d status=%d name=%s fd=%d token=%p\n",
           (int)st.isOk(), 0, core.name.c_str(), core.fd.get(), (void*)core.token.get());
    fflush(stdout);
    if (!st.isOk() || core.fd.get() < 0 || !core.token) { printf("[m1c] FAIL createInputChannel\n"); return 1; }
    int ifd = core.fd.get();
    int flags = fcntl(ifd, F_GETFL, 0);
    fcntl(ifd, F_SETFL, flags | O_NONBLOCK);
    printf("[m1c] channel fd=%d nonblock set\n", ifd); fflush(stdout);

    // --- WindowInfo attach ---
    auto handle = sp<gui::WindowInfoHandle>::make();
    gui::WindowInfo* info = handle->editInfo();
    info->token = core.token;
    info->name = "fps_overlay";
    info->dispatchingTimeout = std::chrono::seconds(5);
    info->alpha = 1.0f;
    info->globalScaleFactor = 1.0f;
    info->touchOcclusionMode = gui::TouchOcclusionMode::BLOCK_UNTRUSTED;
    info->ownerPid = gui::Pid{(pid_t)getpid()};
    info->ownerUid = gui::Uid{(uid_t)getuid()};
    info->packageName = "com.xarena.fpsoverlay";
    info->setInputConfig(gui::WindowInfo::InputConfig::NOT_FOCUSABLE, true);
    info->displayId = ui::LogicalDisplayId{0};
    info->applicationInfo.token = nullptr;
    info->applicationInfo.name = "";
    info->applicationInfo.dispatchingTimeoutMillis = 5000;
    info->layoutParamsType = static_cast<gui::WindowInfo::Type>(2038);
    info->layoutParamsFlags = ftl::Flags<gui::WindowInfo::Flag>(
        static_cast<gui::WindowInfo::Flag>(8 | 32 | 512));
    info->addTouchableRegion(Rect(0, 0, (int32_t)W, (int32_t)H));
    printf("[m1c] WindowInfo ready name=%s touchOccl=%d pid=%d uid=%d\n",
           info->name.c_str(), (int)info->touchOcclusionMode, (int)info->ownerPid.val(), (int)info->ownerUid.val());
    fflush(stdout);

    g_phase = 1;
    g_free[1] = false;
    int rc1 = present_frame(1, 2, 40.f, 300.f, handle);
    printf("[m1c] attach present rc=%d\n", rc1); fflush(stdout);
    if (rc1 != 0) { printf("[m1c] FAIL attach apply\n"); return 1; }
    printf("[m1c] input attached; polling 75s for swipe (adb shell input swipe ...)\n"); fflush(stdout);

    // --- Poll/drag loop ---
    float posX = 40.f, posY = 300.f;
    float downX = 0, downY = 0, startX = 0, startY = 0;
    bool dragging = false, moved = false;
    int64_t lastPresentMs = 0;
    uint64_t frameNo = 2;
    auto now_ms = []() {
        struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts);
        return (int64_t)ts.tv_sec * 1000 + ts.tv_nsec / 1000000;
    };
    uint8_t packet[4096];
    int64_t deadline = now_ms() + 75000;
    while (!g_stop && now_ms() < deadline) {
        struct pollfd p{ ifd, POLLIN, 0 };
        int pr = ::poll(&p, 1, 50);
        if (pr > 0 && (p.revents & (POLLHUP | POLLERR))) {
            printf("[m1c] POLLHUP/POLLERR revents=0x%x seq-channel closed; clean exit\n", p.revents);
            fflush(stdout);
            break;
        }
        if (pr > 0 && (p.revents & POLLIN)) {
            ssize_t n = ::recv(ifd, packet, sizeof(packet), MSG_DONTWAIT);
            if (n >= 8) {
                uint32_t type, seq;
                memcpy(&type, packet, 4); memcpy(&seq, packet + 4, 4);
                bool handled = false;
                if (type == 1) { // MOTION
                    int32_t action = 0;
                    if (n >= 8 + 68) memcpy(&action, packet + 8 + 60, 4);
                    int masked = action & 0xff;
                    // Pointer 0: device wire layout (measured): fixed part 176B,
                    // Pointer@packet+184: props(id,tool), coords bits@+8 (reversed
                    // axis bits: axis a at bit 63-a, per libinput set/getAxisValue
                    // disasm), values@+16 packed in axis order.
                    float px = 0, py = 0; int32_t pid0 = -1;
                    const uint8_t* ptr0 = packet + 8 + 176;
                    if (n >= (ssize_t)(ptr0 - packet) + 16) {
                        memcpy(&pid0, ptr0, 4);
                        uint64_t bits = 0; memcpy(&bits, ptr0 + 8, 8);
                        const float* vals = (const float*)(ptr0 + 16);
                        // Floats actually present in the received datagram:
                        // idx must stay within n (never read stale buffer bytes).
                        const size_t navals = ((size_t)n > (size_t)((ptr0 + 16) - packet))
                            ? (size_t)(n - (ptr0 + 16 - packet)) / sizeof(float) : 0;
                        auto getAxis = [&](int axis) -> float {
                            if (axis < 0 || axis > 63) return 0.f;
                            if (!(bits & (1ULL << (63 - axis)))) return 0.f;
                            uint64_t below = (axis == 0) ? 0 : (bits & ~(-1ULL >> axis));
                            int idx = __builtin_popcountll(below);
                            if (idx < 0 || (size_t)idx >= navals) return 0.f;
                            return vals[idx];
                        };
                        px = getAxis(0); py = getAxis(1);
                        // Packet coords are PHYSICAL panel space. Convert with the
                        // packet's OWN raw transform (body+136: dsdxRaw,dtdxRaw,
                        // dtdyRaw,dsdyRaw,txRaw,tyRaw) — handles all orientations,
                        // no table, consistent mid-gesture. Display-size query
                        // (g_dispW/H) is still used for clamping only.
                        {
                            float m[6];
                            memcpy(m, packet + 8 + 136, sizeof(m));
                            float lx = m[0] * px + m[1] * py + m[4];
                            float ly = m[2] * px + m[3] * py + m[5];
                            if (masked == 0) {
                                printf("[m1c] rawTransform dsdx=%.1f dtdx=%.1f dtdy=%.1f dsdy=%.1f tx=%.1f ty=%.1f phys=(%.1f,%.1f) logical=(%.1f,%.1f)\n",
                                       m[0], m[1], m[2], m[3], m[4], m[5], px, py, lx, ly);
                                fflush(stdout);
                            }
                            px = lx; py = ly;
                        }
                    }
                    printf("[m1c] MOTION action=%d pid=%d x=%.1f y=%.1f seq=%u n=%zd\n",
                           masked, pid0, px, py, seq, n); fflush(stdout);
                    static bool savedDown = false, savedMove = false, savedUp = false;
                    if (masked == 0 && !savedDown) { save_packet("/data/local/tmp/fix_down.bin", packet, n); savedDown = true; }
                    if (masked == 2 && !savedMove && px >= 390.f && px <= 410.f) { save_packet("/data/local/tmp/fix_move.bin", packet, n); savedMove = true; }
                    if (masked == 1 && !savedUp) { save_packet("/data/local/tmp/fix_up.bin", packet, n); savedUp = true; }
                    handled = true;
                    if (masked == 0) { // DOWN
                        refreshDisplaySize("down");
                        downX = px; downY = py; startX = posX; startY = posY;
                        dragging = true; moved = false;
                    } else if (masked == 2 && dragging) { // MOVE
                        float dx = px - downX, dy = py - downY;
                        if (!moved && std::hypot(dx, dy) < 48.f) {
                            // below slop: consume silently
                        } else {
                            if (!moved) { moved = true; printf("[m1c] drag start\n"); fflush(stdout); }
                            float nx = startX + dx, ny = startY + dy;
                            if (nx < 0) nx = 0; if (ny < 0) ny = 0;
                            if (nx > g_dispW - (float)W) nx = g_dispW - (float)W;
                            if (ny > g_dispH - (float)H) ny = g_dispH - (float)H;
                            posX = nx; posY = ny;
                            SurfaceComposerClient::Transaction tx;
                            tx.setPosition(layer, posX, posY);
                            status_t mst = tx.apply();
                            printf("[m1c] MOVE pos=(%.1f,%.1f) apply=%d\n", posX, posY, (int)mst); fflush(stdout);
                        }
                    } else if (masked == 1 || masked == 3) { // UP/CANCEL
                        if (dragging) {
                            printf("[m1c] %s final pos=(%.1f,%.1f) moved=%d\n",
                                   masked == 1 ? "UP" : "CANCEL", posX, posY, (int)moved); fflush(stdout);
                        }
                        dragging = false; moved = false;
                    }
                }
                if (seq != 0) send_ack(ifd, seq, handled);
            } else if (n < 0 && errno != EAGAIN && errno != EWOULDBLOCK) {
                printf("[m1c] recv err=%d %s\n", errno, strerror(errno)); fflush(stdout);
                sleep(1);
            }
        }
        // periodic re-present to keep blue visible during drag test
        if (now_ms() - lastPresentMs >= 500) {
            lastPresentMs = now_ms();
            int idx = -1;
            for (int i = 0; i < 3; ++i) if (g_free[i].load()) { idx = i; break; }
            if (idx >= 0) {
                g_free[idx] = false;
                int r = present_frame(idx, ++frameNo, posX, posY, handle);
                if (r != 0) printf("[m1c] periodic present rc=%d\n", r);
                fflush(stdout);
            }
        }
    }
    g_phase = 4;
    printf("[m1c] exiting final pos=(%.1f,%.1f)\n", posX, posY); fflush(stdout);
    flinger->removeInputChannel(core.token);
    return 0;
}
