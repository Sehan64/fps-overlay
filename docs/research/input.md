# Touch routing and dragging

A visible overlay can still be impossible to drag. InputFlinger supplies the
socket that carries events. SurfaceFlinger tells Android **where** to send
them by publishing a window with the same connection token. The overlay needs
both, and it must leave touches outside its rectangle to the app underneath.

[Phone layouts](#android-16) · [Reading a drag](#reading-a-drag) ·
[Replies and recovery](#replies-and-recovery) · [Other releases](#what-changes-across-android-releases)

## Android 16

The [tested release](../m6k-runtime.md) supports touch on two SDK 36.0
builds. On other 36.0 builds, trying the full backend requires
`--experimental`. The 36.1 backend only draws. The launcher chooses a
[candidate](../../src/backend.rs) before it tries to open an input channel.

These two phones illustrate why the Android version alone cannot choose a
layout. The first three offsets below refer to C++ objects in memory. The
last two columns describe a separate format, the bytes read from the socket.

| Measured profile | `mInfo` in handle | Occlusion mode in info | PID / UID in info | First pointer in packet | One finger |
|---|---:|---:|---:|---:|---:|
| Infinix X6873 · Transsion16 | `0x10` | `0x124` | `0x128 / 0x12c` | 184 | 328 bytes |
| OPPO CPH2819 · Aosp16/ColorOs16 | `0x38` | `0x120` | `0x124 / 0x128` | 168 | 312 bytes |

Infinix adds a field at `0x120`. OPPO places a transform before `mInfo`.
Using the Infinix offset on OPPO made `addTouchableRegion` operate on the
wrong object and [crash in `Region::orSelf`](../evidence/prototypes.md#cross-oem-native-compatibility-2026-12-22-infinix-x6873--oppo-a6x-cph2819).
The [shim](../../shim/fps_shim.cpp) checks at compile time that `WindowInfo`
is 432 bytes. That tells us nothing about where the phone stores it.

### How a window becomes touchable

1. **Try an offscreen layer.** A separate process submits an 8 × 8 transparent
   frame and attaches a channel. It checks the dispatcher at `(−32, −32)`,
   moves to `(−24, −24)`, checks again, then removes the target. The real
   overlay waits for its own first successful frame before attaching input.
2. **Open the channel.** The shim calls the generated
   [`IInputFlinger` proxy](../../third_party/aidl-gen/android/os/IInputFlinger.cpp)
   on `inputflinger`. It checks Binder status, the exact returned name, a
   non-null token and a connected, writable, nonblocking Unix `SOCK_SEQPACKET`
   socket. The shim owns the descriptor; [Rust](../../src/touch.rs) borrows it.
3. **Check the layout.** The shim tests the fingerprint profile on disposable
   handles. If no profile passes, it can check known `libgui.so` instruction
   patterns (`Elf`), then try both known field layouts with the device's
   serializer (`Parcel`). The latter requires exactly one match. Before writing
   fields, the shim checks the default five-second timeout and scale of 1.
   It then sends distinctive owner, display and occlusion values through a
   local Parcel and reads them back before testing a touch rectangle.
4. **Publish the window.** The live handle uses the real PID, UID and channel
   token, display 0, a nonfocusable, nonmodal window and one local rectangle
   `(0, 0, width, height)`. An empty name would serialize as an absent window.
   The shim checks that a copy preserves the name, token and rectangle and
   consumes the entire Parcel. It submits the handle and position together.
   Later moves only change the layer position.
5. **Check what Android installed.** [Dispatcher verification](../../src/dispatcher.rs)
   reads `dumpsys input`. It requires one window with a nonzero token and the
   expected owner, display, focus policy and rectangle. One responsive,
   non-monitor connection must match the same name. The rectangle is in
   native panel coordinates with one pixel of tolerance at the origin. Repeated
   ColorOS reports must agree, including the connection fd. The three attempts
   share a 550 ms budget. Look for `dispatcher=verified` in the log.

The last check matters even when Binder reports success. In the pinned 36.0
sources [InputManager](https://android.googlesource.com/platform/frameworks/native/+/2827a4a16b0340ecd07c2d5a6c89991799b362bb/services/inputflinger/InputManager.cpp#256) restricts
channel creation to shell or root, while [LayerState](https://android.googlesource.com/platform/frameworks/native/+/2827a4a16b0340ecd07c2d5a6c89991799b362bb/libs/gui/LayerState.cpp#559)
can independently discard an input update without `ACCESS_SURFACE_FLINGER`.
The [shell policy](https://android.googlesource.com/platform/system/sepolicy/+/refs/heads/android16-release/private/shell.te#362)
permits service lookup; normal app UIDs cannot assume the same access.

## Reading a drag

[The decoder](../../src/input/motion.rs) reads one little-endian packet at a
time. Count offsets from the start of the [packet](https://android.googlesource.com/platform/frameworks/native/+/2827a4a16b0340ecd07c2d5a6c89991799b362bb/include/input/InputTransport.h#64),
including the 8-byte header. For SDK 36.0 MOTION messages:

- Type is `1` at byte 0. The dispatch sequence is at 4, event ID at 8,
  pointer count at 12, source at 28, display at 32 and action at 68.
- Require 1–16 pointers. Subtract `count × 144` from the packet length.
  Only 168 or 184 bytes may remain. A verified profile fixes that offset at
  attach. Otherwise the first valid touchscreen packet fixes it for the
  channel. Screen bounds help with that first decision only; rotation can
  make the last known bounds stale.
- Within each 144-byte record, the ID is at +0, tool type at +4, axis mask
  at +8, packed floats at +16 and `isResampled` at +136. Android's
  [BitSet64](https://android.googlesource.com/platform/system/core/+/refs/heads/android16-release/libutils/include/utils/BitSet.h#179)
  numbers axes from the most significant bit. X and Y occupy bits 63 and 62.
  The decoder requires both, validates all populated values and rejects
  duplicate IDs, IDs outside 0–31 and invalid action indices.

Use the **raw transform at byte 144** for dragging. The transform at 104
returns window coordinates, which move with the overlay. Both packet matrices
store `a, b, c, d, tx, ty`. For comparison, the
[window Parcel](https://android.googlesource.com/platform/frameworks/native/+/2827a4a16b0340ecd07c2d5a6c89991799b362bb/libs/gui/WindowInfo.cpp#62) writes `tx` before `c`.

```text
logical x = a*x + b*y + tx
logical y = c*x + d*y + ty
```

In a [landscape capture](../../tests/fixtures/README.md), the panel reported
`(864, 200)`. The packet supplied `(0, 1, −1, 0, 0, 1224)`, giving the expected
logical position `(200, 360)`. No extra rotation is needed.

Only a touchscreen on display 0 controls the [drag](../../src/model.rs).
The first finger owns it by ID, even when its record moves in the array.
Lifting that finger ends the drag; another finger cannot take over. A change
in display geometry cancels the old gesture and clamps the overlay to the new
bounds. The launcher checks geometry every 500 ms and on DOWN.

## Replies and recovery

The [receiver](../../src/touch.rs) owes the dispatcher one FINISHED reply
for each dispatched event, including events it ignores. For SDK 36.0 the
[encoder](../../src/input.rs) writes 24 bytes: type 2 at byte 0, the original
sequence at 4, handled at 8, seven zero bytes and the monotonic receipt time
in nanoseconds at 16. Echo the sequence, not the event ID. A valid TIMELINE
(type 6, 32 bytes, sequence zero, presentation after GPU completion) is
itself a reply. The receiver skips it without acknowledging it.

Rust reads at most 32 packets per wake. If sending would block, it saves
whole replies in order and requests `POLLOUT`. At 32 queued replies it stops
reading. A short send, a reply waiting 250 ms or a disconnected peer ends
the gesture. A malformed event with a usable sequence gets a negative reply
when the socket permits.

The [recovery path](../../src/main.rs) assumes an unsuccessful transaction
might still have installed a window. Detach publishes a fresh named window
with no token, no touch area and no channel, removes the original channel
by token and drops the descriptor. Android's removal wrapper can return
success without forwarding the dispatcher's result. Before recreating the
layer in draw-only mode, the overlay destroys the old one and verifies that
both the window and connection are gone. If it can't confirm removal, it
stops graphics.

## What changes across Android releases

The table describes [AOSP source revisions](compatibility.md#source-revisions).
The [ARM64 layout test](../../tests/m6h_matrix.py) checks the packet
sizes against the declarations in `InputTransport.h` and `Input.h`. Sequence,
count and first pointer are byte offsets. Stride is the size of one pointer.

| SDK | Sequence | Count | First pointer | Stride | One finger | FINISHED |
|---|---:|---:|---:|---:|---:|---:|
| 30 | 8 | 136 | 144 | 136 | 280 | 16 |
| 31 | 4 | 152 | 160 | 136 | 296 | 24 |
| 32 | 4 | 156 | 160 | 136 | 296 | 24 |
| 33 | 4 | 12 | 168 | 136 | 304 | 24 |
| 34, 35, 36.0, 36.1, 37.0, 37.2 | 4 | 12 | 168 | 144 | 312 | 24 |

**Equal lengths can hide incompatible messages.** SDK 31 puts the pointer
count where 32 puts the display height. With per-window rotation enabled,
31 derives rotation from the window matrix; 32 reads the orientation at
byte 144. SDK 30 uses direct raw coordinates and a 32-bit handled field at
byte 12 with no timestamp. SDK 33 introduces the raw matrix and a separate
TOUCH_MODE message. SDK 34 adds `isResampled` and alignment padding. On
37.2, FOCUS and DRAG grow to 20 and 32 bytes respectively.

**Channel creation also changed.** These method numbers come from the
[offline Binder replay](../../shim/m6h_channel.h). They describe different
interfaces; the launcher never tries alternate codes on a live service.

| SDK | Open / remove | What goes through Binder |
|---|---|---|
| 30 | Register 2 / unregister 3 | The client makes the pair. Both calls send the server name, token and retained server fd. |
| 31 | Create 2 / remove 3 | The service returns a token, UTF-16 name and fd. Remove by token from here on. |
| 32–34 | Create 1 / remove 2 | Same payload as 31. Removing `setInputWindows` shifted the method numbers. |
| 35–37.2 | Create 1 / remove 2 | A [size-prefixed Core object](../../third_party/aidl-gen/android/os/InputChannelCore.cpp) holds a UTF-16 name, file descriptor parcelable and token. |

Through 35 the two endpoint names end in ` (server)` and ` (client)`.
From 36.0 both use the requested name. The connection dump changes
`monitor` to `isFocusMonitor` in 36.1.

**Window ownership matters even when the setter signature matches.**
The [window replay](../../shim/m6h_window.h) distinguishes these cases:

- SDK 30 copies `InputWindowInfo` directly, 31 copies it into a new handle,
  and 32–35 copy `gui::WindowInfo` into a new handle. SDK 32 adds orientation
  and a separate window token. The 33 codec uses `inputConfig` and ends with
  a clone flag. SDK 34 replaces that flag with a focus-transfer Binder;
  35 adds content size and a presentation flag.
- Both Android 16 revisions take a handle by value and serialize an optional
  clone transform. [36.0](https://android.googlesource.com/platform/frameworks/native/+/2827a4a16b0340ecd07c2d5a6c89991799b362bb/libs/gui/SurfaceComposerClient.cpp#1924) retains
  the handle; [36.1](https://android.googlesource.com/platform/frameworks/native/+/fcbde2bcff56ca1d7bec9cabf8bdca5e288bf103/libs/gui/SurfaceComposerClient.cpp#1985)
  dereferences it immediately and copies the data.
- Both 37 revisions take a handle by const reference, copy the data and
  truncate long window names. SDK 37.2 also truncates package and application
  names. Its window codec adds opacity, focus group and a verified
  transparent region. The replay checks the optional transform after those
  fields. Window updates now reach the dispatcher through InputReader.

## Replay and device checks

The [replay commands](../qualification.md#replay-touch-input) exercise
an injected local Binder, [window codecs](../../tests/m6h_window.py) with
local SDK 36 Parcel, Region and Transform implementations, and
[constructed packets](../../src/input/replay.rs). Only `Wire::Sdk36` is
compiled into the launcher. The nine checked-in packets are single-finger
Infinix captures. The OPPO replay uses a reconstructed packet matching its
measured shape.

For a new build, capture actual packets and dispatcher reports. Test edge
coordinates (an absent zero-valued axis currently fails validation), two
fingers, rotation and cancellation. Verify drags move the target, outside
touches reach a lower window and removing the overlay clears both dispatcher
lists. SDK 30 also needs proof that unregister removes the original fd watch
after Binder duplicates the descriptor. Compare the [offline results](../evidence/portability.md#m6h-native-touch-adapters-2026-12-27)
with the [two-phone routing checks](../m6k-runtime.md#what-was-measured).

[All guides](README.md) · [Layer creation](graphics.md#surface-creation) · [Packet fixtures](../../tests/fixtures/README.md)
