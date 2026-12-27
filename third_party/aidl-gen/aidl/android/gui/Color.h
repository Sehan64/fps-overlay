/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/Color.aidl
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
namespace gui {
class LIBBINDER_EXPORTED Color : public ::android::Parcelable {
public:
  float r = 0.000000f;
  float g = 0.000000f;
  float b = 0.000000f;
  float a = 0.000000f;
  inline bool operator==(const Color& _rhs) const {
    return std::tie(r, g, b, a) == std::tie(_rhs.r, _rhs.g, _rhs.b, _rhs.a);
  }
  inline bool operator<(const Color& _rhs) const {
    return std::tie(r, g, b, a) < std::tie(_rhs.r, _rhs.g, _rhs.b, _rhs.a);
  }
  inline bool operator!=(const Color& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const Color& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const Color& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const Color& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.Color");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "Color{";
    _aidl_os << "r: " << ::android::internal::ToString(r);
    _aidl_os << ", g: " << ::android::internal::ToString(g);
    _aidl_os << ", b: " << ::android::internal::ToString(b);
    _aidl_os << ", a: " << ::android::internal::ToString(a);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class Color
}  // namespace gui
}  // namespace android
