// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Source candidates only. A passing local codec does not qualify an OEM layout.
#pragma once

#include <binder/Parcel.h>
#include <cstring>
#include <unistd.h>
#if M6H_WINDOW == 300 || M6H_WINDOW == 310
#include <input/InputWindow.h>
#elif M6H_WINDOW == 320 || M6H_WINDOW == 330 || M6H_WINDOW == 340 || M6H_WINDOW == 350 || \
      M6H_WINDOW == 360 || M6H_WINDOW == 361 || M6H_WINDOW == 370 || M6H_WINDOW == 372
#include <gui/WindowInfo.h>
#else
#error Missing or unknown M6h window contract
#endif

namespace m6h::window {
using android::IBinder;
using android::Parcel;
using android::Rect;
using android::sp;
#if M6H_WINDOW <= 310
using Info = android::InputWindowInfo;
using Handle = android::InputWindowHandle;
#else
using Info = android::gui::WindowInfo;
using Handle = android::gui::WindowInfoHandle;
#endif

// Build from scratch even on detach: an empty name encodes a zero marker,
// not a replacement policy. The inactive window has no token or region.
inline Info make(const sp<IBinder>& token, int width, int height) {
    Info info{};
    const bool active = token != nullptr;
    info.name = "fps_overlay";
    info.token = token;
    if (active) info.touchableRegion.orSelf(Rect(0, 0, width, height));
#if M6H_WINDOW < 350
    info.ownerPid = getpid();
    info.ownerUid = getuid();
    info.displayId = 0;
#else
    info.ownerPid = decltype(info.ownerPid){getpid()};
    info.ownerUid = decltype(info.ownerUid){getuid()};
    info.displayId = android::ui::LogicalDisplayId{0};
#endif
    // NOT_FOCUSABLE | NOT_TOUCH_MODAL | LAYOUT_NO_LIMITS; NOT_TOUCHABLE on detach.
    const int flags = 8 | 32 | 512 | (active ? 0 : 16);
#if M6H_WINDOW == 300
    info.dispatchingTimeout = info.applicationInfo.dispatchingTimeout = 5'000'000'000;
    info.layoutParamsType = 2038;
    info.layoutParamsFlags = flags;
    info.visible = active;
    if (!active) info.inputFeatures = Info::INPUT_FEATURE_NO_INPUT_CHANNEL;
#else
    info.dispatchingTimeout = std::chrono::seconds(5);
    info.applicationInfo.dispatchingTimeoutMillis = 5000;
    info.alpha = 1.f;
    info.packageName = "com.xarena.fpsoverlay";
#if M6H_WINDOW <= 320
    info.type = static_cast<Info::Type>(2038);
    info.flags = decltype(info.flags)(flags);
    info.visible = active;
    if (!active) info.inputFeatures = Info::Feature::NO_INPUT_CHANNEL;
#else
    info.layoutParamsType = static_cast<Info::Type>(2038);
    info.layoutParamsFlags = decltype(info.layoutParamsFlags)(flags);
    using Config = Info::InputConfig;
    info.setInputConfig(Config::NOT_FOCUSABLE, true);
    if (!active) {
        info.setInputConfig(Config::NOT_TOUCHABLE, true);
        info.setInputConfig(Config::NO_INPUT_CHANNEL, true);
    }
#endif
#endif
    return info;
}

inline bool encode(const Info& info, Parcel& out) {
#if M6H_WINDOW == 300
    const auto status = info.write(out);
#elif M6H_WINDOW <= 360
    const auto status = sp<Handle>::make(info)->writeToParcel(&out);
#else
    // LayerState writes the copied info directly. 37.2 removed handle parceling.
    const auto status = info.writeToParcel(&out);
#endif
    return status == android::OK && out.errorCheck() == android::OK &&
            out.dataPosition() == out.dataSize();
}

// For a locally prepared transaction, not an arbitrary remote parcel. Some
// readers ignore individual read failures. Check the exact regenerated image
// (including local Binder identities) in addition to status and cursor.
inline bool roundTrip(const Info& expected, const Parcel& sent) {
    Parcel reference;
    if (!encode(expected, reference) || sent.dataSize() != reference.dataSize() ||
        std::memcmp(sent.data(), reference.data(), reference.dataSize()) != 0) return false;
    sent.setDataPosition(0);
#if M6H_WINDOW == 300
    const auto decoded = Info::read(sent);
#elif M6H_WINDOW <= 360
    auto copy = sp<Handle>::make();
    if (copy->readFromParcel(&sent) != android::OK) return false;
    const auto& decoded = *copy->getInfo();
#else
    Info decoded{};
    if (decoded.readFromParcel(&sent) != android::OK) return false;
#endif
    Parcel again;
    return sent.dataPosition() == sent.dataSize() && sent.errorCheck() == android::OK &&
            decoded.token == expected.token && decoded.name == expected.name &&
            decoded.touchableRegion.hasSameRects(expected.touchableRegion) &&
            encode(decoded, again) && again.dataSize() == sent.dataSize() &&
            std::memcmp(again.data(), sent.data(), sent.dataSize()) == 0;
}

enum class Mode { Attach, Detach };

// Only stage a verified local window. The caller must still check apply and
// independent dispatcher evidence. No cached mutable handle survives staging.
template<class Tx, class Surface>
bool stage(Tx& tx, const Surface& layer, Mode mode, const sp<IBinder>& token, int width, int height) {
    if (!layer || width <= 0 || height <= 0 || (mode == Mode::Attach) != bool(token)) return false;
    const auto info = make(token, width, height);
    Parcel outgoing;
    if (!encode(info, outgoing) || !roundTrip(info, outgoing)) return false;
#if M6H_WINDOW < 360
    tx.setInputWindowInfo(layer, info);
#else
    // 36.0 retains this handle. 36.1+ dereference it even to clear input.
    tx.setInputWindowInfo(layer, sp<Handle>::make(info));
#endif
    return true;
}
} // namespace m6h::window
