/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/input/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/input/aidl/android/os/IInputFlinger.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <android/gui/FocusRequest.h>
#include <android/os/InputChannelCore.h>
#include <binder/IBinder.h>
#include <binder/IInterface.h>
#include <binder/Status.h>
#include <string>
#include <utils/StrongPointer.h>

namespace android::gui {
class FocusRequest;
}  // namespace android::gui
namespace android::os {
class InputChannelCore;
}  // namespace android::os
namespace android {
namespace os {
class LIBBINDER_EXPORTED IInputFlingerDelegator;

class LIBBINDER_EXPORTED IInputFlinger : public ::android::IInterface {
public:
  typedef IInputFlingerDelegator DefaultDelegator;
  DECLARE_META_INTERFACE(InputFlinger)
  virtual ::android::binder::Status createInputChannel(const ::std::string& name, ::android::os::InputChannelCore* _aidl_return) = 0;
  virtual ::android::binder::Status removeInputChannel(const ::android::sp<::android::IBinder>& connectionToken) = 0;
  virtual ::android::binder::Status setFocusedWindow(const ::android::gui::FocusRequest& request) = 0;
};  // class IInputFlinger

class LIBBINDER_EXPORTED IInputFlingerDefault : public IInputFlinger {
public:
  ::android::IBinder* onAsBinder() override {
    return nullptr;
  }
  ::android::binder::Status createInputChannel(const ::std::string& /*name*/, ::android::os::InputChannelCore* /*_aidl_return*/) override {
    return ::android::binder::Status::fromStatusT(::android::UNKNOWN_TRANSACTION);
  }
  ::android::binder::Status removeInputChannel(const ::android::sp<::android::IBinder>& /*connectionToken*/) override {
    return ::android::binder::Status::fromStatusT(::android::UNKNOWN_TRANSACTION);
  }
  ::android::binder::Status setFocusedWindow(const ::android::gui::FocusRequest& /*request*/) override {
    return ::android::binder::Status::fromStatusT(::android::UNKNOWN_TRANSACTION);
  }
};  // class IInputFlingerDefault
}  // namespace os
}  // namespace android
