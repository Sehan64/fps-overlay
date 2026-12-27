/*
 * This file is auto-generated.  DO NOT MODIFY.
 * Using: aidl --lang=cpp --out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen --header_out=/data/data/com.termux/files/home/fps-overlay/third_party/aidl-gen -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl -I/data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/graphics/common/aidl /data/data/com.termux/files/home/fps-overlay/third_party/aosp-headers/libs/gui/aidl/android/gui/IHdrLayerInfoListener.aidl
 *
 * DO NOT CHECK THIS FILE INTO A CODE TREE (e.g. git, etc..).
 * ALWAYS GENERATE THIS FILE FROM UPDATED AIDL COMPILER
 * AS A BUILD INTERMEDIATE ONLY. THIS IS NOT SOURCE CODE.
 */
#pragma once

#include <binder/IInterface.h>
#include <android/gui/IHdrLayerInfoListener.h>
#include <android/gui/BnHdrLayerInfoListener.h>
#include <binder/Delegate.h>


namespace android {
namespace gui {
class LIBBINDER_EXPORTED BnHdrLayerInfoListener : public ::android::BnInterface<IHdrLayerInfoListener> {
public:
  static constexpr uint32_t TRANSACTION_onHdrLayerInfoChanged = ::android::IBinder::FIRST_CALL_TRANSACTION + 0;
  explicit BnHdrLayerInfoListener();
  ::android::status_t onTransact(uint32_t _aidl_code, const ::android::Parcel& _aidl_data, ::android::Parcel* _aidl_reply, uint32_t _aidl_flags) override;
};  // class BnHdrLayerInfoListener

class LIBBINDER_EXPORTED IHdrLayerInfoListenerDelegator : public BnHdrLayerInfoListener {
public:
  explicit IHdrLayerInfoListenerDelegator(const ::android::sp<IHdrLayerInfoListener> &impl) : _aidl_delegate(impl) {}

  ::android::sp<IHdrLayerInfoListener> getImpl() { return _aidl_delegate; }
  ::android::binder::Status onHdrLayerInfoChanged(int32_t numberOfHdrLayers, int32_t maxW, int32_t maxH, int32_t flags, float maxDesiredHdrSdrRatio) override {
    return _aidl_delegate->onHdrLayerInfoChanged(numberOfHdrLayers, maxW, maxH, flags, maxDesiredHdrSdrRatio);
  }
private:
  ::android::sp<IHdrLayerInfoListener> _aidl_delegate;
};  // class IHdrLayerInfoListenerDelegator
}  // namespace gui
}  // namespace android
