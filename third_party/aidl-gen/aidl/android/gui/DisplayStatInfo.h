/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/DisplayStatInfo.aidl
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
class LIBBINDER_EXPORTED DisplayStatInfo : public ::android::Parcelable {
public:
  int64_t vsyncTime = 0L;
  int64_t vsyncPeriod = 0L;
  inline bool operator==(const DisplayStatInfo& _rhs) const {
    return std::tie(vsyncTime, vsyncPeriod) == std::tie(_rhs.vsyncTime, _rhs.vsyncPeriod);
  }
  inline bool operator<(const DisplayStatInfo& _rhs) const {
    return std::tie(vsyncTime, vsyncPeriod) < std::tie(_rhs.vsyncTime, _rhs.vsyncPeriod);
  }
  inline bool operator!=(const DisplayStatInfo& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const DisplayStatInfo& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const DisplayStatInfo& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const DisplayStatInfo& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.DisplayStatInfo");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "DisplayStatInfo{";
    _aidl_os << "vsyncTime: " << ::android::internal::ToString(vsyncTime);
    _aidl_os << ", vsyncPeriod: " << ::android::internal::ToString(vsyncPeriod);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class DisplayStatInfo
}  // namespace gui
}  // namespace android
