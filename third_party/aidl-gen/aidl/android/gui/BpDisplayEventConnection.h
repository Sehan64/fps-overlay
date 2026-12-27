/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/IDisplayEventConnection.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <binder/IBinder.h>
#include <binder/IInterface.h>
#include <utils/Errors.h>
#include <android/gui/IDisplayEventConnection.h>

namespace android {
namespace gui {
class LIBBINDER_EXPORTED BpDisplayEventConnection : public ::android::BpInterface<IDisplayEventConnection> {
public:
  explicit BpDisplayEventConnection(const ::android::sp<::android::IBinder>& _aidl_impl);
  virtual ~BpDisplayEventConnection() = default;
  ::android::binder::Status stealReceiveChannel(::android::gui::BitTube* outChannel) override;
  ::android::binder::Status setVsyncRate(int32_t count) override;
  ::android::binder::Status requestNextVsync() override;
  ::android::binder::Status getLatestVsyncEventData(::android::gui::ParcelableVsyncEventData* _aidl_return) override;
  ::android::binder::Status getSchedulingPolicy(::android::gui::SchedulingPolicy* _aidl_return) override;
};  // class BpDisplayEventConnection
}  // namespace gui
}  // namespace android
