// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// M5q: a disposable process. Reuse the adapter's real factory and ownership
// protocol, but never link the drawing shim or apply a transaction.
#include <gui/SurfaceComposerClient.h>
#include <ui/DisplayState.h>
#include <cstdio>
#include <cstring>
#include <link.h>

#if !defined(__aarch64__) || !defined(FPS_DRAW_ONLY)
#error Only isolated ARM64 Android adapters are supported
#endif
#if defined(FPS_ANDROID13)
#include "android13_backend.h"
constexpr size_t bytes = fps13::wireBytes;
#else
#include "parcel_backend.h"
constexpr size_t bytes = fps_transaction::wireBytes<__ANDROID_API__>;
#endif

static int runtimeLoaded(dl_phdr_info* info, size_t, void*) {
    if (!info->dlpi_name) return 0;
    const char* slash = std::strrchr(info->dlpi_name, '/');
    const char* name = slash ? slash + 1 : info->dlpi_name;
    return !std::strcmp(name, "libart.so") || !std::strcmp(name, "libartd.so") ||
           !std::strcmp(name, "libandroid_runtime.so");
}

int main(int argc, char** argv) try {
    if (argc != 2 || std::strcmp(argv[1], "--trial")) return 2;
    if (dl_iterate_phdr(runtimeLoaded, nullptr)) return 3;
    if (!PlatformTransaction::supported()) {
        std::fprintf(stderr, "refused sdk=%d: platform or transaction markers\n", __ANDROID_API__);
        return 4;
    }
    for (int cycle = 1; cycle <= 2; ++cycle) {
        // init checks the input, both encodings, clear and (on SDK 34/35)
        // the reconstructed ID. Scope exit dispatches the virtual destructor.
        PlatformTransaction transaction;
        if (!transaction.init()) {
            std::fprintf(stderr, "factory rejected sdk=%d cycle=%d\n", __ANDROID_API__, cycle);
            return 5;
        }
    }
    if (dl_iterate_phdr(runtimeLoaded, nullptr)) return 3;
    // The runner must additionally observe a clean exit (global teardown).
    std::printf("factory sdk=%d bytes=%zu cycles=2 destroyed=2\n", __ANDROID_API__, bytes);
    return std::fflush(stdout) == 0 ? 0 : 6;
} catch (...) {
    std::fputs("factory exception\n", stderr);
    return 7;
}
