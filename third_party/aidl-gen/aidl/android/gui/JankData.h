/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/JankData.aidl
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
class LIBBINDER_EXPORTED JankData : public ::android::Parcelable {
public:
  int64_t frameVsyncId = 0L;
  int32_t jankType = 0;
  int64_t frameIntervalNs = 0L;
  int64_t scheduledAppFrameTimeNs = 0L;
  int64_t actualAppFrameTimeNs = 0L;
  inline bool operator==(const JankData& _rhs) const {
    return std::tie(frameVsyncId, jankType, frameIntervalNs, scheduledAppFrameTimeNs, actualAppFrameTimeNs) == std::tie(_rhs.frameVsyncId, _rhs.jankType, _rhs.frameIntervalNs, _rhs.scheduledAppFrameTimeNs, _rhs.actualAppFrameTimeNs);
  }
  inline bool operator<(const JankData& _rhs) const {
    return std::tie(frameVsyncId, jankType, frameIntervalNs, scheduledAppFrameTimeNs, actualAppFrameTimeNs) < std::tie(_rhs.frameVsyncId, _rhs.jankType, _rhs.frameIntervalNs, _rhs.scheduledAppFrameTimeNs, _rhs.actualAppFrameTimeNs);
  }
  inline bool operator!=(const JankData& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const JankData& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const JankData& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const JankData& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.JankData");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "JankData{";
    _aidl_os << "frameVsyncId: " << ::android::internal::ToString(frameVsyncId);
    _aidl_os << ", jankType: " << ::android::internal::ToString(jankType);
    _aidl_os << ", frameIntervalNs: " << ::android::internal::ToString(frameIntervalNs);
    _aidl_os << ", scheduledAppFrameTimeNs: " << ::android::internal::ToString(scheduledAppFrameTimeNs);
    _aidl_os << ", actualAppFrameTimeNs: " << ::android::internal::ToString(actualAppFrameTimeNs);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class JankData
}  // namespace gui
}  // namespace android
