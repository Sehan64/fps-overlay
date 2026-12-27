// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Passive inspection only. Match imports against the artifact's direct dependencies.
// Do not use dlopen here: it would run library constructors in the probe.
#include <stdbool.h>
#define COUNT(a) (sizeof(a) / sizeof((a)[0]))
typedef struct {
    const char *name, *version;
    bool weak;
} Import;
#include "compat_manifest.h"

typedef struct {
    uint64_t providers;
    bool wrong_version;
} Match;

static void quoted(const char *s) {
    putchar('"');
    for (const unsigned char *p = (const unsigned char *)s; *p; ++p) {
        if (*p < 32 || *p == '"' || *p == '\\') printf("\\u%04x", *p);
        else putchar(*p);
    }
    putchar('"');
}

static const void *section(const ElfView *e, const Elf64_Shdr *s, size_t align) {
    if (s->sh_offset % align || s->sh_offset > e->size ||
        s->sh_size > e->size - s->sh_offset) return NULL;
    return e->data + s->sh_offset;
}

static void build_id(const ElfView *e) {
    for (size_t i = 0; i < e->phnum; ++i) {
        const Elf64_Phdr *p = &e->phdrs[i];
        if (p->p_type != PT_NOTE || p->p_offset > e->size ||
            p->p_filesz > e->size - p->p_offset) continue;
        size_t off = p->p_offset, end = off + p->p_filesz;
        while (end - off >= sizeof(Elf64_Nhdr)) {
            Elf64_Nhdr note;
            memcpy(&note, e->data + off, sizeof note);
            off += sizeof note;
            size_t name = ((size_t)note.n_namesz + 3) & ~(size_t)3;
            size_t desc = ((size_t)note.n_descsz + 3) & ~(size_t)3;
            if (name + desc > end - off) break;
            if (note.n_type == NT_GNU_BUILD_ID && note.n_namesz == 4 &&
                !memcmp(e->data + off, "GNU", 4) && note.n_descsz && note.n_descsz <= 64) {
                putchar('"');
                for (size_t j = 0; j < note.n_descsz; ++j)
                    printf("%02x", e->data[off + name + j]);
                putchar('"');
                return;
            }
            off += name + desc;
        }
    }
    printf("null");
}

// Resolve GNU version definitions. Undefined imports have separate VERNEED
// entries, so inspect version indices only for externally visible definitions.
static const char *version_name(const ElfView *e, const Elf64_Shdr *defs, unsigned idx) {
    if (idx <= 1) return "";
    if (!defs) return NULL;
    const uint8_t *base = section(e, defs, 4);
    if (!base) return NULL;
    size_t left = defs->sh_size;
    while (left >= sizeof(Elf64_Verdef)) {
        const Elf64_Verdef *d = (const Elf64_Verdef *)base;
        if (d->vd_ndx == idx) {
            if (d->vd_aux % 4 || d->vd_aux > left - sizeof(Elf64_Verdaux)) return NULL;
            const Elf64_Verdaux *a = (const Elf64_Verdaux *)(base + d->vd_aux);
            return a->vda_name < e->dynstr_size ? e->dynstr + a->vda_name : NULL;
        }
        if (d->vd_next < sizeof(*d) || d->vd_next % 4 || d->vd_next > left) break;
        base += d->vd_next;
        left -= d->vd_next;
    }
    return NULL;
}

static const char *scan_exports(const ElfView *e, Match *matches, uint64_t bit,
                                const Import *requested, size_t count) {
    if (!e->dynsym || !e->dynsym_count) return "no_dynsym";
    const Elf64_Ehdr *eh = (const Elf64_Ehdr *)e->data;
    const Elf64_Shdr *sh = (const Elf64_Shdr *)(e->data + eh->e_shoff);
    const uint16_t *versions = NULL;
    const Elf64_Shdr *defs = NULL;
    for (size_t i = 0; i < eh->e_shnum; ++i) {
        if (sh[i].sh_type == SHT_GNU_versym) {
            versions = section(e, &sh[i], 2);
            if (!versions || sh[i].sh_size != 2 * e->dynsym_count) return "bad_versym";
        }
        if (sh[i].sh_type == SHT_GNU_verdef) defs = &sh[i];
    }
    if (defs && !versions) return "bad_versym";
    // The count is supplied by a compiled-in manifest, never by the ELF.
    Match local[count];
    memset(local, 0, sizeof local);
    for (size_t i = 0; i < e->dynsym_count; ++i) {
        const Elf64_Sym *s = &e->dynsym[i];
        unsigned bind = ELF64_ST_BIND(s->st_info), vis = s->st_other & 3;
        if (s->st_shndx == SHN_UNDEF || (bind != STB_GLOBAL && bind != STB_WEAK) ||
            (vis != STV_DEFAULT && vis != STV_PROTECTED)) continue;
        if (s->st_name >= e->dynstr_size) return "bad_name";
        const char *name = e->dynstr + s->st_name;
        size_t lo = 0, hi = count;
        while (lo < hi) {
            size_t mid = lo + (hi - lo) / 2;
            if (strcmp(requested[mid].name, name) < 0) lo = mid + 1;
            else hi = mid;
        }
        for (size_t j = lo; j < count && !strcmp(requested[j].name, name); ++j) {
            unsigned v = versions ? versions[i] : 1;
            const char *actual = version_name(e, defs, v & 0x7fff);
            if (!actual) return "bad_version";
            if (*requested[j].version ? !strcmp(actual, requested[j].version) : !(v & 0x8000))
                local[j].providers = bit;
            else local[j].wrong_version = true;
        }
    }
    for (size_t j = 0; j < count; ++j) {
        matches[j].providers |= local[j].providers;
        matches[j].wrong_version |= local[j].wrong_version;
    }
    return NULL;
}

// These sorted, compiled-in lookup sets are separate from schema 2 imports.
static const Import binder_keys[] = {
    {"ABinderProcess_isThreadPoolStarted", "", false},
    {"ABinderProcess_setThreadPoolMaxThreadCount", "", false},
    {"ABinderProcess_startThreadPool", "", false},
    {"AParcel_getDataSize", "", false},
    {"AServiceManager_checkService", "", false},
};

static int library_symbols(const char *path, const Import *keys, size_t count) {
    Match found[count];
    memset(found, 0, sizeof found);
    ElfView e;
    const char *error = "unreadable_or_invalid";
    const char *slash = strrchr(path, '/');
    printf("{\"library\":"); quoted(slash ? slash + 1 : path);
    printf(",\"build_id\":");
    if (elf_open(path, &e) == 0) {
        build_id(&e);
        error = scan_exports(&e, found, 1, keys, count);
        elf_close(&e);
    } else printf("null");
    printf(",\"status\":"); quoted(error ? error : "ok");
    printf(",\"lookups\":{");
    for (size_t i = 0; i < count; ++i) {
        if (i) putchar(',');
        quoted(keys[i].name); putchar(':');
        quoted(error ? "unknown" : found[i].providers ? "found" : "absent");
    }
    puts("}}");
    return ferror(stdout) ? 1 : 0;
}

static int transaction_symbols(const char *path, bool include_const) {
    const Import get_id = {"_ZN7android21SurfaceComposerClient11Transaction5getIdEv", "", false};
    const Import get_id_const = {"_ZNK7android21SurfaceComposerClient11Transaction5getIdEv", "", false};
    const Import vtable = {"_ZTVN7android21SurfaceComposerClient11TransactionE", "", false};
    const Import qpr2[] = {get_id, vtable};
    const Import all[] = {get_id, get_id_const, vtable};
    return include_const ? library_symbols(path, all, COUNT(all)) :
                           library_symbols(path, qpr2, COUNT(qpr2));
}

static void property(const char *key) {
    char val[PROP_VALUE_MAX] = {0};
    if (__system_property_get(key, val)) quoted(val);
    else printf("null");
}

static int json_report(const char *libdir, const char *jar) {
    printf("{\"schema\":2,\"artifact_sha256\":\"%s\",\"uid\":%u,\"page_size\":%ld,\"sdk\":",
           ARTIFACT_SHA256, getuid(), sysconf(_SC_PAGESIZE));
    property("ro.build.version.sdk");
    printf(",\"fingerprint\":"); property("ro.build.fingerprint");
    printf(",\"abi\":"); property("ro.product.cpu.abi");
    int32_t codes[8];
    int rc = fps_resolve_codes(jar, codes, 8);
    printf(",\"resolver_rc\":%d,\"methods\":{", rc);
    for (size_t i = 0; i < COUNT(codes); ++i) {
        if (i) putchar(',');
        quoted(CODE_KEYS[i]);
        if (codes[i] > 0) printf(":%d", codes[i]);
        else printf(":\"%s\"", rc == 7 || codes[i] == -2 ? "unknown" : "absent");
    }
    printf("},\"libraries\":{");
    Match matches[COUNT(imports)] = {0};
    bool incomplete = false;
    for (size_t i = 0; i < COUNT(libraries); ++i) {
        if (i) putchar(',');
        quoted(libraries[i]);
        printf(":{\"build_id\":");
        ElfView e;
        char path[512];
        snprintf(path, sizeof path, "%s/%s", libdir, libraries[i]);
        const char *error = "unreadable_or_invalid";
        if (elf_open(path, &e) == 0) {
            build_id(&e);
            error = scan_exports(&e, matches, UINT64_C(1) << i, imports, COUNT(imports));
            elf_close(&e);
        } else printf("null");
        incomplete |= error != NULL;
        printf(",\"status\":"); quoted(error ? error : "ok"); putchar('}');
    }
    printf("},\"imports\":[");
    for (size_t j = 0; j < COUNT(imports); ++j) {
        if (j) putchar(',');
        printf("{\"name\":"); quoted(imports[j].name);
        printf(",\"version\":"); quoted(imports[j].version);
        uint64_t bits = matches[j].providers;
        const char *status = bits ? ((bits & (bits - 1)) ? "multiple" : "found") :
            incomplete ? "unknown" : matches[j].wrong_version ? "version_mismatch" : "absent";
        printf(",\"weak\":%s,\"status\":\"%s\",\"providers\":[", imports[j].weak ? "true" : "false", status);
        bool first = true;
        for (size_t i = 0; i < COUNT(libraries); ++i) {
            if (!(bits & (UINT64_C(1) << i))) continue;
            if (!first) putchar(',');
            first = false;
            quoted(libraries[i]);
        }
        printf("]}");
    }
    puts("]}");
    return ferror(stdout) ? 1 : 0;
}
