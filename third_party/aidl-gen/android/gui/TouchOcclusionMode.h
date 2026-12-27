/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/android/gui/TouchOcclusionMode.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <array>
#include <binder/Enums.h>
#include <cstdint>
#include <string>

namespace android {
namespace gui {
enum class TouchOcclusionMode : int32_t {
  BLOCK_UNTRUSTED = 0,
  USE_OPACITY = 1,
  ALLOW = 2,
  ftl_last = 2,
};
}  // namespace gui
}  // namespace android
namespace android {
namespace gui {
[[nodiscard]] static inline std::string toString(TouchOcclusionMode val) {
  switch(val) {
  case TouchOcclusionMode::BLOCK_UNTRUSTED:
    return "BLOCK_UNTRUSTED";
  case TouchOcclusionMode::USE_OPACITY:
    return "USE_OPACITY";
  case TouchOcclusionMode::ALLOW:
    return "ALLOW";
  default:
    return std::to_string(static_cast<int32_t>(val));
  }
}
}  // namespace gui
}  // namespace android
namespace android {
namespace internal {
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wc++17-extensions"
template <>
constexpr inline std::array<::android::gui::TouchOcclusionMode, 4> enum_values<::android::gui::TouchOcclusionMode> = {
  ::android::gui::TouchOcclusionMode::BLOCK_UNTRUSTED,
  ::android::gui::TouchOcclusionMode::USE_OPACITY,
  ::android::gui::TouchOcclusionMode::ALLOW,
  ::android::gui::TouchOcclusionMode::ftl_last,
};
#pragma clang diagnostic pop
}  // namespace internal
}  // namespace android
