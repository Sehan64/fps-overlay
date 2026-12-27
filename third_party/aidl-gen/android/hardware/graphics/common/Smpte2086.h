/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --structured --stability=vintf --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl/android/hardware/graphics/common/Smpte2086.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <android/binder_to_string.h>
#include <android/hardware/graphics/common/XyColor.h>
#include <binder/Parcel.h>
#include <binder/Status.h>
#include <tuple>
#include <utils/String16.h>

namespace android::hardware::graphics::common {
class XyColor;
}  // namespace android::hardware::graphics::common
namespace android {
namespace hardware {
namespace graphics {
namespace common {
class LIBBINDER_EXPORTED Smpte2086 : public ::android::Parcelable {
public:
  ::android::hardware::graphics::common::XyColor primaryRed;
  ::android::hardware::graphics::common::XyColor primaryGreen;
  ::android::hardware::graphics::common::XyColor primaryBlue;
  ::android::hardware::graphics::common::XyColor whitePoint;
  float maxLuminance = 0.000000f;
  float minLuminance = 0.000000f;
  inline bool operator==(const Smpte2086& _rhs) const {
    return std::tie(primaryRed, primaryGreen, primaryBlue, whitePoint, maxLuminance, minLuminance) == std::tie(_rhs.primaryRed, _rhs.primaryGreen, _rhs.primaryBlue, _rhs.whitePoint, _rhs.maxLuminance, _rhs.minLuminance);
  }
  inline bool operator<(const Smpte2086& _rhs) const {
    return std::tie(primaryRed, primaryGreen, primaryBlue, whitePoint, maxLuminance, minLuminance) < std::tie(_rhs.primaryRed, _rhs.primaryGreen, _rhs.primaryBlue, _rhs.whitePoint, _rhs.maxLuminance, _rhs.minLuminance);
  }
  inline bool operator!=(const Smpte2086& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const Smpte2086& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const Smpte2086& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const Smpte2086& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::Parcelable::Stability getStability() const override { return ::android::Parcelable::Stability::STABILITY_VINTF; }
  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.hardware.graphics.common.Smpte2086");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "Smpte2086{";
    _aidl_os << "primaryRed: " << ::android::internal::ToString(primaryRed);
    _aidl_os << ", primaryGreen: " << ::android::internal::ToString(primaryGreen);
    _aidl_os << ", primaryBlue: " << ::android::internal::ToString(primaryBlue);
    _aidl_os << ", whitePoint: " << ::android::internal::ToString(whitePoint);
    _aidl_os << ", maxLuminance: " << ::android::internal::ToString(maxLuminance);
    _aidl_os << ", minLuminance: " << ::android::internal::ToString(minLuminance);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class Smpte2086
}  // namespace common
}  // namespace graphics
}  // namespace hardware
}  // namespace android
