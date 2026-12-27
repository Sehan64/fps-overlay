// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#include "backend.h"
#include "bundle.h"
#include <dlfcn.h>
#include <link.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static int check_runtime(struct dl_phdr_info *info, size_t size, void *data) {
    (void)size;
    (void)data;
    const char *path = info->dlpi_name;
    if (!path) return 0;
    const char *name = strrchr(path, '/');
    name = name ? name + 1 : path;
    if (!strcmp(name, "libart.so") || !strcmp(name, "libartd.so") ||
        !strcmp(name, "libandroid_runtime.so")) {
        fprintf(stderr, "unexpected runtime: %s\n", name);
        return 1;
    }
    return 0;
}

static int run_backend(const Bundle *bundle, unsigned i) {
    const BundleEntry *e = &bundle->entries[i];
    // Keep successful handles alive until process exit, including during the
    // second load. A cached handle for the wrong offset must fail the ID check.
    char soname[48];
    snprintf(soname, sizeof(soname), "libfps_probe_%u.so", e->id);
    void *handle = bundle_load(bundle, i, soname);
    if (!handle) {
        fprintf(stderr, "backend=%u load failed: %s\n", e->id, dlerror());
        return 1;
    }
    if (dl_iterate_phdr(check_runtime, NULL)) return 1;
    const ProbeBackend *(*query)(void) = dlsym(handle, FPS_PROBE_ENTRY);
    if (!query) {
        fprintf(stderr, "backend=%u missing entry: %s\n", e->id, dlerror());
        return 1;
    }
    const ProbeBackend *api = query();
    if (!api || api->abi != e->abi || api->size < sizeof(*api) || api->id != e->id ||
        !api->evaluate) {
        fprintf(stderr, "backend=%u incompatible table\n", e->id);
        return 1;
    }
    if (dlsym(RTLD_DEFAULT, FPS_PROBE_ENTRY)) {
        fprintf(stderr, "backend=%u leaked global entry\n", e->id);
        return 1;
    }
    printf("backend=%u result=%u local=yes\n", e->id, api->evaluate(10));
    return 0;
}

int main(int argc, char **argv) {
    if (argc == 2 && !strcmp(argv[1], "--help")) {
        puts("usage: fps-loader-probe --compat | --run");
        return 0;
    }
    bool run = argc == 2 && !strcmp(argv[1], "--run");
    if (!run && (argc != 2 || strcmp(argv[1], "--compat"))) return 2;
    if (dl_iterate_phdr(check_runtime, NULL)) return 1;
    Bundle bundle;
    const char *error = bundle_open(&bundle);
    if (error) {
        fprintf(stderr, "package: %s\n", error);
        return 1;
    }
    int status = 0;
    printf("package=1 page=%ld entries=%u mode=%s\n", sysconf(_SC_PAGESIZE),
           bundle.count, run ? "run" : "inspect");
    for (unsigned i = 0; i < bundle.count; ++i) {
        const BundleEntry *e = &bundle.entries[i];
        if (e->abi != FPS_PROBE_ABI) {
            fprintf(stderr, "backend=%u unsupported ABI\n", e->id);
            status = 1;
        } else if (run) {
            status |= run_backend(&bundle, i);
        } else {
            printf("backend=%u abi=%u offset=%llu length=%llu\n", e->id, e->abi,
                   (unsigned long long)e->offset, (unsigned long long)e->length);
        }
    }
    close(bundle.fd);
    return status;
}
