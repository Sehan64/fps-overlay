/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --structured --stability=vintf --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl/android/hardware/graphics/common/PlaneLayout.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <android/binder_to_string.h>
#include <android/hardware/graphics/common/PlaneLayoutComponent.h>
#include <binder/Parcel.h>
#include <binder/Status.h>
#include <cstdint>
#include <tuple>
#include <utils/String16.h>
#include <vector>

namespace android::hardware::graphics::common {
class PlaneLayoutComponent;
}  // namespace android::hardware::graphics::common
namespace android {
namespace hardware {
namespace graphics {
namespace common {
class LIBBINDER_EXPORTED PlaneLayout : public ::android::Parcelable {
public:
  ::std::vector<::android::hardware::graphics::common::PlaneLayoutComponent> components;
  int64_t offsetInBytes = 0L;
  int64_t sampleIncrementInBits = 0L;
  int64_t strideInBytes = 0L;
  int64_t widthInSamples = 0L;
  int64_t heightInSamples = 0L;
  int64_t totalSizeInBytes = 0L;
  int64_t horizontalSubsampling = 0L;
  int64_t verticalSubsampling = 0L;
  inline bool operator==(const PlaneLayout& _rhs) const {
    return std::tie(components, offsetInBytes, sampleIncrementInBits, strideInBytes, widthInSamples, heightInSamples, totalSizeInBytes, horizontalSubsampling, verticalSubsampling) == std::tie(_rhs.components, _rhs.offsetInBytes, _rhs.sampleIncrementInBits, _rhs.strideInBytes, _rhs.widthInSamples, _rhs.heightInSamples, _rhs.totalSizeInBytes, _rhs.horizontalSubsampling, _rhs.verticalSubsampling);
  }
  inline bool operator<(const PlaneLayout& _rhs) const {
    return std::tie(components, offsetInBytes, sampleIncrementInBits, strideInBytes, widthInSamples, heightInSamples, totalSizeInBytes, horizontalSubsampling, verticalSubsampling) < std::tie(_rhs.components, _rhs.offsetInBytes, _rhs.sampleIncrementInBits, _rhs.strideInBytes, _rhs.widthInSamples, _rhs.heightInSamples, _rhs.totalSizeInBytes, _rhs.horizontalSubsampling, _rhs.verticalSubsampling);
  }
  inline bool operator!=(const PlaneLayout& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const PlaneLayout& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const PlaneLayout& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const PlaneLayout& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::Parcelable::Stability getStability() const override { return ::android::Parcelable::Stability::STABILITY_VINTF; }
  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.hardware.graphics.common.PlaneLayout");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "PlaneLayout{";
    _aidl_os << "components: " << ::android::internal::ToString(components);
    _aidl_os << ", offsetInBytes: " << ::android::internal::ToString(offsetInBytes);
    _aidl_os << ", sampleIncrementInBits: " << ::android::internal::ToString(sampleIncrementInBits);
    _aidl_os << ", strideInBytes: " << ::android::internal::ToString(strideInBytes);
    _aidl_os << ", widthInSamples: " << ::android::internal::ToString(widthInSamples);
    _aidl_os << ", heightInSamples: " << ::android::internal::ToString(heightInSamples);
    _aidl_os << ", totalSizeInBytes: " << ::android::internal::ToString(totalSizeInBytes);
    _aidl_os << ", horizontalSubsampling: " << ::android::internal::ToString(horizontalSubsampling);
    _aidl_os << ", verticalSubsampling: " << ::android::internal::ToString(verticalSubsampling);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class PlaneLayout
}  // namespace common
}  // namespace graphics
}  // namespace hardware
}  // namespace android
