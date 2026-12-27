// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once
#include <stdint.h>

// Probe ABI only. Each DSO exports the same entry point with a different ID.
#define FPS_PROBE_ABI 1u
#define FPS_PROBE_ENTRY "fps_probe_backend"

typedef struct {
    uint32_t abi;
    uint32_t size;
    uint32_t id;
    uint32_t (*evaluate)(uint32_t value);
} ProbeBackend;

const ProbeBackend *fps_probe_backend(void);
