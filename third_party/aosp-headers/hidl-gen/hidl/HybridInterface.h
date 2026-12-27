#pragma once
// Minimal HybridInterface stub (hidl-gen output unavailable offline).
// Real macro = DECLARE_META_INTERFACE + hybrid cast helpers; Stage A/B
// only needs the interface to parse (no HIDL calls made).
#include <binder/IInterface.h>
#ifndef DECLARE_HYBRID_META_INTERFACE
#define DECLARE_HYBRID_META_INTERFACE(INTERFACE, V1, V2) DECLARE_META_INTERFACE(INTERFACE)
#endif
