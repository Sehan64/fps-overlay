// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Host-side callback and fence tests: no platform C++ headers or Binder.
#include "release_slots.h"
#include <cassert>
#include <cstdio>
#include <memory>
#include <sys/eventfd.h>

struct Fence {
    int fd;
    int get() const { return fd; }
    ~Fence() { if (fd >= 0) close(fd); }
};
using Slots = ReleaseSlots<std::shared_ptr<Fence>>;

static void reservations() {
    Slots slots;
    int wake = eventfd(0, EFD_NONBLOCK);
    assert(wake >= 0);
    slots.setWake(wake);
    // Failed lock or null mapping: even repeated failures leave no tickets
    // for checked teardown to wait on and don't look like real releases.
    for (uint64_t ticket = 1; ticket <= 4; ++ticket) {
        Slots::Reservation r(slots, ticket);
        assert(r.index == 0 && !slots.drained());
    }
    assert(slots.drained() == 1 && !slots.release(0, 4, {}));
    eventfd_t count;
    assert(eventfd_read(wake, &count) < 0 && errno == EAGAIN);
    slots.setWake(-1);
    close(wake);

    // The same exception has opposite cleanup requirements on either side
    // of setBuffer. Only a real callback may release the second submission.
    for (uint64_t ticket : {5, 6}) {
        try {
            Slots::Reservation r(slots, ticket);
            assert(r.index == 0);
            if (ticket == 6) r.handoff();
            throw 1;
        } catch (int) {}
        assert(slots.drained() == (ticket == 5));
    }
    assert(!slots.release(-1, 6, {}) && !slots.release(3, 6, {}));
    assert(!slots.release(0, 5, {}) && !slots.drained());
    {
        Slots::Reservation r(slots, 7);
        assert(r.index == 1);
        r.unlockFailed();
    }
    assert(slots.acquire(8) == -EIO && !slots.drained());
    assert(slots.release(0, 6, {}) && slots.drained() == 1);
    assert(slots.acquire(9) == -EIO);
}

int main() {
    reservations();
    auto state = std::make_shared<Slots>();
    auto delayed = std::make_shared<Fence>(eventfd(0, EFD_NONBLOCK));
    int wake = eventfd(0, EFD_NONBLOCK);
    assert(wake >= 0 && delayed->fd >= 0);
    state->setWake(wake);
    for (int i = 0; i < 3; ++i) assert(state->acquire(i + 1) == i);
    assert(state->acquire(4) == -EAGAIN);
    // A dropped frame can be released first, with its pending acquire fence.
    assert(state->release(1, 2, delayed));
    assert(!state->release(1, 2, {}));
    assert(state->acquire(4) == -EAGAIN);
    assert(state->release(2, 3, {}));
    assert(state->acquire(4) == 2);
    assert(!state->release(2, 3, {}));
    assert(state->acquire(5) == -EAGAIN);
    assert(eventfd_write(delayed->fd, 1) == 0);
    assert(state->acquire(5) == 1);
    assert(state->release(2, 4, std::make_shared<Fence>(-1)));
    assert(state->release(1, 5, {}));
    assert(!state->drained());
    eventfd_t count;
    assert(eventfd_read(wake, &count) == 0 && count == 4);
    state->setWake(-1);
    std::weak_ptr<Slots> lifetime = state;
    {
        auto late = [state] { assert(state->release(0, 1, {}) && state->drained() == 1); };
        state.reset();
        late();
        assert(eventfd_read(wake, &count) < 0 && errno == EAGAIN);
    }
    assert(lifetime.expired());
    close(wake);
    Slots broken;
    int fds[2];
    assert(pipe(fds) == 0);
    auto hup = std::make_shared<Fence>(fds[0]);
    close(fds[1]);
    assert(broken.acquire(1) == 0 && broken.release(0, 1, hup));
    assert(broken.acquire(2) == -EIO && broken.drained() == -EIO);
    close(hup->fd);
    assert(broken.acquire(2) == -EIO); // POLLNVAL
    hup->fd = -1;
    puts("PASS reservation cancellation, retirement, handoff, invalid indices, delayed fence, "
         "dropped frame, duplicate/stale releases, late callback, HUP and invalid fd");
}
