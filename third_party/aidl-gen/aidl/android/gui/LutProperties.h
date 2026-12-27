/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/LutProperties.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <android/binder_to_string.h>
#include <android/gui/LutProperties.h>
#include <array>
#include <binder/Enums.h>
#include <binder/Parcel.h>
#include <binder/Status.h>
#include <cstdint>
#include <string>
#include <tuple>
#include <utils/String16.h>
#include <vector>

namespace android {
namespace gui {
class LIBBINDER_EXPORTED LutProperties : public ::android::Parcelable {
public:
  enum class Dimension : int32_t {
    ONE_D = 1,
    THREE_D = 3,
  };
  enum class SamplingKey : int32_t {
    RGB = 0,
    MAX_RGB = 1,
    CIE_Y = 2,
  };
  ::android::gui::LutProperties::Dimension dimension = ::android::gui::LutProperties::Dimension(0);
  int32_t size = 0;
  ::std::vector<::android::gui::LutProperties::SamplingKey> samplingKeys;
  inline bool operator==(const LutProperties& _rhs) const {
    return std::tie(dimension, size, samplingKeys) == std::tie(_rhs.dimension, _rhs.size, _rhs.samplingKeys);
  }
  inline bool operator<(const LutProperties& _rhs) const {
    return std::tie(dimension, size, samplingKeys) < std::tie(_rhs.dimension, _rhs.size, _rhs.samplingKeys);
  }
  inline bool operator!=(const LutProperties& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const LutProperties& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const LutProperties& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const LutProperties& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.LutProperties");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "LutProperties{";
    _aidl_os << "dimension: " << ::android::internal::ToString(dimension);
    _aidl_os << ", size: " << ::android::internal::ToString(size);
    _aidl_os << ", samplingKeys: " << ::android::internal::ToString(samplingKeys);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class LutProperties
}  // namespace gui
}  // namespace android
namespace android {
namespace gui {
[[nodiscard]] static inline std::string toString(LutProperties::Dimension val) {
  switch(val) {
  case LutProperties::Dimension::ONE_D:
    return "ONE_D";
  case LutProperties::Dimension::THREE_D:
    return "THREE_D";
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
constexpr inline std::array<::android::gui::LutProperties::Dimension, 2> enum_values<::android::gui::LutProperties::Dimension> = {
  ::android::gui::LutProperties::Dimension::ONE_D,
  ::android::gui::LutProperties::Dimension::THREE_D,
};
#pragma clang diagnostic pop
}  // namespace internal
}  // namespace android
namespace android {
namespace gui {
[[nodiscard]] static inline std::string toString(LutProperties::SamplingKey val) {
  switch(val) {
  case LutProperties::SamplingKey::RGB:
    return "RGB";
  case LutProperties::SamplingKey::MAX_RGB:
    return "MAX_RGB";
  case LutProperties::SamplingKey::CIE_Y:
    return "CIE_Y";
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
constexpr inline std::array<::android::gui::LutProperties::SamplingKey, 3> enum_values<::android::gui::LutProperties::SamplingKey> = {
  ::android::gui::LutProperties::SamplingKey::RGB,
  ::android::gui::LutProperties::SamplingKey::MAX_RGB,
  ::android::gui::LutProperties::SamplingKey::CIE_Y,
};
#pragma clang diagnostic pop
}  // namespace internal
}  // namespace android
