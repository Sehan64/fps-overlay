/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/IJankListener.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <android/gui/JankData.h>
#include <binder/IBinder.h>
#include <binder/IInterface.h>
#include <binder/Status.h>
#include <utils/StrongPointer.h>
#include <vector>

namespace android::gui {
class JankData;
}  // namespace android::gui
namespace android {
namespace gui {
class LIBBINDER_EXPORTED IJankListenerDelegator;

class LIBBINDER_EXPORTED IJankListener : public ::android::IInterface {
public:
  typedef IJankListenerDelegator DefaultDelegator;
  DECLARE_META_INTERFACE(JankListener)
  virtual ::android::binder::Status onJankData(const ::std::vector<::android::gui::JankData>& data) = 0;
};  // class IJankListener

class LIBBINDER_EXPORTED IJankListenerDefault : public IJankListener {
public:
  ::android::IBinder* onAsBinder() override {
    return nullptr;
  }
  ::android::binder::Status onJankData(const ::std::vector<::android::gui::JankData>& /*data*/) override {
    return ::android::binder::Status::fromStatusT(::android::UNKNOWN_TRANSACTION);
  }
};  // class IJankListenerDefault
}  // namespace gui
}  // namespace android
