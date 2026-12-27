// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once
#include <chrono>
#include <memory>
#include <optional>
#include <thread>
#include <utility>
#include <vector>

#include "release_slots.h"

#if !defined(FPS_DRAW_ONLY) || FPS_LEGACY < 30 || FPS_LEGACY > 32
#error This release path is only for the isolated API 30, 31 and 32 draw trials
#endif

// Each layer has a single producer. Binder callbacks own only this state.
// They never wait for a fence, call libgui, or dereference a saved surface.
class LegacyRelease : public std::enable_shared_from_this<LegacyRelease> {
    using Fence = android::sp<android::Fence>;
    using Surface = android::sp<android::SurfaceControl>;
    using Buffer = android::sp<android::GraphicBuffer>;
    using Stats = std::vector<android::SurfaceControlStats>;
    using Transaction = android::SurfaceComposerClient::Transaction;
    using Slots = ReleaseSlots<Fence>;
    using Clock = std::chrono::steady_clock;

    Slots slots;
    std::mutex mu;
    bool retired = false, failed = false, draining = false;
    uint64_t lastTicket = 0, frame = 0, waiting = 0;
#if FPS_LEGACY == 30
    int current = -1, wake = -1;
#else
    // A dropped buffer's direct release may precede its unlatched completion.
    // Join both events so NO_FENCE can only retire a dropped submission.
    struct Pending {
        uint64_t ticket = 0;
        std::optional<int64_t> latch;
        Fence fence;
    };
    std::array<Pending, 3> pending{};

    void releaseIfReady(int index) {
        auto& p = pending[index];
        if (!p.latch || !p.fence) return;
        const int fd = p.fence->get();
        if (fd < -1 || (fd == -1 && *p.latch >= 0) ||
            !slots.release(index, p.ticket, p.fence)) {
            failed = true;
            return;
        }
        p = {};
    }
#endif

    android::TransactionCompletedCallbackTakesContext completion(
            const Surface& surface, uint64_t expected, int index, uint64_t ticket) {
        return [state = shared_from_this(), sc = surface.get(), expected, index, ticket](
                void*, int64_t latch, const Fence&, const Stats& stats) noexcept {
            std::lock_guard lock(state->mu);
            if (state->failed) return;
#if FPS_LEGACY == 30
            if (state->waiting != expected) return; // duplicate of an older replacement
#else
            if (index < 0) {
                if (state->waiting != expected) return;
            } else {
                auto& p = state->pending[index];
                if (p.ticket != ticket || p.latch) return;
            }
#endif
            if (stats.size() != 1 || stats[0].surfaceControl.get() != sc ||
                stats[0].latchTime != latch || stats[0].frameEventStats.frameNumber != expected ||
                latch < -1) {
                state->failed = true;
                return;
            }
#if FPS_LEGACY == 30
            // The first frame has no predecessor. Thereafter only this
            // replacement's previousReleaseFence can free the captured slot.
            const auto& fence = stats[0].previousReleaseFence;
            if (latch < 0 || (index < 0 && fence && fence->get() != -1)) {
                state->failed = true;
                return;
            }
            if (index >= 0 && (!fence || fence->get() < 0 ||
                               !state->slots.release(index, ticket, fence))) {
                state->failed = true;
                return;
            }
            if (index < 0 && state->wake >= 0) {
                uint64_t one = 1;
                (void)::write(state->wake, &one, sizeof(one));
            }
#else
            if (index >= 0) {
                state->pending[index].latch = latch;
                state->releaseIfReady(index);
                return;
            }
            if (latch < 0) state->failed = true; // final replacement must latch
#endif
            state->waiting = 0;
        };
    }

    int waitUntil(Clock::time_point deadline, bool all) {
        while (Clock::now() < deadline) {
            {
                std::lock_guard lock(mu);
                if (failed) return -EIO;
                if (!waiting) {
                    const int rc = all ? slots.drained() : 1;
                    if (rc) return rc == 1 ? 0 : rc;
                }
            }
            std::this_thread::sleep_for(std::chrono::milliseconds(2));
        }
        return -ETIMEDOUT;
    }

public:
    class Reservation {
        friend class LegacyRelease;
        LegacyRelease& owner;
        uint64_t ticket;
        std::optional<Slots::Reservation> slot;
        int reserve() {
            std::lock_guard lock(owner.mu);
            if (owner.retired || owner.failed) return -EIO;
            if (owner.waiting) return -EAGAIN;
            if (ticket <= owner.lastTicket || ticket == UINT64_MAX) return -EOVERFLOW;
            return slot.emplace(owner.slots, ticket).index;
        }
    public:
        const int index;
        Reservation(LegacyRelease& state, uint64_t t) : owner(state), ticket(t), index(reserve()) {}
        void unlockFailed() { owner.retire(); }
    };

    int submit(Transaction& tx, const Surface& surface, const Buffer& buffer,
               uint64_t bufferId, Reservation& r) {
        if (!surface || !buffer || &r.owner != this || r.index < 0 || !r.ticket) return -EINVAL;
        const auto ticket = r.ticket;
        const int index = r.index;
#if FPS_LEGACY == 30
        (void)bufferId;
        // The service increments from zero on setBuffer, independent of
        // tickets consumed by failed CPU locks. Never queue two replacements.
        auto done = completion(surface, frame + 1, current, lastTicket);
#else
        if (!bufferId) return -EINVAL;
        auto done = completion(surface, ticket, index, ticket);
        android::ReleaseBufferCallback release = [state = shared_from_this(), index, ticket, bufferId](
                const android::ReleaseCallbackId& id, const Fence& fence, uint32_t, uint32_t) noexcept {
            if (id.bufferId != bufferId || id.framenumber != ticket) return;
            std::lock_guard lock(state->mu);
            auto& p = state->pending[index];
            if (p.ticket != ticket || p.fence || state->failed) return;
            if (!fence) { state->failed = true; return; }
            p.fence = fence;
            state->releaseIfReady(index);
        };
#endif
        {
            std::lock_guard lock(mu);
            if (retired || failed || waiting || ticket <= lastTicket) return -EIO;
            r.slot->handoff();
            r.ticket = 0;
            lastTicket = ticket;
#if FPS_LEGACY == 30
            waiting = ++frame;
            current = index;
#else
            frame = ticket;
            pending[index].ticket = ticket;
#endif
        }
#if FPS_LEGACY == 30
        tx.setBuffer(surface, buffer);
#else
        tx.setBuffer(surface, buffer, {bufferId, ticket}, std::move(release));
        tx.setFrameNumber(surface, ticket);
#endif
        tx.addTransactionCompletedCallback(std::move(done), nullptr);
        return 0;
    }

    void setWake(int fd) {
        std::lock_guard lock(mu);
        if (retired) return;
#if FPS_LEGACY == 30
        wake = fd;
#endif
        slots.setWake(fd);
    }

    void retire() {
        std::lock_guard lock(mu);
        retired = true;
#if FPS_LEGACY == 30
        wake = -1;
#endif
        slots.retire();
    }

    // A null update doesn't reach BufferStateLayer. Use one dedicated,
    // transparent replacement outside the CPU pool, then hide and drop it.
    // Keep the surface alive through drain so destruction cannot substitute
    // an acquire fence for the last displayed buffer's release fence.
    int drain(Transaction& tx, const Surface& surface, const Buffer& sentinel) {
        retire();
        if (!lastTicket) return 0;
        if (!surface || !sentinel) return -EINVAL;
        if (std::exchange(draining, true)) return -EALREADY;
        const auto deadline = Clock::now() + std::chrono::seconds(1);
        if (int rc = waitUntil(deadline, false)) return rc;
        const uint64_t next = frame + 1;
#if FPS_LEGACY == 30
        auto done = completion(surface, next, current, lastTicket);
#else
        auto done = completion(surface, next, -1, 0);
#endif
        {
            std::lock_guard lock(mu);
            waiting = next;
        }
#if FPS_LEGACY == 30
        tx.setBuffer(surface, sentinel);
#else
        // API 32 still sets the listener endpoint without a release callback.
        tx.setBuffer(surface, sentinel, {0, 0}, nullptr);
        tx.setFrameNumber(surface, next);
#endif
        tx.addTransactionCompletedCallback(std::move(done), nullptr);
        const int status = tx.apply();
        if (status) return status < 0 ? status : -EIO;
        return waitUntil(deadline, true);
    }
};
