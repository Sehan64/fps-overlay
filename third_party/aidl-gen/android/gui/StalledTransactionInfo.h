/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/android/gui/StalledTransactionInfo.aidl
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
class LIBBINDER_EXPORTED StalledTransactionInfo : public ::android::Parcelable {
public:
  ::android::String16 layerName;
  int64_t bufferId = 0L;
  int64_t frameNumber = 0L;
  inline bool operator==(const StalledTransactionInfo& _rhs) const {
    return std::tie(layerName, bufferId, frameNumber) == std::tie(_rhs.layerName, _rhs.bufferId, _rhs.frameNumber);
  }
  inline bool operator<(const StalledTransactionInfo& _rhs) const {
    return std::tie(layerName, bufferId, frameNumber) < std::tie(_rhs.layerName, _rhs.bufferId, _rhs.frameNumber);
  }
  inline bool operator!=(const StalledTransactionInfo& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const StalledTransactionInfo& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const StalledTransactionInfo& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const StalledTransactionInfo& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.StalledTransactionInfo");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "StalledTransactionInfo{";
    _aidl_os << "layerName: " << ::android::internal::ToString(layerName);
    _aidl_os << ", bufferId: " << ::android::internal::ToString(bufferId);
    _aidl_os << ", frameNumber: " << ::android::internal::ToString(frameNumber);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class StalledTransactionInfo
}  // namespace gui
}  // namespace android
