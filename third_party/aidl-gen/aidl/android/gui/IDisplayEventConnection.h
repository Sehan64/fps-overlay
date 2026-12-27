/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/IDisplayEventConnection.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <android/gui/SchedulingPolicy.h>
#include <binder/IBinder.h>
#include <binder/IInterface.h>
#include <binder/Status.h>
#include <cstdint>
#include <gui/VsyncEventData.h>
#include <private/gui/BitTube.h>
#include <utils/StrongPointer.h>

namespace android::gui {
class SchedulingPolicy;
}  // namespace android::gui
namespace android {
namespace gui {
class LIBBINDER_EXPORTED IDisplayEventConnectionDelegator;

class LIBBINDER_EXPORTED IDisplayEventConnection : public ::android::IInterface {
public:
  typedef IDisplayEventConnectionDelegator DefaultDelegator;
  DECLARE_META_INTERFACE(DisplayEventConnection)
  virtual ::android::binder::Status stealReceiveChannel(::android::gui::BitTube* outChannel) = 0;
  virtual ::android::binder::Status setVsyncRate(int32_t count) = 0;
  virtual ::android::binder::Status requestNextVsync() = 0;
  virtual ::android::binder::Status getLatestVsyncEventData(::android::gui::ParcelableVsyncEventData* _aidl_return) = 0;
  virtual ::android::binder::Status getSchedulingPolicy(::android::gui::SchedulingPolicy* _aidl_return) = 0;
};  // class IDisplayEventConnection

class LIBBINDER_EXPORTED IDisplayEventConnectionDefault : public IDisplayEventConnection {
public:
  ::android::IBinder* onAsBinder() override {
    return nullptr;
  }
  ::android::binder::Status stealReceiveChannel(::android::gui::BitTube* /*outChannel*/) override {
    return ::android::binder::Status::fromStatusT(::android::UNKNOWN_TRANSACTION);
  }
  ::android::binder::Status setVsyncRate(int32_t /*count*/) override {
    return ::android::binder::Status::fromStatusT(::android::UNKNOWN_TRANSACTION);
  }
  ::android::binder::Status requestNextVsync() override {
    return ::android::binder::Status::fromStatusT(::android::UNKNOWN_TRANSACTION);
  }
  ::android::binder::Status getLatestVsyncEventData(::android::gui::ParcelableVsyncEventData* /*_aidl_return*/) override {
    return ::android::binder::Status::fromStatusT(::android::UNKNOWN_TRANSACTION);
  }
  ::android::binder::Status getSchedulingPolicy(::android::gui::SchedulingPolicy* /*_aidl_return*/) override {
    return ::android::binder::Status::fromStatusT(::android::UNKNOWN_TRANSACTION);
  }
};  // class IDisplayEventConnectionDefault
}  // namespace gui
}  // namespace android
