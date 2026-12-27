# Android 16 results: Infinix X6873 and OPPO A6x

Both phones passed full mode with drag, draw-only mode and terminal FPS on
December 27, 2026 (M6k). Both ran SDK 36.0 on physical ARM64 hardware with
4 KiB pages, shell UID 2000 and SELinux enforcing.

These results apply to the [1,892,376-byte v2 executable](m6j-matrix.md#reproduction-and-rollback)
with SHA-256 `9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324`.
The [sanitized logs](evidence/m6k.md) include firmware fingerprints, library
build IDs, commands, retries and exit codes.

| Check | Infinix X6873 | OPPO A6x CPH2819 |
|---|---:|---:|
| Build | BP2A.250605.031.A3/301500018 | BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2 |
| Display and density | 1224 × 2720, 356 | 720 × 1570, 320 |
| Input layout, pointer offset | Transsion16, 184 | Aosp16/ColorOs16, 168 |
| WMS before / overlay / WMS after (FPS) | 144.32 / 144.2 / 144.33 | 59.82 / 60.0 / 60.25 |
| Task switches / fresh generations | 10 / 11 | 10 / 11 |
| 20 starts: ready median / p95 (ms) | 845 / 1,260 | 965 / 1,100 |
| First logged FPS median / p95 (ms) | 860 / 1,270 | 990 / 1,130 |
| First value after forced death (ms from relaunch) | 570 | 1,310 |
| Full / draw-only frames submitted | 1,200 / 1,200 | 1,200 / 1,200 |
| Full / draw-only retries | 1,156 / 1,160 | 1,146 / 1,142 |

## Ten-minute full-mode runs

| Measurement | Infinix | OPPO |
|---|---:|---:|
| Duration | 602.96 s | 603.12 s |
| Average CPU (% of one core) | 1.063% | 0.759% |
| Resident PSS, start → end (KiB) | 20,551 → 1,652 | 16,682 → 3,523 |
| Swap PSS, start → end (KiB) | 0 → 15,592 | 0 → 12,372 |
| File descriptors / threads | 26–27 / 4 | 18–19 / 4 |
| Registrations / removals | 21 / 21 | 4 / 4 |
| Presented / skipped | 935 / 0 | 378 / 0 |

Eleven snapshots per phone showed a responsive dispatcher, native libraries
and no ART or Android runtime mapping. Resident PSS fell as pages moved to
swap. The runs used different foreground workloads. The resource snapshots
can repeat an earlier FPS value; the control and switch runs test freshness.
The first OPPO scrolling run lost focus and is excluded. The repeat used
ordinary foreground activity. Both final runs exited cleanly on SIGTERM.
The final checks found the original rotation, density and timeout settings
and no remaining overlay, receiver, probe, callback worker or staged files.

## What was measured

- **Task FPS.** Two native [M5n](../tests/m5n_device.py) observations bracketed
  the full overlay while scrolling Settings. The SDK 36.0 reporter can skip a
  second listener on the same task. Each reference recorded nine positive
  callbacks, with no late delivery past the 1.5 s allowance. Both generations
  were released. The overlay's cumulative mean included 18 and 10 samples
  respectively. Agreement is with WindowManager's task metric on that workload;
  it does not independently measure physical presentation timestamps. A separate
  check compared foreground task IDs with ActivityManager through five round trips
  to Settings and verified stats reset, registration and removal each time.
- **Launch.** Device uptime measures fresh processes with a warm OS page cache.
  Ready means the input-enabled event loop was logged. First FPS means the first
  logged value, not the first visible pixel. Infinix used an active app and OPPO
  used a scrolling list, so timings are not a direct speed comparison.
- **Other modes.** Separate live runs verified task FPS after a forced
  draw-only selection and with `--terminal`. Neither accepted touch. Terminal
  loaded no libgui and created no layer. The long soak covered full mode only.
- **Graphics.** Each mode ran 20 cycles of 60 frames. A busy buffer was retried;
  every cycle detached and drained through the checked release/fence path.
  Masked captures checked the first and last blue frames. Separate synthetic
  cases checked circle, stats pill, decimal color, labels and position. Full
  and forced draw-only modes both preserved masked pixels through rotation and
  clamped the overlay. The tests restored rotation policy and user settings.
- **Touch.** Dispatcher ownership, bounded target, portrait and landscape drags,
  position persistence, cancellation, outside delivery, forced process death
  and a lower native receiver all passed. Forced ELF and Parcel discovery also
  passed. A startup fingerprint mismatch produced draw-only with no input channel
  and let the lower window receive a swipe through the overlay. Post-attach fault
  injection requires a modified module and is outside these exact-byte results.

## Reproducing the checks

Use an ARM64 Termux host with ADB and Pillow. The runner requires the exact
M6k binary at `target/m6/candidate/fps-overlay`. Use the saved file or copy
`fps-overlay` from the [verified release](../README.md#verify-the-release)
to that path. A development build with a different hash will fail the
check. Run the [36.0 kit](qualification.md#test-an-android-16-build) with
`--live` and review its receipt. The control also needs the [M5n probe](qualification.md#check-callback-removal)
`target/m5n/fps-callbacks` (SHA-256 `340f8e8d2b79f5118393894cdb16b8a9b0b0cce7180b0338501c9f9dd0a8330e`).
For the lower touch receiver, keep the corresponding historical v4 launcher,
backends and packed file under `target/launcher/`, `target/backends/` and
`target/aarch64-linux-android/release/`. These local artifacts are not in Git.

Run one command at a time on an unlocked, awake phone, rotation locked to 0,
with no overlay running. Use the exact serial from `adb devices -l` and profile
`infinix` or `oppo`. Start outside Settings for the switch test. The runner
operates as shell in a fresh private directory and removes the staged files.

```sh
python3 -B -u tests/m6k_device.py ACTION --profile PROFILE --serial SERIAL
```

| ACTION | Workload |
|---|---|
| `inspect` | Check firmware, hash, libraries and eligible backends. |
| `control` | Compare a steady task against the native callback diagnostic. |
| `switches` | Switch to Settings and back five times. Start with a moving foreground. |
| `modes` | Collect real task FPS in forced draw-only and explicit terminal modes. |
| `stress`, `stress-draw` | Verify the two graphics paths independently. |
| `visuals`, `routing`, `rotation` | Capture masked pixels, inject gestures and exercise orientation changes. |
| `restart`, `cold`, `soak` | Force death and restart, time 20 launches, or sample a single process for ten minutes. |

For `control`, `modes`, `restart`, `cold` or `soak`, add `--scroll` to animate
Settings. Leave that screen alone until completion. The helper checks focus
before every swipe and fails the run if interrupted. Without the helper, use
an active app. A stationary launcher can yield no measurable FPS. The soak
temporarily extends a short display timeout, then restores it. Resource logs
and exit codes are retained under `target/m6/m6k/measure/`; the M5n control
traces and masked PNGs are under `cache/`. Capture command output separately.
