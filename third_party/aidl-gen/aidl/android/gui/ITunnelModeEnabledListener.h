/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/ITunnelModeEnabledListener.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <binder/IBinder.h>
#include <binder/IInterface.h>
#include <binder/Status.h>
#include <utils/StrongPointer.h>

namespace android {
namespace gui {
class LIBBINDER_EXPORTED ITunnelModeEnabledListenerDelegator;

class LIBBINDER_EXPORTED ITunnelModeEnabledListener : public ::android::IInterface {
public:
  typedef ITunnelModeEnabledListenerDelegator DefaultDelegator;
  DECLARE_META_INTERFACE(TunnelModeEnabledListener)
  virtual ::android::binder::Status onTunnelModeEnabledChanged(bool enabled) = 0;
};  // class ITunnelModeEnabledListener

class LIBBINDER_EXPORTED ITunnelModeEnabledListenerDefault : public ITunnelModeEnabledListener {
public:
  ::android::IBinder* onAsBinder() override {
    return nullptr;
  }
  ::android::binder::Status onTunnelModeEnabledChanged(bool /*enabled*/) override {
    return ::android::binder::Status::fromStatusT(::android::UNKNOWN_TRANSACTION);
  }
};  // class ITunnelModeEnabledListenerDefault
}  // namespace gui
}  // namespace android
