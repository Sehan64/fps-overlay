// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#include "backend.h"

// Build variants exercise rejection of incompatible tables and failed relocations.
#ifndef TABLE_ABI
#define TABLE_ABI FPS_PROBE_ABI
#endif
#ifndef TABLE_SIZE
#define TABLE_SIZE sizeof(ProbeBackend)
#endif

static uint32_t evaluate(uint32_t value) {
#ifdef UNRESOLVED_IMPORT
    extern uint32_t fps_probe_unavailable(void);
    return value + fps_probe_unavailable();
#else
    return value * BACKEND_ID + REVISION;
#endif
}

__attribute__((visibility("default")))
const ProbeBackend *fps_probe_backend(void) {
    static const ProbeBackend table = {TABLE_ABI, TABLE_SIZE, BACKEND_ID, evaluate};
    return &table;
}
