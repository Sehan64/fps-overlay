// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once
#include <android/binder_parcel.h>
#include <binder/IBinder.h>
#include <binder/Parcel.h>
#include <binder/Parcelable.h>
#include <gui/SurfaceComposerClient.h>
#include <ui/DisplayState.h>
#include <array>
#include <cstdint>
#include <cstring>
#include <dlfcn.h>
#include <memory>
#include <sys/system_properties.h>
#include <type_traits>
#include <unistd.h>
#include <utility>

#if !defined(FPS_ANDROID17) || !defined(FPS_DRAW_ONLY) || __ANDROID_API__ != 37
#error Requires an isolated Android 17 draw-only build
#endif

// AParcel owns the platform Parcel for its entire lifetime.
android::Parcel* AParcel_viewPlatformParcel(AParcel*);

namespace fps17 {
#ifdef FPS_ANDROID17_QPR2
constexpr bool qpr2 = true;
#else
constexpr bool qpr2 = false;
#endif
using Parcel = android::Parcel;
using Owner = std::unique_ptr<android::Parcelable>;
using ParcelPtr = std::unique_ptr<AParcel, decltype(&AParcel_delete)>;

constexpr size_t bodySize(bool oopr) { return qpr2 ? (oopr ? 192 : 188) : 172; }
constexpr size_t pidOffset(bool oopr) { return oopr ? 148 : 144; }

inline bool complete(const Parcel& p, size_t length) {
    if (p.errorCheck() || p.dataPosition() != length) return false;
    // A cursor past the data can inflate dataSize(). Measure from zero.
    p.setDataPosition(0);
    const bool ok = p.data() && p.dataSize() == length;
    p.setDataPosition(length);
    return ok;
}

// Empty TransactionState plus log flag, null token and listener count.
// Input to either factory includes the timeline presence word, but never
// QPR2's *outer* presence word. The zero transaction ID is local only.
inline bool writeEmpty(Parcel& p, bool oopr) {
    if ((!qpr2 && oopr) || p.dataSize() || p.dataPosition() || p.errorCheck()) return false;
    if (p.writeUint64(0) || p.writeUint32(0) || p.writeInt64(0) || p.writeBool(true) ||
        p.writeInt32(1) || p.writeInt32(qpr2 ? 76 : 68) ||
        p.writeInt64(-1) || p.writeInt32(0) || p.writeInt64(0) || p.writeBool(false) ||
        p.writeInt64(-1) || p.writeInt64(0) || p.writeInt64(0) || p.writeInt64(0) ||
        p.writeInt64(-1)) return false;
    if (qpr2 && p.writeInt64(-1)) return false; // animationCounter
    // Uncache, merged IDs, callback flag/count, two input counts, wakeups,
    // composer states, display states and barriers.
    for (unsigned i = 0; i < 10; ++i) {
        if (p.writeUint32(0)) return false;
    }
    if (qpr2) {
        if (oopr && p.writeUint32(0)) return false;
        if (p.dataPosition() != pidOffset(oopr) || p.writeInt32(getpid()) ||
            p.writeUint32(0)) return false; // screen captures
    }
    return !p.writeBool(false) && !p.writeStrongBinder(android::sp<android::IBinder>{}) &&
           !p.writeUint32(0) && complete(p, bodySize(oopr));
}

inline bool matches(const void* object, const void* expected) {
    if (!object || !expected) return false;
    const void* point;
    std::memcpy(&point, object, sizeof(point));
    return point == expected;
}

// Substitute a local Parcelable in the offline replay, never a guessed
// transaction allocation size or a private field offset.
template<class Tx>
bool initialize(Owner& owner, const void* point, bool oopr, uint64_t& id) {
    static_assert(std::is_base_of_v<android::Parcelable, Tx> && std::has_virtual_destructor_v<Tx>);
    if (!point || owner || (!qpr2 && oopr)) return false;
    ParcelPtr src(AParcel_create(), AParcel_delete);
    if (!src) return false;
    Parcel* in = AParcel_viewPlatformParcel(src.get());
    if (!in || !writeEmpty(*in, oopr)) return false;
    const size_t n = bodySize(oopr);
    std::array<uint8_t, bodySize(true)> original{};
    std::memcpy(original.data(), in->data(), n);
    in->setDataPosition(0);
    Tx* tx;
    if constexpr (qpr2) tx = Tx::createFromParcelWithoutPresence(in).release();
    else tx = Tx::createFromParcel(in).release();
    // A foreign deleting destructor cannot safely be dispatched. This
    // refusal is terminal for the isolated trial process.
    if (!matches(tx, point)) return false;
    Owner checked(tx);
    const auto intact = [&]() {
        return complete(*in, n) && !std::memcmp(in->data(), original.data(), n);
    };
    if (!intact()) return false;

    auto expected = original;
    uint64_t fresh = 0;
    const auto encode = [&](bool wrapped, bool cleared) {
        ParcelPtr dst(AParcel_create(), AParcel_delete);
        if (!dst || !intact()) return false;
        auto* out = AParcel_viewPlatformParcel(dst.get());
        if (!out) return false;
        android::status_t rc;
        if constexpr (qpr2) {
            rc = wrapped ? checked->writeToParcel(out) : tx->writeToParcelWithoutPresence(out);
        } else {
            rc = checked->writeToParcel(out);
        }
        if (rc || !complete(*out, n + (wrapped ? 4 : 0)) || !intact()) return false;
        const uint8_t* body = out->data();
        if (wrapped) {
            int32_t marker;
            std::memcpy(&marker, body, sizeof(marker));
            if (marker != 1) return false;
            body += 4;
        }
        if (cleared) {
            // Only the transaction ID and (QPR2) invalidated origin PID may
            // differ. Both writers must report exactly the same fresh ID.
            uint64_t value;
            std::memcpy(&value, body, sizeof(value));
            if ((value >> 32) != static_cast<uint32_t>(getpid()) ||
                !static_cast<uint32_t>(value) || (fresh && fresh != value)) return false;
            fresh = value;
            std::memcpy(expected.data(), &fresh, sizeof(fresh));
            if constexpr (qpr2) {
                const int32_t invalid = -1;
                std::memcpy(expected.data() + pidOffset(oopr), &invalid, sizeof(invalid));
            }
        }
        return !std::memcmp(expected.data(), body, n);
    };
    if (!encode(false, false) || (qpr2 && !encode(true, false))) return false;
    tx->clear();
    if (!encode(false, true) || (qpr2 && !encode(true, true))) return false;
    id = fresh;
    owner = std::move(checked);
    return true;
}
} // namespace fps17

class PlatformTransaction {
    using Tx = android::SurfaceComposerClient::Transaction;
    static_assert(std::is_same_v<decltype(&Tx::getId), uint64_t (Tx::*)()>);
    static_assert(sizeof(android::gui::FrameTimelineInfo) == (fps17::qpr2 ? 88 : 80));
    // These types cross the platform boundary. Transaction itself is always
    // allocated by libgui, so its local sizeof is never used for storage.
    static_assert(sizeof(android::gui::LayerMetadata) == 48);
    static_assert(sizeof(android::ui::DisplayState) == 16);
    static_assert(sizeof(android::ReleaseCallbackId) == 24 &&
                  sizeof(android::ReleaseBufferCallback) == 48);
    struct Profile {
        const void* point = nullptr;
        bool (*flag)() = nullptr;
        bool enabled = false;

        bool stable() const {
            return point && (!fps17::qpr2 || (flag && flag() == enabled));
        }
    };

    static const Profile& profile() {
        static const Profile result = []() -> Profile {
            char value[PROP_VALUE_MAX]{};
            if (__system_property_get("ro.build.version.sdk", value) != 2 ||
                std::strcmp(value, "37")) return {};
            const char* full = fps17::qpr2 ? "37.2" : "37.0";
            if (__system_property_get("ro.build.version.sdk_full", value) != 4 ||
                std::strcmp(value, full)) return {};
            void* gui = dlopen("libgui.so", RTLD_NOW | RTLD_NOLOAD);
            if (!gui) return {};
            const auto has = [gui](const char* name) { return dlsym(gui, name) != nullptr; };
            auto* table = dlsym(gui, "_ZTVN7android21SurfaceComposerClient11TransactionE");
            const bool base = has("_ZN7android21SurfaceComposerClient11Transaction16createFromParcelEPKNS_6ParcelE");
            const bool newer = has("_ZN7android21SurfaceComposerClient11Transaction31createFromParcelWithoutPresenceEPKNS_6ParcelE");
            const bool raw = has("_ZNK7android21SurfaceComposerClient11Transaction28writeToParcelWithoutPresenceEPNS_6ParcelE");
            const bool valid = table &&
                has("_ZN7android21SurfaceComposerClient11Transaction5getIdEv") &&
                !has("_ZNK7android21SurfaceComposerClient11Transaction5getIdEv") &&
                base == !fps17::qpr2 && newer == fps17::qpr2 && raw == fps17::qpr2;
            Profile p{};
            if (valid) {
                // ARM64 absolute vtable: offset-to-top, RTTI, address point.
                p.point = static_cast<const void* const*>(table) + 2;
                if constexpr (fps17::qpr2) {
                    p.flag = reinterpret_cast<bool (*)()>(dlsym(gui,
                        "com_android_graphics_libgui_flags_out_of_process_rendering"));
                    if (p.flag) p.enabled = p.flag();
                }
            }
            dlclose(gui); // direct NEEDED keeps platform symbols resident
            return p;
        }();
        return result;
    }
    fps17::Owner owner;
    uint64_t id = 0;

public:
    static bool supported() { return profile().stable(); }
    static bool oopr() { return profile().enabled; }
    static size_t wireBytes() { return fps17::bodySize(oopr()); }
    bool init() {
        const auto& p = profile();
        if (!p.stable() || !fps17::initialize<Tx>(owner, p.point, p.enabled, id)) return false;
        if (p.stable()) return true;
        owner.reset();
        return false;
    }
    static bool trial() {
        uint64_t previous = 0;
        for (int i = 0; i < 2; ++i) {
            PlatformTransaction t;
            if (!t.init() || t.id == previous) return false;
            previous = t.id;
        }
        return supported();
    }
    Tx* get() { return static_cast<Tx*>(owner.get()); }
    void clear_state() { get()->clear(); }
};
