/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --structured --stability=vintf --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl/android/hardware/graphics/common/PlaneLayoutComponent.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <android/binder_to_string.h>
#include <android/hardware/graphics/common/ExtendableType.h>
#include <binder/Parcel.h>
#include <binder/Status.h>
#include <cstdint>
#include <tuple>
#include <utils/String16.h>

namespace android::hardware::graphics::common {
class ExtendableType;
}  // namespace android::hardware::graphics::common
namespace android {
namespace hardware {
namespace graphics {
namespace common {
class LIBBINDER_EXPORTED PlaneLayoutComponent : public ::android::Parcelable {
public:
  ::android::hardware::graphics::common::ExtendableType type;
  int64_t offsetInBits = 0L;
  int64_t sizeInBits = 0L;
  inline bool operator==(const PlaneLayoutComponent& _rhs) const {
    return std::tie(type, offsetInBits, sizeInBits) == std::tie(_rhs.type, _rhs.offsetInBits, _rhs.sizeInBits);
  }
  inline bool operator<(const PlaneLayoutComponent& _rhs) const {
    return std::tie(type, offsetInBits, sizeInBits) < std::tie(_rhs.type, _rhs.offsetInBits, _rhs.sizeInBits);
  }
  inline bool operator!=(const PlaneLayoutComponent& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const PlaneLayoutComponent& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const PlaneLayoutComponent& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const PlaneLayoutComponent& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::Parcelable::Stability getStability() const override { return ::android::Parcelable::Stability::STABILITY_VINTF; }
  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.hardware.graphics.common.PlaneLayoutComponent");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "PlaneLayoutComponent{";
    _aidl_os << "type: " << ::android::internal::ToString(type);
    _aidl_os << ", offsetInBits: " << ::android::internal::ToString(offsetInBits);
    _aidl_os << ", sizeInBits: " << ::android::internal::ToString(sizeInBits);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class PlaneLayoutComponent
}  // namespace common
}  // namespace graphics
}  // namespace hardware
}  // namespace android
