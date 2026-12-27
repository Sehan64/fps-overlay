/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/IDisplayEventConnection.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <binder/IInterface.h>
#include <android/gui/IDisplayEventConnection.h>
#include <android/gui/BnDisplayEventConnection.h>
#include <binder/Delegate.h>


namespace android {
namespace gui {
class LIBBINDER_EXPORTED BnDisplayEventConnection : public ::android::BnInterface<IDisplayEventConnection> {
public:
  static constexpr uint32_t TRANSACTION_stealReceiveChannel = ::android::IBinder::FIRST_CALL_TRANSACTION + 0;
  static constexpr uint32_t TRANSACTION_setVsyncRate = ::android::IBinder::FIRST_CALL_TRANSACTION + 1;
  static constexpr uint32_t TRANSACTION_requestNextVsync = ::android::IBinder::FIRST_CALL_TRANSACTION + 2;
  static constexpr uint32_t TRANSACTION_getLatestVsyncEventData = ::android::IBinder::FIRST_CALL_TRANSACTION + 3;
  static constexpr uint32_t TRANSACTION_getSchedulingPolicy = ::android::IBinder::FIRST_CALL_TRANSACTION + 4;
  explicit BnDisplayEventConnection();
  ::android::status_t onTransact(uint32_t _aidl_code, const ::android::Parcel& _aidl_data, ::android::Parcel* _aidl_reply, uint32_t _aidl_flags) override;
};  // class BnDisplayEventConnection

class LIBBINDER_EXPORTED IDisplayEventConnectionDelegator : public BnDisplayEventConnection {
public:
  explicit IDisplayEventConnectionDelegator(const ::android::sp<IDisplayEventConnection> &impl) : _aidl_delegate(impl) {}

  ::android::sp<IDisplayEventConnection> getImpl() { return _aidl_delegate; }
  ::android::binder::Status stealReceiveChannel(::android::gui::BitTube* outChannel) override {
    return _aidl_delegate->stealReceiveChannel(outChannel);
  }
  ::android::binder::Status setVsyncRate(int32_t count) override {
    return _aidl_delegate->setVsyncRate(count);
  }
  ::android::binder::Status requestNextVsync() override {
    return _aidl_delegate->requestNextVsync();
  }
  ::android::binder::Status getLatestVsyncEventData(::android::gui::ParcelableVsyncEventData* _aidl_return) override {
    return _aidl_delegate->getLatestVsyncEventData(_aidl_return);
  }
  ::android::binder::Status getSchedulingPolicy(::android::gui::SchedulingPolicy* _aidl_return) override {
    return _aidl_delegate->getSchedulingPolicy(_aidl_return);
  }
private:
  ::android::sp<IDisplayEventConnection> _aidl_delegate;
};  // class IDisplayEventConnectionDelegator
}  // namespace gui
}  // namespace android
