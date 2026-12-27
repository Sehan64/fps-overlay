/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/IScreenCaptureListener.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <binder/IBinder.h>
#include <binder/IInterface.h>
#include <binder/Status.h>
#include <gui/ScreenCaptureResults.h>
#include <utils/StrongPointer.h>

namespace android {
namespace gui {
class LIBBINDER_EXPORTED IScreenCaptureListenerDelegator;

class LIBBINDER_EXPORTED IScreenCaptureListener : public ::android::IInterface {
public:
  typedef IScreenCaptureListenerDelegator DefaultDelegator;
  DECLARE_META_INTERFACE(ScreenCaptureListener)
  virtual ::android::binder::Status onScreenCaptureCompleted(const ::android::gui::ScreenCaptureResults& captureResults) = 0;
};  // class IScreenCaptureListener

class LIBBINDER_EXPORTED IScreenCaptureListenerDefault : public IScreenCaptureListener {
public:
  ::android::IBinder* onAsBinder() override {
    return nullptr;
  }
  ::android::binder::Status onScreenCaptureCompleted(const ::android::gui::ScreenCaptureResults& /*captureResults*/) override {
    return ::android::binder::Status::fromStatusT(::android::UNKNOWN_TRANSACTION);
  }
};  // class IScreenCaptureListenerDefault
}  // namespace gui
}  // namespace android
