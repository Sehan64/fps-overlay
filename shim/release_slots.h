// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once
#include <array>
#include <cerrno>
#include <cstdint>
#include <mutex>
#include <poll.h>
#include <unistd.h>

// Shared only by a layer and its callbacks. A callback may arrive after
// destruction, out of order, or with a fence that hasn't signalled yet.
// Never wait for a fence on a Binder thread. Handles own their descriptors.
template<class FenceHandle>
class ReleaseSlots {
    struct Slot {
        uint64_t pending = 0;
        FenceHandle fence{};
        int ready() {
            if (pending) return 0;
            if (!fence) return 1;
            const int fd = fence->get();
            if (fd == -1) return 1; // Android NO_FENCE
            if (fd < 0) return -EIO;
            pollfd pfd{fd, POLLIN, 0};
            int rc = poll(&pfd, 1, 0);
            if (rc == 0 || (rc < 0 && errno == EINTR)) return 0;
            return rc == 1 && pfd.revents == POLLIN ? 1 : -EIO;
        }
    };
    std::array<Slot, 3> slots{};
    std::mutex mu;
    int wake = -1;
    bool retired = false;

public:
    // The producer supplies a unique nonzero ticket per attempted submission.
    int acquire(uint64_t ticket) {
        std::lock_guard lock(mu);
        if (retired) return -EIO;
        if (!ticket) return -EOVERFLOW;
        for (int i = 0; i < 3; ++i) {
            int rc = slots[i].ready();
            if (rc < 0) return rc;
            if (!rc) continue;
            slots[i] = Slot{ticket, {}};
            return i;
        }
        return -EAGAIN;
    }

    // Only a call to setBuffer can transfer responsibility for the ticket to
    // a release callback. Earlier failures (including exceptions) cancel it
    // locally, without issuing a release wakeup or touching any later ticket.
    class Reservation {
        ReleaseSlots& owner;
        uint64_t ticket;
        bool retire = false;
    public:
        const int index;
        Reservation(ReleaseSlots& slots, uint64_t id)
            : owner(slots), ticket(id), index(slots.acquire(id)) {}
        Reservation(const Reservation&) = delete;
        Reservation& operator=(const Reservation&) = delete;
        ~Reservation() {
            if (index < 0 || !ticket) return;
            std::lock_guard lock(owner.mu);
            auto& slot = owner.slots[index];
            if (slot.pending != ticket) return;
            slot.pending = 0;
            // Failed CPU unlock: drain real submissions, but don't allow
            // another presentation on this layer even if a caller retries.
            if (retire) owner.retired = true;
        }
        void unlockFailed() { retire = true; }
        void handoff() { ticket = 0; }
    };

    bool release(int index, uint64_t ticket, const FenceHandle& fence) {
        if (index < 0 || index >= static_cast<int>(slots.size())) return false;
        std::lock_guard lock(mu);
        auto& slot = slots[index];
        if (!ticket || slot.pending != ticket) return false;
        slot.fence = fence;
        slot.pending = 0;
        if (wake >= 0) {
            uint64_t one = 1;
            (void)::write(wake, &one, sizeof(one));
        }
        return true;
    }
    int drained() {
        std::lock_guard lock(mu);
        for (auto& slot : slots) {
            int rc = slot.ready();
            if (rc != 1) return rc;
        }
        return 1;
    }
    // Called by the sole producer between submissions. Keep every ticket
    // and fence intact for late callbacks, but never reuse these buffers.
    void retire() {
        std::lock_guard lock(mu);
        retired = true;
        wake = -1;
    }
    void setWake(int fd) {
        // Once revoked, even callbacks holding a shared_ptr can't write to a
        // descriptor that the caller is now entitled to close or reuse.
        std::lock_guard lock(mu);
        wake = fd;
    }
};
