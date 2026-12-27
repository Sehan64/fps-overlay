/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/android/gui/IWindowInfosListener.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <binder/IInterface.h>
#include <android/gui/IWindowInfosListener.h>
#include <android/gui/BnWindowInfosListener.h>
#include <binder/Delegate.h>


namespace android {
namespace gui {
class LIBBINDER_EXPORTED BnWindowInfosListener : public ::android::BnInterface<IWindowInfosListener> {
public:
  static constexpr uint32_t TRANSACTION_onWindowInfosChanged = ::android::IBinder::FIRST_CALL_TRANSACTION + 0;
  explicit BnWindowInfosListener();
  ::android::status_t onTransact(uint32_t _aidl_code, const ::android::Parcel& _aidl_data, ::android::Parcel* _aidl_reply, uint32_t _aidl_flags) override;
};  // class BnWindowInfosListener

class LIBBINDER_EXPORTED IWindowInfosListenerDelegator : public BnWindowInfosListener {
public:
  explicit IWindowInfosListenerDelegator(const ::android::sp<IWindowInfosListener> &impl) : _aidl_delegate(impl) {}

  ::android::sp<IWindowInfosListener> getImpl() { return _aidl_delegate; }
  ::android::binder::Status onWindowInfosChanged(const ::android::gui::WindowInfosUpdate& update) override {
    return _aidl_delegate->onWindowInfosChanged(update);
  }
private:
  ::android::sp<IWindowInfosListener> _aidl_delegate;
};  // class IWindowInfosListenerDelegator
}  // namespace gui
}  // namespace android
