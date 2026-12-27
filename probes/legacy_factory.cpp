// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#include <cstdio>
#include "legacy_transaction.h"

extern "C" __attribute__((visibility("default"))) int fps_factory_v1() try {
    if (!PlatformTransaction::supported() || !PlatformTransaction::trial()) return 1;
    return std::printf("factory sdk=%d bytes=%zu cycles=2 destroyed=2\n", FPS_LEGACY,
                       PlatformTransaction::wireBytes()) < 0;
} catch (...) { return 1; }
