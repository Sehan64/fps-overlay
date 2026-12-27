// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Local fixtures for the public draw_trial.c loader. No Binder or compositor.
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/system_properties.h>
#include <unistd.h>

#define EXPORT __attribute__((visibility("default")))

static void record(const char *event) {
    FILE *trace = fopen("loads", "a");
    if (!trace || fprintf(trace, "%s\n", event) < 0 || fclose(trace)) _exit(111);
}

#if defined(FIXTURE_BINDER)
EXPORT void ABinderProcess_startThreadPool(void) {
    record("pool");
}
#elif defined(FIXTURE_FACTORY)
EXPORT int fps_factory_v1(void) {
    record("factory");
    return strcmp(getenv("M5R_CASE"), "success") != 0;
}
#elif defined(FIXTURE_DRAW)
// Reuse the pixel, geometry and lifetime checks, changing only the ABI tag.
#define fps_backend_v4 fixture_table
#ifdef FPS_DRAW_STRESS
#include "m5s_fixture.c"
#else
#include "m5r_fixture.c"
#endif
#undef fps_backend_v4
EXPORT const FpsBackend *fps_backend_v4(void) {
    static FpsBackend table;
    record("draw");
    table = *fixture_table();
    table.variant = (unsigned)atoi(getenv("M6F_VARIANT"));
    return &table;
}
#else
// Linked only into test copies of the trial. Trace even failed load attempts
// so a platform rejection after dlopen cannot pass the preflight check.
int __wrap___system_property_get(const char *key, char *out) {
    const char *value = NULL;
    if (!strcmp(key, "ro.build.version.sdk")) value = getenv("M6F_SDK");
    if (!strcmp(key, "ro.build.version.sdk_full")) value = getenv("M6F_FULL");
    if (!value || strlen(value) >= PROP_VALUE_MAX) _exit(111);
    return (int)strlcpy(out, value, PROP_VALUE_MAX);
}

void *__real_dlopen(const char *path, int flags);
void *__wrap_dlopen(const char *path, int flags) {
    const char *base = strrchr(path, '/');
    record(base ? base + 1 : path);
    if (flags != (RTLD_NOW | RTLD_LOCAL)) _exit(111);
    if (!strcmp(path, "libbinder_ndk.so")) path = "./binder.so";
    return __real_dlopen(path, flags);
}
#endif
