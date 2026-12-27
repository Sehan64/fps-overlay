// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Only the fixture DSO binds these two calls locally. Keep the platform
// IFpsListener proxy and its Binder delivery to the real Rust callback.
#include <android/gui/IFpsListener.h>
#include <binder/IInterface.h>
#include <gui/SurfaceComposerClient.h>
#include <cstdint>
#include <mutex>
#include <utility>
#include <vector>

namespace {
using Listener = android::sp<android::gui::IFpsListener>;

struct AddCall {
    int32_t task;
    uintptr_t binder;
    Listener listener;
};

std::mutex mutex;
std::vector<AddCall> adds;
std::vector<uintptr_t> removes;
android::status_t next_add = android::OK;
android::status_t next_remove = android::OK;

uintptr_t identity(const Listener& listener) {
    return reinterpret_cast<uintptr_t>(android::IInterface::asBinder(listener.get()).get());
}
} // namespace

namespace android {
status_t SurfaceComposerClient::addFpsListener(int32_t task, const sp<gui::IFpsListener>& listener) {
    std::lock_guard lock(mutex);
    // Retain even failed attempts so tests can deliver an in-flight callback
    // after an ambiguous registration error or a subsequent removal.
    adds.push_back({task, identity(listener), listener});
    return std::exchange(next_add, OK);
}

status_t SurfaceComposerClient::removeFpsListener(const sp<gui::IFpsListener>& listener) {
    std::lock_guard lock(mutex);
    removes.push_back(identity(listener));
    return std::exchange(next_remove, OK);
}
} // namespace android

#define FIXTURE extern "C" __attribute__((visibility("default")))

FIXTURE void m6d_reset() {
    std::lock_guard lock(mutex);
    adds.clear();
    removes.clear();
    next_add = next_remove = android::OK;
}

FIXTURE void m6d_fail_add(int32_t status) {
    std::lock_guard lock(mutex);
    next_add = status;
}

FIXTURE void m6d_fail_remove(int32_t status) {
    std::lock_guard lock(mutex);
    next_remove = status;
}

FIXTURE int32_t m6d_adds() {
    std::lock_guard lock(mutex);
    return static_cast<int32_t>(adds.size());
}

FIXTURE int32_t m6d_removes() {
    std::lock_guard lock(mutex);
    return static_cast<int32_t>(removes.size());
}

FIXTURE int32_t m6d_task(int32_t index) {
    std::lock_guard lock(mutex);
    return static_cast<size_t>(index) < adds.size() ? adds[index].task : -1;
}

FIXTURE uintptr_t m6d_added(int32_t index) {
    std::lock_guard lock(mutex);
    return static_cast<size_t>(index) < adds.size() ? adds[index].binder : 0;
}

FIXTURE uintptr_t m6d_removed(int32_t index) {
    std::lock_guard lock(mutex);
    return static_cast<size_t>(index) < removes.size() ? removes[index] : 0;
}

FIXTURE int32_t m6d_report(int32_t index, float fps) {
    Listener listener;
    {
        std::lock_guard lock(mutex);
        if (static_cast<size_t>(index) >= adds.size()) return android::BAD_INDEX;
        listener = adds[index].listener;
    }
    if (!listener) return android::DEAD_OBJECT;
    const auto status = listener->onFpsReported(fps);
    if (status.isOk()) return android::OK;
    const auto error = status.transactionError();
    return error != android::OK ? error : android::FAILED_TRANSACTION;
}

FIXTURE void m6d_release_all() {
    std::lock_guard lock(mutex);
    for (auto& call : adds) call.listener.clear();
}
