// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// M5q–M5s: keep the deadline outside the trial's loader and destructors.
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <sys/prctl.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

enum { TIMEOUT = 124, INTERNAL = 125, EXEC_FAILED = 127 };

// M5r waits for two screenshots and M5s has 20 capture/drain barriers.
// Never let the caller extend the deadline at runtime, even if ADB disconnects.
#ifndef TRIAL_SECONDS
#define TRIAL_SECONDS 3
#endif
_Static_assert(TRIAL_SECONDS > 0 && TRIAL_SECONDS <= 120, "invalid trial timeout");

static long long now_ns(void) {
    struct timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC, &ts)) return -1;
    return ts.tv_sec * 1000000000LL + ts.tv_nsec;
}

int main(int argc, char **argv) {
    if (argc != 2 || argv[1][0] != '/') return 2;
    // Block before fork so an exit between waitpid and sigtimedwait wakes us.
    sigset_t child, original;
    if (signal(SIGCHLD, SIG_DFL) == SIG_ERR || sigemptyset(&child) ||
        sigaddset(&child, SIGCHLD) || sigprocmask(SIG_BLOCK, &child, &original)) return INTERNAL;
    const pid_t parent = getpid();
    const long long start = now_ns();
    if (start < 0) return INTERNAL;
    const long long deadline = start + TRIAL_SECONDS * 1000000000LL;
    const pid_t pid = fork();
    if (pid < 0) return INTERNAL;
    if (pid == 0) {
        // Check for parent death in the interval before prctl took effect.
        if (prctl(PR_SET_PDEATHSIG, SIGKILL, 0, 0, 0) || getppid() != parent ||
            sigprocmask(SIG_SETMASK, &original, NULL)) _exit(INTERNAL);
        execl(argv[1], argv[1], "--trial", (char *)NULL);
        _exit(EXEC_FAILED);
    }

    int result = INTERNAL;
    for (;;) {
        int status;
        pid_t done = waitpid(pid, &status, WNOHANG);
        if (done < 0 && errno == ECHILD) return INTERNAL;
        if (done < 0 && errno != EINTR) break;
        const long long now = now_ns();
        if (now < 0 || now >= deadline) {
            if (now >= deadline) result = TIMEOUT;
            if (done == pid) goto finished;
            break;
        }
        if (done == pid) {
            if (WIFEXITED(status)) return WEXITSTATUS(status);
            if (WIFSIGNALED(status)) {
                fprintf(stderr, "watch signal=%d\n", WTERMSIG(status));
                return 128 + WTERMSIG(status);
            }
            continue;
        }
        if (done < 0) continue;
        const long long left = deadline - now;
        struct timespec timeout = {left / 1000000000LL, left % 1000000000LL};
        if (sigtimedwait(&child, NULL, &timeout) < 0 && errno != EINTR && errno != EAGAIN) break;
    }
    kill(pid, SIGKILL);
    while (waitpid(pid, NULL, 0) < 0 && errno == EINTR) {}
finished:
    if (result == TIMEOUT) fputs("watch timeout\n", stderr);
    return result;
}
