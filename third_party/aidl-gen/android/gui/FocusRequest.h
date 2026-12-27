/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/android/gui/FocusRequest.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <android/binder_to_string.h>
#include <binder/IBinder.h>
#include <binder/Parcel.h>
#include <binder/Status.h>
#include <cstdint>
#include <string>
#include <tuple>
#include <utils/String16.h>

namespace android {
namespace gui {
class LIBBINDER_EXPORTED FocusRequest : public ::android::Parcelable {
public:
  ::android::sp<::android::IBinder> token;
  ::std::string windowName;
  int64_t timestamp = 0L;
  int32_t displayId = 0;
  inline bool operator==(const FocusRequest& _rhs) const {
    return std::tie(token, windowName, timestamp, displayId) == std::tie(_rhs.token, _rhs.windowName, _rhs.timestamp, _rhs.displayId);
  }
  inline bool operator<(const FocusRequest& _rhs) const {
    return std::tie(token, windowName, timestamp, displayId) < std::tie(_rhs.token, _rhs.windowName, _rhs.timestamp, _rhs.displayId);
  }
  inline bool operator!=(const FocusRequest& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const FocusRequest& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const FocusRequest& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const FocusRequest& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.FocusRequest");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "FocusRequest{";
    _aidl_os << "token: " << ::android::internal::ToString(token);
    _aidl_os << ", windowName: " << ::android::internal::ToString(windowName);
    _aidl_os << ", timestamp: " << ::android::internal::ToString(timestamp);
    _aidl_os << ", displayId: " << ::android::internal::ToString(displayId);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class FocusRequest
}  // namespace gui
}  // namespace android
