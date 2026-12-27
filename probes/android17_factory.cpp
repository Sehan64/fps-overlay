// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Loaded in a watched child before allowing a separate child to submit frames.
#include <cstdio>
#include <gui/SurfaceComposerClient.h>
#include "android17_transaction.h"

extern "C" int fps_factory_v1() {
    try {
        if (!PlatformTransaction::supported() || !PlatformTransaction::trial()) return 1;
#ifdef FPS_ANDROID17_QPR2
        constexpr auto sdk = "37.2";
#else
        constexpr auto sdk = "37.0";
#endif
        return std::printf("factory sdk=%s bytes=%zu oopr=%d cycles=2 destroyed=2\n", sdk,
                           PlatformTransaction::wireBytes(), int(PlatformTransaction::oopr())) < 0;
    } catch (...) {
        return 1;
    }
}
