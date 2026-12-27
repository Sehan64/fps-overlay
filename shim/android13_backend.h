// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once
#include "android13_transaction.h"
#include <dlfcn.h>
#include <sys/system_properties.h>
#include <unistd.h>

// Only an isolated trial process may load this candidate. These are pins
// for the compiler inputs, not allocation sizes for the target's libgui.
class PlatformTransaction {
    using Tx = android::SurfaceComposerClient::Transaction;
    static_assert(sizeof(Tx) == 240 && alignof(Tx) == 8);
    static_assert(sizeof(android::FrameTimelineInfo) == 24 && sizeof(android::LayerMetadata) == 48);
    static_assert(sizeof(android::ui::DisplayState) == 16);
    static_assert(sizeof(android::ReleaseCallbackId) == 24 && sizeof(android::ReleaseBufferCallback) == 48);
    static_assert(android::ISurfaceComposerClient::eFXSurfaceBufferState == 0x40000);
    std::unique_ptr<android::Parcelable> owner;

    static const void* addressPoint() {
        static const void* const address = []() -> const void* {
            char prop[PROP_VALUE_MAX]{};
            if (__system_property_get("ro.build.version.sdk", prop) != 2 || std::strcmp(prop, "33"))
                return nullptr;
            if (__system_property_get("ro.build.version.sdk_full", prop) && std::strcmp(prop, "33.0"))
                return nullptr;
            void* gui = dlopen("libgui.so", RTLD_NOW | RTLD_NOLOAD);
            if (!gui) return nullptr;
            void* table = dlsym(gui, "_ZTVN7android21SurfaceComposerClient11TransactionE");
            const bool valid = table && !dlsym(gui, "_ZN7android21SurfaceComposerClient11Transaction5getIdEv") &&
                               !dlsym(gui, "_ZNK7android21SurfaceComposerClient11Transaction5getIdEv");
            dlclose(gui); // libgui is also a direct dependency.
            return valid ? static_cast<const void* const*>(table) + 2 : nullptr;
        }();
        return address;
    }
public:
    static bool supported() { return addressPoint() != nullptr; }
    bool init() {
        const auto result = fps13::initialize<Tx>(owner, addressPoint());
        // A mismatched virtual destructor cannot safely be called or retried.
        if (result == fps13::Init::ForeignVtable) _exit(EPROTO);
        return result == fps13::Init::Ready;
    }
    Tx* get() { return static_cast<Tx*>(owner.get()); }
    void clear_state() { get()->clear(); }
};
