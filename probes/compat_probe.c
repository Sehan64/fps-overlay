// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

/*
 * compat_probe.c — Read-only cross-device compatibility probe for fps-overlay.
 *
 * Links ONLY against stable NDK libs (libc, libdl, libz). Never links or runs
 * private platform C++ code (libgui/libui/libinput/libc++), targeting ARM64
 * API 24+ as shell (uid 2000).
 *
 * Usage:
 *   /data/local/tmp/fps-overlay-compat [--json|--binder-symbols|--qpr2-symbols|--transaction-symbols|--buffer-symbols|--android13-symbols|--active]
 */
#define _GNU_SOURCE
#include <elf.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/system_properties.h>
#include <unistd.h>

/* From resolver/fps_resolve.c compiled with -DFPS_NO_MAIN */
extern int fps_resolve_codes(const char *jar, int32_t *codes, int n_codes);

static const char *const CODE_KEYS[8] = {
    "win_register_fps",
    "win_unregister_fps",
    "atm_register_stack",
    "atm_unregister_stack",
    "atm_get_focused",
    "cb_fps_reported",
    "cb_focus_changed",
    "cb_moved_to_front",
};

/* ---- tiny ELF64 parser for /system/lib64 libraries ---- */
typedef struct {
    uint8_t *data;
    size_t size;
    const Elf64_Phdr *phdrs;
    uint16_t phnum;
    const Elf64_Sym *dynsym;
    size_t dynsym_count;
    const char *dynstr;
    size_t dynstr_size;
} ElfView;

static int vaddr_to_off(const ElfView *e, uint64_t va, uint64_t need, size_t *out) {
    for (uint16_t i = 0; i < e->phnum; ++i) {
        const Elf64_Phdr *p = &e->phdrs[i];
        if (p->p_type == PT_LOAD && va >= p->p_vaddr && va < p->p_vaddr + p->p_filesz) {
            uint64_t rel = va - p->p_vaddr;
            if (need <= p->p_filesz - rel && p->p_offset <= e->size &&
                p->p_filesz <= e->size - p->p_offset) {
                *out = (size_t)(p->p_offset + rel);
                return 0;
            }
        }
    }
    return -1;
}

static int elf_open(const char *path, ElfView *e) {
    memset(e, 0, sizeof(*e));
    FILE *f = fopen(path, "rb");
    if (!f) return -1;
    if (fseek(f, 0, SEEK_END) != 0) { fclose(f); return -1; }
    long sz = ftell(f);
    if (sz < (long)sizeof(Elf64_Ehdr)) { fclose(f); return -1; }
    rewind(f);
    e->data = (uint8_t *)malloc((size_t)sz);
    if (!e->data) { fclose(f); return -1; }
    if (fread(e->data, 1, (size_t)sz, f) != (size_t)sz) {
        free(e->data); e->data = NULL; fclose(f); return -1;
    }
    fclose(f);
    e->size = (size_t)sz;

    const Elf64_Ehdr *eh = (const Elf64_Ehdr *)e->data;
    if (memcmp(eh->e_ident, ELFMAG, SELFMAG) != 0 ||
        eh->e_ident[EI_CLASS] != ELFCLASS64 ||
        eh->e_machine != EM_AARCH64 ||
        eh->e_ident[EI_DATA] != ELFDATA2LSB || eh->e_type != ET_DYN ||
        eh->e_phoff % 8 || eh->e_shoff % 8 ||
        eh->e_phoff > e->size || eh->e_shoff > e->size ||
        eh->e_phentsize != sizeof(Elf64_Phdr) ||
        (eh->e_shnum && eh->e_shentsize != sizeof(Elf64_Shdr)) ||
        eh->e_phoff + (uint64_t)eh->e_phnum * sizeof(Elf64_Phdr) > e->size ||
        eh->e_shoff + (uint64_t)eh->e_shnum * sizeof(Elf64_Shdr) > e->size) {
        free(e->data); e->data = NULL; return -1;
    }
    e->phdrs = (const Elf64_Phdr *)(e->data + eh->e_phoff);
    e->phnum = eh->e_phnum;

    const Elf64_Shdr *sh = (const Elf64_Shdr *)(e->data + eh->e_shoff);
    for (uint16_t i = 0; i < eh->e_shnum; ++i) {
        if (sh[i].sh_type == SHT_DYNSYM && sh[i].sh_link < eh->e_shnum &&
            sh[i].sh_offset <= e->size && sh[i].sh_size <= e->size - sh[i].sh_offset &&
            sh[i].sh_offset % 8 == 0 && sh[i].sh_size % sizeof(Elf64_Sym) == 0) {
            const Elf64_Shdr *st = &sh[sh[i].sh_link];
            if (st->sh_type == SHT_STRTAB && st->sh_offset < e->size && st->sh_size &&
                st->sh_size <= e->size - st->sh_offset &&
                !e->data[st->sh_offset + st->sh_size - 1] && sh[i].sh_entsize == sizeof(Elf64_Sym)) {
                e->dynsym = (const Elf64_Sym *)(e->data + sh[i].sh_offset);
                e->dynsym_count = (size_t)(sh[i].sh_size / sh[i].sh_entsize);
                e->dynstr = (const char *)(e->data + st->sh_offset);
                e->dynstr_size = (size_t)st->sh_size;
                break;
            }
        }
    }
    return 0;
}

static void elf_close(ElfView *e) {
    free(e->data);
    memset(e, 0, sizeof(*e));
}

static int elf_find_sym(const ElfView *e, const char *name, uint64_t *out_va) {
    if (!e->dynsym || !e->dynstr) return -1;
    for (size_t i = 0; i < e->dynsym_count; ++i) {
        const Elf64_Sym *s = &e->dynsym[i];
        if (s->st_shndx == SHN_UNDEF || s->st_name >= e->dynstr_size) continue;
        const char *sn = e->dynstr + s->st_name;
        if (strcmp(sn, name) == 0) {
            if (out_va) *out_va = s->st_value;
            return 0;
        }
    }
    return -1;
}

static int elf_count_substr(const ElfView *e, const char *sub) {
    if (!e->dynsym || !e->dynstr) return 0;
    int n = 0;
    for (size_t i = 0; i < e->dynsym_count; ++i) {
        const Elf64_Sym *s = &e->dynsym[i];
        if (s->st_shndx == SHN_UNDEF || s->st_name >= e->dynstr_size) continue;
        if (strstr(e->dynstr + s->st_name, sub)) ++n;
    }
    return n;
}

static const char *elf_first_substr(const ElfView *e, const char *sub) {
    if (!e->dynsym || !e->dynstr) return NULL;
    for (size_t i = 0; i < e->dynsym_count; ++i) {
        const Elf64_Sym *s = &e->dynsym[i];
        if (s->st_shndx == SHN_UNDEF || s->st_name >= e->dynstr_size) continue;
        const char *sn = e->dynstr + s->st_name;
        if (strstr(sn, sub)) return sn;
    }
    return NULL;
}

/* ---- AArch64 offset decoders (read-only over ELF bytes) ---- */
static int read_insns(const ElfView *e, const char *sym, uint32_t *out, int max_n) {
    uint64_t va = 0;
    size_t off = 0;
    if (elf_find_sym(e, sym, &va) != 0) return 0;
    if (vaddr_to_off(e, va, (uint64_t)max_n * 4, &off) != 0) {
        /* Try smaller tail if function sits near end of segment */
        while (max_n > 0 && vaddr_to_off(e, va, (uint64_t)max_n * 4, &off) != 0)
            max_n--;
        if (max_n <= 0) return 0;
    }
    memcpy(out, e->data + off, (size_t)max_n * 4);
    return max_n;
}

static void decode_libgui_offsets(const ElfView *gui) {
    uint32_t ins[240];
    int n;

    int tx_size = -1;
    n = read_insns(gui, "_ZN7android21SurfaceComposerClient11Transaction16createFromParcelEPKNS_6ParcelE", ins, 20);
    for (int i = 0; i < n; ++i) {
        if ((ins[i] & 0xFFE0001F) == 0x52800000) { /* movz w0, #imm16 */
            int v = (int)((ins[i] >> 5) & 0xFFFF);
            if (v >= 0x100 && v <= 0x800) { tx_size = v; break; }
        }
    }

    int cs_size = -1;
    n = read_insns(gui, "_ZN7android16TransactionState13getLayerStateERKNS_2spINS_14SurfaceControlEEE", ins, 64);
    for (int i = 0; i < n; ++i) {
        if ((ins[i] & 0xFFE0001F) == 0x52800002) { /* movz w2, #imm16 */
            int v = (int)((ins[i] >> 5) & 0xFFFF);
            if (v >= 0x200 && v <= 0x1000) { cs_size = v; break; }
        }
    }

    int ls_what = -1, ls_z = -1, tx_state_off = -1;
    n = read_insns(gui, "_ZN7android21SurfaceComposerClient11Transaction8setLayerERKNS_2spINS_14SurfaceControlEEEi", ins, 32);
    for (int i = 0; i < n; ++i) {
        if (tx_state_off < 0 && (ins[i] & 0xFFC003FF) == 0x91000000)
            tx_state_off = (int)((ins[i] >> 10) & 0xFFF);
        if (ls_what < 0 && (ins[i] & 0xFFC003FF) == 0xF9400008) /* ldr x8, [x0, #imm] */
            ls_what = (int)(((ins[i] >> 10) & 0xFFF) * 8);
        if (ls_z < 0 && (ins[i] & 0xFFC003FF) == 0xB9000015) /* str w21, [x0, #imm] */
            ls_z = (int)(((ins[i] >> 10) & 0xFFF) * 4);
    }

    int wih_minfo = -1;
    n = read_insns(gui, "_ZNK7android3gui16WindowInfoHandle13writeToParcelEPNS_6ParcelE", ins, 8);
    for (int i = 0; i < n; ++i) {
        if ((ins[i] & 0xFFC003FF) == 0x91000000) { /* add x0, x0, #imm */
            wih_minfo = (int)((ins[i] >> 10) & 0xFFF);
            break;
        }
    }

    int wi_region = -1;
    n = read_insns(gui, "_ZN7android3gui10WindowInfo18addTouchableRegionERKNS_4RectE", ins, 6);
    for (int i = 0; i < n; ++i) {
        if ((ins[i] & 0xFFC003FF) == 0x91000000) {
            wi_region = (int)((ins[i] >> 10) & 0xFFF);
            break;
        }
    }

    printf("sizeof_Transaction=%d (0x%x)\n", tx_size, tx_size > 0 ? tx_size : 0);
    printf("sizeof_ComposerState=%d (0x%x)\n", cs_size, cs_size > 0 ? cs_size : 0);
    printf("Transaction_mState_off=%d (0x%x)\n", tx_state_off, tx_state_off > 0 ? tx_state_off : 0);
    printf("layer_state_t_what_off=%d (0x%x)\n", ls_what, ls_what > 0 ? ls_what : 0);
    printf("layer_state_t_z_off=%d (0x%x)\n", ls_z, ls_z > 0 ? ls_z : 0);
    printf("WindowInfoHandle_mInfo_off=%d (0x%x)\n", wih_minfo, wih_minfo > 0 ? wih_minfo : 0);
    printf("WindowInfo_touchableRegion_off=%d (0x%x)\n", wi_region, wi_region > 0 ? wi_region : 0);

    /* WindowInfo::writeToParcel: record byte/int32 loads in 0x118..0x14c from
     * any base register (flags vendorExtra288 bool@0x120 vs standard AOSP). */
    printf("WindowInfo_writeToParcel_0x118_0x14c=");
    n = read_insns(gui, "_ZNK7android3gui10WindowInfo13writeToParcelEPNS_6ParcelE", ins, 220);
    int first = 1;
    for (int i = 0; i < n; ++i) {
        uint32_t w = ins[i];
        uint32_t op = w >> 22;
        if (op == 0xE5) { /* ldrb wRt, [xRn, #imm12] */
            int off = (int)((w >> 10) & 0xFFF);
            if (off >= 0x118 && off <= 0x14C) {
                printf("%sb:0x%x", first ? "" : ",", off);
                first = 0;
            }
        } else if (op == 0x2E5) { /* ldr wRt, [xRn, #imm12*4] */
            int off = (int)(((w >> 10) & 0xFFF) * 4);
            if (off >= 0x118 && off <= 0x14C) {
                printf("%si:0x%x", first ? "" : ",", off);
                first = 0;
            }
        }
    }
    if (first) printf("none");
    printf("\n");
}

static void print_prop(const char *key) {
    char val[PROP_VALUE_MAX] = {0};
    __system_property_get(key, val);
    printf("%s=%s\n", key, val[0] ? val : "(empty)");
}

static void run_cmd_oneline(const char *label, const char *cmd) {
    printf("%s:\n", label);
    FILE *p = popen(cmd, "r");
    if (!p) { printf("  (popen failed)\n"); return; }
    char line[512];
    int count = 0;
    while (fgets(line, sizeof(line), p) && count < 6) {
        printf("  %s", line);
        ++count;
    }
    pclose(p);
}

#include "compat_report.h"

int main(int argc, char **argv) {
#ifdef FPS_ANDROID17_KEYS
    if (argc == 2 && !strcmp(argv[1], "--android17-symbols"))
        return library_symbols("/system/lib64/libgui.so", android17_keys, COUNT(android17_keys));
#endif
#ifdef FPS_LEGACY_KEYS
    if (argc == 2 && !strcmp(argv[1], "--legacy-symbols"))
        return library_symbols("/system/lib64/libgui.so", legacy_keys, COUNT(legacy_keys));
#endif
    const char *usage = "usage: %s [--json|--binder-symbols|--qpr2-symbols|--transaction-symbols|--buffer-symbols|--android13-symbols|--active]\n";
    if (argc == 2 && !strcmp(argv[1], "--binder-symbols"))
        return library_symbols("/system/lib64/libbinder_ndk.so", binder_keys, COUNT(binder_keys));
    if (argc == 2 && !strcmp(argv[1], "--qpr2-symbols"))
        return transaction_symbols("/system/lib64/libgui.so", false);
    if (argc == 2 && !strcmp(argv[1], "--transaction-symbols"))
        return transaction_symbols("/system/lib64/libgui.so", true);
    if (argc == 2 && !strcmp(argv[1], "--buffer-symbols"))
        return library_symbols("/system/lib64/libgui.so", buffer_keys, COUNT(buffer_keys));
    if (argc == 2 && !strcmp(argv[1], "--android13-symbols"))
        return library_symbols("/system/lib64/libgui.so", android13_keys, COUNT(android13_keys));
    if (argc == 2 && !strcmp(argv[1], "--json"))
        return json_report("/system/lib64", "/system/framework/framework.jar");
    int active = argc == 2 && !strcmp(argv[1], "--active");
    if (argc == 2 && (strcmp(argv[1], "-h") == 0 || strcmp(argv[1], "--help") == 0)) {
        printf(usage, argv[0]);
        printf("--binder-symbols checks five runtime lookups without loading libbinder_ndk.\n");
        printf("--qpr2-symbols checks the QPR2 transaction lookups without loading libgui.\n");
        printf("--transaction-symbols also checks the SDK 36.0 const getId export.\n");
        printf("--buffer-symbols compares the Android 14 and 15 setBuffer exports.\n");
        printf("--android13-symbols checks SDK 33 surface, buffer and transaction exports.\n");
#ifdef FPS_ANDROID17_KEYS
        printf("--android17-symbols checks Android 17 draw and transaction exports.\n");
#endif
#ifdef FPS_LEGACY_KEYS
        printf("--legacy-symbols checks Android 11, 12 and 12L transaction exports.\n");
#endif
        printf("Read-only compatibility probe for fps-overlay. Prints device props,\n");
        printf("resolved binder transaction codes, libgui/WindowInfo struct offsets,\n");
        printf("and hints. --json audits artifact imports. --active adds wm and dumpsys.\n");
        return 0;
    }
    if (argc != 1 && !active) {
        fprintf(stderr, usage, argv[0]);
        return 2;
    }
    printf("=== FPS-OVERLAY COMPAT REPORT BEGIN ===\n");
    printf("probe_version=2\n");
    printf("uid=%u gid=%u\n", (unsigned)getuid(), (unsigned)getgid());
    print_prop("ro.build.fingerprint");
    print_prop("ro.build.version.release");
    print_prop("ro.build.version.sdk");
    print_prop("ro.build.display.id");
    print_prop("ro.product.manufacturer");
    print_prop("ro.product.model");
    print_prop("ro.product.device");
    print_prop("ro.soc.model");
    print_prop("ro.product.cpu.abilist");

    if (active) run_cmd_oneline("wm_size", "wm size 2>&1");
    if (active) run_cmd_oneline("wm_density", "wm density 2>&1");

    printf("\n[binder_codes]\n");
    int32_t codes[8];
    int rrc = fps_resolve_codes("/system/framework/framework.jar", codes, 8);
    printf("resolver_rc=%d\n", rrc);
    for (int i = 0; i < 8; ++i) {
        printf("%s=%d\n", CODE_KEYS[i], (int)codes[i]);
    }

    printf("\n[libgui_offsets]\n");
    ElfView gui;
    if (elf_open("/system/lib64/libgui.so", &gui) == 0) {
        decode_libgui_offsets(&gui);
        printf("sym_oplus_layer_state_t=%d\n", elf_count_substr(&gui, "oplus_layer_state_t"));
        printf("sym_Oplus=%d\n", elf_count_substr(&gui, "Oplus"));
        printf("sym_oplus=%d\n", elf_count_substr(&gui, "oplus"));
        printf("sym_Tran=%d\n", elf_count_substr(&gui, "Tran"));
        printf("sym_VFX=%d\n", elf_count_substr(&gui, "VFX"));
        printf("sym_Miui=%d\n", elf_count_substr(&gui, "Miui"));
        printf("sym_Sec=%d\n", elf_count_substr(&gui, "Sec"));
        printf("sym_Vivo=%d\n", elf_count_substr(&gui, "Vivo"));
        printf("sym_Hw=%d\n", elf_count_substr(&gui, "Hwui"));
        printf("sym_OnePlus=%d\n", elf_count_substr(&gui, "OnePlus"));

        const char *sb = elf_first_substr(&gui, "Transaction9setBufferERKNS_2spINS_14SurfaceControlEEE");
        printf("setBuffer_sym=%s\n", sb ? sb : "MISSING");
        elf_close(&gui);
    } else {
        printf("libgui_open=FAILED\n");
    }

    printf("\n[other_libs]\n");
    ElfView cxx;
    if (elf_open("/system/lib64/libc++.so", &cxx) == 0) {
        printf("libcxx_std__1=%d libcxx__ndk1=%d\n",
               elf_count_substr(&cxx, "_ZNSt3__1"),
               elf_count_substr(&cxx, "__ndk1"));
        elf_close(&cxx);
    } else {
        printf("libcxx_open=FAILED\n");
    }
    ElfView inp;
    if (elf_open("/system/lib64/libinput.so", &inp) == 0) {
        const char *pm = elf_first_substr(&inp, "InputPublisher18publishMotionEvent");
        printf("publishMotionEvent=%s\n", pm ? pm : "MISSING");
        elf_close(&inp);
    } else {
        printf("libinput_open=FAILED\n");
    }
    ElfView ui;
    if (elf_open("/system/lib64/libui.so", &ui) == 0) {
        printf("Region_C1Ev=%s Region_orSelf=%s GraphicBuffer_lock=%s\n",
               elf_find_sym(&ui, "_ZN7android6RegionC1Ev", NULL) == 0 ? "OK" : "MISSING",
               elf_find_sym(&ui, "_ZN7android6Region6orSelfERKNS_4RectE", NULL) == 0 ? "OK" : "MISSING",
               elf_first_substr(&ui, "GraphicBuffer4lockEjPPv") ? "OK" : "MISSING");
        elf_close(&ui);
    } else {
        printf("libui_open=FAILED\n");
    }
    ElfView bndk;
    if (elf_open("/system/lib64/libbinder_ndk.so", &bndk) == 0) {
        Match found[COUNT(binder_keys)] = {0};
        const char *error = scan_exports(&bndk, found, 1, binder_keys, COUNT(binder_keys));
        for (size_t i = 0; i < COUNT(binder_keys); ++i) {
            printf("%s%s=%s", i ? " " : "", binder_keys[i].name,
                   error ? "UNKNOWN" : found[i].providers ? "OK" : "MISSING");
        }
        putchar('\n');
        elf_close(&bndk);
    } else {
        printf("libbinder_ndk_open=FAILED\n");
    }

    if (active) printf("\n[dumpsys_focus]\n");
    if (active) run_cmd_oneline("activity", "dumpsys activity activities 2>/dev/null | grep -E 'topDisplayFocusedRootTask|topResumedActivity' | head -n 4");

    printf("=== FPS-OVERLAY COMPAT REPORT END ===\n");
    return 0;
}
