/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --structured --stability=vintf --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl/android/hardware/graphics/common/ExtendableType.aidl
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
#include <string>
#include <tuple>
#include <utils/String16.h>

namespace android {
namespace hardware {
namespace graphics {
namespace common {
class LIBBINDER_EXPORTED ExtendableType : public ::android::Parcelable {
public:
  ::std::string name;
  int64_t value = 0L;
  inline bool operator==(const ExtendableType& _rhs) const {
    return std::tie(name, value) == std::tie(_rhs.name, _rhs.value);
  }
  inline bool operator<(const ExtendableType& _rhs) const {
    return std::tie(name, value) < std::tie(_rhs.name, _rhs.value);
  }
  inline bool operator!=(const ExtendableType& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const ExtendableType& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const ExtendableType& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const ExtendableType& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::Parcelable::Stability getStability() const override { return ::android::Parcelable::Stability::STABILITY_VINTF; }
  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.hardware.graphics.common.ExtendableType");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "ExtendableType{";
    _aidl_os << "name: " << ::android::internal::ToString(name);
    _aidl_os << ", value: " << ::android::internal::ToString(value);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class ExtendableType
}  // namespace common
}  // namespace graphics
}  // namespace hardware
}  // namespace android
