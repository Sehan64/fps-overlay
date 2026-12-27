// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once
#include <cerrno>
#include <chrono>

namespace fps13 {
// Isolated SDK 33 trial. The producer keeps the layer's buffer handles
// alive throughout this call. A callback may retain only the shared slots.
// The surface destructor can return an acquire fence, so even a successful
// drain only allows dropping ownership, never another CPU write.
template<class Layer, class Observer>
int teardown(Layer& layer, Observer& observer) {
    layer.state->retire();
    // On SDK 33 setBuffer(nullptr) cancels the change; it cannot detach.
    layer.tx.clear_state();
    auto* tx = layer.tx.get();
    tx->hide(layer.layer);
    const int status = tx->apply();
    layer.tx.clear_state();
    layer.layer.clear(); // Drop SurfaceControl before waiting for removal.
    if (status) return status < 0 ? status : -EIO;

    // The observer must finish by the same deadline as the callback drain
    // (1 gone, 0 pending, negative error). A completed hide isn't evidence.
    const auto deadline = observer.now() + std::chrono::seconds(1);
    bool gone = false;
    while (observer.now() < deadline) {
        if (!gone) {
            const int rc = observer.removed(deadline);
            if (rc < 0) return rc;
            if (observer.now() >= deadline) return -ETIMEDOUT;
            gone = rc == 1;
        }
        const int drained = layer.state->drained();
        if (drained < 0) return drained;
        if (gone && drained == 1) return 0;
        observer.waitForNextPoll(deadline);
    }
    return -ETIMEDOUT;
}
} // namespace fps13
