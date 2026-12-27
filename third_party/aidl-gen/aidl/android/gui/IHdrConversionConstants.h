/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/IHdrConversionConstants.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <binder/IBinder.h>
#include <binder/IInterface.h>
#include <binder/Status.h>
#include <cstdint>
#include <utils/StrongPointer.h>

namespace android {
namespace gui {
class LIBBINDER_EXPORTED IHdrConversionConstantsDelegator;

class LIBBINDER_EXPORTED IHdrConversionConstants : public ::android::IInterface {
public:
  typedef IHdrConversionConstantsDelegator DefaultDelegator;
  DECLARE_META_INTERFACE(HdrConversionConstants)
  enum : int32_t { HdrConversionModePassthrough = 1 };
  enum : int32_t { HdrConversionModeAuto = 2 };
  enum : int32_t { HdrConversionModeForce = 3 };
};  // class IHdrConversionConstants

class LIBBINDER_EXPORTED IHdrConversionConstantsDefault : public IHdrConversionConstants {
public:
  ::android::IBinder* onAsBinder() override {
    return nullptr;
  }
};  // class IHdrConversionConstantsDefault
}  // namespace gui
}  // namespace android
