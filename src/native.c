// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Shared by the launcher and the terminal-only client. This only walks the
// current link map; it never opens a library or starts Binder.
#define _GNU_SOURCE
#include <link.h>
#include <string.h>

static int has_runtime(struct dl_phdr_info *info, size_t size, void *data) {
    (void)size;
    (void)data;
    if (!info->dlpi_name) return 0;
    const char *last = strrchr(info->dlpi_name, '/');
    const char *name = last ? last + 1 : info->dlpi_name;
    return !strcmp(name, "libart.so") || !strcmp(name, "libartd.so") ||
           !strcmp(name, "libandroid_runtime.so");
}

const char *fps_native_check(void) {
    return dl_iterate_phdr(has_runtime, NULL) ? "runtime: ART or android_runtime mapped" : NULL;
}
