/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/ITunnelModeEnabledListener.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <binder/IInterface.h>
#include <android/gui/ITunnelModeEnabledListener.h>
#include <android/gui/BnTunnelModeEnabledListener.h>
#include <binder/Delegate.h>


namespace android {
namespace gui {
class LIBBINDER_EXPORTED BnTunnelModeEnabledListener : public ::android::BnInterface<ITunnelModeEnabledListener> {
public:
  static constexpr uint32_t TRANSACTION_onTunnelModeEnabledChanged = ::android::IBinder::FIRST_CALL_TRANSACTION + 0;
  explicit BnTunnelModeEnabledListener();
  ::android::status_t onTransact(uint32_t _aidl_code, const ::android::Parcel& _aidl_data, ::android::Parcel* _aidl_reply, uint32_t _aidl_flags) override;
};  // class BnTunnelModeEnabledListener

class LIBBINDER_EXPORTED ITunnelModeEnabledListenerDelegator : public BnTunnelModeEnabledListener {
public:
  explicit ITunnelModeEnabledListenerDelegator(const ::android::sp<ITunnelModeEnabledListener> &impl) : _aidl_delegate(impl) {}

  ::android::sp<ITunnelModeEnabledListener> getImpl() { return _aidl_delegate; }
  ::android::binder::Status onTunnelModeEnabledChanged(bool enabled) override {
    return _aidl_delegate->onTunnelModeEnabledChanged(enabled);
  }
private:
  ::android::sp<ITunnelModeEnabledListener> _aidl_delegate;
};  // class ITunnelModeEnabledListenerDelegator
}  // namespace gui
}  // namespace android
