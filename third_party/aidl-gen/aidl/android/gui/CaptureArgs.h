/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/CaptureArgs.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <android/binder_to_string.h>
#include <android/gui/ARect.h>
#include <binder/IBinder.h>
#include <binder/Parcel.h>
#include <binder/Status.h>
#include <cstdint>
#include <tuple>
#include <utils/String16.h>
#include <vector>

namespace android::gui {
class ARect;
}  // namespace android::gui
namespace android {
namespace gui {
class LIBBINDER_EXPORTED CaptureArgs : public ::android::Parcelable {
public:
  int32_t pixelFormat = 1;
  ::android::gui::ARect sourceCrop;
  float frameScaleX = 1.000000f;
  float frameScaleY = 1.000000f;
  bool captureSecureLayers = false;
  int32_t uid = -1;
  int32_t dataspace = 0;
  bool allowProtected = false;
  bool grayscale = false;
  ::std::vector<::android::sp<::android::IBinder>> excludeHandles;
  bool hintForSeamlessTransition = false;
  inline bool operator==(const CaptureArgs& _rhs) const {
    return std::tie(pixelFormat, sourceCrop, frameScaleX, frameScaleY, captureSecureLayers, uid, dataspace, allowProtected, grayscale, excludeHandles, hintForSeamlessTransition) == std::tie(_rhs.pixelFormat, _rhs.sourceCrop, _rhs.frameScaleX, _rhs.frameScaleY, _rhs.captureSecureLayers, _rhs.uid, _rhs.dataspace, _rhs.allowProtected, _rhs.grayscale, _rhs.excludeHandles, _rhs.hintForSeamlessTransition);
  }
  inline bool operator<(const CaptureArgs& _rhs) const {
    return std::tie(pixelFormat, sourceCrop, frameScaleX, frameScaleY, captureSecureLayers, uid, dataspace, allowProtected, grayscale, excludeHandles, hintForSeamlessTransition) < std::tie(_rhs.pixelFormat, _rhs.sourceCrop, _rhs.frameScaleX, _rhs.frameScaleY, _rhs.captureSecureLayers, _rhs.uid, _rhs.dataspace, _rhs.allowProtected, _rhs.grayscale, _rhs.excludeHandles, _rhs.hintForSeamlessTransition);
  }
  inline bool operator!=(const CaptureArgs& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const CaptureArgs& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const CaptureArgs& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const CaptureArgs& _rhs) const {
    return !(_rhs < *this);
  }

  enum : int32_t { UNSET_UID = -1 };
  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.CaptureArgs");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "CaptureArgs{";
    _aidl_os << "pixelFormat: " << ::android::internal::ToString(pixelFormat);
    _aidl_os << ", sourceCrop: " << ::android::internal::ToString(sourceCrop);
    _aidl_os << ", frameScaleX: " << ::android::internal::ToString(frameScaleX);
    _aidl_os << ", frameScaleY: " << ::android::internal::ToString(frameScaleY);
    _aidl_os << ", captureSecureLayers: " << ::android::internal::ToString(captureSecureLayers);
    _aidl_os << ", uid: " << ::android::internal::ToString(uid);
    _aidl_os << ", dataspace: " << ::android::internal::ToString(dataspace);
    _aidl_os << ", allowProtected: " << ::android::internal::ToString(allowProtected);
    _aidl_os << ", grayscale: " << ::android::internal::ToString(grayscale);
    _aidl_os << ", excludeHandles: " << ::android::internal::ToString(excludeHandles);
    _aidl_os << ", hintForSeamlessTransition: " << ::android::internal::ToString(hintForSeamlessTransition);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class CaptureArgs
}  // namespace gui
}  // namespace android
