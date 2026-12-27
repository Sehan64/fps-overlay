/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/IActivePictureListener.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <binder/IInterface.h>
#include <android/gui/IActivePictureListener.h>
#include <android/gui/BnActivePictureListener.h>
#include <binder/Delegate.h>


namespace android {
namespace gui {
class LIBBINDER_EXPORTED BnActivePictureListener : public ::android::BnInterface<IActivePictureListener> {
public:
  static constexpr uint32_t TRANSACTION_onActivePicturesChanged = ::android::IBinder::FIRST_CALL_TRANSACTION + 0;
  explicit BnActivePictureListener();
  ::android::status_t onTransact(uint32_t _aidl_code, const ::android::Parcel& _aidl_data, ::android::Parcel* _aidl_reply, uint32_t _aidl_flags) override;
};  // class BnActivePictureListener

class LIBBINDER_EXPORTED IActivePictureListenerDelegator : public BnActivePictureListener {
public:
  explicit IActivePictureListenerDelegator(const ::android::sp<IActivePictureListener> &impl) : _aidl_delegate(impl) {}

  ::android::sp<IActivePictureListener> getImpl() { return _aidl_delegate; }
  ::android::binder::Status onActivePicturesChanged(const ::std::vector<::android::gui::ActivePicture>& activePictures) override {
    return _aidl_delegate->onActivePicturesChanged(activePictures);
  }
private:
  ::android::sp<IActivePictureListener> _aidl_delegate;
};  // class IActivePictureListenerDelegator
}  // namespace gui
}  // namespace android
