// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Standalone M5n shell diagnostic. Never link this protocol into fps-overlay.
#include <android/binder_ibinder.h>
#include <android/binder_parcel.h>
#include <android/binder_status.h>
#include <dlfcn.h>
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <math.h>
#include <poll.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

extern int fps_resolve_codes(const char*, int32_t*, int);
enum { REGISTER = 0, REMOVE = 1, REPORT = 5 };
static int32_t codes[8];
static int events[2];

// One immutable cookie per generation. Remote references can outlive remove.
struct registration { int gen, task; };
static struct registration registrations[8];
struct event {
    struct registration source;
    long long ms;
    bool released;
    float fps;
};
_Static_assert(sizeof(struct event) <= PIPE_BUF, "events must be atomic");

static long long now_ms(void) {
    struct timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC, &ts)) _exit(1);
    return ts.tv_sec * 1000LL + ts.tv_nsec / 1000000;
}

// Binder threads only copy an event into a nonblocking pipe. Losing even one
// event makes a negative result invalid. Abort on overflow or service death.
static void emit(struct event ev) {
    if (TEMP_FAILURE_RETRY(write(events[1], &ev, sizeof(ev))) != sizeof(ev)) _exit(1);
}

static void died(void* cookie) {
    (void)cookie;
    _exit(1);
}

static void* create(void* data) { return data; }
static void destroy(void* data) {
    const struct registration* r = data;
    if (r) emit((struct event){*r, now_ms(), true, 0});
}

static binder_status_t report(AIBinder* cb, transaction_code_t code,
                              const AParcel* in, AParcel* out) {
    (void)out;
    const long long at = now_ms();
    if (code != (uint32_t)codes[REPORT]) return STATUS_UNKNOWN_TRANSACTION;
    const struct registration* r = AIBinder_getUserData(cb);
    float fps;
    if (!r || AParcel_readFloat(in, &fps) != STATUS_OK || !isfinite(fps) ||
        AParcel_getDataPosition(in) != AParcel_getDataSize(in)) _exit(1);
    // Include zero, even though the overlay would ignore it.
    emit((struct event){*r, at, false, fps});
    return STATUS_OK;
}

static binder_status_t unused(AIBinder* b, transaction_code_t code,
                              const AParcel* in, AParcel* out) {
    (void)b; (void)code; (void)in; (void)out;
    return STATUS_UNKNOWN_TRANSACTION;
}

static void drain(void) {
    struct event ev;
    for (;;) {
        ssize_t n = TEMP_FAILURE_RETRY(read(events[0], &ev, sizeof(ev)));
        if (n < 0 && errno == EAGAIN) return;
        if (n != sizeof(ev)) _exit(1);
        printf("%s %d %d %lld", ev.released ? "released" : "sample",
               ev.source.gen, ev.source.task, ev.ms);
        if (!ev.released) printf(" %.9g", ev.fps);
        putchar('\n');
    }
}

// As in src/binder.rs, associate the service class, let Binder supply the
// interface token, and require an exact successful void reply.
static bool transact(AIBinder* win, AIBinder* cb, int task) {
    AParcel *in = NULL, *out = NULL;
    AStatus* status = NULL;
    int method = task ? REGISTER : REMOVE;
    int rc = AIBinder_prepareTransaction(win, &in);
    if (!rc && task) rc = AParcel_writeInt32(in, task);
    if (!rc) rc = AParcel_writeStrongBinder(in, cb);
    if (rc && in) AParcel_delete(in); // transact takes ownership otherwise
    if (!rc) rc = AIBinder_transact(win, codes[method], &in, &out, 0);
    if (!rc && out) rc = AParcel_readStatusHeader(out, &status);
    bool ok = !rc && status && AStatus_isOk(status) &&
              AParcel_getDataPosition(out) == AParcel_getDataSize(out);
    if (!ok) fprintf(stderr, "%s rc=%d exception=%d\n", task ? "register" : "remove",
                     rc, status ? AStatus_getExceptionCode(status) : -999);
    if (status) AStatus_delete(status);
    if (out) AParcel_delete(out);
    return ok;
}

static AIBinder* connect_window(void) {
    int rc = fps_resolve_codes("/system/framework/framework.jar", codes, 8);
    if (rc != 0 && rc != 5 && rc != 6) return NULL;
    for (int i = 0; i < 8; ++i) {
        if (i != REGISTER && i != REMOVE && i != REPORT) continue;
        if (codes[i] < 1 || codes[i] > 0xffffff) return NULL;
    }
    if (codes[REGISTER] == codes[REMOVE]) return NULL;
    bool (*configure)(uint32_t) = dlsym(RTLD_DEFAULT, "ABinderProcess_setThreadPoolMaxThreadCount");
    void (*start)(void) = dlsym(RTLD_DEFAULT, "ABinderProcess_startThreadPool");
    AIBinder* (*lookup)(const char*) = dlsym(RTLD_DEFAULT, "AServiceManager_checkService");
    if (!configure || !start || !lookup || !configure(2)) return NULL;
    start();
    AIBinder* win = lookup("window");
    AIBinder_Class* cls = AIBinder_Class_define("android.view.IWindowManager", create, destroy, unused);
    AIBinder_DeathRecipient* death = AIBinder_DeathRecipient_new(died);
    // Keep the service and its death recipient until process exit.
    if (!win || !cls || !death || !AIBinder_associateClass(win, cls) ||
        AIBinder_linkToDeath(win, death, NULL) != STATUS_OK) return NULL;
    return win;
}

int main(void) {
    if (getuid() != 2000 || pipe2(events, O_NONBLOCK | O_CLOEXEC)) return 1;
    alarm(90); // Also bounds a blocked Binder call or abandoned ADB session.
    signal(SIGPIPE, SIG_IGN);
    setvbuf(stdin, NULL, _IONBF, 0);
    setvbuf(stdout, NULL, _IOLBF, 0);
    AIBinder* win = connect_window();
    AIBinder_Class* cls = AIBinder_Class_define("android.window.ITaskFpsCallback", create, destroy, report);
    if (!win || !cls) {
        fputs("window or FPS protocol unavailable\n", stderr);
        return 1;
    }
    printf("ready %d\n", getpid());
    struct pollfd fds[] = {{STDIN_FILENO, POLLIN, 0}, {events[0], POLLIN, 0}};
    int gen = 0;
    AIBinder* cb = NULL;
    char line[64];
    for (;;) {
        if (TEMP_FAILURE_RETRY(poll(fds, 2, -1)) <= 0 || ferror(stdout)) break;
        drain();
        if (!fds[0].revents) continue;
        if (!fgets(line, sizeof(line), stdin)) break;
        if (!cb && !strncmp(line, "watch ", 6) && gen < 8) {
            char* end;
            long task = strtol(line + 6, &end, 10);
            if (task <= 0 || task > INT_MAX || strcmp(end, "\n")) break;
            struct registration* r = &registrations[gen];
            *r = (struct registration){++gen, (int)task};
            cb = AIBinder_new(cls, r);
            long long start = now_ms();
            if (!cb || !transact(win, cb, r->task)) break;
            printf("register %d %d %lld\n", gen, r->task, start);
        } else if (cb && !strcmp(line, "remove\n")) {
            if (!transact(win, cb, 0)) break;
            printf("remove %d %d %lld\n", gen, registrations[gen-1].task, now_ms());
            AIBinder_decStrong(cb);
            cb = NULL;
        } else if (!cb && gen && !strcmp(line, "finish\n")) {
            drain();
            printf("finish %lld\n", now_ms());
            return ferror(stdout) ? 1 : 0;
        } else break;
    }
    if (cb) {
        (void)transact(win, cb, 0);
        AIBinder_decStrong(cb);
    }
    return 1;
}
