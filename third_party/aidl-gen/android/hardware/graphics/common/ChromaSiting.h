/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --structured --stability=vintf --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl/android/hardware/graphics/common/ChromaSiting.aidl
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
namespace hardware {
namespace graphics {
namespace common {
enum class ChromaSiting : int64_t {
  NONE = 0L,
  UNKNOWN = 1L,
  SITED_INTERSTITIAL = 2L,
  COSITED_HORIZONTAL = 3L,
  COSITED_VERTICAL = 4L,
  COSITED_BOTH = 5L,
};
}  // namespace common
}  // namespace graphics
}  // namespace hardware
}  // namespace android
namespace android {
namespace hardware {
namespace graphics {
namespace common {
[[nodiscard]] static inline std::string toString(ChromaSiting val) {
  switch(val) {
  case ChromaSiting::NONE:
    return "NONE";
  case ChromaSiting::UNKNOWN:
    return "UNKNOWN";
  case ChromaSiting::SITED_INTERSTITIAL:
    return "SITED_INTERSTITIAL";
  case ChromaSiting::COSITED_HORIZONTAL:
    return "COSITED_HORIZONTAL";
  case ChromaSiting::COSITED_VERTICAL:
    return "COSITED_VERTICAL";
  case ChromaSiting::COSITED_BOTH:
    return "COSITED_BOTH";
  default:
    return std::to_string(static_cast<int64_t>(val));
  }
}
}  // namespace common
}  // namespace graphics
}  // namespace hardware
}  // namespace android
namespace android {
namespace internal {
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wc++17-extensions"
template <>
constexpr inline std::array<::android::hardware::graphics::common::ChromaSiting, 6> enum_values<::android::hardware::graphics::common::ChromaSiting> = {
  ::android::hardware::graphics::common::ChromaSiting::NONE,
  ::android::hardware::graphics::common::ChromaSiting::UNKNOWN,
  ::android::hardware::graphics::common::ChromaSiting::SITED_INTERSTITIAL,
  ::android::hardware::graphics::common::ChromaSiting::COSITED_HORIZONTAL,
  ::android::hardware::graphics::common::ChromaSiting::COSITED_VERTICAL,
  ::android::hardware::graphics::common::ChromaSiting::COSITED_BOTH,
};
#pragma clang diagnostic pop
}  // namespace internal
}  // namespace android
