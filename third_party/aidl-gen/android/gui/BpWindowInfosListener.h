/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/android/gui/IWindowInfosListener.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <binder/IBinder.h>
#include <binder/IInterface.h>
#include <utils/Errors.h>
#include <android/gui/IWindowInfosListener.h>

namespace android {
namespace gui {
class LIBBINDER_EXPORTED BpWindowInfosListener : public ::android::BpInterface<IWindowInfosListener> {
public:
  explicit BpWindowInfosListener(const ::android::sp<::android::IBinder>& _aidl_impl);
  virtual ~BpWindowInfosListener() = default;
  ::android::binder::Status onWindowInfosChanged(const ::android::gui::WindowInfosUpdate& update) override;
};  // class BpWindowInfosListener
}  // namespace gui
}  // namespace android
