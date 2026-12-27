/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/IScreenCaptureListener.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <binder/IInterface.h>
#include <android/gui/IScreenCaptureListener.h>
#include <android/gui/BnScreenCaptureListener.h>
#include <binder/Delegate.h>


namespace android {
namespace gui {
class LIBBINDER_EXPORTED BnScreenCaptureListener : public ::android::BnInterface<IScreenCaptureListener> {
public:
  static constexpr uint32_t TRANSACTION_onScreenCaptureCompleted = ::android::IBinder::FIRST_CALL_TRANSACTION + 0;
  explicit BnScreenCaptureListener();
  ::android::status_t onTransact(uint32_t _aidl_code, const ::android::Parcel& _aidl_data, ::android::Parcel* _aidl_reply, uint32_t _aidl_flags) override;
};  // class BnScreenCaptureListener

class LIBBINDER_EXPORTED IScreenCaptureListenerDelegator : public BnScreenCaptureListener {
public:
  explicit IScreenCaptureListenerDelegator(const ::android::sp<IScreenCaptureListener> &impl) : _aidl_delegate(impl) {}

  ::android::sp<IScreenCaptureListener> getImpl() { return _aidl_delegate; }
  ::android::binder::Status onScreenCaptureCompleted(const ::android::gui::ScreenCaptureResults& captureResults) override {
    return _aidl_delegate->onScreenCaptureCompleted(captureResults);
  }
private:
  ::android::sp<IScreenCaptureListener> _aidl_delegate;
};  // class IScreenCaptureListenerDelegator
}  // namespace gui
}  // namespace android
