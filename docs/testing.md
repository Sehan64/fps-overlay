# Test results and sanitized logs

**The tested release is 0.1.0-m6k.** The same executable passed full,
draw-only and terminal tests on the Infinix X6873 and OPPO A6x CPH2819.
The [results table](m6k-runtime.md) gives the exact firmware, launch times,
FPS comparisons and resource use. The [offline matrix](m6j-matrix.md)
shows which other Android versions have test modules.

The newer development build passed [focused I/O checks](evidence/release.md#m6m-runtime-io-reliability-2026-12-28)
on the Infinix. It still needs the [two-phone run](../PLAN.md#m6n--qualify-the-io-fixes).
To run tests yourself, use the [qualification guide](qualification.md).

## Find a run

The records include failures and retries from December 2026. Expand a
transcript to see the commands and results for that checkout. `OPPO_USB`
and `OPPO_WIFI_1` through `OPPO_WIFI_3` replace the device serial and three
wireless ADB addresses. Names like `example.app3` replace incidental app
identifiers. Firmware, library IDs, measurements and exit codes are retained.

Original transcripts, screenshots and device receipts are archived privately
outside the checkout, using the paths recorded in the logs. The redacted
copies here are for reading. Use the originals for receipt verification.
Project commit IDs in these transcripts refer to the archived development
history and cannot be checked out from this repository.

| Date | Record | Where to look |
|---|---|---|
| 28 | [Release and I/O changes](evidence/release.md) · M6l–m | [Clean build](evidence/release.md#clean-export-and-standalone-release), [installer](evidence/release.md#host-installer), [position files](evidence/release.md#position-file-regression), [child timeouts](evidence/release.md#delayed-child-exit-and-saturation), [device smoke test](evidence/release.md#infinix-final-development-smoke) |
| 27 | [Both Android 16 phones](evidence/m6k.md) · M6k | [Startup](evidence/m6k.md#m6k-restart-and-cold-launches), [task FPS](evidence/m6k.md#m6k-adjacent-wms-comparisons), [stress](evidence/m6k.md#m6k-full-and-draw-stress), [touch](evidence/m6k.md#m6k-touch-delivery-and-pass-through), [rotation](evidence/m6k.md#m6k-rotation-and-restoration), [install repair](evidence/m6k.md#m6k-installed-package-repair) |
| 24–27 | [Version checks and test kits](evidence/portability.md) · M5i–w, M6a–j | [Android 13–15](evidence/portability.md#m5u-qualification-workflow-2026-12-27), [source pins](evidence/portability.md#m6a-source-contracts-2026-12-27), [API 30](evidence/portability.md#m6b-api-30-launcher-2026-12-27), [v2 build](evidence/portability.md#m6j-offline-candidate-and-portable-kits-2026-12-27) |
| 23 | [OPPO](evidence/m5-oppo.md) · M5h | [Earlier package](evidence/m5-oppo.md#m5h-oppo-cph2819-2026-12-23), [timings](evidence/m5-oppo.md#oppo-live-results), [wireless runs](evidence/m5-oppo.md#wireless-oppo-preflight-task-switch-and-harness-checks), [ELF report](m5a-oppo.json) |
| 23 | [Infinix](evidence/m5-infinix.md) · M5a–g | [Loader](evidence/m5-infinix.md#m5b-one-file-loader-2026-12-23), [graphics](evidence/m5-infinix.md#m5e-graphics-2026-12-23), [touch](evidence/m5-infinix.md#m5f-touch-2026-12-23), [earlier release](evidence/m5-infinix.md#m5g-release-2026-12-23), [ELF report](m5a-infinix.json) |
| 20–23 | [First native overlay](evidence/prototypes.md) · M0–4 | [Binder](evidence/prototypes.md#m1a-step-2-2026-12-20-live-binder-probe-raw-output), [buffer submission](evidence/prototypes.md#m1b-approach-3-2026-12-21-setbuffer--strict-pass), [review fixes](evidence/prototypes.md#post-review-fix-round-2026-12-21-full-tree-review--on-device-confirmation--fixes), [first OPPO failure](evidence/prototypes.md#cross-oem-native-compatibility-2026-12-22-infinix-x6873--oppo-a6x-cph2819) |

For example, to check whether the OPPO finished its ten-minute run, compare
[the interrupted attempt](evidence/m6k.md#m6k-infinix-soak-and-interrupted-oppo-workload)
with [the completed run](evidence/m6k.md#m6k-oppo-soak-repeat). The results
table uses the second run.

## Record a new test

Add an entry under [evidence/](evidence/) and link it here. Record the date,
commit, executable hash, device or emulator, firmware, Android version, ABI,
page size, display settings, UID, SELinux state and whether you used `su`.
For an offline run, identify the host and fixtures instead.

For each probe, save the exact command, stdout, stderr, exit status and
screenshots privately. Keep failed runs alongside retries. In the project
copy, replace device identifiers and unrelated app names with stable labels
and reference the original capture paths. Say what the result establishes,
what remains untested and whether cleanup restored the prior state.
Leave unrun tests pending. Update the
[roadmap](../PLAN.md#what-counts-as-a-pass) when the evidence supports a decision.
