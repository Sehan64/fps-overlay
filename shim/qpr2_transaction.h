// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once
#include <android/binder_parcel.h>
#include <binder/Parcel.h>
#include <dlfcn.h>
#include <memory>
#include <type_traits>

// Platform-only libbinder_ndk bridge (android/binder_libbinder.h). The
// AParcel owns the Parcel; no private Parcel storage crosses this boundary.
android::Parcel* AParcel_viewPlatformParcel(AParcel*);

class PlatformTransaction {
    using Tx = android::SurfaceComposerClient::Transaction;
    static_assert(sizeof(Tx) == 480 && alignof(Tx) == 8);
    static_assert(std::is_base_of_v<android::Parcelable, Tx> &&
                  std::has_virtual_destructor_v<Tx>);
    static_assert(sizeof(android::gui::FrameTimelineInfo) == 56);

    // This wire image is local only. TransactionState::writeToParcel followed
    // by Transaction::writeToParcel, pinned to frameworks/native fcbde2bc.
    static bool writeEmpty(android::Parcel& p) {
        if (p.writeUint64(0) || p.writeUint32(0) || p.writeInt64(0) || p.writeBool(true) ||
            p.writeParcelable(android::gui::FrameTimelineInfo{})) return false;
        // Empty cache and merged IDs; no callback flag or listeners; no focus
        // requests or input listeners; no wakeups, layers, displays or barriers.
        for (int i = 0; i < 10; ++i) {
            if (p.writeUint32(0)) return false;
        }
        return !p.writeBool(false) && !p.writeStrongBinder(android::sp<android::IBinder>{}) &&
               !p.writeUint32(0);
    }

    // libgui supplies the allocation AND the virtual deleting destructor.
    // Neither an OEM object size nor a private member offset is used here.
    std::unique_ptr<android::Parcelable> owner;
    static const void* addressPoint() {
        static const void* const result = []() -> const void* {
            void* gui = dlopen("libgui.so", RTLD_NOW | RTLD_NOLOAD);
            if (!gui) return nullptr;
            void* table = dlsym(gui, "_ZTVN7android21SurfaceComposerClient11TransactionE");
            void* id = dlsym(gui, "_ZN7android21SurfaceComposerClient11Transaction5getIdEv");
            dlclose(gui); // libgui remains a direct dependency
            // ARM64 absolute vtables: offset-to-top and RTTI precede the address point.
            return table && id ? static_cast<const void* const*>(table) + 2 : nullptr;
        }();
        return result;
    }

public:
    static bool supported() { return addressPoint() != nullptr; }
    bool init() {
        if (!supported()) return false;
        using ParcelPtr = std::unique_ptr<AParcel, decltype(&AParcel_delete)>;
        ParcelPtr src(AParcel_create(), AParcel_delete), dst(AParcel_create(), AParcel_delete);
        if (!src || !dst) return false;
        auto* p = AParcel_viewPlatformParcel(src.get());
        auto* out = AParcel_viewPlatformParcel(dst.get());
        if (!p || !out || !writeEmpty(*p)) return false;
        p->setDataPosition(0);
        auto tx = Tx::createFromParcel(p);
        if (!tx) return false;
        const void* vptr = nullptr;
        std::memcpy(&vptr, static_cast<const void*>(tx.get()), sizeof(vptr));
        if (vptr != addressPoint()) {
            // No trustworthy destructor. Reject in the isolated trial, without
            // calling any virtual method through an unknown table.
            (void)tx.release();
            return false;
        }
        owner = std::move(tx);
        if (p->dataPosition() != p->dataSize() || owner->writeToParcel(out) ||
            p->compareData(*out)) return false;
        clear_state(); // assign a fresh transaction ID before any use
        return true;
    }
    Tx* get() { return static_cast<Tx*>(owner.get()); }
    void clear_state() { get()->clear(); }
};
