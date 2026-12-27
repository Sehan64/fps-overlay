/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/IActivePictureListener.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <android/gui/ActivePicture.h>
#include <binder/IBinder.h>
#include <binder/IInterface.h>
#include <binder/Status.h>
#include <utils/StrongPointer.h>
#include <vector>

namespace android::gui {
class ActivePicture;
}  // namespace android::gui
namespace android {
namespace gui {
class LIBBINDER_EXPORTED IActivePictureListenerDelegator;

class LIBBINDER_EXPORTED IActivePictureListener : public ::android::IInterface {
public:
  typedef IActivePictureListenerDelegator DefaultDelegator;
  DECLARE_META_INTERFACE(ActivePictureListener)
  virtual ::android::binder::Status onActivePicturesChanged(const ::std::vector<::android::gui::ActivePicture>& activePictures) = 0;
};  // class IActivePictureListener

class LIBBINDER_EXPORTED IActivePictureListenerDefault : public IActivePictureListener {
public:
  ::android::IBinder* onAsBinder() override {
    return nullptr;
  }
  ::android::binder::Status onActivePicturesChanged(const ::std::vector<::android::gui::ActivePicture>& /*activePictures*/) override {
    return ::android::binder::Status::fromStatusT(::android::UNKNOWN_TRANSACTION);
  }
};  // class IActivePictureListenerDefault
}  // namespace gui
}  // namespace android
