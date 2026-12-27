// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once
#include "fps_shim.h"
#include <stdint.h>

// The only dynamic export is fps_backend_v4(). Its return value and code are
// borrowed for process lifetime. The host never unloads a backend: release
// callbacks may still run after destroy. Strings and pixels are borrowed only
// for a call. Return each opaque handle once to its matching close/destroy in
// this same table. See fps_shim.h for threading, wake and channel FD lifetimes.
// Android 11–15 and 17 are reserved for isolated builds, outside the package.
enum { FPS_BACKEND_ABI = 4, FPS_FULL = 1, FPS_DRAW = 2, FPS_QPR2_DRAW = 4,
       FPS_ANDROID15_DRAW = 8, FPS_ANDROID14_DRAW = 16, FPS_ANDROID13_DRAW = 32,
       FPS_ANDROID17_DRAW = 64, FPS_ANDROID17_QPR2_DRAW = 128,
       FPS_ANDROID11_DRAW = 256, FPS_ANDROID12_DRAW = 512, FPS_ANDROID12L_DRAW = 1024 };
typedef struct {
    uint32_t abi, size, variant;
    __typeof__(&fpsi_version) version;
    __typeof__(&fpsi_display_size) display_size;
    __typeof__(&fpsi_layer_create) create;
    __typeof__(&fpsi_layer_present) present;
    __typeof__(&fpsi_layer_move) move;
    __typeof__(&fpsi_layer_set_wake_fd) set_wake_fd;
    __typeof__(&fpsi_layer_destroy) destroy;
    // All three are null in the graphics-only variant.
    __typeof__(&fpsi_input_open) input_open;
    __typeof__(&fpsi_layer_attach_input) attach;
    __typeof__(&fpsi_input_close) input_close;
    // Required by the current host: consume the layer, wait for all
    // releases and fences with a bounded deadline, and report errors.
    int (*destroy_checked)(fpsi_layer*);
    // Full variant only. Consume input; clear any submitted touch region
    // and check removeInputChannel. The layer is still owned by the caller.
    int (*detach_input)(fpsi_layer*, fpsi_input*);
} FpsBackend;
