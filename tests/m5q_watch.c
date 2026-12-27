// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Offline stand-in: even a valid-looking reply may precede a failing exit.
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static void finish(void) {
    const char *mode = getenv("M5Q_WATCH_CASE");
    if (!mode) _exit(2);
    if (!strcmp(mode, "success")) return;
    if (!strcmp(mode, "failure")) _exit(17);
    if (!strcmp(mode, "signal")) raise(SIGKILL);
    if (!strcmp(mode, "timeout")) {
        close(STDOUT_FILENO);
        close(STDERR_FILENO);
        sleep(40);  // Outlast both the 3 s factory and 30 s drawing watchdogs.
    }
    _exit(2);
}

int main(int argc, char **argv) {
    if (argc != 2 || strcmp(argv[1], "--trial") || atexit(finish)) return 2;
    printf("success pid=%d\n", getpid());
    return fflush(stdout) ? 1 : 0;
}
