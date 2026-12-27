# fps-overlay qualification kit

Use a fresh writable directory per ZIP. Before extracting, compare the ZIP's
SHA-256 with the value from the build host. The SDK is fixed in `manifest.json`.
Use the kit for the target's Android version: 33 = 13, 34 = 14, 35 = 15.

On a POSIX host (Linux or macOS), use Python 3.10+ with assertions enabled
and Pillow with PNG support. Put Android SDK platform-tools (`adb`) and
`llvm-readelf` on PATH. For a versioned LLVM executable, set `FPS_LLVM_READELF`
to its absolute path. No compiler, NDK, Rust toolchain or project checkout
is needed. From the extracted directory:

    python3 -B run.py check
    adb devices -l
    python3 -B run.py run --serial SERIAL --kind emulator

`check` verifies the contents and tools without contacting a device.
`run` repeats it. Replace SERIAL with the exact authorized ADB serial and use
`--kind physical` for a phone. Use an ARM64 target (`arm64-v8a`) with shell
UID 2000, enforcing SELinux, and 4 or 16 KiB pages. An x86 emulator does not
qualify. Stop other overlays. Start on the primary user's unlocked Home
screen, awake and upright at rotation 0 (at least 384 × 640 logical pixels).
Keep it awake, connected and idle for several minutes. Run only one kit at a
time per device.

The checks open Settings and return Home, test terminal FPS and (SDK 33)
callback removal, and try isolated graphics, stress and rotation. Rotation
briefly locks landscape then portrait and verifies restoration. For a normal
interruption use Ctrl-C once and wait for cleanup. Graphics trials do not
enable the release overlay on these SDKs.

Keep the entire printed `cache/m5u-run-*/` directory, including `result.json`,
`identity.log`, per-stage logs and reports. It can contain the serial and
firmware fingerprint. Log paths are relative to the extracted directory.
Exit 0 means all requested checks passed, 1 failed or blocked, 2 invalid
arguments or a lock conflict, 3 inconclusive callbacks only, 130 interrupted.
A host check alone or an incomplete result is not a device pass.
