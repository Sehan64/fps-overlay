/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/EdgeExtensionParameters.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <android/binder_to_string.h>
#include <binder/Parcel.h>
#include <binder/Status.h>
#include <tuple>
#include <utils/String16.h>

namespace android {
namespace gui {
class LIBBINDER_EXPORTED EdgeExtensionParameters : public ::android::Parcelable {
public:
  bool extendRight = false;
  bool extendLeft = false;
  bool extendTop = false;
  bool extendBottom = false;
  inline bool operator==(const EdgeExtensionParameters& _rhs) const {
    return std::tie(extendRight, extendLeft, extendTop, extendBottom) == std::tie(_rhs.extendRight, _rhs.extendLeft, _rhs.extendTop, _rhs.extendBottom);
  }
  inline bool operator<(const EdgeExtensionParameters& _rhs) const {
    return std::tie(extendRight, extendLeft, extendTop, extendBottom) < std::tie(_rhs.extendRight, _rhs.extendLeft, _rhs.extendTop, _rhs.extendBottom);
  }
  inline bool operator!=(const EdgeExtensionParameters& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const EdgeExtensionParameters& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const EdgeExtensionParameters& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const EdgeExtensionParameters& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.EdgeExtensionParameters");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "EdgeExtensionParameters{";
    _aidl_os << "extendRight: " << ::android::internal::ToString(extendRight);
    _aidl_os << ", extendLeft: " << ::android::internal::ToString(extendLeft);
    _aidl_os << ", extendTop: " << ::android::internal::ToString(extendTop);
    _aidl_os << ", extendBottom: " << ::android::internal::ToString(extendBottom);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class EdgeExtensionParameters
}  // namespace gui
}  // namespace android
