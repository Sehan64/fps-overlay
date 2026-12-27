/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/input/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/input/aidl/android/os/IInputFlinger.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <binder/IBinder.h>
#include <binder/IInterface.h>
#include <utils/Errors.h>
#include <android/os/IInputFlinger.h>

namespace android {
namespace os {
class LIBBINDER_EXPORTED BpInputFlinger : public ::android::BpInterface<IInputFlinger> {
public:
  explicit BpInputFlinger(const ::android::sp<::android::IBinder>& _aidl_impl);
  virtual ~BpInputFlinger() = default;
  ::android::binder::Status createInputChannel(const ::std::string& name, ::android::os::InputChannelCore* _aidl_return) override;
  ::android::binder::Status removeInputChannel(const ::android::sp<::android::IBinder>& connectionToken) override;
  ::android::binder::Status setFocusedWindow(const ::android::gui::FocusRequest& request) override;
};  // class BpInputFlinger
}  // namespace os
}  // namespace android
