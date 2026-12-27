// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Local SDK 33 shutdown model. No libgui or Binder services.
#include "android13_teardown.h"
#include "release_slots.h"
#include <cassert>
#include <cstdio>
#include <functional>
#include <memory>
#include <sys/eventfd.h>

#ifdef NDEBUG
#error This fixture requires assertions
#endif

struct Fence {
    int fd = eventfd(0, EFD_NONBLOCK | EFD_CLOEXEC);
    int get() const { return fd; }
    void signal() { assert(eventfd_write(fd, 1) == 0); }
    ~Fence() { if (fd >= 0) close(fd); }
};
using Handle = std::shared_ptr<Fence>;
using Slots = ReleaseSlots<Handle>;

struct Surface {
    bool live = true;
    void clear() { live = false; }
};

struct Transaction {
    Slots& slots;
    Surface* reference;
    bool applied = false;
    int status = 0;
    Transaction* get() { return this; }
    void clear_state() { reference = nullptr; }
    void hide(Surface& surface) {
        assert(slots.acquire(100) == -EIO && surface.live && !reference);
        reference = &surface;
    }
    int apply() {
        assert(reference && reference->live && !applied);
        applied = true;
        return status;
    }
};

struct Layer {
    std::shared_ptr<Slots> state = std::make_shared<Slots>();
    Surface layer;
    Transaction tx{*state, &layer};
};

// As in fpsi_layer_present, only a matching buffer ID and frame number
// transfer the fence to the slot. The closure cannot access the layer.
static auto submit(Layer& l, uint64_t ticket) {
    Slots::Reservation reservation(*l.state, ticket);
    const int slot = reservation.index;
    assert(slot >= 0);
    reservation.handoff();
    return [state = l.state, slot, ticket](int id, uint64_t frame, const Handle& fence) {
        return id == 100 + slot && frame == ticket && state->release(slot, ticket, fence);
    };
}

// Advance a monotonic clock deterministically without sleeping.
struct Observer {
    Layer& owner;
    int goneAt = 0;
    std::function<void(int)> advance{};
    int tick = 0;
    using Time = std::chrono::steady_clock::time_point;
    Time now() const { return Time{} + std::chrono::milliseconds(100 * tick); }
    int removed(Time deadline) const {
        assert(now() < deadline && owner.tx.applied && !owner.tx.reference && !owner.layer.live);
        return goneAt < 0 ? goneAt : tick >= goneAt;
    }
    void waitForNextPoll(Time deadline) {
        assert(now() < deadline);
        ++tick;
        if (advance) advance(tick);
    }
};

static void delayedFences() {
    Layer layer;
    auto previous = submit(layer, 1);
    auto displayed = submit(layer, 2);
    auto dropped = submit(layer, 3);
    auto acquire = std::make_shared<Fence>();
    auto release = std::make_shared<Fence>();
    // The most recently submitted frame was dropped. There is no safe
    // way to infer which slot was displayed just from submission order.
    Observer observer{layer, 2, [&](int tick) {
        switch (tick) {
            case 1: assert(dropped(102, 3, {})); break;
            case 2: assert(previous(100, 1, release)); break;
            case 3:
                assert(!displayed(100, 2, {}) && !displayed(101, 3, {}));
                assert(displayed(101, 2, acquire) && !displayed(101, 2, {}));
                break;
            case 4: acquire->signal(); break;
            case 5: release->signal(); break;
        }
        assert(layer.state->acquire(4) == -EIO);
    }};
    assert(fps13::teardown(layer, observer) == 0 && observer.tick == 5);
    assert(layer.state->drained() == 1 && layer.state->acquire(5) == -EIO);
}

static void lateAfterTimeout() {
    Fence wake;
    std::weak_ptr<Slots> lifetime;
    {
        auto late = [&] {
            Layer layer;
            lifetime = layer.state;
            layer.state->setWake(wake.fd);
            auto callback = submit(layer, 7);
            Observer observer{layer};
            assert(fps13::teardown(layer, observer) == -ETIMEDOUT && observer.tick == 10);
            assert(layer.state->drained() == 0); // No synthetic release.
            return callback;
        }();
        assert(late(100, 7, {}));
        assert(lifetime.lock()->drained() == 1 && lifetime.lock()->acquire(8) == -EIO);
        eventfd_t count;
        assert(eventfd_read(wake.fd, &count) < 0 && errno == EAGAIN);
    }
    assert(lifetime.expired());
}

static void failures() {
    {
        Layer layer;
        layer.tx.status = -EPERM;
        Observer observer{layer};
        assert(fps13::teardown(layer, observer) == -EPERM);
        assert(!layer.layer.live && !layer.tx.reference && layer.state->acquire(1) == -EIO);
    }
    for (int goneAt : {-EIO, 11}) {
        Layer layer;
        Observer observer{layer, goneAt};
        assert(submit(layer, 1)(100, 1, {}));
        // Callback completion alone cannot prove surface removal.
        assert(fps13::teardown(layer, observer) == (goneAt < 0 ? -EIO : -ETIMEDOUT));
    }
    for (bool invalid : {false, true}) {
        Layer layer;
        auto fence = invalid ? std::make_shared<Fence>(-2) : std::make_shared<Fence>();
        assert(submit(layer, 1)(100, 1, fence));
        Observer observer{layer};
        assert(fps13::teardown(layer, observer) == (invalid ? -EIO : -ETIMEDOUT));
        assert(layer.state->acquire(2) == -EIO);
    }
}

int main() {
    delayedFences();
    lateAfterTimeout();
    failures();
    puts("PASS SDK 33 teardown model: retirement, removal, late callbacks, fences and timeouts");
}
