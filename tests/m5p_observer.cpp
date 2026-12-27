// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Emulate dumpsys by executing this binary with its command line. No Binder.
#include "android13_observer.h"
#include <cassert>
#include <cstdio>
#include <cstdlib>

#ifdef NDEBUG
#error Assertions are required
#endif

using namespace std::chrono_literals;
using namespace std::literals::string_view_literals;
using namespace fps13::observation;

static int fakeDump(char** args) {
    assert(args[1] == "-t"sv && args[2] == "1"sv &&
           args[3] == "SurfaceFlinger"sv && args[4] == "--list"sv);
    std::string_view mode = getenv("FPS13_TEST_DUMP");
    if (mode == "overflow") {
        char buf[8192]{};
        for (int i = 0; i < 129; ++i) assert(write(1, buf, sizeof(buf)) == sizeof(buf));
        return 0;
    }
    std::puts("fps_overlay#42");
    std::fflush(stdout);
    if (mode == "denial") std::fputs("Permission Denial: can't dump SurfaceFlinger\n", stderr);
    if (mode == "eof") { close(1); close(2); }
    if (mode == "eof" || mode == "hung") sleep(5);
    return mode == "failed" ? 1 : 0;
}

// Creation can return before SurfaceFlinger includes the new layer in its
// current state. A namesake with a different sequence must not count.
static unsigned snapshots;
static int layerList(const char* path, Time deadline, std::string& list) {
    assert(path == "/system/bin/dumpsys"sv && Clock::now() < deadline);
    list = "fps_overlay#420\n";
    switch (++snapshots) {
        case 1: case 4: break;
        case 2: case 3: list += "fps_overlay#42\n"; break;
        case 5: list = "Permission Denial: uid=123\n"; break;
        default: assert(false);
    }
    return 0;
}

int main(int argc, char** argv) {
    if (argc == 5) return fakeDump(argv);
    constexpr auto target = "fps_overlay#42"sv;
    assert(contains("Other#3\nfps_overlay#42\nBackground#4\n", target) == 1);
    assert(contains("old_fps_overlay#42\nfps_overlay#420\nfps_overlay#43\n", target) == 0);
    for (auto bad : {""sv, "\n"sv, "name#\n"sv, "name#3"sv, "name#1?\n"sv,
                     "name#1\n\0#2\n"sv, "fps_overlay#42\nfps_overlay#42\n"sv,
                     "Permission Denial: uid=123\n"sv, "X#1\nDUMP TIMEOUT\n"sv,
                     "Dumping without lock after timeout: x\nfps_overlay#42\n"sv})
        assert(contains(bad, target) == -EPROTO);

    fps13::RemovalObserver<layerList> observer;
    assert(observer.observe(nullptr, 1) == -EINVAL && observer.observe("x", -1) == -EINVAL);
    assert(observer.removed(observer.now() + 1s) == -EINVAL);
    assert(observer.observe("fps_overlay", 42) == 0 && snapshots == 2);
    auto deadline = observer.now() + 1s;
    assert(observer.removed(deadline) == 0 && observer.removed(deadline) == 1);
    assert(observer.observe("fps_overlay", 42) == -EPROTO && snapshots == 5);
    assert(observer.removed(deadline) == -EINVAL);
    std::string list;
    auto run = [&](const char* mode, auto timeout) {
        assert(!setenv("FPS13_TEST_DUMP", mode, 1));
        const int rc = capture(argv[0], Clock::now() + timeout, list);
        assert(waitpid(-1, nullptr, WNOHANG) == -1 && errno == ECHILD);
        return rc;
    };
    assert(run("ok", 2s) == 0 && contains(list, target) == 1);
    assert(run("denial", 2s) == 0 && contains(list, target) == -EPROTO);
    assert(run("failed", 2s) == -EIO);
    assert(run("overflow", 2s) == -EOVERFLOW);
    for (auto mode : {"eof", "hung"}) {
        auto start = Clock::now();
        assert(run(mode, 150ms) == -ETIMEDOUT);
        assert(Clock::now() < start + 2s);
    }
    std::puts("PASS SDK 33 removal observer: exact layer ID, strict lists, overflow, timeouts and child cleanup");
}
