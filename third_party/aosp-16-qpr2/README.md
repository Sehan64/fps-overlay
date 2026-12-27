# Android 16 QPR2 graphics headers

Source: [AOSP frameworks/native, revision fcbde2bcff56ca1d7bec9cabf8bdca5e288bf103](https://android.googlesource.com/platform/frameworks/native/+/fcbde2bcff56ca1d7bec9cabf8bdca5e288bf103/)
(Apache License 2.0).

Only the [SDK 36.1 draw-only build](../../scripts/build_backends.py) searches
this directory before the shared Android 16 headers. Both SDK 36.0 builds
use the shared headers directly.

## Source files and local edits

The [GUI headers](gui/) come from `libs/gui/include/gui/`. Three edits let
them compile without changing transaction fields, inheritance or virtual methods:

- [SurfaceComposerClient.h](gui/SurfaceComposerClient.h) omits an unused
  nonvirtual listener registration declaration and its libbase/fmt dependency.
- [SurfaceControl.h](gui/SurfaceControl.h) forward-declares `Choreographer`.
  The header only uses pointers to that type.
- [TransactionState.h](gui/TransactionState.h) explicitly includes the
  generated `EarlyWakeupInfo` binding.

[RegionSamplingDescriptor.aidl](android/gui/RegionSamplingDescriptor.aidl)
and [ISystemContentPriorityConstants.aidl](android/gui/ISystemContentPriorityConstants.aidl)
come from `libs/gui/aidl/android/gui/`. The other [AIDL files](android/gui/)
come from `libs/gui/android/gui/`. The build generates the QPR2 C++ bindings
in a temporary directory. Neither these bindings nor private device libraries
are checked in.

## How the adapter checks a transaction

[The adapter](../../shim/qpr2_transaction.h) serializes an empty transaction
locally. Its field order follows three files in this revision's `libs/gui/`:
`TransactionState.cpp` for state and listener callbacks, `LayerState.cpp` for
`InputWindowCommands`, and `SurfaceComposerClient.cpp` for `Transaction`.
The private Parcel bridge is declared in
`libs/binder/ndk/include_platform/android/binder_libbinder.h`.

The compiled header gives a [480-byte transaction](../../docs/research/graphics.md#transactions).
A phone's `libgui` may need a different allocation size, so its factory
creates the object and its virtual destructor deletes it. Missing symbols,
an unexpected virtual method table or a failed byte-for-byte Parcel round trip
disqualify the backend.
