// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Stage B spike: BLASTBufferQueue + NDK ANativeWindow drawing (60 frames,
// changing color), parent move test. Real AOSP headers, device-verified flags.
// Run under `timeout 10` on device; on hang, debuggerd backtrace first.
#include <gui/SurfaceComposerClient.h>
#include <gui/SurfaceControl.h>
#include <gui/BLASTBufferQueue.h>
#include <gui/Surface.h>
#include <binder/ProcessState.h>
#include <utils/String8.h>
#include <android/native_window.h>
#include <cstdio>
#include <vector>
#include <string>
#include <unistd.h>
#include <csignal>
#include <unwind.h>
#include <dlfcn.h>
#include <atomic>
static std::atomic<int> g_phase{0}; // 1=loop, 2=hold-after-loop, 3=move, 4=teardown/exit
// Async-signal-safe handler: no allocation/unwinding (see m1c_input.cpp).
static void crash_handler(int sig, siginfo_t*, void*) {
    char buf[128];
    int n = snprintf(buf, sizeof(buf), "[crash] sig=%d phase=%d\n", sig, g_phase.load());
    if (n > 0) { (void)!write(2, buf, (size_t)n); }
    _exit(128 + sig);
}

using namespace android;

static_assert(sizeof(std::string) == 24, "std::string size drift");
static_assert(sizeof(std::vector<int>) == 24, "std::vector size drift");

int main() {
    struct sigaction sa{}; sa.sa_sigaction = crash_handler; sa.sa_flags = SA_SIGINFO;
    sigaction(SIGSEGV, &sa, nullptr); sigaction(SIGABRT, &sa, nullptr);
    printf("[stageB] BBQ=%zu Surface=%zu pid=%d uid=%d\n",
           sizeof(BLASTBufferQueue), sizeof(Surface), (int)getpid(), (int)getuid());
    fflush(stdout);
    ProcessState::self()->startThreadPool();
    printf("[stageB] binder thread pool started\n"); fflush(stdout);

    sp<SurfaceComposerClient> client = SurfaceComposerClient::getDefault();
    if (!client) { printf("[stageB] FAIL no client\n"); return 1; }

    // Parent container (positioned) + BLAST child (Java OverlayMain order).
    sp<SurfaceControl> parent = client->createSurface(
        String8("fps_overlay_root"), 500, 125, /*format=*/0,
        /*flags=*/0x80000 /*eFXSurfaceContainer*/);
    printf("[stageB] parent=%p id=%d\n", (void*)parent.get(), parent ? parent->getLayerId() : -1);
    fflush(stdout);
    if (!parent) { printf("[stageB] FAIL parent null\n"); return 1; }

    sp<SurfaceControl> child = client->createSurface(
        String8("fps_overlay"), 500, 125, /*format=*/0,
        /*flags=*/0, parent->getHandle());
    printf("[stageB] child=%p id=%d\n", (void*)child.get(), child ? child->getLayerId() : -1);
    fflush(stdout);
    if (!child) { printf("[stageB] FAIL child null\n"); return 1; }

    sp<BLASTBufferQueue> bbq = sp<BLASTBufferQueue>::make("fps_overlay", true);
    printf("[stageB] bbq=%p\n", (void*)bbq.get()); fflush(stdout);
    if (!bbq) { printf("[stageB] FAIL bbq null\n"); return 1; }
    bbq->update(child, 500, 125, /*TRANSLUCENT*/-3);
    printf("[stageB] bbq update done\n"); fflush(stdout);

    {
        SurfaceComposerClient::Transaction tx;
        tx.setLayer(parent, 2000000);
        tx.show(parent);
        tx.show(child);
        tx.setPosition(parent, 40.f, 300.f);
        status_t st = tx.apply();
        printf("[stageB] show apply st=%d\n", (int)st); fflush(stdout);
        if (st != 0) { printf("[stageB] FAIL apply\n"); return 1; }
    }

    printf("[stageB] calling getSurface...\n"); fflush(stdout);
    sp<Surface> surface = bbq->getSurface(false);
    printf("[stageB] surface=%p\n", (void*)surface.get()); fflush(stdout);
    if (!surface) { printf("[stageB] FAIL surface null\n"); return 1; }

    // NOTE: setBuffersGeometry removed (BBQ.update already set 500x125@TRANSLUCENT;
    // extra geometry call may disconnect/reconnect producer mid-flight).

    g_phase = 1;
    // 60 frames via C++ Surface::lock/unlockAndPost (NDK ANativeWindow_lock
    // returns -38 ENOSYS on BLAST Surface; C++ lock succeeds 500x125 stride512).
    for (int f = 0; f < 60; ++f) {
        ANativeWindow_Buffer buf{};
        ARect dirty{};
        int rc = surface->lock(&buf, &dirty);
        for (int attempt = 0; rc != 0 && attempt < 20; ++attempt) {
            usleep(50000);
            rc = surface->lock(&buf, &dirty);
        }
        if (rc != 0) { printf("[stageB] frame %d lock rc=%d FAIL after retries\n", f, rc); fflush(stdout); return 1; }
        // RGBA_8888 memory order R,G,B,A: LE uint32 for red=0xFF0000FF, blue=0xFFFF0000.
        uint32_t color = (f < 20) ? 0xFF0000FFu : (f < 40) ? 0xFF00FF00u : 0xFFFF0000u;
        for (int y = 0; y < buf.height; ++y) {
            uint32_t* row = (uint32_t*)((uint8_t*)buf.bits + (size_t)y * (size_t)buf.stride * 4);
            for (int x = 0; x < buf.width; ++x) row[x] = color;
        }
        rc = surface->unlockAndPost();
        if (rc != 0) { printf("[stageB] frame %d unlock rc=%d FAIL\n", f, rc); fflush(stdout); return 1; }
        if (f % 10 == 0 || f >= 55) {
            printf("[stageB] frame %d ok w=%d h=%d stride=%d fmt=%d\n", f, buf.width, buf.height, buf.stride, buf.format);
            fflush(stdout);
        }
        usleep(16000);
    }
    g_phase = 2;
    printf("[stageB] 60 frames done; holding 10s (blue expected at 40,300)\n"); fflush(stdout);
    sleep(10);

    g_phase = 3;
    // Move PARENT (BLAST updateDestinationFrame ignores child position).
    {
        SurfaceComposerClient::Transaction tx;
        tx.setPosition(parent, 400.f, 600.f);
        status_t st = tx.apply();
        printf("[stageB] move apply st=%d\n", (int)st); fflush(stdout);
        if (st != 0) { printf("[stageB] FAIL move\n"); return 1; }
    }
    printf("[stageB] moved; holding 12s (blue at 400,600)\n"); fflush(stdout);
    sleep(12);
    g_phase = 4;
    printf("[stageB] exiting cleanly phase=teardown\n"); fflush(stdout);
    fflush(nullptr);
    return 0;
}
