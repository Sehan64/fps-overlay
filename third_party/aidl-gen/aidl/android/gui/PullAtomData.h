/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/PullAtomData.aidl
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
#include <vector>

namespace android {
namespace gui {
class LIBBINDER_EXPORTED PullAtomData : public ::android::Parcelable {
public:
  ::std::vector<uint8_t> data;
  bool success = false;
  inline bool operator==(const PullAtomData& _rhs) const {
    return std::tie(data, success) == std::tie(_rhs.data, _rhs.success);
  }
  inline bool operator<(const PullAtomData& _rhs) const {
    return std::tie(data, success) < std::tie(_rhs.data, _rhs.success);
  }
  inline bool operator!=(const PullAtomData& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const PullAtomData& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const PullAtomData& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const PullAtomData& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.PullAtomData");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "PullAtomData{";
    _aidl_os << "data: " << ::android::internal::ToString(data);
    _aidl_os << ", success: " << ::android::internal::ToString(success);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class PullAtomData
}  // namespace gui
}  // namespace android
