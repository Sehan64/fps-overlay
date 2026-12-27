/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/DynamicDisplayInfo.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <android/binder_to_string.h>
#include <android/gui/DisplayMode.h>
#include <android/gui/FrameRateCategoryRate.h>
#include <android/gui/HdrCapabilities.h>
#include <binder/Parcel.h>
#include <binder/Status.h>
#include <cstdint>
#include <tuple>
#include <utils/String16.h>
#include <vector>

namespace android::gui {
class DisplayMode;
class FrameRateCategoryRate;
class HdrCapabilities;
}  // namespace android::gui
namespace android {
namespace gui {
class LIBBINDER_EXPORTED DynamicDisplayInfo : public ::android::Parcelable {
public:
  ::std::vector<::android::gui::DisplayMode> supportedDisplayModes;
  int32_t activeDisplayModeId = 0;
  float renderFrameRate = 0.000000f;
  ::std::vector<int32_t> supportedColorModes;
  int32_t activeColorMode = 0;
  ::android::gui::HdrCapabilities hdrCapabilities;
  bool autoLowLatencyModeSupported = false;
  bool gameContentTypeSupported = false;
  int32_t preferredBootDisplayMode = 0;
  bool hasArrSupport = false;
  ::android::gui::FrameRateCategoryRate frameRateCategoryRate;
  ::std::vector<float> supportedRefreshRates;
  inline bool operator==(const DynamicDisplayInfo& _rhs) const {
    return std::tie(supportedDisplayModes, activeDisplayModeId, renderFrameRate, supportedColorModes, activeColorMode, hdrCapabilities, autoLowLatencyModeSupported, gameContentTypeSupported, preferredBootDisplayMode, hasArrSupport, frameRateCategoryRate, supportedRefreshRates) == std::tie(_rhs.supportedDisplayModes, _rhs.activeDisplayModeId, _rhs.renderFrameRate, _rhs.supportedColorModes, _rhs.activeColorMode, _rhs.hdrCapabilities, _rhs.autoLowLatencyModeSupported, _rhs.gameContentTypeSupported, _rhs.preferredBootDisplayMode, _rhs.hasArrSupport, _rhs.frameRateCategoryRate, _rhs.supportedRefreshRates);
  }
  inline bool operator<(const DynamicDisplayInfo& _rhs) const {
    return std::tie(supportedDisplayModes, activeDisplayModeId, renderFrameRate, supportedColorModes, activeColorMode, hdrCapabilities, autoLowLatencyModeSupported, gameContentTypeSupported, preferredBootDisplayMode, hasArrSupport, frameRateCategoryRate, supportedRefreshRates) < std::tie(_rhs.supportedDisplayModes, _rhs.activeDisplayModeId, _rhs.renderFrameRate, _rhs.supportedColorModes, _rhs.activeColorMode, _rhs.hdrCapabilities, _rhs.autoLowLatencyModeSupported, _rhs.gameContentTypeSupported, _rhs.preferredBootDisplayMode, _rhs.hasArrSupport, _rhs.frameRateCategoryRate, _rhs.supportedRefreshRates);
  }
  inline bool operator!=(const DynamicDisplayInfo& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const DynamicDisplayInfo& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const DynamicDisplayInfo& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const DynamicDisplayInfo& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.DynamicDisplayInfo");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "DynamicDisplayInfo{";
    _aidl_os << "supportedDisplayModes: " << ::android::internal::ToString(supportedDisplayModes);
    _aidl_os << ", activeDisplayModeId: " << ::android::internal::ToString(activeDisplayModeId);
    _aidl_os << ", renderFrameRate: " << ::android::internal::ToString(renderFrameRate);
    _aidl_os << ", supportedColorModes: " << ::android::internal::ToString(supportedColorModes);
    _aidl_os << ", activeColorMode: " << ::android::internal::ToString(activeColorMode);
    _aidl_os << ", hdrCapabilities: " << ::android::internal::ToString(hdrCapabilities);
    _aidl_os << ", autoLowLatencyModeSupported: " << ::android::internal::ToString(autoLowLatencyModeSupported);
    _aidl_os << ", gameContentTypeSupported: " << ::android::internal::ToString(gameContentTypeSupported);
    _aidl_os << ", preferredBootDisplayMode: " << ::android::internal::ToString(preferredBootDisplayMode);
    _aidl_os << ", hasArrSupport: " << ::android::internal::ToString(hasArrSupport);
    _aidl_os << ", frameRateCategoryRate: " << ::android::internal::ToString(frameRateCategoryRate);
    _aidl_os << ", supportedRefreshRates: " << ::android::internal::ToString(supportedRefreshRates);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class DynamicDisplayInfo
}  // namespace gui
}  // namespace android
