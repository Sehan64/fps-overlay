// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once
#include <algorithm>
#include <cerrno>
#include <chrono>
#include <cstdint>
#include <fcntl.h>
#include <poll.h>
#include <signal.h>
#include <string>
#include <string_view>
#include <sys/wait.h>
#include <thread>
#include <unistd.h>

namespace fps13 {
namespace observation {
using Clock = std::chrono::steady_clock;
using Time = Clock::time_point;

// Own the child until both EOF and exit are accounted for. Also clean up on
// output overflow, timeout or an exception from string::append.
struct Snapshot {
    pid_t pid;
    int fd;
    ~Snapshot() {
        close(fd);
        if (pid > 0) {
            kill(pid, SIGKILL);
            while (waitpid(pid, nullptr, 0) == -1 && errno == EINTR) {}
        }
    }
};

inline int capture(const char* program, Time deadline, std::string& out) {
    constexpr size_t limit = 1 << 20;
    out.clear();
    if (Clock::now() >= deadline) return -ETIMEDOUT;
    int fds[2];
    if (pipe2(fds, O_CLOEXEC)) return -errno;
    const pid_t pid = fork();
    if (pid == 0) {
        // Only async-signal-safe operations after fork in a Binder process.
        close(fds[0]);
        if (dup2(fds[1], STDOUT_FILENO) < 0 || dup2(fds[1], STDERR_FILENO) < 0 ||
            fcntl(STDOUT_FILENO, F_SETFD, 0) < 0 || fcntl(STDERR_FILENO, F_SETFD, 0) < 0)
            _exit(126);
        if (fds[1] > STDERR_FILENO) close(fds[1]);
        execl(program, program, "-t", "1", "SurfaceFlinger", "--list", static_cast<char*>(nullptr));
        _exit(127);
    }
    const int error = errno;
    close(fds[1]);
    Snapshot child{pid, fds[0]};
    if (pid < 0) return -error;
    // Sole reader. POLLHUP may still have data; read until actual EOF.
    pollfd pipe{child.fd, POLLIN, 0};
    for (;;) {
        const auto ms = std::chrono::ceil<std::chrono::milliseconds>(deadline - Clock::now());
        if (ms.count() <= 0) return -ETIMEDOUT;
        int rc = poll(&pipe, 1, static_cast<int>(ms.count()));
        if (rc < 0 && errno == EINTR) continue;
        if (rc < 0) return -errno;
        if (rc == 0) return -ETIMEDOUT;
        if (pipe.revents & (POLLERR | POLLNVAL)) return -EIO;
        char buf[8192];
        ssize_t n = read(pipe.fd, buf, sizeof(buf));
        if (n < 0 && errno == EINTR) continue;
        if (n < 0) return -errno;
        if (!n) break;
        if (static_cast<size_t>(n) > limit - out.size()) return -EOVERFLOW;
        out.append(buf, static_cast<size_t>(n));
    }
    while (Clock::now() < deadline) {
        int status;
        const pid_t rc = waitpid(pid, &status, WNOHANG);
        if (rc == pid) {
            child.pid = -1;
            return WIFEXITED(status) && !WEXITSTATUS(status) ? 0 : -EIO;
        }
        if (rc < 0) {
            if (errno == EINTR) continue;
            if (errno == ECHILD) child.pid = -1;
            return -errno;
        }
        std::this_thread::sleep_for(std::chrono::milliseconds(1));
    }
    return -ETIMEDOUT;
}

// SDK 33 listLayersLocked emits exactly one "<name>#<sequence>\n" per
// current layer. A denial, unlocked dump, partial line or empty list must
// never turn an observer failure into evidence of disappearance.
template<bool Legacy = false>
inline int contains(std::string_view list, std::string_view expected) {
    if (list.empty() || !list.ends_with('\n') || list.find('\0') != list.npos ||
        list.find("Permission Denial:") != list.npos ||
        list.find("Dumping without lock after timeout:") != list.npos) return -EPROTO;
    if (Legacy && !expected.ends_with("#0")) return -EINVAL;
    bool seen = false;
    while (!list.empty()) {
        const auto line = list.substr(0, list.find('\n'));
        auto layer = line;
        if constexpr (Legacy) {
            // SDK 30–32 append a collision counter. A second candidate or
            // any derived child of the target makes attribution ambiguous.
            const auto prefix = expected.substr(0, expected.size() - 1);
            if (line.starts_with(prefix) && line != expected) return -EPROTO;
            // Layer::setBackgroundColor appends this literal to its parent's
            // already numbered name without allocating a fresh counter.
            constexpr std::string_view child = "BackgroundColorLayer";
            if (layer.ends_with(child)) layer.remove_suffix(child.size());
        }
        const auto hash = layer.rfind('#');
        if (!hash || hash == layer.npos || hash + 1 == layer.size() ||
            layer.find_first_not_of("0123456789", hash + 1) != layer.npos) return -EPROTO;
        if (line == expected) {
            if (seen) return -EPROTO;
            seen = true;
        }
        list.remove_prefix(line.size() + 1);
    }
    return seen;
}
} // namespace observation

template<auto Capture = observation::capture, bool Legacy = false>
class RemovalObserver {
    using Time = observation::Time;
    std::string expected;
    int present(Time deadline, std::string_view target) const {
        std::string list;
        const int status = Capture("/system/bin/dumpsys", deadline, list);
        if (status) return status;
        const int found = observation::contains<Legacy>(list, target);
        return now() < deadline ? found : -ETIMEDOUT;
    }
public:
    static Time now() { return observation::Clock::now(); }
    int checkAbsent(const char* name) const requires Legacy {
        if (!name || !*name || std::string_view(name).find('\n') != std::string_view::npos)
            return -EINVAL;
        const int found = present(now() + std::chrono::seconds(1), std::string(name) + "#0");
        return found == 1 ? -EEXIST : found;
    }
    int observe(const char* name, int32_t id) {
        expected.clear();
        if (!name || !*name || id < 0 || (Legacy && id != 0) ||
            std::string_view(name).find('\n') != std::string_view::npos)
            return -EINVAL;
        expected = std::string(name) + '#' + std::to_string(id);
        // A successful apply may precede the first observable layer list.
        // Only a valid snapshot with no match is retryable.
        const auto deadline = now() + std::chrono::seconds(1);
        for (;;) {
            const int found = present(deadline, expected);
            if (found == 1) return 0;
            if (found < 0) {
                expected.clear();
                return found;
            }
            waitForNextPoll(deadline);
        }
    }
    int removed(Time deadline) const {
        if (expected.empty()) return -EINVAL;
        int found = present(deadline, expected);
        return found < 0 ? found : !found;
    }
    static void waitForNextPoll(Time deadline) {
        std::this_thread::sleep_until(std::min(deadline, now() + std::chrono::milliseconds(16)));
    }
};

template<auto Capture = observation::capture>
using LegacyRemovalObserver = RemovalObserver<Capture, true>;
} // namespace fps13
