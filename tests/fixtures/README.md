# Touch captures and Android source checksums

The nine `.bin` files are single-finger `MOTION` packets from an Infinix
X6873 running Android 16 (SDK 36.0). The [input probe](../../probes/m1c_input.cpp)
saved each 328-byte packet directly from the input channel on 2026-12-21.
The `.sha256` files pin [Android sources](../../docs/research/compatibility.md#source-revisions)
for the build and offline tests.

## Replay the swipe

The probe recorded `adb shell input swipe 200 360 600 650 500` in three
orientations. To replay all nine captures in the [Rust tests](../../src/input.rs),
run this from the project root:

```sh
cargo test --offline input::tests::golden_
```

Compare decoded fields, allowing for rounding in MOVE coordinates. The
sequence, event ID, event and down times, and HMAC can change between swipes.
These are physical panel coordinates (1224 × 2720) for the portrait captures:

| File | Masked action | ID | X | Y | Pressure | Size | Axis mask |
|---|---|---:|---:|---:|---:|---:|---|
| `motion_down.bin` | 0 DOWN | 0 | 200 | 360 | 1 | 1 | `0xf000000000000000` |
| `motion_move_mid.bin` | 2 MOVE | 0 | 393.60 | 500.36 | 1 | 1 | `0xf000000000000000` |
| `motion_up.bin` | 1 UP | 0 | 600 | 650 | 0 (absent) | 1 | `0xd000000000000000` |

Android's [BitSet64](../../third_party/aosp-headers/libutils/include/utils/BitSet.h)
counts from the most significant bit. Axis `a` uses bit `63 − a`. Count the
set bits above it to find its packed float index. X, Y, pressure and size
are axes 0–3. On UP the pressure bit is clear, so the third float is **size**.

## Rotation

Each prefix below pairs with `down.bin`, `move_mid.bin` and `up.bin`.
The [decoder](../../src/input/motion.rs) uses the packet's raw transform at
byte 144 to convert physical coordinates to display coordinates. The window
transform at byte 104 moves with the overlay, so it cannot track a drag
in display coordinates. There is no capture for rotation 2.

| Prefix | Rotation | Raw transform | Physical → logical |
|---|---:|---|---|
| `motion_` | 0 | `(1, 0, 0, 1, 0, 0)` | `(x, y)` |
| `landscape_` | 1 | `(0, 1, −1, 0, 0, 1224)` | `(y, 1224 − x)` |
| `reverse_` | 3 | `(0, −1, 1, 0, 2720, 0)` | `(2720 − y, x)` |

| Action | Landscape: physical → logical | Reverse landscape: physical → logical |
|---|---|---|
| DOWN | (864, 200) → (200, 360) | (360, 2520) → (200, 360) |
| MOVE | (723.06, 394.40) → (394.40, 500.94) | (500.36, 2326.40) → (393.60, 500.36) |
| UP | (574, 600) → (600, 650) | (650, 2120) → (600, 650) |

## Measured Infinix wire layout

All offsets below are **bytes from the start of the packet**. The 8-byte
header, 176-byte fixed body and one 144-byte pointer add up to 328 bytes.

| Bytes | Contents, in order |
|---|---|
| 0–7 | Type (1 = MOTION), nonzero sequence (`u32` each) |
| 8–23 | Event ID (`i32`), pointer count (`u32`), event time (`i64`) |
| 24–35 | Device ID, source, display ID (`i32` each) |
| 36–67 | HMAC (32 bytes) |
| 68–87 | Action, action button, flags, meta state, button state (4 bytes each) |
| 88–95 | Classification (`u8`), 3 bytes padding, edge flags |
| 96–103 | Down time (`i64`) |
| 104–127 | Window transform: `dsdx, dtdx, dtdy, dsdy, tx, ty` (6 × `f32`) |
| 128–143 | X/Y precision, X/Y cursor (4 × `f32`) |
| 144–167 | Raw transform (same order as the window transform) |
| 168–183 | Unknown Infinix fields; the four words read `0, 1, 0, 0` in all captures |

Pointer `i` starts at `184 + i × 144` on this device. Count the next offsets
from the **start of the pointer**:

| Bytes | Contents |
|---|---|
| 0–7 | Pointer ID and tool type (`i32` each) |
| 8–15 | Axis mask (`u64`), start of `PointerCoords` |
| 16–135 | Up to 30 packed `f32` values |
| 136 | `isResampled` (offset 128 within `PointerCoords`) |
| 137–143 | Padding |

## What the captures cover

On SDK 36.0, subtracting `144 × pointerCount` from the packet length must
leave 184 bytes here or [168 on OPPO](../../docs/research/input.md#android-16).
The channel keeps its initial layout. Display bounds help infer it once;
they can go stale on rotation. The decoder checks all 1–16 pointers for
valid records, unique IDs, valid action indices, X/Y axes, finite values
and usable transforms. The dispatcher gets a [24-byte FINISHED reply](../../docs/research/input.md#replies-and-recovery)
with the original sequence.

The [other layouts](../../src/input/replay.rs) and two-finger tests use
constructed packets. The [receiver](../../src/touch.rs) tracks the first
finger by ID even if its array index changes. Lifting it ends the drag.
The [device tests](../../docs/evidence/prototypes.md#post-fix-verification-exact-commands--key-output)
checked that behavior. Verifying
the pointer indices on a new device still requires a two-finger capture.
