// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once
#include "fps_backend.h"
#include <stdbool.h>
#include <stddef.h>

// Capability registry v1. The ID is a single bit, not a mask supplied by a
// caller. FPSPACK2 carries the entire inventory, but only eligible entries
// may run a graphics trial or appear in the smaller FPSPACK1.
enum { FPS_REGISTRY_VERSION = 1, FPS_REGISTRY_CAPACITY = 16,
       FPS_ANDROID12_LISTENER = 2048, FPS_ANDROID12L_LISTENER = 4096 };
typedef struct {
    unsigned id, abi, sdk, minor;
    bool input, eligible;
    const char *soname;
} FpsModule;

static const FpsModule fps_modules[] = {
    {FPS_FULL,                4, 36, 0, true,  true,  "libfps_full_v4.so"},
    {FPS_DRAW,                4, 36, 0, false, true,  "libfps_draw_v4.so"},
    {FPS_QPR2_DRAW,           4, 36, 1, false, true,  "libfps_qpr2_v4.so"},
    {FPS_ANDROID15_DRAW,      4, 35, 0, false, false, "libfps_android15_v4.so"},
    {FPS_ANDROID14_DRAW,      4, 34, 0, false, false, "libfps_android14_v4.so"},
    {FPS_ANDROID13_DRAW,      4, 33, 0, false, false, "libfps_android13_v4.so"},
    {FPS_ANDROID17_DRAW,      4, 37, 0, false, false, "libfps_android17_v4.so"},
    {FPS_ANDROID17_QPR2_DRAW, 4, 37, 2, false, false, "libfps_android17_qpr2_v4.so"},
    {FPS_ANDROID11_DRAW,      4, 30, 0, false, false, "libfps_android11_v4.so"},
    {FPS_ANDROID12_DRAW,      4, 31, 0, false, false, "libfps_android12_v4.so"},
    {FPS_ANDROID12L_DRAW,     4, 32, 0, false, false, "libfps_android12l_v4.so"},
    {FPS_ANDROID12_LISTENER,  1, 31, 0, false, false, "libfps_listener_v1.so"},
    {FPS_ANDROID12L_LISTENER, 1, 32, 0, false, false, "libfps_listener_v1.so"},
};
#define FPS_MODULE_COUNT (sizeof(fps_modules) / sizeof(fps_modules[0]))
_Static_assert(FPS_MODULE_COUNT <= FPS_REGISTRY_CAPACITY, "registry overflow");

static inline const FpsModule *fps_graphics(unsigned id) {
    for (size_t i = 0; i < FPS_MODULE_COUNT; ++i) {
        const FpsModule *m = &fps_modules[i];
        if (m->id == id && m->eligible && m->abi == FPS_BACKEND_ABI) return m;
    }
    return NULL;
}

static inline const char *fps_graphics_soname(unsigned id) {
    const FpsModule *m = fps_graphics(id);
    return m ? m->soname : NULL;
}
