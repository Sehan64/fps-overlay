// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// A different SDK's DSO may link successfully. Its entry point must still
// refuse activation before Binder, any private transaction or layer.
#include <dlfcn.h>
#include <stdio.h>
#include "fps_backend.h"

// Test executable only. Resolve the SDK 33/34 relocations on a newer host
// so the DSO can reach its SDK guard. No missing method may be called.
#ifdef FPS_TEST_BUFFER_SYMBOL
void unexpected_buffer_call(void) __asm__(FPS_TEST_BUFFER_SYMBOL);
void unexpected_buffer_call(void) { __builtin_trap(); }
#endif
#ifdef FPS_TEST_CREATE_SYMBOL
void unexpected_create_call(void) __asm__(FPS_TEST_CREATE_SYMBOL);
void unexpected_create_call(void) { __builtin_trap(); }
#endif
#ifdef FPS_TEST_METADATA_SYMBOL
void unexpected_metadata_call(void) __asm__(FPS_TEST_METADATA_SYMBOL);
void unexpected_metadata_call(void) { __builtin_trap(); }
#endif
#ifdef FPS_TEST_VTABLE_SYMBOL
// LayerMetadata's vtable is a data relocation. No usable virtual calls.
const void *const metadata_table[6] __asm__(FPS_TEST_VTABLE_SYMBOL) = {0};
#endif

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    void *handle = dlopen(argv[1], RTLD_NOW | RTLD_LOCAL);
    if (!handle) {
        fprintf(stderr, "%s\n", dlerror());
        return 1;
    }
    const FpsBackend *(*query)(void) = dlsym(handle, "fps_backend_v4");
    if (!query) {
        fprintf(stderr, "%s\n", dlerror());
        return 1;
    }
    if (query()) {
        fprintf(stderr, "unexpected backend activation: %s\n", argv[1]);
        return 1;
    }
    printf("PASS %s: DSO loaded, entry refused activation\n", argv[1]);
    return 0;
}
