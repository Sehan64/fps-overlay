// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Independent per-layer counters. A skipped attempt must retry the same frame,
// including the final colored frame; every created layer must be drained once.
#include "fps_backend.h"
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static struct fpsi_layer { int active, accepted, skipped; } layer;
static int cycle;
static const char *scenario;
static FILE *trace;

static int version(void) { return FPS_BACKEND_ABI; }
static int display(int *w, int *h, int *rotation) {
    *w = 720;
    *h = 1600;
    *rotation = 0;
    return 0;
}

static fpsi_layer *create(int w, int h, const char *name, float x, float y) {
    char expected[48];
    ++cycle;
#ifdef FPS_LEGACY
    snprintf(expected, sizeof(expected), "fps_m5r_%d_%d", getpid(), cycle);
#else
    snprintf(expected, sizeof(expected), "fps_m5r_%d", getpid());
#endif
    if (layer.active || !name || strcmp(name, expected) || w != 96 || h != 96 ||
        x != (cycle % 2 ? 64 : 560) || y != (cycle % 2 ? 192 : 1344)) _exit(111);
    layer = (struct fpsi_layer){.active = 1};
    return &layer;
}

static int present(fpsi_layer *handle, const unsigned *pixels, size_t count) {
    static const unsigned char colors[4][4] = {
        {255, 0, 0, 255}, {0, 255, 0, 255}, {0, 0, 255, 255}, {255, 255, 0, 255},
    };
    if (handle != &layer || !layer.active || !pixels || count != 96 * 96 || layer.accepted >= 60) _exit(111);
    unsigned char gray = 96 + layer.accepted;
    unsigned char solid[4] = {gray, gray, gray, 255};
    for (size_t i = 0; i < count; ++i) {
        const unsigned char *expected = layer.accepted < 59 ? solid : colors[i / 96 / 48 * 2 + i % 96 / 48];
        if (memcmp(&pixels[i], expected, 4)) _exit(111);
    }
    if (!strcmp(scenario, "stuck") || (!layer.skipped && layer.accepted == 3) ||
        (cycle % 2 == 0 && layer.skipped == 1 && layer.accepted == 59)) {
        ++layer.skipped;
        return 1;
    }
    if (!strcmp(scenario, "present") && cycle == 3 && layer.accepted == 12) return -EIO;
    ++layer.accepted;
    return 0;
}

static int destroy_checked(fpsi_layer *handle) {
    if (handle != &layer || !layer.active) _exit(111);
    layer.active = 0;
    fprintf(trace, "%d %d %d\n", cycle, layer.accepted, layer.skipped);
    return cycle == 20 && !strcmp(scenario, "drain") ? -ETIMEDOUT : 0;
}

static int move(fpsi_layer *h, float x, float y) { (void)h; (void)x; (void)y; _exit(111); }
static void destroy(fpsi_layer *h) { (void)h; _exit(111); }
static void wake(fpsi_layer *h, int fd) { (void)h; (void)fd; _exit(111); }

__attribute__((visibility("default"))) const FpsBackend *fps_backend_v4(void) {
    static const FpsBackend api = {
        .abi = FPS_BACKEND_ABI, .size = sizeof(FpsBackend), .variant = FPS_DRAW,
        .version = version, .display_size = display, .create = create, .present = present,
        .move = move, .set_wake_fd = wake, .destroy = destroy, .destroy_checked = destroy_checked,
    };
    scenario = getenv("M5S_CASE");
    if (!scenario || trace || !(trace = fopen("calls", "w"))) _exit(111);
    setbuf(trace, NULL);
    fprintf(trace, "%d\n", getpid());
    return &api;
}
