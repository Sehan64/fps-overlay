// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Exercise the production parser with test-only properties and local files.
#include "attest.h"
#include <assert.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/system_properties.h>
#include <unistd.h>

int __wrap___system_property_get(const char *key, char *value) {
    const char *val = getenv(key);
    assert(val && strlen(val) < PROP_VALUE_MAX);
    strcpy(value, val);
    return (int)strlen(value);
}

long __wrap_sysconf(int name) {
    assert(name == _SC_PAGESIZE);
    return atol(getenv("TEST_PAGE"));
}

int __real_open(const char *, int, ...);
int __wrap_open(const char *path, int flags, ...) {
    assert(flags == (O_RDONLY | O_CLOEXEC));
    if (!strcmp(path, "/proc/self/exe")) return __real_open(path, flags);
    const char prefix[] = "/system/lib64/";
    assert(!strncmp(path, prefix, sizeof prefix - 1));
    const char *name = path + sizeof prefix - 1;
    assert(!strchr(name, '/'));
    return __real_open(name, flags);
}

int main(int argc, char **argv) {
    for (int i = 1; i < argc; ++i) {
        const char *reason = fps_attest(atoi(argv[i]));
        if (reason) assert(!*fps_attest_report());
        puts(reason ? reason : fps_attest_report());
    }
    return 0;
}
