/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/CreateSurfaceResult.aidl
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
#include <tuple>
#include <utils/String16.h>

namespace android {
namespace gui {
class LIBBINDER_EXPORTED CreateSurfaceResult : public ::android::Parcelable {
public:
  ::android::sp<::android::IBinder> handle;
  int32_t layerId = 0;
  ::android::String16 layerName;
  int32_t transformHint = 0;
  inline bool operator==(const CreateSurfaceResult& _rhs) const {
    return std::tie(handle, layerId, layerName, transformHint) == std::tie(_rhs.handle, _rhs.layerId, _rhs.layerName, _rhs.transformHint);
  }
  inline bool operator<(const CreateSurfaceResult& _rhs) const {
    return std::tie(handle, layerId, layerName, transformHint) < std::tie(_rhs.handle, _rhs.layerId, _rhs.layerName, _rhs.transformHint);
  }
  inline bool operator!=(const CreateSurfaceResult& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const CreateSurfaceResult& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const CreateSurfaceResult& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const CreateSurfaceResult& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.CreateSurfaceResult");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "CreateSurfaceResult{";
    _aidl_os << "handle: " << ::android::internal::ToString(handle);
    _aidl_os << ", layerId: " << ::android::internal::ToString(layerId);
    _aidl_os << ", layerName: " << ::android::internal::ToString(layerName);
    _aidl_os << ", transformHint: " << ::android::internal::ToString(transformHint);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class CreateSurfaceResult
}  // namespace gui
}  // namespace android
