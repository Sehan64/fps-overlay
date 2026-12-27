# Android 11–17 modules in the release package

The ARM64 release contains 13 modules. Only three can draw on a phone, and
all three target Android 16. All ten [test kits](qualification.md#build-the-candidate-and-kits)
passed [offline verification](evidence/portability.md#m6j-offline-candidate-and-portable-kits-2026-12-27)
on December 27, 2026 (M6j). The [device tests](m6k-runtime.md) cover the same
v2 executable on two SDK 36.0 phones.

Read **256 (114/7)** as module 256, with 114 imports, seven of which the
cached SDK 36 libraries and API stubs could not resolve. A zero here still
leaves the target phone's exports and permissions to check. All modules
passed the ELF layout checks for 4 and 16 KiB pages. **Loading on a 16 KiB
device remains untested.**

| Android | SDK key | Graphics | Listener | Measurement path | What the kit can exercise | Touch | Live v2 result |
|---|---|---|---|---|---|---|---|
| 11 | 30 | 256 (114/7) | — | Opt-in layer estimate; task FPS unavailable | Terminal with `--layer-fps` | Disabled | Untested |
| 12 | 31 | 512 (119/6) | 2048 (20/0) | SurfaceFlinger listener disabled | Passive only | Disabled | Unsupported |
| 12L | 32 | 1024 (120/7) | 4096 (20/0) | SurfaceFlinger listener disabled | Passive only | Disabled | Unsupported |
| 13 | 33 | 32 (110/4) | — | WindowManager task FPS | Terminal | Disabled | Untested; callback removal pending |
| 14 | 34 | 16 (91/1) | — | WindowManager task FPS | Terminal | Disabled | Untested |
| 15 | 35 | 8 (91/0) | — | WindowManager task FPS | Terminal | Disabled | Untested |
| 16 | 36.0 | 1 full (189/0), 2 draw (70/0) | — | WindowManager task FPS | Full, draw-only or terminal | Full mode only | [Infinix X6873 and OPPO CPH2819](m6k-runtime.md), 4 KiB |
| 16 QPR2 | 36.1 | 4 (87/0) | — | WindowManager task FPS | Experimental draw-only or terminal | Disabled | Untested |
| 17 | 37.0 | 64 (89/2) | — | WindowManager task FPS | Terminal | Disabled | Untested |
| 17 QPR2 | 37.2 | 128 (90/4) | — | WindowManager task FPS | Terminal | Disabled | Untested |

The launcher can try graphics IDs 1 and 2 on matching Infinix and OPPO
profiles, or on other 36.0 builds with `--experimental`. ID 4 requires
`--experimental` and 36.1. A candidate still has to pass attestation and
its trial. No option enables the other ten modules. SDK 31/32 supervised
worker tests use local fixtures only. Live selection still needs on-target
export checks, supervised service and callback integration, and confirmation
of cleanup. Unknown SDK minors have no kit and inherit no neighboring adapter.

## Reproduction and rollback

| File under `target/` | SHA-256 |
|---|---|
| `m6/candidate/fps-overlay` (1,892,376 bytes) | `9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324` |
| `m6/candidate/inventory.json` | `9e3f20310ddb9c0536b5fb0ccef4187ee71f0ea4dd5c825f8a3ff7f532a3a4cf` |
| `m6/aarch64-linux-android/release/fps-overlay` (v1 rollback) | `726a17639f889441214ed1f78ec4346b2a6b73535b9668b499d8bddc54f7428a` |
| `m5g-qualified/aarch64-linux-android/release/fps-overlay` (historical release) | `155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0` |

The v2 footer covers the launcher, aligned payloads, zero padding, index and
footer fields with SHA-256. Per-entry hashes cover the unpadded modules.
Keep a trusted hash separately; the digest alone does not establish origin.
The inventory is for offline inspection. Runtime needs only the executable.

Use the [release installer](m6l-release.md#roll-back) to restore the complete
v1 executable. The local rollback test restored the matching v1 bytes and
passive output. It did not install anything on another device. The older
M5g build tested on [Infinix](evidence/m5-infinix.md#m5g-release-2026-12-23)
and [OPPO](evidence/m5-oppo.md#m5h-oppo-cph2819-2026-12-23) rejects v2 packages.
