#pragma once
#include <android/hardware/graphics/common/1.1/types.h>
#include <cstdint>
// Minimal HIDL V1_2 types (values from 1.2/types.hal deltas).
namespace android { namespace hardware { namespace graphics { namespace common { namespace V1_2 {
using PixelFormat = V1_1::PixelFormat;
using BufferUsage = V1_1::BufferUsage;
using Dataspace = V1_1::Dataspace;
using ColorMode = V1_1::ColorMode;
using RenderIntent = V1_1::RenderIntent;
using Hdr = V1_0::Hdr;
} } } } } // V1_2
