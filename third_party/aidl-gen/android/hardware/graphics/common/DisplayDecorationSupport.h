/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --structured --stability=vintf --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl/android/hardware/graphics/common/DisplayDecorationSupport.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <android/binder_to_string.h>
#include <android/hardware/graphics/common/AlphaInterpretation.h>
#include <android/hardware/graphics/common/PixelFormat.h>
#include <binder/Parcel.h>
#include <binder/Status.h>
#include <tuple>
#include <utils/String16.h>

namespace android {
namespace hardware {
namespace graphics {
namespace common {
class LIBBINDER_EXPORTED DisplayDecorationSupport : public ::android::Parcelable {
public:
  ::android::hardware::graphics::common::PixelFormat format = ::android::hardware::graphics::common::PixelFormat(0);
  ::android::hardware::graphics::common::AlphaInterpretation alphaInterpretation = ::android::hardware::graphics::common::AlphaInterpretation(0);
  inline bool operator==(const DisplayDecorationSupport& _rhs) const {
    return std::tie(format, alphaInterpretation) == std::tie(_rhs.format, _rhs.alphaInterpretation);
  }
  inline bool operator<(const DisplayDecorationSupport& _rhs) const {
    return std::tie(format, alphaInterpretation) < std::tie(_rhs.format, _rhs.alphaInterpretation);
  }
  inline bool operator!=(const DisplayDecorationSupport& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const DisplayDecorationSupport& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const DisplayDecorationSupport& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const DisplayDecorationSupport& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::Parcelable::Stability getStability() const override { return ::android::Parcelable::Stability::STABILITY_VINTF; }
  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.hardware.graphics.common.DisplayDecorationSupport");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "DisplayDecorationSupport{";
    _aidl_os << "format: " << ::android::internal::ToString(format);
    _aidl_os << ", alphaInterpretation: " << ::android::internal::ToString(alphaInterpretation);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class DisplayDecorationSupport
}  // namespace common
}  // namespace graphics
}  // namespace hardware
}  // namespace android
