// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Standalone adapter for the unmodified public-domain SHA-256 implementation
// from XZ Utils 5.2.5, src/liblzma/check/sha256.c (lzma-sys 0.1.20).
#pragma once
#include <endian.h>
#include <stdint.h>
#include <string.h>

#define conv32be htobe32
#define conv64be htobe64

typedef struct {
    union {
        uint8_t u8[64];
        uint32_t u32[16];
        uint64_t u64[8];
    } buffer;
    struct {
        struct {
            uint32_t state[8];
            uint64_t size;
        } sha256;
    } state;
} lzma_check_state;

void lzma_sha256_init(lzma_check_state *check);
void lzma_sha256_update(const uint8_t *buf, size_t size, lzma_check_state *check);
void lzma_sha256_finish(lzma_check_state *check);
