/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/android/gui/BorderSettings.aidl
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
namespace gui {
class LIBBINDER_EXPORTED BorderSettings : public ::android::Parcelable {
public:
  float strokeWidth = 0.000000f;
  int32_t color = 0;
  inline bool operator==(const BorderSettings& _rhs) const {
    return std::tie(strokeWidth, color) == std::tie(_rhs.strokeWidth, _rhs.color);
  }
  inline bool operator<(const BorderSettings& _rhs) const {
    return std::tie(strokeWidth, color) < std::tie(_rhs.strokeWidth, _rhs.color);
  }
  inline bool operator!=(const BorderSettings& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const BorderSettings& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const BorderSettings& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const BorderSettings& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.BorderSettings");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "BorderSettings{";
    _aidl_os << "strokeWidth: " << ::android::internal::ToString(strokeWidth);
    _aidl_os << ", color: " << ::android::internal::ToString(color);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class BorderSettings
}  // namespace gui
}  // namespace android
