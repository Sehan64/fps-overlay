// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Public NDK C only. This TU is the sole owner of the process-wide dispatch
// table. Only the main thread calls it, prior to and during the event loop.
#define _GNU_SOURCE
#include "fps_backend.h"
#include "bundle.h"
#include <dlfcn.h>
#include <errno.h>
#include "registry.h"
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static const FpsBackend *api;
static bool attempted;
static unsigned package_version;

unsigned fps_package_version(void) { return package_version; }

const char *fps_native_check(void);

static const char *activate(const Bundle *bundle, unsigned index) {
    if (attempted) return "load: backend already attempted";
    attempted = true;
    unsigned id = bundle->entries[index].id;
    const FpsModule *module = fps_graphics(id);
    if (!module) return "unknown backend ID";
    // Intentionally never dlclose, even after a table mismatch. A process
    // may load at most one candidate; callbacks can outlive the last layer.
    void *handle = bundle_load(bundle, index, module->soname);
    if (!handle) {
        static char error[320];
        const char *detail = dlerror();
        snprintf(error, sizeof(error), "load: %s", detail ? detail : "dlopen failed");
        return error;
    }
    const char *error = fps_native_check();
    if (error) return error;
    const FpsBackend *(*query)(void) = dlsym(handle, "fps_backend_v4");
    if (!query) return "entry: missing fps_backend_v4";
    const FpsBackend *table = query();
    if (!table || (uintptr_t)table % _Alignof(FpsBackend) ||
        table->abi != module->abi || table->size != sizeof(*table) || table->variant != id ||
        !table->version || !table->display_size || !table->create || !table->present ||
        !table->move || !table->destroy || !table->destroy_checked || !table->set_wake_fd ||
        !!table->input_open != module->input || !!table->attach != module->input ||
        !!table->input_close != module->input || !!table->detach_input != module->input ||
        table->version() != FPS_BACKEND_ABI) return "entry: incompatible v4 table";
    error = fps_native_check();
    if (error) return error;
    api = table;
    return NULL;
}

// With variant zero inspect only: no symbol lookup, constructors or Binder.
const char *fps_package(unsigned variant, unsigned *available) {
    const char *error = fps_native_check();
    if (error) return error;
    Bundle bundle;
    error = bundle_open(&bundle);
    if (error) return error;
    *available = 0;
    package_version = bundle.version;
    unsigned selected = bundle.count;
    for (unsigned i = 0; i < bundle.count; ++i) {
        const BundleEntry *e = &bundle.entries[i];
        if (bundle.version == 2 && !fps_modules[i].eligible) continue;
        const FpsModule *module = fps_graphics(e->id);
        if (!module) {
            error = "unknown backend ID";
            break;
        }
        if (e->abi != module->abi) {
            error = e->id == FPS_FULL ? "full: unsupported ABI" :
                    e->id == FPS_DRAW ? "draw: unsupported ABI" : "qpr2: unsupported ABI";
            break;
        }
        *available |= e->id;
        if (variant == e->id) selected = i;
    }
    if (!error && variant) {
        error = selected == bundle.count ? "backend absent" : activate(&bundle, selected);
    }
    close(bundle.fd);
    return error;
}

// Preserve the v4 C bindings used by Rust. Graphics calls run only after a
// successful activation. An absent input capability never creates a channel.
int fpsi_version(void) { return api ? api->version() : 0; }
int fpsi_display_size(int *w, int *h, int *o) { return api->display_size(w, h, o); }
fpsi_layer *fpsi_layer_create(int w, int h, const char *name, float x, float y) {
    return api->create(w, h, name, x, y);
}
int fpsi_layer_present(fpsi_layer *l, const unsigned *pixels, size_t len) {
    return api->present(l, pixels, len);
}
int fpsi_layer_move(fpsi_layer *l, float x, float y) { return api->move(l, x, y); }
void fpsi_layer_set_wake_fd(fpsi_layer *l, int fd) { api->set_wake_fd(l, fd); }
void fpsi_layer_destroy(fpsi_layer *l) { api->destroy(l); }
int fpsi_layer_destroy_checked(fpsi_layer *l) {
    return api->destroy_checked(l);
}
fpsi_input *fpsi_input_open(const char *name, int *fd) {
    return api->input_open ? api->input_open(name, fd) : NULL;
}
int fpsi_layer_attach_input(fpsi_layer *l, fpsi_input *in, const char *pkg, int pid, int uid,
                            int mode, int *tier, int *layout) {
    return api->attach ? api->attach(l, in, pkg, pid, uid, mode, tier, layout) : -ENOSYS;
}
void fpsi_input_close(fpsi_input *in) { if (api->input_close) api->input_close(in); }
int fpsi_input_detach(fpsi_layer *l, fpsi_input *in) {
    return api->detach_input ? api->detach_input(l, in) : -ENOSYS;
}
