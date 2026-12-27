// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Approach 3: GraphicBuffer + Transaction::setBuffer (no BLAST/Surface).
// Single layer test (no parent/child): setPosition directly.
// 3-buffer rotation; write only when release flag set; skip frame if none free.
// Headers: NDK36 libc++ (namespace flipped __1) + vendored AOSP android16 gui/ui.
// Record headers in use: NDK r30 libc++ + ndk-override __config_site (__1).
#include <gui/SurfaceComposerClient.h>
#include <gui/SurfaceControl.h>
#include <ui/GraphicBuffer.h>
#include <binder/ProcessState.h>
#include <utils/String8.h>
#include <csignal>
#include <unwind.h>
#include <dlfcn.h>
#include <atomic>
#include <cstdio>
#include <cstring>
#include <functional>
#include <optional>
#include <unistd.h>
#include <vector>

using namespace android;

static std::atomic<int> g_phase{0};
// Async-signal-safe handler: no allocation/unwinding (see m1c_input.cpp).
static void crash_handler(int sig, siginfo_t*, void*) {
    char buf[128];
    int n = snprintf(buf, sizeof(buf), "[crash] sig=%d phase=%d\n", sig, g_phase.load());
    if (n > 0) { (void)!write(2, buf, (size_t)n); }
    _exit(128 + sig);
}

static_assert(sizeof(std::string) == 24, "std::string size drift");
static_assert(sizeof(std::vector<int>) == 24, "std::vector size drift");
static_assert(sizeof(std::optional<int>) == 8, "optional size drift");
static_assert(sizeof(std::function<void(int)>) == 48, "function size drift"); // measured NDK36

static std::atomic<bool> g_free[3] = {true, true, true};

int main() {
    struct sigaction sa{}; sa.sa_sigaction = crash_handler; sa.sa_flags = SA_SIGINFO;
    sigaction(SIGSEGV, &sa, nullptr); sigaction(SIGABRT, &sa, nullptr);

    printf("[approach3] sizeof(function)=%zu sizeof(optional<int>)=%zu sizeof(string)=%zu sizeof(vector)=%zu sizeof(unordered_map)=%zu\n",
           sizeof(std::function<void(int)>), sizeof(std::optional<int>), sizeof(std::string),
           sizeof(std::vector<int>), sizeof(std::unordered_map<uint32_t, std::vector<unsigned char>>));
    printf("[approach3] pid=%d uid=%d headers=NDK36-libcxx+ndk-override-__1\n", (int)getpid(), (int)getuid());
    fflush(stdout);

    g_phase = 0;
    ProcessState::self()->startThreadPool();
    printf("[approach3] binder thread pool started\n"); fflush(stdout);

    sp<SurfaceComposerClient> client = SurfaceComposerClient::getDefault();
    if (!client) { printf("[approach3] FAIL no client\n"); return 1; }

    // Single BUFFER_STATE layer (no parent): eFXSurfaceBufferState.
    sp<SurfaceControl> layer = client->createSurface(
        String8("fps_overlay_a3"), 500, 125, /*format=*/1 /*RGBA_8888*/,
        /*flags=*/0x40000 /*eFXSurfaceBufferState*/);
    printf("[approach3] layer=%p id=%d\n", (void*)layer.get(), layer ? layer->getLayerId() : -1);
    fflush(stdout);
    if (!layer) { printf("[approach3] FAIL layer null\n"); return 1; }

    {
        SurfaceComposerClient::Transaction tx;
        tx.setLayer(layer, 2000000);
        tx.show(layer);
        tx.setPosition(layer, 40.f, 300.f);
        tx.setBufferCrop(layer, Rect(0, 0, 500, 125));
        tx.setDataspace(layer, ui::Dataspace::V0_SRGB);
        status_t st = tx.apply();
        printf("[approach3] show apply st=%d\n", (int)st); fflush(stdout);
        if (st != 0) { printf("[approach3] FAIL apply\n"); return 1; }
    }

    constexpr uint32_t W = 500, H = 125;
    constexpr uint64_t USAGE = GraphicBuffer::USAGE_SW_WRITE_OFTEN | GraphicBuffer::USAGE_HW_COMPOSER | GraphicBuffer::USAGE_HW_TEXTURE;
    sp<GraphicBuffer> bufs[3];
    for (int i = 0; i < 3; ++i) {
        bufs[i] = sp<GraphicBuffer>::make(W, H, PIXEL_FORMAT_RGBA_8888, 1, USAGE, "fps_overlay_a3");
        status_t ic = bufs[i] ? bufs[i]->initCheck() : (status_t)-1;
        printf("[approach3] buf%d=%p initCheck=%d stride=%u fmt=%d\n", i, (void*)bufs[i].get(), (int)ic,
               bufs[i] ? bufs[i]->getStride() : 0, bufs[i] ? (int)bufs[i]->format : -1);
        fflush(stdout);
        if (!bufs[i] || ic != 0) { printf("[approach3] FAIL buf %d\n", i); return 1; }
    }

    g_phase = 1;
    int presented = 0, skipped = 0;
    uint64_t frameNo = 0;
    for (int f = 0; f < 60; ++f) {
        int idx = -1;
        for (int i = 0; i < 3; ++i) if (g_free[i].load()) { idx = i; break; }
        if (idx < 0) { skipped++; usleep(16000); continue; }
        g_free[idx] = false;
        void* bits = nullptr;
        status_t lrc = bufs[idx]->lock(GraphicBuffer::USAGE_SW_WRITE_OFTEN, &bits);
        if (lrc != 0) { printf("[approach3] frame %d lock rc=%d FAIL\n", f, (int)lrc); fflush(stdout); return 1; }
        uint32_t stride = bufs[idx]->getStride();
        uint32_t color = (f < 20) ? 0xFF0000FFu : (f < 40) ? 0xFF00FF00u : 0xFFFF0000u; // R,G,B in RGBA LE
        for (uint32_t y = 0; y < H; ++y) {
            uint32_t* row = (uint32_t*)((uint8_t*)bits + (size_t)y * stride * 4);
            for (uint32_t x = 0; x < W; ++x) row[x] = color;
        }
        bufs[idx]->unlock();

        auto cb = [idx](const ReleaseCallbackId&, const sp<Fence>&, std::optional<uint32_t>) {
            g_free[idx] = true;
        };
        // Captureless-equivalent: idx captured by value only (no sp/wp).
        ReleaseBufferCallback rcb = [cb](const ReleaseCallbackId& id, const sp<Fence>& fence,
                                         std::optional<uint32_t> n) { cb(id, fence, n); };
        SurfaceComposerClient::Transaction tx;
        tx.setBuffer(layer, bufs[idx], std::nullopt, ++frameNo, 0, rcb);
        tx.setPosition(layer, 40.f, 300.f);
        status_t st = tx.apply();
        if (st != 0) { printf("[approach3] frame %d setBuffer apply rc=%d FAIL\n", f, (int)st); fflush(stdout); return 1; }
        presented++;
        if (f % 10 == 0 || f >= 55) {
            printf("[approach3] frame %d presented=%d idx=%d stride=%u\n", f, presented, idx, stride);
            fflush(stdout);
        }
        usleep(16000);
    }
    printf("[approach3] loop done presented=%d skipped=%d\n", presented, skipped); fflush(stdout);

    g_phase = 2;
    printf("[approach3] holding 300s (blue at 40,300) pid=%d\n", (int)getpid()); fflush(stdout);
    sleep(300);

    g_phase = 3;
    {
        SurfaceComposerClient::Transaction tx;
        tx.setPosition(layer, 400.f, 600.f);
        status_t st = tx.apply();
        printf("[approach3] move apply st=%d\n", (int)st); fflush(stdout);
        if (st != 0) { printf("[approach3] FAIL move\n"); return 1; }
    }
    printf("[approach3] moved; holding 12s (blue at 400,600)\n"); fflush(stdout);
    sleep(12);

    g_phase = 4;
    printf("[approach3] exiting cleanly\n"); fflush(stdout);
    return 0;
}
