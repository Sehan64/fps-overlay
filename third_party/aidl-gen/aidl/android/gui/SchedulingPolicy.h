/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/SchedulingPolicy.aidl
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
class LIBBINDER_EXPORTED SchedulingPolicy : public ::android::Parcelable {
public:
  int32_t policy = 0;
  int32_t priority = 0;
  inline bool operator==(const SchedulingPolicy& _rhs) const {
    return std::tie(policy, priority) == std::tie(_rhs.policy, _rhs.priority);
  }
  inline bool operator<(const SchedulingPolicy& _rhs) const {
    return std::tie(policy, priority) < std::tie(_rhs.policy, _rhs.priority);
  }
  inline bool operator!=(const SchedulingPolicy& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const SchedulingPolicy& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const SchedulingPolicy& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const SchedulingPolicy& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.SchedulingPolicy");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "SchedulingPolicy{";
    _aidl_os << "policy: " << ::android::internal::ToString(policy);
    _aidl_os << ", priority: " << ::android::internal::ToString(priority);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class SchedulingPolicy
}  // namespace gui
}  // namespace android
