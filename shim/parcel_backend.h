// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once
#include "android15_transaction.h"
#include <dlfcn.h>
#include <sys/system_properties.h>

// SDK 34 and 35 share the allocation protocol but not the wire format or
// setBuffer overload. Compile both calls (submit and detach) against one SDK.
#if defined(FPS_ANDROID14) && __ANDROID_API__ == 34
namespace tx_wire = fps14;
#elif defined(FPS_ANDROID15) && __ANDROID_API__ == 35
namespace tx_wire = fps15;
#else
#error Isolated adapter requires its own target API level
#endif

// These check our pinned headers, not the allocation size of an OEM object.
class PlatformTransaction {
    using Tx = android::SurfaceComposerClient::Transaction;
#if defined(FPS_ANDROID14)
    static constexpr char sdk[] = "34", full[] = "34.0";
    static_assert(sizeof(Tx) == 328 && sizeof(android::gui::FrameTimelineInfo) == 40);
#else
    static constexpr char sdk[] = "35", full[] = "35.0";
    static_assert(sizeof(Tx) == 352 && sizeof(android::gui::FrameTimelineInfo) == 56);
#endif
    static_assert(alignof(Tx) == 8);
    static_assert(std::is_same_v<decltype(&Tx::getId), uint64_t (Tx::*)()>);
    static_assert(sizeof(android::gui::LayerMetadata) == 48);
    static_assert(sizeof(android::ui::DisplayState) == 16);
    static_assert(sizeof(android::ReleaseCallbackId) == 24 &&
                  sizeof(android::ReleaseBufferCallback) == 48);
    std::unique_ptr<android::Parcelable> owner;

    static const void* addressPoint() {
        static const void* const result = []() -> const void* {
            // QPR2 has the same two positive markers but a different parcel.
            char prop[PROP_VALUE_MAX]{};
            if (__system_property_get("ro.build.version.sdk", prop) != 2 ||
                std::strcmp(prop, sdk)) return nullptr;
            if (__system_property_get("ro.build.version.sdk_full", prop) &&
                std::strcmp(prop, full)) return nullptr;
            void* gui = dlopen("libgui.so", RTLD_NOW | RTLD_NOLOAD);
            if (!gui) return nullptr;
            void* table = dlsym(gui, "_ZTVN7android21SurfaceComposerClient11TransactionE");
            bool valid = table && dlsym(gui, "_ZN7android21SurfaceComposerClient11Transaction5getIdEv") &&
                         !dlsym(gui, "_ZNK7android21SurfaceComposerClient11Transaction5getIdEv");
            dlclose(gui); // remains a direct dependency
            // ARM64 absolute vtable: skip offset-to-top and RTTI.
            return valid ? static_cast<const void* const*>(table) + 2 : nullptr;
        }();
        return result;
    }
public:
    static bool supported() { return addressPoint() != nullptr; }
    bool init() { return tx_wire::initialize<Tx>(owner, addressPoint()); }
    Tx* get() { return static_cast<Tx*>(owner.get()); }
    void clear_state() { get()->clear(); }
};
