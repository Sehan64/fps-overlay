/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/android/gui/IWindowInfosReportedListener.aidl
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
class LIBBINDER_EXPORTED IWindowInfosReportedListenerDelegator;

class LIBBINDER_EXPORTED IWindowInfosReportedListener : public ::android::IInterface {
public:
  typedef IWindowInfosReportedListenerDelegator DefaultDelegator;
  DECLARE_META_INTERFACE(WindowInfosReportedListener)
  virtual ::android::binder::Status onWindowInfosReported() = 0;
};  // class IWindowInfosReportedListener

class LIBBINDER_EXPORTED IWindowInfosReportedListenerDefault : public IWindowInfosReportedListener {
public:
  ::android::IBinder* onAsBinder() override {
    return nullptr;
  }
  ::android::binder::Status onWindowInfosReported() override {
    return ::android::binder::Status::fromStatusT(::android::UNKNOWN_TRANSACTION);
  }
};  // class IWindowInfosReportedListenerDefault
}  // namespace gui
}  // namespace android
