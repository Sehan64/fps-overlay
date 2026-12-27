/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/android/gui/IWindowInfosPublisher.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <binder/IBinder.h>
#include <binder/IInterface.h>
#include <utils/Errors.h>
#include <android/gui/IWindowInfosPublisher.h>

namespace android {
namespace gui {
class LIBBINDER_EXPORTED BpWindowInfosPublisher : public ::android::BpInterface<IWindowInfosPublisher> {
public:
  explicit BpWindowInfosPublisher(const ::android::sp<::android::IBinder>& _aidl_impl);
  virtual ~BpWindowInfosPublisher() = default;
  ::android::binder::Status ackWindowInfosReceived(int64_t vsyncId, int64_t listenerId) override;
};  // class BpWindowInfosPublisher
}  // namespace gui
}  // namespace android
