# OPPO CPH2819: testing the Infinix package

[Test index](../testing.md) · [How to run the checks](../qualification.md)

`OPPO_USB` and `OPPO_WIFI_*` are [transport labels](../testing.md#find-a-run).
Use the current serial from `adb devices -l` to repeat a command.

The first checks used the Infinix as a control. The OPPO results start with the second section and include interrupted USB and wireless runs.

[Preparation](#m5h-oppo-preparation-2026-12-23) · [Phone](#m5h-oppo-cph2819-2026-12-23) · [Live FPS](#oppo-live-results) · [Interaction](#oppo-interactive-checks) ·
[Stress](#oppo-stress-and-recovery) · [Wireless setup](#wireless-oppo-preflight-task-switch-and-harness-checks) · [Soak](#oppo-packaged-live-soak-saved-on-the-phone) · [Rollback](#oppo-provider-update-rollback-and-seven-startup-failures) ·
[Cleanup](#oppo-one-layer-with-3000-submissions-and-final-cleanup)

## M5h OPPO preparation (2026-12-23)

**Infinix reference checks.** Only the Infinix
X6873 appeared on ADB. The negative test deliberately selected it in OPPO mode
and stopped on the fingerprint before staging. Device results below used the
Infinix reference mode or explicit Infinix serial, shell UID 2000, enforcing
SELinux, no su, Android 16 SDK 36.0, 4 KiB pages, 1224×2720 and 356 dpi.
No production profile or backend has changed. See the [procedure](../qualification.md#oppo).

Recovered the exact [M5a](m5-infinix.md#m5a-infinix-baseline-2026-12-23) executable from the
Cargo output. The copy installed in /data/local/tmp was a different build and
was left in place. The new passive baseline matches docs/m5a-infinix.json byte
for byte. All four reports agreed on the framework methods and shared library
build IDs. Import counts: baseline 268, launcher 115, full 189 and draw 70.
The [M5g](m5-infinix.md#m5g-release-2026-12-23) release matched the saved rollback and
repacked components. Each executable delivered live FPS with Transsion16 touch,
balanced callbacks and clean SIGTERM. One sample per binary is a smoke check.
The subsequent timing replay uses the existing M5g logs, not a new soak.

The first static check failed: M5a showed live values (9/8/8/9) where the
package held 59 and three placeholders. Keep M5a for live measurements. Use
the M5c pre-packaging executable for fixed pixels. The second run matched all
four masked crops exactly, including both landscape modes. Drag, saved state,
clamping, landscape startup and restoration of rotation settings passed. Both
runs cleaned up their temporary files and left no overlay or channel. Reports,
logs and crops are under cache/m5h-*. The OPPO runs follow the reference checks.

### Device and artifact selection

```text
$ adb devices -l
List of devices attached
emulator-5554          device product:X6873-OP model:Infinix_X6873 device:Infinix-X6873 transport_id:1

exit=0
```

```text
$ adb -s emulator-5554 shell 'sha256sum /data/local/tmp/fps-overlay'
bc824ee67f8191cdf7cd4b22c4af4c104cc177fa3d3a9bbc6a538a24d0503e9a  /data/local/tmp/fps-overlay
exit=0
```

```text
$ sha256sum target/m5c-v4 target/aarch64-linux-android/release/fps-overlay target/m5f-v4
fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97  target/m5c-v4
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  target/aarch64-linux-android/release/fps-overlay
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  target/m5f-v4
exit=0
```

```text
$ adb -s emulator-5554 shell 'ls -l /data/local/tmp/fps*'
-rwxr-xr-x 1 shell shell 1095440 2026-12-23 12:33 /data/local/tmp/fps-overlay
-r-------- 1 shell shell   31261 2026-12-20 18:02 /data/local/tmp/fps.jar
-rw-rw-rw- 1 shell shell    1038 2026-12-22 10:11 /data/local/tmp/fps_cmp.log
-rw-rw-rw- 1 shell shell    1712 2026-12-22 10:07 /data/local/tmp/fps_fb.log
-rw-rw-rw- 1 shell shell     998 2026-12-22 10:13 /data/local/tmp/fps_follow.log
-rw-rw-rw- 1 shell shell    4531 2026-12-22 10:13 /data/local/tmp/fps_follow2.log
-rw-rw-rw- 1 shell shell    1259 2026-12-22 10:11 /data/local/tmp/fps_game.log
-rw-rw-rw- 1 shell shell     910 2026-12-22 10:12 /data/local/tmp/fps_game2.log
-rw-rw-rw- 1 shell shell    1814 2026-12-22 10:08 /data/local/tmp/fps_k9.log
-rw-rw-rw- 1 shell shell    1241 2026-12-22 10:08 /data/local/tmp/fps_k9b.log
-rwx------ 1 shell shell     668 2026-12-20 18:05 /data/local/tmp/fps_overlay
-rw-rw-rw- 1 root  root        0 2026-12-21 17:08 /data/local/tmp/fps_overlay.lock
-rw-rw-rw- 1 shell shell  189366 2026-12-23 06:28 /data/local/tmp/fps_overlay.log
-rwxr-xr-x 1 shell shell    1333 2026-12-22 11:39 /data/local/tmp/fps_overlay.sh
-rw------- 1 shell shell   26626 2026-12-20 18:06 /data/local/tmp/fps_overlay_README.md
-rw-rw-rw- 1 shell shell   11080 2026-12-22 10:52 /data/local/tmp/fps_soak_live.log
-rw-rw-rw- 1 shell shell   37627 2026-12-22 11:33 /data/local/tmp/fps_soak_live2.log
-rw-rw-rw- 1 shell shell     910 2026-12-22 10:10 /data/local/tmp/fps_yt.log

/data/local/tmp/fpsmonitor:
total 56
-rw------- 1 shell shell  4096 2026-09-01 20:21 fpsmonitor.db
-rw------- 1 shell shell 32768 2026-09-03 01:29 fpsmonitor.db-shm
-rw------- 1 shell shell 16512 2026-09-01 20:21 fpsmonitor.db-wal
exit=0
```

```text
$ sha256sum target/aarch64-linux-android/release/deps/fps_overlay-????????????????
ec14fe1366a57d20b9c13949b1f0e09153436cfb585d8f2daae8b9ef392c557d  target/aarch64-linux-android/release/deps/fps_overlay-02e54bee0aa60cb8
fbbd391c7eb7ca99c44b5b5e34301f3f8ac09afe94985627fca736f8edb6c7c2  target/aarch64-linux-android/release/deps/fps_overlay-628b7a335d51f03a
9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d  target/aarch64-linux-android/release/deps/fps_overlay-af0265a6d999cace
dcc11f93ff5dfbb3d71fd54e2c397eeae49b14518bac8a0a420a3f62138ed46d  target/aarch64-linux-android/release/deps/fps_overlay-e7f5974f73cf44b0
fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97  target/aarch64-linux-android/release/deps/fps_overlay-ebd8cc15b81a2e7c
exit=0
```

```text
$ cp -n target/aarch64-linux-android/release/deps/fps_overlay-af0265a6d999cace target/m5a-v4
exit=0
```

```text
$ sha256sum target/m5a-v4
9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d  target/m5a-v4
exit=0
```

```text
$ strings target/m5a-v4 | rg -o 'Aosp16/ColorOs16|ColorOs16|Transsion16|--stress-frames|--verbose|--text|--state|--hold-secs' | sort -u
--hold-secs
--state
--stress-frames
--text
--verbose
Aosp16/ColorOs16
ColorOs16
Transsion16
exit=0
```

```text
$ llvm-readelf -W -l target/m5a-v4 | rg ' LOAD '
  LOAD           0x000000 0x0000000000000000 0x0000000000000000 0x028764 0x028764 R   0x4000
  LOAD           0x028770 0x000000000002c770 0x000000000002c770 0x070970 0x070970 R E 0x4000
  LOAD           0x099100 0x00000000000a1100 0x00000000000a1100 0x004ed8 0x004f00 RW  0x4000
  LOAD           0x09dfd8 0x00000000000a9fd8 0x00000000000a9fd8 0x000c00 0x0015f8 RW  0x4000
exit=0
```

### Local preparation and target rejection

```text
$ python3 -B tests/m5h_device.py prepare
target/m5a-v4 sha256=9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d
target/aarch64-linux-android/release/fps-overlay sha256=155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0
$ ./scripts/build_compat_probe.sh target/m5a-v4 target/tmpkd1r5mtu/baseline
== readelf -d target/tmpkd1r5mtu/baseline
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 62K Dec 23 21:27 target/tmpkd1r5mtu/baseline
exit=0
$ ./scripts/build_compat_probe.sh target/aarch64-linux-android/release/fps-overlay target/tmpkd1r5mtu/package
== readelf -d target/tmpkd1r5mtu/package
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 45K Dec 23 21:27 target/tmpkd1r5mtu/package
exit=0
$ ./scripts/build_compat_probe.sh target/backends/libfps_full_v4.so target/tmpkd1r5mtu/full
== readelf -d target/tmpkd1r5mtu/full
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 56K Dec 23 21:27 target/tmpkd1r5mtu/full
exit=0
$ ./scripts/build_compat_probe.sh target/backends/libfps_draw_v4.so target/tmpkd1r5mtu/draw
== readelf -d target/tmpkd1r5mtu/draw
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 43K Dec 23 21:27 target/tmpkd1r5mtu/draw
exit=0
PASS pinned M5a and M5g artifacts, package components and passive probe builds
exit=0
```

```text
$ python3 -B tests/compat_probe.py
PASS complete, absent, weak, conflicting providers, version mismatch, stripped, malformed, unreadable
exit=0
```

```text
$ python3 -B tests/m5h_device.py inspect --serial emulator-5554
ANDROID_SERIAL=emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5h_device.py", line 192, in <module>
    main()
    ~~~~^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5h_device.py", line 173, in main
    page = profile.preflight()
  File "/data/data/com.termux/files/home/fps-overlay/tests/device_profile.py", line 52, in preflight
    raise RuntimeError(f'Expected {self.name} firmware {self.fingerprint}; got {actual}')
RuntimeError: Expected oppo firmware OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys; got Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=1
```

```text
$ adb devices -l
List of devices attached
emulator-5554          device product:X6873-OP model:Infinix_X6873 device:Infinix-X6873 transport_id:1

exit=0
```

### Paired Infinix smoke and passive reports

<details>
<summary>Transcript 1 · 294 lines</summary>

```text
$ python3 -B tests/m5h_device.py smoke --serial emulator-5554 --reference
ANDROID_SERIAL=emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 1224x2720
exit=0
$ adb shell 'wm density'
Physical density: 480
Override density: 356
exit=0
target/m5a-v4 sha256=9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d
target/aarch64-linux-android/release/fps-overlay sha256=155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0
$ ./scripts/build_compat_probe.sh target/m5a-v4 target/tmpfvu9omtd/baseline
== readelf -d target/tmpfvu9omtd/baseline
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 62K Dec 23 21:28 target/tmpfvu9omtd/baseline
exit=0
$ ./scripts/build_compat_probe.sh target/aarch64-linux-android/release/fps-overlay target/tmpfvu9omtd/package
== readelf -d target/tmpfvu9omtd/package
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 45K Dec 23 21:28 target/tmpfvu9omtd/package
exit=0
$ ./scripts/build_compat_probe.sh target/backends/libfps_full_v4.so target/tmpfvu9omtd/full
== readelf -d target/tmpfvu9omtd/full
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 56K Dec 23 21:28 target/tmpfvu9omtd/full
exit=0
$ ./scripts/build_compat_probe.sh target/backends/libfps_draw_v4.so target/tmpfvu9omtd/draw
== readelf -d target/tmpfvu9omtd/draw
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 43K Dec 23 21:28 target/tmpfvu9omtd/draw
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5h.XXXXXXXX'
/data/local/tmp/m5h.qOJF3phQ
exit=0
$ adb push target/tmpfvu9omtd/baseline /data/local/tmp/m5h.qOJF3phQ/compat
target/tmpfvu9omtd/baseline: 1 file pushed, 0 skipped. 62.2 MB/s (63296 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.qOJF3phQ/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.qOJF3phQ/compat'
0c46b6bf78a92c1764dfa5c7fc6bf1d23f8f3ee8fd9e0a72f9b20457cb19b28e  /data/local/tmp/m5h.qOJF3phQ/compat
exit=0
$ adb shell '/data/local/tmp/m5h.qOJF3phQ/compat --json'
{"schema":2,"artifact_sha256":"9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":138,"win_unregister_fps":139,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libgui.so":{"build_id":"fef25475422c7dc24210d3a914952695","status":"ok"},"libbinder.so":{"build_id":"6a03516b948813fde4a2a39c4356ab48","status":"ok"},"libutils.so":{"build_id":"7aa2d71e030a290c8dd28236ba0a838f","status":"ok"},"libnativewindow.so":{"build_id":"505e0494f38e062230e45c626aa2314c","status":"ok"},"libc++.so":{"build_id":"ada37e5198285720b02f7d77fd27626c7782fe29","status":"ok"},"libbinder_ndk.so":{"build_id":"a3a2cb0fa423dbe7c8185cb13a1332da","status":"ok"},"libdl.so":{"build_id":"75ace89fd123d9cadc8130779cd80a52","status":"ok"},"libc.so":{"build_id":"689f70e47e9c62113347255e5a7d26d3","status":"ok"}},"imports":[{"name":"AHardwareBuffer_allocate","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_describe","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_lock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_release","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_unlock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AIBinder_Class_define","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_associateClass","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_decStrong","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_getUserData","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_new","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_prepareTransaction","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_transact","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataPosition","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataSize","version":"LIBBINDER_NDK31","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readBool","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readFloat","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readStatusHeader","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_setDataPosition","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeStrongBinder","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AServiceManager_getService","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_getExceptionCode","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"_ZN7android10IInterfaceC2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android12ProcessState15startThreadPoolEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android12ProcessState27setThreadPoolMaxThreadCountEm","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android12ProcessState4selfEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android14sp_report_raceEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android21SurfaceComposerClient10getDefaultEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction11setPositionERKNS_2spINS_14SurfaceControlEEEff","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction11unsetBufferERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction12setDataspaceERKNS_2spINS_14SurfaceControlEEENS_8hardware8graphics6common4V1_29DataspaceE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction13setBufferCropERKNS_2spINS_14SurfaceControlEEERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction18setInputWindowInfoERKNS_2spINS_14SurfaceControlEEENS2_INS_3gui16WindowInfoHandleEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4hideERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4showERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5applyEbb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5clearEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction8setLayerERKNS_2spINS_14SurfaceControlEEEi","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction9setBufferERKNS_2spINS_14SurfaceControlEEERKNS2_INS_13GraphicBufferEEERKNSt3__18optionalINS2_INS_5FenceEEEEERKNSC_ImEEjNSB_8functionIFvRKNS_17ReleaseCallbackIdERKSE_NSC_IjEEEEEl","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11TransactionC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient13createSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient15getDisplayStateERKNS_2spINS_7IBinderEEEPNS_2ui12DisplayStateE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient21getPhysicalDisplayIdsEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient23getPhysicalDisplayTokenENS_17PhysicalDisplayIdE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21defaultServiceManagerEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android2os20ParcelFileDescriptorC1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android2os20ParcelFileDescriptorD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android32AHardwareBuffer_to_GraphicBufferEP15AHardwareBuffer","version":"LIBNATIVEWINDOW_PLATFORM","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android3gui10WindowInfo14setInputConfigENS_3ftl5FlagsINS1_11InputConfigEEEb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui10WindowInfo18addTouchableRegionERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui13LayerMetadataC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui16WindowInfoHandle14readFromParcelEPKNS_6ParcelE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui16WindowInfoHandleC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android6Parcel10writeInt32Ei","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel10writeInt64El","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel13markForBinderERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel15writeParcelableERKNS_10ParcelableE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel16writeUtf8AsUtf16ERKNSt3__112basic_stringIcNS1_11char_traitsIcEENS1_9allocatorIcEEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel17writeStrongBinderERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel19writeInterfaceTokenERKNS_8String16E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6ParcelC1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6ParcelD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status14readFromParcelERKNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status14setFromStatusTEi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status17fromExceptionCodeEi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder10onTransactEjRKNS_6ParcelEPS1_j","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder10pingBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder11linkToDeathERKNS_2spINS_7IBinder14DeathRecipientEEEPvj","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder11localBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder12attachObjectEPKvPvS3_PFvS2_S3_S3_E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder12detachObjectEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder13unlinkToDeathERKNS_2wpINS_7IBinder14DeathRecipientEEEPvjPS4_","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder4dumpEiRKNS_6VectorINS_8String16EEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder8transactEjRKNS_6ParcelEPS1_j","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderC2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder11localBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder12remoteBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder19queryLocalInterfaceERKNS_8String16E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7RefBase10onFirstRefEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase13onLastWeakRefEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase15onLastStrongRefEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase20onIncStrongAttemptedEjPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBaseC2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBaseD2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1EPKc","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1ERKS0_","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16C1EPKDs","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16C1ERKS0_","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16D2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8internal9Stability19markCompilationUnitEPNS_7IBinderE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase10onFirstRefEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase15onLastStrongRefEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase20onIncStrongAttemptedEjPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseC2ERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android3gui16WindowInfoHandle13writeToParcelEPNS_6ParcelE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZNK7android6Parcel12dataPositionEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel14checkInterfaceEPNS_7IBinderE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel14readParcelableEPNS_10ParcelableE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel15setDataPositionEm","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel16readStrongBinderEPNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel17readUtf8FromUtf16EPNSt3__112basic_stringIcNS1_11char_traitsIcEENS1_9allocatorIcEEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel24readNullableStrongBinderEPNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel4dataEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel8dataSizeEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel9readInt32EPi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel9readInt64EPl","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6binder6Status13writeToParcelEPNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6binder6Status15writeOverParcelEPNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder10findObjectEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder13isBinderAliveEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder22getInterfaceDescriptorEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7IBinder13checkSubclassEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7RefBase22incStrongRequireStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9decStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9incStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android8String164sizeEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNKSt3__119__shared_weak_count13__get_deleterERKSt9type_info","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt11logic_errorC2EPKc","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt12length_errorD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__111__call_onceERVmPvPFvS2_E","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_count14__release_weakEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_countD2Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex4lockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex6unlockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutexD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZSt9terminatev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN10__cxxabiv117__class_type_infoE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN10__cxxabiv120__si_class_type_infoE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN7android3gui13LayerMetadataE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZTVSt12length_error","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTv0_n24_N7android10IInterfaceD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android10IInterfaceD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7BBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7BBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7IBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7IBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android9BpRefBaseD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android9BpRefBaseD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n32_N7android9BpRefBase10onFirstRefEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n40_N7android9BpRefBase15onLastStrongRefEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n48_N7android9BpRefBase20onIncStrongAttemptedEjPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZdlPv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZdlPvm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_Znwm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__assert2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_allocate_exception","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_atexit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_begin_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_end_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_free_exception","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_pure_virtual","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_rethrow","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_thread_atexit_impl","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"__cxa_throw","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__gxx_personality_v0","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__libc_init","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__stack_chk_fail","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"_exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"calloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chdir","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chroot","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_gettime","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_nanosleep","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"close","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dup","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dup2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"environ","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"eventfd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"execvp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fchmod","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fclose","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fcntl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"flock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fopen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fread","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fseek","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fsync","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"ftell","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getauxval","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getcwd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getenv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getrandom","version":"LIBC_P","weak":true,"status":"found","providers":["libc.so"]},{"name":"gettid","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"getuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lseek64","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memmove","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"mmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"munmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"open","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pipe2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"posix_memalign","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_getspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_create","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_delete","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_lock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_once","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_setspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"read","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"readlink","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realpath","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"recv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"rename","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"rewind","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sched_yield","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"send","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgroups","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setpgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setsid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sigaction","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"signal","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"snprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"stat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strerror_r","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strnlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strzcmp16","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"waitpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"writev","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
report: cache/m5h-infinix-baseline.json
PASS passive m5a-v4: 268 imports, 8 libraries
$ adb push target/tmpfvu9omtd/package /data/local/tmp/m5h.qOJF3phQ/compat
target/tmpfvu9omtd/package: 1 file pushed, 0 skipped. 25.0 MB/s (45680 bytes in 0.002s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.qOJF3phQ/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.qOJF3phQ/compat'
9c772da6f0671194c75beea7b998d8dbf207b09d0096f939a998090275a5c0cf  /data/local/tmp/m5h.qOJF3phQ/compat
exit=0
$ adb shell '/data/local/tmp/m5h.qOJF3phQ/compat --json'
{"schema":2,"artifact_sha256":"155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":138,"win_unregister_fps":139,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libdl.so":{"build_id":"75ace89fd123d9cadc8130779cd80a52","status":"ok"},"libbinder_ndk.so":{"build_id":"a3a2cb0fa423dbe7c8185cb13a1332da","status":"ok"},"libc.so":{"build_id":"689f70e47e9c62113347255e5a7d26d3","status":"ok"}},"imports":[{"name":"AIBinder_Class_define","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_DeathRecipient_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_DeathRecipient_new","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_associateClass","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_decStrong","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_getUserData","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_linkToDeath","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_new","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_prepareTransaction","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_transact","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataPosition","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataSize","version":"LIBBINDER_NDK31","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readFloat","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readStatusHeader","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeStrongBinder","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_getExceptionCode","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"__cxa_thread_atexit_impl","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__libc_init","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"_exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"android_dlopen_ext","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"calloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chdir","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chroot","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_gettime","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_nanosleep","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"close","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlerror","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dup","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dup2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"environ","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"eventfd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"execvp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fchmod","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fcntl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"flock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fsync","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getcwd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getenv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getppid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getrandom","version":"LIBC_P","weak":true,"status":"found","providers":["libc.so"]},{"name":"gettid","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"getuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"kill","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lseek64","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memmove","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"mmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"munmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"open","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pipe2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"posix_memalign","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"prctl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_getspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_create","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_delete","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_lock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_once","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_setspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"read","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"readlink","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realpath","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"recv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"rename","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sched_yield","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"send","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgroups","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setpgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setsid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sigaction","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"signal","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"snprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"stat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strerror_r","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strrchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sysconf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"waitpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"writev","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
report: cache/m5h-infinix-package.json
PASS passive fps-overlay: 115 imports, 3 libraries
$ adb push target/tmpfvu9omtd/full /data/local/tmp/m5h.qOJF3phQ/compat
target/tmpfvu9omtd/full: 1 file pushed, 0 skipped. 198.3 MB/s (56432 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.qOJF3phQ/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.qOJF3phQ/compat'
450d97db38d14b555d8fd70973bae92d5426c9cc7b8f25458cad2ebcef532c38  /data/local/tmp/m5h.qOJF3phQ/compat
exit=0
$ adb shell '/data/local/tmp/m5h.qOJF3phQ/compat --json'
{"schema":2,"artifact_sha256":"ae1c15b7a1146ef7f212abee671ec7d519c72a2db76b9ec2c43de724221dd90f","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":138,"win_unregister_fps":139,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libgui.so":{"build_id":"fef25475422c7dc24210d3a914952695","status":"ok"},"libbinder.so":{"build_id":"6a03516b948813fde4a2a39c4356ab48","status":"ok"},"libutils.so":{"build_id":"7aa2d71e030a290c8dd28236ba0a838f","status":"ok"},"libnativewindow.so":{"build_id":"505e0494f38e062230e45c626aa2314c","status":"ok"},"libc++.so":{"build_id":"ada37e5198285720b02f7d77fd27626c7782fe29","status":"ok"},"libdl.so":{"build_id":"75ace89fd123d9cadc8130779cd80a52","status":"ok"},"libc.so":{"build_id":"689f70e47e9c62113347255e5a7d26d3","status":"ok"}},"imports":[{"name":"AHardwareBuffer_allocate","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_describe","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_getId","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_lock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_release","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_unlock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android10IInterfaceC2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android14sp_report_raceEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android21SurfaceComposerClient10getDefaultEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction11setPositionERKNS_2spINS_14SurfaceControlEEEff","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction12setDataspaceERKNS_2spINS_14SurfaceControlEEENS_8hardware8graphics6common4V1_29DataspaceE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction13setBufferCropERKNS_2spINS_14SurfaceControlEEERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction18setInputWindowInfoERKNS_2spINS_14SurfaceControlEEENS2_INS_3gui16WindowInfoHandleEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4hideERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4showERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5applyEbb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5clearEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction8setLayerERKNS_2spINS_14SurfaceControlEEEi","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction9setBufferERKNS_2spINS_14SurfaceControlEEERKNS2_INS_13GraphicBufferEEERKNSt3__18optionalINS2_INS_5FenceEEEEERKNSC_ImEEjNSB_8functionIFvRKNS_17ReleaseCallbackIdERKSE_NSC_IjEEEEEl","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11TransactionC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient13createSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient15getDisplayStateERKNS_2spINS_7IBinderEEEPNS_2ui12DisplayStateE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient21getPhysicalDisplayIdsEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient23getPhysicalDisplayTokenENS_17PhysicalDisplayIdE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21defaultServiceManagerEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android2os20ParcelFileDescriptorC1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android2os20ParcelFileDescriptorD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android32AHardwareBuffer_to_GraphicBufferEP15AHardwareBuffer","version":"LIBNATIVEWINDOW_PLATFORM","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android3gui10WindowInfo14setInputConfigENS_3ftl5FlagsINS1_11InputConfigEEEb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui10WindowInfo18addTouchableRegionERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui13LayerMetadataC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui16WindowInfoHandle14readFromParcelEPKNS_6ParcelE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui16WindowInfoHandleC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android6Parcel10writeInt32Ei","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel10writeInt64El","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel13markForBinderERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel15writeParcelableERKNS_10ParcelableE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel16writeUtf8AsUtf16ERKNSt3__112basic_stringIcNS1_11char_traitsIcEENS1_9allocatorIcEEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel17writeStrongBinderERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel19writeInterfaceTokenERKNS_8String16E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6ParcelC1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6ParcelD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status14readFromParcelERKNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status14setFromStatusTEi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status17fromExceptionCodeEi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder10onTransactEjRKNS_6ParcelEPS1_j","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder10pingBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder11linkToDeathERKNS_2spINS_7IBinder14DeathRecipientEEEPvj","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder11localBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder12attachObjectEPKvPvS3_PFvS2_S3_S3_E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder12detachObjectEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder13unlinkToDeathERKNS_2wpINS_7IBinder14DeathRecipientEEEPvjPS4_","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder4dumpEiRKNS_6VectorINS_8String16EEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder8transactEjRKNS_6ParcelEPS1_j","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderC2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder11localBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder12remoteBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder19queryLocalInterfaceERKNS_8String16E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7RefBase10onFirstRefEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase13onLastWeakRefEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase15onLastStrongRefEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase20onIncStrongAttemptedEjPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBaseC2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBaseD2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1EPKc","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1ERKS0_","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16C1EPKDs","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16C1ERKS0_","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16D2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8internal9Stability19markCompilationUnitEPNS_7IBinderE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase10onFirstRefEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase15onLastStrongRefEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase20onIncStrongAttemptedEjPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseC2ERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android3gui16WindowInfoHandle13writeToParcelEPNS_6ParcelE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZNK7android6Parcel12dataPositionEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel14checkInterfaceEPNS_7IBinderE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel14readParcelableEPNS_10ParcelableE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel15setDataPositionEm","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel16readStrongBinderEPNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel17readUtf8FromUtf16EPNSt3__112basic_stringIcNS1_11char_traitsIcEENS1_9allocatorIcEEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel24readNullableStrongBinderEPNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel4dataEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel8dataSizeEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel9readInt32EPi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel9readInt64EPl","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6binder6Status13writeToParcelEPNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6binder6Status15writeOverParcelEPNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder10findObjectEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder13isBinderAliveEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder22getInterfaceDescriptorEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7IBinder13checkSubclassEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7RefBase22incStrongRequireStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9decStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9incStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android8String164sizeEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNKSt3__119__shared_weak_count13__get_deleterERKSt9type_info","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt11logic_errorC2EPKc","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt12length_errorD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__111this_thread9sleep_forERKNS_6chrono8durationIxNS_5ratioILl1ELl1000000000EEEEE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_count14__release_weakEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_countD2Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex4lockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex6unlockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutexD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__16chrono12steady_clock3nowEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZSt9terminatev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN10__cxxabiv117__class_type_infoE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN10__cxxabiv120__si_class_type_infoE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN7android3gui13LayerMetadataE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZTVSt12length_error","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTv0_n24_N7android10IInterfaceD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android10IInterfaceD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7BBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7BBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7IBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7IBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android9BpRefBaseD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android9BpRefBaseD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n32_N7android9BpRefBase10onFirstRefEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n40_N7android9BpRefBase15onLastStrongRefEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n48_N7android9BpRefBase20onIncStrongAttemptedEjPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZdlPv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZdlPvm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_Znwm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__assert2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_allocate_exception","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_atexit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_begin_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_end_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_finalize","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_free_exception","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_pure_virtual","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_rethrow","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_throw","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__gxx_personality_v0","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__register_atfork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlclose","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"fclose","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fcntl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fopen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fread","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fseek","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"ftell","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getauxval","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getpeername","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getsockopt","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memfd_create","version":"LIBC_R","weak":true,"status":"found","providers":["libc.so"]},{"name":"memmove","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"rewind","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strnlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strzcmp16","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
report: cache/m5h-infinix-full.json
PASS passive libfps_full_v4.so: 189 imports, 7 libraries
$ adb push target/tmpfvu9omtd/draw /data/local/tmp/m5h.qOJF3phQ/compat
target/tmpfvu9omtd/draw: 1 file pushed, 0 skipped. 85.3 MB/s (43536 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.qOJF3phQ/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.qOJF3phQ/compat'
265149aae9d80fa65dcda189ae7605b5a5319b4e1f022eb5e38efcbff4867e44  /data/local/tmp/m5h.qOJF3phQ/compat
exit=0
$ adb shell '/data/local/tmp/m5h.qOJF3phQ/compat --json'
{"schema":2,"artifact_sha256":"2c6bfdd4f91d47f2d3e230e666a87056d8fee22fe2177f7a81178a95e4c3409b","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":138,"win_unregister_fps":139,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libgui.so":{"build_id":"fef25475422c7dc24210d3a914952695","status":"ok"},"libutils.so":{"build_id":"7aa2d71e030a290c8dd28236ba0a838f","status":"ok"},"libnativewindow.so":{"build_id":"505e0494f38e062230e45c626aa2314c","status":"ok"},"libc++.so":{"build_id":"ada37e5198285720b02f7d77fd27626c7782fe29","status":"ok"},"libdl.so":{"build_id":"75ace89fd123d9cadc8130779cd80a52","status":"ok"},"libc.so":{"build_id":"689f70e47e9c62113347255e5a7d26d3","status":"ok"}},"imports":[{"name":"AHardwareBuffer_allocate","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_describe","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_getId","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_lock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_release","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_unlock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android14sp_report_raceEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android21SurfaceComposerClient10getDefaultEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction11setPositionERKNS_2spINS_14SurfaceControlEEEff","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction12setDataspaceERKNS_2spINS_14SurfaceControlEEENS_8hardware8graphics6common4V1_29DataspaceE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction13setBufferCropERKNS_2spINS_14SurfaceControlEEERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4hideERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4showERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5applyEbb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5clearEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction8setLayerERKNS_2spINS_14SurfaceControlEEEi","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction9setBufferERKNS_2spINS_14SurfaceControlEEERKNS2_INS_13GraphicBufferEEERKNSt3__18optionalINS2_INS_5FenceEEEEERKNSC_ImEEjNSB_8functionIFvRKNS_17ReleaseCallbackIdERKSE_NSC_IjEEEEEl","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11TransactionC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient13createSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient15getDisplayStateERKNS_2spINS_7IBinderEEEPNS_2ui12DisplayStateE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient21getPhysicalDisplayIdsEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient23getPhysicalDisplayTokenENS_17PhysicalDisplayIdE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android32AHardwareBuffer_to_GraphicBufferEP15AHardwareBuffer","version":"LIBNATIVEWINDOW_PLATFORM","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android3gui13LayerMetadataC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android7String8C1EPKc","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9decStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9incStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNKSt3__119__shared_weak_count13__get_deleterERKSt9type_info","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__111this_thread9sleep_forERKNS_6chrono8durationIxNS_5ratioILl1ELl1000000000EEEEE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_count14__release_weakEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_countD2Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex4lockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex6unlockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutexD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__16chrono12steady_clock3nowEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZSt9terminatev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN7android3gui13LayerMetadataE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZdlPvm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_Znwm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_atexit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_begin_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_end_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_finalize","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__gxx_personality_v0","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__register_atfork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlclose","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getauxval","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memfd_create","version":"LIBC_R","weak":true,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
report: cache/m5h-infinix-draw.json
PASS passive libfps_draw_v4.so: 70 imports, 6 libraries
Resolved methods: {'win_register_fps': 138, 'win_unregister_fps': 139, 'atm_register_stack': 46, 'atm_unregister_stack': 47, 'atm_get_focused': 31, 'cb_fps_reported': 1, 'cb_focus_changed': 23, 'cb_moved_to_front': 11}
M5a original v4 baseline
$ adb push target/m5a-v4 /data/local/tmp/m5h.qOJF3phQ/fps-overlay
target/m5a-v4: 1 file pushed, 0 skipped. 155.0 MB/s (969792 bytes in 0.006s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.qOJF3phQ/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.qOJF3phQ/fps-overlay'
9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d  /data/local/tmp/m5h.qOJF3phQ/fps-overlay
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
$ adb push tests/m5g_measure.sh /data/local/tmp/m5h.qOJF3phQ/measure.sh
tests/m5g_measure.sh: 1 file pushed, 0 skipped. 1.7 MB/s (3315 bytes in 0.002s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.qOJF3phQ/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.qOJF3phQ/measure.sh'
0ea1856bd8e1208506b2a60a560020759a69f4edf5e048519c9cf9848b2e753e  /data/local/tmp/m5h.qOJF3phQ/measure.sh
exit=0
$ adb shell sh /data/local/tmp/m5h.qOJF3phQ/measure.sh smoke
launch 1 pid=15567 start=3706.98 ready=3707.22 first=3707.23
fps-overlay 0.1.0 shimVersion=4 pid=15567 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stack listener registered
[binder] focused_task children=Some([2]) seed=Some(2) ints=64 vals[0..12]=[1, 1, 0, 0, 1224, 2720, 1, 2, 1, 75, 7274595, 3014765]
live seed task=2 (binder=Some(2) dumpsys_resumed=Some(2) dumpsys_root=Some(1))
live focus task=2 (stats reset)
FPS callback registered task=2
event loop hold=12s input=true
live fps task=Some(2) fps=42 samples=1
loop done presented=3 skipped=0 wakeups=4
FPS callback unregistered task=Some(2)
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=Some(2) fps=43 samples=2
fps_changes=2
stopped 1 exit=0
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
ready ms n=1 min=240 median=240 p90=240 p95=240 max=240
first observed live FPS ms n=1 min=250 median=250 p90=250 p95=250 max=250
PASS smoke, full live with touch, verified callbacks and SIGTERM
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
M5g packaged release
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5h.qOJF3phQ/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 194.0 MB/s (1166104 bytes in 0.006s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.qOJF3phQ/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.qOJF3phQ/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5h.qOJF3phQ/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5h.qOJF3phQ/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
$ adb push tests/m5g_measure.sh /data/local/tmp/m5h.qOJF3phQ/measure.sh
tests/m5g_measure.sh: 1 file pushed, 0 skipped. 13.6 MB/s (3315 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.qOJF3phQ/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.qOJF3phQ/measure.sh'
0ea1856bd8e1208506b2a60a560020759a69f4edf5e048519c9cf9848b2e753e  /data/local/tmp/m5h.qOJF3phQ/measure.sh
exit=0
$ adb shell sh /data/local/tmp/m5h.qOJF3phQ/measure.sh smoke
launch 1 pid=15664 start=3709.32 ready=3709.84 first=3709.85
probe backend=full pid=15667 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=15664 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=2 (children=Some([2]) dumpsys_resumed=Some(2) dumpsys_root=Some(1))
live focus task=2 (stats reset)
FPS callback registered task=2 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=2 fps=58 samples=1 avg=58 min=58 max=58
loop done presented=4 skipped=0 wakeups=5
FPS callback unregistered task=2 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=2 fps=8 samples=3 avg=32 min=8 max=58
fps_changes=3
stopped 1 exit=0
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
ready ms n=1 min=520 median=520 p90=520 p95=520 max=520
first observed live FPS ms n=1 min=530 median=530 p90=530 p95=530 max=530
PASS smoke, full live with touch, verified callbacks and SIGTERM
$ adb shell 'rm -f /data/local/tmp/m5h.qOJF3phQ/fps-overlay /data/local/tmp/m5h.qOJF3phQ/compat /data/local/tmp/m5h.qOJF3phQ/measure.sh /data/local/tmp/m5h.qOJF3phQ/session.log /data/local/tmp/m5h.qOJF3phQ/fps_overlay.sh /data/local/tmp/m5h.qOJF3phQ/fps_overlay.log /data/local/tmp/m5h.qOJF3phQ/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5h.qOJF3phQ'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 1224x2720
exit=0
$ adb shell 'wm density'
Physical density: 480
Override density: 356
exit=0
PASS infinix smoke
exit=0
```

</details>

```text
$ cmp docs/m5a-infinix.json cache/m5h-infinix-baseline.json
exit=0
```

### First pixel comparison and fixed reference

<details>
<summary>Transcript 2 · 253 lines</summary>

```text
$ ANDROID_SERIAL=emulator-5554 PYTHONPATH=tests python3 -B -c 'from m5h_device import BASELINE, INFINIX, ROOT, check_artifacts, install, staging, visual
check_artifacts()
INFINIX.preflight()
with staging() as d:
    install(ROOT / "scripts/device_run.sh", d + "/fps_overlay.sh")
    visual(d, "sh " + d + "/fps_overlay.sh", d + "/fps-overlay", INFINIX, BASELINE, "m5h-infinix")'
target/m5a-v4 sha256=9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d
target/aarch64-linux-android/release/fps-overlay sha256=155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 1224x2720
exit=0
$ adb shell 'wm density'
Physical density: 480
Override density: 356
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5h.XXXXXXXX'
/data/local/tmp/m5h.gPmp7ihY
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5h.gPmp7ihY/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 0.5 MB/s (2407 bytes in 0.004s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.gPmp7ihY/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.gPmp7ihY/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5h.gPmp7ihY/fps_overlay.sh
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 1224x2720
exit=0
$ adb shell 'wm density'
Physical density: 480
Override density: 356
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system accelerometer_rotation'
0
exit=0
$ adb shell 'settings get system user_rotation'
0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation enabled'
exit=0
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb push target/m5a-v4 /data/local/tmp/m5h.gPmp7ihY/fps-overlay
target/m5a-v4: 1 file pushed, 0 skipped. 130.8 MB/s (969792 bytes in 0.007s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.gPmp7ihY/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.gPmp7ihY/fps-overlay'
9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d  /data/local/tmp/m5h.gPmp7ihY/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5h.gPmp7ihY/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose'
started pid=16439 log=/data/local/tmp/m5h.gPmp7ihY/fps_overlay.log
exit=0
adb exec-out screencap -p exit=0 (500, 125) cache/m5h-infinix-v4.png masked RGB sha256=662c4f1910f7a6064fda3e4470d9336d044579709c59dd91c617ff2c53cb69ee
$ adb shell 'sh /data/local/tmp/m5h.gPmp7ihY/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.gPmp7ihY/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5h.gPmp7ihY/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 188.7 MB/s (1166104 bytes in 0.006s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.gPmp7ihY/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.gPmp7ihY/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5h.gPmp7ihY/fps-overlay
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_WI_TIER=invalid /data/local/tmp/m5h.gPmp7ihY/fps-overlay --terminal --hold-secs 2'
fps-overlay terminal pid=16514 binderPoolStarts=1
stack listener registered epoch=1
live seed task=24 (children=Some([24]) dumpsys_resumed=Some(24) dumpsys_root=Some(24))
live focus task=24 (stats reset)
FPS callback registered task=24 generation=1; waiting for first sample
live fps task=24 fps=27 samples=1 avg=27 min=27 max=27
live fps task=24 fps=72 samples=2 avg=49 min=27 max=72
live fps task=24 fps=62 samples=3 avg=53 min=27 max=72
live fps task=24 fps=43 samples=4 avg=51 min=27 max=72
FPS callback unregistered task=24 generation=1
stack listener unregistered
terminal exiting cleanly
exit=0
$ adb shell '/data/local/tmp/m5h.gPmp7ihY/fps-overlay --stats --verbose --hold-secs 3'
probe backend=full pid=16526 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=16523 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=24 (children=Some([24]) dumpsys_resumed=Some(24) dumpsys_root=Some(24))
live focus task=24 (stats reset)
FPS callback registered task=24 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=3s input=true
live fps task=24 fps=28 samples=1 avg=28 min=28 max=28
live fps task=24 fps=22 samples=2 avg=25 min=22 max=28
live fps task=24 fps=26 samples=3 avg=25 min=22 max=28
live fps task=24 fps=23 samples=4 avg=25 min=22 max=28
live fps task=24 fps=17 samples=5 avg=23 min=17 max=28
loop done presented=6 skipped=0 wakeups=10
FPS callback unregistered task=24 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sh /data/local/tmp/m5h.gPmp7ihY/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --state /data/local/tmp/m5h.gPmp7ihY/state'
started pid=16591 log=/data/local/tmp/m5h.gPmp7ihY/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.gPmp7ihY/fps_overlay.sh --status'
running pid=16591 log=/data/local/tmp/m5h.gPmp7ihY/fps_overlay.log
backend=full abi=4
exit=0
$ adb shell 'cat /proc/16591/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
adb exec-out screencap -p exit=0 (500, 125) cache/m5h-infinix-full.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'sh /data/local/tmp/m5h.gPmp7ihY/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.gPmp7ihY/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb shell 'cmd window fixed-to-user-rotation default'
exit=0
$ adb shell 'settings put system accelerometer_rotation 0'
exit=0
$ adb shell 'settings put system user_rotation 0'
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system accelerometer_rotation'
0
exit=0
$ adb shell 'settings get system user_rotation'
0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'rm -f /data/local/tmp/m5h.gPmp7ihY/fps-overlay /data/local/tmp/m5h.gPmp7ihY/compat /data/local/tmp/m5h.gPmp7ihY/measure.sh /data/local/tmp/m5h.gPmp7ihY/session.log /data/local/tmp/m5h.gPmp7ihY/fps_overlay.sh /data/local/tmp/m5h.gPmp7ihY/fps_overlay.log /data/local/tmp/m5h.gPmp7ihY/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5h.gPmp7ihY'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
Traceback (most recent call last):
  File "<string>", line 6, in <module>
    visual(d, "sh " + d + "/fps_overlay.sh", d + "/fps-overlay", INFINIX, BASELINE, "m5h-infinix")
    ~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5d_device.py", line 196, in visual
    assert capture('full', profile, prefix) == reference
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
exit=1
```

</details>

<details>
<summary>Transcript 3 · 444 lines</summary>

```text
$ ANDROID_SERIAL=emulator-5554 PYTHONPATH=tests python3 -B -c 'from m5h_device import PIXEL_REFERENCE, INFINIX, ROOT, check_artifacts, install, staging, visual
check_artifacts()
INFINIX.preflight()
with staging() as d:
    install(ROOT / "scripts/device_run.sh", d + "/fps_overlay.sh")
    visual(d, "sh " + d + "/fps_overlay.sh", d + "/fps-overlay", INFINIX, PIXEL_REFERENCE, "m5h-infinix-static")'
target/m5a-v4 sha256=9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d
target/m5c-v4 sha256=fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97
target/aarch64-linux-android/release/fps-overlay sha256=155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 1224x2720
exit=0
$ adb shell 'wm density'
Physical density: 480
Override density: 356
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5h.XXXXXXXX'
/data/local/tmp/m5h.NWjRFi5u
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 0.9 MB/s (2407 bytes in 0.003s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 1224x2720
exit=0
$ adb shell 'wm density'
Physical density: 480
Override density: 356
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system accelerometer_rotation'
0
exit=0
$ adb shell 'settings get system user_rotation'
0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation enabled'
exit=0
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb push target/m5c-v4 /data/local/tmp/m5h.NWjRFi5u/fps-overlay
target/m5c-v4: 1 file pushed, 0 skipped. 66.9 MB/s (985832 bytes in 0.014s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.NWjRFi5u/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.NWjRFi5u/fps-overlay'
fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97  /data/local/tmp/m5h.NWjRFi5u/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose'
started pid=17206 log=/data/local/tmp/m5h.NWjRFi5u/fps_overlay.log
exit=0
adb exec-out screencap -p exit=0 (500, 125) cache/m5h-infinix-static-v4.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5h.NWjRFi5u/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 105.2 MB/s (1166104 bytes in 0.011s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.NWjRFi5u/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.NWjRFi5u/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5h.NWjRFi5u/fps-overlay
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_WI_TIER=invalid /data/local/tmp/m5h.NWjRFi5u/fps-overlay --terminal --hold-secs 2'
fps-overlay terminal pid=17280 binderPoolStarts=1
stack listener registered epoch=1
live seed task=24 (children=Some([24]) dumpsys_resumed=Some(24) dumpsys_root=Some(24))
live focus task=24 (stats reset)
FPS callback registered task=24 generation=1; waiting for first sample
live fps task=24 fps=35 samples=1 avg=35 min=35 max=35
live fps task=24 fps=9 samples=2 avg=22 min=9 max=35
live fps task=24 fps=9 samples=3 avg=18 min=9 max=35
FPS callback unregistered task=24 generation=1
stack listener unregistered
terminal exiting cleanly
exit=0
$ adb shell '/data/local/tmp/m5h.NWjRFi5u/fps-overlay --stats --verbose --hold-secs 3'
probe backend=full pid=17303 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=17300 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=24 (children=Some([24]) dumpsys_resumed=Some(24) dumpsys_root=Some(24))
live focus task=24 (stats reset)
FPS callback registered task=24 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=3s input=true
live fps task=24 fps=11 samples=1 avg=11 min=11 max=11
live fps task=24 fps=10 samples=2 avg=10 min=10 max=11
loop done presented=3 skipped=0 wakeups=4
FPS callback unregistered task=24 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --state /data/local/tmp/m5h.NWjRFi5u/state'
started pid=17381 log=/data/local/tmp/m5h.NWjRFi5u/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --status'
running pid=17381 log=/data/local/tmp/m5h.NWjRFi5u/fps_overlay.log
backend=full abi=4
exit=0
$ adb shell 'cat /proc/17381/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
adb exec-out screencap -p exit=0 (500, 125) cache/m5h-infinix-static-full.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=3082, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=17381, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000078a810da90, touchOcclusionMode=BLOCK_UNTRUSTED
    1223: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 200 360 400 560 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5h.NWjRFi5u/state'
241 501
exit=0
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --log'
probe backend=full pid=17382 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=17381 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=20s input=true
state saved (241.33301,501.333)
loop done presented=1 skipped=0 wakeups=38
state saved on exit (241.33301,501.333)
exiting cleanly pos=(241.33301,501.333)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --state /data/local/tmp/m5h.NWjRFi5u/state'
started pid=17510 log=/data/local/tmp/m5h.NWjRFi5u/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --log'
probe backend=full pid=17511 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=17510 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (241,501)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(241,501)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=20s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --x 40 --y 2500 --state /data/local/tmp/m5h.NWjRFi5u/state'
started pid=17590 log=/data/local/tmp/m5h.NWjRFi5u/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --status'
running pid=17590 log=/data/local/tmp/m5h.NWjRFi5u/fps_overlay.log
backend=full abi=4
exit=0
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=3088, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[1224,0][1224,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[0,40][125,540], ownerPid=17590, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000078a8116190, touchOcclusionMode=BLOCK_UNTRUSTED
    1223: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
adb exec-out screencap -p exit=0 (500, 125) cache/m5h-infinix-static-full-landscape.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --log'
probe backend=full pid=17591 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=17590 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (241,501)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2500)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=20s input=true
display changed=2720x1224 orientation=1 pos=(40,1099)
loop done presented=1 skipped=0 wakeups=0
state saved on exit (40,1099)
exiting cleanly pos=(40,1099)
exit=0
$ adb shell 'cat /data/local/tmp/m5h.NWjRFi5u/state'
40 1099
exit=0
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --x 2000 --y 300 --state /data/local/tmp/m5h.NWjRFi5u/state'
started pid=17784 log=/data/local/tmp/m5h.NWjRFi5u/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --log'
probe backend=full pid=17785 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=17784 uid=2000
binderPoolStarts=1
display=2720x1224 orientation=1
density=2.225 source=wm-override
state loaded (40,1099)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(2000,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=20s input=true
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=3103, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[1224,0][1224,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[799,2000][924,2500], ownerPid=17784, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000078a8177990, touchOcclusionMode=BLOCK_UNTRUSTED
    1223: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 2160 360 2260 460 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5h.NWjRFi5u/state'
2100 400
exit=0
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --status'
not running
exit=1
PASS landscape launch and drag
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --x 40 --y 2500 --state /data/local/tmp/m5h.NWjRFi5u/state'
started pid=17928 log=/data/local/tmp/m5h.NWjRFi5u/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --status'
running pid=17928 log=/data/local/tmp/m5h.NWjRFi5u/fps_overlay.log
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
exit=0
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#3119, id=3119, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[1224,0][1224,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=17928, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
adb exec-out screencap -p exit=0 (500, 125) cache/m5h-infinix-static-draw-landscape.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh --log'
probe backend=draw pid=17929 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=17928 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (2100,400)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2500)
stress presented=1 skipped=0 finalColor=initial
event loop hold=20s input=false
display changed=2720x1224 orientation=1 pos=(40,1099)
loop done presented=1 skipped=0 wakeups=0
state saved on exit (40,1099)
exiting cleanly pos=(40,1099)
exit=0
$ adb shell 'cat /data/local/tmp/m5h.NWjRFi5u/state'
40 1099
exit=0
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS v4 pixels, input, restored drag position, full and draw rotation
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb shell 'cmd window fixed-to-user-rotation default'
exit=0
$ adb shell 'settings put system accelerometer_rotation 0'
exit=0
$ adb shell 'settings put system user_rotation 0'
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system accelerometer_rotation'
0
exit=0
$ adb shell 'settings get system user_rotation'
0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'rm -f /data/local/tmp/m5h.NWjRFi5u/fps-overlay /data/local/tmp/m5h.NWjRFi5u/compat /data/local/tmp/m5h.NWjRFi5u/measure.sh /data/local/tmp/m5h.NWjRFi5u/session.log /data/local/tmp/m5h.NWjRFi5u/fps_overlay.sh /data/local/tmp/m5h.NWjRFi5u/fps_overlay.log /data/local/tmp/m5h.NWjRFi5u/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5h.NWjRFi5u'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
exit=0
```

</details>

### Replayed measurements and final preparation

```text
$ PYTHONPATH=tests python3 -B -c 'from pathlib import Path
from m5g_device import analyze
for source, mode in (("cold2", "cold"), ("soak", "soak")):
    raw = Path("cache/m5g-" + source + ".log").read_text()
    analyze(raw.split("$ adb shell sh ", 1)[1].split("\nexit=0\n", 1)[0], mode, 100)'
ready ms n=20 min=430 median=500 p90=530 p95=550 max=550
first observed live FPS ms n=20 min=460 median=520 p90=560 p95=560 max=570
PASS cold, full live with touch, verified callbacks and SIGTERM
ready ms n=1 min=490 median=490 p90=490 p95=490 max=490
first observed live FPS ms n=1 min=500 median=500 p90=500 p95=500 max=500
soak duration=602.86s CPU ticks=445 hz=100 one-core=0.738% balanced registrations=15
PSS KiB: start=19606 end=1946 min=1436 max=19606
Anon KiB: start=16664 end=1272 min=1052 max=16664
File KiB: start=2930 end=671 min=380 max=2930
Swap KiB: start=0 end=15440 min=0 max=15656
Private dirty KiB: start=17288 end=1244 min=1048 max=17288
FDs: start=26 end=27 min=26 max=27
Threads: start=4 end=4 min=4 max=4
PASS soak, full live with touch, verified callbacks and SIGTERM
exit=0
```

```text
$ python3 -B tests/m5h_device.py prepare
target/m5a-v4 sha256=9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d
target/m5c-v4 sha256=fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97
target/aarch64-linux-android/release/fps-overlay sha256=155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0
$ ./scripts/build_compat_probe.sh target/m5a-v4 target/tmp5o9mkw6c/baseline
== readelf -d target/tmp5o9mkw6c/baseline
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 62K Dec 23 21:31 target/tmp5o9mkw6c/baseline
exit=0
$ ./scripts/build_compat_probe.sh target/aarch64-linux-android/release/fps-overlay target/tmp5o9mkw6c/package
== readelf -d target/tmp5o9mkw6c/package
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 45K Dec 23 21:31 target/tmp5o9mkw6c/package
exit=0
$ ./scripts/build_compat_probe.sh target/backends/libfps_full_v4.so target/tmp5o9mkw6c/full
== readelf -d target/tmp5o9mkw6c/full
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 56K Dec 23 21:31 target/tmp5o9mkw6c/full
exit=0
$ ./scripts/build_compat_probe.sh target/backends/libfps_draw_v4.so target/tmp5o9mkw6c/draw
== readelf -d target/tmp5o9mkw6c/draw
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 43K Dec 23 21:31 target/tmp5o9mkw6c/draw
exit=0
PASS pinned M5a and M5g artifacts, package components and passive probe builds
exit=0
```

```text
$ adb devices -l
List of devices attached
emulator-5554          device product:X6873-OP model:Infinix_X6873 device:Infinix-X6873 transport_id:1

exit=0
```

```text
$ sha256sum target/m5a-v4 target/m5c-v4 target/aarch64-linux-android/release/fps-overlay target/m5f-v4
9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d  target/m5a-v4
fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97  target/m5c-v4
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  target/aarch64-linux-android/release/fps-overlay
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  target/m5f-v4
exit=0
```

```text
$ adb devices -l
List of devices attached
emulator-5554          device product:X6873-OP model:Infinix_X6873 device:Infinix-X6873 transport_id:1

exit=0
```

## M5h OPPO CPH2819 (2026-12-23)

**Passed December 24, 2026 (Manila).** The unchanged M5g package qualifies
for full live FPS and verified touch on the build below. The results combine
the completed baseline, timed launches, repeated soak and regression stages.
Failed attempts are included below and excluded from the passing counts.
This adds a second SDK 36.0, 4 KiB build. It gives no runtime evidence for
SDK 36.1 or 16 KiB pages. The installed OPPO executable was not replaced.

Target: OPPO A6x CPH2819, ColorOS 16.0.5, Android 16 SDK 36.0,
`OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys`,
ARM64, 4096-byte pages, 720×1570, 320 dpi. All OPPO commands ran as ADB
shell (UID 2000, SELinux enforcing). Termux UID 10316 on the Infinix was
the host; only the temporary USB server on port 5167 needed host su. Tests
used private staging directories. The installed OPPO executable could not be
read by shell and was left in place. The USB run stopped for charging after
seven samples; exit 1 is intentional and the run does not qualify. A malformed
host preflight command failed before any device call and was corrected below.
The wireless run used a fresh baseline and the same binaries.

Raw logs: cache/m5h-otg-*.log and cache/m5h-wifi-*.log. Commands below ran
from the project root on December 23–24, 2026 (Manila). Nested adb commands use
the ANDROID_SERIAL printed by the runner. Negative cleanup checks expect exit
1 for no match. No full screenshots were saved.

The [original v4 report](../m5a-oppo.json) matched across USB, wireless baseline
and wireless qualification. The 268 original, 115 launcher, 189 full and 70
draw imports were inspected independently. All four reports agreed on library
build IDs for shared providers and method codes: 137/138 for task FPS, 46/47
for stack registration, 31 for focus, 1/23/11 for callbacks. The Infinix uses
138/139 for task FPS. The first Settings return went back one menu instead of
returning to the launcher; Home restored task 8652. The harness now uses Home
when the original task was a home task and waits for live samples by PID and
task. ColorOS repeats its dispatcher dump; two identical channel lines in a
sample represent one connection. Different IDs or statuses fail the check.

All 20 fresh launches of the M5g release reached full mode, attached the
ColorOS layout (pointer base 168), delivered live FPS and stopped cleanly.
Ready time in ms: 780 minimum, 1010 median, 1420 p90, 1640 p95, 3560 maximum.
First observed live FPS: 790, 1045, 1670, 1720, 3600 ms respectively. As on
Infinix, timings come from device uptime and log polling with warm OS caches.
The subsequent adb command disconnected after one sample (exit 255); its
device log confirmed orderly teardown. The staging files were removed after
reconnecting. The repeat saved its output and exit code on the OPPO.

### OPPO live results

The two full runs used the same phone, firmware, shell permissions and 100 Hz
process clock. SHA-256 of the M5g package:
`155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0`.

| Measurement | [Original M5a v4](#oppo-m5a-v4-live-baseline-over-wi-fi) | [M5g package](#oppo-packaged-live-soak-saved-on-the-phone) |
|---|---|---|
| Duration | 605.79 s | 605.24 s |
| Process CPU, % of one core | 365 ticks, 0.603% | 457 ticks, 0.755% |
| PSS, KiB (first → last) | 16,388 → 1,387 | 16,541 → 1,258 |
| SwapPss, KiB | 0 → 12,384 | 0 → 12,504 |
| FDs / threads | 18 / 3 → 4 | 18 → 19 / 4 |
| FPS registrations / removals | 15 / 15 | 11 / 11 |
| Presentations / skips | 270 / 0 | 470 / 0 |

Both runs saw responsive input at all 11 samples and exited cleanly on SIGTERM.
The package reached 19 FDs by the third sample and stayed there. Neither run
showed sustained increases in PSS or thread count. SwapPss rose as pages left
the resident set. The foreground workloads differed (168 vs 400 FPS changes),
so these measurements cannot isolate packaging overhead or battery impact.
The original binary's single startup observation (620 ms ready, 3070 ms to a
live sample) is not a distribution to compare against the 20 packaged starts.

### OPPO interactive checks

The [first regression](#oppo-visuals-task-switches-rotation-and-first-stress-attempt)
passed live SIGKILL and restart, circle, no-label, decimal, color, stats, an
unwritable state location and ten Settings/Home switches. Each of the eleven
registrations started with a fresh sample and matching average, min and max.
The saved portrait drag restored at (240,500). Rotation clamped the 448×112
pill to (40,608), and a fresh landscape launch dragged to (1002,400). The
masked RGB of the M5c static reference, M5g portrait, full landscape and
draw-only landscape all hashed to
`50398d79329e4f8de9754f74e9789d9245397bad159dab8a832cc8c96214035b`.
The harness uses M5c here because M5a can replace fixed text with live FPS.
Rotation policy, rotation lock and both system rotation settings were restored.

The two-second full stress run reached its final blue frame and the device
command exited 0. The final maps read then found no process. The harness
exited 1; this run does not count. The repeat holds each frame for four
seconds to allow wireless screen capture, FD, PSS and library checks to finish.
Only the test timing changed. Static input checks wait for the expected PID's
event loop and, where applicable, confirmation that the old target was removed.

### OPPO stress and recovery

Full and draw-only each passed 20 × 60 on the unchanged M5g binary. Every
cycle detached and drained, and the first and final blue frames were verified.
The burst retry counts (1,138 full, 1,143 draw) count attempts while buffers
were busy. All 2,400 requested presentations succeeded. Neither ART nor
android_runtime appeared in the sampled process maps.

| Cycle | Full FDs | Full PSS (KiB) | Draw FDs | Draw PSS (KiB) |
|---|---|---|---|---|
| 1 | 19 | 15,887 | 18 | 15,888 |
| 5 | 19 | 15,951 | 18 | 15,956 |
| 10 | 19 | 16,017 | 18 | 16,020 |
| 15 | 19 | 16,085 | 18 | 16,529 |
| 20 | 19 | 16,153 | 18 | 16,597 |

PSS grew by 266 KiB in full mode and 709 KiB in draw-only. Both are below
the 2 MiB tolerance; draw-only RSS rose by just 264 KiB (26,604 → 26,868).

The [routing and downgrade tests](#oppo-repeated-stress-touch-routing-input-failures-and-first-update-attempt)
confirmed the lower native window received a tap 5 px beyond the right edge,
outside drags and input after SIGKILL. CANCEL saved the final position. Both
forced ELF and Parcel trials supported dragging. Invalid motion, disconnect,
blocked acknowledgement and mismatched bounds each removed the old channel
before draw-only fallback. Unconfirmed cleanup stopped graphics instead.

The first update simulation ended with one presentation, no live sample on
idle Home and a clean exit in eight seconds. It failed the live assertion and
does not count. The retry uses the background launcher, checks the PID and
waits for a sample. If Home is idle a brief Settings round trip can trigger a
fresh frame; the harness requires a sample from the original task on return.
This is disabled when counting task switches.

The [repeat and all seven startup cases](#oppo-provider-update-rollback-and-seven-startup-failures)
passed. Changing a private test provider, then rolling it back (ABI 1 → 2 → 1),
selected full → draw-only → full without changing the fixture executable, SDK
or fingerprint. No system library changed. Missing input symbol, unavailable
service, incompatible table, probe crash and timeout each recovered to live
draw-only. Missing graphics and failed first presentation switched to live
terminal output. Stopping during a stalled probe also released its resources.

The [extended draw-only check](#oppo-draw-only-layer-recreation-samples) ran
180 layer lifetimes of three frames each with no post-burst hold. All 180
detached and drained. Samples were asynchronous during setup and teardown,
so compare the low points rather than the final sample to a settled layer.
Minimum anonymous PSS per 30 completed layers: 2,608, 2,704, 2,744, 2,784,
2,808 and 2,844 KiB. The 236 KiB drift is small but does not establish a
plateau. This is a different workload from the live overlay.

In the [single-layer control](#oppo-one-layer-with-3000-submissions-and-final-cleanup),
all 3,000 draw-only submissions completed. Anonymous PSS began at 13,204 KiB
and stayed between 13,516 and 13,520 KiB for the last 26 of 52 samples
(23.11 seconds). File PSS was 2,773 KiB and SwapPss zero throughout that
interval. No continuing rise was evident on one layer. Track recreation
separately if repeated layer replacement becomes a production workload.
Final checks verified the original Home task, lock 0, default rotation policy,
both rotation settings at 0 and a 1,800,000 ms screen timeout. No test process,
input entry, layer or private staging directory remained.

### USB setup and interrupted OPPO baseline

```text
$ adb devices -l
List of devices attached
emulator-5554          device product:X6873-OP model:Infinix_X6873 device:Infinix-X6873 transport_id:1

exit=0
```

```text
$ su -p -c id
uid=0(root) gid=0(root) groups=0(root) context=u:r:ksu:s0
exit=0
```

```text
$ adb -s emulator-5554 shell 'dumpsys usb | grep -A22 "host_manager={"'
  host_manager={
    devices={
      name=/dev/bus/usb/001/005
      vendor_id=8921
      product_id=10089
      class=0
      subclass=0
      protocol=0
      manufacturer_name=OPPO
      product_name=OPPO A6x
      version=5.15
      serial_number=OPPO_USB
      configurations={
        id=1
        name=adb
        attributes=128
        max_power=500
        interfaces={
          id=0
          alternate_settings=0
          name=ADB Interface
          class=255
          subclass=66
exit=0
```

```text
$ python3 -c 'import socket; s = socket.socket(); s.bind(("127.0.0.1",5167)); print("port free")'
port free
exit=0
```

```text
$ su -p -c '/data/data/com.termux/files/usr/bin/adb -P 5167 --one-device OPPO_USB start-server'
* daemon not running; starting now at tcp:5167
* daemon started successfully
exit=0
```

```text
$ adb -P 5167 devices -l
List of devices attached
OPPO_USB               device usb:1-1.3 product:CPH2819 model:CPH2819 device:OP62A3L1 transport_id:2
emulator-5554          device product:X6873-OP model:Infinix_X6873 device:Infinix-X6873 transport_id:1

exit=0
```

```text
$ ANDROID_ADB_SERVER_PORT=5167 adb devices -l
List of devices attached
OPPO_USB               device usb:1-1.3 product:CPH2819 model:CPH2819 device:OP62A3L1 transport_id:2
emulator-5554          device product:X6873-OP model:Infinix_X6873 device:Infinix-X6873 transport_id:1

exit=0
```

```text
$ adb -P 5167 server-status
usb_backend: NATIVE
mdns_backend: LIBADBMDNS
version: "37.0.0p1"
build: "android-tools"
executable_absolute_path: "/data/data/com.termux/files/usr/bin/adb"
log_absolute_path: "/data/data/com.termux/files/usr/tmp/adb.0.log"
os: "Linux 6.1.157-android14-11-ga8b0b542991e-ab15601211 (aarch64)"
trace_level: ""
burst_mode: false
mdns_enabled: true
keystore_path: "/data/data/com.termux/files/home/.android/adbkey"
known_hosts_path: "/data/data/com.termux/files/home/.android/adb_known_hosts.pb"
exit=0
```

```text
$ ANDROID_ADB_SERVER_PORT=5167 ANDROID_SERIAL=OPPO_USB PYTHONPATH=tests python3 -B -c 'from m5c_device import shell, adb
from m5g_device import focus
from m5d_device import cleanup
assert adb("get-serialno") == "OPPO_USB"
for cmd in ("id", "getenforce", "getprop ro.build.fingerprint", "getprop ro.build.version.sdk_full", "getconf PAGE_SIZE", "getconf CLK_TCK", "wm size", "wm density", "cmd window user-rotation", "cmd window fixed-to-user-rotation", "settings get system accelerometer_rotation", "settings get system user_rotation", "settings get system screen_off_timeout", "dumpsys power | grep mWakefulness=", "dumpsys window policy | grep -E "mShowingLockscreen|mKeyguardShowing|isStatusBarKeyguard|showing=|inputRestricted=" | head -8"):
    shell(cmd)
cleanup()
focus()'
  File "<string>", line 5
    for cmd in ("id", "getenforce", "getprop ro.build.fingerprint", "getprop ro.build.version.sdk_full", "getconf PAGE_SIZE", "getconf CLK_TCK", "wm size", "wm density", "cmd window user-rotation", "cmd window fixed-to-user-rotation", "settings get system accelerometer_rotation", "settings get system user_rotation", "settings get system screen_off_timeout", "dumpsys power | grep mWakefulness=", "dumpsys window policy | grep -E "mShowingLockscreen|mKeyguardShowing|isStatusBarKeyguard|showing=|inputRestricted=" | head -8"):
                                                                                                                                                                                                                                                                                                                                                                                                              ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
SyntaxError: invalid syntax. Perhaps you forgot a comma?
exit=1
```

<details>
<summary>Transcript 4 · 71 lines</summary>

```text
$ ANDROID_ADB_SERVER_PORT=5167 ANDROID_SERIAL=OPPO_USB PYTHONPATH=tests python3 -B -c 'from m5c_device import shell, adb
from m5g_device import focus
from m5d_device import cleanup
assert adb("get-serialno") == "OPPO_USB"
for cmd in ("id", "getenforce", "getprop ro.build.fingerprint", "getprop ro.build.version.sdk_full", "getconf PAGE_SIZE", "getconf CLK_TCK", "wm size", "wm density", "cmd window user-rotation", "cmd window fixed-to-user-rotation", "settings get system accelerometer_rotation", "settings get system user_rotation", "settings get system screen_off_timeout", "dumpsys power | grep mWakefulness=", "dumpsys window policy | grep -e showing= -e inputRestricted= -e mShowingLockscreen -e isStatusBarKeyguard | head -8"):
    shell(cmd)
cleanup()
focus()'
$ adb get-serialno
OPPO_USB
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system accelerometer_rotation'
0
exit=0
$ adb shell 'settings get system user_rotation'
0
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'dumpsys power | grep mWakefulness='
  mWakefulness=Awake
exit=0
$ adb shell 'dumpsys window policy | grep -e showing= -e inputRestricted= -e mShowingLockscreen -e isStatusBarKeyguard | head -8'
      showing=false
      inputRestricted=false
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
exit=0
```

</details>

```text
$ sha256sum target/m5a-v4 target/m5c-v4 target/aarch64-linux-android/release/fps-overlay target/m5f-v4
9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d  target/m5a-v4
fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97  target/m5c-v4
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  target/aarch64-linux-android/release/fps-overlay
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  target/m5f-v4
exit=0
```

```text
$ adb -P 5167 -s OPPO_USB shell 'dumpsys power | grep -E "mWakefulness=|mLastUserActivityTime=|mStayOn=|mScreenOffTimeoutSetting=|mScreenOffTimeoutOverrideFromWindowManager=|mLastWakeTime="'
  mWakefulness=Awake
  mStayOn=false
  mLastWakeTime=86629376 (103686 ms ago)
  mScreenOffTimeoutSetting=1800000
exit=0
```

```text
$ adb -P 5167 -s OPPO_USB shell 'if [ -f /data/local/tmp/fps-overlay ]; then sha256sum /data/local/tmp/fps-overlay; else echo no-installed-overlay; fi'
sha256sum: /data/local/tmp/fps-overlay: Permission denied
exit=1
```

```text
$ adb -P 5167 -s OPPO_USB shell 'dumpsys input | grep -nE "Input Dispatcher State:|DispatchEnabled:|DispatchFrozen:|^ +Windows:|^ +Connections:|^ +RecentQueue:|fps_overlay|^DUMP TIMEOUT|^Permission Denial|^SecurityException"'
438:Input Dispatcher State:
439:  DispatchEnabled: true
440:  DispatchFrozen: false
456:    Windows:
457:      0: name=fps_overlay, id=11187, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=30465, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531e8b140, touchOcclusionMode=BLOCK_UNTRUSTED
538:  Connections:
553:    199: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
556:  RecentQueue: length=10
621:  DispatchEnabled: true
622:  DispatchFrozen: false
637:    Windows:
733:  Connections:
757:  RecentQueue: length=10
1262:Input Dispatcher State:
1263:  DispatchEnabled: true
1264:  DispatchFrozen: false
1280:    Windows:
1281:      0: name=fps_overlay, id=11187, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=30465, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531e8b140, touchOcclusionMode=BLOCK_UNTRUSTED
1362:  Connections:
1377:    199: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
1380:  RecentQueue: length=10
1445:  DispatchEnabled: true
1446:  DispatchFrozen: false
1461:    Windows:
1557:  Connections:
1581:  RecentQueue: length=10
exit=0
```

```text
$ adb -P 5167 -s OPPO_USB shell 'grep -E "^(input attached|display=|density=|mode=|event loop|WARN|font=|FPS callback registered|stack listener registered)" /data/local/tmp/m5h.95hWupI4/session.log'
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
input attached fd=15 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168)
stack listener registered
FPS callback registered task=8652
event loop hold=700s input=true
exit=0
```

<details>
<summary>Transcript 5 · 233 lines</summary>

```text
$ ANDROID_ADB_SERVER_PORT=5167 python3 -B tests/m5h_device.py qualify --serial OPPO_USB
ANDROID_SERIAL=OPPO_USB
$ adb get-serialno
OPPO_USB
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
target/m5a-v4 sha256=9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d
target/m5c-v4 sha256=fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97
target/aarch64-linux-android/release/fps-overlay sha256=155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0
$ ./scripts/build_compat_probe.sh target/m5a-v4 target/tmp8srm566j/baseline
== readelf -d target/tmp8srm566j/baseline
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 62K Dec 23 21:54 target/tmp8srm566j/baseline
exit=0
$ ./scripts/build_compat_probe.sh target/aarch64-linux-android/release/fps-overlay target/tmp8srm566j/package
== readelf -d target/tmp8srm566j/package
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 45K Dec 23 21:54 target/tmp8srm566j/package
exit=0
$ ./scripts/build_compat_probe.sh target/backends/libfps_full_v4.so target/tmp8srm566j/full
== readelf -d target/tmp8srm566j/full
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 56K Dec 23 21:54 target/tmp8srm566j/full
exit=0
$ ./scripts/build_compat_probe.sh target/backends/libfps_draw_v4.so target/tmp8srm566j/draw
== readelf -d target/tmp8srm566j/draw
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 43K Dec 23 21:54 target/tmp8srm566j/draw
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5h.XXXXXXXX'
/data/local/tmp/m5h.95hWupI4
exit=0
$ adb push target/tmp8srm566j/baseline /data/local/tmp/m5h.95hWupI4/compat
target/tmp8srm566j/baseline: 1 file pushed, 0 skipped. 49.5 MB/s (63296 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.95hWupI4/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.95hWupI4/compat'
0c46b6bf78a92c1764dfa5c7fc6bf1d23f8f3ee8fd9e0a72f9b20457cb19b28e  /data/local/tmp/m5h.95hWupI4/compat
exit=0
$ adb shell '/data/local/tmp/m5h.95hWupI4/compat --json'
{"schema":2,"artifact_sha256":"9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":137,"win_unregister_fps":138,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libgui.so":{"build_id":"cab2b4078e2f4e0db0f587aebbaf239a","status":"ok"},"libbinder.so":{"build_id":"19f9b525e2efaba1d4aff0199349d39a","status":"ok"},"libutils.so":{"build_id":"cd6fe1a2f106f83ac0868f825dfc8390","status":"ok"},"libnativewindow.so":{"build_id":"6760cfc370e3c9b0a83267824c78daf9","status":"ok"},"libc++.so":{"build_id":"ada37e5198285720b02f7d77fd27626c7782fe29","status":"ok"},"libbinder_ndk.so":{"build_id":"92da4dc65b8f8a94f002a391b1f61a12","status":"ok"},"libdl.so":{"build_id":"43fbeee54f5d910fe337ef16874d60b6","status":"ok"},"libc.so":{"build_id":"03b0f49ee59d29e101fda306419c8be7","status":"ok"}},"imports":[{"name":"AHardwareBuffer_allocate","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_describe","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_lock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_release","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_unlock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AIBinder_Class_define","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_associateClass","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_decStrong","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_getUserData","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_new","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_prepareTransaction","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_transact","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataPosition","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataSize","version":"LIBBINDER_NDK31","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readBool","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readFloat","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readStatusHeader","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_setDataPosition","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeStrongBinder","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AServiceManager_getService","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_getExceptionCode","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"_ZN7android10IInterfaceC2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android12ProcessState15startThreadPoolEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android12ProcessState27setThreadPoolMaxThreadCountEm","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android12ProcessState4selfEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android14sp_report_raceEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android21SurfaceComposerClient10getDefaultEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction11setPositionERKNS_2spINS_14SurfaceControlEEEff","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction11unsetBufferERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction12setDataspaceERKNS_2spINS_14SurfaceControlEEENS_8hardware8graphics6common4V1_29DataspaceE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction13setBufferCropERKNS_2spINS_14SurfaceControlEEERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction18setInputWindowInfoERKNS_2spINS_14SurfaceControlEEENS2_INS_3gui16WindowInfoHandleEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4hideERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4showERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5applyEbb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5clearEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction8setLayerERKNS_2spINS_14SurfaceControlEEEi","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction9setBufferERKNS_2spINS_14SurfaceControlEEERKNS2_INS_13GraphicBufferEEERKNSt3__18optionalINS2_INS_5FenceEEEEERKNSC_ImEEjNSB_8functionIFvRKNS_17ReleaseCallbackIdERKSE_NSC_IjEEEEEl","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11TransactionC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient13createSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient15getDisplayStateERKNS_2spINS_7IBinderEEEPNS_2ui12DisplayStateE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient21getPhysicalDisplayIdsEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient23getPhysicalDisplayTokenENS_17PhysicalDisplayIdE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21defaultServiceManagerEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android2os20ParcelFileDescriptorC1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android2os20ParcelFileDescriptorD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android32AHardwareBuffer_to_GraphicBufferEP15AHardwareBuffer","version":"LIBNATIVEWINDOW_PLATFORM","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android3gui10WindowInfo14setInputConfigENS_3ftl5FlagsINS1_11InputConfigEEEb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui10WindowInfo18addTouchableRegionERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui13LayerMetadataC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui16WindowInfoHandle14readFromParcelEPKNS_6ParcelE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui16WindowInfoHandleC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android6Parcel10writeInt32Ei","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel10writeInt64El","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel13markForBinderERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel15writeParcelableERKNS_10ParcelableE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel16writeUtf8AsUtf16ERKNSt3__112basic_stringIcNS1_11char_traitsIcEENS1_9allocatorIcEEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel17writeStrongBinderERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel19writeInterfaceTokenERKNS_8String16E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6ParcelC1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6ParcelD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status14readFromParcelERKNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status14setFromStatusTEi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status17fromExceptionCodeEi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder10onTransactEjRKNS_6ParcelEPS1_j","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder10pingBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder11linkToDeathERKNS_2spINS_7IBinder14DeathRecipientEEEPvj","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder11localBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder12attachObjectEPKvPvS3_PFvS2_S3_S3_E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder12detachObjectEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder13unlinkToDeathERKNS_2wpINS_7IBinder14DeathRecipientEEEPvjPS4_","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder4dumpEiRKNS_6VectorINS_8String16EEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder8transactEjRKNS_6ParcelEPS1_j","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderC2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder11localBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder12remoteBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder19queryLocalInterfaceERKNS_8String16E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7RefBase10onFirstRefEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase13onLastWeakRefEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase15onLastStrongRefEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase20onIncStrongAttemptedEjPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBaseC2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBaseD2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1EPKc","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1ERKS0_","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16C1EPKDs","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16C1ERKS0_","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16D2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8internal9Stability19markCompilationUnitEPNS_7IBinderE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase10onFirstRefEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase15onLastStrongRefEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase20onIncStrongAttemptedEjPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseC2ERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android3gui16WindowInfoHandle13writeToParcelEPNS_6ParcelE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZNK7android6Parcel12dataPositionEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel14checkInterfaceEPNS_7IBinderE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel14readParcelableEPNS_10ParcelableE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel15setDataPositionEm","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel16readStrongBinderEPNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel17readUtf8FromUtf16EPNSt3__112basic_stringIcNS1_11char_traitsIcEENS1_9allocatorIcEEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel24readNullableStrongBinderEPNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel4dataEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel8dataSizeEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel9readInt32EPi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel9readInt64EPl","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6binder6Status13writeToParcelEPNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6binder6Status15writeOverParcelEPNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder10findObjectEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder13isBinderAliveEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder22getInterfaceDescriptorEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7IBinder13checkSubclassEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7RefBase22incStrongRequireStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9decStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9incStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android8String164sizeEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNKSt3__119__shared_weak_count13__get_deleterERKSt9type_info","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt11logic_errorC2EPKc","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt12length_errorD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__111__call_onceERVmPvPFvS2_E","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_count14__release_weakEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_countD2Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex4lockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex6unlockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutexD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZSt9terminatev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN10__cxxabiv117__class_type_infoE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN10__cxxabiv120__si_class_type_infoE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN7android3gui13LayerMetadataE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZTVSt12length_error","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTv0_n24_N7android10IInterfaceD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android10IInterfaceD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7BBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7BBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7IBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7IBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android9BpRefBaseD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android9BpRefBaseD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n32_N7android9BpRefBase10onFirstRefEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n40_N7android9BpRefBase15onLastStrongRefEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n48_N7android9BpRefBase20onIncStrongAttemptedEjPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZdlPv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZdlPvm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_Znwm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__assert2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_allocate_exception","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_atexit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_begin_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_end_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_free_exception","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_pure_virtual","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_rethrow","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_thread_atexit_impl","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"__cxa_throw","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__gxx_personality_v0","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__libc_init","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__stack_chk_fail","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"_exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"calloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chdir","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chroot","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_gettime","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_nanosleep","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"close","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dup","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dup2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"environ","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"eventfd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"execvp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fchmod","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fclose","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fcntl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"flock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fopen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fread","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fseek","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fsync","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"ftell","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getauxval","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getcwd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getenv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getrandom","version":"LIBC_P","weak":true,"status":"found","providers":["libc.so"]},{"name":"gettid","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"getuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lseek64","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memmove","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"mmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"munmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"open","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pipe2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"posix_memalign","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_getspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_create","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_delete","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_lock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_once","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_setspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"read","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"readlink","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realpath","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"recv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"rename","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"rewind","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sched_yield","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"send","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgroups","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setpgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setsid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sigaction","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"signal","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"snprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"stat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strerror_r","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strnlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strzcmp16","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"waitpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"writev","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
report: cache/m5h-oppo-baseline.json
PASS passive m5a-v4: 268 imports, 8 libraries
$ adb push target/tmp8srm566j/package /data/local/tmp/m5h.95hWupI4/compat
target/tmp8srm566j/package: 1 file pushed, 0 skipped. 114.1 MB/s (45680 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.95hWupI4/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.95hWupI4/compat'
9c772da6f0671194c75beea7b998d8dbf207b09d0096f939a998090275a5c0cf  /data/local/tmp/m5h.95hWupI4/compat
exit=0
$ adb shell '/data/local/tmp/m5h.95hWupI4/compat --json'
{"schema":2,"artifact_sha256":"155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":137,"win_unregister_fps":138,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libdl.so":{"build_id":"43fbeee54f5d910fe337ef16874d60b6","status":"ok"},"libbinder_ndk.so":{"build_id":"92da4dc65b8f8a94f002a391b1f61a12","status":"ok"},"libc.so":{"build_id":"03b0f49ee59d29e101fda306419c8be7","status":"ok"}},"imports":[{"name":"AIBinder_Class_define","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_DeathRecipient_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_DeathRecipient_new","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_associateClass","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_decStrong","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_getUserData","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_linkToDeath","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_new","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_prepareTransaction","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_transact","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataPosition","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataSize","version":"LIBBINDER_NDK31","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readFloat","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readStatusHeader","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeStrongBinder","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_getExceptionCode","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"__cxa_thread_atexit_impl","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__libc_init","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"_exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"android_dlopen_ext","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"calloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chdir","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chroot","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_gettime","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_nanosleep","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"close","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlerror","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dup","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dup2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"environ","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"eventfd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"execvp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fchmod","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fcntl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"flock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fsync","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getcwd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getenv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getppid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getrandom","version":"LIBC_P","weak":true,"status":"found","providers":["libc.so"]},{"name":"gettid","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"getuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"kill","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lseek64","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memmove","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"mmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"munmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"open","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pipe2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"posix_memalign","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"prctl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_getspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_create","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_delete","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_lock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_once","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_setspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"read","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"readlink","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realpath","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"recv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"rename","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sched_yield","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"send","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgroups","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setpgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setsid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sigaction","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"signal","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"snprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"stat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strerror_r","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strrchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sysconf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"waitpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"writev","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
report: cache/m5h-oppo-package.json
PASS passive fps-overlay: 115 imports, 3 libraries
$ adb push target/tmp8srm566j/full /data/local/tmp/m5h.95hWupI4/compat
target/tmp8srm566j/full: 1 file pushed, 0 skipped. 132.0 MB/s (56432 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.95hWupI4/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.95hWupI4/compat'
450d97db38d14b555d8fd70973bae92d5426c9cc7b8f25458cad2ebcef532c38  /data/local/tmp/m5h.95hWupI4/compat
exit=0
$ adb shell '/data/local/tmp/m5h.95hWupI4/compat --json'
{"schema":2,"artifact_sha256":"ae1c15b7a1146ef7f212abee671ec7d519c72a2db76b9ec2c43de724221dd90f","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":137,"win_unregister_fps":138,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libgui.so":{"build_id":"cab2b4078e2f4e0db0f587aebbaf239a","status":"ok"},"libbinder.so":{"build_id":"19f9b525e2efaba1d4aff0199349d39a","status":"ok"},"libutils.so":{"build_id":"cd6fe1a2f106f83ac0868f825dfc8390","status":"ok"},"libnativewindow.so":{"build_id":"6760cfc370e3c9b0a83267824c78daf9","status":"ok"},"libc++.so":{"build_id":"ada37e5198285720b02f7d77fd27626c7782fe29","status":"ok"},"libdl.so":{"build_id":"43fbeee54f5d910fe337ef16874d60b6","status":"ok"},"libc.so":{"build_id":"03b0f49ee59d29e101fda306419c8be7","status":"ok"}},"imports":[{"name":"AHardwareBuffer_allocate","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_describe","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_getId","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_lock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_release","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_unlock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android10IInterfaceC2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android14sp_report_raceEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android21SurfaceComposerClient10getDefaultEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction11setPositionERKNS_2spINS_14SurfaceControlEEEff","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction12setDataspaceERKNS_2spINS_14SurfaceControlEEENS_8hardware8graphics6common4V1_29DataspaceE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction13setBufferCropERKNS_2spINS_14SurfaceControlEEERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction18setInputWindowInfoERKNS_2spINS_14SurfaceControlEEENS2_INS_3gui16WindowInfoHandleEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4hideERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4showERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5applyEbb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5clearEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction8setLayerERKNS_2spINS_14SurfaceControlEEEi","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction9setBufferERKNS_2spINS_14SurfaceControlEEERKNS2_INS_13GraphicBufferEEERKNSt3__18optionalINS2_INS_5FenceEEEEERKNSC_ImEEjNSB_8functionIFvRKNS_17ReleaseCallbackIdERKSE_NSC_IjEEEEEl","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11TransactionC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient13createSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient15getDisplayStateERKNS_2spINS_7IBinderEEEPNS_2ui12DisplayStateE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient21getPhysicalDisplayIdsEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient23getPhysicalDisplayTokenENS_17PhysicalDisplayIdE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21defaultServiceManagerEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android2os20ParcelFileDescriptorC1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android2os20ParcelFileDescriptorD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android32AHardwareBuffer_to_GraphicBufferEP15AHardwareBuffer","version":"LIBNATIVEWINDOW_PLATFORM","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android3gui10WindowInfo14setInputConfigENS_3ftl5FlagsINS1_11InputConfigEEEb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui10WindowInfo18addTouchableRegionERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui13LayerMetadataC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui16WindowInfoHandle14readFromParcelEPKNS_6ParcelE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui16WindowInfoHandleC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android6Parcel10writeInt32Ei","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel10writeInt64El","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel13markForBinderERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel15writeParcelableERKNS_10ParcelableE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel16writeUtf8AsUtf16ERKNSt3__112basic_stringIcNS1_11char_traitsIcEENS1_9allocatorIcEEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel17writeStrongBinderERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel19writeInterfaceTokenERKNS_8String16E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6ParcelC1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6ParcelD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status14readFromParcelERKNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status14setFromStatusTEi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status17fromExceptionCodeEi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder10onTransactEjRKNS_6ParcelEPS1_j","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder10pingBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder11linkToDeathERKNS_2spINS_7IBinder14DeathRecipientEEEPvj","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder11localBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder12attachObjectEPKvPvS3_PFvS2_S3_S3_E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder12detachObjectEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder13unlinkToDeathERKNS_2wpINS_7IBinder14DeathRecipientEEEPvjPS4_","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder4dumpEiRKNS_6VectorINS_8String16EEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder8transactEjRKNS_6ParcelEPS1_j","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderC2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder11localBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder12remoteBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder19queryLocalInterfaceERKNS_8String16E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7RefBase10onFirstRefEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase13onLastWeakRefEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase15onLastStrongRefEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase20onIncStrongAttemptedEjPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBaseC2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBaseD2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1EPKc","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1ERKS0_","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16C1EPKDs","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16C1ERKS0_","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16D2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8internal9Stability19markCompilationUnitEPNS_7IBinderE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase10onFirstRefEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase15onLastStrongRefEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase20onIncStrongAttemptedEjPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseC2ERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android3gui16WindowInfoHandle13writeToParcelEPNS_6ParcelE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZNK7android6Parcel12dataPositionEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel14checkInterfaceEPNS_7IBinderE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel14readParcelableEPNS_10ParcelableE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel15setDataPositionEm","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel16readStrongBinderEPNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel17readUtf8FromUtf16EPNSt3__112basic_stringIcNS1_11char_traitsIcEENS1_9allocatorIcEEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel24readNullableStrongBinderEPNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel4dataEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel8dataSizeEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel9readInt32EPi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel9readInt64EPl","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6binder6Status13writeToParcelEPNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6binder6Status15writeOverParcelEPNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder10findObjectEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder13isBinderAliveEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder22getInterfaceDescriptorEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7IBinder13checkSubclassEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7RefBase22incStrongRequireStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9decStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9incStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android8String164sizeEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNKSt3__119__shared_weak_count13__get_deleterERKSt9type_info","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt11logic_errorC2EPKc","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt12length_errorD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__111this_thread9sleep_forERKNS_6chrono8durationIxNS_5ratioILl1ELl1000000000EEEEE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_count14__release_weakEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_countD2Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex4lockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex6unlockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutexD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__16chrono12steady_clock3nowEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZSt9terminatev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN10__cxxabiv117__class_type_infoE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN10__cxxabiv120__si_class_type_infoE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN7android3gui13LayerMetadataE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZTVSt12length_error","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTv0_n24_N7android10IInterfaceD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android10IInterfaceD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7BBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7BBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7IBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7IBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android9BpRefBaseD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android9BpRefBaseD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n32_N7android9BpRefBase10onFirstRefEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n40_N7android9BpRefBase15onLastStrongRefEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n48_N7android9BpRefBase20onIncStrongAttemptedEjPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZdlPv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZdlPvm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_Znwm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__assert2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_allocate_exception","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_atexit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_begin_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_end_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_finalize","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_free_exception","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_pure_virtual","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_rethrow","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_throw","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__gxx_personality_v0","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__register_atfork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlclose","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"fclose","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fcntl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fopen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fread","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fseek","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"ftell","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getauxval","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getpeername","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getsockopt","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memfd_create","version":"LIBC_R","weak":true,"status":"found","providers":["libc.so"]},{"name":"memmove","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"rewind","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strnlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strzcmp16","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
report: cache/m5h-oppo-full.json
PASS passive libfps_full_v4.so: 189 imports, 7 libraries
$ adb push target/tmp8srm566j/draw /data/local/tmp/m5h.95hWupI4/compat
target/tmp8srm566j/draw: 1 file pushed, 0 skipped. 61.9 MB/s (43536 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.95hWupI4/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.95hWupI4/compat'
265149aae9d80fa65dcda189ae7605b5a5319b4e1f022eb5e38efcbff4867e44  /data/local/tmp/m5h.95hWupI4/compat
exit=0
$ adb shell '/data/local/tmp/m5h.95hWupI4/compat --json'
{"schema":2,"artifact_sha256":"2c6bfdd4f91d47f2d3e230e666a87056d8fee22fe2177f7a81178a95e4c3409b","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":137,"win_unregister_fps":138,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libgui.so":{"build_id":"cab2b4078e2f4e0db0f587aebbaf239a","status":"ok"},"libutils.so":{"build_id":"cd6fe1a2f106f83ac0868f825dfc8390","status":"ok"},"libnativewindow.so":{"build_id":"6760cfc370e3c9b0a83267824c78daf9","status":"ok"},"libc++.so":{"build_id":"ada37e5198285720b02f7d77fd27626c7782fe29","status":"ok"},"libdl.so":{"build_id":"43fbeee54f5d910fe337ef16874d60b6","status":"ok"},"libc.so":{"build_id":"03b0f49ee59d29e101fda306419c8be7","status":"ok"}},"imports":[{"name":"AHardwareBuffer_allocate","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_describe","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_getId","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_lock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_release","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_unlock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android14sp_report_raceEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android21SurfaceComposerClient10getDefaultEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction11setPositionERKNS_2spINS_14SurfaceControlEEEff","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction12setDataspaceERKNS_2spINS_14SurfaceControlEEENS_8hardware8graphics6common4V1_29DataspaceE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction13setBufferCropERKNS_2spINS_14SurfaceControlEEERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4hideERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4showERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5applyEbb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5clearEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction8setLayerERKNS_2spINS_14SurfaceControlEEEi","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction9setBufferERKNS_2spINS_14SurfaceControlEEERKNS2_INS_13GraphicBufferEEERKNSt3__18optionalINS2_INS_5FenceEEEEERKNSC_ImEEjNSB_8functionIFvRKNS_17ReleaseCallbackIdERKSE_NSC_IjEEEEEl","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11TransactionC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient13createSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient15getDisplayStateERKNS_2spINS_7IBinderEEEPNS_2ui12DisplayStateE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient21getPhysicalDisplayIdsEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient23getPhysicalDisplayTokenENS_17PhysicalDisplayIdE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android32AHardwareBuffer_to_GraphicBufferEP15AHardwareBuffer","version":"LIBNATIVEWINDOW_PLATFORM","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android3gui13LayerMetadataC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android7String8C1EPKc","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9decStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9incStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNKSt3__119__shared_weak_count13__get_deleterERKSt9type_info","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__111this_thread9sleep_forERKNS_6chrono8durationIxNS_5ratioILl1ELl1000000000EEEEE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_count14__release_weakEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_countD2Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex4lockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex6unlockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutexD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__16chrono12steady_clock3nowEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZSt9terminatev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN7android3gui13LayerMetadataE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZdlPvm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_Znwm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_atexit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_begin_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_end_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_finalize","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__gxx_personality_v0","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__register_atfork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlclose","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getauxval","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memfd_create","version":"LIBC_R","weak":true,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
report: cache/m5h-oppo-draw.json
PASS passive libfps_draw_v4.so: 70 imports, 6 libraries
Resolved methods: {'win_register_fps': 137, 'win_unregister_fps': 138, 'atm_register_stack': 46, 'atm_unregister_stack': 47, 'atm_get_focused': 31, 'cb_fps_reported': 1, 'cb_focus_changed': 23, 'cb_moved_to_front': 11}
M5a original v4 baseline
$ adb push target/m5a-v4 /data/local/tmp/m5h.95hWupI4/fps-overlay
target/m5a-v4: 1 file pushed, 0 skipped. 200.8 MB/s (969792 bytes in 0.005s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.95hWupI4/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.95hWupI4/fps-overlay'
9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d  /data/local/tmp/m5h.95hWupI4/fps-overlay
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb push tests/m5g_measure.sh /data/local/tmp/m5h.95hWupI4/measure.sh
tests/m5g_measure.sh: 1 file pushed, 0 skipped. 7.1 MB/s (3315 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.95hWupI4/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.95hWupI4/measure.sh'
0ea1856bd8e1208506b2a60a560020759a69f4edf5e048519c9cf9848b2e753e  /data/local/tmp/m5h.95hWupI4/measure.sh
exit=0
$ adb shell sh /data/local/tmp/m5h.95hWupI4/measure.sh soak
launch 1 pid=30465 start=125813.39 ready=125813.82 first=125817.46
sample uptime_s Pss_kB Anon_kB File_kB SwapPss_kB PrivateDirty_kB FDs threads user_ticks system_ticks
sample 125817.46 16312 13164 3142 0 13164 17 3 6 13
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    199: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    199: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=Some(8652) fps=3 samples=1
sample 125877.81 16316 13168 3142 0 13168 17 3 13 28
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    199: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    199: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=Some(8652) fps=0 samples=13
sample 125938.14 16589 13448 3134 0 13448 17 4 69 151
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    199: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    199: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=Some(8652) fps=40 samples=49
sample 125998.48 3190 936 2247 12512 940 17 4 73 165
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    199: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    199: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=Some(8652) fps=40 samples=49
sample 126058.91 2413 980 1430 12496 972 17 4 87 190
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    199: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    199: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=Some(8652) fps=1 samples=91
sample 126119.30 2342 944 1396 12532 936 17 4 93 207
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    199: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    199: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=Some(8652) fps=0 samples=103
sample 126179.64 2254 872 1379 12608 864 17 4 102 226
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    199: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    199: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=Some(8652) fps=120 samples=140
Terminated
exit=1
$ adb shell 'rm -f /data/local/tmp/m5h.95hWupI4/fps-overlay /data/local/tmp/m5h.95hWupI4/compat /data/local/tmp/m5h.95hWupI4/measure.sh /data/local/tmp/m5h.95hWupI4/session.log /data/local/tmp/m5h.95hWupI4/fps_overlay.sh /data/local/tmp/m5h.95hWupI4/fps_overlay.log /data/local/tmp/m5h.95hWupI4/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5h.95hWupI4'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5h_device.py", line 199, in <module>
    page = profile.preflight()
    ^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5h_device.py", line 193, in main
    if not args.serial:
            ^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5h_device.py", line 129, in compare
    directory = shell('mktemp -d /data/local/tmp/m5h.XXXXXXXX')
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5g_device.py", line 108, in measure
    ticks = int(shell('getconf CLK_TCK'))
               ^^^^^^^
AssertionError
exit=1
```

</details>

### Wireless OPPO preflight, task switch and harness checks

```text
$ ANDROID_SERIAL=OPPO_WIFI_1 PYTHONPATH=tests python3 -B - <<'PY'
from m5g_device import focus, shell
for cmd in ('getprop ro.serialno', 'dumpsys power | grep mWakefulness=', 'dumpsys battery | grep -E "^  (AC powered|USB powered|Wireless powered|status|level|scale):"', 'cmd window user-rotation', 'cmd window fixed-to-user-rotation', 'settings get system accelerometer_rotation', 'settings get system user_rotation', 'settings get system screen_off_timeout'):
    shell(cmd)
original, settings = focus()
shell(f"dumpsys activity activities | awk '/ #{original} type=home / {{found=1}} END {{print found+0}}'")
PY
$ adb shell 'getprop ro.serialno'
OPPO_USB
exit=0
$ adb shell 'dumpsys power | grep mWakefulness='
  mWakefulness=Awake
exit=0
$ adb shell 'dumpsys battery | grep -E "^  (AC powered|USB powered|Wireless powered|status|level|scale):"'
  AC powered: false
  USB powered: false
  Wireless powered: false
  status: 3
  level: 26
  scale: 100
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system accelerometer_rotation'
0
exit=0
$ adb shell 'settings get system user_rotation'
0
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8670 other
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/ #8670 type=home / {found=1} END {print found+0}'"'"''
0
exit=0
exit=0
```

```text
$ ANDROID_SERIAL=OPPO_WIFI_1 PYTHONPATH=tests python3 -B - <<'PY'
from m5g_device import focus, shell
import time
original, settings = focus()
assert not settings
try:
    shell('am start -W -a android.settings.SETTINGS')
    time.sleep(4)
    task, is_settings = focus()
    assert is_settings and task != original
finally:
    if focus()[1]:
        shell('input keyevent KEYCODE_BACK')
    time.sleep(4)
    assert focus() == (original, False)
print('PASS Settings round trip returned to original task')
PY
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.SubSettings
TotalTime: 297
WaitTime: 315
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8667 settings
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8667 settings
exit=0
$ adb shell 'input keyevent KEYCODE_BACK'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8667 settings
exit=0
Traceback (most recent call last):
  File "<stdin>", line 14, in <module>
AssertionError
exit=1
```

```text
$ ANDROID_SERIAL=OPPO_WIFI_1 PYTHONPATH=tests python3 -B - <<'PY'
from m5g_device import focus, shell
import time
assert focus() == ('8667', True)
shell('input keyevent KEYCODE_HOME')
time.sleep(2)
assert focus() == ('8652', False)
PY
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8667 settings
exit=0
$ adb shell 'input keyevent KEYCODE_HOME'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
exit=0
```

```text
$ adb -s OPPO_WIFI_1 shell 'dumpsys activity activities | grep -E "topResumedActivity=|^ *\* (Task|TaskFragment)\{.*type=home"'
  * Task{5a7d3ad #1 type=home U=0 visible=true visibleRequested=true mode=fullscreen translucent=false sz=1}
    * Task{fe70be6 #8652 type=home I=com.android.launcher/.Launcher U=0 rootTaskId=1 visible=true visibleRequested=true mode=fullscreen translucent=false sz=1}
      topResumedActivity=ActivityRecord{208025663 u0 com.android.launcher/.Launcher t8652}
      * Task{5a7d3ad #1 type=home U=0 visible=true visibleRequested=true mode=fullscreen translucent=false sz=1}
        * Task{fe70be6 #8652 type=home I=com.android.launcher/.Launcher U=0 rootTaskId=1 visible=true visibleRequested=true mode=fullscreen translucent=false sz=1}
exit=0
```

```text
$ adb -s OPPO_WIFI_1 shell 'grep -E "^(live fps task=|FPS callback|live focus task=|WARN |FAIL )" /data/local/tmp/m5h.XcUah65b/session.log'
live focus task=8652 (stats reset)
FPS callback registered task=8652
live fps task=Some(8652) fps=0 samples=1
FPS callback unregistered task=Some(8652)
live focus task=8667 (stats reset)
FPS callback registered task=8667
live fps task=Some(8667) fps=60 samples=1
live fps task=Some(8667) fps=4 samples=4
live fps task=Some(8667) fps=49 samples=5
FPS callback unregistered task=Some(8667)
live focus task=8652 (stats reset)
FPS callback registered task=8652
live fps task=Some(8652) fps=18 samples=1
live fps task=Some(8652) fps=14 samples=2
live fps task=Some(8652) fps=1 samples=8
live fps task=Some(8652) fps=0 samples=18
live fps task=Some(8652) fps=1 samples=20
live fps task=Some(8652) fps=58 samples=21
live fps task=Some(8652) fps=57 samples=22
live fps task=Some(8652) fps=59 samples=23
live fps task=Some(8652) fps=50 samples=24
live fps task=Some(8652) fps=58 samples=26
live fps task=Some(8652) fps=4 samples=32
exit=0
```

```text
$ ANDROID_SERIAL=OPPO_USB PYTHONPATH=tests python3 -B - <<'PY'
from pathlib import Path
from m5g_device import analyze, verify_sample
from m5h_device import OPPO, replay_baseline
for source, mode in [('cold2', 'cold'), ('soak', 'soak')]:
    raw = Path('cache/m5g-' + source + '.log').read_text()
    analyze(raw.split('$ adb shell sh ', 1)[1].split('\nexit=0\n', 1)[0], mode, 100)
interrupted = Path('cache/m5h-otg-qualify.log')
try:
    replay_baseline(interrupted, OPPO, 'm5h-oppo')
except AssertionError as err:
    assert 'successful standalone baseline' in str(err)
    print('PASS rejected interrupted baseline')
else:
    raise AssertionError('accepted partial run')
block = interrupted.read_text().split('sample uptime_s',1)[1].split('live fps task=',1)[0]
verify_sample(block)
channel = next(s for s in block.splitlines() if 'channelName=' in s)
for bad in [block.replace(channel,''), block.replace('responsive=true','responsive=false',1),
            block.replace('199:','200:',1), block.replace('Awake','Asleep')]:
    try:
        verify_sample(bad)
    except AssertionError:
        continue
    raise AssertionError(bad)
print('PASS repeated ColorOS channel; rejected missing, conflicting, distinct and sleeping samples')
PY
ready ms n=20 min=430 median=500 p90=530 p95=550 max=550
first observed live FPS ms n=20 min=460 median=520 p90=560 p95=560 max=570
PASS cold, full live with touch, verified callbacks and SIGTERM
ready ms n=1 min=490 median=490 p90=490 p95=490 max=490
first observed live FPS ms n=1 min=500 median=500 p90=500 p95=500 max=500
soak duration=602.86s CPU ticks=445 hz=100 one-core=0.738% balanced registrations=15
PSS KiB: start=19606 end=1946 min=1436 max=19606
Anon KiB: start=16664 end=1272 min=1052 max=16664
File KiB: start=2930 end=671 min=380 max=2930
Swap KiB: start=0 end=15440 min=0 max=15656
Private dirty KiB: start=17288 end=1244 min=1048 max=17288
FDs: start=26 end=27 min=26 max=27
Threads: start=4 end=4 min=4 max=4
PASS soak, full live with touch, verified callbacks and SIGTERM
Rechecking original baseline: cache/m5h-otg-qualify.log sha256=18aa27d94300f306dc5bd64b0ad3b84e231e6715a8acbedcd943d942660451fe
PASS rejected interrupted baseline
PASS repeated ColorOS channel; rejected missing, conflicting, distinct and sleeping samples
exit=0
```

### OPPO M5a v4 live baseline over Wi-Fi

<details>
<summary>Transcript 6 · 433 lines</summary>

```text
$ python3 -B tests/m5h_device.py baseline --serial OPPO_WIFI_1
ANDROID_SERIAL=OPPO_WIFI_1
$ adb get-serialno
OPPO_WIFI_1
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
target/m5a-v4 sha256=9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d
target/m5c-v4 sha256=fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97
target/aarch64-linux-android/release/fps-overlay sha256=155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0
$ ./scripts/build_compat_probe.sh target/m5a-v4 target/tmpai644ggr/baseline
== readelf -d target/tmpai644ggr/baseline
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 62K Dec 23 22:06 target/tmpai644ggr/baseline
exit=0
$ ./scripts/build_compat_probe.sh target/aarch64-linux-android/release/fps-overlay target/tmpai644ggr/package
== readelf -d target/tmpai644ggr/package
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 45K Dec 23 22:06 target/tmpai644ggr/package
exit=0
$ ./scripts/build_compat_probe.sh target/backends/libfps_full_v4.so target/tmpai644ggr/full
== readelf -d target/tmpai644ggr/full
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 56K Dec 23 22:06 target/tmpai644ggr/full
exit=0
$ ./scripts/build_compat_probe.sh target/backends/libfps_draw_v4.so target/tmpai644ggr/draw
== readelf -d target/tmpai644ggr/draw
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 43K Dec 23 22:06 target/tmpai644ggr/draw
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5h.XXXXXXXX'
/data/local/tmp/m5h.XcUah65b
exit=0
$ adb push target/tmpai644ggr/baseline /data/local/tmp/m5h.XcUah65b/compat
target/tmpai644ggr/baseline: 1 file pushed, 0 skipped. 116.0 MB/s (63296 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.XcUah65b/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.XcUah65b/compat'
0c46b6bf78a92c1764dfa5c7fc6bf1d23f8f3ee8fd9e0a72f9b20457cb19b28e  /data/local/tmp/m5h.XcUah65b/compat
exit=0
$ adb shell '/data/local/tmp/m5h.XcUah65b/compat --json'
{"schema":2,"artifact_sha256":"9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":137,"win_unregister_fps":138,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libgui.so":{"build_id":"cab2b4078e2f4e0db0f587aebbaf239a","status":"ok"},"libbinder.so":{"build_id":"19f9b525e2efaba1d4aff0199349d39a","status":"ok"},"libutils.so":{"build_id":"cd6fe1a2f106f83ac0868f825dfc8390","status":"ok"},"libnativewindow.so":{"build_id":"6760cfc370e3c9b0a83267824c78daf9","status":"ok"},"libc++.so":{"build_id":"ada37e5198285720b02f7d77fd27626c7782fe29","status":"ok"},"libbinder_ndk.so":{"build_id":"92da4dc65b8f8a94f002a391b1f61a12","status":"ok"},"libdl.so":{"build_id":"43fbeee54f5d910fe337ef16874d60b6","status":"ok"},"libc.so":{"build_id":"03b0f49ee59d29e101fda306419c8be7","status":"ok"}},"imports":[{"name":"AHardwareBuffer_allocate","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_describe","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_lock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_release","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_unlock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AIBinder_Class_define","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_associateClass","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_decStrong","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_getUserData","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_new","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_prepareTransaction","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_transact","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataPosition","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataSize","version":"LIBBINDER_NDK31","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readBool","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readFloat","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readStatusHeader","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_setDataPosition","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeStrongBinder","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AServiceManager_getService","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_getExceptionCode","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"_ZN7android10IInterfaceC2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android12ProcessState15startThreadPoolEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android12ProcessState27setThreadPoolMaxThreadCountEm","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android12ProcessState4selfEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android14sp_report_raceEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android21SurfaceComposerClient10getDefaultEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction11setPositionERKNS_2spINS_14SurfaceControlEEEff","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction11unsetBufferERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction12setDataspaceERKNS_2spINS_14SurfaceControlEEENS_8hardware8graphics6common4V1_29DataspaceE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction13setBufferCropERKNS_2spINS_14SurfaceControlEEERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction18setInputWindowInfoERKNS_2spINS_14SurfaceControlEEENS2_INS_3gui16WindowInfoHandleEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4hideERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4showERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5applyEbb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5clearEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction8setLayerERKNS_2spINS_14SurfaceControlEEEi","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction9setBufferERKNS_2spINS_14SurfaceControlEEERKNS2_INS_13GraphicBufferEEERKNSt3__18optionalINS2_INS_5FenceEEEEERKNSC_ImEEjNSB_8functionIFvRKNS_17ReleaseCallbackIdERKSE_NSC_IjEEEEEl","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11TransactionC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient13createSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient15getDisplayStateERKNS_2spINS_7IBinderEEEPNS_2ui12DisplayStateE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient21getPhysicalDisplayIdsEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient23getPhysicalDisplayTokenENS_17PhysicalDisplayIdE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21defaultServiceManagerEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android2os20ParcelFileDescriptorC1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android2os20ParcelFileDescriptorD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android32AHardwareBuffer_to_GraphicBufferEP15AHardwareBuffer","version":"LIBNATIVEWINDOW_PLATFORM","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android3gui10WindowInfo14setInputConfigENS_3ftl5FlagsINS1_11InputConfigEEEb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui10WindowInfo18addTouchableRegionERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui13LayerMetadataC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui16WindowInfoHandle14readFromParcelEPKNS_6ParcelE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui16WindowInfoHandleC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android6Parcel10writeInt32Ei","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel10writeInt64El","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel13markForBinderERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel15writeParcelableERKNS_10ParcelableE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel16writeUtf8AsUtf16ERKNSt3__112basic_stringIcNS1_11char_traitsIcEENS1_9allocatorIcEEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel17writeStrongBinderERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel19writeInterfaceTokenERKNS_8String16E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6ParcelC1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6ParcelD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status14readFromParcelERKNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status14setFromStatusTEi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status17fromExceptionCodeEi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder10onTransactEjRKNS_6ParcelEPS1_j","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder10pingBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder11linkToDeathERKNS_2spINS_7IBinder14DeathRecipientEEEPvj","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder11localBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder12attachObjectEPKvPvS3_PFvS2_S3_S3_E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder12detachObjectEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder13unlinkToDeathERKNS_2wpINS_7IBinder14DeathRecipientEEEPvjPS4_","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder4dumpEiRKNS_6VectorINS_8String16EEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder8transactEjRKNS_6ParcelEPS1_j","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderC2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder11localBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder12remoteBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder19queryLocalInterfaceERKNS_8String16E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7RefBase10onFirstRefEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase13onLastWeakRefEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase15onLastStrongRefEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase20onIncStrongAttemptedEjPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBaseC2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBaseD2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1EPKc","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1ERKS0_","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16C1EPKDs","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16C1ERKS0_","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16D2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8internal9Stability19markCompilationUnitEPNS_7IBinderE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase10onFirstRefEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase15onLastStrongRefEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase20onIncStrongAttemptedEjPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseC2ERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android3gui16WindowInfoHandle13writeToParcelEPNS_6ParcelE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZNK7android6Parcel12dataPositionEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel14checkInterfaceEPNS_7IBinderE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel14readParcelableEPNS_10ParcelableE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel15setDataPositionEm","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel16readStrongBinderEPNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel17readUtf8FromUtf16EPNSt3__112basic_stringIcNS1_11char_traitsIcEENS1_9allocatorIcEEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel24readNullableStrongBinderEPNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel4dataEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel8dataSizeEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel9readInt32EPi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel9readInt64EPl","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6binder6Status13writeToParcelEPNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6binder6Status15writeOverParcelEPNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder10findObjectEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder13isBinderAliveEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder22getInterfaceDescriptorEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7IBinder13checkSubclassEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7RefBase22incStrongRequireStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9decStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9incStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android8String164sizeEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNKSt3__119__shared_weak_count13__get_deleterERKSt9type_info","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt11logic_errorC2EPKc","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt12length_errorD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__111__call_onceERVmPvPFvS2_E","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_count14__release_weakEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_countD2Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex4lockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex6unlockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutexD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZSt9terminatev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN10__cxxabiv117__class_type_infoE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN10__cxxabiv120__si_class_type_infoE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN7android3gui13LayerMetadataE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZTVSt12length_error","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTv0_n24_N7android10IInterfaceD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android10IInterfaceD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7BBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7BBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7IBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7IBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android9BpRefBaseD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android9BpRefBaseD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n32_N7android9BpRefBase10onFirstRefEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n40_N7android9BpRefBase15onLastStrongRefEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n48_N7android9BpRefBase20onIncStrongAttemptedEjPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZdlPv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZdlPvm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_Znwm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__assert2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_allocate_exception","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_atexit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_begin_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_end_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_free_exception","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_pure_virtual","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_rethrow","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_thread_atexit_impl","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"__cxa_throw","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__gxx_personality_v0","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__libc_init","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__stack_chk_fail","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"_exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"calloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chdir","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chroot","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_gettime","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_nanosleep","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"close","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dup","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dup2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"environ","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"eventfd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"execvp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fchmod","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fclose","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fcntl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"flock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fopen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fread","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fseek","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fsync","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"ftell","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getauxval","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getcwd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getenv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getrandom","version":"LIBC_P","weak":true,"status":"found","providers":["libc.so"]},{"name":"gettid","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"getuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lseek64","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memmove","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"mmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"munmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"open","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pipe2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"posix_memalign","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_getspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_create","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_delete","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_lock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_once","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_setspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"read","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"readlink","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realpath","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"recv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"rename","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"rewind","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sched_yield","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"send","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgroups","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setpgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setsid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sigaction","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"signal","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"snprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"stat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strerror_r","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strnlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strzcmp16","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"waitpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"writev","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
report: cache/m5h-oppo-baseline.json
PASS passive m5a-v4: 268 imports, 8 libraries
$ adb push target/tmpai644ggr/package /data/local/tmp/m5h.XcUah65b/compat
target/tmpai644ggr/package: 1 file pushed, 0 skipped. 49.4 MB/s (45680 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.XcUah65b/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.XcUah65b/compat'
9c772da6f0671194c75beea7b998d8dbf207b09d0096f939a998090275a5c0cf  /data/local/tmp/m5h.XcUah65b/compat
exit=0
$ adb shell '/data/local/tmp/m5h.XcUah65b/compat --json'
{"schema":2,"artifact_sha256":"155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":137,"win_unregister_fps":138,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libdl.so":{"build_id":"43fbeee54f5d910fe337ef16874d60b6","status":"ok"},"libbinder_ndk.so":{"build_id":"92da4dc65b8f8a94f002a391b1f61a12","status":"ok"},"libc.so":{"build_id":"03b0f49ee59d29e101fda306419c8be7","status":"ok"}},"imports":[{"name":"AIBinder_Class_define","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_DeathRecipient_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_DeathRecipient_new","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_associateClass","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_decStrong","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_getUserData","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_linkToDeath","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_new","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_prepareTransaction","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_transact","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataPosition","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataSize","version":"LIBBINDER_NDK31","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readFloat","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readStatusHeader","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeStrongBinder","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_getExceptionCode","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"__cxa_thread_atexit_impl","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__libc_init","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"_exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"android_dlopen_ext","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"calloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chdir","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chroot","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_gettime","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_nanosleep","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"close","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlerror","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dup","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dup2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"environ","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"eventfd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"execvp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fchmod","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fcntl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"flock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fsync","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getcwd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getenv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getppid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getrandom","version":"LIBC_P","weak":true,"status":"found","providers":["libc.so"]},{"name":"gettid","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"getuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"kill","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lseek64","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memmove","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"mmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"munmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"open","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pipe2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"posix_memalign","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"prctl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_getspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_create","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_delete","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_lock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_once","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_setspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"read","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"readlink","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realpath","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"recv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"rename","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sched_yield","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"send","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgroups","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setpgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setsid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sigaction","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"signal","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"snprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"stat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strerror_r","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strrchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sysconf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"waitpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"writev","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
report: cache/m5h-oppo-package.json
PASS passive fps-overlay: 115 imports, 3 libraries
$ adb push target/tmpai644ggr/full /data/local/tmp/m5h.XcUah65b/compat
target/tmpai644ggr/full: 1 file pushed, 0 skipped. 53.8 MB/s (56432 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.XcUah65b/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.XcUah65b/compat'
450d97db38d14b555d8fd70973bae92d5426c9cc7b8f25458cad2ebcef532c38  /data/local/tmp/m5h.XcUah65b/compat
exit=0
$ adb shell '/data/local/tmp/m5h.XcUah65b/compat --json'
{"schema":2,"artifact_sha256":"ae1c15b7a1146ef7f212abee671ec7d519c72a2db76b9ec2c43de724221dd90f","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":137,"win_unregister_fps":138,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libgui.so":{"build_id":"cab2b4078e2f4e0db0f587aebbaf239a","status":"ok"},"libbinder.so":{"build_id":"19f9b525e2efaba1d4aff0199349d39a","status":"ok"},"libutils.so":{"build_id":"cd6fe1a2f106f83ac0868f825dfc8390","status":"ok"},"libnativewindow.so":{"build_id":"6760cfc370e3c9b0a83267824c78daf9","status":"ok"},"libc++.so":{"build_id":"ada37e5198285720b02f7d77fd27626c7782fe29","status":"ok"},"libdl.so":{"build_id":"43fbeee54f5d910fe337ef16874d60b6","status":"ok"},"libc.so":{"build_id":"03b0f49ee59d29e101fda306419c8be7","status":"ok"}},"imports":[{"name":"AHardwareBuffer_allocate","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_describe","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_getId","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_lock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_release","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_unlock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android10IInterfaceC2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android14sp_report_raceEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android21SurfaceComposerClient10getDefaultEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction11setPositionERKNS_2spINS_14SurfaceControlEEEff","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction12setDataspaceERKNS_2spINS_14SurfaceControlEEENS_8hardware8graphics6common4V1_29DataspaceE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction13setBufferCropERKNS_2spINS_14SurfaceControlEEERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction18setInputWindowInfoERKNS_2spINS_14SurfaceControlEEENS2_INS_3gui16WindowInfoHandleEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4hideERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4showERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5applyEbb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5clearEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction8setLayerERKNS_2spINS_14SurfaceControlEEEi","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction9setBufferERKNS_2spINS_14SurfaceControlEEERKNS2_INS_13GraphicBufferEEERKNSt3__18optionalINS2_INS_5FenceEEEEERKNSC_ImEEjNSB_8functionIFvRKNS_17ReleaseCallbackIdERKSE_NSC_IjEEEEEl","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11TransactionC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient13createSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient15getDisplayStateERKNS_2spINS_7IBinderEEEPNS_2ui12DisplayStateE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient21getPhysicalDisplayIdsEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient23getPhysicalDisplayTokenENS_17PhysicalDisplayIdE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21defaultServiceManagerEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android2os20ParcelFileDescriptorC1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android2os20ParcelFileDescriptorD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android32AHardwareBuffer_to_GraphicBufferEP15AHardwareBuffer","version":"LIBNATIVEWINDOW_PLATFORM","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android3gui10WindowInfo14setInputConfigENS_3ftl5FlagsINS1_11InputConfigEEEb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui10WindowInfo18addTouchableRegionERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui13LayerMetadataC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui16WindowInfoHandle14readFromParcelEPKNS_6ParcelE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui16WindowInfoHandleC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android6Parcel10writeInt32Ei","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel10writeInt64El","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel13markForBinderERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel15writeParcelableERKNS_10ParcelableE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel16writeUtf8AsUtf16ERKNSt3__112basic_stringIcNS1_11char_traitsIcEENS1_9allocatorIcEEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel17writeStrongBinderERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel19writeInterfaceTokenERKNS_8String16E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6ParcelC1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6ParcelD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status14readFromParcelERKNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status14setFromStatusTEi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status17fromExceptionCodeEi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder10onTransactEjRKNS_6ParcelEPS1_j","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder10pingBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder11linkToDeathERKNS_2spINS_7IBinder14DeathRecipientEEEPvj","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder11localBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder12attachObjectEPKvPvS3_PFvS2_S3_S3_E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder12detachObjectEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder13unlinkToDeathERKNS_2wpINS_7IBinder14DeathRecipientEEEPvjPS4_","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder4dumpEiRKNS_6VectorINS_8String16EEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder8transactEjRKNS_6ParcelEPS1_j","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderC2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder11localBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder12remoteBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder19queryLocalInterfaceERKNS_8String16E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7RefBase10onFirstRefEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase13onLastWeakRefEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase15onLastStrongRefEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase20onIncStrongAttemptedEjPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBaseC2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBaseD2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1EPKc","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1ERKS0_","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16C1EPKDs","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16C1ERKS0_","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16D2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8internal9Stability19markCompilationUnitEPNS_7IBinderE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase10onFirstRefEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase15onLastStrongRefEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase20onIncStrongAttemptedEjPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseC2ERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android3gui16WindowInfoHandle13writeToParcelEPNS_6ParcelE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZNK7android6Parcel12dataPositionEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel14checkInterfaceEPNS_7IBinderE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel14readParcelableEPNS_10ParcelableE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel15setDataPositionEm","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel16readStrongBinderEPNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel17readUtf8FromUtf16EPNSt3__112basic_stringIcNS1_11char_traitsIcEENS1_9allocatorIcEEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel24readNullableStrongBinderEPNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel4dataEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel8dataSizeEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel9readInt32EPi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel9readInt64EPl","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6binder6Status13writeToParcelEPNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6binder6Status15writeOverParcelEPNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder10findObjectEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder13isBinderAliveEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder22getInterfaceDescriptorEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7IBinder13checkSubclassEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7RefBase22incStrongRequireStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9decStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9incStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android8String164sizeEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNKSt3__119__shared_weak_count13__get_deleterERKSt9type_info","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt11logic_errorC2EPKc","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt12length_errorD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__111this_thread9sleep_forERKNS_6chrono8durationIxNS_5ratioILl1ELl1000000000EEEEE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_count14__release_weakEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_countD2Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex4lockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex6unlockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutexD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__16chrono12steady_clock3nowEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZSt9terminatev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN10__cxxabiv117__class_type_infoE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN10__cxxabiv120__si_class_type_infoE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN7android3gui13LayerMetadataE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZTVSt12length_error","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTv0_n24_N7android10IInterfaceD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android10IInterfaceD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7BBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7BBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7IBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7IBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android9BpRefBaseD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android9BpRefBaseD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n32_N7android9BpRefBase10onFirstRefEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n40_N7android9BpRefBase15onLastStrongRefEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n48_N7android9BpRefBase20onIncStrongAttemptedEjPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZdlPv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZdlPvm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_Znwm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__assert2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_allocate_exception","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_atexit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_begin_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_end_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_finalize","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_free_exception","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_pure_virtual","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_rethrow","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_throw","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__gxx_personality_v0","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__register_atfork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlclose","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"fclose","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fcntl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fopen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fread","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fseek","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"ftell","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getauxval","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getpeername","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getsockopt","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memfd_create","version":"LIBC_R","weak":true,"status":"found","providers":["libc.so"]},{"name":"memmove","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"rewind","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strnlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strzcmp16","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
report: cache/m5h-oppo-full.json
PASS passive libfps_full_v4.so: 189 imports, 7 libraries
$ adb push target/tmpai644ggr/draw /data/local/tmp/m5h.XcUah65b/compat
target/tmpai644ggr/draw: 1 file pushed, 0 skipped. 10.3 MB/s (43536 bytes in 0.004s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.XcUah65b/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.XcUah65b/compat'
265149aae9d80fa65dcda189ae7605b5a5319b4e1f022eb5e38efcbff4867e44  /data/local/tmp/m5h.XcUah65b/compat
exit=0
$ adb shell '/data/local/tmp/m5h.XcUah65b/compat --json'
{"schema":2,"artifact_sha256":"2c6bfdd4f91d47f2d3e230e666a87056d8fee22fe2177f7a81178a95e4c3409b","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":137,"win_unregister_fps":138,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libgui.so":{"build_id":"cab2b4078e2f4e0db0f587aebbaf239a","status":"ok"},"libutils.so":{"build_id":"cd6fe1a2f106f83ac0868f825dfc8390","status":"ok"},"libnativewindow.so":{"build_id":"6760cfc370e3c9b0a83267824c78daf9","status":"ok"},"libc++.so":{"build_id":"ada37e5198285720b02f7d77fd27626c7782fe29","status":"ok"},"libdl.so":{"build_id":"43fbeee54f5d910fe337ef16874d60b6","status":"ok"},"libc.so":{"build_id":"03b0f49ee59d29e101fda306419c8be7","status":"ok"}},"imports":[{"name":"AHardwareBuffer_allocate","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_describe","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_getId","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_lock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_release","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_unlock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android14sp_report_raceEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android21SurfaceComposerClient10getDefaultEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction11setPositionERKNS_2spINS_14SurfaceControlEEEff","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction12setDataspaceERKNS_2spINS_14SurfaceControlEEENS_8hardware8graphics6common4V1_29DataspaceE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction13setBufferCropERKNS_2spINS_14SurfaceControlEEERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4hideERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4showERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5applyEbb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5clearEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction8setLayerERKNS_2spINS_14SurfaceControlEEEi","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction9setBufferERKNS_2spINS_14SurfaceControlEEERKNS2_INS_13GraphicBufferEEERKNSt3__18optionalINS2_INS_5FenceEEEEERKNSC_ImEEjNSB_8functionIFvRKNS_17ReleaseCallbackIdERKSE_NSC_IjEEEEEl","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11TransactionC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient13createSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient15getDisplayStateERKNS_2spINS_7IBinderEEEPNS_2ui12DisplayStateE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient21getPhysicalDisplayIdsEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient23getPhysicalDisplayTokenENS_17PhysicalDisplayIdE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android32AHardwareBuffer_to_GraphicBufferEP15AHardwareBuffer","version":"LIBNATIVEWINDOW_PLATFORM","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android3gui13LayerMetadataC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android7String8C1EPKc","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9decStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9incStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNKSt3__119__shared_weak_count13__get_deleterERKSt9type_info","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__111this_thread9sleep_forERKNS_6chrono8durationIxNS_5ratioILl1ELl1000000000EEEEE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_count14__release_weakEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_countD2Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex4lockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex6unlockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutexD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__16chrono12steady_clock3nowEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZSt9terminatev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN7android3gui13LayerMetadataE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZdlPvm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_Znwm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_atexit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_begin_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_end_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_finalize","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__gxx_personality_v0","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__register_atfork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlclose","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getauxval","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memfd_create","version":"LIBC_R","weak":true,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
report: cache/m5h-oppo-draw.json
PASS passive libfps_draw_v4.so: 70 imports, 6 libraries
Resolved methods: {'win_register_fps': 137, 'win_unregister_fps': 138, 'atm_register_stack': 46, 'atm_unregister_stack': 47, 'atm_get_focused': 31, 'cb_fps_reported': 1, 'cb_focus_changed': 23, 'cb_moved_to_front': 11}
M5a original v4 baseline
$ adb push target/m5a-v4 /data/local/tmp/m5h.XcUah65b/fps-overlay
target/m5a-v4: 1 file pushed, 0 skipped. 79.1 MB/s (969792 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.XcUah65b/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.XcUah65b/fps-overlay'
9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d  /data/local/tmp/m5h.XcUah65b/fps-overlay
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb push tests/m5g_measure.sh /data/local/tmp/m5h.XcUah65b/measure.sh
tests/m5g_measure.sh: 1 file pushed, 0 skipped. 1.1 MB/s (3315 bytes in 0.003s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.XcUah65b/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.XcUah65b/measure.sh'
0ea1856bd8e1208506b2a60a560020759a69f4edf5e048519c9cf9848b2e753e  /data/local/tmp/m5h.XcUah65b/measure.sh
exit=0
$ adb shell sh /data/local/tmp/m5h.XcUah65b/measure.sh soak
launch 1 pid=7877 start=126539.26 ready=126539.88 first=126542.33
sample uptime_s Pss_kB Anon_kB File_kB SwapPss_kB PrivateDirty_kB FDs threads user_ticks system_ticks
sample 126542.33 16388 13160 3222 0 13728 18 3 11 16
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=Some(8652) fps=0 samples=1
sample 126602.83 16388 13160 3222 0 13160 18 3 16 39
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=Some(8652) fps=0 samples=1
sample 126663.37 5547 2728 2816 10464 2716 18 4 23 59
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=Some(8667) fps=49 samples=5
sample 126723.90 3193 976 2215 12224 880 18 4 31 84
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=Some(8652) fps=1 samples=8
sample 126784.40 2247 972 1272 12236 872 18 4 42 108
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=Some(8652) fps=3 samples=37
sample 126844.93 2252 976 1273 12236 876 18 4 50 131
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=Some(8652) fps=0 samples=49
sample 126905.43 1970 880 1087 12336 844 18 4 59 157
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=Some(8669) fps=20 samples=18
sample 126966.03 1007 492 513 12732 460 18 4 72 178
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=Some(8670) fps=2 samples=6
sample 127026.65 1482 904 576 12336 748 18 4 90 209
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=Some(8670) fps=30 samples=22
sample 127087.30 1333 884 447 12384 752 18 4 107 242
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=Some(8670) fps=4 samples=131
sample 127148.12 1387 900 485 12384 740 18 4 120 272
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    911: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=Some(8670) fps=51 samples=14
fps-overlay 0.1.0 shimVersion=4 pid=7877 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
input attached fd=15 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168)
stack listener registered
[binder] focused_task children=Some([8652]) seed=Some(8652) ints=64 vals[0..12]=[1, 1, 0, 0, 720, 1570, 1, 8652, 1, 50, 7274595, 3014765]
live seed task=8652 (binder=Some(8652) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652
event loop hold=700s input=true
live fps task=Some(8652) fps=0 samples=1
[binder] onTaskMovedToFront code=11 (re-seed)
[binder] onTaskFocusChanged task=8652 focused=false code=23
[binder] onTaskFocusChanged task=8667 focused=true code=23
FPS callback unregistered task=Some(8652)
task 8652 done: samples=32 last=Some(0.02499653) avg=Some(0.055824205) min=Some(0.02499653) max=Some(0.10477293)
live focus task=8667 (stats reset)
FPS callback registered task=8667
[binder] focused_task children=Some([8667]) seed=Some(8667) ints=64 vals[0..12]=[1, 1, 0, 0, 720, 1570, 1, 8667, 1, 86, 7274595, 3014765]
[binder] onTaskMovedToFront code=11 (re-seed)
[binder] onTaskFocusChanged task=8667 focused=false code=23
[binder] onTaskFocusChanged task=8652 focused=true code=23
FPS callback unregistered task=Some(8667)
task 8667 done: samples=13 last=Some(49.08921) avg=Some(48.137848) min=Some(3.9879117) max=Some(60.001015)
live focus task=8652 (stats reset)
FPS callback registered task=8652
[binder] focused_task children=Some([8652]) seed=Some(8652) ints=64 vals[0..12]=[1, 1, 0, 0, 720, 1570, 1, 8652, 1, 50, 7274595, 3014765]
[binder] onTaskMovedToFront code=11 (re-seed)
[binder] onTaskFocusChanged task=8652 focused=false code=23
[binder] onTaskFocusChanged task=8669 focused=true code=23
FPS callback unregistered task=Some(8652)
task 8652 done: samples=71 last=Some(0.024993058) avg=Some(11.084379) min=Some(0.016657416) max=Some(59.016838)
live focus task=8669 (stats reset)
FPS callback registered task=8669
[binder] focused_task children=Some([8669]) seed=Some(8669) ints=64 vals[0..12]=[1, 1, 0, 0, 720, 1570, 1, 8669, 1, 48, 7471215, 3014759]
[binder] onTaskMovedToFront code=11 (re-seed)
[binder] onTaskFocusChanged task=8669 focused=false code=23
[binder] onTaskFocusChanged task=8652 focused=true code=23
FPS callback unregistered task=Some(8669)
task 8669 done: samples=34 last=Some(51.29055) avg=Some(29.416088) min=Some(2.0338092) max=Some(60.001167)
live focus task=8652 (stats reset)
FPS callback registered task=8652
[binder] focused_task children=Some([8652]) seed=Some(8652) ints=64 vals[0..12]=[1, 1, 0, 0, 720, 1570, 1, 8652, 1, 50, 7274595, 3014765]
[binder] onTaskMovedToFront code=11 (re-seed)
[binder] onTaskFocusChanged task=8652 focused=false code=23
[binder] onTaskFocusChanged task=8670 focused=true code=23
FPS callback unregistered task=Some(8652)
task 8652 done: samples=25 last=Some(35.049534) avg=Some(22.911552) min=Some(6.1233) max=Some(50.624783)
live focus task=8670 (stats reset)
FPS callback registered task=8670
[binder] focused_task children=Some([8670]) seed=Some(8670) ints=64 vals[0..12]=[1, 1, 0, 0, 720, 1570, 1, 8670, 1, 61, 6815856, 7536686]
[binder] onTaskMovedToFront code=11 (re-seed)
[binder] onTaskFocusChanged task=8670 focused=false code=23
[binder] onTaskFocusChanged task=8652 focused=true code=23
FPS callback unregistered task=Some(8670)
task 8670 done: samples=31 last=Some(59.99985) avg=Some(21.055277) min=Some(0.08689362) max=Some(60.00032)
live focus task=8652 (stats reset)
FPS callback registered task=8652
[binder] focused_task children=Some([8652]) seed=Some(8652) ints=64 vals[0..12]=[1, 1, 0, 0, 720, 1570, 1, 8652, 1, 50, 7274595, 3014765]
[binder] onTaskMovedToFront code=11 (re-seed)
[binder] onTaskFocusChanged task=8652 focused=false code=23
[binder] onTaskFocusChanged task=8671 focused=true code=23
FPS callback unregistered task=Some(8652)
task 8652 done: samples=5 last=Some(4.3820186) avg=Some(10.592032) min=Some(4.3820186) max=Some(20.006502)
live focus task=8671 (stats reset)
FPS callback registered task=8671
[binder] focused_task children=Some([8671]) seed=Some(8671) ints=64 vals[0..12]=[1, 1, 0, 0, 720, 1570, 1, 8671, 1, 50, 7274595, 3014765]
[binder] onTaskMovedToFront code=11 (re-seed)
[binder] onTaskFocusChanged task=8671 focused=false code=23
[binder] onTaskFocusChanged task=8652 focused=true code=23
FPS callback unregistered task=Some(8671)
task 8671 done: samples=20 last=Some(38.07607) avg=Some(48.165928) min=Some(3.4756086) max=Some(60.001923)
live focus task=8652 (stats reset)
FPS callback registered task=8652
[binder] focused_task children=Some([8652]) seed=Some(8652) ints=64 vals[0..12]=[1, 1, 0, 0, 720, 1570, 1, 8652, 1, 50, 7274595, 3014765]
[binder] onTaskMovedToFront code=11 (re-seed)
[binder] onTaskFocusChanged task=8652 focused=false code=23
[binder] onTaskFocusChanged task=8670 focused=true code=23
FPS callback unregistered task=Some(8652)
task 8652 done: samples=3 last=Some(9.700536) avg=Some(21.81366) min=Some(7.7420177) max=Some(47.99843)
live focus task=8670 (stats reset)
FPS callback registered task=8670
[binder] focused_task children=Some([8670]) seed=Some(8670) ints=64 vals[0..12]=[1, 1, 0, 0, 720, 1570, 1, 8670, 1, 61, 6815856, 7536686]
[binder] onTaskMovedToFront code=11 (re-seed)
[binder] onTaskFocusChanged task=8670 focused=false code=23
[binder] onTaskFocusChanged task=8672 focused=true code=23
FPS callback unregistered task=Some(8670)
task 8670 done: samples=147 last=Some(36.8176) avg=Some(37.659943) min=Some(2.698395) max=Some(60.00482)
live focus task=8672 (stats reset)
FPS callback registered task=8672
[binder] focused_task children=Some([8672]) seed=Some(8672) ints=64 vals[0..12]=[1, 1, 0, 0, 720, 1570, 1, 8672, 1, 66, 7274595, 3014765]
[binder] onTaskMovedToFront code=11 (re-seed)
[binder] focused_task children=Some([8652]) seed=Some(8652) ints=64 vals[0..12]=[1, 1, 0, 0, 720, 1570, 1, 8652, 1, 50, 7274595, 3014765]
[binder] onTaskFocusChanged task=8672 focused=false code=23
[binder] onTaskFocusChanged task=8652 focused=true code=23
FPS callback unregistered task=Some(8672)
task 8672 done: samples=14 last=Some(14.727569) avg=Some(17.98337) min=Some(1.9999888) max=Some(60.00759)
live focus task=8652 (stats reset)
FPS callback registered task=8652
[binder] onTaskMovedToFront code=11 (re-seed)
[binder] onTaskFocusChanged task=8652 focused=false code=23
[binder] onTaskFocusChanged task=8670 focused=true code=23
FPS callback unregistered task=Some(8652)
task 8652 done: samples=2 last=Some(8.400015) avg=Some(6.2930207) min=Some(4.1860266) max=Some(8.400015)
live focus task=8670 (stats reset)
FPS callback registered task=8670
[binder] focused_task children=Some([8670]) seed=Some(8670) ints=64 vals[0..12]=[1, 1, 0, 0, 720, 1570, 1, 8670, 1, 61, 6815856, 7536686]
[binder] onTaskMovedToFront code=11 (re-seed)
[binder] onTaskFocusChanged task=8670 focused=false code=23
[binder] onTaskFocusChanged task=8652 focused=true code=23
FPS callback unregistered task=Some(8670)
task 8670 done: samples=6 last=Some(21.739166) avg=Some(24.509697) min=Some(11.35105) max=Some(41.144035)
live focus task=8652 (stats reset)
FPS callback registered task=8652
[binder] focused_task children=Some([8652]) seed=Some(8652) ints=64 vals[0..12]=[1, 1, 0, 0, 720, 1570, 1, 8652, 1, 50, 7274595, 3014765]
[binder] onTaskMovedToFront code=11 (re-seed)
[binder] onTaskFocusChanged task=8652 focused=false code=23
[binder] onTaskFocusChanged task=8670 focused=true code=23
FPS callback unregistered task=Some(8652)
task 8652 done: samples=3 last=Some(15.200686) avg=Some(17.289108) min=Some(6.6667747) max=Some(29.999863)
live focus task=8670 (stats reset)
FPS callback registered task=8670
[binder] focused_task children=Some([8670]) seed=Some(8670) ints=64 vals[0..12]=[1, 1, 0, 0, 720, 1570, 1, 8670, 1, 61, 6815856, 7536686]
loop done presented=270 skipped=0 wakeups=977
FPS callback unregistered task=Some(8670)
stack listener unregistered
exiting cleanly pos=(126.25,0)
live fps task=Some(8670) fps=51 samples=14
fps_changes=168
stopped 1 exit=0
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
ready ms n=1 min=620 median=620 p90=620 p95=620 max=620
first observed live FPS ms n=1 min=3070 median=3070 p90=3070 p95=3070 max=3070
soak duration=605.79s CPU ticks=365 hz=100 one-core=0.603% balanced registrations=15
PSS KiB: start=16388 end=1387 min=1007 max=16388
Anon KiB: start=13160 end=900 min=492 max=13160
File KiB: start=3222 end=485 min=447 max=3222
Swap KiB: start=0 end=12384 min=0 max=12732
Private dirty KiB: start=13728 end=740 min=460 max=13728
FDs: start=18 end=18 min=18 max=18
Threads: start=3 end=4 min=3 max=4
PASS soak, full live with touch, verified callbacks and SIGTERM
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'rm -f /data/local/tmp/m5h.XcUah65b/fps-overlay /data/local/tmp/m5h.XcUah65b/compat /data/local/tmp/m5h.XcUah65b/measure.sh /data/local/tmp/m5h.XcUah65b/session.log /data/local/tmp/m5h.XcUah65b/fps_overlay.sh /data/local/tmp/m5h.XcUah65b/fps_overlay.log /data/local/tmp/m5h.XcUah65b/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5h.XcUah65b'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
PASS oppo baseline
exit=0
```

</details>

### OPPO first packaged run: 20 launches and loss of wireless transport

```text
$ python3 -B - <<'PY'
from pathlib import Path
import json
path = Path('docs/m5a-oppo.json')
raw = Path('cache/m5h-oppo-baseline.json').read_bytes()
assert not path.exists()
for session in ['otg-qualify','wifi-baseline','wifi-qualify']:
    assert raw in Path('cache/m5h-' + session + '.log').read_bytes()
assert Path('cache/m5h-wifi-baseline.log').read_bytes().endswith(b'PASS oppo baseline\n')
path.write_bytes(raw)
print(path, 'matches USB and both wireless runs:', json.loads(raw)['artifact_sha256'])
PY
docs/m5a-oppo.json matches USB and both wireless runs: 9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d
exit=0
```

<details>
<summary>Transcript 7 · 708 lines</summary>

```text
$ python3 -B tests/m5h_device.py qualify --serial OPPO_WIFI_1 --baseline-log cache/m5h-wifi-baseline.log
ANDROID_SERIAL=OPPO_WIFI_1
$ adb get-serialno
OPPO_WIFI_1
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
target/m5a-v4 sha256=9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d
target/m5c-v4 sha256=fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97
target/aarch64-linux-android/release/fps-overlay sha256=155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0
$ ./scripts/build_compat_probe.sh target/m5a-v4 target/tmpki0onq1w/baseline
== readelf -d target/tmpki0onq1w/baseline
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 62K Dec 23 22:16 target/tmpki0onq1w/baseline
exit=0
$ ./scripts/build_compat_probe.sh target/aarch64-linux-android/release/fps-overlay target/tmpki0onq1w/package
== readelf -d target/tmpki0onq1w/package
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 45K Dec 23 22:16 target/tmpki0onq1w/package
exit=0
$ ./scripts/build_compat_probe.sh target/backends/libfps_full_v4.so target/tmpki0onq1w/full
== readelf -d target/tmpki0onq1w/full
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 56K Dec 23 22:16 target/tmpki0onq1w/full
exit=0
$ ./scripts/build_compat_probe.sh target/backends/libfps_draw_v4.so target/tmpki0onq1w/draw
== readelf -d target/tmpki0onq1w/draw
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 43K Dec 23 22:16 target/tmpki0onq1w/draw
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5h.XXXXXXXX'
/data/local/tmp/m5h.mMRlDmqd
exit=0
$ adb push target/tmpki0onq1w/baseline /data/local/tmp/m5h.mMRlDmqd/compat
target/tmpki0onq1w/baseline: 1 file pushed, 0 skipped. 41.8 MB/s (63296 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.mMRlDmqd/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.mMRlDmqd/compat'
0c46b6bf78a92c1764dfa5c7fc6bf1d23f8f3ee8fd9e0a72f9b20457cb19b28e  /data/local/tmp/m5h.mMRlDmqd/compat
exit=0
$ adb shell '/data/local/tmp/m5h.mMRlDmqd/compat --json'
{"schema":2,"artifact_sha256":"9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":137,"win_unregister_fps":138,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libgui.so":{"build_id":"cab2b4078e2f4e0db0f587aebbaf239a","status":"ok"},"libbinder.so":{"build_id":"19f9b525e2efaba1d4aff0199349d39a","status":"ok"},"libutils.so":{"build_id":"cd6fe1a2f106f83ac0868f825dfc8390","status":"ok"},"libnativewindow.so":{"build_id":"6760cfc370e3c9b0a83267824c78daf9","status":"ok"},"libc++.so":{"build_id":"ada37e5198285720b02f7d77fd27626c7782fe29","status":"ok"},"libbinder_ndk.so":{"build_id":"92da4dc65b8f8a94f002a391b1f61a12","status":"ok"},"libdl.so":{"build_id":"43fbeee54f5d910fe337ef16874d60b6","status":"ok"},"libc.so":{"build_id":"03b0f49ee59d29e101fda306419c8be7","status":"ok"}},"imports":[{"name":"AHardwareBuffer_allocate","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_describe","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_lock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_release","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_unlock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AIBinder_Class_define","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_associateClass","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_decStrong","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_getUserData","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_new","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_prepareTransaction","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_transact","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataPosition","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataSize","version":"LIBBINDER_NDK31","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readBool","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readFloat","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readStatusHeader","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_setDataPosition","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeStrongBinder","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AServiceManager_getService","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_getExceptionCode","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"_ZN7android10IInterfaceC2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android12ProcessState15startThreadPoolEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android12ProcessState27setThreadPoolMaxThreadCountEm","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android12ProcessState4selfEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android14sp_report_raceEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android21SurfaceComposerClient10getDefaultEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction11setPositionERKNS_2spINS_14SurfaceControlEEEff","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction11unsetBufferERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction12setDataspaceERKNS_2spINS_14SurfaceControlEEENS_8hardware8graphics6common4V1_29DataspaceE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction13setBufferCropERKNS_2spINS_14SurfaceControlEEERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction18setInputWindowInfoERKNS_2spINS_14SurfaceControlEEENS2_INS_3gui16WindowInfoHandleEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4hideERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4showERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5applyEbb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5clearEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction8setLayerERKNS_2spINS_14SurfaceControlEEEi","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction9setBufferERKNS_2spINS_14SurfaceControlEEERKNS2_INS_13GraphicBufferEEERKNSt3__18optionalINS2_INS_5FenceEEEEERKNSC_ImEEjNSB_8functionIFvRKNS_17ReleaseCallbackIdERKSE_NSC_IjEEEEEl","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11TransactionC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient13createSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient15getDisplayStateERKNS_2spINS_7IBinderEEEPNS_2ui12DisplayStateE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient21getPhysicalDisplayIdsEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient23getPhysicalDisplayTokenENS_17PhysicalDisplayIdE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21defaultServiceManagerEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android2os20ParcelFileDescriptorC1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android2os20ParcelFileDescriptorD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android32AHardwareBuffer_to_GraphicBufferEP15AHardwareBuffer","version":"LIBNATIVEWINDOW_PLATFORM","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android3gui10WindowInfo14setInputConfigENS_3ftl5FlagsINS1_11InputConfigEEEb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui10WindowInfo18addTouchableRegionERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui13LayerMetadataC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui16WindowInfoHandle14readFromParcelEPKNS_6ParcelE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui16WindowInfoHandleC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android6Parcel10writeInt32Ei","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel10writeInt64El","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel13markForBinderERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel15writeParcelableERKNS_10ParcelableE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel16writeUtf8AsUtf16ERKNSt3__112basic_stringIcNS1_11char_traitsIcEENS1_9allocatorIcEEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel17writeStrongBinderERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel19writeInterfaceTokenERKNS_8String16E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6ParcelC1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6ParcelD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status14readFromParcelERKNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status14setFromStatusTEi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status17fromExceptionCodeEi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder10onTransactEjRKNS_6ParcelEPS1_j","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder10pingBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder11linkToDeathERKNS_2spINS_7IBinder14DeathRecipientEEEPvj","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder11localBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder12attachObjectEPKvPvS3_PFvS2_S3_S3_E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder12detachObjectEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder13unlinkToDeathERKNS_2wpINS_7IBinder14DeathRecipientEEEPvjPS4_","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder4dumpEiRKNS_6VectorINS_8String16EEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder8transactEjRKNS_6ParcelEPS1_j","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderC2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder11localBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder12remoteBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder19queryLocalInterfaceERKNS_8String16E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7RefBase10onFirstRefEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase13onLastWeakRefEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase15onLastStrongRefEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase20onIncStrongAttemptedEjPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBaseC2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBaseD2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1EPKc","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1ERKS0_","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16C1EPKDs","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16C1ERKS0_","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16D2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8internal9Stability19markCompilationUnitEPNS_7IBinderE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase10onFirstRefEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase15onLastStrongRefEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase20onIncStrongAttemptedEjPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseC2ERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android3gui16WindowInfoHandle13writeToParcelEPNS_6ParcelE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZNK7android6Parcel12dataPositionEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel14checkInterfaceEPNS_7IBinderE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel14readParcelableEPNS_10ParcelableE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel15setDataPositionEm","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel16readStrongBinderEPNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel17readUtf8FromUtf16EPNSt3__112basic_stringIcNS1_11char_traitsIcEENS1_9allocatorIcEEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel24readNullableStrongBinderEPNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel4dataEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel8dataSizeEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel9readInt32EPi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel9readInt64EPl","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6binder6Status13writeToParcelEPNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6binder6Status15writeOverParcelEPNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder10findObjectEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder13isBinderAliveEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder22getInterfaceDescriptorEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7IBinder13checkSubclassEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7RefBase22incStrongRequireStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9decStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9incStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android8String164sizeEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNKSt3__119__shared_weak_count13__get_deleterERKSt9type_info","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt11logic_errorC2EPKc","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt12length_errorD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__111__call_onceERVmPvPFvS2_E","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_count14__release_weakEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_countD2Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex4lockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex6unlockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutexD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZSt9terminatev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN10__cxxabiv117__class_type_infoE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN10__cxxabiv120__si_class_type_infoE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN7android3gui13LayerMetadataE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZTVSt12length_error","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTv0_n24_N7android10IInterfaceD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android10IInterfaceD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7BBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7BBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7IBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7IBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android9BpRefBaseD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android9BpRefBaseD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n32_N7android9BpRefBase10onFirstRefEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n40_N7android9BpRefBase15onLastStrongRefEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n48_N7android9BpRefBase20onIncStrongAttemptedEjPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZdlPv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZdlPvm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_Znwm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__assert2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_allocate_exception","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_atexit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_begin_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_end_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_free_exception","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_pure_virtual","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_rethrow","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_thread_atexit_impl","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"__cxa_throw","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__gxx_personality_v0","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__libc_init","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__stack_chk_fail","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"_exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"calloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chdir","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chroot","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_gettime","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_nanosleep","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"close","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dup","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dup2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"environ","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"eventfd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"execvp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fchmod","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fclose","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fcntl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"flock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fopen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fread","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fseek","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fsync","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"ftell","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getauxval","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getcwd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getenv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getrandom","version":"LIBC_P","weak":true,"status":"found","providers":["libc.so"]},{"name":"gettid","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"getuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lseek64","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memmove","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"mmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"munmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"open","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pipe2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"posix_memalign","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_getspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_create","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_delete","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_lock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_once","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_setspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"read","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"readlink","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realpath","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"recv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"rename","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"rewind","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sched_yield","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"send","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgroups","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setpgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setsid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sigaction","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"signal","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"snprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"stat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strerror_r","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strnlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strzcmp16","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"waitpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"writev","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
report: cache/m5h-oppo-baseline.json
PASS passive m5a-v4: 268 imports, 8 libraries
$ adb push target/tmpki0onq1w/package /data/local/tmp/m5h.mMRlDmqd/compat
target/tmpki0onq1w/package: 1 file pushed, 0 skipped. 34.0 MB/s (45680 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.mMRlDmqd/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.mMRlDmqd/compat'
9c772da6f0671194c75beea7b998d8dbf207b09d0096f939a998090275a5c0cf  /data/local/tmp/m5h.mMRlDmqd/compat
exit=0
$ adb shell '/data/local/tmp/m5h.mMRlDmqd/compat --json'
{"schema":2,"artifact_sha256":"155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":137,"win_unregister_fps":138,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libdl.so":{"build_id":"43fbeee54f5d910fe337ef16874d60b6","status":"ok"},"libbinder_ndk.so":{"build_id":"92da4dc65b8f8a94f002a391b1f61a12","status":"ok"},"libc.so":{"build_id":"03b0f49ee59d29e101fda306419c8be7","status":"ok"}},"imports":[{"name":"AIBinder_Class_define","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_DeathRecipient_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_DeathRecipient_new","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_associateClass","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_decStrong","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_getUserData","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_linkToDeath","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_new","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_prepareTransaction","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_transact","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataPosition","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataSize","version":"LIBBINDER_NDK31","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readFloat","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readStatusHeader","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeStrongBinder","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_getExceptionCode","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"__cxa_thread_atexit_impl","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__libc_init","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"_exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"android_dlopen_ext","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"calloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chdir","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chroot","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_gettime","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_nanosleep","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"close","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlerror","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dup","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dup2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"environ","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"eventfd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"execvp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fchmod","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fcntl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"flock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fsync","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getcwd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getenv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getppid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getrandom","version":"LIBC_P","weak":true,"status":"found","providers":["libc.so"]},{"name":"gettid","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"getuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"kill","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lseek64","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memmove","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"mmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"munmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"open","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pipe2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"posix_memalign","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"prctl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_getspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_create","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_delete","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_lock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_once","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_setspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"read","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"readlink","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realpath","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"recv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"rename","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sched_yield","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"send","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgroups","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setpgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setsid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sigaction","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"signal","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"snprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"stat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strerror_r","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strrchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sysconf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"waitpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"writev","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
report: cache/m5h-oppo-package.json
PASS passive fps-overlay: 115 imports, 3 libraries
$ adb push target/tmpki0onq1w/full /data/local/tmp/m5h.mMRlDmqd/compat
target/tmpki0onq1w/full: 1 file pushed, 0 skipped. 27.2 MB/s (56432 bytes in 0.002s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.mMRlDmqd/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.mMRlDmqd/compat'
450d97db38d14b555d8fd70973bae92d5426c9cc7b8f25458cad2ebcef532c38  /data/local/tmp/m5h.mMRlDmqd/compat
exit=0
$ adb shell '/data/local/tmp/m5h.mMRlDmqd/compat --json'
{"schema":2,"artifact_sha256":"ae1c15b7a1146ef7f212abee671ec7d519c72a2db76b9ec2c43de724221dd90f","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":137,"win_unregister_fps":138,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libgui.so":{"build_id":"cab2b4078e2f4e0db0f587aebbaf239a","status":"ok"},"libbinder.so":{"build_id":"19f9b525e2efaba1d4aff0199349d39a","status":"ok"},"libutils.so":{"build_id":"cd6fe1a2f106f83ac0868f825dfc8390","status":"ok"},"libnativewindow.so":{"build_id":"6760cfc370e3c9b0a83267824c78daf9","status":"ok"},"libc++.so":{"build_id":"ada37e5198285720b02f7d77fd27626c7782fe29","status":"ok"},"libdl.so":{"build_id":"43fbeee54f5d910fe337ef16874d60b6","status":"ok"},"libc.so":{"build_id":"03b0f49ee59d29e101fda306419c8be7","status":"ok"}},"imports":[{"name":"AHardwareBuffer_allocate","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_describe","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_getId","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_lock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_release","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_unlock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android10IInterfaceC2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android10IInterfaceD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android14sp_report_raceEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android21SurfaceComposerClient10getDefaultEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction11setPositionERKNS_2spINS_14SurfaceControlEEEff","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction12setDataspaceERKNS_2spINS_14SurfaceControlEEENS_8hardware8graphics6common4V1_29DataspaceE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction13setBufferCropERKNS_2spINS_14SurfaceControlEEERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction18setInputWindowInfoERKNS_2spINS_14SurfaceControlEEENS2_INS_3gui16WindowInfoHandleEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4hideERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4showERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5applyEbb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5clearEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction8setLayerERKNS_2spINS_14SurfaceControlEEEi","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction9setBufferERKNS_2spINS_14SurfaceControlEEERKNS2_INS_13GraphicBufferEEERKNSt3__18optionalINS2_INS_5FenceEEEEERKNSC_ImEEjNSB_8functionIFvRKNS_17ReleaseCallbackIdERKSE_NSC_IjEEEEEl","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11TransactionC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient13createSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient15getDisplayStateERKNS_2spINS_7IBinderEEEPNS_2ui12DisplayStateE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient21getPhysicalDisplayIdsEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient23getPhysicalDisplayTokenENS_17PhysicalDisplayIdE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21defaultServiceManagerEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android2os20ParcelFileDescriptorC1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android2os20ParcelFileDescriptorD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android32AHardwareBuffer_to_GraphicBufferEP15AHardwareBuffer","version":"LIBNATIVEWINDOW_PLATFORM","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android3gui10WindowInfo14setInputConfigENS_3ftl5FlagsINS1_11InputConfigEEEb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui10WindowInfo18addTouchableRegionERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui13LayerMetadataC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui16WindowInfoHandle14readFromParcelEPKNS_6ParcelE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android3gui16WindowInfoHandleC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android6Parcel10writeInt32Ei","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel10writeInt64El","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel13markForBinderERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel15writeParcelableERKNS_10ParcelableE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel16writeUtf8AsUtf16ERKNSt3__112basic_stringIcNS1_11char_traitsIcEENS1_9allocatorIcEEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel17writeStrongBinderERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel19writeInterfaceTokenERKNS_8String16E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6ParcelC1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6ParcelD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status14readFromParcelERKNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status14setFromStatusTEi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6binder6Status17fromExceptionCodeEi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder10onTransactEjRKNS_6ParcelEPS1_j","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder10pingBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder11linkToDeathERKNS_2spINS_7IBinder14DeathRecipientEEEPvj","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder11localBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder12attachObjectEPKvPvS3_PFvS2_S3_S3_E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder12detachObjectEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder13unlinkToDeathERKNS_2wpINS_7IBinder14DeathRecipientEEEPvjPS4_","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder4dumpEiRKNS_6VectorINS_8String16EEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinder8transactEjRKNS_6ParcelEPS1_j","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderC2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7BBinderD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder11localBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder12remoteBinderEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinder19queryLocalInterfaceERKNS_8String16E","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7IBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7RefBase10onFirstRefEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase13onLastWeakRefEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase15onLastStrongRefEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBase20onIncStrongAttemptedEjPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBaseC2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7RefBaseD2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1EPKc","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1ERKS0_","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8C1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16C1EPKDs","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16C1ERKS0_","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8String16D2Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android8internal9Stability19markCompilationUnitEPNS_7IBinderE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase10onFirstRefEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase15onLastStrongRefEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBase20onIncStrongAttemptedEjPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseC2ERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android9BpRefBaseD2Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android3gui16WindowInfoHandle13writeToParcelEPNS_6ParcelE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZNK7android6Parcel12dataPositionEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel14checkInterfaceEPNS_7IBinderE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel14readParcelableEPNS_10ParcelableE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel15setDataPositionEm","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel16readStrongBinderEPNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel17readUtf8FromUtf16EPNSt3__112basic_stringIcNS1_11char_traitsIcEENS1_9allocatorIcEEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel24readNullableStrongBinderEPNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel4dataEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel8dataSizeEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel9readInt32EPi","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel9readInt64EPl","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6binder6Status13writeToParcelEPNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6binder6Status15writeOverParcelEPNS_6ParcelE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder10findObjectEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder13isBinderAliveEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7BBinder22getInterfaceDescriptorEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7IBinder13checkSubclassEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7RefBase22incStrongRequireStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9decStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9incStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android8String164sizeEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNKSt3__119__shared_weak_count13__get_deleterERKSt9type_info","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt11logic_errorC2EPKc","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt12length_errorD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__111this_thread9sleep_forERKNS_6chrono8durationIxNS_5ratioILl1ELl1000000000EEEEE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_count14__release_weakEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_countD2Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex4lockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex6unlockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutexD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__16chrono12steady_clock3nowEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZSt9terminatev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN10__cxxabiv117__class_type_infoE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN10__cxxabiv120__si_class_type_infoE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN7android3gui13LayerMetadataE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZTVSt12length_error","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTv0_n24_N7android10IInterfaceD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android10IInterfaceD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7BBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7BBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7IBinderD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android7IBinderD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android9BpRefBaseD0Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n24_N7android9BpRefBaseD1Ev","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n32_N7android9BpRefBase10onFirstRefEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n40_N7android9BpRefBase15onLastStrongRefEPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZTv0_n48_N7android9BpRefBase20onIncStrongAttemptedEjPKv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZdlPv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZdlPvm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_Znwm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__assert2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_allocate_exception","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_atexit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_begin_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_end_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_finalize","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_free_exception","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_pure_virtual","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_rethrow","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_throw","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__gxx_personality_v0","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__register_atfork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlclose","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"fclose","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fcntl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fopen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fread","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fseek","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"ftell","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getauxval","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getpeername","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getsockopt","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memfd_create","version":"LIBC_R","weak":true,"status":"found","providers":["libc.so"]},{"name":"memmove","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"rewind","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strnlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strzcmp16","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
report: cache/m5h-oppo-full.json
PASS passive libfps_full_v4.so: 189 imports, 7 libraries
$ adb push target/tmpki0onq1w/draw /data/local/tmp/m5h.mMRlDmqd/compat
target/tmpki0onq1w/draw: 1 file pushed, 0 skipped. 43.6 MB/s (43536 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.mMRlDmqd/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.mMRlDmqd/compat'
265149aae9d80fa65dcda189ae7605b5a5319b4e1f022eb5e38efcbff4867e44  /data/local/tmp/m5h.mMRlDmqd/compat
exit=0
$ adb shell '/data/local/tmp/m5h.mMRlDmqd/compat --json'
{"schema":2,"artifact_sha256":"2c6bfdd4f91d47f2d3e230e666a87056d8fee22fe2177f7a81178a95e4c3409b","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":137,"win_unregister_fps":138,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libgui.so":{"build_id":"cab2b4078e2f4e0db0f587aebbaf239a","status":"ok"},"libutils.so":{"build_id":"cd6fe1a2f106f83ac0868f825dfc8390","status":"ok"},"libnativewindow.so":{"build_id":"6760cfc370e3c9b0a83267824c78daf9","status":"ok"},"libc++.so":{"build_id":"ada37e5198285720b02f7d77fd27626c7782fe29","status":"ok"},"libdl.so":{"build_id":"43fbeee54f5d910fe337ef16874d60b6","status":"ok"},"libc.so":{"build_id":"03b0f49ee59d29e101fda306419c8be7","status":"ok"}},"imports":[{"name":"AHardwareBuffer_allocate","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_describe","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_getId","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_lock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_release","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_unlock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android14sp_report_raceEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android21SurfaceComposerClient10getDefaultEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction11setPositionERKNS_2spINS_14SurfaceControlEEEff","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction12setDataspaceERKNS_2spINS_14SurfaceControlEEENS_8hardware8graphics6common4V1_29DataspaceE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction13setBufferCropERKNS_2spINS_14SurfaceControlEEERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4hideERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4showERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5applyEbb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5clearEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction8setLayerERKNS_2spINS_14SurfaceControlEEEi","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction9setBufferERKNS_2spINS_14SurfaceControlEEERKNS2_INS_13GraphicBufferEEERKNSt3__18optionalINS2_INS_5FenceEEEEERKNSC_ImEEjNSB_8functionIFvRKNS_17ReleaseCallbackIdERKSE_NSC_IjEEEEEl","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11TransactionC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient13createSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient15getDisplayStateERKNS_2spINS_7IBinderEEEPNS_2ui12DisplayStateE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient21getPhysicalDisplayIdsEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient23getPhysicalDisplayTokenENS_17PhysicalDisplayIdE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android32AHardwareBuffer_to_GraphicBufferEP15AHardwareBuffer","version":"LIBNATIVEWINDOW_PLATFORM","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android3gui13LayerMetadataC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android7String8C1EPKc","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9decStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9incStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNKSt3__119__shared_weak_count13__get_deleterERKSt9type_info","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__111this_thread9sleep_forERKNS_6chrono8durationIxNS_5ratioILl1ELl1000000000EEEEE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_count14__release_weakEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_countD2Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex4lockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex6unlockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutexD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__16chrono12steady_clock3nowEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZSt9terminatev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN7android3gui13LayerMetadataE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZdlPvm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_Znwm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_atexit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_begin_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_end_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_finalize","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__gxx_personality_v0","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__register_atfork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlclose","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getauxval","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memfd_create","version":"LIBC_R","weak":true,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
report: cache/m5h-oppo-draw.json
PASS passive libfps_draw_v4.so: 70 imports, 6 libraries
Resolved methods: {'win_register_fps': 137, 'win_unregister_fps': 138, 'atm_register_stack': 46, 'atm_unregister_stack': 47, 'atm_get_focused': 31, 'cb_fps_reported': 1, 'cb_focus_changed': 23, 'cb_moved_to_front': 11}
Rechecking original baseline: cache/m5h-wifi-baseline.log sha256=114dadc4eb57c08b00bab45b1d0f326c477519ee88cceb92c157243055050e9e
$ adb shell 'getconf CLK_TCK'
100
exit=0
ready ms n=1 min=620 median=620 p90=620 p95=620 max=620
first observed live FPS ms n=1 min=3070 median=3070 p90=3070 p95=3070 max=3070
soak duration=605.79s CPU ticks=365 hz=100 one-core=0.603% balanced registrations=15
PSS KiB: start=16388 end=1387 min=1007 max=16388
Anon KiB: start=13160 end=900 min=492 max=13160
File KiB: start=3222 end=485 min=447 max=3222
Swap KiB: start=0 end=12384 min=0 max=12732
Private dirty KiB: start=13728 end=740 min=460 max=13728
FDs: start=18 end=18 min=18 max=18
Threads: start=3 end=4 min=3 max=4
PASS soak, full live with touch, verified callbacks and SIGTERM
M5g packaged release
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5h.mMRlDmqd/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 178.2 MB/s (1166104 bytes in 0.006s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.mMRlDmqd/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.mMRlDmqd/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5h.mMRlDmqd/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5h.mMRlDmqd/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb push tests/m5g_measure.sh /data/local/tmp/m5h.mMRlDmqd/measure.sh
tests/m5g_measure.sh: 1 file pushed, 0 skipped. 1.2 MB/s (3315 bytes in 0.003s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.mMRlDmqd/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.mMRlDmqd/measure.sh'
0ea1856bd8e1208506b2a60a560020759a69f4edf5e048519c9cf9848b2e753e  /data/local/tmp/m5h.mMRlDmqd/measure.sh
exit=0
$ adb shell sh /data/local/tmp/m5h.mMRlDmqd/measure.sh cold
launch 1 pid=18195 start=127186.96 ready=127187.86 first=127187.90
probe backend=full pid=18197 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=18195 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8670 (children=Some([8670]) dumpsys_resumed=Some(8670) dumpsys_root=Some(8670))
live focus task=8670 (stats reset)
FPS callback registered task=8670 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8670 fps=2 samples=1 avg=2 min=2 max=2
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=8670 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 1 exit=0
launch 2 pid=18266 start=127189.02 ready=127190.06 first=127190.09
probe backend=full pid=18271 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=18266 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8670 (children=Some([8670]) dumpsys_resumed=Some(8670) dumpsys_root=Some(8670))
live focus task=8670 (stats reset)
FPS callback registered task=8670 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8670 fps=42 samples=1 avg=42 min=42 max=42
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=8670 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=8670 fps=25 samples=3 avg=27 min=13 max=42
fps_changes=3
stopped 2 exit=0
launch 3 pid=18440 start=127191.21 ready=127192.24 first=127192.29
probe backend=full pid=18442 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=18440 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8670 (children=Some([8670]) dumpsys_resumed=Some(8670) dumpsys_root=Some(8670))
live focus task=8670 (stats reset)
FPS callback registered task=8670 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8670 fps=34 samples=1 avg=34 min=34 max=34
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=8670 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 3 exit=0
launch 4 pid=18503 start=127193.41 ready=127194.30 first=127194.34
probe backend=full pid=18506 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=18503 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8670 (children=Some([8670]) dumpsys_resumed=Some(8670) dumpsys_root=Some(8670))
live focus task=8670 (stats reset)
FPS callback registered task=8670 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8670 fps=30 samples=1 avg=30 min=30 max=30
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=8670 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 4 exit=0
launch 5 pid=18558 start=127195.45 ready=127196.43 first=127196.46
probe backend=full pid=18561 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=18558 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8670 (children=Some([8670]) dumpsys_resumed=Some(8670) dumpsys_root=Some(8670))
live focus task=8670 (stats reset)
FPS callback registered task=8670 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8670 fps=5 samples=1 avg=5 min=5 max=5
loop done presented=3 skipped=0 wakeups=4
FPS callback unregistered task=8670 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=8670 fps=49 samples=2 avg=27 min=5 max=49
fps_changes=2
stopped 5 exit=0
launch 6 pid=18629 start=127197.58 ready=127198.91 first=127199.30
probe backend=full pid=18633 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=18629 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8676 (children=Some([8676]) dumpsys_resumed=Some(8676) dumpsys_root=Some(8676))
live focus task=8676 (stats reset)
FPS callback registered task=8676 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8676 fps=53 samples=1 avg=53 min=53 max=53
loop done presented=3 skipped=0 wakeups=5
FPS callback unregistered task=8676 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=8676 fps=48 samples=3 avg=51 min=48 max=53
fps_changes=2
stopped 6 exit=0
launch 7 pid=18806 start=127200.62 ready=127202.04 first=127202.09
probe backend=full pid=18811 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=18806 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8676 (children=Some([8676]) dumpsys_resumed=Some(8676) dumpsys_root=Some(8676))
live focus task=8676 (stats reset)
FPS callback registered task=8676 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8676 fps=25 samples=1 avg=25 min=25 max=25
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=8676 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=8676 fps=15 samples=3 avg=19 min=15 max=25
fps_changes=3
stopped 7 exit=0
launch 8 pid=18931 start=127203.23 ready=127204.10 first=127204.15
probe backend=full pid=18934 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=18931 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8676 (children=Some([8676]) dumpsys_resumed=Some(8676) dumpsys_root=Some(8676))
live focus task=8676 (stats reset)
FPS callback registered task=8676 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8676 fps=13 samples=1 avg=13 min=13 max=13
FPS callback unregistered task=8676 generation=1
live focus task=8670 (stats reset)
FPS callback registered task=8670 generation=2; waiting for first sample
loop done presented=5 skipped=0 wakeups=9
FPS callback unregistered task=8670 generation=2
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=8676 fps=31 samples=3 avg=19 min=12 max=31
fps_changes=3
stopped 8 exit=0
launch 9 pid=19032 start=127205.29 ready=127208.85 first=127208.89
probe backend=full pid=19036 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=19032 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8670 (children=Some([8670]) dumpsys_resumed=Some(8670) dumpsys_root=Some(8670))
live focus task=8670 (stats reset)
FPS callback registered task=8670 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8670 fps=20 samples=1 avg=20 min=20 max=20
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=8670 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=8670 fps=11 samples=3 avg=14 min=11 max=20
fps_changes=3
stopped 9 exit=0
launch 10 pid=19240 start=127210.03 ready=127210.81 first=127210.82
probe backend=full pid=19243 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=19240 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8670 (children=Some([8670]) dumpsys_resumed=Some(8670) dumpsys_root=Some(8670))
live focus task=8670 (stats reset)
FPS callback registered task=8670 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8670 fps=54 samples=1 avg=54 min=54 max=54
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=8670 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 10 exit=0
launch 11 pid=19344 start=127211.89 ready=127212.88 first=127212.91
probe backend=full pid=19347 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=19344 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8652 fps=48 samples=1 avg=48 min=48 max=48
loop done presented=3 skipped=0 wakeups=4
FPS callback unregistered task=8652 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=8652 fps=6 samples=2 avg=27 min=6 max=48
fps_changes=2
stopped 11 exit=0
launch 12 pid=19527 start=127213.98 ready=127214.83 first=127214.86
probe backend=full pid=19538 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=19527 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8652 fps=4 samples=1 avg=4 min=4 max=4
loop done presented=2 skipped=0 wakeups=3
FPS callback unregistered task=8652 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 12 exit=0
launch 13 pid=19627 start=127215.97 ready=127217.02 first=127217.09
probe backend=full pid=19632 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=19627 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8677 (children=Some([8677]) dumpsys_resumed=Some(8677) dumpsys_root=Some(8677))
live focus task=8677 (stats reset)
FPS callback registered task=8677 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8677 fps=21 samples=1 avg=21 min=21 max=21
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=8677 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=8677 fps=25 samples=3 avg=18 min=8 max=25
fps_changes=3
stopped 13 exit=0
launch 14 pid=19792 start=127218.27 ready=127219.91 first=127219.94
probe backend=full pid=19796 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=19792 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8677 (children=Some([8677]) dumpsys_resumed=Some(8677) dumpsys_root=Some(8677))
live focus task=8677 (stats reset)
FPS callback registered task=8677 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8677 fps=46 samples=1 avg=46 min=46 max=46
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=8677 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=8677 fps=48 samples=3 avg=50 min=46 max=57
fps_changes=3
stopped 14 exit=0
launch 15 pid=19898 start=127221.04 ready=127221.98 first=127222.02
probe backend=full pid=19902 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=19898 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8677 (children=Some([8677]) dumpsys_resumed=Some(8677) dumpsys_root=Some(8677))
live focus task=8677 (stats reset)
FPS callback registered task=8677 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8677 fps=31 samples=1 avg=31 min=31 max=31
loop done presented=3 skipped=0 wakeups=4
FPS callback unregistered task=8677 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=8677 fps=59 samples=2 avg=45 min=31 max=59
fps_changes=2
stopped 15 exit=0
launch 16 pid=19991 start=127223.15 ready=127224.08 first=127224.14
probe backend=full pid=19994 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=19991 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8677 (children=Some([8677]) dumpsys_resumed=Some(8677) dumpsys_root=Some(8677))
live focus task=8677 (stats reset)
FPS callback registered task=8677 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8677 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=3 skipped=0 wakeups=4
FPS callback unregistered task=8677 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=8677 fps=21 samples=2 avg=41 min=21 max=60
fps_changes=2
stopped 16 exit=0
launch 17 pid=20040 start=127225.25 ready=127226.20 first=127226.24
probe backend=full pid=20044 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=20040 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8677 (children=Some([8677]) dumpsys_resumed=Some(8677) dumpsys_root=Some(8677))
live focus task=8677 (stats reset)
FPS callback registered task=8677 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8677 fps=25 samples=1 avg=25 min=25 max=25
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=8677 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 17 exit=0
launch 18 pid=20087 start=127227.35 ready=127228.52 first=127228.57
probe backend=full pid=20090 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=20087 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8677 (children=Some([8677]) dumpsys_resumed=Some(8677) dumpsys_root=Some(8677))
live focus task=8677 (stats reset)
FPS callback registered task=8677 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8677 fps=11 samples=1 avg=11 min=11 max=11
loop done presented=3 skipped=0 wakeups=4
FPS callback unregistered task=8677 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=8677 fps=16 samples=2 avg=13 min=11 max=16
fps_changes=2
stopped 18 exit=0
launch 19 pid=20271 start=127229.70 ready=127230.75 first=127230.78
probe backend=full pid=20275 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=20271 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8677 (children=Some([8677]) dumpsys_resumed=Some(8677) dumpsys_root=Some(8677))
live focus task=8677 (stats reset)
FPS callback registered task=8677 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8677 fps=49 samples=1 avg=49 min=49 max=49
loop done presented=2 skipped=0 wakeups=3
FPS callback unregistered task=8677 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 19 exit=0
launch 20 pid=20361 start=127231.90 ready=127232.99 first=127233.02
probe backend=full pid=20364 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=20361 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8677 (children=Some([8677]) dumpsys_resumed=Some(8677) dumpsys_root=Some(8677))
live focus task=8677 (stats reset)
FPS callback registered task=8677 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=12s input=true
live fps task=8677 fps=48 samples=1 avg=48 min=48 max=48
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=8677 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 20 exit=0
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
ready ms n=20 min=780 median=1010 p90=1420 p95=1640 max=3560
first observed live FPS ms n=20 min=790 median=1045 p90=1670 p95=1720 max=3600
PASS cold, full live with touch, verified callbacks and SIGTERM
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb push tests/m5g_measure.sh /data/local/tmp/m5h.mMRlDmqd/measure.sh
tests/m5g_measure.sh: 1 file pushed, 0 skipped. 0.9 MB/s (3315 bytes in 0.004s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.mMRlDmqd/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.mMRlDmqd/measure.sh'
0ea1856bd8e1208506b2a60a560020759a69f4edf5e048519c9cf9848b2e753e  /data/local/tmp/m5h.mMRlDmqd/measure.sh
exit=0
$ adb shell sh /data/local/tmp/m5h.mMRlDmqd/measure.sh soak
launch 1 pid=20459 start=127236.18 ready=127237.20 first=127237.24
sample uptime_s Pss_kB Anon_kB File_kB SwapPss_kB PrivateDirty_kB FDs threads user_ticks system_ticks
sample 127237.24 16414 13216 3193 0 13216 18 4 19 11
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    196: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    196: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=8677 fps=46 samples=1 avg=46 min=46 max=46
exit=255
$ adb shell 'rm -f /data/local/tmp/m5h.mMRlDmqd/fps-overlay /data/local/tmp/m5h.mMRlDmqd/compat /data/local/tmp/m5h.mMRlDmqd/measure.sh /data/local/tmp/m5h.mMRlDmqd/session.log /data/local/tmp/m5h.mMRlDmqd/fps_overlay.sh /data/local/tmp/m5h.mMRlDmqd/fps_overlay.log /data/local/tmp/m5h.mMRlDmqd/state'
adb: device offline
exit=1
Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5h_device.py", line 133, in staging
    yield directory
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5h_device.py", line 219, in main
    compare(directory, profile, prefix, args.mode, args.baseline_log)
    ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5h_device.py", line 166, in compare
    measure(directory, 'soak', release)
    ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5g_device.py", line 120, in measure
    assert rc == 0
           ^^^^^^^
AssertionError

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5h_device.py", line 225, in <module>
    main()
    ~~~~^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5h_device.py", line 216, in main
    with staging() as directory:
         ~~~~~~~^^
  File "/data/data/com.termux/files/usr/lib/python3.14/contextlib.py", line 162, in __exit__
    self.gen.throw(value)
    ~~~~~~~~~~~~~~^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5h_device.py", line 137, in staging
    shell('rm -f ' + ' '.join(directory + '/' + name for name in files))
    ~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5c_device.py", line 27, in shell
    return adb('shell', command, **kw)
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5c_device.py", line 22, in adb
    assert result.returncode == expect, result.stdout
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: adb: device offline

exit=1
```

</details>

```text
$ timeout 7 adb connect OPPO_WIFI_1
connected to OPPO_WIFI_1
exit=0
```

<details>
<summary>Transcript 8 · 63 lines</summary>

```text
$ ANDROID_SERIAL=OPPO_WIFI_1 PYTHONPATH=tests python3 -B - <<'PY'
from m5g_device import focus, shell
from device_profile import OPPO
assert shell('getprop ro.serialno') == 'OPPO_USB'
assert shell('getprop ro.build.fingerprint') == OPPO.fingerprint
d='/data/local/tmp/m5h.mMRlDmqd'
for cmd in ('ls -la '+d, 'cat /proc/uptime', 'dumpsys power | grep mWakefulness=', 'settings get system screen_off_timeout', 'dumpsys battery | grep -E "^  (AC powered|USB powered|status|level|temperature):"', 'tail -12 '+d+'/session.log', 'ps -A -o PID,PPID,ARGS | grep -E "m5h[.]mMRlDmqd/measure[.]sh|[f]ps-overlay --stats --verbose --hold-secs 700" | cat'):
    shell(cmd)
focus()
PY
$ adb shell 'getprop ro.serialno'
OPPO_USB
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell 'ls -la /data/local/tmp/m5h.mMRlDmqd'
total 1198
drwx------ 2 shell shell    3452 2026-12-23 22:17 .
drwxrwx--x 9 shell shell    3452 2026-12-23 22:17 ..
-rwxr-xr-x 1 shell shell   43536 2026-12-23 22:16 compat
-rwxr-xr-x 1 shell shell 1166104 2026-12-23 18:50 fps-overlay
-rwxr-xr-x 1 shell shell    3315 2026-12-23 21:27 measure.sh
-rw-rw-rw- 1 shell shell    1807 2026-12-23 22:18 session.log
exit=0
$ adb shell 'cat /proc/uptime'
127844.74 518743.78
exit=0
$ adb shell 'dumpsys power | grep mWakefulness='
  mWakefulness=Awake
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'dumpsys battery | grep -E "^  (AC powered|USB powered|status|level|temperature):"'
  AC powered: false
  USB powered: false
  status: 3
  level: 23
  temperature: 360
exit=0
$ adb shell 'tail -12 /data/local/tmp/m5h.mMRlDmqd/session.log'
live fps task=8677 fps=59 samples=14 avg=48 min=40 max=60
live fps task=8677 fps=13 samples=15 avg=46 min=13 max=60
live fps task=8677 fps=11 samples=16 avg=44 min=11 max=60
live fps task=8677 fps=10 samples=17 avg=42 min=10 max=60
live fps task=8677 fps=9 samples=20 avg=37 min=9 max=60
live fps task=8677 fps=8 samples=22 avg=34 min=8 max=60
live fps task=8677 fps=7 samples=24 avg=32 min=7 max=60
live fps task=8677 fps=1 samples=26 avg=30 min=1 max=60
loop done presented=24 skipped=0 wakeups=49
FPS callback unregistered task=8677 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'ps -A -o PID,PPID,ARGS | grep -E "m5h[.]mMRlDmqd/measure[.]sh|[f]ps-overlay --stats --verbose --hold-secs 700" | cat'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8671 other
exit=0
exit=0
```

</details>

<details>
<summary>Transcript 9 · 60 lines</summary>

```text
$ ANDROID_SERIAL=OPPO_WIFI_1 PYTHONPATH=tests python3 -B - <<'PY'
from m5d_device import cleanup, shell
from m5h_device import OPPO, M5G
assert shell('getprop ro.serialno') == 'OPPO_USB'
assert OPPO.preflight() == 4096
cleanup()
d = '/data/local/tmp/m5h.mMRlDmqd'
assert shell('sha256sum '+d+'/fps-overlay').split()[0] == M5G
shell('rm -f '+' '.join(d+'/'+name for name in ('fps-overlay','measure.sh','session.log','compat')))
shell('rmdir '+d)
PY
$ adb shell 'getprop ro.serialno'
OPPO_USB
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sha256sum /data/local/tmp/m5h.mMRlDmqd/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5h.mMRlDmqd/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m5h.mMRlDmqd/fps-overlay /data/local/tmp/m5h.mMRlDmqd/measure.sh /data/local/tmp/m5h.mMRlDmqd/session.log /data/local/tmp/m5h.mMRlDmqd/compat'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5h.mMRlDmqd'
exit=0
exit=0
```

</details>

### OPPO packaged live soak saved on the phone

<details>
<summary>Transcript 10 · 119 lines</summary>

```text
$ ANDROID_SERIAL=OPPO_WIFI_1 PYTHONPATH=tests python3 -B - <<'PY'
from m5h_device import OPPO, OUTPUT, ROOT, M5G, check_artifacts, shell, install, cleanup, replay_baseline, adb
from pathlib import Path
import os, re, shlex
print('ANDROID_SERIAL='+os.environ['ANDROID_SERIAL'])
assert adb('get-serialno') == os.environ['ANDROID_SERIAL']
assert shell('getprop ro.serialno') == 'OPPO_USB'
assert OPPO.preflight() == 4096
check_artifacts()
replay_baseline(Path('cache/m5h-wifi-baseline.log'), OPPO, 'm5h-oppo')
cleanup()
d = shell('mktemp -d /data/local/tmp/m5h.XXXXXXXX')
assert re.fullmatch(r'/data/local/tmp/m5h\.[a-zA-Z0-9]{8}', d)
install(OUTPUT,d+'/fps-overlay')
assert 'qualified=true' in shell(d+'/fps-overlay --compat')
install(ROOT/'tests/m5g_measure.sh',d+'/measure.sh')
assert shell('settings get system screen_off_timeout') == '1800000'
assert shell('getconf CLK_TCK') == '100'
run=f'sh {d}/measure.sh soak; echo $? >{d}/exit'
pid = int(shell(f'nohup sh -c {shlex.quote(run)} >{d}/soak.log 2>&1 </dev/null & echo $!'))
print('OPPO release soak staged:',d,pid)
PY
ANDROID_SERIAL=OPPO_WIFI_1
$ adb get-serialno
OPPO_WIFI_1
exit=0
$ adb shell 'getprop ro.serialno'
OPPO_USB
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
target/m5a-v4 sha256=9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d
target/m5c-v4 sha256=fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97
target/aarch64-linux-android/release/fps-overlay sha256=155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0
Rechecking original baseline: cache/m5h-wifi-baseline.log sha256=114dadc4eb57c08b00bab45b1d0f326c477519ee88cceb92c157243055050e9e
$ adb shell 'getconf CLK_TCK'
100
exit=0
ready ms n=1 min=620 median=620 p90=620 p95=620 max=620
first observed live FPS ms n=1 min=3070 median=3070 p90=3070 p95=3070 max=3070
soak duration=605.79s CPU ticks=365 hz=100 one-core=0.603% balanced registrations=15
PSS KiB: start=16388 end=1387 min=1007 max=16388
Anon KiB: start=13160 end=900 min=492 max=13160
File KiB: start=3222 end=485 min=447 max=3222
Swap KiB: start=0 end=12384 min=0 max=12732
Private dirty KiB: start=13728 end=740 min=460 max=13728
FDs: start=18 end=18 min=18 max=18
Threads: start=3 end=4 min=3 max=4
PASS soak, full live with touch, verified callbacks and SIGTERM
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5h.XXXXXXXX'
/data/local/tmp/m5h.ZNaPjZzh
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5h.ZNaPjZzh/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 119.9 MB/s (1166104 bytes in 0.009s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.ZNaPjZzh/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.ZNaPjZzh/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5h.ZNaPjZzh/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5h.ZNaPjZzh/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb push tests/m5g_measure.sh /data/local/tmp/m5h.ZNaPjZzh/measure.sh
tests/m5g_measure.sh: 1 file pushed, 0 skipped. 1.8 MB/s (3315 bytes in 0.002s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.ZNaPjZzh/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.ZNaPjZzh/measure.sh'
0ea1856bd8e1208506b2a60a560020759a69f4edf5e048519c9cf9848b2e753e  /data/local/tmp/m5h.ZNaPjZzh/measure.sh
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb shell 'nohup sh -c '"'"'sh /data/local/tmp/m5h.ZNaPjZzh/measure.sh soak; echo $? >/data/local/tmp/m5h.ZNaPjZzh/exit'"'"' >/data/local/tmp/m5h.ZNaPjZzh/soak.log 2>&1 </dev/null & echo $!'
30406
exit=0
OPPO release soak staged: /data/local/tmp/m5h.ZNaPjZzh 30406
exit=0
```

</details>

```text
$ ANDROID_SERIAL=OPPO_WIFI_1 PYTHONPATH=tests python3 -B - <<'PY'
from m5g_device import focus, shell
focus()
shell('dumpsys power | grep -E "mWakefulness=|mLastUserActivityTime="')
shell('dumpsys window policy | grep -e showing= -e inputRestricted= -e mShowingLockscreen -e isStatusBarKeyguard | head -8')
PY
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8671 other
exit=0
$ adb shell 'dumpsys power | grep -E "mWakefulness=|mLastUserActivityTime="'
  mWakefulness=Awake
exit=0
$ adb shell 'dumpsys window policy | grep -e showing= -e inputRestricted= -e mShowingLockscreen -e isStatusBarKeyguard | head -8'
      showing=false
      inputRestricted=false
exit=0
exit=0
```

<details>
<summary>Transcript 11 · 222 lines</summary>

```text
$ ANDROID_SERIAL=OPPO_WIFI_1 PYTHONPATH=tests python3 -B - <<'PY'
from m5h_device import OPPO, M5G, analyze, shell, partial, verify_live, cleanup
from pathlib import Path
d='/data/local/tmp/m5h.ZNaPjZzh'
assert shell('getprop ro.serialno') == 'OPPO_USB'
assert OPPO.preflight() == 4096
assert shell('sha256sum '+d+'/fps-overlay').split()[0] == M5G
assert shell('cat '+d+'/exit') == '0'
raw = shell('cat '+d+'/soak.log')
Path('cache/m5h-wifi-soak-raw.log').write_text(raw+'\n')
assert raw.endswith('stopped 1 exit=0')
assert shell('settings get system screen_off_timeout') == '1800000'
ticks = int(shell('getconf CLK_TCK'))
cleanup()
analyze(raw, 'soak', ticks, partial(verify_live, profile=OPPO))
shell('rm -f '+' '.join(d+'/'+item for item in ('fps-overlay','measure.sh','session.log','exit','soak.log')))
shell('rmdir '+d)
print('PASS OPPO release soak and cleanup')
PY
$ adb shell 'getprop ro.serialno'
OPPO_USB
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.ZNaPjZzh/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5h.ZNaPjZzh/fps-overlay
exit=0
$ adb shell 'cat /data/local/tmp/m5h.ZNaPjZzh/exit'
0
exit=0
$ adb shell 'cat /data/local/tmp/m5h.ZNaPjZzh/soak.log'
launch 1 pid=30414 start=127896.52 ready=127897.36 first=127897.37
sample uptime_s Pss_kB Anon_kB File_kB SwapPss_kB PrivateDirty_kB FDs threads user_ticks system_ticks
sample 127897.37 16541 13224 3312 0 13840 18 4 13 10
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=8678 fps=43 samples=1 avg=43 min=43 max=43
sample 127957.68 5858 2820 3033 10464 2796 18 4 25 34
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=8678 fps=13 samples=44 avg=36 min=4 max=60
sample 128018.05 1451 884 564 12416 876 19 4 46 60
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=8671 fps=59 samples=81 avg=40 min=8 max=60
sample 128078.65 1459 892 564 12424 884 19 4 77 103
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=8671 fps=42 samples=194 avg=46 min=8 max=60
sample 128139.10 1289 884 402 12436 868 19 4 87 128
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=8671 fps=4 samples=2 avg=13 min=4 max=21
sample 128199.61 1226 876 347 12448 864 19 4 95 151
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=8671 fps=57 samples=21 avg=28 min=0 max=60
sample 128260.33 1280 912 365 12444 896 19 4 116 191
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=8671 fps=30 samples=92 avg=45 min=0 max=60
sample 128320.90 1240 872 365 12492 856 19 4 132 214
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=8671 fps=23 samples=139 avg=42 min=0 max=60
sample 128381.40 1208 864 341 12508 856 19 4 147 242
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=8679 fps=38 samples=18 avg=33 min=3 max=60
sample 128442.06 1266 892 371 12492 872 19 4 164 274
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=8680 fps=46 samples=24 avg=36 min=6 max=60
sample 128502.61 1258 888 368 12504 868 19 4 181 299
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1381: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=8632 fps=33 samples=8 avg=28 min=1 max=58
probe backend=full pid=30417 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=30414 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8678 (children=Some([8678]) dumpsys_resumed=Some(8678) dumpsys_root=Some(8678))
live focus task=8678 (stats reset)
FPS callback registered task=8678 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=700s input=true
live fps task=8678 fps=43 samples=1 avg=43 min=43 max=43
FPS callback unregistered task=8678 generation=1
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=2; waiting for first sample
FPS callback unregistered task=8652 generation=2
live focus task=8671 (stats reset)
FPS callback registered task=8671 generation=3; waiting for first sample
FPS callback unregistered task=8671 generation=3
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=4; waiting for first sample
FPS callback unregistered task=8652 generation=4
live focus task=8671 (stats reset)
FPS callback registered task=8671 generation=5; waiting for first sample
FPS callback unregistered task=8671 generation=5
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=6; waiting for first sample
FPS callback unregistered task=8652 generation=6
live focus task=8679 (stats reset)
FPS callback registered task=8679 generation=7; waiting for first sample
FPS callback unregistered task=8679 generation=7
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=8; waiting for first sample
FPS callback unregistered task=8652 generation=8
live focus task=8680 (stats reset)
FPS callback registered task=8680 generation=9; waiting for first sample
FPS callback unregistered task=8680 generation=9
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=10; waiting for first sample
FPS callback unregistered task=8652 generation=10
live focus task=8632 (stats reset)
FPS callback registered task=8632 generation=11; waiting for first sample
loop done presented=470 skipped=0 wakeups=1715
FPS callback unregistered task=8632 generation=11
stack listener unregistered
exiting cleanly pos=(0,1441.125)
live fps task=8632 fps=33 samples=8 avg=28 min=1 max=58
fps_changes=400
stopped 1 exit=0
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
ready ms n=1 min=840 median=840 p90=840 p95=840 max=840
first observed live FPS ms n=1 min=850 median=850 p90=850 p95=850 max=850
soak duration=605.24s CPU ticks=457 hz=100 one-core=0.755% balanced registrations=11
PSS KiB: start=16541 end=1258 min=1208 max=16541
Anon KiB: start=13224 end=888 min=864 max=13224
File KiB: start=3312 end=368 min=341 max=3312
Swap KiB: start=0 end=12504 min=0 max=12508
Private dirty KiB: start=13840 end=868 min=856 max=13840
FDs: start=18 end=19 min=18 max=19
Threads: start=4 end=4 min=4 max=4
PASS soak, full live with touch, verified callbacks and SIGTERM
$ adb shell 'rm -f /data/local/tmp/m5h.ZNaPjZzh/fps-overlay /data/local/tmp/m5h.ZNaPjZzh/measure.sh /data/local/tmp/m5h.ZNaPjZzh/session.log /data/local/tmp/m5h.ZNaPjZzh/exit /data/local/tmp/m5h.ZNaPjZzh/soak.log'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5h.ZNaPjZzh'
exit=0
PASS OPPO release soak and cleanup
exit=0
```

</details>

### OPPO visuals, task switches, rotation and first stress attempt

<details>
<summary>Transcript 12 · 1,451 lines</summary>

```text
$ ANDROID_SERIAL=OPPO_WIFI_1 PYTHONPATH=tests python3 -B - <<'PY'
import os, time
from m5h_device import (OPPO, ROOT, OUTPUT, PIXEL_REFERENCE, check_artifacts, adb, shell, install,
                        staging, regression, cleanup, visuals, switches, visual, stress,
                        m5f_device, ota, failures, Path, TemporaryDirectory)
from m5g_device import focus
print('ANDROID_SERIAL='+os.environ['ANDROID_SERIAL'])
assert adb('get-serialno') == os.environ['ANDROID_SERIAL']
assert shell('getprop ro.serialno') == 'OPPO_USB'
assert OPPO.preflight() == 4096
check_artifacts()
assert 'PASS cold, full live with touch' in Path('cache/m5h-wifi-qualify.log').read_text()
assert Path('cache/m5h-wifi-collect.log').read_text().endswith('PASS OPPO release soak and cleanup\n')
prefix = 'm5h-oppo'
with staging() as d:
    program=d+'/fps-overlay'
    ctl='sh '+d+'/fps_overlay.sh'
    install(OUTPUT,program)
    passive = shell(program+' --compat')
    assert 'qualified=true' in passive and 'binderPoolStarts=0' in passive
    assert OPPO.fingerprint in passive and 'package=1 abi=4 full=true draw=true' in passive
    assert focus() == ('8652', False), 'return to the original home task before gestures'
    regression(d, OPPO, prefix)
assert OPPO.preflight() == 4096
print('PASS requested OPPO regression checks and teardown')
PY
ANDROID_SERIAL=OPPO_WIFI_1
$ adb get-serialno
OPPO_WIFI_1
exit=0
$ adb shell 'getprop ro.serialno'
OPPO_USB
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
target/m5a-v4 sha256=9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d
target/m5c-v4 sha256=fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97
target/aarch64-linux-android/release/fps-overlay sha256=155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5h.XXXXXXXX'
/data/local/tmp/m5h.st9hpsYm
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5h.st9hpsYm/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 94.2 MB/s (1166104 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.st9hpsYm/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.st9hpsYm/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5h.st9hpsYm/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5h.st9hpsYm/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 2.5 MB/s (2407 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --stats --verbose --hold-secs 20'
started pid=6571 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
running pid=6571 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
backend=full abi=4
live fps task=8652 fps=4 samples=1 avg=4 min=4 max=4
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --log'
probe backend=full pid=6572 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=6571 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=20s input=true
live fps task=8652 fps=4 samples=1 avg=4 min=4 max=4
exit=0
$ adb shell 'readlink /proc/6571/exe'
/data/local/tmp/m5h.st9hpsYm/fps-overlay
exit=0
$ adb shell 'kill -KILL 6571'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --stop'
not running
exit=0
PASS live SIGKILL and dispatcher cleanup
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --hold-secs 20 --verbose '
started pid=6669 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
running pid=6669 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
backend=full abi=4
live fps task=8652 fps=3 samples=1 avg=3 min=3 max=3
exit=0
$ adb shell 'cat /proc/6669/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=13156, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][152,412], ownerPid=6669, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000074258ae380, touchOcclusionMode=BLOCK_UNTRUSTED
    913: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=13156, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][152,412], ownerPid=6669, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000074258ae380, touchOcclusionMode=BLOCK_UNTRUSTED
    913: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#13156 z=2000000}
exit=0
circle cell=0 number_px=120 label_px=101
adb exec-out screencap -p exit=0 cache/m5h-oppo-circle.png masked RGB sha256=d6ddf2b803d38e71a5ad20bf8aaf09cdaf5f369d96ea468989b40293914cd637
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --log'
probe backend=full pid=6671 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=6669 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=circle buffer=112x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=20s input=true
live fps task=8652 fps=3 samples=1 avg=3 min=3 max=3
loop done presented=2 skipped=0 wakeups=3
FPS callback unregistered task=8652 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --hold-secs 20 --verbose --decimal --no-label --color --x 180 --y 480'
started pid=6766 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
running pid=6766 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
backend=full abi=4
live fps task=8652 fps=2.2 samples=1 avg=2.2 min=2.2 max=2.2
exit=0
$ adb shell 'cat /proc/6766/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=13158, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[180,480][292,592], ownerPid=6766, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531e8c430, touchOcclusionMode=BLOCK_UNTRUSTED
    913: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=13158, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[180,480][292,592], ownerPid=6766, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531e8c430, touchOcclusionMode=BLOCK_UNTRUSTED
    913: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#13158 z=2000000}
exit=0
no-label cell=0 number_px=211 label_px=0
adb exec-out screencap -p exit=0 cache/m5h-oppo-no-label.png masked RGB sha256=ffe4d72fb6f610d37ba0770ec4390c65bd1952e2a36d6fb9d6a366894c846afa
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --log'
probe backend=full pid=6767 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=6766 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=circle buffer=112x112 pos=(180,480)
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=20s input=true
live fps task=8652 fps=2.2 samples=1 avg=2.2 min=2.2 max=2.2
live fps task=8652 fps=2.0 samples=2 avg=2.1 min=2.0 max=2.2
loop done presented=3 skipped=0 wakeups=4
FPS callback unregistered task=8652 generation=1
stack listener unregistered
exiting cleanly pos=(180,480)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --hold-secs 20 --verbose --decimal --stats --color'
started pid=6887 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
running pid=6887 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
backend=full abi=4
live fps task=8652 fps=1.1 samples=1 avg=1.1 min=1.1 max=1.1
exit=0
$ adb shell 'cat /proc/6887/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=13160, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=6887, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ec9f30, touchOcclusionMode=BLOCK_UNTRUSTED
    973: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=13160, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=6887, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ec9f30, touchOcclusionMode=BLOCK_UNTRUSTED
    973: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#13160 z=2000000}
exit=0
stats cell=0 number_px=122 label_px=101
stats cell=1 number_px=176 label_px=95
stats cell=2 number_px=176 label_px=130
stats cell=3 number_px=176 label_px=137
adb exec-out screencap -p exit=0 cache/m5h-oppo-stats.png masked RGB sha256=532ed10e296372d8eaba5a1eacbac4b7c1571297349beb9afaf32f20e0a765e4
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --log'
probe backend=full pid=6888 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=6887 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=20s input=true
live fps task=8652 fps=1.1 samples=1 avg=1.1 min=1.1 max=1.1
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=8652 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell '/data/local/tmp/m5h.st9hpsYm/fps-overlay --state /data/local/tmp/m5h.st9hpsYm/missing/pos --verbose --hold-secs 8'
probe backend=full pid=6984 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=6982 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=circle buffer=112x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=8s input=true
live fps task=8652 fps=60 samples=1 avg=60 min=60 max=60
live fps task=8652 fps=44 samples=2 avg=52 min=44 max=60
live fps task=8652 fps=45 samples=3 avg=50 min=44 max=60
loop done presented=5 skipped=0 wakeups=8
FPS callback unregistered task=8652 generation=1
stack listener unregistered
WARN state save failed: No such file or directory (os error 2)
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS live circle, stats, labels, decimal, color, position, state error and teardown
$ adb push scripts/device_run.sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 0.5 MB/s (2407 bytes in 0.005s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/ #8652 type=home / {found=1} END {print found+0}'"'"''
1
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --hold-secs 150 --stats --decimal --verbose'
started pid=7081 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
exit=0
$ adb shell 'cat /proc/7081/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
running pid=7081 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
backend=full abi=4
live fps task=8652 fps=5.0 samples=1 avg=5.0 min=5.0 max=5.0
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.Settings$DevelopmentSettingsDashboardActivity
TotalTime: 623
WaitTime: 648
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8667 settings
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
running pid=7081 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
backend=full abi=4
live fps task=8667 fps=43.2 samples=1 avg=43.2 min=43.2 max=43.2
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8667 settings
exit=0
$ adb shell 'input keyevent KEYCODE_HOME'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
running pid=7081 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
backend=full abi=4
live fps task=8652 fps=12.3 samples=2 avg=11.4 min=10.4 max=12.3
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.Settings$DevelopmentSettingsDashboardActivity
TotalTime: 238
WaitTime: 269
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8667 settings
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
running pid=7081 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
backend=full abi=4
live fps task=8667 fps=56.7 samples=1 avg=56.7 min=56.7 max=56.7
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8667 settings
exit=0
$ adb shell 'input keyevent KEYCODE_HOME'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
running pid=7081 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
backend=full abi=4
live fps task=8652 fps=14.5 samples=2 avg=13.8 min=13.0 max=14.5
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.Settings$DevelopmentSettingsDashboardActivity
TotalTime: 189
WaitTime: 217
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8667 settings
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
running pid=7081 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
backend=full abi=4
live fps task=8667 fps=56.7 samples=1 avg=56.7 min=56.7 max=56.7
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8667 settings
exit=0
$ adb shell 'input keyevent KEYCODE_HOME'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
running pid=7081 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
backend=full abi=4
live fps task=8652 fps=13.5 samples=2 avg=36.8 min=13.5 max=60.0
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.Settings$DevelopmentSettingsDashboardActivity
TotalTime: 530
WaitTime: 565
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8667 settings
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
running pid=7081 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
backend=full abi=4
live fps task=8667 fps=51.0 samples=2 avg=49.0 min=47.0 max=51.0
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8667 settings
exit=0
$ adb shell 'input keyevent KEYCODE_HOME'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
running pid=7081 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
backend=full abi=4
live fps task=8652 fps=7.8 samples=1 avg=7.8 min=7.8 max=7.8
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.Settings$DevelopmentSettingsDashboardActivity
TotalTime: 256
WaitTime: 274
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8667 settings
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
running pid=7081 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
backend=full abi=4
live fps task=8667 fps=56.5 samples=1 avg=56.5 min=56.5 max=56.5
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8667 settings
exit=0
$ adb shell 'input keyevent KEYCODE_HOME'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
running pid=7081 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
backend=full abi=4
live fps task=8652 fps=13.1 samples=2 avg=12.3 min=11.4 max=13.1
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=13168, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=7081, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531eca860, touchOcclusionMode=BLOCK_UNTRUSTED
    973: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=13168, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=7081, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531eca860, touchOcclusionMode=BLOCK_UNTRUSTED
    973: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --log'
probe backend=full pid=7082 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=7081 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=150s input=true
live fps task=8652 fps=5.0 samples=1 avg=5.0 min=5.0 max=5.0
live fps task=8652 fps=4.8 samples=2 avg=4.9 min=4.8 max=5.0
FPS callback unregistered task=8652 generation=1
live focus task=8667 (stats reset)
FPS callback registered task=8667 generation=2; waiting for first sample
live fps task=8667 fps=43.2 samples=1 avg=43.2 min=43.2 max=43.2
live fps task=8667 fps=33.5 samples=2 avg=38.3 min=33.5 max=43.2
FPS callback unregistered task=8667 generation=2
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=3; waiting for first sample
live fps task=8652 fps=10.4 samples=1 avg=10.4 min=10.4 max=10.4
live fps task=8652 fps=12.3 samples=2 avg=11.4 min=10.4 max=12.3
FPS callback unregistered task=8652 generation=3
live focus task=8667 (stats reset)
FPS callback registered task=8667 generation=4; waiting for first sample
live fps task=8667 fps=56.7 samples=1 avg=56.7 min=56.7 max=56.7
FPS callback unregistered task=8667 generation=4
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=5; waiting for first sample
live fps task=8652 fps=13.0 samples=1 avg=13.0 min=13.0 max=13.0
live fps task=8652 fps=14.5 samples=2 avg=13.8 min=13.0 max=14.5
FPS callback unregistered task=8652 generation=5
live focus task=8667 (stats reset)
FPS callback registered task=8667 generation=6; waiting for first sample
live fps task=8667 fps=56.7 samples=1 avg=56.7 min=56.7 max=56.7
FPS callback unregistered task=8667 generation=6
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=7; waiting for first sample
live fps task=8652 fps=60.0 samples=1 avg=60.0 min=60.0 max=60.0
live fps task=8652 fps=13.5 samples=2 avg=36.8 min=13.5 max=60.0
live fps task=8652 fps=9.3 samples=3 avg=27.6 min=9.3 max=60.0
FPS callback unregistered task=8652 generation=7
live focus task=8667 (stats reset)
FPS callback registered task=8667 generation=8; waiting for first sample
live fps task=8667 fps=47.0 samples=1 avg=47.0 min=47.0 max=47.0
live fps task=8667 fps=51.0 samples=2 avg=49.0 min=47.0 max=51.0
FPS callback unregistered task=8667 generation=8
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=9; waiting for first sample
live fps task=8652 fps=7.8 samples=1 avg=7.8 min=7.8 max=7.8
live fps task=8652 fps=8.7 samples=2 avg=8.3 min=7.8 max=8.7
FPS callback unregistered task=8652 generation=9
live focus task=8667 (stats reset)
FPS callback registered task=8667 generation=10; waiting for first sample
live fps task=8667 fps=56.5 samples=1 avg=56.5 min=56.5 max=56.5
FPS callback unregistered task=8667 generation=10
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=11; waiting for first sample
live fps task=8652 fps=11.4 samples=1 avg=11.4 min=11.4 max=11.4
live fps task=8652 fps=13.1 samples=2 avg=12.3 min=11.4 max=13.1
loop done presented=34 skipped=0 wakeups=85
FPS callback unregistered task=8652 generation=11
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
PASS ten task switches, original restored, eleven fresh sample sets and balanced callbacks
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system accelerometer_rotation'
0
exit=0
$ adb shell 'settings get system user_rotation'
0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation enabled'
exit=0
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb push target/m5c-v4 /data/local/tmp/m5h.st9hpsYm/fps-overlay
target/m5c-v4: 1 file pushed, 0 skipped. 34.8 MB/s (985832 bytes in 0.027s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.st9hpsYm/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.st9hpsYm/fps-overlay'
fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97  /data/local/tmp/m5h.st9hpsYm/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose'
started pid=8567 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --log'
fps-overlay 0.1.0 shimVersion=4 pid=8567 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
input attached fd=15 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168)
stress presented=1 skipped=0 finalColor=red
event loop hold=20s input=true
exit=0
adb exec-out screencap -p exit=0 (448, 112) cache/m5h-oppo-v4.png masked RGB sha256=50398d79329e4f8de9754f74e9789d9245397bad159dab8a832cc8c96214035b
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5h.st9hpsYm/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 120.7 MB/s (1166104 bytes in 0.009s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.st9hpsYm/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.st9hpsYm/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5h.st9hpsYm/fps-overlay
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_WI_TIER=invalid /data/local/tmp/m5h.st9hpsYm/fps-overlay --terminal --hold-secs 8'
fps-overlay terminal pid=8710 binderPoolStarts=1
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
live fps task=8652 fps=13 samples=1 avg=13 min=13 max=13
live fps task=8652 fps=13 samples=2 avg=13 min=13 max=13
FPS callback unregistered task=8652 generation=1
stack listener unregistered
terminal exiting cleanly
exit=0
$ adb shell '/data/local/tmp/m5h.st9hpsYm/fps-overlay --stats --verbose --hold-secs 8'
probe backend=full pid=8868 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=8865 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=8s input=true
live fps task=8652 fps=13 samples=1 avg=13 min=13 max=13
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=8652 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --state /data/local/tmp/m5h.st9hpsYm/state'
started pid=9022 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --log'
probe backend=full pid=9023 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=9022 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=20s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
running pid=9022 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
backend=full abi=4
exit=0
$ adb shell 'cat /proc/9022/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
adb exec-out screencap -p exit=0 (448, 112) cache/m5h-oppo-full.png masked RGB sha256=50398d79329e4f8de9754f74e9789d9245397bad159dab8a832cc8c96214035b
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=13273, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=9022, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ec92a0, touchOcclusionMode=BLOCK_UNTRUSTED
    1024: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=13273, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=9022, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ec92a0, touchOcclusionMode=BLOCK_UNTRUSTED
    1024: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 200 360 400 560 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5h.st9hpsYm/state'
240 500
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --log'
probe backend=full pid=9023 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=9022 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=20s input=true
state saved (240,500)
loop done presented=1 skipped=0 wakeups=38
state saved on exit (240,500)
exiting cleanly pos=(240,500)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --state /data/local/tmp/m5h.st9hpsYm/state'
started pid=9150 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --log'
probe backend=full pid=9151 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=9150 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(240,500)
stress presented=1 skipped=0 finalColor=initial
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=20s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --log'
probe backend=full pid=9151 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=9150 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(240,500)
stress presented=1 skipped=0 finalColor=initial
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=20s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --x 40 --y 1350 --state /data/local/tmp/m5h.st9hpsYm/state'
started pid=9217 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --log'
probe backend=full pid=9218 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=9217 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,1350)
stress presented=1 skipped=0 finalColor=initial
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=20s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
running pid=9217 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
backend=full abi=4
exit=0
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=13277, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[720,0][720,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[0,40][112,488], ownerPid=9217, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007404ed8dc0, touchOcclusionMode=BLOCK_UNTRUSTED
    1024: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=13277, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[720,0][720,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[0,40][112,488], ownerPid=9217, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007404ed8dc0, touchOcclusionMode=BLOCK_UNTRUSTED
    1024: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
adb exec-out screencap -p exit=0 (448, 112) cache/m5h-oppo-full-landscape.png masked RGB sha256=50398d79329e4f8de9754f74e9789d9245397bad159dab8a832cc8c96214035b
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --log'
probe backend=full pid=9218 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=9217 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,1350)
stress presented=1 skipped=0 finalColor=initial
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=20s input=true
display changed=1570x720 orientation=1 pos=(40,608)
loop done presented=1 skipped=0 wakeups=0
state saved on exit (40,608)
exiting cleanly pos=(40,608)
exit=0
$ adb shell 'cat /data/local/tmp/m5h.st9hpsYm/state'
40 608
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --x 902 --y 300 --state /data/local/tmp/m5h.st9hpsYm/state'
started pid=9376 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --log'
probe backend=full pid=9381 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=9376 uid=2000
binderPoolStarts=1
display=1570x720 orientation=1
density=2 source=wm-physical
state loaded (40,608)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(902,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=20s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --log'
probe backend=full pid=9381 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=9376 uid=2000
binderPoolStarts=1
display=1570x720 orientation=1
density=2 source=wm-physical
state loaded (40,608)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(902,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=20s input=true
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=13293, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[720,0][720,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[308,902][420,1350], ownerPid=9376, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb40000740b302dc0, touchOcclusionMode=BLOCK_UNTRUSTED
    913: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=13293, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[720,0][720,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[308,902][420,1350], ownerPid=9376, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb40000740b302dc0, touchOcclusionMode=BLOCK_UNTRUSTED
    913: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 1062 360 1162 460 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5h.st9hpsYm/state'
1002 400
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
not running
exit=1
PASS landscape launch and drag
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --x 40 --y 1350 --state /data/local/tmp/m5h.st9hpsYm/state'
started pid=9505 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --log'
probe backend=draw pid=9506 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=9505 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (1002,400)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,1350)
stress presented=1 skipped=0 finalColor=initial
event loop hold=20s input=false
exit=0
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
running pid=9505 log=/data/local/tmp/m5h.st9hpsYm/fps_overlay.log
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
exit=0
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#13309, id=13309, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[720,0][720,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=9505, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
      0: name=fps_overlay#13309, id=13309, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[720,0][720,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=9505, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
adb exec-out screencap -p exit=0 (448, 112) cache/m5h-oppo-draw-landscape.png masked RGB sha256=50398d79329e4f8de9754f74e9789d9245397bad159dab8a832cc8c96214035b
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh --log'
probe backend=draw pid=9506 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=9505 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (1002,400)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,1350)
stress presented=1 skipped=0 finalColor=initial
event loop hold=20s input=false
display changed=1570x720 orientation=1 pos=(40,608)
loop done presented=1 skipped=0 wakeups=0
state saved on exit (40,608)
exiting cleanly pos=(40,608)
exit=0
$ adb shell 'cat /data/local/tmp/m5h.st9hpsYm/state'
40 608
exit=0
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS v4 pixels, input, restored drag position, full and draw rotation
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb shell 'cmd window fixed-to-user-rotation default'
exit=0
$ adb shell 'settings put system accelerometer_rotation 0'
exit=0
$ adb shell 'settings put system user_rotation 0'
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system accelerometer_rotation'
0
exit=0
$ adb shell 'settings get system user_rotation'
0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'timeout 90 /data/local/tmp/m5h.st9hpsYm/fps-overlay --stats --stress-frames 60 --stress-runs 20 --hold-secs 2 --verbose'
probe backend=full pid=9711 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
adb exec-out screencap -p exit=0 (720, 1570) cache/m5h-oppo-full1.png (0, 0, 255) 45760
$ adb shell 'ls /proc/9710/fd | wc -l'
12
exit=0
$ adb shell 'dumpsys meminfo -s 9710 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    15925            TOTAL RSS:    26832      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/9710/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=1/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=2/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=56 wakeups=1
exiting cleanly pos=(40,300)
stress run=3/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
input attached fd=20 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=56 wakeups=1
exiting cleanly pos=(40,300)
stress run=4/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
input attached fd=23 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
$ adb shell 'ls /proc/9710/fd | wc -l'
19
exit=0
$ adb shell 'dumpsys meminfo -s 9710 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    15977            TOTAL RSS:    26884      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/9710/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=56 wakeups=1
exiting cleanly pos=(40,300)
stress run=5/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=6/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=7/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=56 wakeups=1
exiting cleanly pos=(40,300)
stress run=8/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=9/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=55 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
$ adb shell 'ls /proc/9710/fd | wc -l'
19
exit=0
$ adb shell 'dumpsys meminfo -s 9710 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    16045            TOTAL RSS:    26952      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/9710/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=55 wakeups=1
exiting cleanly pos=(40,300)
stress run=10/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=56 wakeups=1
exiting cleanly pos=(40,300)
stress run=11/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=56 wakeups=1
exiting cleanly pos=(40,300)
stress run=12/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=13/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=14/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
$ adb shell 'ls /proc/9710/fd | wc -l'
19
exit=0
$ adb shell 'dumpsys meminfo -s 9710 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    16109            TOTAL RSS:    27012      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/9710/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=15/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=16/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=56 wakeups=1
exiting cleanly pos=(40,300)
stress run=17/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=18/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=19/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=9710 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
adb exec-out screencap -p exit=0 (720, 1570) cache/m5h-oppo-full20.png (0, 0, 255) 45760
$ adb shell 'ls /proc/9710/fd | wc -l'
19
exit=0
$ adb shell 'dumpsys meminfo -s 9710 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    16117            TOTAL RSS:    27020      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/9710/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
cat: /proc/9710/maps: No such file or directory
exit=0
exit=0
$ adb shell 'rm -f /data/local/tmp/m5h.st9hpsYm/fps-overlay /data/local/tmp/m5h.st9hpsYm/compat /data/local/tmp/m5h.st9hpsYm/measure.sh /data/local/tmp/m5h.st9hpsYm/session.log /data/local/tmp/m5h.st9hpsYm/fps_overlay.sh /data/local/tmp/m5h.st9hpsYm/fps_overlay.log /data/local/tmp/m5h.st9hpsYm/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5h.st9hpsYm'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
Traceback (most recent call last):
  File "<stdin>", line 22, in <module>
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5h_device.py", line 180, in regression
    stress(program, backend, prefix)
    ~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5e_device.py", line 70, in stress
    check_maps(pid, mode)
    ~~~~~~~~~~^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5d_device.py", line 82, in check_maps
    assert 'libbinder_ndk.so' in libs and not re.search(r'lib(artd?|android_runtime)[.]so', libs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
exit=1
```

</details>

### OPPO repeated stress, touch routing, input failures and first update attempt

<details>
<summary>Transcript 13 · 1,743 lines</summary>

```text
$ ANDROID_SERIAL=OPPO_WIFI_1 PYTHONPATH=tests python3 -B - <<'PY'
import os, time
from m5h_device import (OPPO, ROOT, OUTPUT, PIXEL_REFERENCE, check_artifacts, adb, shell, install,
                        staging, regression, cleanup, visuals, switches, visual, stress,
                        m5f_device, ota, failures, Path, TemporaryDirectory)
from m5g_device import focus
print('ANDROID_SERIAL='+os.environ['ANDROID_SERIAL'])
assert adb('get-serialno') == os.environ['ANDROID_SERIAL']
assert shell('getprop ro.serialno') == 'OPPO_USB'
assert OPPO.preflight() == 4096
check_artifacts()
assert 'PASS cold, full live with touch' in Path('cache/m5h-wifi-qualify.log').read_text()
assert Path('cache/m5h-wifi-collect.log').read_text().endswith('PASS OPPO release soak and cleanup\n')
prefix = 'm5h-oppo'
with staging() as d:
    program=d+'/fps-overlay'
    ctl='sh '+d+'/fps_overlay.sh'
    install(OUTPUT,program)
    passive = shell(program+' --compat')
    assert 'qualified=true' in passive and 'binderPoolStarts=0' in passive
    assert OPPO.fingerprint in passive and 'package=1 abi=4 full=true draw=true' in passive
    assert focus() == ('8652', False)
    install(ROOT/'scripts/device_run.sh', d+'/fps_overlay.sh')
    for backend in ('full', 'draw'):
        stress(program, backend, prefix)
        cleanup()
    for test in ('routing', 'downgrade'):
        assert focus() == ('8652', False)
        m5f_device.run(test, OPPO)
    ota(d, OPPO)
    shell('rm -f '+d+'/state')
    with TemporaryDirectory(dir=ROOT/'target') as tmp:
        failures(Path(tmp), d, ctl, program)
assert OPPO.preflight() == 4096
print('PASS requested OPPO regression checks and teardown')
PY
ANDROID_SERIAL=OPPO_WIFI_1
$ adb get-serialno
OPPO_WIFI_1
exit=0
$ adb shell 'getprop ro.serialno'
OPPO_USB
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
target/m5a-v4 sha256=9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d
target/m5c-v4 sha256=fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97
target/aarch64-linux-android/release/fps-overlay sha256=155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5h.XXXXXXXX'
/data/local/tmp/m5h.w8qylEhZ
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5h.w8qylEhZ/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 67.9 MB/s (1166104 bytes in 0.016s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.w8qylEhZ/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.w8qylEhZ/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5h.w8qylEhZ/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5h.w8qylEhZ/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5h.w8qylEhZ/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 1.8 MB/s (2407 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.w8qylEhZ/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.w8qylEhZ/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5h.w8qylEhZ/fps_overlay.sh
exit=0
$ adb shell 'timeout 130 /data/local/tmp/m5h.w8qylEhZ/fps-overlay --stats --stress-frames 60 --stress-runs 20 --hold-secs 4 --verbose'
probe backend=full pid=10343 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
adb exec-out screencap -p exit=0 (720, 1570) cache/m5h-oppo-full1.png (0, 0, 255) 45760
$ adb shell 'ls /proc/10342/fd | wc -l'
19
exit=0
$ adb shell 'dumpsys meminfo -s 10342 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    15887            TOTAL RSS:    26636      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/10342/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=1/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=2/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=3/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=4/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
$ adb shell 'ls /proc/10342/fd | wc -l'
19
exit=0
$ adb shell 'dumpsys meminfo -s 10342 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    15951            TOTAL RSS:    26700      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/10342/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=56 wakeups=1
exiting cleanly pos=(40,300)
stress run=5/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=6/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
loop done presented=60 skipped=56 wakeups=1
exiting cleanly pos=(40,300)
stress run=7/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
loop done presented=60 skipped=56 wakeups=1
exiting cleanly pos=(40,300)
stress run=8/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=9/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
$ adb shell 'ls /proc/10342/fd | wc -l'
19
exit=0
$ adb shell 'dumpsys meminfo -s 10342 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    16017            TOTAL RSS:    26764      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/10342/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=10/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=11/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=12/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=13/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=14/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
$ adb shell 'ls /proc/10342/fd | wc -l'
19
exit=0
$ adb shell 'dumpsys meminfo -s 10342 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    16085            TOTAL RSS:    26832      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/10342/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=15/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
loop done presented=60 skipped=56 wakeups=1
exiting cleanly pos=(40,300)
stress run=16/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=17/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
loop done presented=60 skipped=56 wakeups=1
exiting cleanly pos=(40,300)
stress run=18/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
loop done presented=60 skipped=56 wakeups=1
exiting cleanly pos=(40,300)
stress run=19/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10342 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=4s input=true
adb exec-out screencap -p exit=0 (720, 1570) cache/m5h-oppo-full20.png (0, 0, 255) 45760
$ adb shell 'ls /proc/10342/fd | wc -l'
19
exit=0
$ adb shell 'dumpsys meminfo -s 10342 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    16153            TOTAL RSS:    26900      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/10342/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=56 wakeups=1
exiting cleanly pos=(40,300)
stress run=20/20 detached=true drained=true
exit=0
PASS full pid=10342 20x60 drained, retries=1138, (FD, PSS KiB)=[(19, 15887), (19, 15951), (19, 16017), (19, 16085), (19, 16153)]
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'timeout 130 env FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 /data/local/tmp/m5h.w8qylEhZ/fps-overlay --stats --stress-frames 60 --stress-runs 20 --hold-secs 4 --verbose'
probe backend=draw pid=10967 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
event loop hold=4s input=false
adb exec-out screencap -p exit=0 (720, 1570) cache/m5h-oppo-draw1.png (0, 0, 255) 45760
$ adb shell 'ls /proc/10965/fd | wc -l'
18
exit=0
$ adb shell 'dumpsys meminfo -s 10965 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    15888            TOTAL RSS:    26604      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/10965/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=57 wakeups=2
exiting cleanly pos=(40,300)
stress run=1/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
event loop hold=4s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=2/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
event loop hold=4s input=false
loop done presented=60 skipped=56 wakeups=2
exiting cleanly pos=(40,300)
stress run=3/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
event loop hold=4s input=false
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=4/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
event loop hold=4s input=false
$ adb shell 'ls /proc/10965/fd | wc -l'
18
exit=0
$ adb shell 'dumpsys meminfo -s 10965 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    15956            TOTAL RSS:    26672      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/10965/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=5/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
event loop hold=4s input=false
loop done presented=60 skipped=56 wakeups=2
exiting cleanly pos=(40,300)
stress run=6/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
event loop hold=4s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=7/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
event loop hold=4s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=8/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
event loop hold=4s input=false
loop done presented=60 skipped=57 wakeups=2
exiting cleanly pos=(40,300)
stress run=9/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
event loop hold=4s input=false
$ adb shell 'ls /proc/10965/fd | wc -l'
18
exit=0
$ adb shell 'dumpsys meminfo -s 10965 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    16020            TOTAL RSS:    26736      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/10965/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=57 wakeups=2
exiting cleanly pos=(40,300)
stress run=10/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
event loop hold=4s input=false
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=11/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
event loop hold=4s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=12/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
event loop hold=4s input=false
loop done presented=60 skipped=57 wakeups=2
exiting cleanly pos=(40,300)
stress run=13/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
event loop hold=4s input=false
loop done presented=60 skipped=57 wakeups=2
exiting cleanly pos=(40,300)
stress run=14/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
event loop hold=4s input=false
$ adb shell 'ls /proc/10965/fd | wc -l'
18
exit=0
$ adb shell 'dumpsys meminfo -s 10965 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    16529            TOTAL RSS:    26800      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/10965/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=15/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
event loop hold=4s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=16/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
event loop hold=4s input=false
loop done presented=60 skipped=57 wakeups=2
exiting cleanly pos=(40,300)
stress run=17/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
event loop hold=4s input=false
loop done presented=60 skipped=56 wakeups=2
exiting cleanly pos=(40,300)
stress run=18/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
event loop hold=4s input=false
loop done presented=60 skipped=56 wakeups=2
exiting cleanly pos=(40,300)
stress run=19/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=10965 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
event loop hold=4s input=false
adb exec-out screencap -p exit=0 (720, 1570) cache/m5h-oppo-draw20.png (0, 0, 255) 45760
$ adb shell 'ls /proc/10965/fd | wc -l'
18
exit=0
$ adb shell 'dumpsys meminfo -s 10965 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    16597            TOTAL RSS:    26868      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/10965/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=20/20 detached=true drained=true
exit=0
PASS draw pid=10965 20x60 drained, retries=1143, (FD, PSS KiB)=[(18, 15888), (18, 15956), (18, 16020), (18, 16529), (18, 16597)]
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5f.XXXXXXXX'
/data/local/tmp/m5f.EJQhWW8R
exit=0
$ adb shell 'mkdir /data/local/tmp/m5f.EJQhWW8R/under'
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 2.1 MB/s (2407 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5f.EJQhWW8R/under/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 5.4 MB/s (2407 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.EJQhWW8R/under/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.EJQhWW8R/under/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5f.EJQhWW8R/under/fps_overlay.sh
exit=0
$ adb push target/tmpp71dmuht/receiver /data/local/tmp/m5f.EJQhWW8R/under/fps-overlay
target/tmpp71dmuht/receiver: 1 file pushed, 0 skipped. 54.5 MB/s (1166104 bytes in 0.020s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.EJQhWW8R/under/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.EJQhWW8R/under/fps-overlay'
737d057beac08068803670349cc2e33e2b4e7ba54f63bf88703db0f28c18f821  /data/local/tmp/m5f.EJQhWW8R/under/fps-overlay
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5f.EJQhWW8R/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 103.7 MB/s (1166104 bytes in 0.011s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.EJQhWW8R/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.EJQhWW8R/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5f.EJQhWW8R/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.EJQhWW8R/under/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/under/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 92 --y 300 --state /data/local/tmp/m5f.EJQhWW8R/under/state'
started pid=11756 log=/data/local/tmp/m5f.EJQhWW8R/under/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/under/fps_overlay.sh --log'
probe backend=full pid=11757 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/under/fps_overlay.sh --log'
probe backend=full pid=11757 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11756 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(92,300)
stress presented=1 skipped=0 finalColor=initial
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/under/fps_overlay.sh --log'
probe backend=full pid=11757 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11756 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(92,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.EJQhWW8R/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.EJQhWW8R/state'
started pid=11797 log=/data/local/tmp/m5f.EJQhWW8R/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh --log'
probe backend=full pid=11798 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh --log'
probe backend=full pid=11798 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11797 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh --log'
probe backend=full pid=11798 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11797 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'cat /proc/11797/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=13409, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=11797, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ec9300, touchOcclusionMode=BLOCK_UNTRUSTED
    913: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=13409, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=11797, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ec9300, touchOcclusionMode=BLOCK_UNTRUSTED
    913: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'dumpsys input | grep fps_underly'
      1: name=fps_underly, id=13407, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[92,300][540,412], ownerPid=11756, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531e8c430, touchOcclusionMode=BLOCK_UNTRUSTED
    758: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
      1: name=fps_underly, id=13407, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[92,300][540,412], ownerPid=11756, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531e8c430, touchOcclusionMode=BLOCK_UNTRUSTED
    758: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input motionevent DOWN 493 360'
exit=0
$ adb shell 'dumpsys input | grep -E "fps_underly|fps_overlay"'
        0 : name='fps_underly', targetFlags=FOREGROUND | SPLIT, forwardingWindowToken=0x0, mDeviceStates=-1:[touchingPointers=[Pointer(id=0, FINGER)], downTimeInTarget=93917596000000, hoveringPointers=[], pilferingPointerIds=<none>]
      0: name=fps_overlay, id=13409, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=11797, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ec9300, touchOcclusionMode=BLOCK_UNTRUSTED
      1: name=fps_underly, id=13407, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[92,300][540,412], ownerPid=11756, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531e8c430, touchOcclusionMode=BLOCK_UNTRUSTED
    913: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    758: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
        0 : name='fps_underly', targetFlags=FOREGROUND | SPLIT, forwardingWindowToken=0x0, mDeviceStates=-1:[touchingPointers=[Pointer(id=0, FINGER)], downTimeInTarget=93917596000000, hoveringPointers=[], pilferingPointerIds=<none>]
      0: name=fps_overlay, id=13409, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=11797, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ec9300, touchOcclusionMode=BLOCK_UNTRUSTED
      1: name=fps_underly, id=13407, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[92,300][540,412], ownerPid=11756, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531e8c430, touchOcclusionMode=BLOCK_UNTRUSTED
    913: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    758: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input motionevent UP 493 360'
exit=0
$ adb shell 'input swipe 493 360 593 360 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.EJQhWW8R/under/state'
192 300
exit=0
$ adb shell 'test ! -e /data/local/tmp/m5f.EJQhWW8R/state'
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=13409, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=11797, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ec9300, touchOcclusionMode=BLOCK_UNTRUSTED
    913: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=13409, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=11797, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ec9300, touchOcclusionMode=BLOCK_UNTRUSTED
    913: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input motionevent DOWN 200 360'
exit=0
$ adb shell 'input motionevent MOVE 300 360'
exit=0
$ adb shell 'input motionevent CANCEL 300 360'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.EJQhWW8R/state'
140 300
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=13409, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[140,300][588,412], ownerPid=11797, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ec9300, touchOcclusionMode=BLOCK_UNTRUSTED
    913: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=13409, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[140,300][588,412], ownerPid=11797, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ec9300, touchOcclusionMode=BLOCK_UNTRUSTED
    913: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'kill -KILL 11797'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
exit=1
$ adb shell 'dumpsys input | grep fps_overlay'
exit=1
$ adb shell 'input swipe 448 360 528 360 250'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.EJQhWW8R/under/state'
272 300
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh --stop'
not running
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/under/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/under/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS outside tap and drag, cancellation, SIGKILL and underlying drag
$ adb shell 'rm -f /data/local/tmp/m5f.EJQhWW8R/state'
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_WI_TIER=elf sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.EJQhWW8R/state'
started pid=11987 log=/data/local/tmp/m5f.EJQhWW8R/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh --log'
probe backend=full pid=11988 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh --log'
probe backend=full pid=11988 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11987 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh --log'
probe backend=full pid=11988 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11987 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=16 attachRc=0 tier=Elf layout=Aosp16/ColorOs16 pointerBase=None dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=13411, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=11987, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb40000740b300f30, touchOcclusionMode=BLOCK_UNTRUSTED
    758: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=13411, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=11987, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb40000740b300f30, touchOcclusionMode=BLOCK_UNTRUSTED
    758: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 240 360 340 460 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.EJQhWW8R/state'
140 400
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS forced elf
$ adb shell 'rm -f /data/local/tmp/m5f.EJQhWW8R/state'
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_WI_TIER=parcel sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.EJQhWW8R/state'
started pid=12092 log=/data/local/tmp/m5f.EJQhWW8R/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh --log'
probe backend=full pid=12093 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh --log'
probe backend=full pid=12093 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12092 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh --log'
probe backend=full pid=12093 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12092 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=16 attachRc=0 tier=Parcel layout=Aosp16/ColorOs16 pointerBase=None dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=13413, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=12092, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ed9d70, touchOcclusionMode=BLOCK_UNTRUSTED
    758: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=13413, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=12092, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ed9d70, touchOcclusionMode=BLOCK_UNTRUSTED
    758: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 240 360 340 460 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.EJQhWW8R/state'
140 400
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS forced parcel
$ adb shell 'rm -f /data/local/tmp/m5f.EJQhWW8R/lll'
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.EJQhWW8R/under/fps-overlay /data/local/tmp/m5f.EJQhWW8R/under/fps_overlay.sh /data/local/tmp/m5f.EJQhWW8R/under/fps_overlay.log /data/local/tmp/m5f.EJQhWW8R/under/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5f.EJQhWW8R/under'
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.EJQhWW8R/fps-overlay /data/local/tmp/m5f.EJQhWW8R/fps_overlay.sh /data/local/tmp/m5f.EJQhWW8R/fps_overlay.log /data/local/tmp/m5f.EJQhWW8R/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5f.EJQhWW8R'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'dumpsys input | grep fps_underly'
exit=1
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_underly'
exit=1
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5f.XXXXXXXX'
/data/local/tmp/m5f.msZ44azI
exit=0
$ adb shell 'mkdir /data/local/tmp/m5f.msZ44azI/under'
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 2.8 MB/s (2407 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.msZ44azI/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.msZ44azI/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5f.msZ44azI/fps_overlay.sh
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 3.4 MB/s (2407 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh
exit=0
$ adb push target/tmpgdujf35l/receiver /data/local/tmp/m5f.msZ44azI/under/fps-overlay
target/tmpgdujf35l/receiver: 1 file pushed, 0 skipped. 146.2 MB/s (1166104 bytes in 0.008s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.msZ44azI/under/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.msZ44azI/under/fps-overlay'
e8e6948cbe695f5a2e1bc6f7be4e91756786e9670d0f5a66b71b55106e918f89  /data/local/tmp/m5f.msZ44azI/under/fps-overlay
exit=0
$ adb push target/tmpgdujf35l/faults /data/local/tmp/m5f.msZ44azI/fps-overlay
target/tmpgdujf35l/faults: 1 file pushed, 0 skipped. 85.8 MB/s (1166104 bytes in 0.013s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.msZ44azI/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.msZ44azI/fps-overlay'
1d1c3a2f3037628c9add7c755757b9ad3e9cea50bb4c75d0dabdf416b6377e03  /data/local/tmp/m5f.msZ44azI/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.msZ44azI/under/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 92 --y 300 --state /data/local/tmp/m5f.msZ44azI/under/state'
started pid=12321 log=/data/local/tmp/m5f.msZ44azI/under/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --log'
probe backend=full pid=12323 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --log'
probe backend=full pid=12323 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12321 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --log'
probe backend=full pid=12323 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12321 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(92,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.msZ44azI/state'
exit=0
$ adb shell 'M5F_CASE=malformed sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.msZ44azI/state'
started pid=12363 log=/data/local/tmp/m5f.msZ44azI/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --log'
probe backend=full pid=12364 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --log'
probe backend=full pid=12364 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12363 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --log'
probe backend=full pid=12364 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12363 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=9 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=25s input=true
WARN draw-only: invalid motion packet; old target removed, detach=0
exit=0
$ adb shell 'cat /proc/12363/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#13418, id=13418, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=12363, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
      0: name=fps_overlay#13418, id=13418, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=12363, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#13418 z=2000000}
exit=0
$ adb shell 'dumpsys input | grep fps_underly'
      1: name=fps_underly, id=13415, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[92,300][540,412], ownerPid=12321, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ec92d0, touchOcclusionMode=BLOCK_UNTRUSTED
    978: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
      1: name=fps_underly, id=13415, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[92,300][540,412], ownerPid=12321, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ec92d0, touchOcclusionMode=BLOCK_UNTRUSTED
    978: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 400 360 480 360 250'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.msZ44azI/under/state'
171 300
exit=0
$ adb shell 'test ! -e /data/local/tmp/m5f.msZ44azI/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS downgrade malformed
$ adb shell 'rm -f /data/local/tmp/m5f.msZ44azI/under/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 92 --y 300 --state /data/local/tmp/m5f.msZ44azI/under/state'
started pid=12487 log=/data/local/tmp/m5f.msZ44azI/under/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --log'
probe backend=full pid=12488 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --log'
probe backend=full pid=12488 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12487 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --log'
probe backend=full pid=12488 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12487 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(92,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.msZ44azI/state'
exit=0
$ adb shell 'M5F_CASE=disconnect sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.msZ44azI/state'
started pid=12532 log=/data/local/tmp/m5f.msZ44azI/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --log'
probe backend=full pid=12533 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --log'
probe backend=full pid=12533 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12532 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --log'
probe backend=full pid=12533 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12532 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=9 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=25s input=true
WARN draw-only: input channel disconnected; old target removed, detach=0
exit=0
$ adb shell 'cat /proc/12532/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#13423, id=13423, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=12532, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
      0: name=fps_overlay#13423, id=13423, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=12532, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#13423 z=2000000}
exit=0
$ adb shell 'dumpsys input | grep fps_underly'
      1: name=fps_underly, id=13420, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[92,300][540,412], ownerPid=12487, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ed9d70, touchOcclusionMode=BLOCK_UNTRUSTED
    978: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
      1: name=fps_underly, id=13420, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[92,300][540,412], ownerPid=12487, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ed9d70, touchOcclusionMode=BLOCK_UNTRUSTED
    978: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 400 360 480 360 250'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.msZ44azI/under/state'
172 300
exit=0
$ adb shell 'test ! -e /data/local/tmp/m5f.msZ44azI/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS downgrade disconnect
$ adb shell 'rm -f /data/local/tmp/m5f.msZ44azI/under/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 92 --y 300 --state /data/local/tmp/m5f.msZ44azI/under/state'
started pid=12662 log=/data/local/tmp/m5f.msZ44azI/under/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --log'
probe backend=full pid=12665 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --log'
probe backend=full pid=12665 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12662 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(92,300)
stress presented=1 skipped=0 finalColor=initial
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --log'
probe backend=full pid=12665 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12662 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(92,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.msZ44azI/state'
exit=0
$ adb shell 'M5F_CASE=stall sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.msZ44azI/state'
started pid=12715 log=/data/local/tmp/m5f.msZ44azI/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --log'
probe backend=full pid=12716 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --log'
probe backend=full pid=12716 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12715 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --log'
probe backend=full pid=12716 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12715 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=9 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --log'
probe backend=full pid=12716 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12715 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=9 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=25s input=true
WARN draw-only: input acknowledgement stalled; old target removed, detach=0
exit=0
$ adb shell 'cat /proc/12715/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#13428, id=13428, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=12715, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
      0: name=fps_overlay#13428, id=13428, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=12715, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#13428 z=2000000}
exit=0
$ adb shell 'dumpsys input | grep fps_underly'
      1: name=fps_underly, id=13425, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[92,300][540,412], ownerPid=12662, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ed9cb0, touchOcclusionMode=BLOCK_UNTRUSTED
    978: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
      1: name=fps_underly, id=13425, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[92,300][540,412], ownerPid=12662, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ed9cb0, touchOcclusionMode=BLOCK_UNTRUSTED
    978: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 400 360 480 360 250'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.msZ44azI/under/state'
172 300
exit=0
$ adb shell 'test ! -e /data/local/tmp/m5f.msZ44azI/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS downgrade stall
$ adb shell 'rm -f /data/local/tmp/m5f.msZ44azI/under/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 92 --y 300 --state /data/local/tmp/m5f.msZ44azI/under/state'
started pid=12848 log=/data/local/tmp/m5f.msZ44azI/under/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --log'
probe backend=full pid=12849 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --log'
probe backend=full pid=12849 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12848 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --log'
probe backend=full pid=12849 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12848 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(92,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.msZ44azI/state'
exit=0
$ adb shell 'M5F_CASE=region sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.msZ44azI/state'
started pid=12892 log=/data/local/tmp/m5f.msZ44azI/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --log'
probe backend=full pid=12894 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --log'
probe backend=full pid=12894 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12892 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --log'
probe backend=full pid=12894 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12892 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --log'
probe backend=full pid=12894 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12892 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
WARN draw-only: dispatcher did not confirm bounded input rc=0 detach=0; old target removed
event loop hold=25s input=false
exit=0
$ adb shell 'cat /proc/12892/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#13433, id=13433, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=12892, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
      0: name=fps_overlay#13433, id=13433, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=12892, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#13433 z=2000000}
exit=0
$ adb shell 'dumpsys input | grep fps_underly'
      1: name=fps_underly, id=13430, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[92,300][540,412], ownerPid=12848, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ed8000, touchOcclusionMode=BLOCK_UNTRUSTED
    911: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
      1: name=fps_underly, id=13430, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[92,300][540,412], ownerPid=12848, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ed8000, touchOcclusionMode=BLOCK_UNTRUSTED
    911: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 400 360 480 360 250'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.msZ44azI/under/state'
172 300
exit=0
$ adb shell 'test ! -e /data/local/tmp/m5f.msZ44azI/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS downgrade region
$ adb shell 'M5F_CASE=cleanup /data/local/tmp/m5f.msZ44azI/fps-overlay --stress-frames 1 --hold-secs 2'
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=13035 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=circle buffer=112x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=9 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=2s input=true
loop done presented=1 skipped=0 wakeups=1
graphics test unavailable: input cleanup unconfirmed: invalid motion packet; remove=Some(0) destroy=-110
exit=1
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS no replacement on unconfirmed cleanup
$ adb shell 'rm -f /data/local/tmp/m5f.msZ44azI/lll'
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.msZ44azI/under/fps-overlay /data/local/tmp/m5f.msZ44azI/under/fps_overlay.sh /data/local/tmp/m5f.msZ44azI/under/fps_overlay.log /data/local/tmp/m5f.msZ44azI/under/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5f.msZ44azI/under'
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.msZ44azI/fps-overlay /data/local/tmp/m5f.msZ44azI/fps_overlay.sh /data/local/tmp/m5f.msZ44azI/fps_overlay.log /data/local/tmp/m5f.msZ44azI/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5f.msZ44azI'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'dumpsys input | grep fps_underly'
exit=1
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_underly'
exit=1
$ adb push target/tmpbew2_adp/ota /data/local/tmp/m5h.w8qylEhZ/fps-overlay
target/tmpbew2_adp/ota: 1 file pushed, 0 skipped. 95.1 MB/s (1166104 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.w8qylEhZ/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.w8qylEhZ/fps-overlay'
b4ef1e6eed4928ef2c88a807646a610a42d7513fa745b06c6f8abcfb5fe9137c  /data/local/tmp/m5h.w8qylEhZ/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5h.w8qylEhZ/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
fixture ABI=1 build_id=1c9fc095e1e043e88d0eba4d716d767676ef17a8
$ adb push target/tmpbew2_adp/provider1.so /data/local/tmp/m5h.w8qylEhZ/libfixture.so
target/tmpbew2_adp/provider1.so: 1 file pushed, 0 skipped. 6.3 MB/s (3600 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.w8qylEhZ/libfixture.so'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.w8qylEhZ/libfixture.so'
660b3d96a859aedb2b8f62dd2655887538c005719021d6a47da8e9d0a50cc143  /data/local/tmp/m5h.w8qylEhZ/libfixture.so
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.w8qylEhZ/fps-overlay'
b4ef1e6eed4928ef2c88a807646a610a42d7513fa745b06c6f8abcfb5fe9137c  /data/local/tmp/m5h.w8qylEhZ/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5h.w8qylEhZ/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell '/data/local/tmp/m5h.w8qylEhZ/fps-overlay --stats --verbose --hold-secs 8'
probe backend=full pid=13129 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=13126 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=8s input=true
loop done presented=1 skipped=0 wakeups=0
FPS callback unregistered task=8652 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'rm -f /data/local/tmp/m5h.w8qylEhZ/libfixture.so'
exit=0
$ adb shell 'rm -f /data/local/tmp/m5h.w8qylEhZ/fps-overlay /data/local/tmp/m5h.w8qylEhZ/compat /data/local/tmp/m5h.w8qylEhZ/measure.sh /data/local/tmp/m5h.w8qylEhZ/session.log /data/local/tmp/m5h.w8qylEhZ/fps_overlay.sh /data/local/tmp/m5h.w8qylEhZ/fps_overlay.log /data/local/tmp/m5h.w8qylEhZ/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5h.w8qylEhZ'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
Traceback (most recent call last):
  File "<stdin>", line 29, in <module>
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5g_device.py", line 294, in ota
    verify_live(log, profile)
    ~~~~~~~~~~~^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5g_device.py", line 37, in verify_live
    tasks = check_log(log)
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5c_device.py", line 48, in check_log
    assert 'live fps task=' in log and 'exiting cleanly' in log
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
exit=1
```

</details>

### OPPO draw-only layer recreation samples

<details>
<summary>Transcript 14 · 272 lines</summary>

```text
$ ANDROID_SERIAL=OPPO_WIFI_1 PYTHONPATH=tests python3 -B - <<'PY'
import os, time
from m5h_device import (OPPO, ROOT, OUTPUT, PIXEL_REFERENCE, check_artifacts, adb, shell, install,
                        staging, regression, cleanup, visuals, switches, visual, stress,
                        m5f_device, ota, failures, Path, TemporaryDirectory)
from m5g_device import focus
print('ANDROID_SERIAL='+os.environ['ANDROID_SERIAL'])
assert adb('get-serialno') == os.environ['ANDROID_SERIAL']
assert shell('getprop ro.serialno') == 'OPPO_USB'
assert OPPO.preflight() == 4096
check_artifacts()
assert 'PASS cold, full live with touch' in Path('cache/m5h-wifi-qualify.log').read_text()
assert Path('cache/m5h-wifi-collect.log').read_text().endswith('PASS OPPO release soak and cleanup\n')
prefix = 'm5h-oppo'
with staging() as d:
    program=d+'/fps-overlay'
    ctl='sh '+d+'/fps_overlay.sh'
    install(OUTPUT,program)
    passive = shell(program+' --compat')
    assert 'qualified=true' in passive and 'binderPoolStarts=0' in passive
    assert OPPO.fingerprint in passive and 'package=1 abi=4 full=true draw=true' in passive
    import shlex, subprocess
    script = r'''set -eu
log=session.log
FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 ./fps-overlay --stats --stress-frames 3 --stress-runs 180 --hold-secs 0 > "$log" 2>&1 &
p=$!
trap 'kill -TERM "$p" 2>/dev/null || true' EXIT
printf '%s\n' 'layers-drained PSS Anon File PrivateDirty SwapPSS RSS (KiB)'
while kill -0 "$p" 2>/dev/null; do
    n=$(grep -c 'detached=true drained=true' "$log" || true)
    if [ "$n" -gt 0 ]; then
        awk -v n="$n" '/^Pss:/ {p=$2} /^Pss_Anon:/ {a=$2} /^Pss_File:/ {f=$2} /^Private_Dirty:/ {d=$2} /^SwapPss:/ {s=$2} /^Rss:/ {r=$2} END {if(p) print n,p,a,f,d,s,r}' /proc/"$p"/smaps_rollup || true
    fi
    sleep 0.35
done
wait "$p"
trap - EXIT
grep -m1 'backend=draw abi=4' "$log"
grep -c 'stress presented=3 skipped=.* finalColor=blue' "$log"
grep -c '^stress run=.*detached=true drained=true' "$log"
tail -1 "$log"'''
    command = ['adb','shell','cd ' + d + ' && timeout 85 sh -c ' + shlex.quote(script)]
    print('$',shlex.join(command),flush=True)
    result = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=100)
    print(result.stdout, end='')
    print('exit='+str(result.returncode), flush=True)
    result.check_returncode()
    assert result.stdout.splitlines()[-3:] == ['180','180','stress run=180/180 detached=true drained=true']
    cleanup()
assert OPPO.preflight() == 4096
print('PASS draw-only extended layer count and cleanup')
PY
ANDROID_SERIAL=OPPO_WIFI_1
$ adb get-serialno
OPPO_WIFI_1
exit=0
$ adb shell 'getprop ro.serialno'
OPPO_USB
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
target/m5a-v4 sha256=9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d
target/m5c-v4 sha256=fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97
target/aarch64-linux-android/release/fps-overlay sha256=155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5h.XXXXXXXX'
/data/local/tmp/m5h.gFzsaodD
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5h.gFzsaodD/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 58.8 MB/s (1166104 bytes in 0.019s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.gFzsaodD/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.gFzsaodD/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5h.gFzsaodD/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5h.gFzsaodD/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell 'cd /data/local/tmp/m5h.gFzsaodD && timeout 85 sh -c '"'"'set -eu
log=session.log
FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 ./fps-overlay --stats --stress-frames 3 --stress-runs 180 --hold-secs 0 > "$log" 2>&1 &
p=$!
trap '"'"'"'"'"'"'"'"'kill -TERM "$p" 2>/dev/null || true'"'"'"'"'"'"'"'"' EXIT
printf '"'"'"'"'"'"'"'"'%s\n'"'"'"'"'"'"'"'"' '"'"'"'"'"'"'"'"'layers-drained PSS Anon File PrivateDirty SwapPSS RSS (KiB)'"'"'"'"'"'"'"'"'
while kill -0 "$p" 2>/dev/null; do
    n=$(grep -c '"'"'"'"'"'"'"'"'detached=true drained=true'"'"'"'"'"'"'"'"' "$log" || true)
    if [ "$n" -gt 0 ]; then
        awk -v n="$n" '"'"'"'"'"'"'"'"'/^Pss:/ {p=$2} /^Pss_Anon:/ {a=$2} /^Pss_File:/ {f=$2} /^Private_Dirty:/ {d=$2} /^SwapPss:/ {s=$2} /^Rss:/ {r=$2} END {if(p) print n,p,a,f,d,s,r}'"'"'"'"'"'"'"'"' /proc/"$p"/smaps_rollup || true
    fi
    sleep 0.35
done
wait "$p"
trap - EXIT
grep -m1 '"'"'"'"'"'"'"'"'backend=draw abi=4'"'"'"'"'"'"'"'"' "$log"
grep -c '"'"'"'"'"'"'"'"'stress presented=3 skipped=.* finalColor=blue'"'"'"'"'"'"'"'"' "$log"
grep -c '"'"'"'"'"'"'"'"'^stress run=.*detached=true drained=true'"'"'"'"'"'"'"'"' "$log"
tail -1 "$log"'"'"''
layers-drained PSS Anon File PrivateDirty SwapPSS RSS (KiB)
1 5848 2608 3229 3196 0 16080
3 10056 6816 3229 7404 0 20288
5 16088 12848 3229 12856 0 26320
7 10536 7296 3229 7304 0 20768
10 5916 2676 3229 2684 0 16148
12 15824 12584 3229 12592 0 26056
14 17052 13812 3229 13820 0 27284
17 5924 2684 3229 2692 0 16156
19 14000 10760 3229 10768 0 24232
21 5932 2692 3229 2700 0 16164
24 5932 2692 3229 2700 0 16164
26 16288 13048 3229 13056 0 26520
28 16920 13680 3229 13688 0 27152
31 5944 2704 3229 2712 0 16176
33 5948 2708 3229 2716 0 16180
35 5948 2708 3229 2716 0 16180
37 13660 10420 3229 10428 0 23892
40 5956 2716 3229 2724 0 16188
42 14872 11632 3229 11640 0 25104
44 16856 13616 3229 13624 0 27088
46 12428 9188 3229 9196 0 22660
49 5964 2724 3229 2732 0 16196
50 5972 2732 3229 2740 0 16204
53 11448 8208 3229 8216 0 21680
55 5976 2736 3229 2744 0 16208
58 10044 6804 3229 6812 0 20276
60 16524 13284 3229 13292 0 26756
63 5984 2744 3229 2752 0 16216
65 11976 8736 3229 8744 0 22208
67 14188 10948 3229 10956 0 24420
69 5992 2752 3229 2760 0 16224
72 10080 6840 3229 6848 0 20312
74 10344 7104 3229 7112 0 20576
76 6000 2760 3229 2768 0 16232
79 9096 5856 3229 5864 0 19328
81 15296 12056 3229 12064 0 25528
84 6008 2768 3229 2776 0 16240
86 6012 2772 3229 2780 0 16244
88 16176 12936 3229 12944 0 26408
90 17200 13960 3229 13968 0 27432
92 11416 8176 3229 8184 0 21648
94 10312 7072 3229 7080 0 20544
96 6024 2784 3229 2792 0 16256
98 12372 9132 3229 9140 0 22604
100 16572 13332 3229 13340 0 26804
102 6032 2792 3229 2800 0 16264
105 7052 3812 3229 3820 0 17284
107 12448 9208 3229 9216 0 22680
109 11480 8240 3229 8248 0 21712
111 6040 2800 3229 2808 0 16272
113 9216 5976 3229 5984 0 19448
115 16592 13352 3229 13360 0 26824
117 15080 11840 3229 11848 0 25312
120 6048 2808 3229 2816 0 16280
122 6052 2812 3229 2820 0 16284
124 17656 14416 3229 14424 0 27888
126 6056 2816 3229 2824 0 16288
129 6060 2820 3229 2828 0 16292
131 17936 14696 3229 14704 0 28168
134 6064 2824 3229 2832 0 16296
136 6068 2828 3229 2836 0 16300
138 7448 4208 3229 4216 0 17680
140 15932 12692 3229 12700 0 26164
142 16620 13380 3229 13388 0 26852
144 6076 2836 3229 2844 0 16308
147 6080 2840 3229 2848 0 16312
149 14964 11724 3229 11732 0 25196
151 6084 2844 3229 2852 0 16316
154 6088 2848 3229 2856 0 16320
156 6092 2852 3229 2860 0 16324
158 14600 11360 3229 11368 0 24832
161 6096 2856 3229 2864 0 16328
162 6096 2856 3229 2864 0 16328
165 10500 7260 3229 7268 0 20732
167 11180 7940 3229 7948 0 21412
170 6104 2864 3229 2872 0 16336
172 14816 11576 3229 11584 0 25048
175 7424 4184 3229 4192 0 17656
177 10500 7260 3229 7268 0 20732
179 11884 8644 3229 8652 0 22116
backend=draw abi=4
180
180
stress run=180/180 detached=true drained=true
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'rm -f /data/local/tmp/m5h.gFzsaodD/fps-overlay /data/local/tmp/m5h.gFzsaodD/compat /data/local/tmp/m5h.gFzsaodD/measure.sh /data/local/tmp/m5h.gFzsaodD/session.log /data/local/tmp/m5h.gFzsaodD/fps_overlay.sh /data/local/tmp/m5h.gFzsaodD/fps_overlay.log /data/local/tmp/m5h.gFzsaodD/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5h.gFzsaodD'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
PASS draw-only extended layer count and cleanup
exit=0
```

</details>

### OPPO provider update, rollback and seven startup failures

<details>
<summary>Transcript 15 · 1,099 lines</summary>

```text
$ ANDROID_SERIAL=OPPO_WIFI_1 PYTHONPATH=tests python3 -B - <<'PY'
import os, time
from m5h_device import (OPPO, ROOT, OUTPUT, PIXEL_REFERENCE, check_artifacts, adb, shell, install,
                        staging, regression, cleanup, visuals, switches, visual, stress,
                        m5f_device, ota, failures, Path, TemporaryDirectory)
from m5g_device import focus
print('ANDROID_SERIAL='+os.environ['ANDROID_SERIAL'])
assert adb('get-serialno') == os.environ['ANDROID_SERIAL']
assert shell('getprop ro.serialno') == 'OPPO_USB'
assert OPPO.preflight() == 4096
check_artifacts()
assert 'PASS cold, full live with touch' in Path('cache/m5h-wifi-qualify.log').read_text()
assert Path('cache/m5h-wifi-collect.log').read_text().endswith('PASS OPPO release soak and cleanup\n')
prefix = 'm5h-oppo'
with staging() as d:
    program=d+'/fps-overlay'
    ctl='sh '+d+'/fps_overlay.sh'
    install(OUTPUT,program)
    passive = shell(program+' --compat')
    assert 'qualified=true' in passive and 'binderPoolStarts=0' in passive
    assert OPPO.fingerprint in passive and 'package=1 abi=4 full=true draw=true' in passive
    assert focus() == ('8652', False)
    ota(d, OPPO)
    shell('rm -f '+d+'/state')
    with TemporaryDirectory(dir=ROOT/'target') as tmp:
        failures(Path(tmp), d, ctl, program)
assert OPPO.preflight() == 4096
print('PASS requested OPPO regression checks and teardown')
PY
ANDROID_SERIAL=OPPO_WIFI_1
$ adb get-serialno
OPPO_WIFI_1
exit=0
$ adb shell 'getprop ro.serialno'
OPPO_USB
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
target/m5a-v4 sha256=9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d
target/m5c-v4 sha256=fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97
target/aarch64-linux-android/release/fps-overlay sha256=155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5h.XXXXXXXX'
/data/local/tmp/m5h.atjzeKTD
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5h.atjzeKTD/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 80.5 MB/s (1166104 bytes in 0.014s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.atjzeKTD/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.atjzeKTD/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5h.atjzeKTD/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 0.3 MB/s (2407 bytes in 0.007s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh
exit=0
$ adb push target/tmp6ytt5bxp/ota /data/local/tmp/m5h.atjzeKTD/fps-overlay
target/tmp6ytt5bxp/ota: 1 file pushed, 0 skipped. 90.2 MB/s (1166104 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.atjzeKTD/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.atjzeKTD/fps-overlay'
e2cceb82f25a239668ac6f2cb06d73f5777a50dd118e3016617bca7de880e936  /data/local/tmp/m5h.atjzeKTD/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
fixture ABI=1 build_id=1c9fc095e1e043e88d0eba4d716d767676ef17a8
$ adb push target/tmp6ytt5bxp/provider1.so /data/local/tmp/m5h.atjzeKTD/libfixture.so
target/tmp6ytt5bxp/provider1.so: 1 file pushed, 0 skipped. 3.4 MB/s (3600 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.atjzeKTD/libfixture.so'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.atjzeKTD/libfixture.so'
660b3d96a859aedb2b8f62dd2655887538c005719021d6a47da8e9d0a50cc143  /data/local/tmp/m5h.atjzeKTD/libfixture.so
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.atjzeKTD/fps-overlay'
e2cceb82f25a239668ac6f2cb06d73f5777a50dd118e3016617bca7de880e936  /data/local/tmp/m5h.atjzeKTD/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --hold-secs 25 --stats --verbose'
started pid=15091 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=15091 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=full abi=4
live fps task=8652 fps=0 samples=1 avg=0 min=0 max=0
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --log'
probe backend=full pid=15092 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=15091 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=25s input=true
live fps task=8652 fps=0 samples=1 avg=0 min=0 max=0
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=8652 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
fixture ABI=2 build_id=aa1e7fddbd1160076da47e86eabf5c1b7bc4802e
$ adb push target/tmp6ytt5bxp/provider2.so /data/local/tmp/m5h.atjzeKTD/libfixture.so
target/tmp6ytt5bxp/provider2.so: 1 file pushed, 0 skipped. 1.3 MB/s (3600 bytes in 0.003s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.atjzeKTD/libfixture.so'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.atjzeKTD/libfixture.so'
009b8d720c6eeb2e19b1e43833f00f7923929103cd02c0b000629072b588de63  /data/local/tmp/m5h.atjzeKTD/libfixture.so
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.atjzeKTD/fps-overlay'
e2cceb82f25a239668ac6f2cb06d73f5777a50dd118e3016617bca7de880e936  /data/local/tmp/m5h.atjzeKTD/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --hold-secs 25 --stats --verbose'
started pid=15172 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=15172 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: input: channel unavailable
FPS callback registered task=8652 generation=1; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=15172 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: input: channel unavailable
FPS callback registered task=8652 generation=1; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=15172 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: input: channel unavailable
FPS callback registered task=8652 generation=1; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=15172 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: input: channel unavailable
live fps task=8652 fps=0 samples=1 avg=0 min=0 max=0
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --log'
probe backend=full pid=15173 parentPoolStarts=0
probe backend=draw pid=15180 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: input: channel unavailable
fps-overlay 0.1.0 shimVersion=4 pid=15172 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
event loop hold=25s input=false
live fps task=8652 fps=0 samples=1 avg=0 min=0 max=0
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=8652 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
fixture ABI=1 build_id=1c9fc095e1e043e88d0eba4d716d767676ef17a8
$ adb push target/tmp6ytt5bxp/provider1.so /data/local/tmp/m5h.atjzeKTD/libfixture.so
target/tmp6ytt5bxp/provider1.so: 1 file pushed, 0 skipped. 4.8 MB/s (3600 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.atjzeKTD/libfixture.so'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.atjzeKTD/libfixture.so'
660b3d96a859aedb2b8f62dd2655887538c005719021d6a47da8e9d0a50cc143  /data/local/tmp/m5h.atjzeKTD/libfixture.so
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.atjzeKTD/fps-overlay'
e2cceb82f25a239668ac6f2cb06d73f5777a50dd118e3016617bca7de880e936  /data/local/tmp/m5h.atjzeKTD/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --hold-secs 25 --stats --verbose'
started pid=15297 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=15297 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=full abi=4
live fps task=8652 fps=0 samples=1 avg=0 min=0 max=0
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --log'
probe backend=full pid=15298 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=15297 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=25s input=true
live fps task=8652 fps=0 samples=1 avg=0 min=0 max=0
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=8652 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'rm -f /data/local/tmp/m5h.atjzeKTD/libfixture.so'
exit=0
PASS same SDK, fingerprint and bundle; changed provider then rollback: full -> draw -> full
$ adb shell 'rm -f /data/local/tmp/m5h.atjzeKTD/state'
exit=0
TEST input
$ adb push target/tmpy1283t11/input /data/local/tmp/m5h.atjzeKTD/fps-overlay
target/tmpy1283t11/input: 1 file pushed, 0 skipped. 87.9 MB/s (1113512 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.atjzeKTD/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.atjzeKTD/fps-overlay'
ab8cc3119bd033a466e47bbe9d80b49c8585e3d2408a2d42c261f018b22ce815  /data/local/tmp/m5h.atjzeKTD/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=15386 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=15386 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: load: dlopen failed: cannot locate symbol "_ZN7android3gui16XindowInfoHandleC1Ev" referenced by "/data/local/tmp/m5h.atjzeKTD/fps-overlay"...
FPS callback registered task=8652 generation=1; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=15386 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: load: dlopen failed: cannot locate symbol "_ZN7android3gui16XindowInfoHandleC1Ev" referenced by "/data/local/tmp/m5h.atjzeKTD/fps-overlay"...
FPS callback registered task=8652 generation=1; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=15386 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: load: dlopen failed: cannot locate symbol "_ZN7android3gui16XindowInfoHandleC1Ev" referenced by "/data/local/tmp/m5h.atjzeKTD/fps-overlay"...
FPS callback registered task=8652 generation=1; waiting for first sample
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/ #8652 type=home / {found=1} END {print found+0}'"'"''
1
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.Settings$DevelopmentSettingsDashboardActivity
TotalTime: 981
WaitTime: 1050
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8667 settings
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8667 settings
exit=0
$ adb shell 'input keyevent KEYCODE_HOME'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=15386 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: load: dlopen failed: cannot locate symbol "_ZN7android3gui16XindowInfoHandleC1Ev" referenced by "/data/local/tmp/m5h.atjzeKTD/fps-overlay"...
live fps task=8652 fps=7 samples=1 avg=7 min=7 max=7
exit=0
$ adb shell 'cat /proc/15386/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#13627, id=13627, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=15386, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
      0: name=fps_overlay#13627, id=13627, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=15386, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --log'
probe backend=full pid=15387 parentPoolStarts=0
probe backend=draw pid=15388 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: load: dlopen failed: cannot locate symbol "_ZN7android3gui16XindowInfoHandleC1Ev" referenced by "/data/local/tmp/m5h.atjzeKTD/fps-overlay"...
fps-overlay 0.1.0 shimVersion=4 pid=15386 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
event loop hold=20s input=false
FPS callback unregistered task=8652 generation=1
live focus task=8667 (stats reset)
FPS callback registered task=8667 generation=2; waiting for first sample
live fps task=8667 fps=38 samples=1 avg=38 min=38 max=38
live fps task=8667 fps=26 samples=2 avg=32 min=26 max=38
FPS callback unregistered task=8667 generation=2
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=3; waiting for first sample
live fps task=8652 fps=7 samples=1 avg=7 min=7 max=7
loop done presented=6 skipped=0 wakeups=14
FPS callback unregistered task=8652 generation=3
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS input draw
TEST service
$ adb push target/tmpy1283t11/service /data/local/tmp/m5h.atjzeKTD/fps-overlay
target/tmpy1283t11/service: 1 file pushed, 0 skipped. 117.8 MB/s (1113512 bytes in 0.009s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.atjzeKTD/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.atjzeKTD/fps-overlay'
520b01f355c54187e35e80ef675c14579df34151ac7061c77e058574450f8ff1  /data/local/tmp/m5h.atjzeKTD/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=15814 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=15814 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: input: channel unavailable
live fps task=8652 fps=9 samples=1 avg=9 min=9 max=9
exit=0
$ adb shell 'cat /proc/15814/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#13650, id=13650, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=15814, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
      0: name=fps_overlay#13650, id=13650, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=15814, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --log'
probe backend=full pid=15815 parentPoolStarts=0
probe backend=draw pid=15818 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: input: channel unavailable
fps-overlay 0.1.0 shimVersion=4 pid=15814 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=8652 fps=9 samples=1 avg=9 min=9 max=9
live fps task=8652 fps=2 samples=2 avg=5 min=2 max=9
loop done presented=3 skipped=0 wakeups=4
FPS callback unregistered task=8652 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS service draw
TEST gui
$ adb push target/tmpy1283t11/gui /data/local/tmp/m5h.atjzeKTD/fps-overlay
target/tmpy1283t11/gui: 1 file pushed, 0 skipped. 69.4 MB/s (1113512 bytes in 0.015s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.atjzeKTD/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.atjzeKTD/fps-overlay'
d3db2f1db9663940b432554f44ea8f288464cd1c21a9ca64732c020bf03662a9  /data/local/tmp/m5h.atjzeKTD/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --synthetic --hold-secs 1'
graphics test unavailable: full probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5h.atjzeKTD/fps-overlay"...; draw probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5h.atjzeKTD/fps-overlay"...
exit=1
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=16058 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=16058 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
WARN terminal: full probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5h.atjzeKTD/fps-overlay"...; draw probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5h.atjzeKTD/fps-overlay"...
fps-overlay terminal pid=16058 binderPoolStarts=1
live fps task=8652 fps=2 samples=1 avg=2 min=2 max=2
exit=0
$ adb shell 'cat /proc/16058/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --log'
probe backend=full pid=16059 parentPoolStarts=0
probe backend=draw pid=16060 parentPoolStarts=0
WARN terminal: full probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5h.atjzeKTD/fps-overlay"...; draw probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5h.atjzeKTD/fps-overlay"...
fps-overlay terminal pid=16058 binderPoolStarts=1
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
live fps task=8652 fps=2 samples=1 avg=2 min=2 max=2
FPS callback unregistered task=8652 generation=1
stack listener unregistered
terminal exiting cleanly
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS gui terminal
TEST variant
$ adb push target/tmpy1283t11/variant /data/local/tmp/m5h.atjzeKTD/fps-overlay
target/tmpy1283t11/variant: 1 file pushed, 0 skipped. 64.0 MB/s (1064360 bytes in 0.016s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.atjzeKTD/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.atjzeKTD/fps-overlay'
6bea1c3b5147fac98b5c9b9f4aa240d9b8d57983b9f512c9d2c022d1059badc6  /data/local/tmp/m5h.atjzeKTD/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=16235 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=16235 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: entry: incompatible v4 table
FPS callback registered task=8652 generation=1; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=16235 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: entry: incompatible v4 table
live fps task=8652 fps=1 samples=1 avg=1 min=1 max=1
exit=0
$ adb shell 'cat /proc/16235/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#13652, id=13652, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=16235, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
      0: name=fps_overlay#13652, id=13652, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=16235, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --log'
probe backend=full pid=16238 parentPoolStarts=0
probe backend=draw pid=16239 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: entry: incompatible v4 table
fps-overlay 0.1.0 shimVersion=4 pid=16235 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=8652 fps=1 samples=1 avg=1 min=1 max=1
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=8652 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS variant draw
TEST crash
$ adb push target/tmpy1283t11/crash /data/local/tmp/m5h.atjzeKTD/fps-overlay
target/tmpy1283t11/crash: 1 file pushed, 0 skipped. 50.5 MB/s (1113512 bytes in 0.021s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.atjzeKTD/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.atjzeKTD/fps-overlay'
748e88ee000c94670ebf06b89560f5c86ae371df5d6d9ed450235abbd8e39ff5  /data/local/tmp/m5h.atjzeKTD/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=17066 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=17066 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: signal 5
FPS callback registered task=8652 generation=1; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=17066 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: signal 5
FPS callback registered task=8652 generation=1; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=17066 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: signal 5
FPS callback registered task=8652 generation=1; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=17066 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: signal 5
FPS callback registered task=8652 generation=1; waiting for first sample
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/ #8652 type=home / {found=1} END {print found+0}'"'"''
1
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.Settings$DevelopmentSettingsDashboardActivity
TotalTime: 1006
WaitTime: 1032
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8667 settings
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8667 settings
exit=0
$ adb shell 'input keyevent KEYCODE_HOME'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=17066 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: signal 5
live fps task=8652 fps=10 samples=2 avg=8 min=6 max=10
exit=0
$ adb shell 'cat /proc/17066/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#13655, id=13655, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=17066, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
      0: name=fps_overlay#13655, id=13655, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=17066, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --log'
probe backend=full pid=17068 parentPoolStarts=0
probe backend=draw pid=17106 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: signal 5
fps-overlay 0.1.0 shimVersion=4 pid=17066 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=8652 fps=1 samples=1 avg=1 min=1 max=1
FPS callback unregistered task=8652 generation=1
live focus task=8667 (stats reset)
FPS callback registered task=8667 generation=2; waiting for first sample
live fps task=8667 fps=0 samples=1 avg=0 min=0 max=0
live fps task=8667 fps=38 samples=2 avg=19 min=0 max=38
live fps task=8667 fps=23 samples=3 avg=20 min=0 max=38
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
FPS callback unregistered task=8667 generation=2
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=3; waiting for first sample
live fps task=8652 fps=6 samples=1 avg=6 min=6 max=6
live fps task=8652 fps=10 samples=2 avg=8 min=6 max=10
loop done presented=9 skipped=0 wakeups=21
FPS callback unregistered task=8652 generation=3
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS crash draw
TEST timeout
$ adb push target/tmpy1283t11/timeout /data/local/tmp/m5h.atjzeKTD/fps-overlay
target/tmpy1283t11/timeout: 1 file pushed, 0 skipped. 56.8 MB/s (1113512 bytes in 0.019s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.atjzeKTD/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.atjzeKTD/fps-overlay'
a6c57a7c8760078f68dbf849c4727cb2cc52db2428c0a1f81177d29a3ec6860b  /data/local/tmp/m5h.atjzeKTD/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --hold-secs 20 --verbose --state /data/local/tmp/m5h.atjzeKTD/state'
started pid=17797 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=17797 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --log'
probe backend=full pid=17798 parentPoolStarts=0
exit=0
$ adb shell 'ls -l /proc/17798/fd | grep fps_overlay.lock'
exit=1
$ adb shell 'dumpsys input | grep fps_probe_'
      0: name=fps_probe_17798, id=13676, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[-31,-31][-23,-23], ownerPid=17798, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ed8ff0, touchOcclusionMode=BLOCK_UNTRUSTED
    937: channelName='fps_probe_17798', status=NORMAL, monitor=false, responsive=true
      0: name=fps_probe_17798, id=13676, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[-31,-31][-23,-23], ownerPid=17798, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007531ed8ff0, touchOcclusionMode=BLOCK_UNTRUSTED
    937: channelName='fps_probe_17798', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --terminal --hold-secs 1'
fps-overlay already running (lock held); exiting
exit=1
$ adb shell 'test ! -e /data/local/tmp/m5h.atjzeKTD/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=17883 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=17883 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: timeout
live fps task=8652 fps=0 samples=1 avg=0 min=0 max=0
exit=0
$ adb shell 'cat /proc/17883/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#13679, id=13679, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=17883, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
      0: name=fps_overlay#13679, id=13679, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=17883, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --log'
probe backend=full pid=17884 parentPoolStarts=0
probe backend=draw pid=17900 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: timeout
fps-overlay 0.1.0 shimVersion=4 pid=17883 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=8652 fps=0 samples=1 avg=0 min=0 max=0
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=8652 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS timeout draw
TEST present
$ adb push target/tmpy1283t11/present /data/local/tmp/m5h.atjzeKTD/fps-overlay
target/tmpy1283t11/present: 1 file pushed, 0 skipped. 110.4 MB/s (1113512 bytes in 0.010s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.atjzeKTD/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.atjzeKTD/fps-overlay'
b20e005961255557e697ea785c90c64a18e10c8aec1db7bdd147d0e372004558  /data/local/tmp/m5h.atjzeKTD/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5h.atjzeKTD/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=18070 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=18070 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=full abi=4
WARN terminal: first present: rc=-12
fps-overlay terminal pid=18070 binderPoolStarts=1
FPS callback registered task=8652 generation=1; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=18070 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=full abi=4
WARN terminal: first present: rc=-12
fps-overlay terminal pid=18070 binderPoolStarts=1
FPS callback registered task=8652 generation=1; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
running pid=18070 log=/data/local/tmp/m5h.atjzeKTD/fps_overlay.log
backend=full abi=4
WARN terminal: first present: rc=-12
fps-overlay terminal pid=18070 binderPoolStarts=1
live fps task=8652 fps=0 samples=1 avg=0 min=0 max=0
exit=0
$ adb shell 'cat /proc/18070/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh --log'
probe backend=full pid=18071 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=18070 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
event loop hold=20s input=false
loop done presented=0 skipped=0 wakeups=0
WARN terminal: first present: rc=-12
fps-overlay terminal pid=18070 binderPoolStarts=1
stack listener registered epoch=1
live seed task=8652 (children=Some([8652]) dumpsys_resumed=Some(8652) dumpsys_root=Some(1))
live focus task=8652 (stats reset)
FPS callback registered task=8652 generation=1; waiting for first sample
live fps task=8652 fps=0 samples=1 avg=0 min=0 max=0
FPS callback unregistered task=8652 generation=1
stack listener unregistered
terminal exiting cleanly
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS present terminal
$ adb shell 'rm -f /data/local/tmp/m5h.atjzeKTD/fps-overlay /data/local/tmp/m5h.atjzeKTD/compat /data/local/tmp/m5h.atjzeKTD/measure.sh /data/local/tmp/m5h.atjzeKTD/session.log /data/local/tmp/m5h.atjzeKTD/fps_overlay.sh /data/local/tmp/m5h.atjzeKTD/fps_overlay.log /data/local/tmp/m5h.atjzeKTD/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5h.atjzeKTD'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
PASS requested OPPO regression checks and teardown
exit=0
```

</details>

### OPPO one layer with 3000 submissions and final cleanup

<details>
<summary>Transcript 16 · 250 lines</summary>

```text
$ ANDROID_SERIAL=OPPO_WIFI_1 PYTHONPATH=tests python3 -B - <<'PY'
import os, time
from m5h_device import (OPPO, ROOT, OUTPUT, PIXEL_REFERENCE, check_artifacts, adb, shell, install,
                        staging, regression, cleanup, visuals, switches, visual, stress,
                        m5f_device, ota, failures, Path, TemporaryDirectory)
from m5g_device import focus
print('ANDROID_SERIAL='+os.environ['ANDROID_SERIAL'])
assert adb('get-serialno') == os.environ['ANDROID_SERIAL']
assert shell('getprop ro.serialno') == 'OPPO_USB'
assert OPPO.preflight() == 4096
check_artifacts()
assert 'PASS cold, full live with touch' in Path('cache/m5h-wifi-qualify.log').read_text()
assert Path('cache/m5h-wifi-collect.log').read_text().endswith('PASS OPPO release soak and cleanup\n')
prefix = 'm5h-oppo'
with staging() as d:
    program=d+'/fps-overlay'
    ctl='sh '+d+'/fps_overlay.sh'
    install(OUTPUT,program)
    passive = shell(program+' --compat')
    assert 'qualified=true' in passive and 'binderPoolStarts=0' in passive
    assert OPPO.fingerprint in passive and 'package=1 abi=4 full=true draw=true' in passive
    import shlex, subprocess
    script = r'''set -eu
log=session.log
FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 ./fps-overlay --stats --stress-frames 3000 --hold-secs 2 > "$log" 2>&1 &
p=$!
trap 'kill -TERM "$p" 2>/dev/null || true' EXIT
printf '%s\n' 'uptime_s PSS Anon File PrivateDirty SwapPSS RSS (KiB)'
while kill -0 "$p" 2>/dev/null; do
    read -r n rest < /proc/uptime
    if grep -q '^mode=pill ' "$log"; then
        awk -v n="$n" '/^Pss:/ {p=$2} /^Pss_Anon:/ {a=$2} /^Pss_File:/ {f=$2} /^Private_Dirty:/ {d=$2} /^SwapPss:/ {s=$2} /^Rss:/ {r=$2} END {if(p) print n,p,a,f,d,s,r}' /proc/"$p"/smaps_rollup || true
    fi
    sleep 0.8
done
wait "$p"
trap - EXIT
grep -m1 'backend=draw abi=4' "$log"
cat "$log"'''
    command = ['adb','shell','cd ' + d + ' && timeout 85 sh -c ' + shlex.quote(script)]
    print('$',shlex.join(command),flush=True)
    result = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=100)
    print(result.stdout, end='')
    print('exit='+str(result.returncode), flush=True)
    result.check_returncode()
    assert 'stress presented=3000 ' in result.stdout and 'finalColor=blue' in result.stdout
    assert 'exiting cleanly' in result.stdout and 'FAIL ' not in result.stdout
    cleanup()
assert OPPO.preflight() == 4096
print('PASS draw-only single layer 3000 submissions and cleanup')
PY
ANDROID_SERIAL=OPPO_WIFI_1
$ adb get-serialno
OPPO_WIFI_1
exit=0
$ adb shell 'getprop ro.serialno'
OPPO_USB
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
target/m5a-v4 sha256=9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d
target/m5c-v4 sha256=fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97
target/aarch64-linux-android/release/fps-overlay sha256=155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5h.XXXXXXXX'
/data/local/tmp/m5h.m7fwbMul
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5h.m7fwbMul/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 90.9 MB/s (1166104 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5h.m7fwbMul/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5h.m7fwbMul/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5h.m7fwbMul/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5h.m7fwbMul/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell 'cd /data/local/tmp/m5h.m7fwbMul && timeout 85 sh -c '"'"'set -eu
log=session.log
FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 ./fps-overlay --stats --stress-frames 3000 --hold-secs 2 > "$log" 2>&1 &
p=$!
trap '"'"'"'"'"'"'"'"'kill -TERM "$p" 2>/dev/null || true'"'"'"'"'"'"'"'"' EXIT
printf '"'"'"'"'"'"'"'"'%s\n'"'"'"'"'"'"'"'"' '"'"'"'"'"'"'"'"'uptime_s PSS Anon File PrivateDirty SwapPSS RSS (KiB)'"'"'"'"'"'"'"'"'
while kill -0 "$p" 2>/dev/null; do
    read -r n rest < /proc/uptime
    if grep -q '"'"'"'"'"'"'"'"'^mode=pill '"'"'"'"'"'"'"'"' "$log"; then
        awk -v n="$n" '"'"'"'"'"'"'"'"'/^Pss:/ {p=$2} /^Pss_Anon:/ {a=$2} /^Pss_File:/ {f=$2} /^Private_Dirty:/ {d=$2} /^SwapPss:/ {s=$2} /^Rss:/ {r=$2} END {if(p) print n,p,a,f,d,s,r}'"'"'"'"'"'"'"'"' /proc/"$p"/smaps_rollup || true
    fi
    sleep 0.8
done
wait "$p"
trap - EXIT
grep -m1 '"'"'"'"'"'"'"'"'backend=draw abi=4'"'"'"'"'"'"'"'"' "$log"
cat "$log"'"'"''
uptime_s PSS Anon File PrivateDirty SwapPSS RSS (KiB)
133652.08 15988 13204 2773 13792 0 26824
133653.00 16000 13216 2773 13804 0 26836
133653.91 16012 13228 2773 13816 0 26848
133654.81 16032 13248 2773 13836 0 26868
133655.73 16036 13252 2773 13840 0 26872
133656.66 16052 13268 2773 13856 0 26888
133657.57 16060 13276 2773 13864 0 26896
133658.51 16072 13288 2773 13876 0 26908
133659.46 16084 13300 2773 13888 0 26920
133660.39 16096 13312 2773 13900 0 26932
133661.32 16112 13328 2773 13336 0 26948
133662.25 16128 13344 2773 13352 0 26964
133663.14 16140 13356 2773 13364 0 26976
133664.05 16152 13368 2773 13376 0 26988
133664.98 16164 13380 2773 13388 0 27000
133665.91 16176 13392 2773 13400 0 27012
133666.82 16188 13404 2773 13412 0 27024
133667.76 16200 13416 2773 13424 0 27036
133668.69 16216 13432 2773 13440 0 27052
133669.63 16228 13444 2773 13452 0 27064
133670.55 16236 13452 2773 13460 0 27072
133671.44 16252 13468 2773 13476 0 27088
133672.37 16268 13484 2773 13492 0 27104
133673.29 16284 13500 2773 13508 0 27120
133674.22 16296 13512 2773 13520 0 27132
133675.13 16300 13516 2773 13524 0 27136
133676.08 16300 13516 2773 13524 0 27136
133676.99 16300 13516 2773 13524 0 27136
133677.92 16300 13516 2773 13524 0 27136
133678.85 16300 13516 2773 13524 0 27136
133679.78 16300 13516 2773 13524 0 27136
133680.70 16304 13520 2773 13528 0 27140
133681.62 16300 13516 2773 13524 0 27136
133682.54 16300 13516 2773 13524 0 27136
133683.44 16300 13516 2773 13524 0 27136
133684.37 16304 13520 2773 13528 0 27140
133685.32 16300 13516 2773 13524 0 27136
133686.22 16300 13516 2773 13524 0 27136
133687.13 16300 13516 2773 13524 0 27136
133688.09 16300 13516 2773 13524 0 27136
133689.00 16300 13516 2773 13524 0 27136
133689.93 16300 13516 2773 13524 0 27136
133690.83 16300 13516 2773 13524 0 27136
133691.77 16300 13516 2773 13524 0 27136
133692.69 16300 13516 2773 13524 0 27136
133693.61 16304 13520 2773 13528 0 27140
133694.53 16300 13516 2773 13524 0 27136
133695.49 16300 13516 2773 13524 0 27136
133696.41 16300 13516 2773 13524 0 27136
133697.31 16300 13516 2773 13524 0 27136
133698.24 16300 13516 2773 13524 0 27136
133699.19 16300 13516 2773 13524 0 27136
backend=draw abi=4
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=18369 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=3000 skipped=2992 finalColor=blue
event loop hold=2s input=false
loop done presented=3000 skipped=2992 wakeups=2
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'rm -f /data/local/tmp/m5h.m7fwbMul/fps-overlay /data/local/tmp/m5h.m7fwbMul/compat /data/local/tmp/m5h.m7fwbMul/measure.sh /data/local/tmp/m5h.m7fwbMul/session.log /data/local/tmp/m5h.m7fwbMul/fps_overlay.sh /data/local/tmp/m5h.m7fwbMul/fps_overlay.log /data/local/tmp/m5h.m7fwbMul/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5h.m7fwbMul'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
PASS draw-only single layer 3000 submissions and cleanup
exit=0
```

</details>

<details>
<summary>Transcript 17 · 93 lines</summary>

```text
$ ANDROID_SERIAL=OPPO_WIFI_1 PYTHONPATH=tests python3 -B - <<'PY'
from m5h_device import OPPO, shell, cleanup
from m5g_device import focus
assert shell('getprop ro.serialno') == 'OPPO_USB'
assert OPPO.preflight() == 4096
for command, value in [('cmd window user-rotation', 'lock 0'),
                       ('cmd window fixed-to-user-rotation', 'default'),
                       ('settings get system accelerometer_rotation', '0'),
                       ('settings get system user_rotation', '0'),
                       ('settings get system screen_off_timeout', '1800000')]:
    assert shell(command) == value, command
cleanup()
for command in ('dumpsys SurfaceFlinger --list', 'dumpsys input'):
    assert not shell(command + ' | grep fps_underly', expect=1)
assert not shell(r'find /data/local/tmp -maxdepth 1 -type d \( -name "m5h.*" -o -name "m5f.*" \) -print')
original, settings = focus()
assert (original, settings) == ('8652', False)
shell('dumpsys battery | grep -E "^  (status|level):"')
print('PASS original Home, settings, no staged directories, processes, layers or input targets')
PY
$ adb shell 'getprop ro.serialno'
OPPO_USB
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'wm size'
Physical size: 720x1570
exit=0
$ adb shell 'wm density'
Physical density: 320
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system accelerometer_rotation'
0
exit=0
$ adb shell 'settings get system user_rotation'
0
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_underly'
exit=1
$ adb shell 'dumpsys input | grep fps_underly'
exit=1
$ adb shell 'find /data/local/tmp -maxdepth 1 -type d \( -name "m5h.*" -o -name "m5f.*" \) -print'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8652 other
exit=0
$ adb shell 'dumpsys battery | grep -E "^  (status|level):"'
  status: 3
  level: 11
exit=0
PASS original Home, settings, no staged directories, processes, layers or input targets
exit=0
```

</details>
