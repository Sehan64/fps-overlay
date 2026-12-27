# Android 15 draw-only headers

Source: [AOSP frameworks/native, revision 9224694e64b2464dcdc03fe42740d06c08b27a88](https://android.googlesource.com/platform/frameworks/native/+/9224694e64b2464dcdc03fe42740d06c08b27a88/)
(Apache License 2.0).

Only the [API 35 build](../../scripts/build_backends.py) searches this
directory before the common headers. It uses the same platform libc++
override and generated AIDL headers. The build sets `FPS_DRAW_ONLY` and
exposes no input callbacks. Including `WindowInfo` indirectly says nothing
about the device's input layout.

## Differences from the common headers

- [GUI headers](gui/) come from `libs/gui/include/gui/`. The Android 15
  [transaction](gui/SurfaceComposerClient.h) inherits from `Parcelable`,
  has a virtual destructor and a non-const `getId()`, and owns its state
  collections. The only local edit in this set is in
  [ITransactionCompletedListener.h](gui/ITransactionCompletedListener.h):
  `<gui/JankInfo.h>` replaces a relative include to find the shared copy.
- [GraphicBuffer.h](ui/GraphicBuffer.h) comes from `libs/ui/include/ui/`.
  It predates the shared header's `DependencyMonitor` member.
- [Parcel.h](binder/Parcel.h) comes from `libs/binder/include/binder/`.
  Its `compareData()` is non-const. The [adapter](../../shim/android15_transaction.h)
  compares lengths and bytes directly and lets the NDK own each Parcel.

The shared copies of `SurfaceControl`, `JankInfo`, `DisplayState`, `LayerStack`,
`Rotation`, `Size`, `Parcelable` and `FrameTimelineInfo.aidl` match this revision
byte for byte. No additional AIDL generation is needed.

## ARM64 measurements

The following sizes and offsets are in bytes, compiled for API 35 with NDK
r30 and the platform libc++ namespace.

| Type | Size | Alignment | Field offsets or use |
|---|---:|---:|---|
| `SurfaceComposerClient::Transaction` | 352 | 8 | No direct field access |
| `gui::FrameTimelineInfo` | 56 | 8 | 44 serialized bytes including length |
| `gui::LayerMetadata` | 48 | 8 | Passed by value |
| `ui::DisplayState` | 16 | 4 | `orientation` 4, `layerStackSpaceRect` 8 |
| `ReleaseCallbackId` | 24 | 8 | `bufferId` 8, `framenumber` 16 |
| `ReleaseBufferCallback` | 48 | 16 | — |

An [Android 15 target](../../docs/research/graphics.md#android-15) is still
needed to check the firmware layout and exported symbols, round-trip a
transaction, receive callbacks and confirm the last buffer is released.
