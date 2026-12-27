/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/DisplayModeSpecs.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <android/binder_to_string.h>
#include <android/gui/DisplayModeSpecs.h>
#include <binder/Parcel.h>
#include <binder/Status.h>
#include <cstdint>
#include <optional>
#include <tuple>
#include <utils/String16.h>

namespace android {
namespace gui {
class LIBBINDER_EXPORTED DisplayModeSpecs : public ::android::Parcelable {
public:
  class LIBBINDER_EXPORTED RefreshRateRanges : public ::android::Parcelable {
  public:
    class LIBBINDER_EXPORTED RefreshRateRange : public ::android::Parcelable {
    public:
      float min = 0.000000f;
      float max = 0.000000f;
      inline bool operator==(const RefreshRateRange& _rhs) const {
        return std::tie(min, max) == std::tie(_rhs.min, _rhs.max);
      }
      inline bool operator<(const RefreshRateRange& _rhs) const {
        return std::tie(min, max) < std::tie(_rhs.min, _rhs.max);
      }
      inline bool operator!=(const RefreshRateRange& _rhs) const {
        return !(*this == _rhs);
      }
      inline bool operator>(const RefreshRateRange& _rhs) const {
        return _rhs < *this;
      }
      inline bool operator>=(const RefreshRateRange& _rhs) const {
        return !(*this < _rhs);
      }
      inline bool operator<=(const RefreshRateRange& _rhs) const {
        return !(_rhs < *this);
      }

      ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
      ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
      static const ::android::String16& getParcelableDescriptor() {
        [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.DisplayModeSpecs.RefreshRateRanges.RefreshRateRange");
        return DESCRIPTOR;
      }
      inline std::string toString() const {
        std::ostringstream _aidl_os;
        _aidl_os << "RefreshRateRange{";
        _aidl_os << "min: " << ::android::internal::ToString(min);
        _aidl_os << ", max: " << ::android::internal::ToString(max);
        _aidl_os << "}";
        return _aidl_os.str();
      }
    };  // class RefreshRateRange
    ::android::gui::DisplayModeSpecs::RefreshRateRanges::RefreshRateRange physical;
    ::android::gui::DisplayModeSpecs::RefreshRateRanges::RefreshRateRange render;
    inline bool operator==(const RefreshRateRanges& _rhs) const {
      return std::tie(physical, render) == std::tie(_rhs.physical, _rhs.render);
    }
    inline bool operator<(const RefreshRateRanges& _rhs) const {
      return std::tie(physical, render) < std::tie(_rhs.physical, _rhs.render);
    }
    inline bool operator!=(const RefreshRateRanges& _rhs) const {
      return !(*this == _rhs);
    }
    inline bool operator>(const RefreshRateRanges& _rhs) const {
      return _rhs < *this;
    }
    inline bool operator>=(const RefreshRateRanges& _rhs) const {
      return !(*this < _rhs);
    }
    inline bool operator<=(const RefreshRateRanges& _rhs) const {
      return !(_rhs < *this);
    }

    ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
    ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
    static const ::android::String16& getParcelableDescriptor() {
      [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.DisplayModeSpecs.RefreshRateRanges");
      return DESCRIPTOR;
    }
    inline std::string toString() const {
      std::ostringstream _aidl_os;
      _aidl_os << "RefreshRateRanges{";
      _aidl_os << "physical: " << ::android::internal::ToString(physical);
      _aidl_os << ", render: " << ::android::internal::ToString(render);
      _aidl_os << "}";
      return _aidl_os.str();
    }
  };  // class RefreshRateRanges
  class LIBBINDER_EXPORTED IdleScreenRefreshRateConfig : public ::android::Parcelable {
  public:
    int32_t timeoutMillis = 0;
    inline bool operator==(const IdleScreenRefreshRateConfig& _rhs) const {
      return std::tie(timeoutMillis) == std::tie(_rhs.timeoutMillis);
    }
    inline bool operator<(const IdleScreenRefreshRateConfig& _rhs) const {
      return std::tie(timeoutMillis) < std::tie(_rhs.timeoutMillis);
    }
    inline bool operator!=(const IdleScreenRefreshRateConfig& _rhs) const {
      return !(*this == _rhs);
    }
    inline bool operator>(const IdleScreenRefreshRateConfig& _rhs) const {
      return _rhs < *this;
    }
    inline bool operator>=(const IdleScreenRefreshRateConfig& _rhs) const {
      return !(*this < _rhs);
    }
    inline bool operator<=(const IdleScreenRefreshRateConfig& _rhs) const {
      return !(_rhs < *this);
    }

    ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
    ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
    static const ::android::String16& getParcelableDescriptor() {
      [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.DisplayModeSpecs.IdleScreenRefreshRateConfig");
      return DESCRIPTOR;
    }
    inline std::string toString() const {
      std::ostringstream _aidl_os;
      _aidl_os << "IdleScreenRefreshRateConfig{";
      _aidl_os << "timeoutMillis: " << ::android::internal::ToString(timeoutMillis);
      _aidl_os << "}";
      return _aidl_os.str();
    }
  };  // class IdleScreenRefreshRateConfig
  int32_t defaultMode = 0;
  bool allowGroupSwitching = false;
  ::android::gui::DisplayModeSpecs::RefreshRateRanges primaryRanges;
  ::android::gui::DisplayModeSpecs::RefreshRateRanges appRequestRanges;
  ::std::optional<::android::gui::DisplayModeSpecs::IdleScreenRefreshRateConfig> idleScreenRefreshRateConfig;
  inline bool operator==(const DisplayModeSpecs& _rhs) const {
    return std::tie(defaultMode, allowGroupSwitching, primaryRanges, appRequestRanges, idleScreenRefreshRateConfig) == std::tie(_rhs.defaultMode, _rhs.allowGroupSwitching, _rhs.primaryRanges, _rhs.appRequestRanges, _rhs.idleScreenRefreshRateConfig);
  }
  inline bool operator<(const DisplayModeSpecs& _rhs) const {
    return std::tie(defaultMode, allowGroupSwitching, primaryRanges, appRequestRanges, idleScreenRefreshRateConfig) < std::tie(_rhs.defaultMode, _rhs.allowGroupSwitching, _rhs.primaryRanges, _rhs.appRequestRanges, _rhs.idleScreenRefreshRateConfig);
  }
  inline bool operator!=(const DisplayModeSpecs& _rhs) const {
    return !(*this == _rhs);
  }
  inline bool operator>(const DisplayModeSpecs& _rhs) const {
    return _rhs < *this;
  }
  inline bool operator>=(const DisplayModeSpecs& _rhs) const {
    return !(*this < _rhs);
  }
  inline bool operator<=(const DisplayModeSpecs& _rhs) const {
    return !(_rhs < *this);
  }

  ::android::status_t readFromParcel(const ::android::Parcel* _aidl_parcel) final;
  ::android::status_t writeToParcel(::android::Parcel* _aidl_parcel) const final;
  static const ::android::String16& getParcelableDescriptor() {
    [[clang::no_destroy]] static const ::android::StaticString16 DESCRIPTOR (u"android.gui.DisplayModeSpecs");
    return DESCRIPTOR;
  }
  inline std::string toString() const {
    std::ostringstream _aidl_os;
    _aidl_os << "DisplayModeSpecs{";
    _aidl_os << "defaultMode: " << ::android::internal::ToString(defaultMode);
    _aidl_os << ", allowGroupSwitching: " << ::android::internal::ToString(allowGroupSwitching);
    _aidl_os << ", primaryRanges: " << ::android::internal::ToString(primaryRanges);
    _aidl_os << ", appRequestRanges: " << ::android::internal::ToString(appRequestRanges);
    _aidl_os << ", idleScreenRefreshRateConfig: " << ::android::internal::ToString(idleScreenRefreshRateConfig);
    _aidl_os << "}";
    return _aidl_os.str();
  }
};  // class DisplayModeSpecs
}  // namespace gui
}  // namespace android
