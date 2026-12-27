// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once
#include <binder/IBinder.h>
#include <binder/Parcel.h>
#include <binder/Parcelable.h>
#include <gui/SurfaceComposerClient.h>
#include <ui/DisplayState.h>
#include <array>
#include <cerrno>
#include <cstring>
#include <dlfcn.h>
#include <memory>
#include <sys/system_properties.h>
#include <type_traits>
#include <unistd.h>

#if !defined(__aarch64__) || !defined(FPS_DRAW_ONLY) || !defined(FPS_LEGACY) || \
        FPS_LEGACY < 30 || FPS_LEGACY > 32 || __ANDROID_API__ != FPS_LEGACY || defined(NO_INPUT) || \
        defined(FPS_ANDROID13) || defined(FPS_ANDROID14) || defined(FPS_ANDROID15) || \
        defined(FPS_QPR2) || defined(FPS_ANDROID17) || defined(FPS_ANDROID17_QPR2)
#error Requires an isolated ARM64 SDK 30, 31 or 32 draw trial with the matching platform headers
#endif

namespace fps_legacy {
using Parcel = android::Parcel;
using Owner = std::unique_ptr<android::Parcelable>;
static_assert(sizeof(Parcel) == 120 && alignof(Parcel) == 8);
constexpr size_t wireBytes = FPS_LEGACY == 30 ? 52 : 96;

inline bool complete(const Parcel& p) {
    if (p.errorCheck() || p.dataPosition() != wireBytes) return false;
    // dataSize() includes a cursor sought beyond the actual end of the data.
    p.setDataPosition(0);
    const bool valid = p.dataSize() == wireBytes && p.data() != nullptr;
    p.setDataPosition(wireBytes);
    return valid;
}

inline bool writeEmpty(Parcel& p) {
    if (p.dataSize() || p.dataPosition() || p.errorCheck() ||
        p.writeUint32(0) || p.writeUint32(0) || p.writeBool(false)) return false;
#if FPS_LEGACY == 30
    // Early wakeup, explicit start/end, containsBuffer, desired present time.
    if (p.writeBool(false) || p.writeBool(false) || p.writeBool(false) ||
        p.writeBool(false) || p.writeInt64(-1)) return false;
#else
    // Start/end, containsBuffer, auto-timed presentation, raw 12-byte
    // FrameTimelineInfo and null apply token. No serialized transaction ID.
    if (p.writeBool(false) || p.writeBool(false) || p.writeBool(false) ||
        p.writeInt64(0) || p.writeBool(true) || p.writeInt64(-1) || p.writeInt32(0) ||
        p.writeStrongBinder(android::sp<android::IBinder>{})) return false;
#endif
    // Displays, listeners, composer states and input commands. A 31 NO_INPUT
    // library omits the focus request count and must fail the exact read.
    return !p.writeUint32(0) && !p.writeUint32(0) && !p.writeUint32(0) &&
           (FPS_LEGACY == 30 || !p.writeInt32(0)) && !p.writeBool(false) && complete(p);
}

template<class Tx>
bool initialize(Owner& owner, const void* addressPoint) {
    static_assert(std::is_base_of_v<android::Parcelable, Tx> && std::has_virtual_destructor_v<Tx>);
    static_assert(!requires(Tx& t) { t.getId(); });
    if (owner || !addressPoint) return false;
    Parcel in;
    if (!writeEmpty(in)) return false;
    std::array<uint8_t, wireBytes> expected;
    std::memcpy(expected.data(), in.data(), wireBytes);
    in.setDataPosition(0);
    auto* tx = Tx::createFromParcel(&in).release();
    if (!tx) return false;
    const void* point;
    std::memcpy(&point, static_cast<const void*>(tx), sizeof(point));
    // Never dispatch a foreign virtual destructor or retry in this process.
    if (point != addressPoint) _exit(EPROTO);
    Owner checked(tx);
    const auto exact = [&](const Parcel& p) {
        return complete(p) && !std::memcmp(p.data(), expected.data(), wireBytes);
    };
    const auto roundTrip = [&]() {
        Parcel out;
        return !checked->writeToParcel(&out) && exact(out) && exact(in);
    };
    if (!exact(in) || !roundTrip()) return false;
    // 31/32 retain the constructor's ID through read and clear. No getter
    // exists here. Keep the original libgui allocation until virtual delete.
    tx->clear();
    if (!roundTrip()) return false;
    owner = std::move(checked);
    return true;
}
} // namespace fps_legacy

class PlatformTransaction {
    using Tx = android::SurfaceComposerClient::Transaction;
    static_assert(std::is_same_v<decltype(&Tx::apply), android::status_t (Tx::*)(bool)>);
    static_assert(sizeof(android::LayerMetadata) == 48 && sizeof(android::ui::DisplayState) == 16);
#if FPS_LEGACY != 30
    static_assert(sizeof(android::FrameTimelineInfo) == 16);
    static_assert(sizeof(android::ReleaseCallbackId) == 24 && sizeof(android::ReleaseBufferCallback) == 48);
#endif
    fps_legacy::Owner owner;

    static const void* addressPoint() {
        static const void* const result = []() -> const void* {
            constexpr char sdk[] = {'3', '0' + FPS_LEGACY - 30, 0};
            constexpr char full[] = {'3', sdk[1], '.', '0', 0};
            char value[PROP_VALUE_MAX]{};
            if (__system_property_get("ro.build.version.sdk", value) != 2 ||
                std::strcmp(value, sdk)) return nullptr;
            if (__system_property_get("ro.build.version.sdk_full", value) &&
                std::strcmp(value, full)) return nullptr;
            void* gui = dlopen("libgui.so", RTLD_NOW | RTLD_NOLOAD);
            if (!gui) return nullptr;
            const auto has = [gui](const char* name) { return dlsym(gui, name) != nullptr; };
            void* table = dlsym(gui, "_ZTVN7android21SurfaceComposerClient11TransactionE");
            const bool valid = table &&
                has("_ZN7android21SurfaceComposerClient11Transaction16createFromParcelEPKNS_6ParcelE") &&
                has("_ZN7android21SurfaceComposerClient11Transaction5applyEb") &&
                !has("_ZN7android21SurfaceComposerClient11Transaction5applyEbb") &&
                !has("_ZN7android21SurfaceComposerClient11Transaction5getIdEv") &&
                !has("_ZNK7android21SurfaceComposerClient11Transaction5getIdEv") &&
                has("_ZN7android21SurfaceComposerClient11Transaction14setFrameNumberERKNS_2spINS_14SurfaceControlEEEm") == (FPS_LEGACY >= 31) &&
                has("_ZN7android21SurfaceComposerClient27getPrimaryPhysicalDisplayIdEPNS_17PhysicalDisplayIdE") == (FPS_LEGACY == 32);
            dlclose(gui); // A direct dependency keeps the vtable resident.
            // ARM64 absolute vtable, skip offset-to-top and RTTI.
            return valid ? static_cast<const void* const*>(table) + 2 : nullptr;
        }();
        return result;
    }

public:
    static bool supported() { return addressPoint() != nullptr; }
    static constexpr size_t wireBytes() { return fps_legacy::wireBytes; }
    bool init() { return fps_legacy::initialize<Tx>(owner, addressPoint()); }
    static bool trial() {
        for (unsigned i = 0; i < 2; ++i) {
            PlatformTransaction t;
            if (!t.init()) return false;
        }
        return true;
    }
    Tx* get() { return static_cast<Tx*>(owner.get()); }
    void clear_state() { get()->clear(); }
};
