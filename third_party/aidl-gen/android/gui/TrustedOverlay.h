/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/android/gui/TrustedOverlay.aidl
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
enum class TrustedOverlay : int32_t {
  UNSET = 0,
  DISABLED = 1,
  ENABLED = 2,
};
}  // namespace gui
}  // namespace android
namespace android {
namespace gui {
[[nodiscard]] static inline std::string toString(TrustedOverlay val) {
  switch(val) {
  case TrustedOverlay::UNSET:
    return "UNSET";
  case TrustedOverlay::DISABLED:
    return "DISABLED";
  case TrustedOverlay::ENABLED:
    return "ENABLED";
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
constexpr inline std::array<::android::gui::TrustedOverlay, 3> enum_values<::android::gui::TrustedOverlay> = {
  ::android::gui::TrustedOverlay::UNSET,
  ::android::gui::TrustedOverlay::DISABLED,
  ::android::gui::TrustedOverlay::ENABLED,
};
#pragma clang diagnostic pop
}  // namespace internal
}  // namespace android
