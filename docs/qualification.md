# Testing Android builds

Start with a passive report on unfamiliar firmware. A library can export
the right symbols and still fail when the overlay starts. Record the
executable hash, device build, command, output and exit status, including
failures. See [current support](research/compatibility.md) and the [test record](testing.md).

| Task | Procedure |
|---|---|
| Check a new phone | [Passive compatibility report](#collect-a-compatibility-report) |
| Run a packaged build | [Portable smoke test](#build-the-candidate-and-kits) or [full Android 16 checks](m6k-runtime.md) |
| Test a local change | [Launcher](#check-the-launcher-offline), [touch](#replay-touch-input), [output and state](#test-an-android-16-build), [loader](#test-the-loader) |
| Verify a measurement | [Layer FPS](#measure-one-layer-on-android-11), [listeners](#test-the-android-12-listeners), [callback removal](#check-callback-removal) |
| Try experimental graphics | [11–12L and 17](#try-isolated-graphics), [13–15](#test-android-13-through-15), [16 QPR2](#qpr2) |

**Build host.** Run commands from the repository root unless using an extracted
kit. The native tests use ARM64 Termux on Android 16 (36.0), the [development
builds](../README.md#development-builds), NDK r30, `aidl`, `clang++`, `llvm-readelf`, Python 3
with assertions enabled and the verified `build/full-lib/` cache. Image tests
need Pillow with PNG support. If needed, set `FPS_NDK_TOOLCHAIN` to the NDK
LLVM directory containing `bin/` and `sysroot/`.

**Device.** Replace `SERIAL` with the exact entry from `adb devices -l`
(including the port for Wi-Fi). Qualification uses ARM64, shell UID 2000,
enforcing SELinux and 4 or 16 KiB pages. Record emulator and physical results
separately. Stop any overlay before active tests. For drawing, start with
one awake, unlocked display, user 0, rotation 0 and at least 384 × 640 logical
pixels. Run one test at a time and keep the console log and reported folders.

## Collect a compatibility report

The standalone probe runs on ARM64 API 24+ without root. Build it after
`./scripts/build.sh`. By default it checks imports of the packaged launcher.
To check one backend instead, pass its ELF as the first argument to the build
script, e.g. `target/m6/backends/libfps_full_v4.so`. Rebuild the probe
whenever the file changes: it embeds that file's SHA-256.

```sh
./scripts/build_compat_probe.sh
python3 -B -S tests/compat_probe.py
mkdir -p cache
adb -s SERIAL push target/probes/fps-overlay-compat /data/local/tmp/fps-overlay-compat
adb -s SERIAL shell chmod 755 /data/local/tmp/fps-overlay-compat
adb -s SERIAL shell /data/local/tmp/fps-overlay-compat --json > cache/compat.json
adb -s SERIAL shell /data/local/tmp/fps-overlay-compat --binder-symbols > cache/binder.json
adb -s SERIAL shell rm -f /data/local/tmp/fps-overlay-compat
```

The probe reads properties, framework codes, build IDs and symbol versions
without loading the inspected libraries. Check `resolver_rc` and each library's
status first. `found` and `multiple` identify possible providers, not service
permissions or loading order. `absent` and `version_mismatch` cover only the
scanned set; weak imports can be optional. `unknown` means the scan was
incomplete. `--binder-symbols` checks five runtime lookups separately. Only
`--active` adds `wm` and `dumpsys` queries that may include the foreground app.

The separate **live** baseline requires `/data/local/tmp/fps-overlay --stats`
to be running already. `adb -s SERIAL shell sh -s < scripts/compat_baseline.sh`
restarts that process, appends to its log, samples it for ten minutes and
leaves it running.

## Build the candidate and kits

Use the [SDK matrix](m6j-matrix.md) to pick the exact key, including the minor
version on Android 16 and 17. The rebuild replaces outputs under `target/m6/`.
Save any executable, inventory and kit receipts you still need. If headers
are missing, first run the [11–12L](#android-11-through-12l), [13 and
14](#run-individual-checks) and [17](#android-17) build scripts with `--fetch`.

```sh
python3 -B -S scripts/m6j_modules.py --rebuild
python3 -B -S scripts/m6j_package.py
python3 -B -S scripts/m6j_package.py --check
python3 -B -S scripts/m6j_kit.py prepare --sdk 36.0
```

The first command builds the three-module v1 package and the remaining ten
modules. Packaging creates `target/m6/candidate/fps-overlay` (v2) and
`inventory.json`. Only the executable goes on the device. `--check` compares
both files byte for byte and verifies the matching v1 rollback. To prepare
all ten kits use `--sdk all`.

Keep `target/m6/kits/36.0.json` and the matching `scripts/m6j_run.py` on the
build host. The receipt covers the complete runner, including comments.
Review kits made before the license headers were added from their original
checkout. For a new run, prepare a fresh kit and keep its receipt.

Send `target/m6/kits/fps-sdk36.0.zip` to the tester. Verify its
SHA-256 against the build host's `.zip.sha256` before extracting into an empty
directory. From that directory:

```sh
python3 -B -S run.py check
python3 -B -S run.py run --serial SERIAL --kind physical
```

`check` works offline. `run` stages and verifies the executable, captures
`--compat` and removes the temporary files. Use `--kind emulator` for an
ARM64 image. Add `--live` to sample a moving app for four seconds. On SDK 30
this selects the [layer estimate](#measure-one-layer-on-android-11). SDKs 31
and 32 support passive checks only. `--experimental` requires `--live` and
36.0 or 36.1.

Copy the printed evidence directory back as `RUN_DIR`. From the original
checkout, use the same SDK, serial and device kind:

```sh
python3 -B -S scripts/m6j_kit.py review RUN_DIR --sdk 36.0 --serial SERIAL \
  --kind physical --prepared target/m6/kits/36.0.json
```

The reviewer checks the receipt and replays recorded responses offline.
Exit `0` means the requested smoke test passed; `1` failed, `3` no positive
live sample, `4` incomplete, `5` invalid evidence, `130` interrupted. Even
a passing live run can be terminal-only. Check the recorded presentation
mode before reporting graphics support.

## Test an Android 16 build

For M6k, use the original kit or prepare one directly from the
[verified release](../README.md#verify-the-release). This keeps its
receipt separate from development kits:

```sh
python3 -B -S scripts/release.py --check
python3 -B -S scripts/m6j_kit.py prepare --sdk 36.0 --candidate target/releases/fps-overlay-0.1.0-m6k-arm64 --output target/m6k-kits
```

Run the [kit and review](#build-the-candidate-and-kits) with `--live` on
the device run and `--prepared target/m6k-kits/36.0.json` on review. Then
follow the [two-phone procedure](m6k-runtime.md#reproducing-the-checks).
The control uses the [callback probe](#check-callback-removal).

For development builds, check broken output streams locally, then test
cleanup, restart and position files on the unlocked reference Infinix:

```sh
package=target/m6/aarch64-linux-android/release/fps-overlay
terminal=target/m6/terminal/aarch64-linux-android/release/fps-overlay
python3 -B -S tests/m6m_output.py "$package" "$terminal"
python3 -B -S tests/m6m_device.py --serial SERIAL "$package" "$terminal"
```

Substitute the actual paths for an isolated v2 build. The recorded M6m run
used a [separate v2 executable](../PLAN.md#m6n--qualify-the-io-fixes); it did
not repeat the two-phone release tests. The new reader accepts regular
position files up to 256 bytes. Oversized files can be replaced on save;
directories, FIFOs and final symlinks are rejected. A failed stdout write
triggers cleanup and exit 1. A reader that keeps its pipe open without
draining it can still block a write.

### Manual diagnostics

Use `--synthetic` for a repeating sequence of values or
`--stress-frames 60 --stress-runs 20` to create and destroy 20 layers in
sequence. Both tests need graphics. With multiple
runs and a zero hold, the next run starts immediately. `--stress-runs` accepts
1–1000. `--mode circle` and `--mode pill` select the layout, `--pill` aliases
`--stats` and `--text STR` sets the initial text. The longest `--hold-secs` is
315360000 seconds.

Set these environment variables in the **device shell** for one run:

| Variable | What to check |
|---|---|
| `FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1` | Force draw-only selection and verify touch passes through. This takes priority over the input discovery setting. |
| `FPS_OVERLAY_FORCE_WI_TIER=elf` or `parcel` | Try only one method of finding the input layout. Other values exit with status 2. |
| `FPS_OVERLAY_FORCE_SEED_FAIL=1` | Check that `dumpsys` can supply focus when the Binder query fails. |
| `FPS_OVERLAY_FORCE_NO_STACK=1` | Exercise the 500 ms focus poll when the stack listener is unavailable. |

## Check the launcher offline

Build the default v1 and terminal executables first. Install `strace` in
Termux. Add `--fetch` to the first command once if the [pinned source
files](../tests/fixtures/m6a.sha256) are missing from `cache/m6a/`.

```sh
python3 -B -S tests/m6a_sources.py
python3 -B -S tests/m6b_imports.py
python3 -B -S tests/m6b_passive.py target/m6/aarch64-linux-android/release/fps-overlay \
  target/m6/terminal/aarch64-linux-android/release/fps-overlay
target/m6/compat --binder-symbols
python3 -B -S tests/m6c_resolver.py
python3 -B -S tests/m6i_registry.py
python3 -B -S tests/m6i_attest.py
python3 -B -S tests/m6i_status.py
```

These check API 30 imports, Binder lookups, focus without a working FPS
provider, module selection and status reporting. The packaged launcher's
`--compat` should start neither Binder nor graphics. The terminal executable
rejects that flag with exit 2.

## Replay touch input

Use the source files above and the draw libraries for [11–12L and
17](#try-isolated-graphics), [13–15](#run-individual-checks) and 16. The
matrix looks for the separate `target/m5p/`, `target/m5l/` and `target/m5k/`
outputs for SDKs 33–35. Add `--fetch` to the channel and window tests for
missing sources.

```sh
python3 -B -S tests/m6h_channel.py
python3 -B -S tests/m6h_window.py
python3 -B -S tests/m6h_matrix.py
cargo test --offline
```

These exercise local Binder and Parcel objects, packet layouts and draw-only
imports. A new device still needs [real input captures](research/input.md#replay-and-device-checks).

## Check callback removal

A successful unregister reply does not tell you when callbacks stop. The
[native diagnostic](../probes/fps_callbacks.c) logs each registration,
sample (including zero) and callback destruction. The first command builds
`target/m5n/fps-callbacks` and replays traces. On Android 13 use SDK 33;
for an Android 16 control use `--sdk 36`.

```sh
python3 -B tests/m5n_device.py offline
python3 -B tests/m5n_device.py control --sdk 33 --serial SERIAL
python3 -B tests/m5n_device.py switches --sdk 33 --serial SERIAL
python3 -B tests/m5n_device.py recovery --sdk 33 --serial SERIAL
```

For `control` keep the same app rendering through both registrations. Start
`switches` on Home for two trips to Settings and back. `recovery` kills its
own probe and starts another on the same task. It cannot observe the old
registration after process death.

Read the [trace analysis](../tests/m5n_trace.py) in `cache/m5n-*/`:

- `clean` (0) requires fresh positive samples, no delivery past the 1.5 s
  drain window and destruction of all observed callbacks.
- `persistent` (1) means retired and new streams overlapped on the same
  task. A runner error alone is not evidence of overlap.
- `inconclusive` (3) covers sparse samples, isolated late deliveries or
  objects still held after 25 seconds.

## Measure one layer on Android 11

Run `python3 -B -S tests/m6e_sources.py` locally (add `--fetch` once if
needed). On SDK 30, use a visible app with a single identifiable layer:

```sh
adb -s SERIAL shell /data/local/tmp/fps-overlay --terminal --layer-fps --decimal --hold-secs 20
```

Look for positive `source=sf_latency metric=layer_fps` samples for the
expected layer. This [estimate](research/fps.md#android-11-layer-estimate)
needs two observed pending-to-complete transitions. Ambiguous layers or
missing transitions can produce a clean exit without a reading. Compare
with independent presentation evidence before reporting accuracy.

## Test the Android 12 listeners

Use an ARM64 host with platform GUI and Binder exports. Add `--fetch` to the
first command once for missing inputs.

```sh
python3 -B -S tests/m6d_sources.py
python3 -B -S scripts/build_listener.py --fixture
python3 -B -S tests/m6d_listener.py
```

The test inspects both SDK 31 and 32 libraries under `target/m6/listener/`
but loads only the fixture. It simulates switches, late delivery, denial,
removal retries and service death. Live service access and callback removal
on both releases remain unverified.

## Try isolated graphics

First build for [Android 11 through 12L](#android-11-through-12l) or
[Android 17](#android-17). Then use the `runner` and `sdk` variables from
that section for these device tests. They run outside the launcher. Stop
at the first failure. Android 13–15 have [a separate procedure](#test-android-13-through-15).

```sh
python3 -B "$runner" inspect --sdk "$sdk" --serial SERIAL
python3 -B "$runner" run --sdk "$sdk" --serial SERIAL --trial factory
python3 -B "$runner" run --sdk "$sdk" --serial SERIAL --trial move
python3 -B "$runner" run --sdk "$sdk" --serial SERIAL --trial stress
python3 -B "$runner" run --sdk "$sdk" --serial SERIAL --trial rotation
```

`inspect` checks exports without loading a candidate. Each active trial
repeats inspection and tests two empty transactions in a watched process
before drawing. Check pixels, layer identity, absence of an input channel,
buffer drain and layer removal. Stress requires 20 cycles of 60 accepted
frames. Rotation briefly locks landscape and portrait and verifies that the
original settings return. Keep `cache/m6g-*/` or `cache/m6f-*/`.

### Android 11 through 12L

Choose SDK 30, 31 or 32 and an app that rotates. Android 11 lacks a getter
for its fixed rotation policy, so the test leaves that policy alone. Add
`--fetch` to the first six commands for missing sources.

```sh
python3 -B -S scripts/build_legacy.py
python3 -B -S tests/m6g_parcel.py
python3 -B -S tests/m6g_release.py
python3 -B -S tests/m6g_draw.py
python3 -B -S tests/m6g_observe.py --sources
python3 -B -S tests/m6g_rotation_sources.py
python3 -B -S tests/m6g_rotation.py
python3 -B -S tests/m6g_loader.py
python3 -B -S tests/m6g_device.py offline
runner=tests/m6g_device.py
sdk=30
```

### Android 17

Use `37.0` or `37.2` from `ro.build.version.sdk_full`. QPR2 needs a
readable rendering flag export. Add `--fetch` to the first three commands
for missing sources.

```sh
python3 -B -S scripts/build_android17.py
python3 -B -S tests/m6f_parcel.py
python3 -B -S tests/m6f_release.py
python3 -B -S tests/m6f_loader.py
python3 -B -S tests/m6f_device.py offline
runner=tests/m6f_device.py
sdk=37.0
```

## Test Android 13 through 15

For the current executable, use the [candidate kit](#build-the-candidate-and-kits).
The older workflow below tests terminal FPS and separate graphics adapters.
It requires the [M5i review package](../tests/m5j_device.py) in
`target/aarch64-linux-android/release/`, its launcher in `target/launcher/`
and its three libraries in `target/backends/`. These are local artifacts.
Leave `FPS_TEST_M5G_ARCHIVE` unset. Keep the Android 16 link libraries even
when the target uses an older SDK.

### Prepare a local run

Use SDK 33, 34 or 35 consistently. If source files are missing, first run
[the relevant offline checks](#run-individual-checks) with `--fetch`.
Prepare before connecting the device. Save `target/m5u/35.json` separately
and avoid rebuilding the inputs during a run.

```sh
python3 -B tests/m5u_device.py prepare --sdk 35
python3 -B tests/m5u_device.py run --sdk 35 --serial SERIAL --kind physical
```

Start on the primary user's Home screen in portrait. Use `--kind emulator`
for an ARM64 image. The workflow opens Settings, returns Home, checks
terminal FPS and, on SDK 33, checks callback removal. Graphics tests run
independently in order: movement, stress, rotation. A failure blocks later
graphics tests; a change in device identity stops the run. Keep the entire
`cache/m5u-run-*/` directory with its logs and `result.json`.

### Send a kit and review its results

For a historical run, use the saved ZIP, its checksum and the matching
`target/m5u/35.json` receipt together. The launcher script and graphics
trials have changed since the first kits. If the packager reports
`artifacts changed`, keep the old set intact. Use a separate checkout for
a new preparation so its new receipt cannot replace the old one.

After a fresh preparation, run `python3 -B scripts/m5v_package.py --sdk 35`.
Send `target/m5v/fps-qualification-sdk35.zip` and its `.zip.sha256` file.
The recipient follows the [included instructions](m5v-kit.md) on a POSIX
host with Python 3.10+, Pillow, ADB and `llvm-readelf`. For example:

```sh
sha256sum -c fps-qualification-sdk35.zip.sha256
python3 -m zipfile -e fps-qualification-sdk35.zip sdk35
python3 -B sdk35/run.py check
python3 -B sdk35/run.py run --serial SERIAL --kind emulator
```

Copy the entire printed run directory back as `RUN_DIR`. Use the original
receipt, never the returned copy. Review offline from a trusted checkout:

```sh
python3 -B -S tests/m5w_review.py RUN_DIR --sdk 35 --kind emulator \
  --serial SERIAL --prepared target/m5u/35.json
```

The reviewer checks consistency across device identity, logs, reports,
recorded pixel counts and digests. The operator supplies the emulator or
phone label. Exit `0` means passed, `1` failed or blocked, `2` usage error,
`3` inconclusive callbacks, `4` incomplete, `5` invalid, `130` interrupted.

### Run individual checks

Use these commands to isolate failures instead of rerunning the full kit.
Set `sdk=35` for Android 15, `34` for 14 or `33` for 13. The [reference
comparison](research/compatibility.md#arm64-reference-check) and terminal
checks need the M5i package. They run independently of the draw library.
Start the live test on Home; it opens Settings and returns.

```sh
sdk=35
python3 -B tests/m5j_reference.py --sdk "$sdk" --fetch
python3 -B tests/m5j_device.py prepare --sdk "$sdk"
python3 -B tests/m5j_device.py inspect --sdk "$sdk" --serial SERIAL
python3 -B tests/m5j_device.py live --sdk "$sdk" --serial SERIAL
```

For the draw tests, build on the ARM64 36.0 host. Choose the matching
prerequisites below. Omit `--fetch` after the first run.

| SDK | Before the adapter checks | Build alone | Output |
|---|---|---|---|
| 33 | `python3 -B tests/m5m_graphics.py --fetch --parcel` then `python3 -B tests/m5o_checks.py --fetch` | `python3 -B scripts/build_android13.py` | `target/m5p/` |
| 34 | `python3 -B tests/m5l_graphics.py --fetch --parcel` | `python3 -B scripts/build_android14.py` | `target/m5l/` |
| 35 | [Bundled headers](../third_party/aosp-15/README.md) | `python3 -B scripts/build_android15.py` | `target/m5k/` |

```sh
python3 -B tests/m5k_checks.py offline --sdk "$sdk"
python3 -B tests/m5q_device.py offline --sdk "$sdk"
python3 -B tests/m5r_device.py offline
python3 -B tests/m5r_device.py offline --stress
python3 -B tests/m5r_device.py offline --rotation
```

The adapter check builds the library, manifest and scanner. For all three
factory trials, omit `--sdk` from the `m5q_device.py offline` command. With
SDK 33 artifacts available, `python3 -B tests/m5q_workflow.py -v` simulates
ADB. On the matching device, stop at the first failed graphics check:

```sh
python3 -B tests/m5k_checks.py inspect --sdk "$sdk" --serial SERIAL
python3 -B tests/m5q_device.py inspect --sdk "$sdk" --serial SERIAL
python3 -B tests/m5q_device.py run --sdk "$sdk" --serial SERIAL
python3 -B tests/m5r_device.py run --sdk "$sdk" --serial SERIAL
python3 -B tests/m5r_device.py run --stress --sdk "$sdk" --serial SERIAL
python3 -B tests/m5r_device.py run --rotation --sdk "$sdk" --serial SERIAL
```

The factory trial has three seconds to round-trip, clear and destroy two
empty transactions without creating a layer. Each draw test repeats export
and factory checks on the same firmware. For the pinned Infinix control,
use `--sdk 36` only on the last three commands with the M5i review copy of
`target/backends/libfps_draw_v4.so`.

- **Move:** verify a four-color 96 × 96 square before and after moving the
  same layer without a new frame. The child has 30 seconds to exit.
- **Stress:** 20 cycles of 60 accepted frames. Only the last pattern in
  each burst is checked visually. From cycles 5–20, file descriptors may
  vary by at most three and final PSS may exceed cycle 5 by at most 2,048 KiB.
- **Rotation:** one buffer follows portrait → landscape → portrait. The
  child has 60 seconds. Check `rotation.json` and the settings restored by
  the [device guard](../tests/m5t_guard.sh), including after interruption.

Keep the printed reports under `cache/`. A successful run requires an empty
touch region, no ART or input channel, a complete buffer drain and layer
removal. These tests do not enable release graphics on SDKs 33–35.

## Test the loader

The standalone loader uses two test libraries. Build only, run locally on
ARM64 Android, or test through ADB, respectively:

```sh
python3 scripts/loader_bundle.py
python3 -B tests/loader_probe.py
ANDROID_SERIAL=SERIAL ./scripts/run_adb.sh --loader-probe
```

Use `target/loader-probe/fps-loader-probe --compat` to inspect the package
or `--run` to call both libraries. The suite covers failed loads, updates
and rollback. For **16 KiB runtime pages**, run the independent check below
on an ARM64 API 33+ target with that page size. It builds its own probe and
needs neither a graphics build nor Pillow.

```sh
python3 -B tests/m5i_device.py loader-16k --serial SERIAL
```

## Reproduce earlier Android 16 tests

These scripts use local M5 artifacts outside `target/m6/`. The OPPO and
QPR2 checks require the exact [M5g package](m6j-matrix.md#reproduction-and-rollback),
launcher and three matching libraries. The examples select the copy under
`target/m5g-qualified/`. A current rebuild has different bytes.

### Infinix

Use the reference X6873 firmware, outside Settings in portrait. The visual
test compares against `target/m5c-v4`, drags the overlay and restores
rotation. Run the device commands separately. The soak lasts ten minutes
and temporarily extends a short timeout; the switches test opens Settings
five times. `ota` changes a temporary test library only.

```sh
export ANDROID_SERIAL=SERIAL
python3 -B tests/m5d_device.py manifests
python3 -B tests/m5d_device.py failures
python3 -B tests/m5d_device.py visual
python3 -B tests/m5i_reliability.py
clang++ -std=c++20 -Wall -Wextra -Werror -Ishim tests/release_slots.cpp -o target/release-slots
target/release-slots
./scripts/cc-ndk.sh -Ishim -Wall -Wextra -Werror tests/qpr2_gate.c -ldl -o target/qpr2-gate
python3 -B tests/m5e_device.py draw
python3 -B tests/m5e_device.py full
python3 -B tests/m5f_device.py routing
python3 -B tests/m5f_device.py downgrade
python3 -B tests/m5g_device.py cold
python3 -B tests/m5g_device.py soak
python3 -B tests/m5g_device.py switches
python3 -B tests/m5g_device.py visuals
python3 -B tests/m5g_device.py ota
```

### OPPO

Use the CPH2819 outside Settings. Keep `target/m5a-v4` and `target/m5c-v4`
for comparison. Allow about 35 minutes for the baseline, app switches,
gestures, rotation and release checks. Review the log, four JSON reports
and masked PNGs under `cache/`.

```sh
mkdir -p cache
FPS_TEST_M5G_ARCHIVE=1 python3 -B tests/m5h_device.py prepare
FPS_TEST_M5G_ARCHIVE=1 python3 -B tests/m5h_device.py qualify --serial SERIAL > cache/m5h-oppo.log 2>&1
```

Replace `qualify` with `inspect`, `smoke` or `baseline` for a shorter run.
To split the test, save the complete ten-minute `baseline` output separately
and pass its path to `qualify --baseline-log` with the same serial. Use
`--reference` only for the Infinix.

### QPR2

Keep `m5i-compat` and `m5i-qpr2-compat` in `target/m5g-qualified/`.
On SDK 36.1, inspect the reports in `cache/m5i-*-36.1.json` before the live
check. Allow three minutes for terminal FPS, experimental draw-only pixels,
rotation, touch exclusion and stress.

```sh
python3 -B tests/m5i_checks.py -v
FPS_TEST_M5G_ARCHIVE=1 python3 -B tests/m5i_device.py inspect-36.1 --serial SERIAL
FPS_TEST_M5G_ARCHIVE=1 python3 -B tests/m5i_device.py qpr2 --serial SERIAL
```

For SDK 36.0 use `inspect-36.0`. Only the reference Infinix can run
`rehearse`, which exercises terminal and base draw-only modes. A rehearsal
does not test either QPR2 graphics or 16 KiB loading.
