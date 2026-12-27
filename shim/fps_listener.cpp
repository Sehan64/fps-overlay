// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#include "fps_listener.h"

#include <android/gui/IFpsListener.h>
#include <binder/IInterface.h>
#include <gui/SurfaceComposerClient.h>

#include <cerrno>
#include <cstring>
#include <utility>

// Platform-only C++ bridge from android/binder_libbinder.h. Both API 31
// and 32 expose this in LIBBINDER_NDK_PLATFORM, outside the public NDK.
android::sp<android::IBinder> AIBinder_toPlatformBinder(AIBinder*);

namespace {
using android::IInterface;
using android::SurfaceComposerClient;
using android::gui::IFpsListener;
using Listener = android::sp<IFpsListener>;

static_assert(sizeof(Listener) == 8 && alignof(Listener) == 8);
static_assert(sizeof(FpsListenerV1) == 40);

void* create(AIBinder* callback) noexcept {
    if (!callback || AIBinder_isRemote(callback)) return nullptr;
    const auto* cls = AIBinder_getClass(callback);
    const char* descriptor = cls ? AIBinder_Class_getDescriptor(cls) : nullptr;
    if (!descriptor || std::strcmp(descriptor, "android.gui.IFpsListener")) return nullptr;
    try {
        // libgui constructs its own interface proxy. SurfaceFlinger keys
        // registration and removal by the underlying Binder's identity.
        auto binder = AIBinder_toPlatformBinder(callback);
        if (!binder) return nullptr;
        auto listener = IFpsListener::asInterface(binder);
        if (!listener || IInterface::asBinder(listener) != binder) return nullptr;
        return new Listener(std::move(listener));
    } catch (...) {
        return nullptr;
    }
}

int32_t add(void* handle, int32_t task_id) noexcept {
    if (!handle || task_id <= 0) return -EINVAL;
    try {
        return SurfaceComposerClient::addFpsListener(task_id, *static_cast<Listener*>(handle));
    } catch (...) {
        return -EIO;
    }
}

int32_t remove_listener(void* handle) noexcept {
    if (!handle) return -EINVAL;
    try {
        return SurfaceComposerClient::removeFpsListener(*static_cast<Listener*>(handle));
    } catch (...) {
        return -EIO;
    }
}

void destroy(void* handle) noexcept {
    delete static_cast<Listener*>(handle);
}

constexpr FpsListenerV1 table = {
    FPS_LISTENER_ABI, sizeof(FpsListenerV1), create, add, remove_listener, destroy,
};
} // namespace

extern "C" __attribute__((visibility("default"))) const FpsListenerV1* fps_listener_v1(void) {
    return &table;
}
