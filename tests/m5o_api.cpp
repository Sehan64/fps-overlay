// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Compile but never link this object. Use the SDK 33 types for both protocols.
#include <gui/SurfaceComposerClient.h>
#include "android13_transaction.h"
#include "android13_teardown.h"
#include "release_slots.h"

using Tx = android::SurfaceComposerClient::Transaction;
template fps13::Init fps13::initialize<Tx>(std::unique_ptr<android::Parcelable>&, const void*);

struct TrialLayer {
    std::shared_ptr<ReleaseSlots<android::sp<android::Fence>>> state;
    android::sp<android::SurfaceControl> layer;
    struct {
        Tx* get();
        void clear_state() { get()->clear(); }
    } tx;
};

struct RemovalProbe {
    std::chrono::steady_clock::time_point now();
    int removed(std::chrono::steady_clock::time_point);
    void waitForNextPoll(std::chrono::steady_clock::time_point);
};

template int fps13::teardown(TrialLayer&, RemovalProbe&);
