// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Compile once per SDK, never link or call these platform methods. The undefined
// symbols record the exact C++ names required by each set of headers.
#include <gui/SurfaceComposerClient.h>
#include <ui/DisplayState.h>
#include <type_traits>

using namespace android;
using Client = SurfaceComposerClient;
using Tx = Client::Transaction;

static_assert(sizeof(PhysicalDisplayId) == 8 && sizeof(ui::DisplayState) == 16);
static_assert(offsetof(ui::DisplayState, orientation) == 4);
static_assert(offsetof(ui::DisplayState, layerStackSpaceRect) == 8);
static_assert(sizeof(ReleaseCallbackId) == 24 && sizeof(ReleaseBufferCallback) == 48);
static_assert(std::is_same_v<ReleaseBufferCallback,
              std::function<void(const ReleaseCallbackId&, const sp<Fence>&, std::optional<uint32_t>)>>);
static_assert(std::has_virtual_destructor_v<Tx> && alignof(Tx) == 8);
#if __ANDROID_API__ == 33
template<class T> concept HasGetter = requires(T& tx) { tx.getId(); };
static_assert(!HasGetter<Tx> && sizeof(Tx) == 240 && sizeof(FrameTimelineInfo) == 24);
static_assert(sizeof(LayerMetadata) == 48);
static_assert(ISurfaceComposerClient::eFXSurfaceBufferState == 0x40000);
LayerMetadata metadata;
#else
static_assert(sizeof(gui::LayerMetadata) == 48);
static_assert(std::is_same_v<decltype(&Tx::getId), uint64_t (Tx::*)()>);
auto id = &Tx::getId;
#if __ANDROID_API__ == 34
static_assert(sizeof(Tx) == 328 && sizeof(gui::FrameTimelineInfo) == 40);
#elif __ANDROID_API__ == 35
static_assert(sizeof(Tx) == 352 && sizeof(gui::FrameTimelineInfo) == 56);
#else
#error Only ARM64 API 33, 34 and 35 are covered
#endif
#endif

auto client = &Client::getDefault;
auto displays = &Client::getPhysicalDisplayIds;
auto token = &Client::getPhysicalDisplayToken;
auto state = &Client::getDisplayState;
auto surface = &Client::createSurface;
auto factory = &Tx::createFromParcel;
auto clear = &Tx::clear;
auto layer = &Tx::setLayer;
auto show = &Tx::show;
auto hide = &Tx::hide;
auto position = &Tx::setPosition;
auto crop = &Tx::setBufferCrop;
auto dataspace = &Tx::setDataspace;
auto buffer = &Tx::setBuffer;
auto apply = &Tx::apply;
