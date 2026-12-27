#pragma once
#include <android/hardware/graphics/common/1.0/types.h>
#include <cstdint>
// Minimal HIDL V1_1 types (values from 1.1/types.hal deltas + RenderIntent).
namespace android { namespace hardware { namespace graphics { namespace common { namespace V1_1 {
using PixelFormat = V1_0::PixelFormat;
using BufferUsage = V1_0::BufferUsage;
using Dataspace = V1_0::Dataspace;
using ColorMode = V1_0::ColorMode;
enum class RenderIntent : int32_t { COLORIMETRIC=0, ENHANCE=1, TONE_MAP_COLORIMETRIC=2, TONE_MAP_ENHANCE=3 };
} } } } } // V1_1
