# fps-overlay 0.1.0-m6k · ARM64

Use `fps-overlay` for the native Android overlay. It includes its graphics
modules; there is no APK, Java process or separate library to install.
`fps-overlay-v1` is the matching three-module rollback. It is a different
package, not the earlier M5g build. The device needs only one executable.

The v2 executable passed live task FPS, full graphics with drag, draw-only
and terminal checks on these Android 16 SDK 36.0 builds (ARM64, 4 KiB pages,
shell UID 2000):

- Infinix X6873 · `BP2A.250605.031.A3/301500018`
- OPPO A6x CPH2819 · `BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2`

Other builds have separate gates. Unknown firmware defaults to terminal
mode where measurement is available. The 36.1 draw-only path is experimental.
Ten of the 13 listed modules are offline only; 16 KiB devices remain untested.

## Install or update

Check the ZIP against the trusted release SHA-256 before extracting into a
fresh directory. From that directory on a host with `adb`, `sh` and
`sha256sum`, replace `SERIAL` with the intended entry from `adb devices`:

```sh
sha256sum -c SHA256SUMS
adb devices
export ANDROID_SERIAL=SERIAL
sh install.sh
adb shell sh /data/local/tmp/fps_overlay.sh --compat
```

The installer checks the selected package hash, confirms both staged copies
and runs passive package inspection before replacing the executable. It does
not start or stop a process. A successful inspection confirms the package;
check the actual display mode after startup.

```sh
adb shell sh /data/local/tmp/fps_overlay.sh --stop
adb shell sh /data/local/tmp/fps_overlay.sh --stats --color
adb shell sh /data/local/tmp/fps_overlay.sh --status
adb shell sh /data/local/tmp/fps_overlay.sh --log
```

`started` reports the spawned process. Allow a few seconds for a sample.
Look for `presentation mode=full` and `metric=task_fps state=active`.
Run `--stop` to quit. If the old program was launched manually, stop it
in that session before starting a second copy.

## Roll back

With the same serial selected, install the saved v1 package and restart:

```sh
sh install.sh --rollback
adb shell sh /data/local/tmp/fps_overlay.sh --stop
adb shell sh /data/local/tmp/fps_overlay.sh
adb shell sh /data/local/tmp/fps_overlay.sh --status
```

Return to v2 with `sh install.sh` and the same restart steps. An
`invalid footer` warning indicates an incomplete or incorrect package.
Reinstall the verified executable instead of copying a raw Cargo build.
