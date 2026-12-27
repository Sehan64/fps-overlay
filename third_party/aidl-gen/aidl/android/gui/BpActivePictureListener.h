/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/IActivePictureListener.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <binder/IBinder.h>
#include <binder/IInterface.h>
#include <utils/Errors.h>
#include <android/gui/IActivePictureListener.h>

namespace android {
namespace gui {
class LIBBINDER_EXPORTED BpActivePictureListener : public ::android::BpInterface<IActivePictureListener> {
public:
  explicit BpActivePictureListener(const ::android::sp<::android::IBinder>& _aidl_impl);
  virtual ~BpActivePictureListener() = default;
  ::android::binder::Status onActivePicturesChanged(const ::std::vector<::android::gui::ActivePicture>& activePictures) override;
};  // class BpActivePictureListener
}  // namespace gui
}  // namespace android
