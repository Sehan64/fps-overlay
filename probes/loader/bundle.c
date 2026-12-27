// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#include "bundle.h"
#include "check.h"
#ifdef FPS_PACKAGE_V2
#include "attest.h"
#include "registry.h"
_Static_assert(FPS_MAX_MODULES == FPS_REGISTRY_CAPACITY, "registry capacity");
#endif
#include <android/dlext.h>
#include <dlfcn.h>
#include <elf.h>
#include <fcntl.h>
#include <stdbool.h>
#include <stdio.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>

typedef struct {
    char magic[8];
    uint32_t version;
    uint32_t count;
    uint64_t launcher_size;
    uint8_t digest[32];
} Footer;
_Static_assert(sizeof(Footer) == 56 && sizeof(BundleEntry) == 56, "bundle layout");

static bool digest_matches(const uint8_t *bytes, size_t length, const uint8_t expected[32]) {
    lzma_check_state state;
    lzma_sha256_init(&state);
    lzma_sha256_update(bytes, length, &state);
    lzma_sha256_finish(&state);
    return !memcmp(state.buffer.u8, expected, 32);
}

// The linker sees a file offset but no end offset. Enforce the payload boundary
// here, and require a layout compatible with both 4 KiB and 16 KiB pages.
static bool valid_elf(const uint8_t *bytes, size_t length, bool launcher) {
    Elf64_Ehdr eh;
    if (length < sizeof(eh)) return false;
    memcpy(&eh, bytes, sizeof(eh));
    if (memcmp(eh.e_ident, ELFMAG, SELFMAG) || eh.e_ident[EI_CLASS] != ELFCLASS64 ||
        eh.e_ident[EI_DATA] != ELFDATA2LSB || eh.e_machine != EM_AARCH64 ||
        eh.e_type != ET_DYN || eh.e_ehsize != sizeof(eh) ||
        eh.e_phentsize != sizeof(Elf64_Phdr) || eh.e_phoff > length ||
        eh.e_phnum > (length - eh.e_phoff) / sizeof(Elf64_Phdr)) return false;

    bool executable = false, interpreter = false, dynamic = false;
    for (size_t i = 0; i < eh.e_phnum; ++i) {
        Elf64_Phdr ph;
        memcpy(&ph, bytes + eh.e_phoff + i * sizeof(ph), sizeof(ph));
        if (ph.p_offset > length || ph.p_filesz > length - ph.p_offset) return false;
        if (ph.p_type == PT_INTERP) interpreter = true;
        if (ph.p_type == PT_DYNAMIC) dynamic = true;
        if (ph.p_type != PT_LOAD) continue;
        if (ph.p_align < FPS_BUNDLE_ALIGN || (ph.p_align & (ph.p_align - 1)) ||
            ph.p_offset % ph.p_align != ph.p_vaddr % ph.p_align ||
            ph.p_filesz > ph.p_memsz || ph.p_memsz > UINT64_MAX - ph.p_vaddr) return false;
        if (ph.p_flags & PF_X) executable = true;
    }
    return executable && dynamic && interpreter == launcher;
}

static const char *validate(Bundle *bundle, const uint8_t *bytes, size_t length) {
    Footer f;
    if (length < sizeof(f)) return "short footer";
    memcpy(&f, bytes + length - sizeof(f), sizeof(f));
    bool v2 = false;
#ifdef FPS_PACKAGE_V2
    v2 = !memcmp(f.magic, "FPSPACK2", 8) && f.version == 2;
#endif
    if (!v2 && (memcmp(f.magic, "FPSPACK1", 8) || f.version != 1)) return "invalid footer";
    if (!f.count || f.count > (v2 ? FPS_MAX_MODULES : FPS_MAX_BACKENDS)) return "invalid entry count";
#ifdef FPS_PACKAGE_V2
    if (v2 && f.count != FPS_MODULE_COUNT) return "incomplete v2 inventory";
#endif
    size_t entry_bytes = f.count * sizeof(BundleEntry);
    if (entry_bytes > length - sizeof(f)) return "short index";
    size_t index = length - sizeof(f) - entry_bytes;
    // V2 covers the launcher and alignment padding as well as the index.
    size_t start = v2 ? 0 : index;
    if (!digest_matches(bytes + start, length - start - sizeof(f.digest), f.digest))
        return "index digest mismatch";
    if (f.launcher_size > index || !valid_elf(bytes, f.launcher_size, true))
        return "invalid launcher ELF";
    bundle->count = f.count;
    bundle->version = f.version;
    memcpy(bundle->entries, bytes + index, entry_bytes);
    size_t end = f.launcher_size;
    for (unsigned i = 0; i < f.count; ++i) {
        const BundleEntry *e = &bundle->entries[i];
        if (!e->id || !e->abi) return "invalid entry";
        for (unsigned j = 0; j < i; ++j)
            if (bundle->entries[j].id == e->id) return "duplicate backend";
        size_t next = (end + FPS_BUNDLE_ALIGN - 1) & ~(size_t)(FPS_BUNDLE_ALIGN - 1);
        if (e->offset != next || next > index || e->length > index - next)
            return "invalid payload range";
        if (!digest_matches(bytes + next, e->length, e->digest)) return "payload digest mismatch";
        if (!valid_elf(bytes + next, e->length, false)) return "invalid backend ELF";
#ifdef FPS_PACKAGE_V2
        if (v2) {
            const FpsModule *m = &fps_modules[i];
            if (e->id != m->id || e->abi != m->abi) return "wrong v2 module ID or ABI";
            for (size_t off = end; off < next; ++off)
                if (bytes[off]) return "nonzero v2 padding";
            if (!fps_module_matches(i, bytes + next, e->length)) return "wrong v2 module ELF";
        }
#endif
        end = next + e->length;
    }
    return end == index ? NULL : "unexpected trailing bytes";
}

const char *bundle_open(Bundle *bundle) {
    int fd = open("/proc/self/exe", O_RDONLY | O_CLOEXEC);
    if (fd < 0) return "cannot open /proc/self/exe";
    struct stat st;
    const char *error = "invalid package size";
    if (!fstat(fd, &st) && S_ISREG(st.st_mode) && st.st_size > 0 && st.st_size <= (256 << 20)) {
        void *view = mmap(NULL, st.st_size, PROT_READ, MAP_PRIVATE, fd, 0);
        error = "cannot map package";
        if (view != MAP_FAILED) {
            error = validate(bundle, view, st.st_size);
            munmap(view, st.st_size);
        }
    }
    if (error) close(fd);
    else bundle->fd = fd;
    return error;
}

void *bundle_load(const Bundle *bundle, unsigned index, const char *soname) {
    if (index >= bundle->count) return NULL;
    const BundleEntry *e = &bundle->entries[index];
#ifdef FPS_PACKAGE_V2
    // An offline inventory entry is never an activation capability.
    const char *expected = fps_graphics_soname(e->id);
    if (!expected || !soname || strcmp(soname, expected)) return NULL;
#endif
    android_dlextinfo ext = {
        .flags = ANDROID_DLEXT_USE_LIBRARY_FD | ANDROID_DLEXT_USE_LIBRARY_FD_OFFSET,
        .library_fd = bundle->fd,
        .library_fd_offset = (off64_t)e->offset,
    };
    return android_dlopen_ext(soname, RTLD_NOW | RTLD_LOCAL, &ext);
}
