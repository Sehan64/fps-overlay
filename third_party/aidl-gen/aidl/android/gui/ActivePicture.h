/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/ActivePicture.aidl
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
class LIBBINDER_EXPORTED ActivePicture : public ::android::Parcelable {
public:
  int32_t layerId = 0;
  int32_t ownerUid = 0;
  int64_t pictureProfileId = 0L;
  inline bool operator==(const ActivePicture& _rhs) const {
    return std::tie(layerId, ownerUid, pictureProfileId) == std::tie(_rhs.layerId, _rhs.ownerUid, _rhs.pictureProfileId);
  }
  inline bool operator<(const ActivePicture& _rhs) const {
    return std::tie(layerId, ownerUid, pictureProfileId) < std::tie(_rhs.layerId, _rhs.ownerUid, _rhs.pictureProfileId);
  }
  inline bool operator!=(const ActivePicture& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const ActivePicture& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const ActivePicture& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const ActivePicture& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.ActivePicture");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "ActivePicture{";
    _aidl_os << "layerId: " << ::android::internal::ToString(layerId);
    _aidl_os << ", ownerUid: " << ::android::internal::ToString(ownerUid);
    _aidl_os << ", pictureProfileId: " << ::android::internal::ToString(pictureProfileId);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class ActivePicture
}  // namespace gui
}  // namespace android
