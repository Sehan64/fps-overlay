/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/LayerCaptureArgs.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <android/binder_to_string.h>
#include <android/gui/CaptureArgs.h>
#include <binder/IBinder.h>
#include <binder/Parcel.h>
#include <binder/Status.h>
#include <tuple>
#include <utils/String16.h>

namespace android::gui {
class CaptureArgs;
}  // namespace android::gui
namespace android {
namespace gui {
class LIBBINDER_EXPORTED LayerCaptureArgs : public ::android::Parcelable {
public:
  ::android::gui::CaptureArgs captureArgs;
  ::android::sp<::android::IBinder> layerHandle;
  bool childrenOnly = false;
  inline bool operator==(const LayerCaptureArgs& _rhs) const {
    return std::tie(captureArgs, layerHandle, childrenOnly) == std::tie(_rhs.captureArgs, _rhs.layerHandle, _rhs.childrenOnly);
  }
  inline bool operator<(const LayerCaptureArgs& _rhs) const {
    return std::tie(captureArgs, layerHandle, childrenOnly) < std::tie(_rhs.captureArgs, _rhs.layerHandle, _rhs.childrenOnly);
  }
  inline bool operator!=(const LayerCaptureArgs& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const LayerCaptureArgs& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const LayerCaptureArgs& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const LayerCaptureArgs& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.LayerCaptureArgs");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "LayerCaptureArgs{";
    _aidl_os << "captureArgs: " << ::android::internal::ToString(captureArgs);
    _aidl_os << ", layerHandle: " << ::android::internal::ToString(layerHandle);
    _aidl_os << ", childrenOnly: " << ::android::internal::ToString(childrenOnly);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class LayerCaptureArgs
}  // namespace gui
}  // namespace android
