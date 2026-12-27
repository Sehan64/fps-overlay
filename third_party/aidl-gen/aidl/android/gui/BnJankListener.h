/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/IJankListener.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <binder/IInterface.h>
#include <android/gui/IJankListener.h>
#include <android/gui/BnJankListener.h>
#include <binder/Delegate.h>


namespace android {
namespace gui {
class LIBBINDER_EXPORTED BnJankListener : public ::android::BnInterface<IJankListener> {
public:
  static constexpr uint32_t TRANSACTION_onJankData = ::android::IBinder::FIRST_CALL_TRANSACTION + 0;
  explicit BnJankListener();
  ::android::status_t onTransact(uint32_t _aidl_code, const ::android::Parcel& _aidl_data, ::android::Parcel* _aidl_reply, uint32_t _aidl_flags) override;
};  // class BnJankListener

class LIBBINDER_EXPORTED IJankListenerDelegator : public BnJankListener {
public:
  explicit IJankListenerDelegator(const ::android::sp<IJankListener> &impl) : _aidl_delegate(impl) {}

  ::android::sp<IJankListener> getImpl() { return _aidl_delegate; }
  ::android::binder::Status onJankData(const ::std::vector<::android::gui::JankData>& data) override {
    return _aidl_delegate->onJankData(data);
  }
private:
  ::android::sp<IJankListener> _aidl_delegate;
};  // class IJankListenerDelegator
}  // namespace gui
}  // namespace android
