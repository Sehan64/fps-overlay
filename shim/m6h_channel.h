// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once

// Offline candidate: no service discovery, build registration or target selection.
// The caller supplies both the Binder endpoint and independent dispatcher evidence.
#include <binder/Binder.h>
#include <binder/Parcel.h>
#include <binder/ParcelFileDescriptor.h>
#include <binder/Status.h>
#include <fcntl.h>
#include <poll.h>
#include <sys/socket.h>

#include <optional>
#include <string>
#include <string_view>

namespace fps::m6h {
using android::IBinder;
using android::Parcel;
using android::sp;
using android::binder::unique_fd;

enum class Codec { Register, Custom, Core };
struct Profile {
    Codec codec;
    uint32_t create, remove;
    bool suffix;
};

constexpr std::optional<Profile> profile(std::string_view key) {
    if (key == "30") return Profile{Codec::Register, 2, 3, true};
    if (key == "31") return Profile{Codec::Custom, 2, 3, true};
    if (key == "32" || key == "33" || key == "34") return Profile{Codec::Custom, 1, 2, true};
    if (key == "35") return Profile{Codec::Core, 1, 2, true};
    if (key == "36.0" || key == "36.1" || key == "37.0" || key == "37.2")
        return Profile{Codec::Core, 1, 2, false};
    return std::nullopt;
}

struct Removal {
    bool connectionGone = false;
    bool windowGone = false;
    bool originalWatchGone = false; // On API 30, disprove a stale watch on the initially registered fd.
};

struct Observer {
    virtual bool connected(const std::string& server) const = 0;
    virtual Removal removed(const std::string& window, const std::string& server) const = 0;
    virtual ~Observer() = default;
};

class Channel final {
public:
    Channel(std::string_view key, sp<IBinder> service, std::string name, const Observer& observer)
        : config(profile(key)), binder(std::move(service)), window(std::move(name)),
          server(config && config->suffix ? window + " (server)" : window), observer(observer) {}
    Channel(const Channel&) = delete;
    Channel& operator=(const Channel&) = delete;
    ~Channel() { close(); }

    // A single attempt. Never substitute another transaction after a failed call.
    [[nodiscard]] bool open(bool firstFramePresented) {
        if (started || closed || !firstFramePresented || !config || !binder ||
            !binder->localBinder() || window.empty() ||
            window.find_first_not_of("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_") !=
                std::string::npos || binder->getInterfaceDescriptor() != descriptor()) return false;
        started = true;
        if (!(legacy() ? registerPair() : create()) || !token || !usable() ||
            !observer.connected(server)) {
            close();
            return false;
        }
        ready = true;
        return true;
    }

    int borrowedFd() const { return ready ? client.get() : -1; }
    sp<IBinder> connectionToken() const { return ready ? token : nullptr; }

    // Check the result even after a failed open. A removal wrapper can return
    // OK without removing anything. Close aliases before observing disappearance.
    bool close() {
        if (closed) return clean;
        closed = true;
        ready = false;
        const bool command = !attempted || !token || remove();
        token.clear();
        retainedServer.reset();
        client.reset();
        if (!attempted) return clean = true;
        const auto gone = observer.removed(window, server);
        return clean = command && gone.connectionGone && gone.windowGone &&
                (!legacy() || gone.originalWatchGone);
    }

private:
    bool legacy() const { return config->codec == Codec::Register; }
    android::String16 descriptor() const {
        return android::String16(legacy() ? u"android.input.IInputFlinger" : u"android.os.IInputFlinger");
    }

    bool usable() const {
        const int fd = client.get();
        const int flags = fcntl(fd, F_GETFL);
        int type = 0;
        socklen_t size = sizeof(type);
        sockaddr_storage peer{};
        socklen_t peerSize = sizeof(peer);
        pollfd pfd{fd, POLLOUT, 0};
        return flags >= 0 && (flags & O_NONBLOCK) &&
               !getsockopt(fd, SOL_SOCKET, SO_TYPE, &type, &size) && size == sizeof(type) &&
               type == SOCK_SEQPACKET &&
               !getpeername(fd, reinterpret_cast<sockaddr*>(&peer), &peerSize) &&
               peer.ss_family == AF_UNIX && poll(&pfd, 1, 0) == 1 && pfd.revents == POLLOUT;
    }

    bool writeServer(Parcel& request) const {
        return !request.writeCString(server.c_str()) && !request.writeStrongBinder(token) &&
               !request.writeUniqueFileDescriptor(retainedServer);
    }
    bool registerPair() {
        int pair[2];
        if (socketpair(AF_UNIX, SOCK_SEQPACKET | SOCK_NONBLOCK | SOCK_CLOEXEC, 0, pair)) return false;
        retainedServer.reset(pair[0]);
        client.reset(pair[1]);
        token = sp<android::BBinder>::make();
        Parcel request, reply;
        if (request.writeInterfaceToken(descriptor()) || !writeServer(request)) return false;
        attempted = true;
        return !binder->transact(config->create, request, &reply) && reply.dataSize() == 0;
    }

    static bool statusOk(const Parcel& reply) {
        android::binder::Status status;
        return reply.dataAvail() >= sizeof(int32_t) && !status.readFromParcel(reply) && status.isOk();
    }
    bool create() {
        Parcel request, reply;
        if (request.writeInterfaceToken(descriptor()) || request.writeUtf8AsUtf16(window)) return false;
        attempted = true;
        if (binder->transact(config->create, request, &reply) || !statusOk(reply)) return false;
        int32_t present;
        if (reply.readInt32(&present) || present != 1) return false;
        std::string name;
        if (config->codec == Codec::Custom) {
            if (reply.readStrongBinder(&token) || reply.readUtf8FromUtf16(&name) ||
                reply.readUniqueFileDescriptor(&client)) return false;
        } else {
            // Unlike an extensible AIDL reader, these pinned layouts must end
            // exactly after the token, inside the advertised Core boundary.
            const size_t remaining = reply.dataAvail();
            int32_t size;
            android::os::ParcelFileDescriptor fd;
            if (reply.readInt32(&size) || size < 4 || static_cast<size_t>(size) != remaining ||
                reply.readUtf8FromUtf16(&name) || reply.readParcelable(&fd) ||
                reply.readStrongBinder(&token)) return false;
            client = fd.release();
        }
        return reply.dataAvail() == 0 && name == (config->suffix ? window + " (client)" : window);
    }
    bool remove() const {
        Parcel request, reply;
        if (request.writeInterfaceToken(descriptor()) ||
            !(legacy() ? writeServer(request) : !request.writeStrongBinder(token)) ||
            binder->transact(config->remove, request, &reply)) return false;
        return legacy() ? reply.dataSize() == 0 : statusOk(reply) && reply.dataAvail() == 0;
    }

    const std::optional<Profile> config;
    const sp<IBinder> binder;
    const std::string window, server;
    const Observer& observer;
    unique_fd retainedServer, client;
    sp<IBinder> token;
    bool started = false, attempted = false, ready = false, closed = false, clean = false;
};
} // namespace fps::m6h
