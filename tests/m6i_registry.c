// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Replace only the bundle boundary; real dlsym and dl_iterate_phdr operate
// on the isolated test executable and its local, inert shared libraries.
#include "bundle.h"
#include "registry.h"
#include <assert.h>
#include <dlfcn.h>
#include <fcntl.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

const char *fps_package(unsigned variant, unsigned *available);
const char *fps_native_check(void);
int fpsi_layer_destroy_checked(fpsi_layer *);
int fpsi_input_detach(fpsi_layer *, fpsi_input *);

static const char *scenario;
static unsigned selected, loads, queries, versions;
static BundleEntry extra;

static bool is(const char *name) { return !strcmp(scenario, name); }

static void *fixture(const char *filename) {
    char *path = realpath(filename, NULL);
    assert(path);
    void *handle = dlopen(path, RTLD_NOW | RTLD_LOCAL);
    free(path);
    assert(handle);
    return handle;
}

const char *bundle_open(Bundle *b) {
    *b = (Bundle){
        .fd = open("/dev/null", O_RDONLY), .count = 3, .version = 1,
        .entries = {{.id = FPS_FULL, .abi = 4}, {.id = FPS_DRAW, .abi = 4},
                    {.id = FPS_QPR2_DRAW, .abi = 4}},
    };
    assert(b->fd >= 0);
    if (is("v2")) {
        b->version = 2;
        b->count = FPS_MODULE_COUNT;
        for (unsigned i = 0; i < b->count; ++i)
            b->entries[i] = (BundleEntry){.id = fps_modules[i].id, .abi = fps_modules[i].abi};
    }
    if (extra.id) b->entries[b->count++] = extra;
    if (is("wrong-package-abi")) b->entries[2].abi = 3;
    return NULL;
}

void *bundle_load(const Bundle *b, unsigned index, const char *soname) {
    assert(++loads == 1 && index < b->count && b->entries[index].id == selected);
    const char *expected = selected == FPS_FULL ? "libfps_full_v4.so" :
                           selected == FPS_DRAW ? "libfps_draw_v4.so" : "libfps_qpr2_v4.so";
    assert(!strcmp(expected, soname));
    if (is("load-failed")) return NULL;
    if (is("missing-entry")) return fixture("empty.so");
    if (is("runtime-load")) fixture("libart.so");
    return dlopen(NULL, RTLD_NOW | RTLD_LOCAL);
}

static int version(void) {
    ++versions;
    if (is("runtime-version")) fixture("libandroid_runtime.so");
    return is("wrong-version") ? 3 : FPS_BACKEND_ABI;
}

__attribute__((visibility("default"))) const FpsBackend *fps_backend_v4(void) {
    assert(++queries == 1);
    if (is("runtime-query")) fixture("libartd.so");
    if (is("null")) return NULL;
    // Only version may run during selection. Use the host's typed wrappers
    // as non-null sentinels for other slots; this fixture creates no layer.
    static FpsBackend t;
    t = (FpsBackend){
        .abi = FPS_BACKEND_ABI, .size = sizeof(t), .variant = selected, .version = version,
        .display_size = fpsi_display_size, .create = fpsi_layer_create,
        .present = fpsi_layer_present, .move = fpsi_layer_move, .destroy = fpsi_layer_destroy,
        .set_wake_fd = fpsi_layer_set_wake_fd, .destroy_checked = fpsi_layer_destroy_checked,
    };
    bool full = selected == FPS_FULL;
    if (full != is("input-open")) t.input_open = fpsi_input_open;
    if (full != is("attach")) t.attach = fpsi_layer_attach_input;
    if (full != is("input-close")) t.input_close = fpsi_input_close;
    if (full != is("detach-input")) t.detach_input = fpsi_input_detach;
    if (is("wrong-abi")) --t.abi;
    if (is("short")) --t.size;
    if (is("oversized")) ++t.size;
    if (is("wrong-variant")) t.variant = selected == FPS_FULL ? FPS_DRAW : FPS_FULL;
    if (is("unchecked")) t.destroy_checked = NULL;
    if (is("no-version")) t.version = NULL;
    if (is("misaligned")) {
        static _Alignas(FpsBackend) unsigned char bytes[sizeof(t) + 1];
        return memcpy(bytes + 1, &t, sizeof(t));
    }
    return &t;
}

static void registry(void) {
    assert(FPS_REGISTRY_VERSION == 1 && FPS_MODULE_COUNT == 13);
    assert(FPS_REGISTRY_CAPACITY == 16 && FPS_MAX_BACKENDS == 8);
    unsigned seen = 0, admitted = 0, mask;
    for (unsigned i = 0; i < FPS_MODULE_COUNT; ++i) {
        const FpsModule *m = &fps_modules[i];
        assert(m->id && !(m->id & (m->id - 1)) && !(m->id & seen));
        seen |= m->id;
        assert(m->input == (m->id == FPS_FULL));
        assert(m->eligible == !!fps_graphics(m->id));
        if (m->eligible) {
            admitted |= m->id;
            assert(m->sdk == 36 && m->minor == (m->id == FPS_QPR2_DRAW));
            continue;
        }
        // Reserved listeners and future draw modules invalidate FPSPACK1,
        // including when an otherwise valid full record comes first.
        extra = (BundleEntry){.id = m->id, .abi = m->abi};
        assert(fps_package(0, &mask) && fps_package(FPS_FULL, &mask));
    }
    assert(seen == (1u << 13) - 1 && admitted == (FPS_FULL | FPS_DRAW | FPS_QPR2_DRAW));
    extra = (BundleEntry){.id = 1u << 31, .abi = 4};
    assert(fps_package(FPS_DRAW, &mask));
    extra.id = FPS_FULL | FPS_DRAW;
    assert(fps_package(0, &mask));
    extra.id = 0;
    assert(fps_package(FPS_FULL | FPS_DRAW, &mask));
    assert(fps_package(FPS_ANDROID11_DRAW, &mask));
    assert(!loads && !queries && !versions && !fpsi_version());
}

int main(int argc, char **argv) {
    assert(argc == 3);
    scenario = argv[1];
    selected = (unsigned)atoi(argv[2]);
    unsigned mask;
    assert(!fps_native_check());
    if (is("registry")) {
        registry();
        return 0;
    }
    if (is("wrong-package-abi")) {
        assert(fps_package(0, &mask) && fps_package(FPS_FULL, &mask));
        assert(!loads);
        return 0;
    }
    if (is("libart.so") || is("libartd.so") || is("libandroid_runtime.so")) {
        fixture(scenario);
        assert(fps_native_check() && fps_package(0, &mask) && fps_package(selected, &mask));
        assert(!loads);
        return 0;
    }
    fixture("libart.so.test");
    assert(!fps_package(0, &mask) && mask == (FPS_FULL | FPS_DRAW | FPS_QPR2_DRAW));
    if (is("v2")) {
        // Neither a direct request for a dormant entry nor a composite mask
        // may reach the loader or consume the one permitted activation.
        for (unsigned id = 8; id <= FPS_ANDROID12L_LISTENER; id <<= 1) {
            assert(fps_package(id, &mask) && mask == 7);
            assert(fps_package(id | selected, &mask) && mask == 7);
        }
    }
    assert(!loads && !queries && !versions && !fpsi_version());
    const char *error = fps_package(selected, &mask);
    assert(loads == 1);
    if (is("ok") || is("v2")) {
        assert(!error && queries == 1 && versions == 1);
    } else {
        assert(error && !fpsi_version());
        if (is("load-failed") || is("missing-entry") || is("runtime-load")) assert(!queries);
        else assert(queries == 1);
        if (is("wrong-version") || is("runtime-version")) assert(versions == 1);
        else if (!is("runtime-query")) assert(!versions);
        if (!strncmp(scenario, "runtime-", 8)) assert(fps_native_check() && strstr(error, "runtime"));
    }
    // A failed attempt and a successful one both consume the process's one load.
    assert(fps_package(selected == FPS_FULL ? FPS_DRAW : FPS_FULL, &mask));
    assert(loads == 1 && fpsi_version() == (is("ok") || is("v2") ? FPS_BACKEND_ABI : 0));
    return 0;
}
