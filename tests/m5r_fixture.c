// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Stand-in draw-only DSO. Record calls independently of the child's replies
// so a failed trial cannot hide a missing (or repeated) destroy_checked.
#include "fps_backend.h"
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static struct fpsi_layer { int unused; } layer;
static const char *scenario;
static FILE *trace;

static int version(void) { return FPS_BACKEND_ABI; }

#ifdef FPS_DRAW_ROTATION
enum { START_X = 560, START_Y = 1344 };
static int sample;

static int display(int *w, int *h, int *rotation) {
    // Initial portrait, then one stale sample before each new orientation.
    ++sample;
    if (sample == 2) fputs("stale-portrait\n", trace);
    if (!strcmp(scenario, "timeout") && sample > 2) sample = 2;
    if (sample == 3) {
        if (!strcmp(scenario, "read")) return -EIO;
        fputs("landscape\n", trace);
    }
    if (sample == 4) fputs("stale-landscape\n", trace);
    if (sample == 5) fputs("portrait\n", trace);
    int landscape = sample == 3 || sample == 4;
    *w = landscape ? 1600 : 720;
    *h = landscape ? 720 : 1600;
    *rotation = landscape;
    if (sample == 3 && !strcmp(scenario, "wrong")) *rotation = 3;
    if (sample == 5 && !strcmp(scenario, "size-change")) *w = 719;
    return 0;
}
#else
enum { START_X = 64, START_Y = 192 };

static int display(int *w, int *h, int *rotation) {
    *w = 720;
    *h = 1600;
    *rotation = !strcmp(scenario, "rotated");
    return 0;
}
#endif

static fpsi_layer *create(int w, int h, const char *name, float x, float y) {
    char expected[48];
#ifdef FPS_LEGACY
    snprintf(expected, sizeof(expected), "fps_m5r_%d_1", getpid());
#else
    snprintf(expected, sizeof(expected), "fps_m5r_%d", getpid());
#endif
    if (w != 96 || h != 96 || x != START_X || y != START_Y || !name || strcmp(name, expected)) _exit(111);
    fputs("create\n", trace);
    return &layer;
}

static int present(fpsi_layer *handle, const unsigned *pixels, size_t count) {
    static const unsigned char rgba[2][2][4] = {
        {{255, 0, 0, 255}, {0, 255, 0, 255}},
        {{0, 0, 255, 255}, {255, 255, 0, 255}},
    };
    if (handle != &layer || !pixels || count != 96 * 96) _exit(111);
    for (size_t i = 0; i < count; i++) {
        if (memcmp(&pixels[i], rgba[i / 96 / 48][i % 96 / 48], 4)) _exit(111);
    }
    fputs("present\n", trace);
    if (!strcmp(scenario, "skipped")) return 1;
    return !strcmp(scenario, "present") ? -EIO : 0;
}

static int move(fpsi_layer *handle, float x, float y) {
#ifdef FPS_DRAW_ROTATION
    if (sample == 3) {
        if (handle != &layer || x != 1440 || y != 464) _exit(111);
        fputs("move-landscape\n", trace);
        return !strcmp(scenario, "outbound") ? -EIO : 0;
    }
    if (sample != 5) _exit(111);
#endif
    if (handle != &layer || x != 560 || y != 1344) _exit(111);
    fputs("move\n", trace);
    return !strcmp(scenario, "move") ? -EIO : 0;
}

static int destroy_checked(fpsi_layer *handle) {
    if (handle != &layer) _exit(111);
    fputs("destroy_checked\n", trace);
    return !strcmp(scenario, "drain") ? -ETIMEDOUT : 0;
}

static void destroy(fpsi_layer *handle) { (void)handle; _exit(111); }
static void wake(fpsi_layer *handle, int fd) { (void)handle; (void)fd; _exit(111); }
static void input_close(fpsi_input *input) { (void)input; _exit(111); }

__attribute__((visibility("default"))) const FpsBackend *fps_backend_v4(void) {
    static FpsBackend api = {
        .abi = FPS_BACKEND_ABI, .size = sizeof(FpsBackend), .variant = FPS_DRAW,
        .version = version, .display_size = display, .create = create, .present = present,
        .move = move, .set_wake_fd = wake, .destroy = destroy, .destroy_checked = destroy_checked,
    };
    scenario = getenv("M5R_CASE");
    if (!scenario || trace || !(trace = fopen("calls", "w"))) _exit(111);
    setbuf(trace, NULL);
    fprintf(trace, "%d\n", getpid());
    if (!strcmp(scenario, "abi")) api.abi--;
    if (!strcmp(scenario, "size")) api.size = offsetof(FpsBackend, destroy_checked);
    if (!strcmp(scenario, "variant")) api.variant = FPS_ANDROID15_DRAW;
    if (!strcmp(scenario, "input")) api.input_close = input_close;
    if (!strcmp(scenario, "unchecked")) api.destroy_checked = NULL;
    return &api;
}
