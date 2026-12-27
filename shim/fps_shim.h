// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once
#include <stddef.h>
// C ABI between Rust and the platform C++ shim. No C++ types cross here.
// Threading: all fpsi_layer_* / fpsi_input_* calls are MAIN-THREAD ONLY
// (the internal buffer-release callback is the sole binder-thread entry
// point and touches only its own shared state). Handles are not thread-safe.
// Exceptions never cross this ABI: allocating calls return nullptr / -ENOMEM.
#ifdef __cplusplus
extern "C" {
#endif
int fpsi_version(void);                 // shim ABI version (4: 3-tier WindowInfo attach)
// The host must start the shared Binder pool before using any shim operation.
int fpsi_display_size(int* out_w, int* out_h, int* out_orientation); // 0 ok, negative errno-ish
#ifdef __cplusplus
}
#endif

#ifdef __cplusplus
extern "C" {
#endif
typedef struct fpsi_layer fpsi_layer;
// Single BUFFER_STATE layer + 3 NDK AHardwareBuffers. Position/size in logical px.
fpsi_layer* fpsi_layer_create(int w, int h, const char* name, float x, float y);
// Copy tightly-packed premultiplied RGBA_8888 (w*h words; len_words MUST
// equal w*h of the layer or -EINVAL is returned) into a free buffer and
// present via Transaction::setBuffer. Returns 0 presented, 1 skipped (none
// free — caller retries later), <0 error.
int fpsi_layer_present(fpsi_layer* layer, const unsigned int* rgba_premult, size_t len_words);
int fpsi_layer_move(fpsi_layer* layer, float x, float y);
// Wake eventfd (optional): release callback writes uint64 1 (nonblocking,
// EAGAIN ignored) after freeing a buffer so Rust retries skips immediately.
// Eventfd cannot fill up like a pipe; reader drains counter each wake.
// The fd is BORROWED (no dup). Before closing/reusing it, call this with -1;
// that call waits for any in-flight release-callback write and prevents later
// callbacks from writing to the old fd.
void fpsi_layer_set_wake_fd(fpsi_layer* layer, int fd);
typedef struct fpsi_input fpsi_input;
// Create InputChannel via IInputFlinger (shell/root uid gate server-side).
// Returns the state handle (caller-owned, consume exactly once via the
// backend's detach_input, or fpsi_input_close for an unattached channel)
// and, via out_fd, a BORROWED alias of the channel fd
// owned by the shim's InputChannelCore: the caller must NEVER close it,
// and it is valid only until detach/close. nullptr on failure.
fpsi_input* fpsi_input_open(const char* name, int* out_fd);
// Attach WindowInfo (touchable = layer size) to layer via Transaction.
// mode selects the resolution strategy:
//   0  = Tier 1 (Profile): AOSP/ColorOS 16 (mInfo@+0x38; occl@0x120, pid@0x124, uid@0x128)
//   1  = Tier 1 (Profile): Transsion/Infinix 16 (mInfo@+0x10; vendorExtra288@0x120, +4)
//  -1  = Auto fallback: Tier 2 (ELF /system/lib64/libgui.so + device probe)
//        -> Tier 3 (Parcel/in-memory probe) when Tier 2 resolution/probe fails
//  -2  = Test hook: force Tier 3 (Parcel/in-memory probe) only
//  -3  = Test hook: force Tier 2 (ELF + device probe) only (no Tier 3 fallback)
// Any other mode returns -EINVAL (-22).
// All tiers probe candidate layouts on throwaway handles (distinct
// sentinel fields + displayId + touchableRegion via device writeToParcel /
// readFromParcel) BEFORE any live-handle mutation. A failed probe rejects the
// candidate (profile -> ELF -> Parcel unless forced); the live WindowInfo
// must also round-trip its token, name and bounds before submission.
// Optional out_tier receives 1=Profile, 2=Elf, 3=Parcel; out_layout receives 0=Aosp, 1=Transsion.
int fpsi_layer_attach_input(fpsi_layer* layer, fpsi_input* input, const char* pkg,
                            int pid, int uid, int mode, int* out_tier, int* out_layout);
void fpsi_input_close(fpsi_input* input); // removeInputChannel + free (closes fd)
void fpsi_layer_destroy(fpsi_layer* layer);
#ifdef __cplusplus
}
#endif
