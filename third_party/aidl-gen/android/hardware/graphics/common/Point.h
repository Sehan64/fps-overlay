/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --structured --stability=vintf --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl/android/hardware/graphics/common/Point.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <android/binder_to_string.h>
#include <binder/Parcel.h>
#include <binder/Status.h>
#include <cstdint>
#include <tuple>
#include <utils/String16.h>

namespace android {
namespace hardware {
namespace graphics {
namespace common {
class LIBBINDER_EXPORTED Point : public ::android::Parcelable {
public:
  int32_t x = 0;
  int32_t y = 0;
  inline bool operator==(const Point& _rhs) const {
    return std::tie(x, y) == std::tie(_rhs.x, _rhs.y);
  }
  inline bool operator<(const Point& _rhs) const {
    return std::tie(x, y) < std::tie(_rhs.x, _rhs.y);
  }
  inline bool operator!=(const Point& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const Point& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const Point& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const Point& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::Parcelable::Stability getStability() const override { return ::android::Parcelable::Stability::STABILITY_VINTF; }
  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.hardware.graphics.common.Point");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "Point{";
    _aidl_os << "x: " << ::android::internal::ToString(x);
    _aidl_os << ", y: " << ::android::internal::ToString(y);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class Point
}  // namespace common
}  // namespace graphics
}  // namespace hardware
}  // namespace android
