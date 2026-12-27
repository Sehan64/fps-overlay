// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 gh: Sehan64 / tg: @Sehannnnn
//
// Stripped fps-overlay resolver, adapted from CodeFetcher/src/codefetcher.c
// (DEX parser + ZIP reader extended for method verification; binder/CLI/multi-path scan removed).
// Scans ONLY /system/framework/framework.jar for the 8 needed codes.
// Run once per overlay process start; callers must not cache across starts.
// Exit: 0 all resolved, 1 usage, 5 interface missing, 6 missing/ambiguous protocol, 7 inconclusive.

#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>
#include <zlib.h>



struct stats {
    int files_opened, dex_seen, jars_without_dex;
    int skipped_deflated, skipped_unreadable, skipped_bad_dex, skipped_dirs;
    int dex_stored, dex_inflated;
};
static struct stats stats;

// Serializes both resolver entry points: the parser uses global `stats` and lazily
// dlopens libz, so concurrent calls would race. (Non-reentrant: the public
// entry point must not be called recursively, e.g. from a signal handler.)
static pthread_mutex_t resolve_lock = PTHREAD_MUTEX_INITIALIZER;

static int verbose;
#define VLOG(...) do { if (verbose) fprintf(stderr, __VA_ARGS__); } while (0)


static uint32_t rd32(const uint8_t *p) { uint32_t v; memcpy(&v, p, 4); return v; }
static uint16_t rd16(const uint8_t *p) { uint16_t v; memcpy(&v, p, 2); return v; }

static int fits(size_t n, uint64_t off, uint64_t count, uint64_t size) {
    return off <= n && count * size <= n - off;
}

static int uleb(const uint8_t *b, size_t n, size_t *pos, uint32_t *out) {
    uint32_t r = 0;
    for (int shift = 0, i = 0; i < 5; ++i, shift += 7) {
        if (*pos >= n) return -1;
        uint8_t c = b[(*pos)++];
        if (i == 4) {
            // 5th byte: shift is 28, so only the low 4 bits fit in u32 and a
            // continuation bit would mean an overlong/invalid encoding.
            // Reject instead of silently truncating wrapped bits.
            if ((c & 0x80) || ((c & 0x7f) > 0x0f)) return -1;
        }
        r |= (uint32_t)(c & 0x7f) << shift;
        if (!(c & 0x80)) { *out = r; return 0; }
    }
    return -1;
}

struct dex {
    const uint8_t *b;
    size_t n;
    uint32_t proto_n, proto_off, method_n, method_off;
    uint32_t str_n, str_off, type_n, type_off, field_n, field_off, class_n, class_off;
};

static int dex_open(struct dex *d, const uint8_t *base, size_t n, size_t hdr_off) {
    if (hdr_off > n || n - hdr_off < 0x70) return -1;
    const uint8_t *b = base + hdr_off;
    size_t min_hdr = memcmp(b + 4, "041\0", 4) == 0 ? 0x78u : 0x70u;
    if (min_hdr != 0x78 && memcmp(b+4, "035\0", 4) && memcmp(b+4, "037\0", 4) &&
        memcmp(b+4, "038\0", 4) && memcmp(b+4, "039\0", 4) && memcmp(b+4, "040\0", 4)) return -1;
    if (n - hdr_off < min_hdr || memcmp(b, "dex\n", 4) != 0 ||
        rd32(b + 40) != 0x12345678u) return -1;
    // v041 table offsets are relative to the physical container, and a
    // logical dex can share data with later entries in that container.
    uint32_t file_size = rd32(b + 32);
    if (file_size < min_hdr || file_size > n - hdr_off || rd32(b+36) != min_hdr) return -1;
    if (min_hdr == 0x78) {
        if (rd32(b+112) != n || rd32(b+116) != hdr_off) return -1;
    } else if (hdr_off || file_size != n) return -1;
    size_t bound = n;
    d->b = base;
    d->n = bound;
    d->proto_n = rd32(b + 72); d->proto_off = rd32(b + 76);
    d->method_n = rd32(b + 88); d->method_off = rd32(b + 92);
    d->str_n = rd32(b + 56);   d->str_off = rd32(b + 60);
    d->type_n = rd32(b + 64);  d->type_off = rd32(b + 68);
    d->field_n = rd32(b + 80); d->field_off = rd32(b + 84);
    d->class_n = rd32(b + 96); d->class_off = rd32(b + 100);
    if (!fits(bound, d->proto_off, d->proto_n, 12) || !fits(bound, d->method_off, d->method_n, 8) ||
        !fits(bound, d->str_off, d->str_n, 4) || !fits(bound, d->type_off, d->type_n, 4) ||
        !fits(bound, d->field_off, d->field_n, 8) || !fits(bound, d->class_off, d->class_n, 32))
        return -1;
    return 0;
}

static const char *dex_string(const struct dex *d, uint32_t idx) {
    if (idx >= d->str_n) return NULL;
    size_t pos = rd32(d->b + d->str_off + (size_t)idx * 4);
    uint32_t ulen;
    if (pos >= d->n || uleb(d->b, d->n, &pos, &ulen) < 0 || pos >= d->n) return NULL;
    if (!memchr(d->b + pos, 0, d->n - pos)) return NULL;
    return (const char *)d->b + pos;
}

static int skip_value(const uint8_t *b, size_t n, size_t *pos, int depth) {
    if (depth > 8 || *pos >= n) return -1;
    uint8_t h = b[(*pos)++];
    unsigned type = h & 0x1f, arg = h >> 5;
    uint32_t cnt, tmp;
    switch (type) {
        case 0x1c:
            if (uleb(b, n, pos, &cnt) < 0 || cnt > n - *pos) return -1;
            while (cnt--) if (skip_value(b, n, pos, depth + 1) < 0) return -1;
            return 0;
        case 0x1d:
            if (uleb(b, n, pos, &tmp) < 0 || uleb(b, n, pos, &cnt) < 0 ||
                cnt > (n - *pos) / 2) return -1;
            while (cnt--)
                if (uleb(b, n, pos, &tmp) < 0 || skip_value(b, n, pos, depth + 1) < 0) return -1;
            return 0;
        case 0x1e:
        case 0x1f:
            return 0;
        default:
            if ((size_t)arg + 1 > n - *pos) return -1;
            *pos += arg + 1;
            return 0;
    }
}

enum { R_FOUND, R_NO_CLASS, R_NO_FIELD, R_BAD };

static const char *type_name(const struct dex *d, uint32_t idx) {
    if (idx >= d->type_n) return NULL;
    return dex_string(d, rd32(d->b + d->type_off + 4u * (size_t)idx));
}

// Check the actual declared method, including argument order and return
// type. A reference in another class's method table is insufficient.
static int match_proto(const struct dex *d, uint16_t idx, const char *signature) {
    if (idx >= d->proto_n) return 0;
    const uint8_t *proto = d->b + d->proto_off + 12u * idx;
    const char *ret = type_name(d, rd32(proto + 4));
    uint32_t off = rd32(proto + 8);
    const char *p = signature + 1;
    if (off) {
        if (!fits(d->n, off, 1, 4)) return 0;
        uint32_t n = rd32(d->b + off);
        if (n > 2 || !fits(d->n, (size_t)off + 4, n, 2)) return 0;
        for (uint32_t i = 0; i < n; i++) {
            const char *type = type_name(d, rd16(d->b + off + 4 + 2 * i));
            if (!type || *p == ')') return 0;
            // Compare each argument separately: malformed types must not
            // concatenate into a valid descriptor with a different arity.
            size_t len = *p == 'L' ? (size_t)(strchr(p, ';') - p) + 1 : 1;
            if (strlen(type) != len || memcmp(p, type, len)) return 0;
            p += len;
        }
    }
    return *p == ')' && ret && !strcmp(p + 1, ret);
}

static int declared_method(const struct dex *d, uint32_t owner, size_t pos,
                           const char *method, const char *signature) {
    uint32_t counts[4], skip;
    for (int i = 0; i < 4; i++)
        if (uleb(d->b, d->n, &pos, &counts[i]) < 0) return R_BAD;
    // Skip static fields, instance fields and direct methods.
    for (int group = 0; group < 3; group++) {
        for (uint32_t i = 0; i < counts[group]; i++)
            for (int j = 0; j < (group == 2 ? 3 : 2); j++)
                if (uleb(d->b, d->n, &pos, &skip) < 0) return R_BAD;
    }
    uint32_t idx = 0;
    int result = R_NO_FIELD;
    for (uint32_t i = 0; i < counts[3]; i++) {
        uint32_t delta, flags, code;
        if (uleb(d->b, d->n, &pos, &delta) < 0 || delta >= d->method_n - idx ||
            (i && !delta) || uleb(d->b, d->n, &pos, &flags) < 0 ||
            uleb(d->b, d->n, &pos, &code) < 0)
            return R_BAD;
        idx += delta;
        const uint8_t *id = d->b + d->method_off + (size_t)idx * 8;
        const char *name = dex_string(d, rd32(id + 4));
        if (!name || rd16(id) != owner) return R_BAD;
        if (strcmp(name, method)) continue;
        // Known AIDL interface methods are public, abstract, non-static.
        if ((flags & 0x409) != 0x401 || code != 0) return R_BAD;
        if (result == R_FOUND || !match_proto(d, rd16(id + 2), signature)) return R_BAD;
        result = R_FOUND;
    }
    return result;
}

static int dex_lookup(const struct dex *d, const char *cls, const char *field,
                      int32_t *out, const char *signature) {
    // Walk definitions, not references: an unsorted table or a duplicate
    // string/type id cannot hide a second definition. An unreadable class
    // name means we cannot exclude a duplicate in this DEX.
    const uint8_t *definition = NULL;
    for (uint32_t i = 0; i < d->class_n; ++i) {
        const uint8_t *cd = d->b + d->class_off + (size_t)i * 32;
        const char *name = type_name(d, rd32(cd));
        if (!name) return R_BAD;
        if (strcmp(name, cls)) continue;
        if (definition) return R_BAD;
        definition = cd;
    }
    if (definition) {
        const uint8_t *cd = definition;
        uint32_t t = rd32(cd);
        uint32_t data_off = rd32(cd + 24), vals_off = rd32(cd + 28);
        if (signature) {
            if (!(rd32(cd + 4) & 0x200) || !data_off) return R_BAD;
            return declared_method(d, t, data_off, field, signature);
        }
        if (!data_off || !vals_off) return R_NO_FIELD;
        if (data_off >= d->n || vals_off >= d->n) return R_BAD;

        size_t pos = data_off;
        uint32_t sf, inf, dm, vm;
        if (uleb(d->b, d->n, &pos, &sf) < 0 || uleb(d->b, d->n, &pos, &inf) < 0 ||
            uleb(d->b, d->n, &pos, &dm) < 0 || uleb(d->b, d->n, &pos, &vm) < 0) return R_BAD;
        size_t vp = vals_off;
        uint32_t cnt, idx = 0;
        // A bound for the known AIDL stubs, including unrelated methods.
        // An unfamiliar larger schema must not bypass the collision check.
        int32_t transactions[4096];
        if (sf > 4096 || sf > (d->n - pos) / 2 ||
            uleb(d->b, d->n, &vp, &cnt) < 0 || cnt > sf) return R_BAD;
        int found = -1;
        for (uint32_t k = 0; k < sf; ++k) {
            uint32_t diff, flags;
            if (uleb(d->b, d->n, &pos, &diff) < 0 || uleb(d->b, d->n, &pos, &flags) < 0 ||
                (k && !diff) || diff >= d->field_n - idx) return R_BAD;
            idx += diff;
            const uint8_t *id = d->b + d->field_off + (size_t)idx * 8;
            const char *nm = dex_string(d, rd32(id + 4));
            if (!nm || rd16(id) != t) return R_BAD;
            transactions[k] = -1;
            if (k >= cnt) continue;
            if (strncmp(nm, "TRANSACTION_", 12)) {
                if (skip_value(d->b, d->n, &vp, 0) < 0) return R_BAD;
                continue;
            }
            const char *type = type_name(d, rd16(id + 2));
            if (vp >= d->n || !type || strcmp(type, "I") || (flags & 0x18) != 0x18) return R_BAD;
            uint8_t h = d->b[vp++];
            unsigned size = (h >> 5) + 1;
            if ((h & 0x1f) != 0x04 || size > 4 || size > d->n - vp) return R_BAD;
            uint32_t v = 0;
            for (unsigned i = 0; i < size; ++i) v |= (uint32_t)d->b[vp++] << (8 * i);
            if (size < 4 && (v & (1u << (size * 8 - 1)))) v |= ~0u << (size * 8);
            transactions[k] = (int32_t)v;
            if (!strcmp(nm, field)) {
                if (found >= 0) return R_BAD;
                found = (int)k;
            }
        }
        if (found < 0) return R_NO_FIELD;
        // A collision with an unrelated OEM method is just as ambiguous as
        // one between two methods we intend to use.
        for (int k = 0; k < (int)cnt; ++k)
            if (k != found && transactions[k] == transactions[found]) return R_BAD;
        *out = transactions[found];
        return R_FOUND;
    }
    return R_NO_CLASS;
}

typedef int (*dex_cb)(const uint8_t *dex, size_t size, void *ctx);

typedef int (*zinit_t)(z_stream *, int, const char *, int);
typedef int (*zinflate_t)(z_stream *, int);
typedef int (*zend_t)(z_stream *);

static int inflate_dex(const uint8_t *src, uint32_t csize, uint8_t *dst, uint32_t usize) {
    static int tried;
    static void *zh;
    static zinit_t zinit;
    static zinflate_t zinflate;
    static zend_t zend;
    if (!tried) {
        tried = 1;
        zh = dlopen("libz.so", RTLD_LAZY | RTLD_LOCAL);
#ifndef __ANDROID__
        if (!zh) zh = dlopen("libz.so.1", RTLD_LAZY | RTLD_LOCAL);
#endif
        if (zh) {
            zinit = (zinit_t)dlsym(zh, "inflateInit2_");
            zinflate = (zinflate_t)dlsym(zh, "inflate");
            zend = (zend_t)dlsym(zh, "inflateEnd");
        }
        if (!zinit || !zinflate || !zend)
            VLOG("libz unavailable, compressed dex will be skipped\n");
    }
    if (!zinit || !zinflate || !zend) return -1;
    z_stream s;
    memset(&s, 0, sizeof(s));
    s.next_in = (Bytef *)(uintptr_t)src;
    s.avail_in = csize;
    s.next_out = dst;
    s.avail_out = usize;
    if (zinit(&s, -MAX_WBITS, ZLIB_VERSION, (int)sizeof(z_stream)) != Z_OK) return -1;
    int r = zinflate(&s, Z_FINISH);
    if (zend(&s) != Z_OK) return -1;
    return r == Z_STREAM_END && s.total_out == usize && s.total_in == csize ? 0 : -1;
}

/* Only classes.dex and classesN.dex (decimal N) are DEX entries. Streaming
 * writers may put zero sizes in the LFH; sizes are always read from the CD. */
static int is_classes_dex(const char *name, uint16_t nlen) {
    if (nlen == 11) return !memcmp(name, "classes.dex", 11);
    if (nlen < 12 || memcmp(name, "classes", 7) || memcmp(name + nlen - 4, ".dex", 4))
        return 0;
    for (uint16_t i = 7; i < nlen - 4; ++i)
        if (name[i] < '0' || name[i] > '9') return 0;
    return 1;
}

static int zip_each_dex(const uint8_t *z, size_t n, dex_cb cb, void *ctx) {
    if (n < 22) { stats.skipped_bad_dex++; return 0; }
    size_t eocd = (size_t)-1;
    size_t lowest = n > 22 + 65535 ? n - 22 - 65535 : 0;
    /* Scan backwards: the EOCD (with its trailing comment) is the last record.
     * A candidate must end exactly at EOF and its Central Directory must lie
     * before it; otherwise it is a signature in the comment or file data.
     * A *complete* fake EOCD at the highest matching address is inherently
     * indistinguishable from the real one (ZIP has no checksum here), so we
     * accept it rather than guess. */
    for (size_t i = n - 22 + 1; i-- > lowest;) {
        if (rd32(z + i) != 0x06054b50u) continue;
        uint32_t cd_off = rd32(z + i + 16), cd_size = rd32(z + i + 12);
        uint32_t entries = rd16(z + i + 10);
        if ((uint64_t)entries * 46 > cd_size) continue;  /* CD cannot hold entries */
        if ((uint64_t)i + 22 + rd16(z + i + 20) != n) continue;
        if (cd_off > i || (uint64_t)cd_off + cd_size > i) continue;
        if (cd_size > 0 && rd32(z + cd_off) != 0x02014b50u) continue;
        eocd = i;
        break;
    }
    if (eocd == (size_t)-1) { stats.skipped_bad_dex++; return 0; }
    uint32_t entries = rd16(z + eocd + 10), cd_off = rd32(z + eocd + 16);
    uint32_t cd_size = rd32(z + eocd + 12);
    if (rd16(z+eocd+4) || rd16(z+eocd+6) || rd16(z+eocd+8) != entries ||
        (size_t)cd_off + cd_size != eocd) { stats.skipped_bad_dex++; return 0; }
    uint32_t dex_entries = 0;
    size_t p = cd_off;
    for (uint32_t e = 0; e < entries; ++e) {
        if (p > n || n - p < 46 || rd32(z + p) != 0x02014b50u) {
            stats.skipped_bad_dex++;
            return 0;
        }
        uint16_t method = rd16(z + p + 10);
        uint32_t csize = rd32(z + p + 20), usize = rd32(z + p + 24);
        uint16_t nlen = rd16(z + p + 28), elen = rd16(z + p + 30), clen = rd16(z + p + 32);
        uint32_t lho = rd32(z + p + 42);
        const char *name = (const char *)z + p + 46;
        uint64_t next = (uint64_t)p + 46 + nlen + elen + clen;
        if (next > n || next > (uint64_t)cd_off + cd_size) {
            stats.skipped_bad_dex++;
            return 0;
        }

        if (is_classes_dex(name, nlen)) {
            dex_entries++;
            if (!fits(n, lho, 1, 30) || rd32(z + lho) != 0x04034b50u) {
                stats.skipped_bad_dex++;
                p = (size_t)next;
                continue;
            }
            uint64_t data = (uint64_t)lho + 30 + rd16(z + lho + 26) + rd16(z + lho + 28);
            if ((rd16(z+p+8) & 1) || rd16(z+lho+8) != method || rd16(z+lho+26) != nlen ||
                !fits(cd_off, data, csize, 1) || memcmp(z+lho+30, name, nlen) ||
                !usize || usize > (256u << 20) || csize > (256u << 20) ||
                !fits(n, data, csize, 1)) {
                stats.skipped_bad_dex++;
            } else {
                const uint8_t *src = z + (size_t)data;
                int ok = 0;
                if (method == 0 && csize == usize) {
                    stats.dex_stored++;
                    ok = cb(src, usize, ctx);
                } else if (method == 8) {
                    uint8_t *buf = malloc(usize);
                    if (!buf) {
                        stats.skipped_deflated++;
                    } else {
                        int inflated = inflate_dex(src, csize, buf, usize) == 0;
                        if (!inflated) stats.skipped_deflated++;
                        else {
                            stats.dex_inflated++;
                            ok = cb(buf, usize, ctx);
                        }
                        free(buf);
                    }
                } else {
                    stats.skipped_bad_dex++;
                }
                if (ok) return 1;
            }
        }
        p = (size_t)next;
    }
    if (p != (size_t)cd_off + cd_size) stats.skipped_bad_dex++;
    if (dex_entries == 0) stats.jars_without_dex++;
    return 0;
}


struct fps_query {
    const char *cls;
    const char *field;
    int32_t code;
    const char *iface, *signature;
    int field_state, method_state;
};

struct fps_ctx { struct fps_query *qs; int nq; };

static int fps_on_dex(const uint8_t *b, size_t n, void *ctx) {
    struct fps_ctx *c = ctx;
    if (n < 0x70) { stats.skipped_bad_dex++; return 0; }
    size_t off = 0;
    while (n - off >= 0x70) {
        struct dex d;
        if (dex_open(&d, b, n, off) < 0) { stats.skipped_bad_dex++; break; }
        stats.dex_seen++;
        for (int i = 0; i < c->nq; ++i) {
            struct fps_query *q = &c->qs[i];
            int32_t value = -1;
            int r = dex_lookup(&d, q->cls, q->field, &value, NULL);
            if (r != R_NO_CLASS) {
                if (q->field_state || r == R_BAD) q->field_state = -1;
                else q->field_state = r == R_FOUND ? 1 : 2;
                q->code = value;
            }
            r = dex_lookup(&d, q->iface, q->field + strlen("TRANSACTION_"), NULL, q->signature);
            if (r != R_NO_CLASS) {
                if (q->method_state || r == R_BAD) q->method_state = -1;
                else q->method_state = r == R_FOUND ? 1 : 2;
            }
        }
        if (memcmp(b + off + 4, "041\0", 4) != 0) break;
        uint32_t fsize = rd32(b + off + 32);
        if (fsize < 0x78 || fsize > n - off) { stats.skipped_bad_dex++; break; }
        off += fsize;
        if (off != n && n - off < 0x78) stats.skipped_bad_dex++;
    }
    return 0;
}

struct fps_target { const char *key; const char *descriptor; const char *method; const char *signature; };

// Keep the diagnostic and live ABI in the same order as src/binder.rs.
enum {
    WIN_REGISTER, WIN_UNREGISTER, ATM_REGISTER, ATM_UNREGISTER, ATM_GET_FOCUSED,
    CB_FPS, CB_FOCUS_CHANGED, CB_MOVED_TO_FRONT, CODE_COUNT
};

static const struct fps_target fps_targets[] = {
    {"win_register_fps", "android.view.IWindowManager", "registerTaskFpsCallback", "(ILandroid/window/ITaskFpsCallback;)V"},
    {"win_unregister_fps", "android.view.IWindowManager", "unregisterTaskFpsCallback", "(Landroid/window/ITaskFpsCallback;)V"},
    {"atm_register_stack", "android.app.IActivityTaskManager", "registerTaskStackListener", "(Landroid/app/ITaskStackListener;)V"},
    {"atm_unregister_stack", "android.app.IActivityTaskManager", "unregisterTaskStackListener", "(Landroid/app/ITaskStackListener;)V"},
    {"atm_get_focused", "android.app.IActivityTaskManager", "getFocusedRootTaskInfo", "()Landroid/app/ActivityTaskManager$RootTaskInfo;"},
    {"cb_fps_reported", "android.window.ITaskFpsCallback", "onFpsReported", "(F)V"},
    {"cb_focus_changed", "android.app.ITaskStackListener", "onTaskFocusChanged", "(IZ)V"},
    {"cb_moved_to_front", "android.app.ITaskStackListener", "onTaskMovedToFront", "(Landroid/app/ActivityManager$RunningTaskInfo;)V"},
};
_Static_assert(sizeof(fps_targets) / sizeof(fps_targets[0]) == CODE_COUNT, "resolver ABI mismatch");

static int resolve_codes_inner(const char *jar, int32_t *codes, int n_codes) {
    if (!jar || !codes || n_codes != CODE_COUNT) return 1;
    memset(&stats, 0, sizeof(stats));
    for (int i = 0; i < n_codes; ++i) codes[i] = -1;
    struct fps_query qs[CODE_COUNT];
    char iface[CODE_COUNT][512], clsbuf[CODE_COUNT][512], fldbuf[CODE_COUNT][256];
    for (int i = 0; i < CODE_COUNT; ++i) {
        size_t k = 0;
        clsbuf[i][k++] = 'L';
        for (const char *s = fps_targets[i].descriptor; *s && k < sizeof(clsbuf[i]) - 8; ++s)
            clsbuf[i][k++] = *s == '.' ? '/' : *s;
        memcpy(iface[i], clsbuf[i], k);
        memcpy(iface[i] + k, ";", 2);
        memcpy(clsbuf[i] + k, "$Stub;", 7);
        clsbuf[i][k + 7] = 0;
        snprintf(fldbuf[i], sizeof(fldbuf[i]), "TRANSACTION_%s", fps_targets[i].method);
        qs[i] = (struct fps_query){.cls = clsbuf[i], .field = fldbuf[i], .code = -1,
            .iface = iface[i], .signature = fps_targets[i].signature};
    }
    struct fps_ctx ctx = { qs, CODE_COUNT };
    int fd = open(jar, O_RDONLY | O_CLOEXEC);
    if (fd < 0) { stats.skipped_unreadable++; return 7; }
    struct stat st;
    if (fstat(fd, &st) < 0 || !S_ISREG(st.st_mode) || st.st_size < 22) { close(fd); return 7; }
    size_t n = (size_t)st.st_size;
    void *m = mmap(NULL, n, PROT_READ, MAP_PRIVATE, fd, 0);
    close(fd);
    if (m == MAP_FAILED) return 7;
    stats.files_opened = 1;
    zip_each_dex(m, n, fps_on_dex, &ctx);
    munmap(m, n);
    // An unreadable entry could contain another definition of any Stub.
    // Never publish partial results from an incomplete archive scan.
    if (stats.skipped_deflated || stats.skipped_bad_dex || !stats.dex_seen) return 7;
    int rc = 0;
    for (int i = 0; i < CODE_COUNT; ++i) {
        const struct fps_query *q = &qs[i];
        if (q->field_state == 1 && q->method_state == 1 && q->code > 0 && q->code <= 0xffffff) {
            codes[i] = q->code;
        } else if (!q->field_state && !q->method_state) {
            if (!rc) rc = 5;
        } else {
            if (q->field_state < 0 || q->method_state < 0) codes[i] = -2;
            rc = 6;
        }
    }
    return rc;
}

/* Public entry point: serialized (global stats + lazy libz init are not
 * thread-safe). Exit codes are those of resolve_codes_inner. */
int fps_resolve_codes(const char *jar, int32_t *codes, int n_codes) {
    pthread_mutex_lock(&resolve_lock);
    int rc = resolve_codes_inner(jar, codes, n_codes);
    pthread_mutex_unlock(&resolve_lock);
    return rc;
}

// Preserve the scan result for diagnostics but publish only usable protocols.
// dex_lookup already rejects collisions with *any* transaction in the same
// Stub. The same number on a different interface is valid.
int fps_resolve_live_codes(const char *jar, int32_t *codes, int n_codes) {
    if (!codes) return 1;
    for (int i = 0; i < n_codes && i < CODE_COUNT; ++i) codes[i] = 0;
    if (n_codes != CODE_COUNT) return 1;

    int32_t raw[CODE_COUNT];
    int rc = fps_resolve_codes(jar, raw, CODE_COUNT);
    if (rc != 0 && rc != 5 && rc != 6) return rc;

    // The root-task query is independent of both subscriptions. Its reply
    // shape differs from Android 11's getFocusedStackInfo().
    if (raw[ATM_GET_FOCUSED] > 0) codes[ATM_GET_FOCUSED] = raw[ATM_GET_FOCUSED];
    if (raw[ATM_REGISTER] > 0 && raw[ATM_UNREGISTER] > 0 && raw[CB_FOCUS_CHANGED] > 0) {
        codes[ATM_REGISTER] = raw[ATM_REGISTER];
        codes[ATM_UNREGISTER] = raw[ATM_UNREGISTER];
        codes[CB_FOCUS_CHANGED] = raw[CB_FOCUS_CHANGED];
        if (raw[CB_MOVED_TO_FRONT] > 0) codes[CB_MOVED_TO_FRONT] = raw[CB_MOVED_TO_FRONT];
    }
    if (raw[WIN_REGISTER] > 0 && raw[WIN_UNREGISTER] > 0 && raw[CB_FPS] > 0) {
        codes[WIN_REGISTER] = raw[WIN_REGISTER];
        codes[WIN_UNREGISTER] = raw[WIN_UNREGISTER];
        codes[CB_FPS] = raw[CB_FPS];
    }
    return rc;
}

#ifndef FPS_NO_MAIN
int main(int argc, char **argv) {
    const char *jar = "/system/framework/framework.jar";
    if (argc == 2) jar = argv[1];
    else if (argc != 1) {
        fprintf(stderr, "usage: %s [framework.jar]\n", argv[0]);
        return 1;
    }
    int32_t codes[CODE_COUNT];
    int rc = fps_resolve_codes(jar, codes, CODE_COUNT);
    for (int i = 0; i < CODE_COUNT; ++i)
        printf("%s=%d\n", fps_targets[i].key, (int)codes[i]);
    fprintf(stderr, "fps_resolve: rc=%d dex=%d stored=%d inflated=%d skipped_deflate=%d baddex=%d unreadable=%d\n",
            rc, stats.dex_seen, stats.dex_stored, stats.dex_inflated,
            stats.skipped_deflated, stats.skipped_bad_dex, stats.skipped_unreadable);
    return rc;
}
#endif
