# What runs on each Android version

A working FPS number in the terminal tells you the measurement path works.
Drawing needs a compatible SurfaceFlinger client. Dragging also needs an input
channel and a window that Android's dispatcher recognizes. The launcher checks
these capabilities separately.

## Runtime selection

| Android | What the launcher can try | What still needs a device |
|---|---|---|
| 11 (30) | Terminal [layer estimate](fps.md#android-11-layer-estimate) with `--layer-fps`. No task FPS. | Check layer identity and timing against known presentations. |
| 12 and 12L (31, 32) | Passive inspection. The [native listeners](fps.md#android-12-and-12l) run only in tests. | Verify service access, callback delivery and removal on each release before enabling live use. |
| 13 (33) | WindowManager task FPS in the terminal. | [Verify callback removal](fps.md#android-13-callback-removal) while the task is producing frames. |
| 14 and 15 (34, 35) | WindowManager task FPS in the terminal. | Verify live focus and FPS. The [14](graphics.md#android-14) and [15](graphics.md#android-15) draw adapters have separate test programs. |
| 16 (36.0) | Full overlay, draw-only, then terminal on the two recognized builds. Other explicit 36.0 builds need `--experimental` to try graphics. | Repeat the [phone tests](../m6k-runtime.md) for a different executable or firmware. |
| 16 QPR2 (36.1) | Terminal, or `--experimental` for draw-only. | Verify pixels, movement and final buffer release. Touch is disabled. |
| 17 (37.0, 37.2) | WindowManager task FPS in the terminal. | Check live samples. The [two graphics experiments](graphics.md#android-17) use different transaction formats. |

Only **Infinix X6873 and OPPO CPH2819 on the recorded 36.0 builds** passed
the full [release checks](../m6k-runtime.md). Both use 4 KiB pages. The
[ELF checks](../m6j-matrix.md) cover 16 KiB alignment; loading on a 16 KiB
phone is still untested. The [newer development build](../evidence/release.md#m6m-runtime-io-reliability-2026-12-28)
has a narrower Infinix test record.

[Measurement selection](../../src/registry.rs) accepts a missing minor
version through SDK 36. For graphics, a blank `sdk_full` on 36 is accepted
only for a recognized fingerprint. SDK 37 requires an explicit `37.0` or
`37.2`. An unknown minor version never inherits an adjacent adapter.

## Reading a compatibility report

Run `/data/local/tmp/fps-overlay --compat` from an Android shell. The
[report](../../src/backend.rs) reads the package and platform libraries
without starting Binder or loading a graphics backend.

- **`package: invalid footer`** means the file failed package inspection.
  A raw Cargo launcher has no embedded graphics modules. Check the executable
  against the [release checksums](../m6l-release.md#install-or-update).
- **`inventory=13 eligibleMask=7`** means the v2 file contains 13 modules.
  Only IDs 1, 2 and 4 can enter graphics selection. The firmware narrows
  that list further. `--experimental` cannot enable the other ten.
- **`qualified=true`** means the firmware matches a known profile. The
  [library checks](../../src/attest.c) still need the expected ABI, page size,
  exports and build IDs. The report includes candidates for experimental
  runs too. An entry in this list does not mean a trial ran.

During a real start a [separate process](../../src/backend/probe.rs) tries
an off-screen 8 × 8 surface before the main process starts its Binder pool.
If a trial fails, trying another backend requires confirmed cleanup. The
parent rechecks device and library identity before loading the selected
module. The [native runtime check](../../src/native.c) rejects mappings of
ART or `libandroid_runtime`. No Java process is needed.

## ARM64 reference check

The launcher targets API 30 so it can start before it chooses a provider.
For example, a direct import of `AParcel_getDataSize` would prevent startup
on Android 11 even if the user only wanted `--help`. The [import audit](../../tests/m6b_imports.py)
checks public startup symbols separately from [Binder lookups](fps.md#binder-calls).
Graphics libraries have their own imports and are checked separately.

The earlier [Android 13–15 comparison](../../tests/m5j_reference.py) is
specific to the [M5i review package](../evidence/portability.md#m5i-review-fixes-2026-12-25).
All 122 launcher imports matched a provider in the ARM64 ABI records and a
versioned symbol in the corresponding NDK r30 stubs. The test also checked
three required Binder helper signatures and, on 34–35, the optional pool
query. Its [package check](../../tests/m5j_device.py) rejects other binaries.

| Android | ABI records | Reproduce with the M5i artifacts |
|---|---|---|
| 13 | [NDK 33](https://android.googlesource.com/platform/prebuilts/abi-dumps/ndk/+/a220bdd3cd21d3e2aae6b4a2a99bd3d242fd043c/33/64/arm64/source-based/) | `python3 -B tests/m5j_reference.py --sdk 33` |
| 14 | [NDK 34](https://android.googlesource.com/platform/prebuilts/abi-dumps/ndk/+/27a2e03e2438ab8d3986e1cc9b09a79c742d6fd2/34/64/arm64/source-based/) | `python3 -B tests/m5j_reference.py --sdk 34` |
| 15 | [Platform 35](https://android.googlesource.com/platform/prebuilts/abi-dumps/platform/+/ceb7c01d866a88b18feb36aaa599f241ab09dfa2/35/64/arm64/source-based/) | `python3 -B tests/m5j_reference.py --sdk 35` |

These records cannot tell us which private `libgui` symbols a phone exports,
which Binder codes its framework uses, or what its shell user can access.

## Source revisions

The [source comparison](../../tests/m6a_sources.py) uses one exact pair of
Android Open Source Project (AOSP) commits per row. `base` contains the
framework services and `native` contains the native clients and compositor.
The links identify the commits even when a branch moves.

| Android | API key | Tag or branch | base | native | Files |
|---|---|---|---|---|---:|
| 11 | 30 | `android-11.0.0_r1` | [34a1b9c951c3](https://android.googlesource.com/platform/frameworks/base/+/34a1b9c951c38537ab96b69bc308f6e0884823f5/) | [b8293fd0e0fd](https://android.googlesource.com/platform/frameworks/native/+/b8293fd0e0fdf278b0adc7315bf04fafd48b9ca7/) | 38 |
| 12 | 31 | `android-12.0.0_r1` | [cebf5c06997b](https://android.googlesource.com/platform/frameworks/base/+/cebf5c06997b64f4e47a1611edb5f97044509d76/) | [3e846409f064](https://android.googlesource.com/platform/frameworks/native/+/3e846409f064570d19769748a3050882c29fa999/) | 40 |
| 12L | 32 | `android-12.1.0_r1` | [cf4b54771d17](https://android.googlesource.com/platform/frameworks/base/+/cf4b54771d1781281377ef64bb6f609842f376ba/) | [89c808424fbc](https://android.googlesource.com/platform/frameworks/native/+/89c808424fbce9e40c0d4e0d1920b3c64a191b7f/) | 40 |
| 13 | 33 | `android13-release` | [d27f99604564](https://android.googlesource.com/platform/frameworks/base/+/d27f9960456403533af0a0d5d9f14cf71c9c8cf6/) | [2fe7eddf185e](https://android.googlesource.com/platform/frameworks/native/+/2fe7eddf185ecb63223eeadc58804f9bf6cbd426/) | 39 |
| 14 | 34 | `android14-release` | [6e47c7075b91](https://android.googlesource.com/platform/frameworks/base/+/6e47c7075b91983ae501114425ea25e6df7690c8/) | [dac2b8cba53e](https://android.googlesource.com/platform/frameworks/native/+/dac2b8cba53eee8eaafeef667130d82d9e9471fc/) | 39 |
| 15 | 35 | `android15-release` | [cc8bb19595c6](https://android.googlesource.com/platform/frameworks/base/+/cc8bb19595c661f5cf42f330457000e643c67d1b/) | [9224694e64b2](https://android.googlesource.com/platform/frameworks/native/+/9224694e64b2464dcdc03fe42740d06c08b27a88/) | 40 |
| 16 | 36.0 | `android-16.0.0_r1` | [99b01a65cc4c](https://android.googlesource.com/platform/frameworks/base/+/99b01a65cc4c104933788b3143285ab6bae65827/) | [2827a4a16b03](https://android.googlesource.com/platform/frameworks/native/+/2827a4a16b0340ecd07c2d5a6c89991799b362bb/) | 42 |
| 16 QPR2 | 36.1 | `android-16.0.0_r4` | [45034f0663f9](https://android.googlesource.com/platform/frameworks/base/+/45034f0663f960d9ee5fb0a101a4732b71f6e2f4/) | [fcbde2bcff56](https://android.googlesource.com/platform/frameworks/native/+/fcbde2bcff56ca1d7bec9cabf8bdca5e288bf103/) | 42 |
| 17 | 37.0 | `android-17.0.0_r1` | [94b4c163b7df](https://android.googlesource.com/platform/frameworks/base/+/94b4c163b7dfe5ce3607f7bb8456f9573f7de57d/) | [ae266dcb706d](https://android.googlesource.com/platform/frameworks/native/+/ae266dcb706d083868578cfedce381ef44488a07/) | 42 |
| 17 QPR2 | 37.2 | `android-17.0.0_r2` | [008444ab4b0b](https://android.googlesource.com/platform/frameworks/base/+/008444ab4b0b846a884dcbe6de97d8d5cd4e7451/) | [593e3052380a](https://android.googlesource.com/platform/frameworks/native/+/593e3052380a5890d9c5fcefcda1e7275f6a2c01/) | 43 |

## Reproduce the comparison

From the repository root, run `python3 -B -S tests/m6a_sources.py`.
Add `--fetch` once if the cache is missing. The [fetcher](../../scripts/aosp_source.py)
checks the [405 file hashes](../../tests/fixtures/m6a.sha256) before use and
refuses a conflicting file. The offline run needs only Python 3.

The [recorded output](../evidence/portability.md#m6a-source-contracts-2026-12-27) compares
selected declarations and calls. For instance, `buffer=7&` means `setBuffer`
has seven parameters and takes its release callback by const reference.
To see why Android 17 needs two transaction readers, compare the actual
factory declarations in the cache:

```sh
rg -n 'createFromParcel' cache/m6a/37.*/native/libs/gui/include/gui/SurfaceComposerClient.h
```

[All guides](README.md) · [How to test a device](../qualification.md#test-an-android-16-build)
