// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once
// Device-verified values (2026-12-21): device libgui.so exports
// ConsumerBase::getSurface()/setMaxBufferCount()/detachBuffer(GB),
// BLASTBufferQueue::setFrameRate -> WB_CONSUMER_BASE_OWNS_BQ=1,
// WB_PLATFORM_API_IMPROVEMENTS=1, BQ_SETFRAMERATE=1.
// aconfig_flags.pb lists all libgui flags is_enabled=0 (runtime Java
// view); compile-time C++ values are baked in libgui.so and proven by symbols.
// BUFFER_RELEASE_CHANNEL: symbols present but layout effect unverified;
// re-measure sizes with/without before Stage B verdict.
#ifndef COM_ANDROID_GRAPHICS_LIBGUI_FLAGS
#define COM_ANDROID_GRAPHICS_LIBGUI_FLAGS(flag) \
    (__COM_##flag##_VAL)
#endif
#define __COM_WB_CONSUMER_BASE_OWNS_BQ_VAL 1
#define __COM_WB_PLATFORM_API_IMPROVEMENTS_VAL 1
#define __COM_BQ_SETFRAMERATE_VAL 1
#define __COM_WB_CAMERA3_AND_PROCESSORS_VAL 0
#define __COM_WB_LIBCAMERASERVICE_VAL 0
#define __COM_WB_UNLIMITED_SLOTS_VAL 0
#define __COM_BUFFER_RELEASE_CHANNEL_VAL 1
#define __COM_BQ_CONSUMER_ATTACH_CALLBACK_VAL 1
#define __COM_BQ_EXTENDEDALLOCATE_VAL 1
#define __COM_BQ_GL_FENCE_CLEANUP_VAL 0
