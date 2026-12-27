/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --structured --stability=vintf --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl/android/hardware/graphics/common/FRect.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <android/binder_to_string.h>
#include <binder/Parcel.h>
#include <binder/Status.h>
#include <tuple>
#include <utils/String16.h>

namespace android {
namespace hardware {
namespace graphics {
namespace common {
class LIBBINDER_EXPORTED FRect : public ::android::Parcelable {
public:
  float left = 0.000000f;
  float top = 0.000000f;
  float right = 0.000000f;
  float bottom = 0.000000f;
  inline bool operator==(const FRect& _rhs) const {
    return std::tie(left, top, right, bottom) == std::tie(_rhs.left, _rhs.top, _rhs.right, _rhs.bottom);
  }
  inline bool operator<(const FRect& _rhs) const {
    return std::tie(left, top, right, bottom) < std::tie(_rhs.left, _rhs.top, _rhs.right, _rhs.bottom);
  }
  inline bool operator!=(const FRect& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const FRect& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const FRect& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const FRect& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::Parcelable::Stability getStability() const override { return ::android::Parcelable::Stability::STABILITY_VINTF; }
  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.hardware.graphics.common.FRect");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "FRect{";
    _aidl_os << "left: " << ::android::internal::ToString(left);
    _aidl_os << ", top: " << ::android::internal::ToString(top);
    _aidl_os << ", right: " << ::android::internal::ToString(right);
    _aidl_os << ", bottom: " << ::android::internal::ToString(bottom);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class FRect
}  // namespace common
}  // namespace graphics
}  // namespace hardware
}  // namespace android
