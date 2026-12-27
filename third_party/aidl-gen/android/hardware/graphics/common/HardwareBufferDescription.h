/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --structured --stability=vintf --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl/android/hardware/graphics/common/HardwareBufferDescription.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <android/binder_to_string.h>
#include <android/hardware/graphics/common/BufferUsage.h>
#include <android/hardware/graphics/common/PixelFormat.h>
#include <binder/Parcel.h>
#include <binder/Status.h>
#include <cstdint>
#include <tuple>
#include <utils/String16.h>

namespace android {
namespace hardware {
namespace graphics {
namespace common {
class LIBBINDER_EXPORTED HardwareBufferDescription : public ::android::Parcelable {
public:
  int32_t width = 0;
  int32_t height = 0;
  int32_t layers = 0;
  ::android::hardware::graphics::common::PixelFormat format = ::android::hardware::graphics::common::PixelFormat::UNSPECIFIED;
  ::android::hardware::graphics::common::BufferUsage usage = ::android::hardware::graphics::common::BufferUsage::CPU_READ_NEVER;
  int32_t stride = 0;
  inline bool operator==(const HardwareBufferDescription& _rhs) const {
    return std::tie(width, height, layers, format, usage, stride) == std::tie(_rhs.width, _rhs.height, _rhs.layers, _rhs.format, _rhs.usage, _rhs.stride);
  }
  inline bool operator<(const HardwareBufferDescription& _rhs) const {
    return std::tie(width, height, layers, format, usage, stride) < std::tie(_rhs.width, _rhs.height, _rhs.layers, _rhs.format, _rhs.usage, _rhs.stride);
  }
  inline bool operator!=(const HardwareBufferDescription& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const HardwareBufferDescription& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const HardwareBufferDescription& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const HardwareBufferDescription& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::Parcelable::Stability getStability() const override { return ::android::Parcelable::Stability::STABILITY_VINTF; }
  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.hardware.graphics.common.HardwareBufferDescription");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "HardwareBufferDescription{";
    _aidl_os << "width: " << ::android::internal::ToString(width);
    _aidl_os << ", height: " << ::android::internal::ToString(height);
    _aidl_os << ", layers: " << ::android::internal::ToString(layers);
    _aidl_os << ", format: " << ::android::internal::ToString(format);
    _aidl_os << ", usage: " << ::android::internal::ToString(usage);
    _aidl_os << ", stride: " << ::android::internal::ToString(stride);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class HardwareBufferDescription
}  // namespace common
}  // namespace graphics
}  // namespace hardware
}  // namespace android
