/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/IHdrLayerInfoListener.aidl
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
class LIBBINDER_EXPORTED IHdrLayerInfoListenerDelegator;

class LIBBINDER_EXPORTED IHdrLayerInfoListener : public ::android::IInterface {
public:
  typedef IHdrLayerInfoListenerDelegator DefaultDelegator;
  DECLARE_META_INTERFACE(HdrLayerInfoListener)
  virtual ::android::binder::Status onHdrLayerInfoChanged(int32_t numberOfHdrLayers, int32_t maxW, int32_t maxH, int32_t flags, float maxDesiredHdrSdrRatio) = 0;
};  // class IHdrLayerInfoListener

class LIBBINDER_EXPORTED IHdrLayerInfoListenerDefault : public IHdrLayerInfoListener {
public:
  ::android::IBinder* onAsBinder() override {
    return nullptr;
  }
  ::android::binder::Status onHdrLayerInfoChanged(int32_t /*numberOfHdrLayers*/, int32_t /*maxW*/, int32_t /*maxH*/, int32_t /*flags*/, float /*maxDesiredHdrSdrRatio*/) override {
    return ::android::binder::Status::fromStatusT(::android::UNKNOWN_TRANSACTION);
  }
};  // class IHdrLayerInfoListenerDefault
}  // namespace gui
}  // namespace android
