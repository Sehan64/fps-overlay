/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/DisplayBrightness.aidl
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
class LIBBINDER_EXPORTED DisplayBrightness : public ::android::Parcelable {
public:
  float sdrWhitePoint = 0.000000f;
  float sdrWhitePointNits = -1.000000f;
  float displayBrightness = 0.000000f;
  float displayBrightnessNits = -1.000000f;
  inline bool operator==(const DisplayBrightness& _rhs) const {
    return std::tie(sdrWhitePoint, sdrWhitePointNits, displayBrightness, displayBrightnessNits) == std::tie(_rhs.sdrWhitePoint, _rhs.sdrWhitePointNits, _rhs.displayBrightness, _rhs.displayBrightnessNits);
  }
  inline bool operator<(const DisplayBrightness& _rhs) const {
    return std::tie(sdrWhitePoint, sdrWhitePointNits, displayBrightness, displayBrightnessNits) < std::tie(_rhs.sdrWhitePoint, _rhs.sdrWhitePointNits, _rhs.displayBrightness, _rhs.displayBrightnessNits);
  }
  inline bool operator!=(const DisplayBrightness& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const DisplayBrightness& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const DisplayBrightness& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const DisplayBrightness& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.DisplayBrightness");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "DisplayBrightness{";
    _aidl_os << "sdrWhitePoint: " << ::android::internal::ToString(sdrWhitePoint);
    _aidl_os << ", sdrWhitePointNits: " << ::android::internal::ToString(sdrWhitePointNits);
    _aidl_os << ", displayBrightness: " << ::android::internal::ToString(displayBrightness);
    _aidl_os << ", displayBrightnessNits: " << ::android::internal::ToString(displayBrightnessNits);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class DisplayBrightness
}  // namespace gui
}  // namespace android
