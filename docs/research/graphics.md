# Drawing a native overlay

The overlay draws into three reusable buffers and gives them directly to
SurfaceFlinger, Android's compositor. A single layer holds both the pixels
and their position. The Rust client owns the session; a small C++ library
handles the platform objects behind the [v4 C interface](../../shim/fps_backend.h).

**What works on a phone:** the [M6k release](../m6k-runtime.md) passed full
and draw-only tests on the Infinix X6873 and OPPO CPH2819, both SDK 36.0.
SDK 36.1 has an experimental draw-only path. The other graphics modules in
[the package](../m6j-matrix.md) run only in separate trials. The comparisons
below refer to the ARM64 [source revisions](compatibility.md#source-revisions); an Android
version alone doesn't tell us what a phone's libraries export.

[Surface creation](#surface-creation) · [C++ library](#platform-libc) ·
[Transaction formats](#transactions) · [Buffer reuse](#buffers-and-release) ·
[Public NDK limits](#public-ndk-limits)

## Surface creation

[The shim](../../shim/fps_shim.cpp) calls
`SurfaceComposerClient::getDefault()` and creates an RGBA layer with no
parent. The `0x40000` flag (`eFXSurfaceBufferState`) lets the client submit
buffers directly. The initial transaction sets the layer order to 2,000,000,
shows the layer, crops to the buffer, sets the sRGB color space and places
it at the requested coordinates. Moving it later needs only `setPosition`
and `apply`. No repaint is necessary for a drag.

The early BLASTBufferQueue prototype crashed during drawing in 15 of 20
runs, including crashes in release callbacks. Direct `setBuffer` completed
all 20 runs of 60 frames. The [original comparison](../evidence/prototypes.md#m1b-stage-b-classification-2026-12-21-mid-loop-crashes-1520)
explains why the production path has no queue or separate container layer.

For display size, the shim looks up a physical display ID, its Binder token
and `ui::DisplayState`. On 36.0 the first ID identifies the default display.
Use `layerStackSpaceRect` in the current orientation; swapping width and
height again would give the wrong drag bounds. [Rust](../../src/main.rs)
refreshes those bounds every 500 ms, even when FPS is idle. The first ID on
36.1 and 37 identifies the front internal display, which need not be the
active primary. Multi-display behavior remains unverified.

A valid handle and a successful `apply` don't prove that the layer reached
the screen. SurfaceFlinger checks permission to insert a root layer. The
[launcher trial](../../src/backend.rs) creates, moves and removes a transparent
8×8 layer off screen in a separate process. Full mode also checks the
[input window](input.md) at both positions. Only visible pixels at the
expected coordinates establish that the real overlay appeared.

## Platform libc++

The [Infinix symbol check](../evidence/prototypes.md#pre-existing-platform-libc-abi-probe-2026-12-20)
found `std::__1` in the system libraries and `std::__ndk1` in Termux's
`libc++_shared.so`. C++ values cross into `libgui`, including smart pointers
and callback objects. Even a pointer-sized `sp<T>` has a constructor and
destructor; declaring the call as a plain pointer return in Rust would
change the ARM64 calling convention.

[The build](../../scripts/build_backends.py) puts the [namespace override](../../third_party/libcxx-aosp/ndk-override/__config_site)
before the NDK headers, uses `-nostdlib++` and links the platform `libc++.so`.
If the audit finds `__ndk1` imports or an embedded library search path,
check the include order and linker inputs first. The system library copies
are build inputs only.

The ARM64 checks pin `std::string` and `std::vector` to 24 bytes each,
`std::optional<unsigned>` to 8 and `std::function<void()>` to 48. The
[real-header probe](../evidence/prototypes.md#m1b-stage-a-2026-12-21-effect-layer--setcolor--pass-core-path)
measured `String8` at 8 bytes and `gui::LayerMetadata` at 48. The 16-byte
`String8` in the failed prototype was a hand-written stand-in. A passing
size check catches build drift; it cannot detect every vendor change.

## Transactions

A transaction groups changes to a layer, such as moving it and replacing its
buffer. The phone's `libgui` defines how that object lives in memory and how
to serialize it into a Binder message (a Parcel). Both formats can change.

The [OPPO crash investigation](../evidence/prototypes.md#cross-oem-native-compatibility-2026-12-22-infinix-x6873--oppo-a6x-cph2819)
found that ColorOS added 312 bytes inside `layer_state_t`. The old shim
ran a locally compiled destructor on a vendor object and crashed. The
estimated `Transaction` sizes from the device libraries were 352 bytes on
Infinix and 384 on OPPO.

**SDK 36.0.** The shim looks for a const `getId()` and no exported transaction
vtable. It calls the device constructor once in a 16-byte-aligned, 1,024-byte
block and reuses that one object on the main thread. It calls the exported
`Transaction::clear()` on the whole object between operations. Clearing
resets state; it doesn't destroy the object. Neither the storage margin nor
the old `mState` offset of 8 is a guarantee for another build.

**SDK 36.1.** The [QPR2 adapter](../../shim/qpr2_transaction.h) instead asks
`libgui` to allocate a `Parcelable` transaction. It checks the virtual method
table before any virtual call, including deletion. The factory must consume
the entire empty parcel and write identical bytes back. This revision's
`clear()` generates a fresh transaction ID. Its pinned headers give a
480-byte object, but the serialized input is only 148 bytes. Actual QPR2
allocation, visible output and cleanup still need a matching phone.

These are **local factory inputs**. The shim lets `libgui` build and send
the actual display transaction. An `AParcel` wraps a platform `Parcel`;
they aren't interchangeable pointers. The older adapters (30–33) use a
120-byte platform `Parcel` object. Adapters using `AParcel_viewPlatformParcel`
keep the owning `AParcel` alive for the entire call.

| SDK | Empty payload (bytes) | What follows the layer and buffer in `setBuffer` |
|---|---:|---|
| 30 | 52 | Nothing; completion reports the previous release |
| 31, 32 | 96 | Release ID, callback; set the frame number separately |
| 33 | 104 | Fence, frame number, callback |
| 34 | 120 | Fence, frame number, producer ID, callback |
| 35 | 136 | As 34, plus dequeue time |
| 36.0 | 144 (comparison only) | Same as 35 |
| 36.1 | 148 | Same as 35 |
| 37.0 | 172 | As 35, but callback by const reference |
| 37.2 | 188 or 192 | Same as 37.0; factory framing differs |

## Buffers and release

**A submission can succeed while the previous buffer is still in use.**
The release callback returns ownership. It can also carry a fence, a signal
that tells the producer when the hardware has finished reading the pixels.

Before submitting, the launcher starts its Binder pool to receive release
callbacks. [The slot tracker](../../shim/release_slots.h) keeps a separate
submission number (ticket) and release fence for each of the three buffers.

1. Reserve a free slot with a new ticket. If all three are busy, return `1`
   and retry the pending frame later. A negative result signals failure.
2. Lock the `AHardwareBuffer` and copy exactly `width × height` premultiplied
   RGBA pixels, row by row using the actual stride. One probe returned a
   stride of 512 pixels for a width of 500. Unlock before submission.
3. Cancel a failed reservation locally before `setBuffer`. A failed unlock
   also retires the pool. Once `setBuffer` starts, even an unsuccessful
   `apply` may deliver a callback, so the producer can no longer cancel the
   ticket itself.
4. On SDK 33 and later, match the buffer ID and frame number to the captured
   slot and ticket. The callback saves the fence and wakes the producer.
   It holds shared slot state, never the layer. An old or duplicate callback
   cannot release a later frame in the same slot.
5. Check the fence without blocking the Binder thread. Reuse requires both
   the release and a signaled fence, unless the release carries no fence.
   A transaction commit or a presentation timestamp cannot substitute.

`AHardwareBuffer_to_GraphicBuffer` is a [private `libnativewindow` bridge](../evidence/prototypes.md#ahardwarebuffer-migration-2026-12-22-libuiso-dropped-from-dt_needed).
It returns a view of the same allocation. Assigning the result to
`sp<GraphicBuffer>` adds a strong reference. Teardown clears that reference
and releases the owning hardware buffer handle once.

On 36.0, teardown revokes the borrowed wake descriptor, submits a null
buffer and hides the layer. `unsetBuffer` would only cancel a pending change.
The checked path used in trials, recovery and stress runs allows one second
for outstanding releases and fences. Normal shutdown doesn't wait for that
drain. [Slot tests](../../tests/release_slots.cpp) cover rollback, delayed
fences and stale callbacks.

## Public NDK limits

A standalone shell process has no host window. The public NDK constructors
create a child of an existing `ASurfaceControl` or suitable `ANativeWindow`.
The public input receiver also needs a host transfer token. The overlay uses
private `libgui` for the root and publishes its own input window.

API 36's `ASurfaceTransaction_setBufferWithRelease` covers part of frame
submission. It doesn't establish that a private surface pointer can be passed
to that API. There is also a dependency issue: on [the tested Infinix](../evidence/prototypes.md#native-portability-baseline-2026-12-23),
`libandroid.so` directly needs `libandroid_runtime.so`, which the
[native runtime check](../../src/native.c) rejects if mapped. The shim uses
the public hardware buffer API for CPU access and `libgui` for transactions.

## Android 11 through 12L

The [legacy adapters](../../shim/legacy_draw.cpp) accept one physical display
on stack zero. Android 11 uses a null `SurfaceControl*` parent, the display
viewport, `setCrop` and an integer destination frame. Android 12 and 12L use
an empty Binder handle, layer stack dimensions, `setBufferCrop` and
`setPosition`. On 12L the adapter also checks the primary display ID.

[Release handling](../../shim/legacy_release.h) differs by version:

- **11:** No per-buffer release ID is available. Submit one replacement at a
  time. If A is showing and B replaces it, B's completion can free **A** only
  after A's previous-release fence signals. B's own presentation fence cannot
  free B.
- **12 and 12L:** Send the ticket separately with `setFrameNumber`. Match the
  release to the hardware buffer ID and ticket, then join it with completion.
  A dropped frame can be released first. Only a confirmed drop can retire
  without a real fence. 12L adds a listener endpoint check and changes the
  surface statistics from 112 to 120 bytes.

On all three, a null update cannot reliably detach the last displayed buffer.
The adapter substitutes a fourth, transparent buffer it never writes again.
It drains the three producer slots before hiding the layer and checking
removal. [Local replay](../../tests/m6g_release.cpp) simulates these callbacks;
[device checks](../qualification.md#android-11-through-12l) must verify the
real fences, pixels and removal.

## Android 13

`createSurface` takes unsigned flags and `android::LayerMetadata` by value.
The [SDK 33 adapter](../../shim/android13_backend.h) expects a transaction
vtable and neither form of `getId()`. Its [empty parcel](../../shim/android13_transaction.h)
has a 36-byte prefix, a 20-byte raw timeline, a 28-byte null Binder and five
empty words. The transaction keeps the ID generated by the constructor;
the parcel carries no ID.

Here [a null buffer cancels the change](https://android.googlesource.com/platform/frameworks/native/+/2fe7eddf185ecb63223eeadc58804f9bf6cbd426/libs/gui/SurfaceComposerClient.cpp#1500).
[Teardown](../../shim/android13_teardown.h)
retires every slot, hides the layer, clears transaction references and drops
`SurfaceControl`. The [observer](../../shim/android13_observer.h) must have
seen the exact `name#layerId` before it can confirm disappearance. Removal
and release share a one-second deadline. A destructor may return an acquire
fence, so a successful drain permits dropping ownership, never another CPU
write. The [teardown test](../../tests/m5o_teardown.cpp) models late releases.

## Android 14

Surface creation now takes signed flags and `android::gui::LayerMetadata`
by value. The [six-argument `setBuffer`](https://android.googlesource.com/platform/frameworks/native/+/dac2b8cba53eee8eaafeef667130d82d9e9471fc/libs/gui/SurfaceComposerClient.cpp#1676)
adds a producer ID and accepts null to detach the buffer. The
[ARM64 comparison](../../tests/m5l_graphics.cpp) measured 328 bytes for the transaction,
up from 240 in the Android 13 headers. Neither measurement determines how
much memory to allocate on a vendor build.

Android 14 and 15 share an [initializer](../../shim/android15_transaction.h).
Both factories read a zero ID from the local fixture and preserve it through
`clear()`. After a byte-for-byte round trip, the adapter destroys the object
without freeing its storage, calls the platform constructor in that same
allocation and checks the result. Only the ID may change. Its upper half
must be this process's PID and its lower half a nonzero counter. The zero ID
must never reach SurfaceFlinger.

## Android 15

The timeline gains two 64-bit skipped-frame fields, growing from 28 to 44
serialized bytes. The [Android 14 codec test](../../tests/m5l_parcel.cpp)
can read the longer timeline successfully and then write a shorter one.
That's why the initializer checks both consumption and re-encoding. The
Android 15 headers also give a 352-byte transaction and a
[seventh `setBuffer` argument](https://android.googlesource.com/platform/frameworks/native/+/9224694e64b2464dcdc03fe42740d06c08b27a88/libs/gui/include/gui/SurfaceComposerClient.h#568),
`dequeueTime`. A default value doesn't remove that argument from
the binary interface.

All required imports for this draw module were found in the SDK 36 link
fixtures. That only establishes a symbol match. The [Android 15 experiment](../qualification.md#run-individual-checks)
still needs an ARM64 Android 15 target for actual creation, drawing and release.

## Android 17

The [two adapters](../../shim/android17_transaction.h) take layer metadata
and the release callback by const reference. Keep both alive through the
call. The copy of the callback that `libgui` retains can outlive the layer.
Both builds require a single physical display on stack zero.

SDK 37.0 uses `createFromParcel`. SDK 37.2 uses
`createFromParcelWithoutPresence` and reads the platform's out-of-process
rendering flag. An absent or changing flag blocks the trial. When enabled,
[the writer](https://android.googlesource.com/platform/frameworks/native/+/593e3052380a5890d9c5fcefcda1e7275f6a2c01/libs/gui/TransactionState.cpp#121)
adds one four-byte count to the 188-byte body. The ordinary writer adds another
four-byte presence marker, so **192 bytes can describe two different
formats**. Check both writers, including the marker, the new transaction ID
and the invalidated origin PID after `clear()`. The [parcel tests](../../tests/m6f_parcel.cpp)
exercise both forms; the [device trials](../qualification.md#android-17)
remain separate for each revision.

[All guides](README.md) · [Rendering the pixels](rendering.md) · [Attaching input](input.md#android-16)
