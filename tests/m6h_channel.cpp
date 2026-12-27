// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Local-only replies: generated AIDL stub for 31+, the two original switch
// cases on API 30. No actual service or platform InputChannel implementation.
// API 30 uses read/writeCString, deprecated in the local Parcel headers.
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wdeprecated-declarations"
#include "m6h_channel.h"
#include <binder/IInterface.h>
#include <cassert>
#include <cstdio>
#include <dirent.h>
#include <memory>
#include <unistd.h>
#include <sys/stat.h>

#if FAMILY == 35
#include <android/os/InputChannelCore.h>
#endif

namespace android {
// Minimal receiver for the pinned InputTransport.cpp methods. The kernel and
// libbinder perform all socket, descriptor, token and Parcel operations.
struct InputChannel
#if FAMILY == 30
    : RefBase
#elif FAMILY == 31
    : Parcelable
#endif
{
    std::string mName;
    sp<IBinder> mToken;
    const std::string& getName() const { return mName; }
    sp<IBinder> getConnectionToken() const { return mToken; }
#if FAMILY == 35
    base::unique_fd fd;
    static void moveChannel(std::unique_ptr<InputChannel>, os::InputChannelCore&);
#else
    base::unique_fd mFd;
#if FAMILY == 30
    static sp<InputChannel> create(std::string name, base::unique_fd fd, sp<IBinder> token) {
        auto channel = sp<InputChannel>::make();
        channel->mName = name;
        channel->mFd = std::move(fd);
        channel->mToken = token;
        return channel;
    }
    status_t write(Parcel&) const;
    static sp<InputChannel> read(const Parcel&);
#else
    base::unique_fd dupFd() const { return base::unique_fd(::dup(mFd.get())); }
    void copyTo(InputChannel&) const;
    status_t writeToParcel(Parcel*) const override;
    status_t readFromParcel(const Parcel*) override;
#endif
#endif
};
#include "methods.inc"
} // namespace android
#pragma clang diagnostic pop
#include "stubs.inc"

using namespace android;
using android::binder::Status;
using android::base::unique_fd;
using fps::m6h::Channel;

namespace {
constexpr const char* name = "fps_probe_123";
enum class Fault {
    None, Denied, CreateDead, Ambiguous, Trailing, Invisible, StaleWindow, StaleConnection,
    StaleWatch, RemoveDead, RemoveTrailing, RemoveDenied, Missing, BadName, BadToken, Blocking,
    Stream, NotSocket, PeerClosed, WrongSize, Truncated, RemoveEmpty, Backpressure,
};

#if FAMILY == 30
using Stub = BBinder;
#elif FAMILY == 31
using Stub = os::BnInputFlinger;
using Result = InputChannel;
#else
using Stub = os::BnInputFlinger;
using Result = os::InputChannelCore;
#endif

struct Service final : Stub, fps::m6h::Observer {
    Service(bool suffix, Fault fault)
        : suffix(suffix), fault(fault), serverName(std::string(name) + (suffix ? " (server)" : "")) {}
    const bool suffix;
    const Fault fault;
    const std::string serverName;
    unique_fd server;
    sp<IBinder> token;
    int creates = 0, removes = 0;
    mutable int checks = 0;
    bool registered = false;
    bool watch = false;

    bool connected(const std::string& endpoint) const override {
        assert(endpoint == serverName);
        return registered && fault != Fault::Invisible;
    }
    fps::m6h::Removal removed(const std::string& window, const std::string& endpoint) const override {
        assert(window == name && endpoint == serverName);
        ++checks;
        return {!registered, fault != Fault::StaleWindow, !watch};
    }

#if FAMILY == 30
#include "ordinals.inc"
    static constexpr auto createCode = REGISTER_INPUT_CHANNEL_TRANSACTION;
    static constexpr auto removeCode = UNREGISTER_INPUT_CHANNEL_TRANSACTION;
    const String16& getInterfaceDescriptor() const override {
        static const String16 descriptor(u"android.input.IInputFlinger");
        return descriptor;
    }
    void registerInputChannel(const sp<InputChannel>& channel) {
        assert(channel && channel->mName == serverName && channel->mToken);
        token = channel->mToken;
        if (fault == Fault::Denied) return; // The manager silently returns.
        registered = watch = true;
        server = std::move(channel->mFd);
    }
    void unregisterInputChannel(const sp<InputChannel>& channel) {
        assert(channel && channel->mName == serverName && channel->mToken);
        if (fault == Fault::CreateDead) return; // Best effort after transport failure.
        assert(token == channel->mToken);
        if (!registered) return;
        // Real Parcel duplication gives two descriptor numbers for the same
        // endpoint. A by-fd unregister does not prove the original watch gone.
        assert(server.get() != channel->mFd.get());
        struct stat first{}, second{};
        assert(!fstat(server.get(), &first) && !fstat(channel->mFd.get(), &second));
        assert(first.st_ino == second.st_ino && first.st_dev == second.st_dev);
        registered = fault == Fault::StaleConnection;
        watch = fault == Fault::StaleWatch;
        server.reset();
    }
    status_t dispatch(uint32_t code, const Parcel& data) {
        switch (code) {
#include "cases.inc"
            default: std::abort();
        }
        return OK;
    }
#else
    static constexpr auto createCode = Stub::TRANSACTION_createInputChannel;
    static constexpr auto removeCode = Stub::TRANSACTION_removeInputChannel;
#if __has_include(<android/os/ISetInputWindowsListener.h>)
    Status setInputWindows(const std::vector<InputWindowInfo>&,
                           const sp<os::ISetInputWindowsListener>&) override { std::abort(); }
    Status setFocusedWindow(const FocusRequest&) override { std::abort(); }
#else
    Status setFocusedWindow(const gui::FocusRequest&) override { std::abort(); }
#endif
    Status createInputChannel(const std::string& request, Result* out) override {
        assert(request == name);
        if (fault == Fault::Denied) {
#if FAMILY == 31
            return Status::ok(); // Empty channel on UID denial.
#else
            return Status::fromExceptionCode(Status::EX_SECURITY);
#endif
        }
        int pair[2];
        const int type = fault == Fault::Stream ? SOCK_STREAM : SOCK_SEQPACKET;
        const int flags = fault == Fault::Blocking ? 0 : SOCK_NONBLOCK;
        assert(!socketpair(AF_UNIX, type | flags | SOCK_CLOEXEC, 0, pair));
        server.reset(pair[0]);
        unique_fd client(pair[1]);
        if (fault == Fault::Backpressure) {
            char chunk[4096]{};
            int packets = 0;
            while (send(client.get(), chunk, sizeof(chunk), MSG_NOSIGNAL) > 0)
                assert(++packets < 1024);
            assert(errno == EAGAIN);
        }
        if (fault == Fault::NotSocket) client.reset(::open("/dev/null", O_RDWR | O_NONBLOCK));
        if (fault == Fault::PeerClosed) server.reset();
        registered = true;
        token = sp<BBinder>::make();
        auto channel = std::make_unique<InputChannel>();
        channel->mName = request + ((suffix != (fault == Fault::BadName)) ? " (client)" : "");
        if (fault != Fault::BadToken) channel->mToken = token;
#if FAMILY == 31
        channel->mFd = std::move(client);
        channel->copyTo(*out);
        assert(out->mFd.get() >= 0 && out->mFd.get() != channel->mFd.get());
#else
        channel->fd = std::move(client);
        InputChannel::moveChannel(std::move(channel), *out);
        assert(out->fd.get() == pair[1] || fault == Fault::NotSocket);
#endif
        return Status::ok();
    }
    Status removeInputChannel(const sp<IBinder>& received) override {
        assert(received && received == token);
        if (fault == Fault::RemoveDenied) return Status::fromExceptionCode(Status::EX_SECURITY);
        registered = fault == Fault::StaleConnection;
        server.reset();
        return Status::ok();
    }
#endif

    status_t onTransact(uint32_t code, const Parcel& data, Parcel* reply, uint32_t flags) override {
        assert(!flags && reply && (code == createCode || code == removeCode));
        const bool opening = code == createCode;
        if (opening) {
            assert(++creates == 1);
            if (fault == Fault::CreateDead) return DEAD_OBJECT;
        } else {
            assert(++removes == 1);
            if (fault == Fault::RemoveDead) return DEAD_OBJECT;
        }
#if FAMILY == 30
        const auto rc = dispatch(code, data);
#else
        const auto rc = Stub::onTransact(code, data, reply, flags);
#endif
        assert(!data.dataAvail());
        if (opening && fault == Fault::Ambiguous) return DEAD_OBJECT;
        if (!opening && fault == Fault::RemoveEmpty) assert(!reply->setDataSize(0));
        if ((opening && fault == Fault::Trailing) || (!opening && fault == Fault::RemoveTrailing))
            assert(!reply->writeInt32(99));
        if (opening && fault == Fault::Missing) {
            // Status OK but no parcelable.
            assert(!reply->setDataSize(4));
        }
        if (opening && fault == Fault::Truncated) {
            assert(!reply->setDataSize(12));
        }
        if (opening && fault == Fault::WrongSize) {
            // Status and parcelable presence precede the Core length.
            reply->setDataPosition(8);
            assert(!reply->writeInt32(INT32_MAX));
        }
        return rc;
    }
};

void replay(std::string_view api, bool suffix, Fault fault, bool active, bool clean, bool remove) {
    auto service = sp<Service>::make(suffix, fault);
    Channel channel(api, service, name, *service);
    assert(!channel.open(false) && !service->creates);
    assert(channel.open(true) == active);
    assert(!channel.open(true) && service->creates == 1);
    const int fd = channel.borrowedFd();
    if (active) {
        assert(fd >= 0 && channel.connectionToken() == service->token);
        char byte;
        assert(send(service->server.get(), "x", 1, MSG_NOSIGNAL) == 1);
        assert(recv(fd, &byte, 1, 0) == 1 && byte == 'x');
        assert(send(fd, "y", 1, MSG_NOSIGNAL) == 1);
        assert(recv(service->server.get(), &byte, 1, 0) == 1 && byte == 'y');
    } else {
        assert(fd == -1 && !channel.connectionToken());
    }
    assert(channel.close() == clean && channel.close() == clean);
    assert(channel.borrowedFd() < 0 && !channel.connectionToken());
    if (active) assert(fcntl(fd, F_GETFD) == -1 && errno == EBADF);
    assert(service->checks == 1 && service->removes == int(remove));
}

int descriptorCount() {
    DIR* dir = opendir("/proc/self/fd");
    assert(dir);
    int count = 0;
    while (readdir(dir)) ++count;
    closedir(dir);
    return count;
}
} // namespace

int main(int argc, char** argv) {
    assert(argc == 3);
    const std::string_view api = argv[1];
    const bool suffix = argv[2][0] == '1';
    const auto config = fps::m6h::profile(api);
    assert(config && config->create == Service::createCode && config->remove == Service::removeCode &&
           config->suffix == suffix);
    auto observer = sp<Service>::make(suffix, Fault::None);
    assert(!Channel(api, nullptr, name, *observer).open(true));
    assert(!Channel(api, sp<BBinder>::make(), name, *observer).open(true));
    assert(!Channel(api, observer, "", *observer).open(true));
    for (auto key : {"", "29", "30.1", "31.0", "35.1", "36", "36.2", "37", "37.1", "38"})
        assert(!Channel(key, observer, name, *observer).open(true));
    assert(!observer->creates);
    replay(api, suffix, Fault::None, true, true, true);
    const int baseline = descriptorCount(); // Let libbinder initialize before measuring.
    {
        Channel scoped(api, observer, name, *observer);
        assert(scoped.open(true));
    }
    assert(observer->removes == 1 && observer->checks == 1 && !observer->registered);
    replay(api, suffix, Fault::Denied, false, true, FAMILY == 30);
    replay(api, suffix, Fault::CreateDead, false, true, FAMILY == 30);
    replay(api, suffix, Fault::Invisible, false, true, true);
    replay(api, suffix, Fault::Ambiguous, false, FAMILY == 30, FAMILY == 30);
    replay(api, suffix, Fault::Trailing, false, FAMILY != 35, FAMILY != 35);
    for (auto f : {Fault::StaleWindow, Fault::StaleConnection, Fault::RemoveDead, Fault::RemoveTrailing})
        replay(api, suffix, f, true, false, true);
#if FAMILY == 30
    replay(api, suffix, Fault::StaleWatch, true, false, true);
#else
    replay(api, suffix, Fault::RemoveDenied, true, false, true);
    replay(api, suffix, Fault::RemoveEmpty, true, false, true);
    replay(api, suffix, Fault::Backpressure, false, true, true);
    for (auto f : {Fault::Missing, Fault::Truncated, Fault::BadToken})
        replay(api, suffix, f, false, false, false);
    for (auto f : {Fault::BadName, Fault::Blocking, Fault::Stream, Fault::NotSocket, Fault::PeerClosed})
        replay(api, suffix, f, false, true, true);
#if FAMILY == 35
    replay(api, suffix, Fault::WrongSize, false, false, false);
#endif
#endif
    assert(descriptorCount() == baseline);
    std::printf("PASS SDK %s %s %u/%u %s: local Parcel, sockets, denials, failure and cleanup checks\n",
                argv[1], FAMILY == 30 ? "register" : FAMILY == 31 ? "custom" : "Core",
                config->create, config->remove, suffix ? "suffix" : "direct");
}
