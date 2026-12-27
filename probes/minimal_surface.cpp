// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// M1b section-0 spike: single SurfaceControl layer, solid rect at (40,300),
// shell uid 2000. Nothing else (no input/FPS/fonts/Rust).
// Approach 1 of 3: minimal hand-written declarations for only the
// symbols used, verified against libgui.so demangled signatures + fetched
// AOSP android16-release headers in cache/aosp. Full AOSP header closure
// (libutils/AIDL-generated) came later; see docs/evidence/prototypes.md.
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>
#include <unordered_map>
#include <cstddef>
#include <unistd.h>
#include <android/native_window.h>

// This probe prints libc++ sizes before assuming any particular layout.
// The shim asserts the measured sizes at compile time. See the platform
// libc++ section of docs/research/graphics.md.
typedef int32_t status_t;
namespace android {
class RefBase {
public:
    // Only refcount API used by sp<T> below. Object layout is owned by
    // libgui/libutils ctors; we never construct RefBase directly.
    void incStrong(const void* id) const;
    void decStrong(const void* id) const;
    virtual ~RefBase();
protected:
    RefBase();
};
class IBinder : public RefBase {};
class Parcel : public RefBase {};
class String16 : public RefBase {};
class Surface;
class SurfaceControl;
class BLASTBufferQueue;
class GraphicBufferProducer;
template<typename T> class sp {
public:
    sp() : mPtr(nullptr) {}
    sp(std::nullptr_t) : mPtr(nullptr) {}
    explicit sp(T* p) : mPtr(p) { if (mPtr) mPtr->incStrong(this); }
    sp(const sp<T>& o) : mPtr(o.mPtr) { if (mPtr) mPtr->incStrong(this); }
    ~sp() { if (mPtr) mPtr->decStrong(this); }
    sp& operator=(const sp<T>& o) {
        T* p = o.mPtr; if (p) p->incStrong(this);
        T* old = mPtr; mPtr = p; if (old) old->decStrong(this); return *this;
    }
    sp& operator=(T* p) {
        if (p) p->incStrong(this);
        T* old = mPtr; mPtr = p; if (old) old->decStrong(this); return *this;
    }
    T* get() const { return mPtr; }
    T* detach() { T* p = mPtr; mPtr = nullptr; return p; } // spike-only leak
    T* operator->() const { return mPtr; }
    explicit operator bool() const { return mPtr != nullptr; }
private:
    T* mPtr;
};
} // namespace android


namespace android {

class ProcessState : public RefBase {
public:
    static sp<ProcessState> self();
    void startThreadPool();
};

class String8 {
public:
    // Real AOSP layout: { char* mString; size_t mLength; } (16 bytes).
    // Disasm of libutils String8(const char*) ctor confirms ptr stored at
    // offset 0. Must zero-init: parent temp dtor frees mString.
    String8() : mString(nullptr), mLength(0) {}
    String8(const char* s);
    ~String8();
    String8(const String8&) = delete;
    String8& operator=(const String8&) = delete;
private:
    char* mString;
    size_t mLength;
};

namespace gui {
class LayerMetadata {
public:
    LayerMetadata();  // libgui exports C1/C2 only; dtor is header-defaulted
    // Real AOSP: struct LayerMetadata : public Parcelable { map mMap; }.
    // Parcelable adds a vptr word -> total 48 bytes (vptr + 40B map).
    // Declared manually (no virtual keyword) so no local vtable is emitted;
    // libgui's ctor writes its own vptr. ~LayerMetadata defined below.
    ~LayerMetadata() = default;
    LayerMetadata(const LayerMetadata&);
    LayerMetadata& operator=(const LayerMetadata&);
    LayerMetadata(LayerMetadata&&) noexcept;
    LayerMetadata& operator=(LayerMetadata&&) noexcept;
private:
    void* mVptr;
    std::unordered_map<uint32_t, std::vector<unsigned char>> mMap;
};
} // namespace gui

class SurfaceComposerClient : public RefBase {
public:
    SurfaceComposerClient();
    ~SurfaceComposerClient() override;
    static sp<SurfaceComposerClient> getDefault();
    sp<SurfaceControl> createSurface(const String8& name, uint32_t w, uint32_t h,
                                     int32_t format, int32_t flags = 0,
                                     const sp<IBinder>& parentHandle = sp<IBinder>(nullptr),
                                     gui::LayerMetadata metadata = gui::LayerMetadata(),
                                     uint32_t* outTransformHint = nullptr);
    class Transaction {
    public:
        Transaction();  // libgui exports C1/C2 only; dtor is header-defaulted
        Transaction& show(const sp<SurfaceControl>& sc);
        Transaction& setPosition(const sp<SurfaceControl>& sc, float x, float y);
        Transaction& setLayer(const sp<SurfaceControl>& sc, int32_t z);
        status_t apply(bool synchronous = false, bool oneWay = false);
    private:
        // Opaque storage sized generously; ctor/dtor in libgui manage it.
        alignas(8) unsigned char mOpaque[65536];
    };
private:
    unsigned char mOpaque[16384];
};

class Surface : public RefBase {
public:
    ~Surface() override;
    int lock(ANativeWindow_Buffer* outBuffer, ARect* inOutDirtyBounds);
    int unlockAndPost();
private:
    unsigned char mOpaque[16384];
};

class SurfaceControl : public RefBase {
public:
    ~SurfaceControl() override;
    sp<Surface> getSurface();
    sp<Surface> createSurface();
    void updateDefaultBufferSize(uint32_t width, uint32_t height);
    sp<IBinder> getHandle() const;
    int32_t getLayerId() const;
private:
    unsigned char mOpaque[16384];
};

class BLASTBufferQueue : public RefBase {
public:
    BLASTBufferQueue(const std::string& name, bool updateDestinationFrame = true);
    ~BLASTBufferQueue() override;
    void update(const sp<SurfaceControl>& surface, uint32_t width, uint32_t height, int32_t format);
    sp<Surface> getSurface(bool includeSurfaceControlHandle);
private:
    unsigned char mOpaque[65536];  // oversized: real object size unknown; extra slack harmless
};
} // namespace android

using namespace android;

static void log_sizes() {
    printf("[spike] sizeof(std::string)=%zu sizeof(std::vector<int>)=%zu sizeof(sp<Surface>)=%zu sizeof(void*)=%zu sizeof(String8)=%zu sizeof(gui::LayerMetadata)=%zu sizeof(unordered_map)=%zu\n",
           sizeof(std::string), sizeof(std::vector<int>), sizeof(sp<Surface>), sizeof(void*),
           sizeof(String8), sizeof(gui::LayerMetadata), sizeof(std::unordered_map<uint32_t, std::vector<unsigned char>>));
    fflush(stdout);
    std::string a = "fps_overlay_root_longer_than_sso";
    std::vector<int> v{1,2,3};
    printf("[spike] string ok len=%zu vec sum=%d\n", a.size(), v[0]+v[1]+v[2]);
    fflush(stdout);
}

int main() {
    log_sizes();
    printf("[spike] pid=%d uid=%d\n", (int)getpid(), (int)getuid()); fflush(stdout);
    // NOTE: ProcessState::self() returns sp<ProcessState> by value; destroying
    // the temporary decStrong()s. Keep a static hold for process lifetime.
    static sp<ProcessState> ps_hold = ProcessState::self();
    ps_hold->startThreadPool();
    printf("[spike] binder thread pool started\n"); fflush(stdout);

    sp<SurfaceComposerClient> client = SurfaceComposerClient::getDefault();
    printf("[spike] client=%p\n", (void*)client.get()); fflush(stdout);
    if (!client) { printf("[spike] FAIL no client\n"); return 1; }

    // Parent container + BLAST child, mirroring Java OverlayMain order.
    printf("[spike] calling createSurface parent...\n"); fflush(stdout);
    sp<SurfaceControl> parent = client->createSurface(
        String8("fps_overlay_root"), 500, 125, /*format=*/0,
        /*flags=*/0x80000 /* eFXSurfaceContainer */, sp<IBinder>(nullptr));
    printf("[spike] parent=%p layerId=%d\n", (void*)parent.get(),
           (int)(bool)parent, parent ? parent->getLayerId() : -1); fflush(stdout);
    if (!parent) { printf("[spike] FAIL parent null\n"); return 1; }

    // Leak the handle sp (spike-only): getHandle() temp dtor decStrong faulted
    // (tombstone_21: sp<IBinder>::~sp at minimal_surface.cpp:45). Heap-leaked
    // sp is never destructed, so no decStrong on the binder handle.
    sp<IBinder>* parent_handle = new sp<IBinder>(parent->getHandle());
    printf("[spike] parentHandle=%p\n", (void*)parent_handle->get()); fflush(stdout);
    sp<SurfaceControl> child = client->createSurface(
        String8("fps_overlay"), 500, 125, /*format=*/0,
        /*flags=*/0, *parent_handle);
    printf("[spike] child=%p layerId=%d\n", (void*)child.get(),
           child ? child->getLayerId() : -1); fflush(stdout);
    if (!child) { printf("[spike] FAIL child null\n"); return 1; }

    // Non-BLAST spike surface (SECTION-0 MINIMAL): SurfaceControl::createSurface()
    // gives a regular BufferQueue Surface. Full BLAST path is M1b step 2;
    // BBQ getSurface() hung (>10s) despite started pool + early apply.
    child->updateDefaultBufferSize(500, 125);
    printf("[spike] child->createSurface() (non-BLAST spike)...\n"); fflush(stdout);
    sp<Surface> surface = child->createSurface();
    printf("[spike] surface=%p\n", (void*)surface.get()); fflush(stdout);
    if (!surface) { printf("[spike] FAIL surface null\n"); return 1; }

    // Show at (40,300): position on PARENT, z=2000000 (Java order).
    {
        SurfaceComposerClient::Transaction tx;
        tx.setLayer(parent, 2000000);
        tx.show(parent);
        tx.show(child);
        tx.setPosition(parent, 40.f, 300.f);
        status_t st = tx.apply();
        printf("[spike] apply st=%d\n", (int)st); fflush(stdout);
        if (st != 0) { printf("[spike] FAIL apply\n"); return 1; }
    }

    // Geometry must be set on the producer window (Surface) for lock().
    {
        ANativeWindow* nw = (ANativeWindow*)surface.get();
        int grc = ANativeWindow_setBuffersGeometry(nw, 500, 125, /*RGBA_8888=*/1);
        printf("[spike] setBuffersGeometry rc=%d\n", grc); fflush(stdout);
    }
    // Draw solid red rect; repeat 5 frames to test buffer-release stall.
    for (int frame = 0; frame < 5; ++frame) {
        ANativeWindow_Buffer buf{};
        ARect dirty{};
        int rc = surface->lock(&buf, &dirty);
        printf("[spike] frame %d lock rc=%d w=%d h=%d stride=%d fmt=%d\n",
               frame, rc, buf.width, buf.height, buf.stride, buf.format); fflush(stdout);
        if (rc != 0) { printf("[spike] FAIL lock\n"); return 1; }
        for (int y = 0; y < buf.height; ++y) {
            uint32_t* row = (uint32_t*)((uint8_t*)buf.bits + (size_t)y * buf.stride * 4);
            for (int x = 0; x < buf.width; ++x)
                row[x] = 0xFFFF0000u; // opaque red (RGBA_8888)
        }
        rc = surface->unlockAndPost();
        printf("[spike] frame %d unlock rc=%d\n", frame, rc); fflush(stdout);
        if (rc != 0) { printf("[spike] FAIL unlock\n"); return 1; }
        usleep(200000);
    }

    printf("[spike] PASS holding layer; sleeping 20s for screenshot/dumpsys\n");
    fflush(stdout);
    for (int i = 0; i < 20; ++i) sleep(1);
    printf("[spike] exiting cleanly\n"); fflush(stdout);
    return 0;
}
