// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once

#include <android/binder_ibinder.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

enum { FPS_LISTENER_ABI = 1 };

// One handle per local android.gui.IFpsListener callback. create borrows the
// Binder and returns an owned handle or NULL. Serialize calls on the owner
// thread. Keep the same handle for removal and retries. add/remove return the
// platform status unchanged. destroy releases local references only, so the
// host must retire the registration first and tolerate late callback delivery.
typedef struct FpsListenerV1 {
    uint32_t abi;
    uint32_t size;
    void* (*create)(AIBinder* callback);
    int32_t (*add)(void* handle, int32_t task_id);
    int32_t (*remove)(void* handle);
    void (*destroy)(void* handle);
} FpsListenerV1;

const FpsListenerV1* fps_listener_v1(void);

#ifdef __cplusplus
}
#endif
