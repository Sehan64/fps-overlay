// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Passive, per-payload eligibility. Read the packaged DSO's own import and
// version tables, never link flags or exports from an already loaded library.
#include "attest.h"
#include "bundle.h"
#include "fps_backend.h"
#include "registry.h"
#include <elf.h>
#include <fcntl.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <sys/system_properties.h>
#include <unistd.h>

// Both columns come from the shell reports in docs/evidence/m5-oppo.md. Never use
// the profile of a similar fingerprint. Only open a variant's direct deps.
static const char *const profiles[] = {
    "Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys",
    "OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys",
};
#define BASE (FPS_FULL | FPS_DRAW)
#define ALL (BASE | FPS_QPR2_DRAW)
static const struct {
    const char *name;
    unsigned variants;
    const char *build[2];
} libraries[] = {
    {"libgui.so", ALL, {"fef25475422c7dc24210d3a914952695", "cab2b4078e2f4e0db0f587aebbaf239a"}},
    {"libbinder.so", FPS_FULL | FPS_QPR2_DRAW,
        {"6a03516b948813fde4a2a39c4356ab48", "19f9b525e2efaba1d4aff0199349d39a"}},
    {"libutils.so", ALL, {"7aa2d71e030a290c8dd28236ba0a838f", "cd6fe1a2f106f83ac0868f825dfc8390"}},
    {"libnativewindow.so", ALL, {"505e0494f38e062230e45c626aa2314c", "6760cfc370e3c9b0a83267824c78daf9"}},
    {"libc++.so", ALL, {"ada37e5198285720b02f7d77fd27626c7782fe29", "ada37e5198285720b02f7d77fd27626c7782fe29"}},
    {"libbinder_ndk.so", FPS_QPR2_DRAW, {NULL, NULL}},
    {"libdl.so", ALL, {"75ace89fd123d9cadc8130779cd80a52", "43fbeee54f5d910fe337ef16874d60b6"}},
    {"libc.so", ALL, {"689f70e47e9c62113347255e5a7d26d3", "03b0f49ee59d29e101fda306419c8be7"}},
};
#define COUNT(a) (sizeof(a) / sizeof((a)[0]))
static char report[1536], error[320];
const char *fps_attest_report(void) { return report; }

static const char *fail(const char *subject, const char *reason) {
    snprintf(error, sizeof error, "%s: %s", subject, reason);
    return error;
}

typedef struct {
    const uint8_t *bytes;
    size_t size;
    const Elf64_Sym *symbols;
    size_t count;
    const char *strings;
    size_t length;
    const uint16_t *versions;
    const Elf64_Shdr *defs, *needs, *dynamic;
} Elf;

static bool range(const Elf *e, size_t off, size_t len, size_t align) {
    return off % align == 0 && off <= e->size && len <= e->size - off;
}

static bool read_elf(Elf *e) {
    const Elf64_Ehdr *h = (const void *)e->bytes;
    if (e->size < sizeof(*h) || memcmp(h->e_ident, ELFMAG, SELFMAG) ||
        h->e_ident[EI_CLASS] != ELFCLASS64 || h->e_ident[EI_DATA] != ELFDATA2LSB ||
        h->e_machine != EM_AARCH64 || h->e_type != ET_DYN ||
        h->e_shentsize != sizeof(Elf64_Shdr) || h->e_shnum > 512 ||
        !range(e, h->e_shoff, h->e_shnum * sizeof(Elf64_Shdr), 8)) return false;
    const Elf64_Shdr *sh = (const void *)(e->bytes + h->e_shoff), *sym = NULL, *ver = NULL;
    for (size_t i = 0; i < h->e_shnum; ++i) {
        const Elf64_Shdr **slot;
        switch (sh[i].sh_type) {
        case SHT_DYNSYM: slot = &sym; break;
        case SHT_DYNAMIC: slot = &e->dynamic; break;
        case SHT_GNU_versym: slot = &ver; break;
        case SHT_GNU_verdef: slot = &e->defs; break;
        case SHT_GNU_verneed: slot = &e->needs; break;
        default: continue;
        }
        if (*slot || !range(e, sh[i].sh_offset, sh[i].sh_size, 1)) return false;
        *slot = &sh[i];
    }
    if (!sym || sym->sh_link >= h->e_shnum || sym->sh_offset % 8 ||
        sym->sh_entsize != sizeof(Elf64_Sym) || sym->sh_size % sizeof(Elf64_Sym)) return false;
    const Elf64_Shdr *str = &sh[sym->sh_link];
    if (str->sh_type != SHT_STRTAB || !str->sh_size ||
        !range(e, str->sh_offset, str->sh_size, 1)) return false;
    e->strings = (const char *)e->bytes + str->sh_offset;
    e->length = str->sh_size;
    if (e->strings[e->length - 1] || e->strings[0]) return false;
    e->symbols = (const void *)(e->bytes + sym->sh_offset);
    e->count = sym->sh_size / sizeof(Elf64_Sym);
    if (!e->count || e->count > 65536) return false;
    if (ver) {
        if (ver->sh_offset % 2 || ver->sh_size != e->count * 2 || ver->sh_link != (size_t)(sym - sh))
            return false;
        e->versions = (const void *)(e->bytes + ver->sh_offset);
    }
    if ((e->defs || e->needs) && !ver) return false;
    const Elf64_Shdr *dyn = e->dynamic;
    return dyn && dyn->sh_link == sym->sh_link && !(dyn->sh_offset % 8) &&
           !(dyn->sh_size % sizeof(Elf64_Dyn));
}

// PT_NOTE works with stripped system files; the ID is opaque, not a hash of
// the on-disk image. Require an actual ID even for an unpinned experiment.
static bool note(const Elf *e, char *out, unsigned sdk) {
    const Elf64_Ehdr *h = (const void *)e->bytes;
    if (h->e_phentsize != sizeof(Elf64_Phdr) ||
        !range(e, h->e_phoff, h->e_phnum * sizeof(Elf64_Phdr), 8)) return false;
    const Elf64_Phdr *ph = (const void *)(e->bytes + h->e_phoff);
    for (size_t i = 0; i < h->e_phnum; ++i) {
        if (ph[i].p_type != PT_NOTE) continue;
        size_t off = ph[i].p_offset, left = ph[i].p_filesz;
        if (!range(e, off, left, 4)) return false;
        while (left >= sizeof(Elf64_Nhdr)) {
            const Elf64_Nhdr *n = (const void *)(e->bytes + off);
            off += sizeof(*n);
            left -= sizeof(*n);
            size_t name = ((size_t)n->n_namesz + 3) & ~(size_t)3;
            size_t desc = ((size_t)n->n_descsz + 3) & ~(size_t)3;
            if (name + desc > left) return false;
            if (sdk && n->n_type == 1 && n->n_namesz == 8 &&
                !memcmp(e->bytes + off, "Android", 8) && n->n_descsz >= sizeof(sdk))
                return !memcmp(e->bytes + off + name, &sdk, sizeof(sdk));
            if (out && n->n_type == NT_GNU_BUILD_ID && n->n_namesz == 4 &&
                !memcmp(e->bytes + off, "GNU", 4) && n->n_descsz && n->n_descsz <= 64) {
                for (size_t j = 0; j < n->n_descsz; ++j)
                    snprintf(out + 2*j, 3, "%02x", e->bytes[off + name + j]);
                return true;
            }
            off += name + desc;
            left -= name + desc;
        }
    }
    return false;
}

// Only accept the direct dependencies enumerated above. Never derive a path
// from bytes in a payload. The v4 package does not use RPATH or RUNPATH.
static bool dependencies(const Elf *e, const FpsModule *module) {
    const Elf64_Dyn *dyn = (const void *)(e->bytes + e->dynamic->sh_offset);
    unsigned found = 0, expected = 0;
    bool named = false;
    // The other draw builds share one of the two dependency sets. This
    // checks the inventory only; it never changes platform eligibility.
    bool listener = module->abi == 1;
    unsigned deps = module->eligible ? module->id :
                    (listener || module->sdk >= 34 ? FPS_QPR2_DRAW : FPS_FULL);
    for (size_t j = 0; j < COUNT(libraries); ++j) {
        if (listener && (!strcmp(libraries[j].name, "libdl.so") ||
                         !strcmp(libraries[j].name, "libnativewindow.so"))) continue;
        if (libraries[j].variants & deps) expected |= 1u << j;
    }
    for (size_t i = 0; i < e->dynamic->sh_size / sizeof(*dyn); ++i) {
        Elf64_Sxword tag = dyn[i].d_tag;
        if (tag == DT_NULL) return named && found == expected;
        if (tag == DT_RUNPATH || tag == DT_RPATH) return false;
        if (tag != DT_SONAME && tag != DT_NEEDED) continue;
        if (dyn[i].d_un.d_val >= e->length) return false;
        const char *name = e->strings + dyn[i].d_un.d_val;
        if (tag == DT_SONAME) {
            if (named || strcmp(name, module->soname)) return false;
            named = true;
            continue;
        }
        size_t j = 0;
        while (j < COUNT(libraries) && strcmp(name, libraries[j].name)) ++j;
        if (j == COUNT(libraries) || (found & (1u << j))) return false;
        found |= 1u << j;
    }
    return false;
}

typedef struct {
    const char *name, *version, *provider;
    bool found;
} Import;

// Offsets in the GNU version tables are relative to the current record.
static const void *record(const Elf *e, const Elf64_Shdr *s, size_t off, size_t len) {
    if (!s || off > s->sh_size || len > s->sh_size - off || (s->sh_offset + off) % 4) return NULL;
    return e->bytes + s->sh_offset + off;
}

static bool required_version(const Elf *e, unsigned idx, Import *key) {
    if (idx == 1) return true;
    for (size_t i = 0; ; ) {
        const Elf64_Verneed *n = record(e, e->needs, i, sizeof(*n));
        if (!n || n->vn_file >= e->length) return false;
        size_t j = i + n->vn_aux;
        for (size_t k = 0; k < n->vn_cnt; ++k) {
            const Elf64_Vernaux *a = record(e, e->needs, j, sizeof(*a));
            if (!a || a->vna_name >= e->length) return false;
            if (a->vna_other == idx) {
                key->provider = e->strings + n->vn_file;
                key->version = e->strings + a->vna_name;
                return *key->version != 0;
            }
            if (!a->vna_next) break;
            j += a->vna_next;
        }
        if (!n->vn_next) return false;
        i += n->vn_next;
    }
}

static bool defined_version(const Elf *e, unsigned idx, const char *version) {
    if (!version) return idx && !(idx & 0x8000); // default (non-hidden) export
    for (size_t i = 0; ; ) {
        const Elf64_Verdef *d = record(e, e->defs, i, sizeof(*d));
        if (!d) return false;
        if (d->vd_ndx == (idx & 0x7fff)) {
            const Elf64_Verdaux *a = record(e, e->defs, i + d->vd_aux, sizeof(*a));
            return a && a->vda_name < e->length && !strcmp(version, e->strings + a->vda_name);
        }
        if (!d->vd_next) return false;
        i += d->vd_next;
    }
}

static int by_name(const void *a, const void *b) {
    return strcmp(((const Import *)a)->name, ((const Import *)b)->name);
}

static bool exported(const Elf64_Sym *s) {
    unsigned bind = ELF64_ST_BIND(s->st_info), visibility = s->st_other & 3;
    return s->st_shndx != SHN_UNDEF && (bind == STB_GLOBAL || bind == STB_WEAK) &&
           (visibility == STV_DEFAULT || visibility == STV_PROTECTED);
}

// Check even dormant entries before trusting the v2 inventory. The API note
// distinguishes 31 from 32 despite their identical listener SONAMEs.
bool fps_module_matches(unsigned index, const uint8_t *data, size_t length) {
    if (index >= FPS_MODULE_COUNT) return false;
    const FpsModule *m = &fps_modules[index];
    Elf e = {.bytes = data, .size = length};
    if (!read_elf(&e) || !note(&e, NULL, m->sdk) || !dependencies(&e, m)) return false;
    const char *query = m->abi == 1 ? "fps_listener_v1" : "fps_backend_v4";
    bool found = false;
    for (size_t i = 1; i < e.count; ++i) {
        const Elf64_Sym *s = &e.symbols[i];
        if (s->st_name >= e.length) return false;
        if (!exported(s)) continue;
        if (found || strcmp(e.strings + s->st_name, query) ||
            ELF64_ST_TYPE(s->st_info) != STT_FUNC ||
            (e.versions && !defined_version(&e, e.versions[i], NULL))) return false;
        found = true;
    }
    return found;
}

static const char *scan(const Elf *e, const char *provider, Import *keys, size_t count, unsigned id) {
    bool gui = !strcmp(provider, "libgui.so"), table = false, getter = false, getter_const = false;
    for (size_t i = 1; i < e->count; ++i) {
        const Elf64_Sym *s = &e->symbols[i];
        if (!exported(s)) continue;
        if (s->st_name >= e->length) return fail(provider, "invalid export");
        const char *name = e->strings + s->st_name;
        unsigned v = e->versions ? e->versions[i] : 1;
        if (gui && defined_version(e, v, NULL)) {
            table |= !strcmp(name, "_ZTVN7android21SurfaceComposerClient11TransactionE");
            getter |= !strcmp(name, "_ZN7android21SurfaceComposerClient11Transaction5getIdEv");
            getter_const |= !strcmp(name, "_ZNK7android21SurfaceComposerClient11Transaction5getIdEv");
        }
        size_t lo = 0, hi = count;
        while (lo < hi) {
            size_t mid = lo + (hi - lo) / 2;
            if (strcmp(keys[mid].name, name) < 0) lo = mid + 1;
            else hi = mid;
        }
        for (size_t j = lo; j < count && !strcmp(name, keys[j].name); ++j) {
            if ((!keys[j].provider || !strcmp(provider, keys[j].provider)) &&
                defined_version(e, v, keys[j].version)) keys[j].found = true;
        }
    }
    // Mirror PlatformTransaction::supported(), including its runtime lookups.
    if (gui && !(id == FPS_QPR2_DRAW ? table && getter : !table && getter_const))
        return fail(provider, "incompatible Transaction exports");
    return NULL;
}

static const char *inspect_library(size_t index, int profile, Import *keys, size_t count, unsigned id) {
    const char *name = libraries[index].name;
    char path[96], build[129];
    snprintf(path, sizeof path, "/system/lib64/%s", name);
    int fd = open(path, O_RDONLY | O_CLOEXEC);
    if (fd < 0) return fail(name, "cannot open");
    struct stat st;
    void *data = MAP_FAILED;
    if (!fstat(fd, &st) && S_ISREG(st.st_mode) && st.st_size > 0 && st.st_size <= (64 << 20))
        data = mmap(NULL, st.st_size, PROT_READ, MAP_PRIVATE, fd, 0);
    close(fd);
    if (data == MAP_FAILED) return fail(name, "cannot map");
    Elf e = {.bytes = data, .size = st.st_size};
    const char *reason;
    if (!read_elf(&e)) reason = fail(name, "invalid ARM64 ELF");
    else if (!note(&e, build, 0)) reason = fail(name, "missing build ID");
    else if (profile >= 0 && (!libraries[index].build[profile] ||
             strcmp(libraries[index].build[profile], build))) reason = fail(name, "build ID changed");
    else reason = scan(&e, name, keys, count, id);
    munmap(data, st.st_size);
    if (!reason) {
        size_t used = strlen(report);
        int n = snprintf(report + used, sizeof report - used, " %s=%s", name, build);
        if (n < 0 || (size_t)n >= sizeof report - used) return "build ID report overflow";
    }
    return reason;
}

static const char *inspect_payload(Elf *e, unsigned id, int profile) {
    if (!read_elf(e) || !dependencies(e, fps_graphics(id))) return "invalid backend ELF, SONAME or dependencies";
    Import keys[512] = {0};
    size_t count = 0;
    bool query = false;
    for (size_t i = 1; i < e->count; ++i) {
        const Elf64_Sym *s = &e->symbols[i];
        if (s->st_name >= e->length) return "invalid backend symbol";
        const char *name = e->strings + s->st_name;
        unsigned v = e->versions ? e->versions[i] : 1;
        if (s->st_shndx != SHN_UNDEF) {
            query |= exported(s) && defined_version(e, v, NULL) && !strcmp(name, "fps_backend_v4");
            continue;
        }
        if (ELF64_ST_BIND(s->st_info) == STB_WEAK) continue;
        if (ELF64_ST_BIND(s->st_info) != STB_GLOBAL || !*name || count == COUNT(keys))
            return "invalid backend imports";
        keys[count].name = name;
        if (!required_version(e, v, &keys[count])) return fail(name, "invalid import version");
        ++count;
    }
    if (!query || !count) return "missing fps_backend_v4 or required imports";
    qsort(keys, count, sizeof(*keys), by_name);
    snprintf(report, sizeof report, "abi=arm64-v8a ids=%s exports=%zu",
             profile >= 0 ? "pinned" : "observed", count);
    for (size_t i = 0; i < COUNT(libraries); ++i) {
        if (!(libraries[i].variants & id)) continue;
        const char *reason = inspect_library(i, profile, keys, count, id);
        if (reason) return reason;
    }
    for (size_t i = 0; i < count; ++i)
        if (!keys[i].found) return fail("missing or incompatible export", keys[i].name);
    return NULL;
}

const char *fps_attest(unsigned variant) {
    report[0] = 0;
    const FpsModule *module = fps_graphics(variant);
    if (!module || !(variant & ALL)) return "unknown graphics variant";
    char abi[PROP_VALUE_MAX], sdk[PROP_VALUE_MAX], full[PROP_VALUE_MAX], fp[PROP_VALUE_MAX];
    __system_property_get("ro.product.cpu.abi", abi);
    __system_property_get("ro.build.version.sdk", sdk);
    __system_property_get("ro.build.version.sdk_full", full);
    __system_property_get("ro.build.fingerprint", fp);
    if (strcmp(abi, "arm64-v8a")) return "unsupported CPU ABI";
    char major[16], revision[32];
    snprintf(major, sizeof major, "%u", module->sdk);
    snprintf(revision, sizeof revision, "%u.%u", module->sdk, module->minor);
    if (strcmp(sdk, major) || !*fp) return "unsupported SDK or missing fingerprint";
    int profile = -1;
    if (module->sdk == 36 && !module->minor) {
        for (size_t i = 0; i < COUNT(profiles); ++i)
            if (!strcmp(fp, profiles[i])) profile = (int)i;
    }
    if (strcmp(full, revision) && (*full || profile < 0)) {
        snprintf(error, sizeof error, "expected SDK %s", revision);
        return error;
    }
    long page = sysconf(_SC_PAGESIZE);
    if (page != 4096 && !(profile < 0 && page == 16384)) return "unqualified page size";

    Bundle bundle;
    const char *reason = bundle_open(&bundle);
    if (reason) return reason;
    reason = "backend absent";
    for (unsigned i = 0; i < bundle.count; ++i) {
        const BundleEntry *entry = &bundle.entries[i];
        if (entry->id != variant || entry->abi != FPS_BACKEND_ABI) continue;
        void *data = mmap(NULL, entry->length, PROT_READ, MAP_PRIVATE, bundle.fd, entry->offset);
        reason = "cannot map backend";
        if (data != MAP_FAILED) {
            Elf e = {.bytes = data, .size = entry->length};
            reason = inspect_payload(&e, variant, profile);
            munmap(data, entry->length);
        }
        break;
    }
    close(bundle.fd);
    if (reason) report[0] = 0;
    return reason;
}
