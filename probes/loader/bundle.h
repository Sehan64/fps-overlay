// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once
#include <stddef.h>
#include <stdint.h>

// Little-endian ARM64 disk layout, shared with scripts/loader_bundle.py.
// Stripped launcher | aligned DSOs | count entries | fixed-size footer.
#define FPS_MAX_BACKENDS 8
#define FPS_MAX_MODULES 16
#define FPS_BUNDLE_ALIGN 16384u

typedef struct {
    uint32_t id;
    uint32_t abi;
    uint64_t offset;
    uint64_t length;
    uint8_t digest[32];
} BundleEntry;

typedef struct {
    int fd;
    uint32_t count, version;
    BundleEntry entries[FPS_MAX_MODULES];
} Bundle;

// Returns NULL on success. On success the caller owns fd and closes it after
// its last load. No DSO is opened during validation.
const char *bundle_open(Bundle *bundle);
void *bundle_load(const Bundle *bundle, unsigned index, const char *soname);
