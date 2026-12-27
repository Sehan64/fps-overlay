// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// M5r/M5s/M5t and M6f/g: one disposable process, one private library.
// The external watchdog bounds loading, screenshot handshakes and teardown.
#include "fps_backend.h"
#include <dlfcn.h>
#include <limits.h>
#include <link.h>
#include <signal.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
#include <sys/system_properties.h>
#include <time.h>
#include <unistd.h>

#if defined(FPS_DRAW_STRESS) && defined(FPS_DRAW_ROTATION)
#error Select either stress or rotation for a draw trial
#endif

enum { SIDE = 96 };

static int fail(const char *reason) {
    fprintf(stderr, "draw: %s\n", reason);
    return 1;
}

static int runtime_loaded(struct dl_phdr_info *info, size_t size, void *data) {
    (void)size;
    (void)data;
    if (!info->dlpi_name) return 0;
    const char *last = strrchr(info->dlpi_name, '/');
    const char *name = last ? last + 1 : info->dlpi_name;
    return !strcmp(name, "libart.so") || !strcmp(name, "libartd.so") ||
           !strcmp(name, "libandroid_runtime.so");
}

static int platform_sdk(void) {
    char sdk[PROP_VALUE_MAX], full[PROP_VALUE_MAX];
#if defined(FPS_LEGACY)
    static const char expected[] = {'3', '0' + FPS_LEGACY - 30, 0};
    _Static_assert(FPS_LEGACY >= 30 && FPS_LEGACY <= 32, "unknown legacy SDK");
    if (__system_property_get("ro.build.version.sdk", sdk) != 2 || strcmp(sdk, expected)) return 0;
    if (__system_property_get("ro.build.version.sdk_full", full) &&
        (strncmp(full, sdk, 2) || strcmp(full + 2, ".0"))) return 0;
    return FPS_LEGACY;
#elif defined(FPS_ANDROID17)
#ifdef FPS_ANDROID17_QPR2
    const char *expected = "37.2";
#else
    const char *expected = "37.0";
#endif
    return __system_property_get("ro.build.version.sdk", sdk) == 2 && !strcmp(sdk, "37") &&
           __system_property_get("ro.build.version.sdk_full", full) == 4 && !strcmp(full, expected)
               ? 37 : 0;
#else
    if (__system_property_get("ro.build.version.sdk", sdk) != 2 ||
        sdk[0] != '3' || sdk[1] < '3' || sdk[1] > '6') return 0;
    if (__system_property_get("ro.build.version.sdk_full", full) &&
        (strncmp(full, sdk, 2) || strcmp(full + 2, ".0"))) return 0;
    return 30 + (sdk[1] - '0');
#endif
}

#ifndef FPS_FACTORY_ONLY
static bool draw_only(const FpsBackend *api, unsigned variant) {
    return api && api->abi == FPS_BACKEND_ABI && api->size == sizeof(*api) &&
           api->variant == variant && api->version && api->display_size &&
           api->create && api->present && api->move && api->set_wake_fd &&
           api->destroy && api->destroy_checked && !api->input_open &&
           !api->attach && !api->input_close && !api->detach_input &&
           api->version() == FPS_BACKEND_ABI;
}

static bool command(const char *expected) {
    char line[16];
    return !fflush(stdout) && fgets(line, sizeof(line), stdin) && !strcmp(line, expected);
}

static void pattern(unsigned *pixels) {
    // RGBA bytes in little-endian words: red/green above blue/yellow.
    static const unsigned colors[] = {0xff0000ff, 0xff00ff00, 0xffff0000, 0xff00ffff};
    for (int y = 0; y < SIDE; ++y)
        for (int x = 0; x < SIDE; ++x)
            pixels[y * SIDE + x] = colors[2 * (y >= SIDE / 2) + (x >= SIDE / 2)];
}

#if defined(FPS_DRAW_STRESS) || defined(FPS_DRAW_ROTATION)
static int64_t now_ns(void) {
    struct timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC, &ts)) return -1;
    return ts.tv_sec * 1000000000LL + ts.tv_nsec;
}
#endif

#ifdef FPS_DRAW_STRESS
enum { CYCLES = 20, FRAMES = 60 };

static int exercise(const FpsBackend *api, fpsi_layer *layer, int sdk, int w, int h, int cycle) {
    const int64_t start = now_ns();
    if (start < 0) return fail("clock unavailable");
    unsigned pixels[SIDE * SIDE];
    int skipped = 0;
    for (int frame = 0; frame < FRAMES; ++frame) {
        // Only the last accepted buffer can satisfy the screenshot check.
        if (frame == FRAMES - 1) pattern(pixels);
        else {
            const unsigned gray = 0xff000000u | (96u + frame) * 0x010101u;
            for (int i = 0; i < SIDE * SIDE; ++i) pixels[i] = gray;
        }
        for (;;) {
            const int64_t now = now_ns();
            if (now < 0 || now - start >= 3000000000LL) return fail("burst deadline");
            const int rc = api->present(layer, pixels, SIDE * SIDE);
            if (!rc) break;
            if (rc != 1) {
                fprintf(stderr, "draw: burst failed cycle=%d presented=%d skipped=%d rc=%d\n",
                        cycle, frame, skipped, rc);
                return 1;
            }
            ++skipped;
            usleep(2000);
        }
    }
    const int64_t end = now_ns();
    if (end < 0 || end - start >= 3000000000LL) return fail("burst deadline");
    if (dl_iterate_phdr(runtime_loaded, NULL)) return fail("runtime mapped after present");
    if (printf("cycle=%d pid=%d sdk=%d variant=%u display=%dx%d presented=%d skipped=%d\n",
               cycle, getpid(), sdk, api->variant, w, h, FRAMES, skipped) < 0 ||
        !command("release\n")) return fail("expected release");
    return 0;
}
#else
enum { CYCLES = 1 };

#ifdef FPS_DRAW_ROTATION
static int rotate(const FpsBackend *api, fpsi_layer *layer, int target, int width, int height) {
    const int64_t start = now_ns();
    if (start < 0) return fail("clock unavailable");
    const int64_t deadline = start + 4000000000LL;
    for (;;) {
        int w = 0, h = 0, orientation = -1;
        if (api->display_size(&w, &h, &orientation)) return fail("display query failed");
        const int64_t now = now_ns();
        if (now < 0 || now >= deadline) return fail("rotation deadline");
        if (orientation == target && w == width && h == height) break;
        // While SurfaceFlinger catches up only the previous display is valid.
        if (orientation != 1 - target || w != height || h != width)
            return fail("unexpected display during rotation");
        usleep(16000);
    }
    const int x = width - 160, y = height - 256;
    if (api->move(layer, x, y)) return fail("rotation move failed");
    if (dl_iterate_phdr(runtime_loaded, NULL)) return fail("runtime mapped after rotation");
    if (printf("rotated orientation=%d display=%dx%d pos=%d,%d\n", target, width, height, x, y) < 0)
        return fail("failed to report rotation");
    return 0;
}
#endif

static int exercise(const FpsBackend *api, fpsi_layer *layer, int sdk, int w, int h, int cycle) {
    (void)cycle;
    unsigned pixels[SIDE * SIDE];
    pattern(pixels);
    if (api->present(layer, pixels, SIDE * SIDE)) return fail("present failed or skipped");
    if (dl_iterate_phdr(runtime_loaded, NULL)) return fail("runtime mapped after present");
    const int shown = printf("shown pid=%d sdk=%d variant=%u display=%dx%d\n",
                             getpid(), sdk, api->variant, w, h);
    // Re-presenting here would mask a broken position-only transaction.
#ifdef FPS_DRAW_ROTATION
    if (shown < 0 || !command("landscape\n")) return fail("expected landscape");
    if (rotate(api, layer, 1, h, w)) return 1;
    if (!command("portrait\n")) return fail("expected portrait");
    if (rotate(api, layer, 0, w, h)) return 1;
#else
    if (shown < 0 || !command("move\n")) return fail("expected move");
    if (api->move(layer, w - 160, h - 256)) return fail("move failed");
    if (dl_iterate_phdr(runtime_loaded, NULL)) return fail("runtime mapped after move");
    if (puts("moved") < 0) return fail("expected finish");
#endif
    if (!command("finish\n")) return fail("expected finish");
    return 0;
}
#endif

#endif // !FPS_FACTORY_ONLY

int main(int argc, char **argv) {
    if (argc != 2 || strcmp(argv[1], "--trial") || argv[0][0] != '/')
        return fail("expected absolute trial path and --trial");
    if (signal(SIGPIPE, SIG_IGN) == SIG_ERR) return fail("SIGPIPE setup failed");
    int sdk = platform_sdk();
    if (!sdk) return fail("unsupported platform");
#ifdef FPS_FACTORY_ONLY
    static const char library[] = "factory.so";
#else
    static const char library[] = "draw.so";
#endif
    char path[PATH_MAX];
    size_t prefix = strrchr(argv[0], '/') + 1 - argv[0];
    if (prefix + sizeof(library) > sizeof(path)) return fail("trial path too long");
    memcpy(path, argv[0], prefix);
    memcpy(path + prefix, library, sizeof(library));

    // Keep both libraries resident: Binder callbacks can outlive the layer.
    if (dl_iterate_phdr(runtime_loaded, NULL)) return fail("runtime mapped at startup");
#ifndef FPS_FACTORY_ONLY
    void *binder = dlopen("libbinder_ndk.so", RTLD_NOW | RTLD_LOCAL);
    void (*start)(void) = binder ? dlsym(binder, "ABinderProcess_startThreadPool") : NULL;
    if (!start) return fail("Binder pool unavailable");
#endif
    void *handle = dlopen(path, RTLD_NOW | RTLD_LOCAL);
    if (!handle) return fail(dlerror());
    if (dl_iterate_phdr(runtime_loaded, NULL)) return fail("runtime mapped during load");
#ifdef FPS_FACTORY_ONLY
    int (*entry)(void) = dlsym(handle, "fps_factory_v1");
    if (!entry || entry()) return fail("factory round trip or destruction failed");
    if (dl_iterate_phdr(runtime_loaded, NULL)) return fail("runtime mapped during factory trial");
    return 0;
#else
#if defined(FPS_LEGACY)
    static const unsigned legacy[] = {FPS_ANDROID11_DRAW, FPS_ANDROID12_DRAW, FPS_ANDROID12L_DRAW};
    const unsigned variant = legacy[FPS_LEGACY - 30];
#elif defined(FPS_ANDROID17_QPR2)
    const unsigned variant = FPS_ANDROID17_QPR2_DRAW;
#elif defined(FPS_ANDROID17)
    const unsigned variant = FPS_ANDROID17_DRAW;
#else
    static const unsigned variants[] = {FPS_ANDROID13_DRAW, FPS_ANDROID14_DRAW,
                                        FPS_ANDROID15_DRAW, FPS_DRAW};
    const unsigned variant = variants[sdk - 33];
#endif
    const FpsBackend *(*entry)(void) = dlsym(handle, "fps_backend_v4");
    if (!entry) return fail("missing fps_backend_v4");
    start();
    const FpsBackend *api = entry();
    if (!draw_only(api, variant)) return fail("incompatible draw-only v4 table");
    int w = 0, h = 0, orientation = -1;
    if (api->display_size(&w, &h, &orientation) || orientation || w < 384 || h < 640 || w >= h)
        return fail("need portrait display at orientation 0, at least 384x640");
    char name[32];
#ifndef FPS_LEGACY
    snprintf(name, sizeof(name), "fps_m5r_%d", getpid());
#endif
    for (int cycle = 1; cycle <= CYCLES; ++cycle) {
#ifdef FPS_LEGACY
        // API 30–32 suffix layer names with a duplicate count, not a unique ID.
        snprintf(name, sizeof(name), "fps_m5r_%d_%d", getpid(), cycle);
#endif
#ifdef FPS_DRAW_ROTATION
        const int x = w - 160, y = h - 256;
#else
        const int x = cycle % 2 ? 64 : w - 160;
        const int y = cycle % 2 ? 192 : h - 256;
#endif
        fpsi_layer *layer = api->create(SIDE, SIDE, name, x, y);
        if (!layer) return fail("create failed");
        int rc = exercise(api, layer, sdk, w, h, cycle);
        int drain = api->destroy_checked(layer);
        if (drain) {
            fprintf(stderr, "draw: destroy_checked rc=%d\n", drain);
            return 1;
        }
        if (dl_iterate_phdr(runtime_loaded, NULL)) return fail("runtime mapped during teardown");
        if (rc) return rc;
#ifdef FPS_DRAW_STRESS
        if (printf("drained=%d\n", cycle) < 0 || !command("next\n")) return fail("expected next");
#else
        if (puts("drained") < 0 || fflush(stdout)) return fail("failed to report drain");
#endif
    }
    return 0;
#endif
}
