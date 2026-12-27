/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/IHdrConversionConstants.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <binder/IInterface.h>
#include <android/gui/IHdrConversionConstants.h>
#include <android/gui/BnHdrConversionConstants.h>
#include <binder/Delegate.h>


namespace android {
namespace gui {
class LIBBINDER_EXPORTED BnHdrConversionConstants : public ::android::BnInterface<IHdrConversionConstants> {
public:
  explicit BnHdrConversionConstants();
  ::android::status_t onTransact(uint32_t _aidl_code, const ::android::Parcel& _aidl_data, ::android::Parcel* _aidl_reply, uint32_t _aidl_flags) override;
};  // class BnHdrConversionConstants

class LIBBINDER_EXPORTED IHdrConversionConstantsDelegator : public BnHdrConversionConstants {
public:
  explicit IHdrConversionConstantsDelegator(const ::android::sp<IHdrConversionConstants> &impl) : _aidl_delegate(impl) {}

  ::android::sp<IHdrConversionConstants> getImpl() { return _aidl_delegate; }
private:
  ::android::sp<IHdrConversionConstants> _aidl_delegate;
};  // class IHdrConversionConstantsDelegator
}  // namespace gui
}  // namespace android
