# fps-overlay roadmap

**Next: qualify the M6m build on both Android 16 phones (M6n).** The
[0.1.0-m6k release](docs/m6l-release.md) remains the version to install.
It passed [full, draw-only and terminal tests](docs/m6k-runtime.md) on the
recorded Infinix X6873 and OPPO A6x CPH2819 firmware. Both phones run SDK
36.0 with 4 KiB pages. The Infinix passed focused tests of the I/O fixes on
December 28, 2026. The OPPO hasn't run the new build yet.

[Next release](#m6n--qualify-the-io-fixes) · [Other devices](#other-devices) ·
[What counts as a pass](#what-counts-as-a-pass) · [Milestone history](#milestone-history) ·
[Test records](docs/testing.md)

## M6n — Qualify the I/O fixes

The [device runner](tests/m6k_device.py) checks the original M6k hash on the
host and on the phone. It rejects the M6m executable by design. Preserve
that check when adding a way to test the new build.

- [ ] Give the runner a separate choice for the development executable, its
  expected hash and its results directory. Check the file before staging and
  on the device before and after each run. Reject a mix of releases, profiles
  or receipts.
- [ ] Run the [M6k checks](docs/m6k-runtime.md#reproducing-the-checks) on the
  Infinix and on the OPPO over wireless ADB. Use the same candidate on both.
  Record [output failures](tests/m6m_output.py) and the [Infinix I/O tests](tests/m6m_device.py)
  separately from launch times, app switches, graphics, touch and the soak.
- [ ] Compare results with the two original runs. Investigate regressions or
  missing evidence before changing the release. Keep the [M6k package and
  v1 rollback](docs/m6j-matrix.md#reproduction-and-rollback) available.

The archived M6m candidate is
`target/m6m/dev/target/m6/candidate/fps-overlay` (FPSPACK2). Its expected
SHA-256 is `72e6ead393ff6ecdec1d3e41bf2cb3e29b2058da1107fee1095e8aafafb6eb6d`.
A different hash needs a new record and another run on each phone.

## Other devices

The [compatibility guide](docs/research/compatibility.md) describes what the
launcher can try today. These are the missing tests or implementation steps.
Each needs a matching ARM64 target and can proceed independently of M6n.

### M5x — First ARM64 Android 15 runtime trial

When an Android 15 phone or ARM64 emulator becomes available, start with the
original SDK 35 kit. An emulator result applies only to that image.

1. Use the [M5v kit](docs/m5v-kit.md) built from the retained M5u preparation.
   Check the host and target before staging. Keep the entire run directory.
2. Check automatic fallback and explicit terminal FPS across app switches.
   The separate drawing tests check the target's exports, transaction creation
   and destruction, visible movement, stress and rotation.
3. Run the [M5w reviewer](tests/m5w_review.py) against the original preparation
   receipt. Record the firmware, page size and first failing check or verified
   results. A pass covers only the tested M5 package and capabilities. M6 and
   touch each need separate tests.

### Remaining Android versions and page sizes

| Target | What remains |
|---|---|
| Android 11 (30) | Compare the opt-in [layer estimate](docs/research/fps.md#android-11-layer-estimate) with independent presentation times. Measure cost and sample yield across layer changes. Verify previous-buffer release and removal of the original input descriptor watch. |
| Android 12 and 12L (31, 32) | Connect the [supervised listener](docs/research/fps.md#android-12-and-12l) to live sessions. Check exports, bounded service lookup, permission, delivery, removal and restart separately on each version. Live use stays disabled. |
| Android 13 (33) | Run [M5n](docs/research/fps.md#android-13-callback-removal) through Home → Settings → Home. Distinguish queued samples from continued delivery after unregister. Verify final buffer release when the surface goes away. |
| Android 13–15 (33–35) | Run the matching kits. Check live WindowManager FPS and each isolated drawing adapter on the target. A successful isolated trial does not enable launcher graphics. |
| Android 16 (36.0) | Repeat qualification after a firmware change. Other builds require `--experimental` to try graphics. |
| Android 16 QPR2 (36.1) | Run [M5i](tests/m5i_device.py) on the matching target. Verify terminal by default, then `--experimental` draw-only with live FPS, rotation, final release and no input channel. |
| Android 17 (37.0, 37.2) | Verify live task FPS and the [two transaction formats](docs/research/graphics.md#android-17) independently. Check QPR2's rendering flag on the device. |
| 16 KiB pages | Run the loader tests, both embedded test libraries and rollback on a real 16 KiB runtime. ELF alignment checks alone cannot show that a module loads. |

## What counts as a pass

M6k qualifies the **executable, firmware and mode** together. Repeat the
applicable checks below for each new combination. For example, a screenshot
can confirm the circle's appearance, but it can't show whether a drag works.

1. **Identify the run.** Record the executable hash, selected serial, physical
   or virtual target, fingerprint, SDK and minor, ABI, page size, library build
   IDs, UID and SELinux state. Run as shell UID 2000 with SELinux enforcing.
   Verify package contents, passive `--compat`, the matching kit and its receipt.
2. **Measure FPS.** Use a moving foreground app. Where WindowManager supplies
   task FPS, compare with native controls before and after the overlay.
   Switch tasks ten times. Verify that each switch creates a fresh registration
   and resets statistics. Check callback removal and recovery after forced death.
   Exercise full, draw-only and terminal modes where available. Keep idle,
   interrupted and inconclusive results separate from passes.
3. **Check drawing.** Test unfamiliar transaction formats in isolation first.
   Verify [circle and stats pixels](docs/research/rendering.md), movement,
   clamping and rotation. Submit 20 runs of 60 frames per graphics mode.
   Check dropped frames, delayed fences and final detach. Verify every
   buffer release before reuse or teardown.
4. **Check touch separately.** Require [captured packets and dispatcher
   reports](docs/research/input.md#replay-and-device-checks) for a new layout.
   Verify ownership and bounds, drag, cancellation, pointer changes, rotation,
   saved position and taps outside the overlay. After a downgrade, swipes
   through it must reach the window underneath.
5. **Check stability and cleanup.** Time 20 fresh launches and run a ten-minute
   live soak. Record readiness and first-sample latency, CPU, resident and swap
   PSS, file descriptors, threads and callback balance. Check normal stop,
   forced death and restart. Confirm the layer, channel, workers and staging
   files are gone and display settings are restored.

Work on one milestone per session. Independent checks within it can run in
parallel. Keep each command, stdout, stderr, exit status and capture in the
private archive, including failed attempts. Add a [sanitized transcript](docs/testing.md#record-a-new-test)
with build checks, screenshot paths and relevant SurfaceFlinger and input
reports. Summaries alone cannot close a milestone. Update this plan
with decisions and link the evidence. Change support claims only for the
specific builds and modes that passed.

## Design constraints

- Ship one ARM64 executable that runs from `/data/local/tmp` on the primary
  display as Android shell. No APK, Java, JNI, ART, `app_process`, vendor FPS
  service, permission changes or required root. Reading framework DEX as data
  and using existing Binder services are allowed.
- Select measurement independently from presentation. Preserve live FPS through
  **full → draw-only → terminal** fallback. Report the source, metric, mode
  and downgrade reason. Distinguish waiting for a sample from lost focus or a
  denied provider. Never substitute refresh rate, synthetic frames or a layer
  estimate for task FPS.
- Keep help and `--compat` independent of private graphics libraries. Resolve
  Binder codes per process. Check the actual SDK, library exports and build
  IDs before a timed trial in a child process. Never guess a neighboring ABI,
  swap a live backend or continue graphics after unconfirmed cleanup.
- Preserve the [CLI](README.md), [layout](docs/research/rendering.md) and
  drag behavior. Save fractional coordinates when position persistence is
  enabled and clamp on rotation. Attach input only after the first frame.
  A draw-only overlay must leave no touch region.
- Keep development builds, old M5 receipts and [versioned releases](scripts/release.py)
  separate. Keep private device libraries and generated caches out of Git.
  Use pinned headers and generated bindings without modifying global libraries.

## Milestone history

The [implementation guides](docs/research/README.md) explain the choices below.
The [test index](docs/testing.md#find-a-run) links to the sanitized commands and outcomes.

### M0–M4 — First working overlay

M0 set up the build. M1a measured Binder and task FPS. M1b replaced an
unstable BLAST queue with direct `setBuffer` submissions. M1c–M1f checked
input, text, rotation and forced death. M2 added Rust rendering, drag and
state. M3 connected live task FPS and M4 packaged the first release.

### M5 — Portability and device tests

| Milestones | Result |
|---|---|
| M5a–M5d | Measured the original binary, proved loading from one file, separated terminal FPS from graphics and moved private libraries behind a C interface. |
| M5e–M5i | Split drawing from touch. M5g and M5h tested the same package on Infinix and OPPO. M5i rehearsed QPR2 checks on 36.0. Later fixes covered capture deadlines, fallback, buffer reservations and state persistence. |
| M5j–M5p | Compared Android 13–15, built isolated draw adapters and added callback removal and teardown tests. |
| M5q–M5t | Added separate transaction, visible drawing, stress and rotation trials. |
| M5u–M5w | Automated preparation, portable kits and offline review. Matching device runs remain open. |

### M6a — Pin Android source revisions

The [source comparison](docs/research/compatibility.md#source-revisions) pins
405 files across ten Android revisions from 11 through 17 QPR2.

### M6b — Lower the launcher baseline to API 30

The [import audit](tests/m6b_imports.py) checks the launcher and terminal
builds against API 30. Resolving `AParcel_getDataSize` at runtime avoids a
startup dependency on API 31. If the helper is missing, the client disables
calls that need it instead of decoding replies without bounds checks.

### M6c–M6m — Runtime selection and release

| Milestones | Result |
|---|---|
| M6c–M6e | Separated focus from [FPS providers](docs/research/fps.md), tested the 12/12L listeners offline and added the opt-in Android 11 estimate. |
| M6f–M6i | Added isolated graphics modules for 17 and 11–12L, replayed input formats and separated measurement, graphics and touch selection. |
| M6j | Verified [13 modules and ten kits](docs/m6j-matrix.md) offline. Only three Android 16 modules can enter graphics trials. |
| M6k–M6l | Verified the v2 executable on both phones and [packaged it](docs/m6l-release.md) with a matching v1 rollback. |
| M6m | [I/O fixes](docs/evidence/release.md#m6m-runtime-io-reliability-2026-12-28) limited state reads to regular files of at most 256 bytes and bounded the wait for child processes. Output errors trigger orderly shutdown. A write can still block if the reader stalls. |
