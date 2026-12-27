// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Pinned window methods and setter bodies, isolated from real compositor state.
#include <binder/Binder.h>
#include <cassert>
#include <cstdio>
#include <log/log.h>
#include "m6h_window.h"

#if M6H_WINDOW <= 310
namespace android {
#else
namespace android::gui {
#endif
#include "codec.inc"
}

namespace replay {
using namespace android;
using namespace m6h::window;
#if M6H_WINDOW >= 320
using gui::WindowInfo;
using gui::WindowInfoHandle;
#endif
struct SurfaceControl : RefBase {};
struct layer_state_t {
    static constexpr int eInputInfoChanged = 1;
    int what = 0;
#if M6H_WINDOW == 300
    Info inputInfo{};
    const Info& stored() const { return inputInfo; }
#elif M6H_WINDOW == 310
    sp<Handle> inputHandle;
    const Info& stored() const { return *inputHandle->getInfo(); }
#elif M6H_WINDOW < 360
    sp<Handle> windowInfoHandle;
    const Info& stored() const { return *windowInfoHandle->getInfo(); }
#elif M6H_WINDOW == 360
    struct { sp<Handle> windowInfoHandle; } mNotDefCmpState;
    void updateInputWindowInfo(sp<Handle>&& info);
    const Info& stored() const { return *mNotDefCmpState.windowInfoHandle->getInfo(); }
#else
    struct { Info windowInfo{}; } mNotDefCmpState;
    void updateInputWindowInfo(const Info& info);
    const Info& stored() const { return mNotDefCmpState.windowInfo; }
#endif
};

struct SurfaceComposerClient {
    struct Transaction {
        layer_state_t state;
        status_t mStatus = OK;
        layer_state_t* getLayerState(const sp<SurfaceControl>& sc) { return sc ? &state : nullptr; }
#if M6H_WINDOW < 360
        using Argument = const Info&;
#elif M6H_WINDOW < 370
        using Argument = sp<Handle>;
#else
        using Argument = const sp<Handle>&;
#endif
        Transaction& setInputWindowInfo(const sp<SurfaceControl>&, Argument);
    };
};
#include "setter.inc"

#if M6H_WINDOW == 340
static_assert(ADISPLAY_ID_NONE == -1);
#endif
#if M6H_WINDOW == 340 || M6H_WINDOW == 350
static_assert(int(Info::InputConfig::PREVENT_SPLITTING) == 16);
#endif

void check(const Info& info, const sp<IBinder>& token) {
    bool active = token != nullptr;
    assert(info.token == token && info.name == "fps_overlay");
    if (active) {
        assert(info.touchableRegion.isRect());
        assert(info.touchableRegion.getBounds() == Rect(0, 0, 239, 71));
    } else {
        assert(info.touchableRegion.isEmpty());
    }
#if M6H_WINDOW < 350
    assert(info.ownerPid == getpid() && info.ownerUid == static_cast<int>(getuid()) && !info.displayId);
#else
    assert(info.ownerPid.val() == getpid() && info.ownerUid.val() == getuid() && !info.displayId.val());
#endif
    const unsigned flags = active ? 552 : 568;
#if M6H_WINDOW == 300
    assert(unsigned(info.layoutParamsFlags) == flags && info.layoutParamsType == 2038);
    assert(!info.canReceiveKeys && !info.hasFocus && info.visible == active);
    assert(info.inputFeatures == (active ? 0 : 2));
    assert(info.dispatchingTimeout == 5'000'000'000);
#elif M6H_WINDOW <= 320
    assert(unsigned(info.flags.get()) == flags && int(info.type) == 2038);
    assert(!info.focusable && info.visible == active && !info.trustedOverlay);
    assert(info.inputFeatures.get() == (active ? 0 : 2));
#else
    assert(info.layoutParamsFlags.get() == flags && int(info.layoutParamsType) == 2038);
    assert(info.inputConfig.get() == (active ? 4 : 13));
#endif
#if M6H_WINDOW >= 310
    assert(info.dispatchingTimeout.count() == 5'000'000'000 && info.alpha == 1.f);
#endif
}

void ownership(const sp<SurfaceControl>& sc, Info active) {
    const auto token = active.token;
    SurfaceComposerClient::Transaction tx;
#if M6H_WINDOW < 360
    tx.setInputWindowInfo(sc, active);
    active.token.clear();
    active.name.clear();
#else
    auto h = sp<Handle>::make(active);
    wp<Handle> weak = h;
    tx.setInputWindowInfo(sc, h);
    h.clear();
#if M6H_WINDOW == 360
    assert(weak.promote() == tx.state.mNotDefCmpState.windowInfoHandle);
#else
    assert(!weak.promote());
#endif
#endif
    check(tx.state.stored(), token);
    assert(stage(tx, sc, Mode::Detach, nullptr, 239, 71));
    check(tx.state.stored(), nullptr);
#if M6H_WINDOW >= 360
    assert(!weak.promote());
#endif
}

void malformed(const Info& active) {
    Parcel data;
    assert(encode(active, data));
    auto wrong = active;
    wrong.token = sp<BBinder>::make();
    assert(!roundTrip(wrong, data));
    wrong = active;
    wrong.touchableRegion.orSelf(Rect(260, 0, 262, 72));
    assert(!roundTrip(wrong, data));
    auto n = data.dataSize();
    assert(data.writeInt32(0) == OK && !roundTrip(active, data));
    assert(data.setDataSize(n - 4) == OK && !roundTrip(active, data));
    Parcel missing;
    assert(!roundTrip(Info{}, missing));
}

void fields(Info info) {
    info.id = 711;
    info.globalScaleFactor = 0.75f;
    const sp<IBinder> crop = sp<BBinder>::make();
    info.touchableRegionCropHandle = crop;
    info.applicationInfo.token = sp<BBinder>::make();
    info.applicationInfo.name = "nested";
#if M6H_WINDOW == 300
    info.applicationInfo.dispatchingTimeout = 7'654'321'012;
    info.windowXScale = 0.5f;
    info.windowYScale = 2.f;
#else
    info.transform.set({2, 3, 4, 6, 8, 9, 0, 0, 1});
#endif
#if M6H_WINDOW == 310 || M6H_WINDOW == 320
    info.displayWidth = 1080;
    info.displayHeight = 2340;
#endif
#if M6H_WINDOW == 320
    info.displayOrientation = ui::Transform::ROT_90;
#endif
#if M6H_WINDOW >= 320
    info.windowToken = sp<BBinder>::make();
#endif
#if M6H_WINDOW == 330
    info.isClone = true;
#elif M6H_WINDOW >= 340
    info.focusTransferTarget = sp<BBinder>::make();
#endif
#if M6H_WINDOW >= 350
    info.canOccludePresentation = true;
    info.frame = Rect(17, 23, 256, 94);
    info.contentSize = ui::Size(239, 71);
#endif
#if M6H_WINDOW == 372
    info.opaque = true;
    info.focusGroup = 93;
    info.verifiedTransparentRegion.orSelf(Rect(7, 11, 19, 47));
#endif
    Parcel plain;
    assert(encode(info, plain) && roundTrip(info, plain));
#if M6H_WINDOW >= 360
    info.cloneLayerStackTransform.emplace().set({0, -1, 1080, 1, 0, 32, 0, 0, 1});
    Parcel clone;
    assert(encode(info, clone) && roundTrip(info, clone));
    assert(clone.dataSize() == plain.dataSize() + 6 * sizeof(float));
    assert(!roundTrip(info, plain));
#endif
#if M6H_WINDOW >= 370
    const std::string prefix(1016, 'a');
    const auto longName = prefix + "€abcdefghij";
    info.name = info.packageName = info.applicationInfo.name = longName;
    Parcel shortened;
    assert(encode(info, shortened) && !roundTrip(info, shortened));
    info.name = prefix + "[TRUNC]";
#if M6H_WINDOW == 372
    info.packageName = info.applicationInfo.name = info.name;
#endif
    assert(roundTrip(info, shortened));
#endif
}

void run() {
    const auto sc = sp<SurfaceControl>::make();
    const sp<IBinder> token = sp<BBinder>::make();
    Info empty{};
    Parcel zero;
    assert(encode(empty, zero) && zero.dataSize() == 4 && roundTrip(empty, zero));
    SurfaceComposerClient::Transaction tx;
    assert(!stage(tx, sc, Mode::Attach, token, 0, 71));
    assert(!stage(tx, sc, Mode::Attach, nullptr, 239, 71));
    assert(!stage(tx, sc, Mode::Detach, token, 239, 71) && !tx.state.what);
    assert(stage(tx, sc, Mode::Attach, token, 239, 71));
    assert(tx.mStatus == OK && tx.state.what == layer_state_t::eInputInfoChanged);
    check(tx.state.stored(), token);
    Info active = tx.state.stored();
    assert(stage(tx, sc, Mode::Detach, nullptr, 239, 71));
    check(tx.state.stored(), nullptr);
    check(active, token);
    Parcel data;
    assert(encode(active, data) && roundTrip(active, data));
    ownership(sc, active);
    malformed(active);
    fields(active);
    // API 30 stores Info directly, not inside the abstract InputWindowHandle.
#if M6H_WINDOW == 300
    const size_t handle = 0, offset = 0;
#else
    const size_t handle = sizeof(Handle);
    const auto h = sp<Handle>::make();
    const auto offset = uintptr_t(h->getInfo()) - uintptr_t(h.get());
#endif
    const auto pid = uintptr_t(&active.ownerPid) - uintptr_t(&active);
    printf("%zu %zu %zu %zu %zu\n", sizeof(Info), handle, offset, pid, data.dataSize());
}
} // namespace replay

int main() { replay::run(); }
