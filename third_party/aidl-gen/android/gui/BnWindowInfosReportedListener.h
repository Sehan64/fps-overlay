/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/android/gui/IWindowInfosReportedListener.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <binder/IInterface.h>
#include <android/gui/IWindowInfosReportedListener.h>
#include <android/gui/BnWindowInfosReportedListener.h>
#include <binder/Delegate.h>


namespace android {
namespace gui {
class LIBBINDER_EXPORTED BnWindowInfosReportedListener : public ::android::BnInterface<IWindowInfosReportedListener> {
public:
  static constexpr uint32_t TRANSACTION_onWindowInfosReported = ::android::IBinder::FIRST_CALL_TRANSACTION + 0;
  explicit BnWindowInfosReportedListener();
  ::android::status_t onTransact(uint32_t _aidl_code, const ::android::Parcel& _aidl_data, ::android::Parcel* _aidl_reply, uint32_t _aidl_flags) override;
};  // class BnWindowInfosReportedListener

class LIBBINDER_EXPORTED IWindowInfosReportedListenerDelegator : public BnWindowInfosReportedListener {
public:
  explicit IWindowInfosReportedListenerDelegator(const ::android::sp<IWindowInfosReportedListener> &impl) : _aidl_delegate(impl) {}

  ::android::sp<IWindowInfosReportedListener> getImpl() { return _aidl_delegate; }
  ::android::binder::Status onWindowInfosReported() override {
    return _aidl_delegate->onWindowInfosReported();
  }
private:
  ::android::sp<IWindowInfosReportedListener> _aidl_delegate;
};  // class IWindowInfosReportedListenerDelegator
}  // namespace gui
}  // namespace android
