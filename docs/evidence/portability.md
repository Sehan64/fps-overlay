# Android version checks and test kits

[Test index](../testing.md) · [How to run the checks](../qualification.md)

These records cover experiments, replay tests and kit assembly. A refusal on the wrong Android version checks the guard; it cannot qualify the intended target.

[QPR2](#m5i-preparation-and-360-negative-gate-2026-12-24) · [Android 13–15](#m5k-android-15-offline-checks-2026-12-25) · [Callbacks](#m5n-native-callback-removal-2026-12-25) · [Graphics trials](#m5q-isolated-transaction-trials-2026-12-26) ·
[Device workflow](#m5u-qualification-workflow-2026-12-27) · [Kits](#m5v-portable-qualification-kit-2026-12-27) · [Review](#m5w-returned-evidence-2026-12-27) · [Sources](#m6a-source-contracts-2026-12-27) ·
[Launcher](#m6b-api-30-launcher-2026-12-27) · [Listeners](#m6d-android-12-and-12l-task-fps-2026-12-27) · [Layer FPS](#m6e-android-11-layer-fps-2026-12-27) · [Draw adapters](#m6f-android-17-draw-trials-2026-12-27) ·
[Touch](#m6h-native-touch-adapters-2026-12-27) · [Selection](#m6i-runtime-capability-selection-2026-12-27) · [Candidate](#m6j-offline-candidate-and-portable-kits-2026-12-27)

## M5i preparation and 36.0 negative gate (2026-12-24)

The M5i runner and passive QPR2 symbol probe are now built by `scripts/build.sh`.
The runner uses `adb -s SERIAL get-serialno` for its host-side transport check.
The passive probe is tied to the packaged release manifest and only links
`libdl`, `libz`, and libc. `tests/m5i_device.py` imports the shared background
runner used by its live checks.

On the connected Infinix X6873, the explicit serial was `emulator-5554`; the
fingerprint was `Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys`,
SDK `36.0`, ARM64, page size 4096, shell UID 2000, SELinux enforcing, awake,
physical display 1224x2720 at density 480 (override 356). The release launcher
SHA-256 was `155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0`
and its passive report showed ABI 4 with full and draw backends. The QPR2
probe reported `libgui.so` build ID `fef25475422c7dc24210d3a914952695`; both
QPR2 transaction lookups were absent, as expected on SDK 36.0. Staging files
were removed. No overlay or settings were changed.

`sh scripts/build.sh` passed: the launcher and full, draw-only and QPR2 backend
ABI/import gates passed, and it produced `target/m5i-compat` with only stable
NDK dependencies. Python bytecode compilation and shell syntax checks passed.
A 36.1 target is still required for positive QPR2 graphics, live task FPS,
rotation, and no-input verification; a 16 KiB target is still required for
runtime loader and rollback checks.

## M5i Infinix rehearsal (2026-12-25)

The M5g package reproduced byte for byte on the Infinix X6873 reference setup.
SDK 36.0, 4 KiB pages, 1224×2720, override density 356; shell UID 2000,
SELinux enforcing, no su. The launcher matched 115 imports and the embedded
QPR2 backend matched 87. Both extra libgui lookups were absent. The runner
refused both incompatible targets before staging. Local tests cover 36.1
with either page size, including a single target eligible for both runs.

Explicit terminal mode received live task FPS without mapping libgui. The base
36.0 draw-only trial received live callbacks and presented five times without
skips. A separate one-frame test moved the same 500×125 layer from (40,2470)
to (40,1099) as the display rotated. The masked pixels matched, the saved
position was correct, and neither orientation had a touch channel. The script
restored all four rotation settings and removed the test processes, layers,
input targets and staging directory. Masked images are in
`cache/m5i-draw-{live,portrait,landscape}.png`. The raw reports are in
`cache/m5i-{compat,qpr2-compat,lookups}-36.0.json`.

A forced 16 KiB expectation on the local 4 KiB runtime failed during passive
inspection as intended. Both embedded libraries, failed updates and rollback
passed as shell with 4 KiB pages. **Pending:** default terminal and experimental
QPR2 on real SDK 36.1 plus the loader suite on 16 KiB. This rehearsal does not
change the release matrix. The nonzero exits below are expected rejections.

```text
$ sh scripts/build.sh > cache/m5i-build-final.log 2>&1
    Finished `release` profile [optimized] target(s) in 0.10s
fps-overlay: API 33 checked 115 imports ['LIBBINDER_NDK', 'LIBBINDER_NDK31', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 189 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=ae1c15b7a1146ef7f212abee671ec7d519c72a2db76b9ec2c43de724221dd90f
libfps_draw_v4.so: 70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=2c6bfdd4f91d47f2d3e230e666a87056d8fee22fe2177f7a81178a95e4c3409b
libfps_qpr2_v4.so: 87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=629b71950910bcf2f127a1ca9a774988475141c98a5844c78a77743e1a6e1afd
target/aarch64-linux-android/release/fps-overlay bytes=1166104 sha256=155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0
== readelf -d target/m5i-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 47K Dec 25 12:23 target/m5i-compat
== readelf -d target/m5i-qpr2-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 46K Dec 25 12:23 target/m5i-qpr2-compat
exit=0
```

```text
$ python3 -B tests/compat_probe.py > cache/m5i-exports-final.log 2>&1
PASS QPR2 lookups: unreadable, partial and complete exports
PASS complete, absent, weak, conflicting providers, version mismatch, stripped, malformed, unreadable
exit=0
```

```text
$ python3 -B tests/m5i_checks.py -v > cache/m5i-checks.log 2>&1
test_combined_and_separate_targets (__main__.TargetChecks.test_combined_and_separate_targets) ... ok
test_optional_focus_and_required_fps (__main__.TargetChecks.test_optional_focus_and_required_fps) ... ok
test_wrong_family_or_page (__main__.TargetChecks.test_wrong_family_or_page) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.003s

OK
exit=0
```

```text
$ python3 -B -O tests/m5i_device.py rehearse --serial emulator-5554 > cache/m5i-reject-opt.log 2>&1
usage: m5i_device.py [-h] --serial SERIAL
                     {inspect-36.0,inspect-36.1,rehearse,qpr2,loader-16k}
m5i_device.py: error: Run without Python optimization; assertions are required
exit=2
```

```text
$ python3 -B tests/m5i_device.py qpr2 --serial emulator-5554 > cache/m5i-reject-sdk-final.log 2>&1
ANDROID_SERIAL=emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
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
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
usage: m5i_device.py [-h] --serial SERIAL
                     {inspect-36.0,inspect-36.1,rehearse,qpr2,loader-16k}
m5i_device.py: error: qpr2 requires SDK 36.1 with 4 or 16 KiB pages; got SDK 36 full=36.0, page=4096
exit=2
```

```text
$ python3 -B tests/m5i_device.py loader-16k --serial emulator-5554 > cache/m5i-reject-page-final.log 2>&1
ANDROID_SERIAL=emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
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
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
usage: m5i_device.py [-h] --serial SERIAL
                     {inspect-36.0,inspect-36.1,rehearse,qpr2,loader-16k}
m5i_device.py: error: loader requires API 33+ and 16384-byte pages; got API 36, page=4096
exit=2
```

```text
$ python3 -B tests/loader_probe.py --expect-page 16384 > cache/m5i-loader-mismatch.log 2>&1
launcher: API 33 checked 21 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_probe_1.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
libfps_probe_2.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
target/loader-probe/fps-loader-probe bytes=36456 sha256=cf1442e1f233840b1d44122b26dd8ad977b3e8f86b4184499a19c20d85af2357
initial sha256=cf1442e1f233840b1d44122b26dd8ad977b3e8f86b4184499a19c20d85af2357
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3520
backend=2 abi=1 offset=32768 length=3520
Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/loader_probe.py", line 159, in <module>
    exercise(work, Runner(work, path, device, args.expect_page), launcher, backends)
    ~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/loader_probe.py", line 118, in exercise
    runner.install('initial', original, 1)
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/loader_probe.py", line 77, in install
    self.execute('--compat', 'entries=2 mode=inspect', staged=True)
    ~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/loader_probe.py", line 55, in execute
    raise RuntimeError(f'expected {self.expected_page}-byte runtime pages')
RuntimeError: expected 16384-byte runtime pages
exit=1
```

<details>
<summary>Transcript 1 · 77 lines</summary>

```text
$ ANDROID_SERIAL=emulator-5554 python3 -B tests/loader_probe.py --device --expect-page 4096 > cache/m5i-loader-4k.log 2>&1
launcher: API 33 checked 21 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_probe_1.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
libfps_probe_2.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
target/loader-probe/fps-loader-probe bytes=36456 sha256=cf1442e1f233840b1d44122b26dd8ad977b3e8f86b4184499a19c20d85af2357
initial sha256=cf1442e1f233840b1d44122b26dd8ad977b3e8f86b4184499a19c20d85af2357
/data/data/com.termux/files/usr/tmp/tmpbo8804fn/upload: 1 file pushed, 0 skipped. 47.8 MB/s (36456 bytes in 0.001s)
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3520
backend=2 abi=1 offset=32768 length=3520
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=11 local=yes
backend=2 result=21 local=yes
libfps_probe_1.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
libfps_probe_2.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
update sha256=10fd634a6c4943de5def59057cefd49a1bd8beadb2d149895181d30a48797f83
/data/data/com.termux/files/usr/tmp/tmpbo8804fn/upload: 1 file pushed, 0 skipped. 99.2 MB/s (36456 bytes in 0.000s)
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3520
backend=2 abi=1 offset=32768 length=3520
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=12 local=yes
backend=2 result=22 local=yes
reject corrupt update and keep installed revision
/data/data/com.termux/files/usr/tmp/tmpbo8804fn/upload: 1 file pushed, 0 skipped. 31.2 MB/s (36455 bytes in 0.001s)
--help exit=0 usage: fps-loader-probe --compat | --run
--run exit=1 package: invalid footer
/data/data/com.termux/files/usr/tmp/tmpbo8804fn/upload: 1 file pushed, 0 skipped. 47.0 MB/s (36456 bytes in 0.001s)
--run exit=1 package: index digest mismatch
/data/data/com.termux/files/usr/tmp/tmpbo8804fn/upload: 1 file pushed, 0 skipped. 72.2 MB/s (36456 bytes in 0.000s)
--run exit=1 package: duplicate backend
/data/data/com.termux/files/usr/tmp/tmpbo8804fn/upload: 1 file pushed, 0 skipped. 67.7 MB/s (36456 bytes in 0.001s)
--run exit=1 package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
backend=1 unsupported ABI
/data/data/com.termux/files/usr/tmp/tmpbo8804fn/upload: 1 file pushed, 0 skipped. 38.2 MB/s (36456 bytes in 0.001s)
--run exit=1 package: invalid payload range
/data/data/com.termux/files/usr/tmp/tmpbo8804fn/upload: 1 file pushed, 0 skipped. 56.5 MB/s (36456 bytes in 0.001s)
--run exit=1 package: invalid payload range
/data/data/com.termux/files/usr/tmp/tmpbo8804fn/upload: 1 file pushed, 0 skipped. 46.3 MB/s (36456 bytes in 0.001s)
--run exit=1 package: payload digest mismatch
/data/data/com.termux/files/usr/tmp/tmpbo8804fn/upload: 1 file pushed, 0 skipped. 39.3 MB/s (36456 bytes in 0.001s)
--run exit=1 package: invalid backend ELF
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=12 local=yes
backend=2 result=22 local=yes
libfps_probe_99.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
/data/data/com.termux/files/usr/tmp/tmpbo8804fn/upload: 1 file pushed, 0 skipped. 46.0 MB/s (36456 bytes in 0.001s)
--help exit=0 usage: fps-loader-probe --compat | --run
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3584
backend=2 abi=1 offset=32768 length=3520
--run exit=1 package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
backend=1 load failed: dlopen failed: library "libfps_probe_99.so" not found: needed by /data/local/tmp/fps-loader.cyL4al/probe.next in namespace (default)
/data/data/com.termux/files/usr/tmp/tmpbo8804fn/upload: 1 file pushed, 0 skipped. 43.0 MB/s (36456 bytes in 0.001s)
--run exit=1 package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
backend=1 load failed: dlopen failed: cannot locate symbol "fps_probe_unavailable" referenced by "/data/local/tmp/fps-loader.cyL4al/probe.next"...
/data/data/com.termux/files/usr/tmp/tmpbo8804fn/upload: 1 file pushed, 0 skipped. 20.2 MB/s (36456 bytes in 0.002s)
--run exit=1 package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
backend=1 incompatible table
/data/data/com.termux/files/usr/tmp/tmpbo8804fn/upload: 1 file pushed, 0 skipped. 42.5 MB/s (36456 bytes in 0.001s)
--run exit=1 package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
backend=1 incompatible table
rollback sha256=cf1442e1f233840b1d44122b26dd8ad977b3e8f86b4184499a19c20d85af2357
/data/data/com.termux/files/usr/tmp/tmpbo8804fn/upload: 1 file pushed, 0 skipped. 59.4 MB/s (36456 bytes in 0.001s)
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3520
backend=2 abi=1 offset=32768 length=3520
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=11 local=yes
backend=2 result=21 local=yes
PASS package checks, isolated loads, update, rejection, rollback and cleanup
exit=0
```

</details>

<details>
<summary>Transcript 2 · 100 lines</summary>

```text
$ python3 -B -S tests/m5i_device.py inspect-36.0 --serial emulator-5554 > cache/m5i-inspect-final.log 2>&1
ANDROID_SERIAL=emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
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
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'mktemp -d /data/local/tmp/m5i.XXXXXXXX'
/data/local/tmp/m5i.tMWH0dyW
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5i.tMWH0dyW/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 82.9 MB/s (1166104 bytes in 0.013s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5i.tMWH0dyW/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5i.tMWH0dyW/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5i.tMWH0dyW/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5i.tMWH0dyW/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb push target/m5i-compat /data/local/tmp/m5i.tMWH0dyW/compat
target/m5i-compat: 1 file pushed, 0 skipped. 46.2 MB/s (47216 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5i.tMWH0dyW/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5i.tMWH0dyW/compat'
9501d6b1ca972ba7648832ace960b6e403ef6a9ccb476d54b681519821be2086  /data/local/tmp/m5i.tMWH0dyW/compat
exit=0
$ adb shell '/data/local/tmp/m5i.tMWH0dyW/compat --json'
{"schema":2,"artifact_sha256":"155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":138,"win_unregister_fps":139,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libdl.so":{"build_id":"75ace89fd123d9cadc8130779cd80a52","status":"ok"},"libbinder_ndk.so":{"build_id":"a3a2cb0fa423dbe7c8185cb13a1332da","status":"ok"},"libc.so":{"build_id":"689f70e47e9c62113347255e5a7d26d3","status":"ok"}},"imports":[{"name":"AIBinder_Class_define","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_DeathRecipient_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_DeathRecipient_new","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_associateClass","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_decStrong","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_getUserData","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_linkToDeath","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_new","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_prepareTransaction","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_transact","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataPosition","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataSize","version":"LIBBINDER_NDK31","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readFloat","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readStatusHeader","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeStrongBinder","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_getExceptionCode","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"__cxa_thread_atexit_impl","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__libc_init","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"_exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"android_dlopen_ext","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"calloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chdir","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chroot","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_gettime","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_nanosleep","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"close","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlerror","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dup","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dup2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"environ","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"eventfd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"execvp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fchmod","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fcntl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"flock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fsync","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getcwd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getenv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getppid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getrandom","version":"LIBC_P","weak":true,"status":"found","providers":["libc.so"]},{"name":"gettid","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"getuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"kill","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lseek64","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memmove","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"mmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"munmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"open","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pipe2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"posix_memalign","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"prctl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_getspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_create","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_delete","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_lock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_once","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_setspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"read","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"readlink","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realpath","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"recv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"rename","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sched_yield","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"send","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgroups","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setpgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setsid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sigaction","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"signal","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"snprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"stat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strerror_r","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strrchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sysconf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"waitpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"writev","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
PASS passive fps-overlay: 115 imports, 3 libraries
$ adb push target/m5i-qpr2-compat /data/local/tmp/m5i.tMWH0dyW/compat
target/m5i-qpr2-compat: 1 file pushed, 0 skipped. 33.5 MB/s (47000 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5i.tMWH0dyW/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5i.tMWH0dyW/compat'
c1d0f10fc2724da920882e678f67f3e482abcaa65d35e5eaa10c09fdb5995e8d  /data/local/tmp/m5i.tMWH0dyW/compat
exit=0
$ adb shell '/data/local/tmp/m5i.tMWH0dyW/compat --json'
{"schema":2,"artifact_sha256":"629b71950910bcf2f127a1ca9a774988475141c98a5844c78a77743e1a6e1afd","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":138,"win_unregister_fps":139,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libgui.so":{"build_id":"fef25475422c7dc24210d3a914952695","status":"ok"},"libbinder.so":{"build_id":"6a03516b948813fde4a2a39c4356ab48","status":"ok"},"libutils.so":{"build_id":"7aa2d71e030a290c8dd28236ba0a838f","status":"ok"},"libnativewindow.so":{"build_id":"505e0494f38e062230e45c626aa2314c","status":"ok"},"libc++.so":{"build_id":"ada37e5198285720b02f7d77fd27626c7782fe29","status":"ok"},"libbinder_ndk.so":{"build_id":"a3a2cb0fa423dbe7c8185cb13a1332da","status":"ok"},"libdl.so":{"build_id":"75ace89fd123d9cadc8130779cd80a52","status":"ok"},"libc.so":{"build_id":"689f70e47e9c62113347255e5a7d26d3","status":"ok"}},"imports":[{"name":"AHardwareBuffer_allocate","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_describe","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_getId","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_lock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_release","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_unlock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AParcel_create","version":"LIBBINDER_NDK31","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"_Z26AParcel_viewPlatformParcelP7AParcel","version":"LIBBINDER_NDK_PLATFORM","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"_ZN7android14sp_report_raceEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android21SurfaceComposerClient10getDefaultEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction11setPositionERKNS_2spINS_14SurfaceControlEEEff","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction12setDataspaceERKNS_2spINS_14SurfaceControlEEENS_8hardware8graphics6common4V1_29DataspaceE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction13setBufferCropERKNS_2spINS_14SurfaceControlEEERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction16createFromParcelEPKNS_6ParcelE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4hideERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4showERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5applyEbb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5clearEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction8setLayerERKNS_2spINS_14SurfaceControlEEEi","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction9setBufferERKNS_2spINS_14SurfaceControlEEERKNS2_INS_13GraphicBufferEEERKNSt3__18optionalINS2_INS_5FenceEEEEERKNSC_ImEEjNSB_8functionIFvRKNS_17ReleaseCallbackIdERKSE_NSC_IjEEEEEl","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient13createSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient15getDisplayStateERKNS_2spINS_7IBinderEEEPNS_2ui12DisplayStateE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient21getPhysicalDisplayIdsEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient23getPhysicalDisplayTokenENS_17PhysicalDisplayIdE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android32AHardwareBuffer_to_GraphicBufferEP15AHardwareBuffer","version":"LIBNATIVEWINDOW_PLATFORM","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android3gui13LayerMetadataC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android6Parcel10writeInt64El","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel11writeUint32Ej","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel11writeUint64Em","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel15writeParcelableERKNS_10ParcelableE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel17writeStrongBinderERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel9writeBoolEb","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7String8C1EPKc","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android6Parcel11compareDataERKS0_","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel12dataPositionEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel15setDataPositionEm","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel8dataSizeEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7RefBase9decStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9incStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNKSt3__119__shared_weak_count13__get_deleterERKSt9type_info","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__111this_thread9sleep_forERKNS_6chrono8durationIxNS_5ratioILl1ELl1000000000EEEEE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_count14__release_weakEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_countD2Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex4lockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex6unlockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutexD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__16chrono12steady_clock3nowEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZSt9terminatev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN7android3gui13LayerMetadataE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZTVN7android3gui17FrameTimelineInfoE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZdlPvm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_Znwm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_atexit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_begin_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_end_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_finalize","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_guard_abort","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_guard_acquire","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_guard_release","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__gxx_personality_v0","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__register_atfork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlclose","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getauxval","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memfd_create","version":"LIBC_R","weak":true,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
PASS passive libfps_qpr2_v4.so: 87 imports, 8 libraries
$ adb shell '/data/local/tmp/m5i.tMWH0dyW/compat --qpr2-symbols'
{"library":"libgui.so","build_id":"fef25475422c7dc24210d3a914952695","status":"ok","lookups":{"_ZN7android21SurfaceComposerClient11Transaction5getIdEv":"absent","_ZTVN7android21SurfaceComposerClient11TransactionE":"absent"}}
exit=0
Unavailable QPR2 transaction lookups: ['_ZN7android21SurfaceComposerClient11Transaction5getIdEv', '_ZTVN7android21SurfaceComposerClient11TransactionE']
$ adb shell 'rm -f /data/local/tmp/m5i.tMWH0dyW/fps-overlay /data/local/tmp/m5i.tMWH0dyW/compat /data/local/tmp/m5i.tMWH0dyW/fps_overlay.sh /data/local/tmp/m5i.tMWH0dyW/fps_overlay.log /data/local/tmp/m5i.tMWH0dyW/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5i.tMWH0dyW'
exit=0
ANDROID_SERIAL=emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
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
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
PASS M5i inspect-36.0 and cleanup
exit=0
```

</details>

<details>
<summary>Transcript 3 · 374 lines</summary>

```text
$ python3 -B tests/m5i_device.py rehearse --serial emulator-5554 > cache/m5i-rehearse-final.log 2>&1
ANDROID_SERIAL=emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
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
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'mktemp -d /data/local/tmp/m5i.XXXXXXXX'
/data/local/tmp/m5i.ZM0EDO11
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5i.ZM0EDO11/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 161.3 MB/s (1166104 bytes in 0.007s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5i.ZM0EDO11/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5i.ZM0EDO11/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5i.ZM0EDO11/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5i.ZM0EDO11/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb push target/m5i-compat /data/local/tmp/m5i.ZM0EDO11/compat
target/m5i-compat: 1 file pushed, 0 skipped. 44.4 MB/s (47216 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5i.ZM0EDO11/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5i.ZM0EDO11/compat'
9501d6b1ca972ba7648832ace960b6e403ef6a9ccb476d54b681519821be2086  /data/local/tmp/m5i.ZM0EDO11/compat
exit=0
$ adb shell '/data/local/tmp/m5i.ZM0EDO11/compat --json'
{"schema":2,"artifact_sha256":"155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":138,"win_unregister_fps":139,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libdl.so":{"build_id":"75ace89fd123d9cadc8130779cd80a52","status":"ok"},"libbinder_ndk.so":{"build_id":"a3a2cb0fa423dbe7c8185cb13a1332da","status":"ok"},"libc.so":{"build_id":"689f70e47e9c62113347255e5a7d26d3","status":"ok"}},"imports":[{"name":"AIBinder_Class_define","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_DeathRecipient_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_DeathRecipient_new","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_associateClass","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_decStrong","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_getUserData","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_linkToDeath","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_new","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_prepareTransaction","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AIBinder_transact","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataPosition","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_getDataSize","version":"LIBBINDER_NDK31","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readFloat","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_readStatusHeader","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeInt32","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_writeStrongBinder","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AStatus_getExceptionCode","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"__cxa_thread_atexit_impl","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__libc_init","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"_exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"android_dlopen_ext","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"calloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chdir","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"chroot","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_gettime","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"clock_nanosleep","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"close","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlerror","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dup","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dup2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"environ","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"eventfd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"execvp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"exit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fchmod","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fcntl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"flock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fsync","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getcwd","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getenv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getppid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getrandom","version":"LIBC_P","weak":true,"status":"found","providers":["libc.so"]},{"name":"gettid","version":"LIBC","weak":true,"status":"found","providers":["libc.so"]},{"name":"getuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"kill","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lseek64","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"lstat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memmove","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"mmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"munmap","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"open","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pipe2","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"posix_memalign","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"prctl","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_getspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_create","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_key_delete","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_lock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_mutex_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_once","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_setspecific","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"read","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"readlink","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"realpath","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"recv","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"rename","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sched_yield","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"send","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setgroups","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setpgid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setsid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"setuid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sigaction","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"signal","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"snprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"stat","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strcmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strerror_r","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strlen","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strrchr","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"sysconf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"waitpid","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"writev","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
PASS passive fps-overlay: 115 imports, 3 libraries
$ adb push target/m5i-qpr2-compat /data/local/tmp/m5i.ZM0EDO11/compat
target/m5i-qpr2-compat: 1 file pushed, 0 skipped. 71.7 MB/s (47000 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5i.ZM0EDO11/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5i.ZM0EDO11/compat'
c1d0f10fc2724da920882e678f67f3e482abcaa65d35e5eaa10c09fdb5995e8d  /data/local/tmp/m5i.ZM0EDO11/compat
exit=0
$ adb shell '/data/local/tmp/m5i.ZM0EDO11/compat --json'
{"schema":2,"artifact_sha256":"629b71950910bcf2f127a1ca9a774988475141c98a5844c78a77743e1a6e1afd","uid":2000,"page_size":4096,"sdk":"36","fingerprint":"Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys","abi":"arm64-v8a","resolver_rc":0,"methods":{"win_register_fps":138,"win_unregister_fps":139,"atm_register_stack":46,"atm_unregister_stack":47,"atm_get_focused":31,"cb_fps_reported":1,"cb_focus_changed":23,"cb_moved_to_front":11},"libraries":{"libgui.so":{"build_id":"fef25475422c7dc24210d3a914952695","status":"ok"},"libbinder.so":{"build_id":"6a03516b948813fde4a2a39c4356ab48","status":"ok"},"libutils.so":{"build_id":"7aa2d71e030a290c8dd28236ba0a838f","status":"ok"},"libnativewindow.so":{"build_id":"505e0494f38e062230e45c626aa2314c","status":"ok"},"libc++.so":{"build_id":"ada37e5198285720b02f7d77fd27626c7782fe29","status":"ok"},"libbinder_ndk.so":{"build_id":"a3a2cb0fa423dbe7c8185cb13a1332da","status":"ok"},"libdl.so":{"build_id":"75ace89fd123d9cadc8130779cd80a52","status":"ok"},"libc.so":{"build_id":"689f70e47e9c62113347255e5a7d26d3","status":"ok"}},"imports":[{"name":"AHardwareBuffer_allocate","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_describe","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_getId","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_lock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_release","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AHardwareBuffer_unlock","version":"LIBNATIVEWINDOW","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"AParcel_create","version":"LIBBINDER_NDK31","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"AParcel_delete","version":"LIBBINDER_NDK","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"_Z26AParcel_viewPlatformParcelP7AParcel","version":"LIBBINDER_NDK_PLATFORM","weak":false,"status":"found","providers":["libbinder_ndk.so"]},{"name":"_ZN7android14sp_report_raceEv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android21SurfaceComposerClient10getDefaultEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction11setPositionERKNS_2spINS_14SurfaceControlEEEff","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction12setDataspaceERKNS_2spINS_14SurfaceControlEEENS_8hardware8graphics6common4V1_29DataspaceE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction13setBufferCropERKNS_2spINS_14SurfaceControlEEERKNS_4RectE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction16createFromParcelEPKNS_6ParcelE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4hideERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction4showERKNS_2spINS_14SurfaceControlEEE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5applyEbb","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction5clearEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction8setLayerERKNS_2spINS_14SurfaceControlEEEi","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient11Transaction9setBufferERKNS_2spINS_14SurfaceControlEEERKNS2_INS_13GraphicBufferEEERKNSt3__18optionalINS2_INS_5FenceEEEEERKNSC_ImEEjNSB_8functionIFvRKNS_17ReleaseCallbackIdERKSE_NSC_IjEEEEEl","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient13createSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient15getDisplayStateERKNS_2spINS_7IBinderEEEPNS_2ui12DisplayStateE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient21getPhysicalDisplayIdsEv","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android21SurfaceComposerClient23getPhysicalDisplayTokenENS_17PhysicalDisplayIdE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android32AHardwareBuffer_to_GraphicBufferEP15AHardwareBuffer","version":"LIBNATIVEWINDOW_PLATFORM","weak":false,"status":"found","providers":["libnativewindow.so"]},{"name":"_ZN7android3gui13LayerMetadataC1Ev","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZN7android6Parcel10writeInt64El","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel11writeUint32Ej","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel11writeUint64Em","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel15writeParcelableERKNS_10ParcelableE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel17writeStrongBinderERKNS_2spINS_7IBinderEEE","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android6Parcel9writeBoolEb","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZN7android7String8C1EPKc","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZN7android7String8D1Ev","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android6Parcel11compareDataERKS0_","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel12dataPositionEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel15setDataPositionEm","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android6Parcel8dataSizeEv","version":"LIBBINDER","weak":false,"status":"found","providers":["libbinder.so"]},{"name":"_ZNK7android7RefBase9decStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNK7android7RefBase9incStrongEPKv","version":"","weak":false,"status":"found","providers":["libutils.so"]},{"name":"_ZNKSt3__119__shared_weak_count13__get_deleterERKSt9type_info","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__111this_thread9sleep_forERKNS_6chrono8durationIxNS_5ratioILl1ELl1000000000EEEEE","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_count14__release_weakEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__119__shared_weak_countD2Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex4lockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutex6unlockEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__15mutexD1Ev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZNSt3__16chrono12steady_clock3nowEv","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZSt9terminatev","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_ZTVN7android3gui13LayerMetadataE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZTVN7android3gui17FrameTimelineInfoE","version":"","weak":false,"status":"found","providers":["libgui.so"]},{"name":"_ZdlPvm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"_Znwm","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_atexit","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_begin_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_end_catch","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_finalize","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__cxa_guard_abort","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_guard_acquire","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__cxa_guard_release","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__errno","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__gxx_personality_v0","version":"","weak":false,"status":"found","providers":["libc++.so"]},{"name":"__register_atfork","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__sF","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"__system_property_get","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"abort","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"dl_iterate_phdr","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlclose","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlopen","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"dlsym","version":"LIBC","weak":false,"status":"found","providers":["libdl.so"]},{"name":"fflush","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fprintf","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"free","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"fwrite","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"getauxval","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"malloc","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memcpy","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"memfd_create","version":"LIBC_R","weak":true,"status":"found","providers":["libc.so"]},{"name":"memset","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"poll","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_rdlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_unlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"pthread_rwlock_wrlock","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"strncmp","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"syscall","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]},{"name":"write","version":"LIBC","weak":false,"status":"found","providers":["libc.so"]}]}
exit=0
PASS passive libfps_qpr2_v4.so: 87 imports, 8 libraries
$ adb shell '/data/local/tmp/m5i.ZM0EDO11/compat --qpr2-symbols'
{"library":"libgui.so","build_id":"fef25475422c7dc24210d3a914952695","status":"ok","lookups":{"_ZN7android21SurfaceComposerClient11Transaction5getIdEv":"absent","_ZTVN7android21SurfaceComposerClient11TransactionE":"absent"}}
exit=0
Unavailable QPR2 transaction lookups: ['_ZN7android21SurfaceComposerClient11Transaction5getIdEv', '_ZTVN7android21SurfaceComposerClient11TransactionE']
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb push scripts/device_run.sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 0.9 MB/s (2407 bytes in 0.002s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh
exit=0
$ adb shell 'sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh --hold-secs 30 --verbose --terminal'
started pid=27002 log=/data/local/tmp/m5i.ZM0EDO11/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh --status'
running pid=27002 log=/data/local/tmp/m5i.ZM0EDO11/fps_overlay.log
fps-overlay terminal pid=27002 binderPoolStarts=1
live fps task=174 fps=90 samples=2 avg=64 min=37 max=90
exit=0
$ adb shell 'cat /proc/27002/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
exit=0
$ adb shell 'sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh --log'
fps-overlay terminal pid=27002 binderPoolStarts=1
stack listener registered epoch=1
live seed task=174 (children=Some([174]) dumpsys_resumed=Some(174) dumpsys_root=Some(174))
live focus task=174 (stats reset)
FPS callback registered task=174 generation=1; waiting for first sample
live fps task=174 fps=37 samples=1 avg=37 min=37 max=37
live fps task=174 fps=90 samples=2 avg=64 min=37 max=90
live fps task=174 fps=55 samples=3 avg=61 min=37 max=90
FPS callback unregistered task=174 generation=1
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
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh --hold-secs 35 --stats --verbose --x 40 --y 300'
started pid=27161 log=/data/local/tmp/m5i.ZM0EDO11/fps_overlay.log
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh --status'
running pid=27161 log=/data/local/tmp/m5i.ZM0EDO11/fps_overlay.log
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
live fps task=174 fps=89 samples=3 avg=87 min=83 max=89
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh --log'
probe backend=draw pid=27169 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=27161 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=174 (children=Some([174]) dumpsys_resumed=Some(174) dumpsys_root=Some(174))
live focus task=174 (stats reset)
FPS callback registered task=174 generation=1; waiting for first sample
event loop hold=35s input=false
live fps task=174 fps=89 samples=1 avg=89 min=89 max=89
live fps task=174 fps=83 samples=2 avg=86 min=83 max=89
live fps task=174 fps=89 samples=3 avg=87 min=83 max=89
exit=0
$ adb shell 'cat /proc/27161/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#98325, id=98325, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=27161, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
adb exec-out screencap -p exit=0 (500, 125) cache/m5i-draw-live.png masked RGB sha256=d755f88df695c506b0f8a7dce2da58bf52035ea71f299c094219ef6860cf87cb
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh --log'
probe backend=draw pid=27169 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=27161 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=174 (children=Some([174]) dumpsys_resumed=Some(174) dumpsys_root=Some(174))
live focus task=174 (stats reset)
FPS callback registered task=174 generation=1; waiting for first sample
event loop hold=35s input=false
live fps task=174 fps=89 samples=1 avg=89 min=89 max=89
live fps task=174 fps=83 samples=2 avg=86 min=83 max=89
live fps task=174 fps=89 samples=3 avg=87 min=83 max=89
live fps task=174 fps=90 samples=4 avg=88 min=83 max=90
loop done presented=5 skipped=0 wakeups=10
FPS callback unregistered task=174 generation=1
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
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh --hold-secs 30 --stats --verbose --text 59 --stress-frames 1 --x 40 --y 2470 --state /data/local/tmp/m5i.ZM0EDO11/state'
started pid=27306 log=/data/local/tmp/m5i.ZM0EDO11/fps_overlay.log
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh --log'
probe backend=draw pid=27307 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=27306 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2470)
stress presented=1 skipped=0 finalColor=initial
event loop hold=30s input=false
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh --log'
probe backend=draw pid=27307 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=27306 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2470)
stress presented=1 skipped=0 finalColor=initial
event loop hold=30s input=false
exit=0
$ adb shell 'cat /proc/27306/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#98327, id=98327, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=27306, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
adb exec-out screencap -p exit=0 (500, 125) cache/m5i-draw-portrait.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh --log'
probe backend=draw pid=27307 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=27306 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2470)
stress presented=1 skipped=0 finalColor=initial
event loop hold=30s input=false
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh --log'
probe backend=draw pid=27307 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=27306 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2470)
stress presented=1 skipped=0 finalColor=initial
event loop hold=30s input=false
display changed=2720x1224 orientation=1 pos=(40,1099)
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#98327, id=98327, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[1224,0][1224,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=27306, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
adb exec-out screencap -p exit=0 (500, 125) cache/m5i-draw-landscape.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'cat /data/local/tmp/m5i.ZM0EDO11/state'
40 1099
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS draw live FPS, no input, position, pixel match and saved rotation clamp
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
$ adb shell 'rm -f /data/local/tmp/m5i.ZM0EDO11/fps-overlay /data/local/tmp/m5i.ZM0EDO11/compat /data/local/tmp/m5i.ZM0EDO11/fps_overlay.sh /data/local/tmp/m5i.ZM0EDO11/fps_overlay.log /data/local/tmp/m5i.ZM0EDO11/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5i.ZM0EDO11'
exit=0
ANDROID_SERIAL=emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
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
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
PASS M5i rehearse and cleanup
exit=0
```

</details>

## M5i review fixes (2026-12-25)

Reference: Infinix X6873, SDK 36.0, 4096-byte pages, shell UID 2000,
SELinux enforcing, 1224×2720 at override density 356. This is regression
evidence, not a new OPPO, SDK 36.1 or 16 KiB qualification. The M5g
reference package still hashes to `155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0`.
The archived files passed `FPS_TEST_M5G_ARCHIVE=1 python3 -B tests/m5h_device.py prepare`.

Offline: `cargo test --locked --offline` (71 passed) and the same with
`--no-default-features --target-dir target/terminal` (27 passed). The C++20
release-slot suite passed with `-Wall -Wextra -Werror`, including reservation
rollback, failed unlock retirement and late callbacks. The compatibility,
loader and resolver probes and five `m5i_checks.py` tests passed. Both release
builds passed the API 33 audit and ELF alignment checks; full, draw and QPR2
backend imports checked: 189, 70 and 87 respectively.

Device tests used `ANDROID_SERIAL=emulator-5554`, a temporary staging directory
and the same reference firmware. Selected evidence from the review builds:

- `tests/m5c_device.py`: A→B→A, forced stack and seed failure, terminal
  maps, live graphics, callback balance and shutdown passed. The forced
  fallback used asynchronous activity dumps.
- `tests/m5d_device.py visual`: restored position `240.66699 500.667` and
  original rotation settings (lock 0, default policy). Reference, full,
  full landscape and draw landscape each had the same masked RGB hash,
  `dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8`.
- `tests/m5f_device.py downgrade` initially recorded x=367.83984 instead of
  380 on a swipe. The active drag used its last MOVE instead of its lift.
  After consuming the active finger's UP coordinates, all four cases saved
  `380 300` without changing the tolerance. Unconfirmed cleanup rejected a
  replacement layer. `routing` passed outside tap, drag, cancellation, SIGKILL,
  ELF and Parcel checks.
- An intermediate build (`92f1300c`) drained 20 × 60 frames but failed the
  full-mode assertion: cycles 3–7 could not verify input and removed the old
  touch target before switching to draw-only. The log does not establish the
  specific cause. No dispatcher acceptance criteria were relaxed.

Final package SHA-256: `72cb061616bc349b51f01940b7ef283abb89b69928371f025f491278154147a8`
(1,199,496 bytes). Terminal-only: `0b2a562b8f7a42b6829cfe97aa30c385ab85d3f895157387b947ea3a57ef2b32`.
The repeat `python3 -B tests/m5e_device.py full` met the original requirement:
20/20 verified input attachments, 1,200 presented frames, all layers detached
and drained, no graphics fallback, and no remaining overlay or probe.

```text
stress run=20/20 detached=true drained=true
PASS full pid=19035 20x60 drained, retries=1166, (FD, PSS KiB)=[(27, 20223), (27, 20266), (27, 20186), (27, 20174), (27, 18536)]
```

`python3 -B tests/m5i_reliability.py` used the final launcher with a temporary
full backend, leaving the 8×8 probe unaffected. The live redraw fault did
not reset sample counts. The same error in graphics test mode exited 1.
The staged directory, overlay, input target and probe were absent after exit.

```text
PASS SIGTERM before first frame and during burst; no false success or state loss
PASS fatal redraw fails the test and saves fractional state
live fps task=179 fps=9 samples=1 avg=9 min=9 max=9
WARN terminal: present: rc=-12
fps-overlay terminal pid=19975 binderPoolStarts=1
live fps task=179 fps=71 samples=2 avg=40 min=9 max=71
PASS runtime downgrade preserves Binder session and emits terminal FPS
loop done presented=4 skipped=200 wakeups=3
PASS delayed first frame attaches exactly one verified channel
```

## M5k Android 15 offline checks (2026-12-25)

Ran [the offline command](../qualification.md#run-individual-checks)
on the Infinix X6873, ARM64 SDK 36.0, 4096-byte pages, as the Termux user.
The API 35 build used [pinned Android 15 headers](../../third_party/aosp-15/README.md)
and eight cached Android 16 link inputs verified against `SHA256SUMS`. The
isolated variant 8 exported only `fps_backend_v4` and had no input imports.
The library and passive probe passed 4/16 KiB ELF alignment checks.

```text
python3 -B tests/m5k_checks.py offline
libfps_android15_v4.so: 92 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=4835663ab0c59d1cf404cf2d0b6279ca2d5713f59bfee0a19fe0fa550ed995e0
compat: API 33 checked 44 imports ['LIBC'], NEEDED=['libdl.so', 'libz.so', 'libc.so'], 3 LOAD segments 4/16 KiB OK
PASS Android 15 fixture: 136-byte parcel, fresh ID, ownership and rejection paths
PASS /data/data/com.termux/files/home/fps-overlay/target/m5k/libfps_android15_v4.so: DSO loaded, entry refused activation
PASS passive libfps_android15_v4.so: 92 imports, 8 libraries
PASS M5k offline; SDK 35 runtime untested
```

The [transaction fixture](../../tests/android15_transaction.cpp) passed nine
cases using real local Binder parcels, generated AIDL timeline code and a
stand-in transaction. The success case verified that only the ID changed
after reconstruction and clear. Failures covered a null factory, foreign
vtable, short read, changed round trip, bad reset, zero counter, wrong PID
and throwing constructor. The separate release-slot suite passed, including
delayed fences, dropped frames, late callbacks and cancellation.

The probe found only the const getter on the Infinix (libgui build ID
`fef25475422c7dc24210d3a914952695`). The non-const getter and transaction
vtable were absent. The SDK 35 inspection command rejected this SDK 36
target before staging. A synthetic replay separately checked probe-only
staging and cleanup, wrong markers, stale build ID and version mismatch.

The launcher selector test rejected SDK 35 graphics even with `--experimental`.
The M5j package reconstruction with variants 1, 2 and 4 matched the release.
Its SHA-256 remained `72cb061616bc349b51f01940b7ef283abb89b69928371f025f491278154147a8`.
No SDK 35 runtime was tested. Actual exports, terminal FPS, platform
transaction lifetime, visible pixels, buffer release and touch remain open.

## M5l Android 14 offline checks (2026-12-25)

The [Android 14 assessment](../research/graphics.md#android-14) used the M5i review
package, SHA-256 `72cb061616bc349b51f01940b7ef283abb89b69928371f025f491278154147a8`.
All 122 launcher imports, including three weak imports, matched the pinned
ARM64 API 34 references. The four additional lookups matched Binder signatures.
The graphics comparison compiled two objects without linking libgui. The
parcel test used the generated API 34 timeline codec with local Binder
parcels on the Android 16 host.

```text
python3 -B tests/m5j_reference.py --sdk 34
Reference matches: 122 {'libbinder_ndk.so': 20, 'libc.so': 97, 'libdl.so': 5}
PASS SDK 34 ARM64 reference: 4 Binder helper signatures; no runtime test
python3 -B tests/m5l_graphics.py --parcel
PASS API 34/35: 15 shared method names; setBuffer differs by dequeueTime
PASS SDK 34 timeline: SDK 35 parcel decoded (136 bytes), re-encoded (120 bytes)
```

The [shared runner](../../tests/m5j_device.py) prepares probes with
`python3 -B tests/m5j_device.py prepare --sdk 34`. On the Infinix X6873
(SDK 36.0, 4096-byte pages, Termux UID), the local `--json` reports matched
the package, full and draw-only manifests (122, 189 and 70 imports).
The draw probe's `--buffer-symbols` and `--transaction-symbols` both read
libgui build ID `fef25475422c7dc24210d3a914952695`. Results on this host:

| Symbol queried | Infinix SDK 36.0 |
|---|---|
| Six-argument `setBuffer` (SDK 34) | Absent |
| Seven-argument `setBuffer` (SDK 35) | Found |
| Const `Transaction::getId` | Found |
| Non-const `Transaction::getId` | Absent |
| Transaction vtable | Absent |

These passive probes read ELF exports without invoking the graphics methods.
No SDK 34 runtime was tested. Capture actual firmware exports and framework
transaction numbers before a live test. Verify terminal FPS and task switches
under shell UID 2000 separately from graphics, release fences and touch.

## M5l isolated draw-only adapter (2026-12-25)

[Build and test commands](../qualification.md#run-individual-checks) ·
[ABI decisions](../research/graphics.md#android-14).
Termux host: Infinix X6873, ARM64 SDK 36.0, 4096-byte pages. The input
hashes are in `target/m5l/libfps_android14_v4.json`. The passive probe's
SHA-256 was `bf11d1156175a989b126a5dc6c7549490f532b6d0d578fd1085c4efdd52af9a5`.

```text
python3 -B tests/m5k_checks.py offline --sdk 34
SDK 36 host: Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
M5l: Android 16 link fixtures verified; no SDK 34 runtime evidence.
libfps_android14_v4.so: 91/92 imports verified; SDK 34 setBuffer absent from link fixtures, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=e30a86852cd8802122fb32c9b0092bcf4e1e72c782090c145116c795be769f1e
== readelf -d /data/data/com.termux/files/home/fps-overlay/target/m5l/tmpmeqono1r/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 48K Dec 25 19:32 /data/data/com.termux/files/home/fps-overlay/target/m5l/tmpmeqono1r/compat
compat: API 33 checked 44 imports ['LIBC'], NEEDED=['libdl.so', 'libz.so', 'libc.so'], 3 LOAD segments 4/16 KiB OK
M5l artifacts: target/m5l
libgui.so fef25475422c7dc24210d3a914952695 {'_ZN7android21SurfaceComposerClient11Transaction5getIdEv': 'absent', '_ZNK7android21SurfaceComposerClient11Transaction5getIdEv': 'found', '_ZTVN7android21SurfaceComposerClient11TransactionE': 'absent'}
setBuffer SDK 34: absent SDK 35: found
PASS passive libfps_android14_v4.so: 92 imports, 8 libraries, 1 expected absent
PASS Android 14 fixture: 120-byte parcel, fresh ID, ownership and rejection paths
PASS SDK 36 loader rejected missing six-argument setBuffer
Testing entry with a trap for the absent export:
PASS /data/data/com.termux/files/home/fps-overlay/target/m5l/libfps_android14_v4.so: DSO loaded, entry refused activation
PASS M5l offline; SDK 34 runtime untested
exit=0
```

The normal loader stopped before entry. A second test executable exported
only the missing method as a trap so the unchanged library could reach its
SDK guard. It refused activation without invoking the trap. The trap is
absent from both the candidate and the probe. A temporary ELF copy with
a second unresolved import failed the audit. Swapping the Android 14 and 15
libraries failed the signature checks in both directions.

```text
python3 -B tests/m5k_checks.py inspect --sdk 34 --serial emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
usage: m5k_checks.py [-h] {offline,inspect} ...
m5k_checks.py: error: need ARM64 SDK 34 and 4/16 KiB pages; got SDK 36, arm64-v8a, page=4096
exit=2
```

That serial identifies the physical Infinix. Nothing was staged. Simulated
inspection passed 11 cases per SDK, including a successful probe-only run,
missing or wrong providers, changed fingerprint, mismatched build IDs,
incorrect markers, an unknown result and cleanup on a probe error.
`python3 -B tests/compat_probe.py` checked exact symbol matches with neither,
either or both signatures and an unreadable library.

The SDK 35 rerun (`python3 -B tests/m5k_checks.py offline`, exit 0) produced
`7ea1ad11d3059724545ccbb0f55439e5e321e8c2899ccb5cf5a59333d126a9a4` after
sharing the initializer. All 92 imports matched the host, and entry refused
activation. Both versions passed the nine M5k cases with their own generated
codec. Rebuilding variants 1, 2 and 4 in temporary storage and packing with
the existing launcher reproduced the M5i review package byte for byte. The
selector test rejected SDK 34 and 35 graphics even with `--experimental`.
No SDK 34 or 35 runtime, compositor or touch qualification is implied.

## M5m Android 13 offline checks (2026-12-25)

The [launcher assessment](../research/compatibility.md#arm64-reference-check) used the M5i review
package. The [graphics fixture](../research/graphics.md#android-13) compiled
against 37 pinned Android 13 inputs and shared platform dependencies. Only
the local parcel fixture ran on the ARM64 SDK 36 host. It used Android 13's
timeline reader and writer with a hand-built surrounding payload and no
direct dependency on libgui or libbinder_ndk. It did not invoke the real
Android 13 transaction factory.

Commands and output excerpts (exit 0 each):

```text
python3 -B tests/m5j_reference.py --sdk 33
package sha256=72cb061616bc349b51f01940b7ef283abb89b69928371f025f491278154147a8
Reference matches: 122 {'libbinder_ndk.so': 20, 'libc.so': 97, 'libdl.so': 5}
SDK 33: optional ABinderProcess_isThreadPoolStarted absent as expected
PASS SDK 33 ARM64 reference: 3 Binder helper signatures; no runtime test
python3 -B tests/m5m_graphics.py --parcel
PASS API 33/34: 13 shared methods; createSurface and setBuffer differ; no SDK 33 getId
PASS SDK 33 raw timeline: 104-byte parcel; SDK 34/35 timelines misdecode as expected
python3 -B tests/m5l_graphics.py --parcel
PASS API 34/35: 15 shared method names; setBuffer differs by dequeueTime
PASS SDK 34 timeline: SDK 35 parcel decoded (136 bytes), re-encoded (120 bytes)
python3 -B tests/m5j_device.py prepare --sdk 33
PASS M5m offline preparation
python3 -B tests/compat_probe.py
PASS SDK 33 libgui lookups: unreadable, newer overloads and exact matches
cargo test --locked --offline
test result: ok. 71 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.21s
```

On the physical Infinix, `target/m5j/draw --android13-symbols` found the
factory and `clear` but neither older surface method nor the old metadata
constructor. The buffer and transaction reports agreed on libgui build ID
`fef25475422c7dc24210d3a914952695`. Local synthetic replay of `passive()`
verified SDK 33/34/35 report selection and accepted absent graphics exports.
It rejected eight changed SDK 33 inputs: UID, SDK, artifact hash, each of
three libgui build IDs, missing lookup keys and an invalid lookup value.

Both commands exited 2 before staging on the Infinix:

```text
python3 -B tests/m5j_device.py inspect --sdk 33 --serial emulator-5554
python3 -B tests/m5j_device.py live --sdk 33 --serial emulator-5554
m5j_device.py: error: need ARM64 SDK 33 and 4/16 KiB pages; got SDK 36, arm64-v8a, page=4096
```

No Android 13 runtime, callback removal, graphics or input result is claimed.

## M5n native callback removal (2026-12-25)

[Runner](../../tests/m5n_device.py) · [Probe](../../probes/fps_callbacks.c) ·
[Replay](../../tests/m5n_replay.py). The probe resolves the three FPS codes on
startup from framework.jar. One immutable callback per registration, even for
the same task. Timestamps below are CLOCK_MONOTONIC milliseconds: start of
register request, callback entry, successful remove reply, destruction of
Binder userdata and end of observation. A pipe overflow, malformed callback
or service death prevents a passing trace. The probe has a 90 s watchdog.

```text
python3 -B tests/m5n_device.py offline
fps-callbacks: API 33 checked 63 imports ['LIBBINDER_NDK', 'LIBBINDER_NDK31', 'LIBC'], NEEDED=['libbinder_ndk.so', 'libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
probe sha256=340f8e8d2b79f5118393894cdb16b8a9b0b0cce7180b0338501c9f9dd0a8330e
......
Ran 6 tests in 0.007s
OK
exit=0
```

The [analyzer](../../tests/m5n_trace.py) requires a positive reading for each
registration. For a repeat, at least two fresh deliveries must span ≥400 ms
beyond the previous removal + 1500 ms. Two or more late deliveries from
one retired registration spanning ≥400 ms and overlapping the new stream
on the same task indicate persistent delivery. Zero readings count as events.
Require ≥2500 ms after the final removal. Clean also requires no late events
and actual callback destruction. A missing release or a single late callback
alone is inconclusive. These are diagnostic thresholds, not platform guarantees.

Physical Infinix X6873, serial emulator-5554, SDK 36.0, ARM64, 4096-byte pages,
shell UID 2000, SELinux Enforcing. Firmware:
`Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys`.
Maps showed libbinder_ndk without libart, libandroid_runtime or libgui. The
runner verified the executable path, SHA-256 and exit, then removed staging.
Native stdout and runner results (ADB setup and cleanup lines omitted):

<details>
<summary>Transcript 4 · 62 lines</summary>

```text
python3 -B tests/m5n_device.py control --sdk 36 --serial emulator-5554
ready 18196
register 1 164 172673367
sample 1 164 172673425 33.4292984
sample 1 164 172673927 33.2291222
sample 1 164 172674442 33.0299301
sample 1 164 172674976 33.0299873
sample 1 164 172675509 33.430275
sample 1 164 172676009 33.2288971
sample 1 164 172676519 31.8954582
sample 1 164 172677040 31.5405674
remove 1 164 172677539
register 2 164 172677590
sample 2 164 172677604 30.5067348
sample 2 164 172678106 30.0147762
sample 2 164 172678637 30.6760349
sample 2 164 172679147 31.0314198
sample 2 164 172679669 31.8094501
sample 2 164 172680181 32.1988487
sample 2 164 172680705 33.3481789
sample 2 164 172681205 32.4986458
sample 2 164 172681734 32.2693672
remove 2 164 172681764
released 1 164 172681804
released 2 164 172693240
finish 172693406
generation=1 task=164 active=8 positive=8 drain=0 late=0 released=1
generation=2 task=164 active=9 positive=9 drain=0 late=0 released=1 fresh=6 spaced=1 tail_ms=11642
control result=clean
M5n control SDK 36: clean
exit=0

python3 -B tests/m5n_device.py recovery --sdk 36 --serial emulator-5554
ready 17644
register 1 164 172603402
sample 1 164 172603415 27.6357231
sample 1 164 172603925 39.5939064
sample 1 164 172604462 41.3514938
sample 1 164 172604991 49.8418045
sample 1 164 172605495 41.0474091
sample 1 164 172606026 40.4600105
sample 1 164 172606528 34.4594498
sample 1 164 172607045 30.1774426
sample 1 164 172607553 31.7190876
SIGKILL exit=137; staged process gone
ready 17698
register 1 164 172608154
sample 1 164 172608178 50.7551575
sample 1 164 172608679 55.2685318
sample 1 164 172609191 48.1241417
sample 1 164 172609709 45.7594719
sample 1 164 172610221 39.5888176
sample 1 164 172610777 32.27005
sample 1 164 172611310 27.9135265
sample 1 164 172611819 27.9126911
remove 1 164 172612301
released 1 164 172630391
finish 172630524
generation=1 task=164 active=8 positive=8 drain=0 late=0 released=1 tail_ms=18223
restart result=clean
M5n recovery SDK 36: clean
exit=0
```

</details>

Earlier control runs were inconclusive (exit 3). In one, an old callback
arrived in the same millisecond as removal; neither object was freed within
3046 ms. In another, both were freed after about 19.5 s from the final
remove, but only one new delivery cleared the drain window. The runner now
waits 4–8 s per registration and 3–25 s after the final remove. Foreground
changes interrupted one control and one recovery attempt; both cleaned up.
An interrupted control originally threw an error (exit 1); changes during
observation now return inconclusive.

```text
python3 -B tests/m5n_device.py switches --sdk 33 --serial emulator-5554
m5n_device.py: error: need ARM64 SDK 33 and 4/16 KiB pages; got SDK 36, arm64-v8a, page=4096
exit=2
```

Rejected before staging. Simulated focus and shell calls verified two Settings
round trips and Home restoration on an interrupted Settings observation. No
live SDK 33 result. The forced-death test establishes client recovery only;
the new client cannot observe the old service-side listener directly.

## M5o Android 13 transaction and teardown (2026-12-25)

[Commands](../qualification.md#run-individual-checks) ·
[Protocol and limits](../research/graphics.md#android-13).
ARM64 SDK 36 Termux host. The declaration object was never linked. The local
stand-in used the pinned SDK 33 timeline codec and the host's platform
Parcel. The rejection tests include a seek without writing and a short
write followed by a seek to byte 104. Both would report an apparent size
of 104 if the cursor were not rewound before measuring the underlying data.

```text
python3 -B tests/m5o_checks.py
PASS API 33 declarations: platform Parcel, factory, clear, hide and apply only
PASS SDK 33 stand-in: 104-byte round trip, retained ID, virtual destruction and rejection paths
PASS reservation cancellation, retirement, handoff, invalid indices, delayed fence, dropped frame, duplicate/stale releases, late callback, HUP and invalid fd
PASS SDK 33 teardown model: retirement, removal, late callbacks, fences and timeouts
exit=0

python3 -B tests/m5m_graphics.py --parcel
PASS API 33/34: 13 shared methods; createSurface and setBuffer differ; no SDK 33 getId
PASS SDK 33 raw timeline: 104-byte parcel; SDK 34/35 timelines misdecode as expected
exit=0
```

The teardown model used simulated layer removal, a monotonic test clock and
real event descriptors. It verified that the last submitted frame may be
dropped, retired slots cannot be reused, and callbacks after a timeout do
not wake the old descriptor. No Android 13 factory or compositor ran here.

## M5p Android 13 draw-only adapter (2026-12-25)

[Commands](../qualification.md#run-individual-checks) ·
[Design](../research/graphics.md#android-13).
The ARM64 SDK 36 host built variant 32 using the pinned SDK 33 headers.
`target/m5p/libfps_android13_v4.json` records the link input hashes and
`qualified: false`. The passive probe SHA-256 was
`8bca761d875f6f13ff859a848b7243ebe6c1c403fbe9f42923aecc7a68401de3`.

```text
python3 -B tests/m5k_checks.py offline --sdk 33
SDK 36 host: Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
M5p: Android 16 link fixtures verified; no SDK 33 runtime evidence.
libfps_android13_v4.so: 106/110 imports verified; 4 expected absent from link fixtures, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=4df6c605d71c6c19e9a25b87b0378e28b072c092720460786d54c6e3f3c016bd
== readelf -d /data/data/com.termux/files/home/fps-overlay/target/m5p/tmp_ea42s2j/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 50K Dec 25 22:05 /data/data/com.termux/files/home/fps-overlay/target/m5p/tmp_ea42s2j/compat
compat: API 33 checked 44 imports ['LIBC'], NEEDED=['libdl.so', 'libz.so', 'libc.so'], 3 LOAD segments 4/16 KiB OK
M5p artifacts: target/m5p
libgui.so fef25475422c7dc24210d3a914952695 {'_ZN7android21SurfaceComposerClient11Transaction5getIdEv': 'absent', '_ZNK7android21SurfaceComposerClient11Transaction5getIdEv': 'found', '_ZTVN7android21SurfaceComposerClient11TransactionE': 'absent'}
setBuffer SDK 34: absent SDK 35: found
SDK 33 graphics: {'createSurface': 'absent', 'setBuffer': 'absent', 'metadata': 'absent', 'factory': 'found', 'clear': 'found'}
PASS passive libfps_android13_v4.so: 110 imports, 7 libraries, 4 expected absent
PASS SDK 33 removal observer: exact layer ID, strict lists, overflow, timeouts and child cleanup
PASS SDK 36 loader rejected SDK 33 missing export: dlopen failed: cannot locate symbol "_ZTVN7android13LayerMetadataE" referenced by "/data/data/com.termux/files/home/fps-overlay/target/m5p/libfps_android13_v4.so"...
Testing entry with traps for absent exports:
PASS /data/data/com.termux/files/home/fps-overlay/target/m5p/libfps_android13_v4.so: DSO loaded, entry refused activation
PASS M5p offline; SDK 33 runtime untested
exit=0
```

The four missing SDK 33 imports were `createSurface`, the five-argument
`setBuffer`, the `android::LayerMetadata` constructor and its vtable. They
remain strong imports. Only the second test executable supplied substitutes
for them to reach the SDK guard. The DSO refused activation. The observer
fixture used synthetic layer lists and a subprocess that emulated dumpsys.
It checked late creation, exact ID matching, disappearance, denial, malformed
output, overflow and child cleanup on hangs both before and after EOF.

The connected serial is the physical SDK 36 Infinix. The passive device
runner rejected it before staging. No SDK 33 firmware, pixels, release
callbacks or input were qualified.

```text
python3 -B tests/m5k_checks.py inspect --sdk 33 --serial emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
usage: m5k_checks.py [-h] {offline,inspect} ...
m5k_checks.py: error: need ARM64 SDK 33 and 4/16 KiB pages; got SDK 36, arm64-v8a, page=4096
exit=2
```

The SDK 33 parser deliberately requires the sequence at the end of each
layer name. A read-only check of the SDK 36 Infinix list found a different
format. These commands summarize the shape without recording layer names.
They do not test the SDK 33 service.

```text
python3 -B - <<'PY'
import re, subprocess
out = subprocess.run(['adb','-s','emulator-5554','shell','dumpsys','-t','1','SurfaceFlinger','--list'],capture_output=True,timeout=4,check=True)
print('SDK36 control: lines',len(out.stdout.splitlines()),'valid suffixes',sum(bool(re.fullmatch(rb'.+#[0-9]+',l)) for l in out.stdout.splitlines()),'stderr bytes', len(out.stderr),'newline',out.stdout.endswith(b'\n'))
PY
SDK36 control: lines 189 valid suffixes 0 stderr bytes 0 newline True
exit=0

python3 -B - <<'PY'
import re, subprocess, collections
out = subprocess.run(['adb','-s','emulator-5554','shell','dumpsys','-t','1','SurfaceFlinger','--list'],capture_output=True,timeout=4,check=True)
print(collections.Counter(re.sub(rb'[^#\d\s]',b'x',re.sub(rb'[0-9]+',b'0',line))[-8:] for line in out.stdout.splitlines()).most_common(8))
PY
[(b'xxxxxx0x', 96), (b'xx0 xx0x', 62), (b'xxxxx#0x', 16), (b'x#0 xx0x', 4), (b'#0 xxx0x', 3), (b'x0 xxx0x', 1)]
exit=0
```

The shared build and test changes also passed the two previous adapter
suites, reproducing the M5l and M5k library hashes. The Rust selector test
covers SDK 33–35 with and without `--experimental`.

```text
python3 -B tests/m5k_checks.py offline --sdk 34
SDK 36 host: Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
M5l: Android 16 link fixtures verified; no SDK 34 runtime evidence.
libfps_android14_v4.so: 91/92 imports verified; 1 expected absent from link fixtures, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=e30a86852cd8802122fb32c9b0092bcf4e1e72c782090c145116c795be769f1e
== readelf -d /data/data/com.termux/files/home/fps-overlay/target/m5l/tmp8a9f5ehn/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 49K Dec 25 22:01 /data/data/com.termux/files/home/fps-overlay/target/m5l/tmp8a9f5ehn/compat
compat: API 33 checked 44 imports ['LIBC'], NEEDED=['libdl.so', 'libz.so', 'libc.so'], 3 LOAD segments 4/16 KiB OK
M5l artifacts: target/m5l
libgui.so fef25475422c7dc24210d3a914952695 {'_ZN7android21SurfaceComposerClient11Transaction5getIdEv': 'absent', '_ZNK7android21SurfaceComposerClient11Transaction5getIdEv': 'found', '_ZTVN7android21SurfaceComposerClient11TransactionE': 'absent'}
setBuffer SDK 34: absent SDK 35: found
PASS passive libfps_android14_v4.so: 92 imports, 8 libraries, 1 expected absent
PASS Android 14 fixture: 120-byte parcel, fresh ID, ownership and rejection paths
PASS SDK 36 loader rejected SDK 34 missing export: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient11Transaction9setBufferERKNS_2spINS_14SurfaceControlEEERKNS2_INS_13GraphicBufferEEERKNSt3__18optionalINS2_INS_5FenceEEEEERKNSC_ImEEjNSB_8functionIFvRKNS_17ReleaseCallbackIdERKSE_NSC_IjEEEEE" referenced by "/data/data/com.termux/files/home/fps-overlay/target/m5l/libfps_android14_v4.so"...
Testing entry with traps for absent exports:
PASS /data/data/com.termux/files/home/fps-overlay/target/m5l/libfps_android14_v4.so: DSO loaded, entry refused activation
PASS M5l offline; SDK 34 runtime untested
exit=0

python3 -B tests/m5k_checks.py offline --sdk 35
SDK 36 host: Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
M5k: Android 16 link fixtures verified; no SDK 35 runtime evidence.
libfps_android15_v4.so: 92/92 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=7ea1ad11d3059724545ccbb0f55439e5e321e8c2899ccb5cf5a59333d126a9a4
== readelf -d /data/data/com.termux/files/home/fps-overlay/target/m5k/tmprae2ag0h/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 49K Dec 25 22:01 /data/data/com.termux/files/home/fps-overlay/target/m5k/tmprae2ag0h/compat
compat: API 33 checked 44 imports ['LIBC'], NEEDED=['libdl.so', 'libz.so', 'libc.so'], 3 LOAD segments 4/16 KiB OK
M5k artifacts: target/m5k
libgui.so fef25475422c7dc24210d3a914952695 {'_ZN7android21SurfaceComposerClient11Transaction5getIdEv': 'absent', '_ZNK7android21SurfaceComposerClient11Transaction5getIdEv': 'found', '_ZTVN7android21SurfaceComposerClient11TransactionE': 'absent'}
setBuffer SDK 34: absent SDK 35: found
PASS passive libfps_android15_v4.so: 92 imports, 8 libraries
PASS Android 15 fixture: 136-byte parcel, fresh ID, ownership and rejection paths
PASS /data/data/com.termux/files/home/fps-overlay/target/m5k/libfps_android15_v4.so: DSO loaded, entry refused activation
PASS M5k offline; SDK 35 runtime untested
exit=0

cargo test --locked --offline --quiet

running 71 tests
.......................................................................
test result: ok. 71 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.21s
exit=0
```

Rebuild the three packaged backends in temporary storage and use the existing
launcher to compare the whole package. A separate temporary package with a
valid digest but only variant 32 must fail passive inspection.

```text
python3 -B - <<'PY'
import hashlib, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, 'scripts')
import build_backends as b
assert list(b.VARIANTS) == [1, 2, 4]
subprocess.run(['sha256sum', '-c', 'SHA256SUMS'], cwd=b.LIBS, check=True)
with tempfile.TemporaryDirectory(dir=b.ROOT / 'target') as td:
    t = Path(td)
    b.BACKENDS, b.OUTPUT = t / 'backends', t / b.RELEASE
    b.main()
    assert b.OUTPUT.read_bytes() == (b.ROOT / 'target' / b.RELEASE).read_bytes()
    assert hashlib.sha256(b.OUTPUT.read_bytes()).hexdigest() == '72cb061616bc349b51f01940b7ef283abb89b69928371f025f491278154147a8'
    print('PASS packaged variants 1, 2, 4: byte-identical M5i review release')
PY
libbinder.so: OK
libbinder_ndk.so: OK
libc++.so: OK
libgui.so: OK
libinput.so: OK
liblog.so: OK
libnativewindow.so: OK
libui.so: OK
libutils.so: OK
fps-overlay: API 33 checked 122 imports ['LIBBINDER_NDK', 'LIBBINDER_NDK31', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 189/189 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
libfps_draw_v4.so: 70/70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
libfps_qpr2_v4.so: 87/87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
target/tmprdle3wkh/aarch64-linux-android/release/fps-overlay bytes=1199496 sha256=72cb061616bc349b51f01940b7ef283abb89b69928371f025f491278154147a8
PASS packaged variants 1, 2, 4: byte-identical M5i review release
exit=0

python3 -B - <<'PY'
import subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, 'scripts')
from build_backends import LAUNCHER, ROOT, pack
from build_draw import SDK33
with tempfile.TemporaryDirectory(dir=ROOT / 'target') as td:
    exe = Path(td) / 'unexpected'
    exe.write_bytes(pack(LAUNCHER.read_bytes(), {32: SDK33.candidate.read_bytes()}, abi=4))
    exe.chmod(0o700)
    result = subprocess.run([exe, '--compat'], capture_output=True, text=True, timeout=5)
    print(result.stderr.strip(), 'exit=' + str(result.returncode))
    assert result.returncode == 1 and 'package: unknown backend ID' in result.stderr
PY
compat: package: unknown backend ID exit=1
exit=0
```

## M5q isolated transaction trials (2026-12-26)

[Commands](../qualification.md#run-individual-checks). The SDK 36.0 Infinix
served as a negative control. All three native trials refused this platform
before calling the factory. The passive replay substitutes the SDK, UID and
transaction markers in host reports. It tests the checks, not an older OS.
The watchdog tests use real child processes, including one that closes its
output and hangs. The SDK 33 device command below correctly stopped before
staging: `emulator-5554` is this phone's ADB serial.

```text
python3 -B tests/m5q_device.py offline
Host: Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys 4096 36.0
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
PASS watchdog: success, late failure, SIGKILL, 3 s timeout after EOF and reaping
trial SDK 33: 51 imports, 4/16 KiB OK, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libc++.so', 'libdl.so', 'libc.so'] sha256=74584cbb91ffdd87b566046b7649639e12354689feed56a497e7a62687ec8e26
compat: API 33 checked 44 imports ['LIBC'], NEEDED=['libdl.so', 'libz.so', 'libc.so'], 3 LOAD segments 4/16 KiB OK
watch=a2daa739471c47a7dd2c9ed28009a437c6837b56b97b4eb91784575457acd777 compat=255bc88e71def147ae59c1ad2ecf88c0f3b9461b3705192f4743b21c8c4d634c
PASS passive trial: 51 imports, 6 libraries
libgui.so fef25475422c7dc24210d3a914952695 {'_ZN7android21SurfaceComposerClient11Transaction5getIdEv': 'absent', '_ZNK7android21SurfaceComposerClient11Transaction5getIdEv': 'found', '_ZTVN7android21SurfaceComposerClient11TransactionE': 'absent'}
PASS SDK 33 simulated passive gate: identity, hash, build ID, markers and providers
PASS SDK 33 trial refused SDK 36 before factory; runtime untested
trial SDK 34: 55 imports, 4/16 KiB OK, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'] sha256=26ff2d8ef3f5bd668c70cb09610804cac291f6e87ed41c45d590dcd3f355f5bd
compat: API 33 checked 44 imports ['LIBC'], NEEDED=['libdl.so', 'libz.so', 'libc.so'], 3 LOAD segments 4/16 KiB OK
watch=a2daa739471c47a7dd2c9ed28009a437c6837b56b97b4eb91784575457acd777 compat=a88b1055703739a51108f1bb716e69420488ca56b7eee9e14d6020a6091130ea
PASS passive trial: 55 imports, 7 libraries
libgui.so fef25475422c7dc24210d3a914952695 {'_ZN7android21SurfaceComposerClient11Transaction5getIdEv': 'absent', '_ZNK7android21SurfaceComposerClient11Transaction5getIdEv': 'found', '_ZTVN7android21SurfaceComposerClient11TransactionE': 'absent'}
PASS SDK 34 simulated passive gate: identity, hash, build ID, markers and providers
PASS SDK 34 trial refused SDK 36 before factory; runtime untested
trial SDK 35: 55 imports, 4/16 KiB OK, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'] sha256=76b928fe1f458d83b68a8e6552e7f6ee48851555fdef2da173467778acf6872f
compat: API 33 checked 44 imports ['LIBC'], NEEDED=['libdl.so', 'libz.so', 'libc.so'], 3 LOAD segments 4/16 KiB OK
watch=a2daa739471c47a7dd2c9ed28009a437c6837b56b97b4eb91784575457acd777 compat=e47bdf13472650dc9ba8d734c69f3a4d0d8c640185d2984026bc44c677e14bc2
PASS passive trial: 55 imports, 7 libraries
libgui.so fef25475422c7dc24210d3a914952695 {'_ZN7android21SurfaceComposerClient11Transaction5getIdEv': 'absent', '_ZNK7android21SurfaceComposerClient11Transaction5getIdEv': 'found', '_ZTVN7android21SurfaceComposerClient11TransactionE': 'absent'}
PASS SDK 35 simulated passive gate: identity, hash, build ID, markers and providers
PASS SDK 35 trial refused SDK 36 before factory; runtime untested
exit=0

python3 -B tests/m5q_device.py run --sdk 33 --serial emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getconf PAGE_SIZE'
usage: m5q_device.py [-h] {offline,inspect,run} ...
m5q_device.py: error: need ARM64 SDK 33 and 4/16 KiB pages; got SDK 36, arm64-v8a, page=4096
4096
exit=0
exit=2
```

Seven workflow tests use the SDK 33 scanner with simulated target identity,
ADB staging and trial replies. A success line followed by a failing exit is
rejected. No SDK 33–35 factory or graphics run took place.

```text
python3 -B tests/m5q_workflow.py -v
test_clean_exit (__main__.Workflow.test_clean_exit) ... ok
test_failure_after_success_reply (__main__.Workflow.test_failure_after_success_reply) ... ok
test_missing_export (__main__.Workflow.test_missing_export) ... ok
test_passive_only (__main__.Workflow.test_passive_only) ... ok
test_target_changed_before_trial (__main__.Workflow.test_target_changed_before_trial) ... ok
test_truncated_reply (__main__.Workflow.test_truncated_reply) ... ok
test_wrong_sdk_before_staging (__main__.Workflow.test_wrong_sdk_before_staging) ... ok

----------------------------------------------------------------------
Ran 7 tests in 1.545s

OK
exit=0
```

The SDK 34 and 35 adapters now check the actual parcel length with the
cursor at zero, preserve the input and use a fresh destination for each
encoding. These offline reruns from December 25 cover the updated local
fixtures and the new library hashes. Both adapters remain outside the release.

```text
python3 -B tests/m5k_checks.py offline --sdk 34
SDK 36 host: Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
M5l: Android 16 link fixtures verified; no SDK 34 runtime evidence.
libfps_android14_v4.so: 90/91 imports verified; 1 expected absent from link fixtures, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=d06fa3d62a3784d85790ef77ba38c00546781df07aad07a4c4f8305bc683f2b1
== readelf -d /data/data/com.termux/files/home/fps-overlay/target/m5l/tmp002lb4p3/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 49K Dec 25 22:39 /data/data/com.termux/files/home/fps-overlay/target/m5l/tmp002lb4p3/compat
compat: API 33 checked 44 imports ['LIBC'], NEEDED=['libdl.so', 'libz.so', 'libc.so'], 3 LOAD segments 4/16 KiB OK
M5l artifacts: target/m5l
libgui.so fef25475422c7dc24210d3a914952695 {'_ZN7android21SurfaceComposerClient11Transaction5getIdEv': 'absent', '_ZNK7android21SurfaceComposerClient11Transaction5getIdEv': 'found', '_ZTVN7android21SurfaceComposerClient11TransactionE': 'absent'}
setBuffer SDK 34: absent SDK 35: found
PASS passive libfps_android14_v4.so: 91 imports, 8 libraries, 1 expected absent
PASS Android 14 fixture: 120-byte parcel, fresh ID, ownership and rejection paths
PASS SDK 36 loader rejected SDK 34 missing export: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient11Transaction9setBufferERKNS_2spINS_14SurfaceControlEEERKNS2_INS_13GraphicBufferEEERKNSt3__18optionalINS2_INS_5FenceEEEEERKNSC_ImEEjNSB_8functionIFvRKNS_17ReleaseCallbackIdERKSE_NSC_IjEEEEE" referenced by "/data/data/com.termux/files/home/fps-overlay/target/m5l/libfps_android14_v4.so"...
Testing entry with traps for absent exports:
PASS /data/data/com.termux/files/home/fps-overlay/target/m5l/libfps_android14_v4.so: DSO loaded, entry refused activation
PASS M5l offline; SDK 34 runtime untested
exit=0

python3 -B tests/m5k_checks.py offline --sdk 35
SDK 36 host: Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
M5k: Android 16 link fixtures verified; no SDK 35 runtime evidence.
libfps_android15_v4.so: 91/91 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=0fa53a8eeedab8eac9cc64a0927d11047bd7792b4ba2e8fe7bddc16701878817
== readelf -d /data/data/com.termux/files/home/fps-overlay/target/m5k/tmpfii1e8mb/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 49K Dec 25 22:39 /data/data/com.termux/files/home/fps-overlay/target/m5k/tmpfii1e8mb/compat
compat: API 33 checked 44 imports ['LIBC'], NEEDED=['libdl.so', 'libz.so', 'libc.so'], 3 LOAD segments 4/16 KiB OK
M5k artifacts: target/m5k
libgui.so fef25475422c7dc24210d3a914952695 {'_ZN7android21SurfaceComposerClient11Transaction5getIdEv': 'absent', '_ZNK7android21SurfaceComposerClient11Transaction5getIdEv': 'found', '_ZTVN7android21SurfaceComposerClient11TransactionE': 'absent'}
setBuffer SDK 34: absent SDK 35: found
PASS passive libfps_android15_v4.so: 91 imports, 8 libraries
PASS Android 15 fixture: 136-byte parcel, fresh ID, ownership and rejection paths
PASS /data/data/com.termux/files/home/fps-overlay/target/m5k/libfps_android15_v4.so: DSO loaded, entry refused activation
PASS M5k offline; SDK 35 runtime untested
exit=0
```

## M5r isolated drawing (2026-12-26)

[Instructions](../qualification.md#run-individual-checks) ·
[Native child](../../probes/draw_trial.c) · [Runner](../../tests/m5r_device.py).
The ARM64 Infinix X6873, SDK 36.0, 4 KiB, ran the standalone variant 2
from the M5i review build as shell UID 2000. Layer `fps_m5r_7921#166177`
moved from (64,192) to (1064,2464) on the 1224 × 2720 display without a
second present. The 96 × 96 RGBA hashes matched. At both positions all
8,464 sampled interior pixels matched the expected quadrants, and no test
pattern remained in the old position. After checked destruction, both
locations were clear, the process exited 0 and the layer and window were gone.
No input channel or ART mapping was observed. The runner removed its staging
directory. This is one control run, not Android 13–15, rotation or stress
qualification. `emulator-5554` is the physical Infinix's ADB serial.

The SDK 36.0 offline fixtures simulate the draw-only ABI and target gates.
They include a native child hanging after output EOF under the actual 30 s
watchdog. The wrong-SDK command failed before creating a device directory.

```text
python3 -B tests/m5r_device.py offline
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS M5r gate: firmware, DSO hash, active factory, library build IDs and stale evidence
PASS M5r observer: exact layer ID, owner, empty region, channel absence and removal
PASS M5r pixels: colors, movement, stale/partial layers, removal and screenshot errors
PASS native draw fixture: pixels, move, API rejection, portrait gate, EOF, skip, failed present/move/drain, exactly one checked teardown per layer
PASS M5r handshake: ordered barriers, partial/trailing replies and failure after drain
PASS watchdog: success, late failure, SIGKILL, 30 s timeout after EOF and reaping
PASS M5r offline sha256: {'watch': '407dbc4fa4bafd1b18557b4e5f421ddd98617f5e8f1fa55e9fbdb661bdabdef1', 'trial': 'a2fab376ca96fea584af0454213e97f12bbe5eeac0da7b49154bfc72c9eb4749'}
exit=0

python3 -B tests/m5r_device.py run --sdk 35 --serial emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
usage: m5r_device.py [-h] {offline,run} ...
m5r_device.py: error: need ARM64 SDK 35 and 4/16 KiB pages; got SDK 36, arm64-v8a, page=4096
exit=2
```

The observer checks `adb shell dumpsys -t 2 SurfaceFlinger --list` and
`adb shell dumpsys -t 2 input`. It reports only the diagnostic's own entries.
The child receives `move` and `finish` over stdin, one after each verified
capture. Screenshots and unrelated app names are not stored. See
`cache/m5r-36-pc_p2h9u/` for the run manifest, child output and result JSON.

<details>
<summary>Transcript 5 · 139 lines</summary>

```text
ANDROID_SERIAL=emulator-5554 python3 -B -c 'import sys; sys.path.insert(0,"tests"); from m5r_observe import observe; observe()'
PASS M5r: no trial layer, dispatcher window or channel
exit=0

python3 -B tests/m5r_device.py run --sdk 36 --serial emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'id -u'
2000
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
Evidence: cache/m5r-36-pc_p2h9u
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
PASS M5r: no trial layer, dispatcher window or channel
$ adb shell 'mkdir -m 700 /data/local/tmp/m5r.f2b682e7'
exit=0
$ adb push target/m5r/watch /data/local/tmp/m5r.f2b682e7/watch
target/m5r/watch: 1 file pushed, 0 skipped. 13.4 MB/s (6464 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5r.f2b682e7/watch'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5r.f2b682e7/watch'
407dbc4fa4bafd1b18557b4e5f421ddd98617f5e8f1fa55e9fbdb661bdabdef1  /data/local/tmp/m5r.f2b682e7/watch
exit=0
$ adb push target/m5r/trial /data/local/tmp/m5r.f2b682e7/trial
target/m5r/trial: 1 file pushed, 0 skipped. 9.2 MB/s (8544 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5r.f2b682e7/trial'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5r.f2b682e7/trial'
a2fab376ca96fea584af0454213e97f12bbe5eeac0da7b49154bfc72c9eb4749  /data/local/tmp/m5r.f2b682e7/trial
exit=0
$ adb push target/backends/libfps_draw_v4.so /data/local/tmp/m5r.f2b682e7/draw.so
target/backends/libfps_draw_v4.so: 1 file pushed, 0 skipped. 50.1 MB/s (48992 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5r.f2b682e7/draw.so'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5r.f2b682e7/draw.so'
73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0  /data/local/tmp/m5r.f2b682e7/draw.so
exit=0
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'id -u'
2000
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell -T 'exec /data/local/tmp/m5r.f2b682e7/watch /data/local/tmp/m5r.f2b682e7/trial'
$ adb shell 'readlink /proc/7921/exe'
/data/local/tmp/m5r.f2b682e7/trial
exit=0
$ adb shell 'cat /proc/7921/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
adb exec-out screencap -p exit=0 shown: (64,192) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1 (1064,2464) matches=[0, 0, 0, 0]/2116 rgba_sha256=d7f3a97b9ef0e372f89c91bf3e5859fb2a7ec333378517d042e4db444d573b81
PASS M5r: fps_m5r_7921#166177 ownerPid=7921 NO_INPUT_CHANNEL touchableRegion=<empty>
$ adb shell 'readlink /proc/7921/exe'
/data/local/tmp/m5r.f2b682e7/trial
exit=0
$ adb shell 'cat /proc/7921/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
adb exec-out screencap -p exit=0 moved: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=ce042c0a9869e5ba5fe6b47457ad624ce5ca805f85de501ee092d3e9ef48e847 (1064,2464) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1
PASS M5r: fps_m5r_7921#166177 ownerPid=7921 NO_INPUT_CHANNEL touchableRegion=<empty>
shown pid=7921 sdk=36 variant=2 display=1224x2720
moved
drained
exit=0
PASS M5r: no trial layer, dispatcher window or channel
adb exec-out screencap -p exit=0 removed: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=ce042c0a9869e5ba5fe6b47457ad624ce5ca805f85de501ee092d3e9ef48e847 (1064,2464) matches=[0, 0, 0, 0]/2116 rgba_sha256=d7f3a97b9ef0e372f89c91bf3e5859fb2a7ec333378517d042e4db444d573b81
$ adb shell 'rm -f /data/local/tmp/m5r.f2b682e7/watch /data/local/tmp/m5r.f2b682e7/trial /data/local/tmp/m5r.f2b682e7/draw.so'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5r.f2b682e7'
exit=0
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'id -u'
2000
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
PASS M5r SDK 36 variant 2: visible pixels, move, no input or ART, drain and removal
exit=0
```

</details>

M5q regression checks after sharing the watchdog source and returning the
successful factory report to M5r:

```text
python3 -B - <<'PY'
import sys, tempfile
from pathlib import Path
sys.path.insert(0, 'tests')
from m5q_watch import check_watch
from loader_bundle import ROOT, compile_elf
with tempfile.TemporaryDirectory(dir=ROOT / 'target') as tmp:
    work = Path(tmp)
    watch = work / 'watch'
    compile_elf(watch, '-fPIE', '-pie', ROOT / 'probes/transaction_watch.c')
    check_watch(watch, work)
    assert watch.read_bytes() == (ROOT / 'target/m5q/watch').read_bytes()
    print('PASS M5q default watchdog unchanged')
PY
PASS watchdog: success, late failure, SIGKILL, 3 s timeout after EOF and reaping
PASS M5q default watchdog unchanged
exit=0

python3 -B tests/m5q_workflow.py -v
test_clean_exit (__main__.Workflow.test_clean_exit) ... ok
test_failure_after_success_reply (__main__.Workflow.test_failure_after_success_reply) ... ok
test_missing_export (__main__.Workflow.test_missing_export) ... ok
test_passive_only (__main__.Workflow.test_passive_only) ... ok
test_target_changed_before_trial (__main__.Workflow.test_target_changed_before_trial) ... ok
test_truncated_reply (__main__.Workflow.test_truncated_reply) ... ok
test_wrong_sdk_before_staging (__main__.Workflow.test_wrong_sdk_before_staging) ... ok

----------------------------------------------------------------------
Ran 7 tests in 1.096s

OK
exit=0
```

## M5s isolated graphics stress (2026-12-26)

[Instructions](../qualification.md#run-individual-checks) ·
[Child](../../probes/draw_trial.c) · [Stress runner](../../tests/m5s_stress.py).
One native child (PID 22054) used the pinned draw-only variant 2 on the
physical Infinix X6873 (SDK 36.0, 4 KiB, shell UID 2000). The child
created 20 distinct layers, IDs 166374–166393, and completed 60 accepted
submissions per layer. A further 5,312 attempts returned busy and retried
the same frame after 2 ms. This count is not a measure of displayed or
dropped frames. The 60th frame alone contained the four-color pattern.
All 20 final crops matched in all 8,464 sampled pixels and had identical
96 × 96 RGBA hashes. The other position was clear in each screenshot.

All 20 checked destroys drained. SurfaceFlinger and InputDispatcher
confirmed absence before each next layer. The final screenshot showed both
positions clear. No input channel or ART mapping was observed. FD count
was 13 at every post-drain sample. Warm PSS went from 4,661 KiB (cycle 5)
to 2,912 KiB (cycle 20), a change of −1,749 KiB. The warm range was
2,911–4,661 KiB. This run passed the M5e limits (FD span ≤3, PSS growth
≤2,048 KiB). The child exited 0 and staging was removed. No SDK 33–35
runtime, rotation or touch qualification is implied.

### Offline stress, movement regression and wrong-SDK refusal

The stress fixture checks each submitted pixel and independently counts
accepted frames, retries and checked teardown calls. It forces a failed
final drain, an interrupted exchange and a permanent skip. Each burst has
a three-second retry budget. The device supervisor spans loading through
exit, including ADB capture waits: 120 seconds for stress, 30 for movement.
The crash and hang tests use the same watchdog source with a short deadline
for M5s. The M5r regression exercises its actual 30 s deadline. Refactoring
the shared child changed the M5r test binary hash; the earlier live M5r
result belongs to its original hash. The release library is unchanged.

```text
python3 -B tests/m5r_device.py offline --stress
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS M5r gate: firmware, DSO hash, active factory, library build IDs and stale evidence
PASS M5r observer: exact layer ID, owner, empty region, channel absence and removal
PASS M5r pixels: colors, movement, stale/partial layers, removal and screenshot errors
PASS M5s resources: PID, PSS retry, warmup, incomplete samples and FD/PSS limits
PASS M5s handshake: 20 cycles, identity, counts, drain order, missing/partial/extra replies, abort and late exit
PASS watchdog: success, late failure, SIGKILL, 3 s timeout after EOF and reaping
PASS M5s native: 1200 accepted, 30 retries, 20 checked drains, EOF, failed present, final drain failure and persistent skips bounded
PASS m5s offline watchdog=120s sha256: {'watch': '3084f6116c79a8d29d729d72f6280c0c178ff2891c35c9b0631ba491977e19a0', 'trial': '370b3f9a83a9172791acb4e334d451a377a00acdc03067b966c51f5904a47790'}
exit=0

python3 -B tests/m5r_device.py offline
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS M5r gate: firmware, DSO hash, active factory, library build IDs and stale evidence
PASS M5r observer: exact layer ID, owner, empty region, channel absence and removal
PASS M5r pixels: colors, movement, stale/partial layers, removal and screenshot errors
PASS watchdog: success, late failure, SIGKILL, 30 s timeout after EOF and reaping
PASS native draw fixture: pixels, move, API rejection, portrait gate, EOF, skip, failed present/move/drain, exactly one checked teardown per layer
PASS M5r handshake: ordered barriers, partial/trailing replies and failure after drain
PASS m5r offline watchdog=30s sha256: {'watch': '407dbc4fa4bafd1b18557b4e5f421ddd98617f5e8f1fa55e9fbdb661bdabdef1', 'trial': 'c7c14def3e8be12406451fb59413491b8a05c9cb848b4e92523271a3a5a10437'}
exit=0

python3 -B tests/m5r_device.py run --stress --sdk 35 --serial emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
usage: m5r_device.py [-h] {offline,run} ...
m5r_device.py: error: need ARM64 SDK 35 and 4/16 KiB pages; got SDK 36, arm64-v8a, page=4096
exit=2
```

### Infinix stress transcript

The M5r observer checks `adb shell dumpsys -t 2 SurfaceFlinger --list` and
`adb shell dumpsys -t 2 input`, reporting only the trial's entries. The
host sends `release` after the final pixels and layer are verified. After
`drained=N` and removal, it samples `adb shell ls -1 /proc/22054/fd` and
`adb shell dumpsys -t 2 meminfo -s 22054` before sending `next`. See
`cache/m5s-36-1zxqo4yv/` for the manifest, child streams, `cycles.jsonl` and
`result.json`. No screenshots were saved.

<details>
<summary>Transcript 6 · 269 lines</summary>

```text
python3 -B tests/m5r_device.py run --stress --sdk 36 --serial emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'id -u'
2000
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
Evidence: cache/m5s-36-1zxqo4yv
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
PASS M5r: no trial layer, dispatcher window or channel
$ adb shell 'mkdir -m 700 /data/local/tmp/m5s.c5fbdda9'
exit=0
$ adb push target/m5s/watch /data/local/tmp/m5s.c5fbdda9/watch
target/m5s/watch: 1 file pushed, 0 skipped. 9.7 MB/s (6464 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5s.c5fbdda9/watch'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5s.c5fbdda9/watch'
3084f6116c79a8d29d729d72f6280c0c178ff2891c35c9b0631ba491977e19a0  /data/local/tmp/m5s.c5fbdda9/watch
exit=0
$ adb push target/m5s/trial /data/local/tmp/m5s.c5fbdda9/trial
target/m5s/trial: 1 file pushed, 0 skipped. 17.6 MB/s (9128 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5s.c5fbdda9/trial'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5s.c5fbdda9/trial'
370b3f9a83a9172791acb4e334d451a377a00acdc03067b966c51f5904a47790  /data/local/tmp/m5s.c5fbdda9/trial
exit=0
$ adb push target/backends/libfps_draw_v4.so /data/local/tmp/m5s.c5fbdda9/draw.so
target/backends/libfps_draw_v4.so: 1 file pushed, 0 skipped. 99.0 MB/s (48992 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5s.c5fbdda9/draw.so'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5s.c5fbdda9/draw.so'
73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0  /data/local/tmp/m5s.c5fbdda9/draw.so
exit=0
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'id -u'
2000
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell -T 'exec /data/local/tmp/m5s.c5fbdda9/watch /data/local/tmp/m5s.c5fbdda9/trial'
$ adb shell 'readlink /proc/22054/exe'
/data/local/tmp/m5s.c5fbdda9/trial
exit=0
$ adb shell 'cat /proc/22054/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
cycle=1 accepted=60 skipped=206
adb exec-out screencap -p exit=0 shown: (64,192) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1 (1064,2464) matches=[0, 0, 0, 0]/2116 rgba_sha256=d7f3a97b9ef0e372f89c91bf3e5859fb2a7ec333378517d042e4db444d573b81
PASS M5r: fps_m5r_22054#166374 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=4630
cycle=2 accepted=60 skipped=260
adb exec-out screencap -p exit=0 moved: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=4d4e1fdf01ba03e57c46778ca1bd94923fac1c57c7baa72195464bbb5a7ae4df (1064,2464) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1
PASS M5r: fps_m5r_22054#166375 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=4665
cycle=3 accepted=60 skipped=243
adb exec-out screencap -p exit=0 shown: (64,192) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1 (1064,2464) matches=[0, 0, 0, 0]/2116 rgba_sha256=d7f3a97b9ef0e372f89c91bf3e5859fb2a7ec333378517d042e4db444d573b81
PASS M5r: fps_m5r_22054#166376 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=4668
cycle=4 accepted=60 skipped=220
adb exec-out screencap -p exit=0 moved: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=6e92f3a6a7b1546caf003e2809436f3bf88abd5896a1a1e668a1b390bf09869c (1064,2464) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1
PASS M5r: fps_m5r_22054#166377 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=4664
cycle=5 accepted=60 skipped=284
adb exec-out screencap -p exit=0 shown: (64,192) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1 (1064,2464) matches=[0, 0, 0, 0]/2116 rgba_sha256=d7f3a97b9ef0e372f89c91bf3e5859fb2a7ec333378517d042e4db444d573b81
PASS M5r: fps_m5r_22054#166378 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=4661
cycle=6 accepted=60 skipped=278
adb exec-out screencap -p exit=0 moved: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=6e92f3a6a7b1546caf003e2809436f3bf88abd5896a1a1e668a1b390bf09869c (1064,2464) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1
PASS M5r: fps_m5r_22054#166379 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=3063
cycle=7 accepted=60 skipped=295
adb exec-out screencap -p exit=0 shown: (64,192) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1 (1064,2464) matches=[0, 0, 0, 0]/2116 rgba_sha256=d7f3a97b9ef0e372f89c91bf3e5859fb2a7ec333378517d042e4db444d573b81
PASS M5r: fps_m5r_22054#166380 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=3063
cycle=8 accepted=60 skipped=260
adb exec-out screencap -p exit=0 moved: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=6e92f3a6a7b1546caf003e2809436f3bf88abd5896a1a1e668a1b390bf09869c (1064,2464) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1
PASS M5r: fps_m5r_22054#166381 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=3063
cycle=9 accepted=60 skipped=303
adb exec-out screencap -p exit=0 shown: (64,192) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1 (1064,2464) matches=[0, 0, 0, 0]/2116 rgba_sha256=d7f3a97b9ef0e372f89c91bf3e5859fb2a7ec333378517d042e4db444d573b81
PASS M5r: fps_m5r_22054#166382 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=3015
cycle=10 accepted=60 skipped=278
adb exec-out screencap -p exit=0 moved: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=6e92f3a6a7b1546caf003e2809436f3bf88abd5896a1a1e668a1b390bf09869c (1064,2464) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1
PASS M5r: fps_m5r_22054#166383 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=3015
cycle=11 accepted=60 skipped=259
adb exec-out screencap -p exit=0 shown: (64,192) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1 (1064,2464) matches=[0, 0, 0, 0]/2116 rgba_sha256=d7f3a97b9ef0e372f89c91bf3e5859fb2a7ec333378517d042e4db444d573b81
PASS M5r: fps_m5r_22054#166384 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=2995
cycle=12 accepted=60 skipped=296
adb exec-out screencap -p exit=0 moved: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=6e92f3a6a7b1546caf003e2809436f3bf88abd5896a1a1e668a1b390bf09869c (1064,2464) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1
PASS M5r: fps_m5r_22054#166385 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=2984
cycle=13 accepted=60 skipped=295
adb exec-out screencap -p exit=0 shown: (64,192) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1 (1064,2464) matches=[0, 0, 0, 0]/2116 rgba_sha256=d7f3a97b9ef0e372f89c91bf3e5859fb2a7ec333378517d042e4db444d573b81
PASS M5r: fps_m5r_22054#166386 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=2961
cycle=14 accepted=60 skipped=289
adb exec-out screencap -p exit=0 moved: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=6e92f3a6a7b1546caf003e2809436f3bf88abd5896a1a1e668a1b390bf09869c (1064,2464) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1
PASS M5r: fps_m5r_22054#166387 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=2942
cycle=15 accepted=60 skipped=268
adb exec-out screencap -p exit=0 shown: (64,192) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1 (1064,2464) matches=[0, 0, 0, 0]/2116 rgba_sha256=d7f3a97b9ef0e372f89c91bf3e5859fb2a7ec333378517d042e4db444d573b81
PASS M5r: fps_m5r_22054#166388 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=2936
cycle=16 accepted=60 skipped=273
adb exec-out screencap -p exit=0 moved: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=6e92f3a6a7b1546caf003e2809436f3bf88abd5896a1a1e668a1b390bf09869c (1064,2464) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1
PASS M5r: fps_m5r_22054#166389 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=2936
cycle=17 accepted=60 skipped=238
adb exec-out screencap -p exit=0 shown: (64,192) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1 (1064,2464) matches=[0, 0, 0, 0]/2116 rgba_sha256=d7f3a97b9ef0e372f89c91bf3e5859fb2a7ec333378517d042e4db444d573b81
PASS M5r: fps_m5r_22054#166390 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=2912
cycle=18 accepted=60 skipped=226
adb exec-out screencap -p exit=0 moved: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=f7304ebdc80702c8a8371714de62adf014d0dfc5981c1b739ad4097414ffeac2 (1064,2464) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1
PASS M5r: fps_m5r_22054#166391 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=2911
cycle=19 accepted=60 skipped=294
adb exec-out screencap -p exit=0 shown: (64,192) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1 (1064,2464) matches=[0, 0, 0, 0]/2116 rgba_sha256=5abef74dc2dba5ad5324f75c6bb186f7518fa50e23813c0a20de252aa54c3044
PASS M5r: fps_m5r_22054#166392 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=2911
$ adb shell 'readlink /proc/22054/exe'
/data/local/tmp/m5s.c5fbdda9/trial
exit=0
$ adb shell 'cat /proc/22054/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
cycle=20 accepted=60 skipped=247
adb exec-out screencap -p exit=0 moved: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=0f0a577ccf2f02fd2cb7bbb35a113b1c287213c5ae333b39b320f5fce9bfceb7 (1064,2464) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1
PASS M5r: fps_m5r_22054#166393 ownerPid=22054 NO_INPUT_CHANNEL touchableRegion=<empty>
PASS M5r: no trial layer, dispatcher window or channel
pid=22054 fds=13 pss_kib=2912
cycle=1 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=206
drained=1
cycle=2 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=260
drained=2
cycle=3 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=243
drained=3
cycle=4 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=220
drained=4
cycle=5 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=284
drained=5
cycle=6 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=278
drained=6
cycle=7 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=295
drained=7
cycle=8 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=260
drained=8
cycle=9 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=303
drained=9
cycle=10 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=278
drained=10
cycle=11 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=259
drained=11
cycle=12 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=296
drained=12
cycle=13 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=295
drained=13
cycle=14 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=289
drained=14
cycle=15 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=268
drained=15
cycle=16 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=273
drained=16
cycle=17 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=238
drained=17
cycle=18 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=226
drained=18
cycle=19 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=294
drained=19
cycle=20 pid=22054 sdk=36 variant=2 display=1224x2720 presented=60 skipped=247
drained=20
exit=0
PASS M5r: no trial layer, dispatcher window or channel
adb exec-out screencap -p exit=0 removed: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=666bbf171afb76e2d22c6f00916c6a3922801f8a4109c9d0bb5aaf1e29303909 (1064,2464) matches=[0, 0, 0, 0]/2116 rgba_sha256=d7f3a97b9ef0e372f89c91bf3e5859fb2a7ec333378517d042e4db444d573b81
20 × 60 drained, skips=5312, resources={'warm_cycles': [5, 20], 'fd_min': 13, 'fd_max': 13, 'fd_delta': 0, 'pss_min_kib': 2911, 'pss_max_kib': 4661, 'pss_delta_kib': -1749}
$ adb shell 'rm -f /data/local/tmp/m5s.c5fbdda9/watch /data/local/tmp/m5s.c5fbdda9/trial /data/local/tmp/m5s.c5fbdda9/draw.so'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5s.c5fbdda9'
exit=0
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'id -u'
2000
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
PASS M5s SDK 36 variant 2: visible pixels, 20 × 60 stress, no input or ART, drain and removal
exit=0
```

</details>

## M5t isolated rotation (2026-12-26)

[Instructions](../qualification.md#run-individual-checks) ·
[Native child](../../probes/draw_trial.c) · [Runner](../../tests/m5t_rotation.py) ·
[Device guard](../../tests/m5t_guard.sh).
The physical Infinix X6873 (ADB serial `emulator-5554`, SDK 36.0, 4 KiB,
shell UID 2000, enforcing) ran the pinned variant 2 outside the launcher.
PID 30597 submitted one 96 × 96 RGBA buffer. The same layer, ID 167661,
remained visible through both moves. All 8,464 sampled pixels matched at
each stop, and all three full crops had the same RGBA hash.

| Orientation | Logical display | Top left of layer |
|---|---|---|
| 0 (start) | 1224 × 2720 | (1064, 2464) |
| 1 | 2720 × 1224 | (2560, 968) |
| 0 (return) | 1224 × 2720 | (1064, 2464) |

The trial drained and exited 0. No ART mapping or input channel appeared.
SurfaceFlinger and InputDispatcher showed no trial entries after exit and
the last screenshot showed both test positions clear. On a second run the
host received SIGTERM in landscape. Both runs restored the original values
(`lock 0`, `default`, `0`, `0`) without a host retry. This tests the Infinix
control only. SDK 33–35 runtime behavior, touch and a physical loss of the
ADB connection were not tested here.

### Offline rotation, movement and stress regressions

The native fixture covers 11 cases including stale display samples, a
four-second rotation timeout, EOF and a failed drain. Ten protocol cases
use real pipes. Guard fixtures use private stand-ins for commands, including
one failed restore write and an actual SIGHUP to the guard. M5r and M5s
watchdog and trial hashes match the M5s record. The conflicting flags and
wrong SDK below are expected refusals (exit 2) before any device staging.

<details>
<summary>Transcript 7 · 60 lines</summary>

```text
python3 -B tests/m5r_device.py offline --rotation
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS M5r gate: firmware, DSO hash, active factory, library build IDs and stale evidence
PASS M5r observer: exact layer ID, owner, empty region, channel absence and removal
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
PASS M5t guard: lock/free restoration, child failure, restore failure, SIGHUP and restore-only retry
PASS M5t settings: validated snapshot, retry after mismatch and failure on missing restoration
PASS M5t handshake: rotation order, orientation, dimensions, position, abort, drain and late exit
PASS watchdog: success, late failure, SIGKILL, 3 s timeout after EOF and reaping
PASS M5t native: single submit, two moves, stale samples, wrong orientation/size, display/move failures, abort, EOF, failed drain and bounded rotation timeout
PASS m5t offline watchdog=60s sha256: {'watch': '91c0f75b6130eb1fbed2ae13007c2f145a0f30f9d328b45ebba70863591e12b6', 'trial': 'f7cb57fe2dd3e6be92c2fb64a7d6c415f7812cc9ebb48c3160852317bf0c86f3', 'guard.sh': '8523917e9ad5f48808892c659854bb8c232440ac725730fd7973f78f69ca447d'}
exit=0

python3 -B tests/m5r_device.py offline
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS M5r gate: firmware, DSO hash, active factory, library build IDs and stale evidence
PASS M5r observer: exact layer ID, owner, empty region, channel absence and removal
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
PASS watchdog: success, late failure, SIGKILL, 30 s timeout after EOF and reaping
PASS native draw fixture: pixels, move, API rejection, portrait gate, EOF, skip, failed present/move/drain, exactly one checked teardown per layer
PASS M5r handshake: ordered barriers, partial/trailing replies and failure after drain
PASS m5r offline watchdog=30s sha256: {'watch': '407dbc4fa4bafd1b18557b4e5f421ddd98617f5e8f1fa55e9fbdb661bdabdef1', 'trial': 'c7c14def3e8be12406451fb59413491b8a05c9cb848b4e92523271a3a5a10437'}
exit=0

python3 -B tests/m5r_device.py offline --stress
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS M5r gate: firmware, DSO hash, active factory, library build IDs and stale evidence
PASS M5r observer: exact layer ID, owner, empty region, channel absence and removal
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
PASS M5s resources: PID, PSS retry, warmup, incomplete samples and FD/PSS limits
PASS M5s handshake: 20 cycles, identity, counts, drain order, missing/partial/extra replies, abort and late exit
PASS watchdog: success, late failure, SIGKILL, 3 s timeout after EOF and reaping
PASS M5s native: 1200 accepted, 30 retries, 20 checked drains, EOF, failed present, final drain failure and persistent skips bounded
PASS m5s offline watchdog=120s sha256: {'watch': '3084f6116c79a8d29d729d72f6280c0c178ff2891c35c9b0631ba491977e19a0', 'trial': '370b3f9a83a9172791acb4e334d451a377a00acdc03067b966c51f5904a47790'}
exit=0

python3 -B tests/m5r_device.py offline --stress --rotation
usage: m5r_device.py offline [-h] [--stress | --rotation]
m5r_device.py offline: error: argument --rotation: not allowed with argument --stress
exit=2

python3 -B tests/m5r_device.py run --rotation --sdk 35 --serial emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getconf PAGE_SIZE'
usage: m5r_device.py [-h] {offline,run} ...
m5r_device.py: error: need ARM64 SDK 35 and 4/16 KiB pages; got SDK 36, arm64-v8a, page=4096
4096
exit=0
exit=2
```

</details>

### SDK 36.0 round trip

<details>
<summary>Transcript 8 · 190 lines</summary>

```text
python3 -B tests/m5r_device.py run --rotation --sdk 36 --serial emulator-5554
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'id -u'
2000
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
Evidence: cache/m5t-36-1ramfgir
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
PASS M5r: no trial layer, dispatcher window or channel
$ adb shell 'mkdir -m 700 /data/local/tmp/m5t.b7ffb75e'
exit=0
$ adb push target/m5t/watch /data/local/tmp/m5t.b7ffb75e/watch
target/m5t/watch: 1 file pushed, 0 skipped. 35.2 MB/s (6464 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5t.b7ffb75e/watch'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5t.b7ffb75e/watch'
91c0f75b6130eb1fbed2ae13007c2f145a0f30f9d328b45ebba70863591e12b6  /data/local/tmp/m5t.b7ffb75e/watch
exit=0
$ adb push target/m5t/trial /data/local/tmp/m5t.b7ffb75e/trial
target/m5t/trial: 1 file pushed, 0 skipped. 11.0 MB/s (9712 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5t.b7ffb75e/trial'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5t.b7ffb75e/trial'
f7cb57fe2dd3e6be92c2fb64a7d6c415f7812cc9ebb48c3160852317bf0c86f3  /data/local/tmp/m5t.b7ffb75e/trial
exit=0
$ adb push target/m5t/guard.sh /data/local/tmp/m5t.b7ffb75e/guard.sh
target/m5t/guard.sh: 1 file pushed, 0 skipped. 5.3 MB/s (1226 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5t.b7ffb75e/guard.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5t.b7ffb75e/guard.sh'
8523917e9ad5f48808892c659854bb8c232440ac725730fd7973f78f69ca447d  /data/local/tmp/m5t.b7ffb75e/guard.sh
exit=0
$ adb push target/backends/libfps_draw_v4.so /data/local/tmp/m5t.b7ffb75e/draw.so
target/backends/libfps_draw_v4.so: 1 file pushed, 0 skipped. 42.1 MB/s (48992 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5t.b7ffb75e/draw.so'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5t.b7ffb75e/draw.so'
73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0  /data/local/tmp/m5t.b7ffb75e/draw.so
exit=0
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'id -u'
2000
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'timeout -s KILL 2 cmd activity get-current-user'
0
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'cmd settings --user 0 get system accelerometer_rotation'
0
exit=0
$ adb shell 'cmd settings --user 0 get system user_rotation'
0
exit=0
$ adb shell -T 'exec sh /data/local/tmp/m5t.b7ffb75e/guard.sh '"'"'lock 0'"'"' default 0 0'
$ adb shell 'readlink /proc/30597/exe'
/data/local/tmp/m5t.b7ffb75e/trial
exit=0
$ adb shell 'cat /proc/30597/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
adb exec-out screencap -p exit=0 moved: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=9744b49b9878703dc7751ea9430b7dfae34998e67ea068507b77ad6c3ef94c96 (1064,2464) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1
PASS M5r: fps_m5r_30597#167661 ownerPid=30597 NO_INPUT_CHANNEL touchableRegion=<empty>
$ adb shell 'cmd window fixed-to-user-rotation enabled'
exit=0
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'readlink /proc/30597/exe'
/data/local/tmp/m5t.b7ffb75e/trial
exit=0
$ adb shell 'cat /proc/30597/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
adb exec-out screencap -p exit=0 landscape: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=85d69fc12c630762ba7ab564694130f391b262b77521204c69f307cc88edc134 (2560,968) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1
PASS M5r: fps_m5r_30597#167661 ownerPid=30597 NO_INPUT_CHANNEL touchableRegion=<empty>
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb shell 'readlink /proc/30597/exe'
/data/local/tmp/m5t.b7ffb75e/trial
exit=0
$ adb shell 'cat /proc/30597/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
adb exec-out screencap -p exit=0 moved: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=9744b49b9878703dc7751ea9430b7dfae34998e67ea068507b77ad6c3ef94c96 (1064,2464) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1
PASS M5r: fps_m5r_30597#167661 ownerPid=30597 NO_INPUT_CHANNEL touchableRegion=<empty>
shown pid=30597 sdk=36 variant=2 display=1224x2720
rotated orientation=1 display=2720x1224 pos=2560,968
rotated orientation=0 display=1224x2720 pos=1064,2464
drained
exit=0
$ adb shell 'timeout -s KILL 2 cmd activity get-current-user'
0
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'cmd settings --user 0 get system accelerometer_rotation'
0
exit=0
$ adb shell 'cmd settings --user 0 get system user_rotation'
0
exit=0
PASS M5t restored: ('lock 0', 'default', '0', '0')
PASS M5r: no trial layer, dispatcher window or channel
adb exec-out screencap -p exit=0 removed: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=0c78a1d6e47f86d5fbdc6616e684e265bfa8ae18282534475fb2a71f8f6700e2 (1064,2464) matches=[0, 0, 0, 0]/2116 rgba_sha256=5d1362be6dc10ce550e526bbe709ffa8f82b9f9678a3a2a3b45f918acebf43b1
$ adb shell 'rm -f /data/local/tmp/m5t.b7ffb75e/watch /data/local/tmp/m5t.b7ffb75e/trial /data/local/tmp/m5t.b7ffb75e/guard.sh /data/local/tmp/m5t.b7ffb75e/draw.so'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5t.b7ffb75e'
exit=0
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'id -u'
2000
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
PASS M5t SDK 36 variant 2: visible pixels, portrait → landscape → portrait, no input or ART, drain and removal
exit=0
```

</details>

### Host interruption after confirming landscape

The wrapper sends SIGTERM only to itself, inside the host capture callback.
The child receives `abort` while waiting for `portrait`, so the message
`draw: expected portrait` and child exit 1 are expected. The wrapper requires
the interrupt, settings readback and a clear portrait screenshot to exit 0.

<details>
<summary>Transcript 9 · 196 lines</summary>

```text
python3 -B - run --rotation --sdk 36 --serial emulator-5554 <<'PY'
import signal, sys
sys.path.insert(0, 'tests')
import m5r_device as runner
from m5t_rotation import snapshot

capture = runner.capture
interrupted = False
def stop_in_landscape(phase, size):
    global interrupted
    pixels = capture(phase, size)
    if phase == 'landscape':
        interrupted = True
        print('Inject SIGTERM in host after confirmed landscape frame', flush=True)
        signal.raise_signal(signal.SIGTERM)
    return pixels

runner.capture = stop_in_landscape
try:
    runner.main()
except KeyboardInterrupt:
    assert interrupted
    assert snapshot() == ('lock 0', 'default', '0', '0')
    capture('removed', (1224, 2720))
    print('PASS M5t interrupted in landscape: original policy and portrait restored, layer removed')
else:
    raise AssertionError('host interruption did not stop the run')
PY
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'id -u'
2000
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
Evidence: cache/m5t-36-2zvay2ef
$ adb shell 'dumpsys power | grep "^  mWakefulness="'
  mWakefulness=Awake
exit=0
PASS M5r: no trial layer, dispatcher window or channel
$ adb shell 'mkdir -m 700 /data/local/tmp/m5t.5125d60c'
exit=0
$ adb push target/m5t/watch /data/local/tmp/m5t.5125d60c/watch
target/m5t/watch: 1 file pushed, 0 skipped. 18.6 MB/s (6464 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5t.5125d60c/watch'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5t.5125d60c/watch'
91c0f75b6130eb1fbed2ae13007c2f145a0f30f9d328b45ebba70863591e12b6  /data/local/tmp/m5t.5125d60c/watch
exit=0
$ adb push target/m5t/trial /data/local/tmp/m5t.5125d60c/trial
target/m5t/trial: 1 file pushed, 0 skipped. 19.4 MB/s (9712 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5t.5125d60c/trial'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5t.5125d60c/trial'
f7cb57fe2dd3e6be92c2fb64a7d6c415f7812cc9ebb48c3160852317bf0c86f3  /data/local/tmp/m5t.5125d60c/trial
exit=0
$ adb push target/m5t/guard.sh /data/local/tmp/m5t.5125d60c/guard.sh
target/m5t/guard.sh: 1 file pushed, 0 skipped. 3.1 MB/s (1226 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5t.5125d60c/guard.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5t.5125d60c/guard.sh'
8523917e9ad5f48808892c659854bb8c232440ac725730fd7973f78f69ca447d  /data/local/tmp/m5t.5125d60c/guard.sh
exit=0
$ adb push target/backends/libfps_draw_v4.so /data/local/tmp/m5t.5125d60c/draw.so
target/backends/libfps_draw_v4.so: 1 file pushed, 0 skipped. 105.9 MB/s (48992 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5t.5125d60c/draw.so'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5t.5125d60c/draw.so'
73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0  /data/local/tmp/m5t.5125d60c/draw.so
exit=0
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'id -u'
2000
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'timeout -s KILL 2 cmd activity get-current-user'
0
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'cmd settings --user 0 get system accelerometer_rotation'
0
exit=0
$ adb shell 'cmd settings --user 0 get system user_rotation'
0
exit=0
$ adb shell -T 'exec sh /data/local/tmp/m5t.5125d60c/guard.sh '"'"'lock 0'"'"' default 0 0'
$ adb shell 'readlink /proc/31817/exe'
/data/local/tmp/m5t.5125d60c/trial
exit=0
$ adb shell 'cat /proc/31817/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
adb exec-out screencap -p exit=0 moved: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=986ef8f4d7ab64f27e23015a6426871801f565e308174e19f1a3bd4b6224438b (1064,2464) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1
PASS M5r: fps_m5r_31817#167889 ownerPid=31817 NO_INPUT_CHANNEL touchableRegion=<empty>
$ adb shell 'cmd window fixed-to-user-rotation enabled'
exit=0
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'readlink /proc/31817/exe'
/data/local/tmp/m5t.5125d60c/trial
exit=0
$ adb shell 'cat /proc/31817/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
adb exec-out screencap -p exit=0 landscape: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=00b78d40ec46db5692efdf3bd664e94ee506b582a750ed0d7fb7b5f587925e3c (2560,968) matches=[2116, 2116, 2116, 2116]/2116 rgba_sha256=a3a1c7db798213e1fbfc95c065a23961b57f84f3995cc7da45d6629177ef15c1
Inject SIGTERM in host after confirmed landscape frame
shown pid=31817 sdk=36 variant=2 display=1224x2720
rotated orientation=1 display=2720x1224 pos=2560,968
draw: expected portrait
exit=1
$ adb shell 'timeout -s KILL 2 cmd activity get-current-user'
0
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'cmd settings --user 0 get system accelerometer_rotation'
0
exit=0
$ adb shell 'cmd settings --user 0 get system user_rotation'
0
exit=0
PASS M5t restored: ('lock 0', 'default', '0', '0')
PASS M5r: no trial layer, dispatcher window or channel
$ adb shell 'rm -f /data/local/tmp/m5t.5125d60c/watch /data/local/tmp/m5t.5125d60c/trial /data/local/tmp/m5t.5125d60c/guard.sh /data/local/tmp/m5t.5125d60c/draw.so'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5t.5125d60c'
exit=0
$ adb shell 'timeout -s KILL 2 cmd activity get-current-user'
0
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'cmd settings --user 0 get system accelerometer_rotation'
0
exit=0
$ adb shell 'cmd settings --user 0 get system user_rotation'
0
exit=0
adb exec-out screencap -p exit=0 removed: (64,192) matches=[0, 0, 0, 0]/2116 rgba_sha256=11a133271d4352c86bf6f7493db0aab7a4b47d6dcefb264895067c6e4dd837c2 (1064,2464) matches=[0, 0, 0, 0]/2116 rgba_sha256=d7f3a97b9ef0e372f89c91bf3e5859fb2a7ec333378517d042e4db444d573b81
PASS M5t interrupted in landscape: original policy and portrait restored, layer removed
exit=0
```

</details>

## M5u qualification workflow (2026-12-27)

[Instructions](../qualification.md#prepare-a-local-run) ·
[Runner](../../tests/m5u_device.py) · [Evidence checks](../../tests/m5u_reports.py).
Preparation used the SDK 36.0 ARM64 Termux host, the M5i review package
(`72cb0616…`) and the pinned local inputs. The runner groups the native
artifacts by check and rechecks hashes before and after use. Every live
graphics stage calls M5r, including that stage's own export inspection and
active M5q factory trial. Successful child exit alone cannot replace missing
reports. The launcher and touch selection are unchanged.

### Offline workflow and handoff tests

Nine scheduler cases, six helper and evidence cases and seven M5q regression
cases passed. The fixtures simulate devices; the M5q regression uses the
SDK 33 offline artifacts. A second command attempted during SDK 33
preparation was refused by the workflow lock, as expected (exit 2).

```text
python3 -B tests/m5u_workflow.py -v
test_adapter_failure_does_not_hide_fps (__main__.Workflow.test_adapter_failure_does_not_hide_fps) ... ok
test_full_33 (__main__.Workflow.test_full_33) ... ok
test_incomplete_reports_despite_clean_exit (__main__.Workflow.test_incomplete_reports_despite_clean_exit) ... ok
test_inconclusive_callbacks (__main__.Workflow.test_inconclusive_callbacks) ... ok
test_interrupted_trial (__main__.Workflow.test_interrupted_trial) ... ok
test_partial_preparation_rejected (__main__.Workflow.test_partial_preparation_rejected) ... ok
test_rebuild_invalidates_previous_receipt (__main__.Workflow.test_rebuild_invalidates_previous_receipt) ... ok
test_stale_factory (__main__.Workflow.test_stale_factory) ... ok
test_target_changed_after_terminal (__main__.Workflow.test_target_changed_after_terminal) ... ok

----------------------------------------------------------------------
Ran 9 tests in 0.128s

OK
exit=0

python3 -B tests/m5u_helpers.py -v
test_evidence_routing (__main__.Helpers.test_evidence_routing) ... ok
test_pinned_preflight (__main__.Helpers.test_pinned_preflight) ... ok
test_stale_callback_probe_before_adb (__main__.Helpers.test_stale_callback_probe_before_adb) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.014s

OK
exit=0

python3 -B tests/m5u_report_tests.py -v
test_graphics (__main__.Reports.test_graphics) ... ok
test_recovery (__main__.Reports.test_recovery) ... ok
test_terminal (__main__.Reports.test_terminal) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.017s

OK
exit=0

python3 -B tests/m5q_workflow.py -v
test_clean_exit (__main__.Workflow.test_clean_exit) ... ok
test_failure_after_success_reply (__main__.Workflow.test_failure_after_success_reply) ... ok
test_missing_export (__main__.Workflow.test_missing_export) ... ok
test_passive_only (__main__.Workflow.test_passive_only) ... ok
test_target_changed_before_trial (__main__.Workflow.test_target_changed_before_trial) ... ok
test_truncated_reply (__main__.Workflow.test_truncated_reply) ... ok
test_wrong_sdk_before_staging (__main__.Workflow.test_wrong_sdk_before_staging) ... ok

----------------------------------------------------------------------
Ran 7 tests in 1.466s

OK
exit=0

python3 -B tests/m5u_device.py run --sdk 35 --serial emulator-5554 --kind physical
usage: m5u_device.py [-h] {prepare,run} ...
m5u_device.py: error: another M5u workflow is running
exit=2
```

### SDK 33 offline preparation

<details>
<summary>Transcript 10 · 128 lines</summary>

```text
python3 -B tests/m5u_device.py prepare --sdk 33
Evidence: cache/m5u-prepare-33-hkei9_l1
Running: /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5j_device.py prepare --sdk 33
terminal passed
Running: /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5n_device.py offline
callbacks passed
Running: /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5k_checks.py offline --sdk 33
adapter passed
Running: /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5q_device.py offline --sdk 33
factory passed
Running: /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5r_device.py offline
move passed
Running: /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5r_device.py offline --stress
stress passed
Running: /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5r_device.py offline --rotation
rotation passed
M5u prepare SDK 33: passed
exit=0

$ /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5j_device.py prepare --sdk 33
package sha256=72cb061616bc349b51f01940b7ef283abb89b69928371f025f491278154147a8
$ ./scripts/build_compat_probe.sh target/aarch64-linux-android/release/fps-overlay target/m5j/package
== readelf -d target/m5j/package
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 50K Dec 27 03:55 target/m5j/package
exit=0
$ ./scripts/build_compat_probe.sh target/backends/libfps_full_v4.so target/m5j/full
== readelf -d target/m5j/full
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 59K Dec 27 03:55 target/m5j/full
exit=0
$ ./scripts/build_compat_probe.sh target/backends/libfps_draw_v4.so target/m5j/draw
== readelf -d target/m5j/draw
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 47K Dec 27 03:55 target/m5j/draw
exit=0
PASS M5m offline preparation
exit=0

$ /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5n_device.py offline
fps-callbacks: API 33 checked 63 imports ['LIBBINDER_NDK', 'LIBBINDER_NDK31', 'LIBC'], NEEDED=['libbinder_ndk.so', 'libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
probe sha256=340f8e8d2b79f5118393894cdb16b8a9b0b0cce7180b0338501c9f9dd0a8330e
......
----------------------------------------------------------------------
Ran 6 tests in 0.003s

OK
exit=0

$ /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5k_checks.py offline --sdk 33
SDK 36 host: Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
M5p: Android 16 link fixtures verified; no SDK 33 runtime evidence.
libfps_android13_v4.so: 106/110 imports verified; 4 expected absent from link fixtures, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=4df6c605d71c6c19e9a25b87b0378e28b072c092720460786d54c6e3f3c016bd
== readelf -d /data/data/com.termux/files/home/fps-overlay/target/m5p/tmpb_0pq06e/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 50K Dec 27 03:56 /data/data/com.termux/files/home/fps-overlay/target/m5p/tmpb_0pq06e/compat
compat: API 33 checked 44 imports ['LIBC'], NEEDED=['libdl.so', 'libz.so', 'libc.so'], 3 LOAD segments 4/16 KiB OK
M5p artifacts: target/m5p
libgui.so fef25475422c7dc24210d3a914952695 {'_ZN7android21SurfaceComposerClient11Transaction5getIdEv': 'absent', '_ZNK7android21SurfaceComposerClient11Transaction5getIdEv': 'found', '_ZTVN7android21SurfaceComposerClient11TransactionE': 'absent'}
setBuffer SDK 34: absent SDK 35: found
SDK 33 graphics: {'createSurface': 'absent', 'setBuffer': 'absent', 'metadata': 'absent', 'factory': 'found', 'clear': 'found'}
PASS passive libfps_android13_v4.so: 110 imports, 7 libraries, 4 expected absent
PASS SDK 33 removal observer: exact layer ID, strict lists, overflow, timeouts and child cleanup
PASS SDK 36 loader rejected SDK 33 missing export: dlopen failed: cannot locate symbol "_ZTVN7android13LayerMetadataE" referenced by "/data/data/com.termux/files/home/fps-overlay/target/m5p/libfps_android13_v4.so"...
Testing entry with traps for absent exports:
PASS /data/data/com.termux/files/home/fps-overlay/target/m5p/libfps_android13_v4.so: DSO loaded, entry refused activation
PASS M5p offline; SDK 33 runtime untested
exit=0

$ /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5q_device.py offline --sdk 33
Host: Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys 4096 36.0
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
PASS watchdog: success, late failure, SIGKILL, 3 s timeout after EOF and reaping
trial SDK 33: 51 imports, 4/16 KiB OK, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libc++.so', 'libdl.so', 'libc.so'] sha256=74584cbb91ffdd87b566046b7649639e12354689feed56a497e7a62687ec8e26
compat: API 33 checked 44 imports ['LIBC'], NEEDED=['libdl.so', 'libz.so', 'libc.so'], 3 LOAD segments 4/16 KiB OK
watch=a2daa739471c47a7dd2c9ed28009a437c6837b56b97b4eb91784575457acd777 compat=255bc88e71def147ae59c1ad2ecf88c0f3b9461b3705192f4743b21c8c4d634c
PASS passive trial: 51 imports, 6 libraries
libgui.so fef25475422c7dc24210d3a914952695 {'_ZN7android21SurfaceComposerClient11Transaction5getIdEv': 'absent', '_ZNK7android21SurfaceComposerClient11Transaction5getIdEv': 'found', '_ZTVN7android21SurfaceComposerClient11TransactionE': 'absent'}
PASS SDK 33 simulated passive gate: identity, hash, build ID, markers and providers
PASS SDK 33 trial refused SDK 36 before factory; runtime untested
exit=0

$ /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5r_device.py offline
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS M5r gate: firmware, DSO hash, active factory, library build IDs and stale evidence
PASS M5r observer: exact layer ID, owner, empty region, channel absence and removal
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
PASS watchdog: success, late failure, SIGKILL, 30 s timeout after EOF and reaping
PASS native draw fixture: pixels, move, API rejection, portrait gate, EOF, skip, failed present/move/drain, exactly one checked teardown per layer
PASS M5r handshake: ordered barriers, partial/trailing replies and failure after drain
PASS m5r offline watchdog=30s sha256: {'watch': '407dbc4fa4bafd1b18557b4e5f421ddd98617f5e8f1fa55e9fbdb661bdabdef1', 'trial': 'c7c14def3e8be12406451fb59413491b8a05c9cb848b4e92523271a3a5a10437'}
exit=0

$ /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5r_device.py offline --stress
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS M5r gate: firmware, DSO hash, active factory, library build IDs and stale evidence
PASS M5r observer: exact layer ID, owner, empty region, channel absence and removal
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
PASS M5s resources: PID, PSS retry, warmup, incomplete samples and FD/PSS limits
PASS M5s handshake: 20 cycles, identity, counts, drain order, missing/partial/extra replies, abort and late exit
PASS watchdog: success, late failure, SIGKILL, 3 s timeout after EOF and reaping
PASS M5s native: 1200 accepted, 30 retries, 20 checked drains, EOF, failed present, final drain failure and persistent skips bounded
PASS m5s offline watchdog=120s sha256: {'watch': '3084f6116c79a8d29d729d72f6280c0c178ff2891c35c9b0631ba491977e19a0', 'trial': '370b3f9a83a9172791acb4e334d451a377a00acdc03067b966c51f5904a47790'}
exit=0

$ /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5r_device.py offline --rotation
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS M5r gate: firmware, DSO hash, active factory, library build IDs and stale evidence
PASS M5r observer: exact layer ID, owner, empty region, channel absence and removal
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
PASS M5t guard: lock/free restoration, child failure, restore failure, SIGHUP and restore-only retry
PASS M5t settings: validated snapshot, retry after mismatch and failure on missing restoration
PASS M5t handshake: rotation order, orientation, dimensions, position, abort, drain and late exit
PASS watchdog: success, late failure, SIGKILL, 3 s timeout after EOF and reaping
PASS M5t native: single submit, two moves, stale samples, wrong orientation/size, display/move failures, abort, EOF, failed drain and bounded rotation timeout
PASS m5t offline watchdog=60s sha256: {'watch': '91c0f75b6130eb1fbed2ae13007c2f145a0f30f9d328b45ebba70863591e12b6', 'trial': 'f7cb57fe2dd3e6be92c2fb64a7d6c415f7812cc9ebb48c3160852317bf0c86f3', 'guard.sh': '8523917e9ad5f48808892c659854bb8c232440ac725730fd7973f78f69ca447d'}
exit=0
```

</details>

### SDK 34 offline preparation

<details>
<summary>Transcript 11 · 115 lines</summary>

```text
python3 -B tests/m5u_device.py prepare --sdk 34
Evidence: cache/m5u-prepare-34-e8900hyh
Running: /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5j_device.py prepare --sdk 34
terminal passed
Running: /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5k_checks.py offline --sdk 34
adapter passed
Running: /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5q_device.py offline --sdk 34
factory passed
Running: /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5r_device.py offline
move passed
Running: /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5r_device.py offline --stress
stress passed
Running: /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5r_device.py offline --rotation
rotation passed
M5u prepare SDK 34: passed
exit=0

$ /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5j_device.py prepare --sdk 34
package sha256=72cb061616bc349b51f01940b7ef283abb89b69928371f025f491278154147a8
$ ./scripts/build_compat_probe.sh target/aarch64-linux-android/release/fps-overlay target/m5j/package
== readelf -d target/m5j/package
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 50K Dec 27 03:57 target/m5j/package
exit=0
$ ./scripts/build_compat_probe.sh target/backends/libfps_full_v4.so target/m5j/full
== readelf -d target/m5j/full
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 59K Dec 27 03:57 target/m5j/full
exit=0
$ ./scripts/build_compat_probe.sh target/backends/libfps_draw_v4.so target/m5j/draw
== readelf -d target/m5j/draw
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 47K Dec 27 03:57 target/m5j/draw
exit=0
PASS M5l offline preparation
exit=0

$ /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5k_checks.py offline --sdk 34
SDK 36 host: Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
M5l: Android 16 link fixtures verified; no SDK 34 runtime evidence.
libfps_android14_v4.so: 90/91 imports verified; 1 expected absent from link fixtures, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=d06fa3d62a3784d85790ef77ba38c00546781df07aad07a4c4f8305bc683f2b1
== readelf -d /data/data/com.termux/files/home/fps-overlay/target/m5l/tmp2paez1ig/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 49K Dec 27 03:57 /data/data/com.termux/files/home/fps-overlay/target/m5l/tmp2paez1ig/compat
compat: API 33 checked 44 imports ['LIBC'], NEEDED=['libdl.so', 'libz.so', 'libc.so'], 3 LOAD segments 4/16 KiB OK
M5l artifacts: target/m5l
libgui.so fef25475422c7dc24210d3a914952695 {'_ZN7android21SurfaceComposerClient11Transaction5getIdEv': 'absent', '_ZNK7android21SurfaceComposerClient11Transaction5getIdEv': 'found', '_ZTVN7android21SurfaceComposerClient11TransactionE': 'absent'}
setBuffer SDK 34: absent SDK 35: found
PASS passive libfps_android14_v4.so: 91 imports, 8 libraries, 1 expected absent
PASS Android 14 fixture: 120-byte parcel, fresh ID, ownership and rejection paths
PASS SDK 36 loader rejected SDK 34 missing export: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient11Transaction9setBufferERKNS_2spINS_14SurfaceControlEEERKNS2_INS_13GraphicBufferEEERKNSt3__18optionalINS2_INS_5FenceEEEEERKNSC_ImEEjNSB_8functionIFvRKNS_17ReleaseCallbackIdERKSE_NSC_IjEEEEE" referenced by "/data/data/com.termux/files/home/fps-overlay/target/m5l/libfps_android14_v4.so"...
Testing entry with traps for absent exports:
PASS /data/data/com.termux/files/home/fps-overlay/target/m5l/libfps_android14_v4.so: DSO loaded, entry refused activation
PASS M5l offline; SDK 34 runtime untested
exit=0

$ /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5q_device.py offline --sdk 34
Host: Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys 4096 36.0
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
PASS watchdog: success, late failure, SIGKILL, 3 s timeout after EOF and reaping
trial SDK 34: 55 imports, 4/16 KiB OK, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'] sha256=26ff2d8ef3f5bd668c70cb09610804cac291f6e87ed41c45d590dcd3f355f5bd
compat: API 33 checked 44 imports ['LIBC'], NEEDED=['libdl.so', 'libz.so', 'libc.so'], 3 LOAD segments 4/16 KiB OK
watch=a2daa739471c47a7dd2c9ed28009a437c6837b56b97b4eb91784575457acd777 compat=a88b1055703739a51108f1bb716e69420488ca56b7eee9e14d6020a6091130ea
PASS passive trial: 55 imports, 7 libraries
libgui.so fef25475422c7dc24210d3a914952695 {'_ZN7android21SurfaceComposerClient11Transaction5getIdEv': 'absent', '_ZNK7android21SurfaceComposerClient11Transaction5getIdEv': 'found', '_ZTVN7android21SurfaceComposerClient11TransactionE': 'absent'}
PASS SDK 34 simulated passive gate: identity, hash, build ID, markers and providers
PASS SDK 34 trial refused SDK 36 before factory; runtime untested
exit=0

$ /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5r_device.py offline
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS M5r gate: firmware, DSO hash, active factory, library build IDs and stale evidence
PASS M5r observer: exact layer ID, owner, empty region, channel absence and removal
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
PASS watchdog: success, late failure, SIGKILL, 30 s timeout after EOF and reaping
PASS native draw fixture: pixels, move, API rejection, portrait gate, EOF, skip, failed present/move/drain, exactly one checked teardown per layer
PASS M5r handshake: ordered barriers, partial/trailing replies and failure after drain
PASS m5r offline watchdog=30s sha256: {'watch': '407dbc4fa4bafd1b18557b4e5f421ddd98617f5e8f1fa55e9fbdb661bdabdef1', 'trial': 'c7c14def3e8be12406451fb59413491b8a05c9cb848b4e92523271a3a5a10437'}
exit=0

$ /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5r_device.py offline --stress
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS M5r gate: firmware, DSO hash, active factory, library build IDs and stale evidence
PASS M5r observer: exact layer ID, owner, empty region, channel absence and removal
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
PASS M5s resources: PID, PSS retry, warmup, incomplete samples and FD/PSS limits
PASS M5s handshake: 20 cycles, identity, counts, drain order, missing/partial/extra replies, abort and late exit
PASS watchdog: success, late failure, SIGKILL, 3 s timeout after EOF and reaping
PASS M5s native: 1200 accepted, 30 retries, 20 checked drains, EOF, failed present, final drain failure and persistent skips bounded
PASS m5s offline watchdog=120s sha256: {'watch': '3084f6116c79a8d29d729d72f6280c0c178ff2891c35c9b0631ba491977e19a0', 'trial': '370b3f9a83a9172791acb4e334d451a377a00acdc03067b966c51f5904a47790'}
exit=0

$ /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5r_device.py offline --rotation
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS M5r gate: firmware, DSO hash, active factory, library build IDs and stale evidence
PASS M5r observer: exact layer ID, owner, empty region, channel absence and removal
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
PASS M5t guard: lock/free restoration, child failure, restore failure, SIGHUP and restore-only retry
PASS M5t settings: validated snapshot, retry after mismatch and failure on missing restoration
PASS M5t handshake: rotation order, orientation, dimensions, position, abort, drain and late exit
PASS watchdog: success, late failure, SIGKILL, 3 s timeout after EOF and reaping
PASS M5t native: single submit, two moves, stale samples, wrong orientation/size, display/move failures, abort, EOF, failed drain and bounded rotation timeout
PASS m5t offline watchdog=60s sha256: {'watch': '91c0f75b6130eb1fbed2ae13007c2f145a0f30f9d328b45ebba70863591e12b6', 'trial': 'f7cb57fe2dd3e6be92c2fb64a7d6c415f7812cc9ebb48c3160852317bf0c86f3', 'guard.sh': '8523917e9ad5f48808892c659854bb8c232440ac725730fd7973f78f69ca447d'}
exit=0
```

</details>

### SDK 35 offline preparation

<details>
<summary>Transcript 12 · 113 lines</summary>

```text
python3 -B tests/m5u_device.py prepare --sdk 35
Evidence: cache/m5u-prepare-35-teo8wg8_
Running: /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5j_device.py prepare --sdk 35
terminal passed
Running: /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5k_checks.py offline --sdk 35
adapter passed
Running: /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5q_device.py offline --sdk 35
factory passed
Running: /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5r_device.py offline
move passed
Running: /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5r_device.py offline --stress
stress passed
Running: /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5r_device.py offline --rotation
rotation passed
M5u prepare SDK 35: passed
exit=0

$ /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5j_device.py prepare --sdk 35
package sha256=72cb061616bc349b51f01940b7ef283abb89b69928371f025f491278154147a8
$ ./scripts/build_compat_probe.sh target/aarch64-linux-android/release/fps-overlay target/m5j/package
== readelf -d target/m5j/package
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 50K Dec 27 03:59 target/m5j/package
exit=0
$ ./scripts/build_compat_probe.sh target/backends/libfps_full_v4.so target/m5j/full
== readelf -d target/m5j/full
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 59K Dec 27 03:59 target/m5j/full
exit=0
$ ./scripts/build_compat_probe.sh target/backends/libfps_draw_v4.so target/m5j/draw
== readelf -d target/m5j/draw
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 47K Dec 27 03:59 target/m5j/draw
exit=0
PASS M5j offline preparation
exit=0

$ /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5k_checks.py offline --sdk 35
SDK 36 host: Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
M5k: Android 16 link fixtures verified; no SDK 35 runtime evidence.
libfps_android15_v4.so: 91/91 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=0fa53a8eeedab8eac9cc64a0927d11047bd7792b4ba2e8fe7bddc16701878817
== readelf -d /data/data/com.termux/files/home/fps-overlay/target/m5k/tmpyinvu4eo/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 49K Dec 27 03:59 /data/data/com.termux/files/home/fps-overlay/target/m5k/tmpyinvu4eo/compat
compat: API 33 checked 44 imports ['LIBC'], NEEDED=['libdl.so', 'libz.so', 'libc.so'], 3 LOAD segments 4/16 KiB OK
M5k artifacts: target/m5k
libgui.so fef25475422c7dc24210d3a914952695 {'_ZN7android21SurfaceComposerClient11Transaction5getIdEv': 'absent', '_ZNK7android21SurfaceComposerClient11Transaction5getIdEv': 'found', '_ZTVN7android21SurfaceComposerClient11TransactionE': 'absent'}
setBuffer SDK 34: absent SDK 35: found
PASS passive libfps_android15_v4.so: 91 imports, 8 libraries
PASS Android 15 fixture: 136-byte parcel, fresh ID, ownership and rejection paths
PASS /data/data/com.termux/files/home/fps-overlay/target/m5k/libfps_android15_v4.so: DSO loaded, entry refused activation
PASS M5k offline; SDK 35 runtime untested
exit=0

$ /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5q_device.py offline --sdk 35
Host: Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys 4096 36.0
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
PASS watchdog: success, late failure, SIGKILL, 3 s timeout after EOF and reaping
trial SDK 35: 55 imports, 4/16 KiB OK, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'] sha256=76b928fe1f458d83b68a8e6552e7f6ee48851555fdef2da173467778acf6872f
compat: API 33 checked 44 imports ['LIBC'], NEEDED=['libdl.so', 'libz.so', 'libc.so'], 3 LOAD segments 4/16 KiB OK
watch=a2daa739471c47a7dd2c9ed28009a437c6837b56b97b4eb91784575457acd777 compat=e47bdf13472650dc9ba8d734c69f3a4d0d8c640185d2984026bc44c677e14bc2
PASS passive trial: 55 imports, 7 libraries
libgui.so fef25475422c7dc24210d3a914952695 {'_ZN7android21SurfaceComposerClient11Transaction5getIdEv': 'absent', '_ZNK7android21SurfaceComposerClient11Transaction5getIdEv': 'found', '_ZTVN7android21SurfaceComposerClient11TransactionE': 'absent'}
PASS SDK 35 simulated passive gate: identity, hash, build ID, markers and providers
PASS SDK 35 trial refused SDK 36 before factory; runtime untested
exit=0

$ /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5r_device.py offline
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS M5r gate: firmware, DSO hash, active factory, library build IDs and stale evidence
PASS M5r observer: exact layer ID, owner, empty region, channel absence and removal
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
PASS watchdog: success, late failure, SIGKILL, 30 s timeout after EOF and reaping
PASS native draw fixture: pixels, move, API rejection, portrait gate, EOF, skip, failed present/move/drain, exactly one checked teardown per layer
PASS M5r handshake: ordered barriers, partial/trailing replies and failure after drain
PASS m5r offline watchdog=30s sha256: {'watch': '407dbc4fa4bafd1b18557b4e5f421ddd98617f5e8f1fa55e9fbdb661bdabdef1', 'trial': 'c7c14def3e8be12406451fb59413491b8a05c9cb848b4e92523271a3a5a10437'}
exit=0

$ /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5r_device.py offline --stress
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS M5r gate: firmware, DSO hash, active factory, library build IDs and stale evidence
PASS M5r observer: exact layer ID, owner, empty region, channel absence and removal
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
PASS M5s resources: PID, PSS retry, warmup, incomplete samples and FD/PSS limits
PASS M5s handshake: 20 cycles, identity, counts, drain order, missing/partial/extra replies, abort and late exit
PASS watchdog: success, late failure, SIGKILL, 3 s timeout after EOF and reaping
PASS M5s native: 1200 accepted, 30 retries, 20 checked drains, EOF, failed present, final drain failure and persistent skips bounded
PASS m5s offline watchdog=120s sha256: {'watch': '3084f6116c79a8d29d729d72f6280c0c178ff2891c35c9b0631ba491977e19a0', 'trial': '370b3f9a83a9172791acb4e334d451a377a00acdc03067b966c51f5904a47790'}
exit=0

$ /data/data/com.termux/files/usr/bin/python3 -B -u tests/m5r_device.py offline --rotation
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS M5r gate: firmware, DSO hash, active factory, library build IDs and stale evidence
PASS M5r observer: exact layer ID, owner, empty region, channel absence and removal
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
PASS M5t guard: lock/free restoration, child failure, restore failure, SIGHUP and restore-only retry
PASS M5t settings: validated snapshot, retry after mismatch and failure on missing restoration
PASS M5t handshake: rotation order, orientation, dimensions, position, abort, drain and late exit
PASS watchdog: success, late failure, SIGKILL, 3 s timeout after EOF and reaping
PASS M5t native: single submit, two moves, stale samples, wrong orientation/size, display/move failures, abort, EOF, failed drain and bounded rotation timeout
PASS m5t offline watchdog=60s sha256: {'watch': '91c0f75b6130eb1fbed2ae13007c2f145a0f30f9d328b45ebba70863591e12b6', 'trial': 'f7cb57fe2dd3e6be92c2fb64a7d6c415f7812cc9ebb48c3160852317bf0c86f3', 'guard.sh': '8523917e9ad5f48808892c659854bb8c232440ac725730fd7973f78f69ca447d'}
exit=0
```

</details>

### Cross-check after all three builds and wrong-SDK refusal

All 19 stage logs and the prepared artifacts matched after the final
build, including outputs shared by the three SDKs. The connected physical
Infinix X6873 is an SDK 36.0 device despite its ADB serial. Requesting SDK
35 refused it before staging (expected exit 1). No ARM64 SDK 33–35 target
was connected. Terminal FPS, callback removal, transaction lifetime and
drawing on those systems remain unverified.

<details>
<summary>Transcript 13 · 73 lines</summary>

```text
python3 -B - <<'PY'
import json, sys
from pathlib import Path
sys.path.insert(0, 'tests')
from m5u_device import PREPARED, paths, required, trials
for sdk in ['33', '34', '35']:
    record = json.loads((PREPARED / (sdk + '.json')).read_text())
    out = Path(record['evidence'])
    assert record == json.loads((out / 'result.json').read_text())
    assert record['status'] == 'passed'
    hashes = {}
    for name in trials(sdk):
        hashes.update(required(name, paths(sdk), record))
    for name, result in record['stages'].items():
        log = out / name / 'command.log'
        assert Path(result['log']) == log and log.read_text().endswith('exit=0\n')
    print('SDK', sdk, 'verified', len(hashes), 'files;', len(record['stages']), 'build logs;', out)
PY
SDK 33 verified 27 files; 7 build logs; cache/m5u-prepare-33-hkei9_l1
SDK 34 verified 26 files; 6 build logs; cache/m5u-prepare-34-e8900hyh
SDK 35 verified 26 files; 6 build logs; cache/m5u-prepare-35-teo8wg8_
exit=0

python3 -B tests/m5u_device.py run --sdk 35 --serial emulator-5554 --kind physical
Evidence: cache/m5u-run-35-p8gizryz
M5u: need ARM64 SDK 35 and 4/16 KiB pages; got SDK 36, arm64-v8a, page=4096
M5u run SDK 35: failed
exit=1

cat cache/m5u-run-35-p8gizryz/identity.log
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
exit=0

cat cache/m5u-run-35-p8gizryz/result.json
{
  "action": "run",
  "sdk": "35",
  "serial": "emulator-5554",
  "kind": "physical",
  "status": "failed",
  "stages": {
    "terminal": {
      "status": "blocked",
      "reason": "workflow stopped"
    },
    "move": {
      "status": "blocked",
      "reason": "workflow stopped"
    },
    "stress": {
      "status": "blocked",
      "reason": "workflow stopped"
    },
    "rotation": {
      "status": "blocked",
      "reason": "workflow stopped"
    }
  },
  "evidence": "cache/m5u-run-35-p8gizryz",
  "error": "need ARM64 SDK 35 and 4/16 KiB pages; got SDK 36, arm64-v8a, page=4096"
}
exit=0
```

</details>

## M5v portable qualification kit (2026-12-27)

Host: ARM64 Termux on the Infinix, Python 3.14.8. The host checks use
Pillow, ADB client version and LLVM readelf. No desktop or matching SDK
33–35 target was available. A clean extracted kit on this host checks
independence from a build tree; it does not qualify desktop platforms,
emulators or other firmware. Commands below include combined stdout/stderr.

### Standalone host audits without the NDK

```text
FPS_NDK_TOOLCHAIN=/missing python3 -B -c 'import sys; sys.path.insert(0,"tests"); from m5v_host import check_host; [check_host(sdk) for sdk in ("33", "34", "35")]'
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
package sha256=72cb061616bc349b51f01940b7ef283abb89b69928371f025f491278154147a8
trial SDK 33: 51 imports, 4/16 KiB OK, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libc++.so', 'libdl.so', 'libc.so'] sha256=74584cbb91ffdd87b566046b7649639e12354689feed56a497e7a62687ec8e26
Android Debug Bridge version 1.0.41 llvm-readelf: /data/data/com.termux/files/usr/bin/llvm-readelf
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
package sha256=72cb061616bc349b51f01940b7ef283abb89b69928371f025f491278154147a8
trial SDK 34: 55 imports, 4/16 KiB OK, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'] sha256=26ff2d8ef3f5bd668c70cb09610804cac291f6e87ed41c45d590dcd3f355f5bd
Android Debug Bridge version 1.0.41 llvm-readelf: /data/data/com.termux/files/usr/bin/llvm-readelf
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
package sha256=72cb061616bc349b51f01940b7ef283abb89b69928371f025f491278154147a8
trial SDK 35: 55 imports, 4/16 KiB OK, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'] sha256=76b928fe1f458d83b68a8e6552e7f6ee48851555fdef2da173467778acf6872f
Android Debug Bridge version 1.0.41 llvm-readelf: /data/data/com.termux/files/usr/bin/llvm-readelf
exit=0
```

### Package and verify the M5u inputs

The four libraries in each ZIP are project outputs. The prepared manifests
include hashes of link fixtures only. The kit omits original commands, logs
and evidence paths; the unmodified M5i review ELFs still contain some
compiler source paths. Repeated exports of identical inputs on this host
produced byte-identical ZIPs (see the reproducibility test below).

```text
python3 -B scripts/m5v_package.py --sdk 35
M5v SDK 35: /data/data/com.termux/files/home/fps-overlay/target/m5v/fps-qualification-sdk35.zip (54 files + manifest)
e9c8ade28c04c2f58b0a00a88fa020d1f06033c3c4bde4d6e0911adf415d99c2  fps-qualification-sdk35.zip
exit=0

python3 -B scripts/m5v_package.py --sdk 34
M5v SDK 34: /data/data/com.termux/files/home/fps-overlay/target/m5v/fps-qualification-sdk34.zip (54 files + manifest)
6619f2a80767ccacf8cb741e3b8e64cd6ca85532139c9d193ea71dde2eaf47af  fps-qualification-sdk34.zip
exit=0

python3 -B scripts/m5v_package.py --sdk 33
M5v SDK 33: /data/data/com.termux/files/home/fps-overlay/target/m5v/fps-qualification-sdk33.zip (57 files + manifest)
2d999741f405e2d7e655e3fbf51a3bffcf433030c39eef38706411753a694887  fps-qualification-sdk33.zip
exit=0

python3 -B - <<'PY'
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
for sdk in (33, 34, 35):
    path = Path(f'target/m5v/fps-qualification-sdk{sdk}.zip')
    digest = sha256(path.read_bytes()).hexdigest()
    assert path.with_suffix('.zip.sha256').read_text() == f'{digest}  {path.name}\n'
    with ZipFile(path) as kit:
        assert kit.testzip() is None
        assert not any(f.startswith(('build/', 'cache/', 'vendor/', 'third_party/')) for f in kit.namelist())
        print(path.name, path.stat().st_size, 'bytes; checksum and CRC OK; libraries:')
        print(*[f for f in kit.namelist() if f.endswith('.so')])
PY
fps-qualification-sdk33.zip 1240800 bytes; checksum and CRC OK; libraries:
target/backends/libfps_draw_v4.so target/backends/libfps_full_v4.so target/backends/libfps_qpr2_v4.so target/m5p/libfps_android13_v4.so
fps-qualification-sdk34.zip 1220823 bytes; checksum and CRC OK; libraries:
target/backends/libfps_draw_v4.so target/backends/libfps_full_v4.so target/backends/libfps_qpr2_v4.so target/m5l/libfps_android14_v4.so
fps-qualification-sdk35.zip 1220893 bytes; checksum and CRC OK; libraries:
target/backends/libfps_draw_v4.so target/backends/libfps_full_v4.so target/backends/libfps_qpr2_v4.so target/m5k/libfps_android15_v4.so
exit=0
```

### Workflow regression and extraction tests

The kit suite uses a temporary path containing spaces and a fake ADB
target. Only `adb version` uses the real client. The simulated SDK 33
device refuses staging, exercising the terminal, callback and movement
children and blocking stress and rotation. None of the simulated results
are device passes. The integration tests require Python 3.11+ for
`unittest.enterContext` and all three M5u preparations.

<details>
<summary>Transcript 14 · 70 lines</summary>

```text
python3 -B tests/m5q_workflow.py -v
test_clean_exit (__main__.Workflow.test_clean_exit) ... ok
test_failure_after_success_reply (__main__.Workflow.test_failure_after_success_reply) ... ok
test_missing_export (__main__.Workflow.test_missing_export) ... ok
test_passive_only (__main__.Workflow.test_passive_only) ... ok
test_target_changed_before_trial (__main__.Workflow.test_target_changed_before_trial) ... ok
test_truncated_reply (__main__.Workflow.test_truncated_reply) ... ok
test_wrong_sdk_before_staging (__main__.Workflow.test_wrong_sdk_before_staging) ... ok

----------------------------------------------------------------------
Ran 7 tests in 1.405s

OK
exit=0

python3 -B tests/m5u_workflow.py -v
test_adapter_failure_does_not_hide_fps (__main__.Workflow.test_adapter_failure_does_not_hide_fps) ... ok
test_full_33 (__main__.Workflow.test_full_33) ... ok
test_incomplete_reports_despite_clean_exit (__main__.Workflow.test_incomplete_reports_despite_clean_exit) ... ok
test_inconclusive_callbacks (__main__.Workflow.test_inconclusive_callbacks) ... ok
test_interrupted_trial (__main__.Workflow.test_interrupted_trial) ... ok
test_partial_preparation_rejected (__main__.Workflow.test_partial_preparation_rejected) ... ok
test_rebuild_invalidates_previous_receipt (__main__.Workflow.test_rebuild_invalidates_previous_receipt) ... ok
test_stale_factory (__main__.Workflow.test_stale_factory) ... ok
test_target_changed_after_terminal (__main__.Workflow.test_target_changed_after_terminal) ... ok

----------------------------------------------------------------------
Ran 9 tests in 0.322s

OK
exit=0

python3 -B tests/m5u_helpers.py -v
test_evidence_routing (__main__.Helpers.test_evidence_routing) ... ok
test_pinned_preflight (__main__.Helpers.test_pinned_preflight) ... ok
test_stale_callback_probe_before_adb (__main__.Helpers.test_stale_callback_probe_before_adb) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.111s

OK
exit=0

python3 -B tests/m5u_report_tests.py -v
test_graphics (__main__.Reports.test_graphics) ... ok
test_recovery (__main__.Reports.test_recovery) ... ok
test_terminal (__main__.Reports.test_terminal) ... ok

----------------------------------------------------------------------
Ran 3 tests in 0.085s

OK
exit=0

python3 -B tests/m5v_workflow.py -v
test_children_reach_staging_and_record_failure (__main__.PortableKit.test_children_reach_staging_and_record_failure) ... ok
test_invalid_cli (__main__.PortableKit.test_invalid_cli) ... ok
test_inventory_and_host_preflight (__main__.PortableKit.test_inventory_and_host_preflight) ... ok
test_manifest_cannot_change_target_or_drop_files (__main__.PortableKit.test_manifest_cannot_change_target_or_drop_files) ... ok
test_missing_host_tools_block_run (__main__.PortableKit.test_missing_host_tools_block_run) ... ok
test_missing_stale_or_substituted_inputs (__main__.PortableKit.test_missing_stale_or_substituted_inputs) ... ok
test_packager_requires_current_preparation (__main__.PortableKit.test_packager_requires_current_preparation) ... ok
test_reproducible_and_checksum (__main__.PortableKit.test_reproducible_and_checksum) ... ok
test_wrong_target_rejected_before_staging (__main__.PortableKit.test_wrong_target_rejected_before_staging) ... ok

----------------------------------------------------------------------
Ran 9 tests in 117.714s

OK
exit=0
```

</details>

### Extracted checks and real wrong-SDK refusal

Only `adb` and `llvm-readelf` are on the child PATH. The SDK 35 run on the
physical SDK 36.0 Infinix returned 1 before staging. All four stages were
blocked. Exit 0 at the end is the outer check confirming that refusal.

<details>
<summary>Transcript 15 · 104 lines</summary>

```text
adb devices -l
List of devices attached
emulator-5554          device product:X6873-OP model:Infinix_X6873 device:Infinix-X6873 transport_id:1
exit=0

python3 -B - <<'PY'
from pathlib import Path
import os, shutil, subprocess, sys, tempfile, zipfile
root = Path.cwd()
with tempfile.TemporaryDirectory(prefix='M5v extracted ') as tmp:
    host = Path(tmp).resolve()
    assert root not in host.parents
    tools = host / 'tools'
    tools.mkdir()
    for name in ('adb', 'llvm-readelf'):
        (tools / name).symlink_to(shutil.which(name))
    env = dict(os.environ, PATH=str(tools), FPS_NDK_TOOLCHAIN=str(host / 'missing'))
    for key in ('PYTHONPATH', 'FPS_LLVM_READELF'):
        env.pop(key, None)
    for sdk in (33, 34, 35):
        kit = host / f'SDK {sdk}'
        with zipfile.ZipFile(root / f'target/m5v/fps-qualification-sdk{sdk}.zip') as archive:
            archive.extractall(kit)
        run = [sys.executable, '-B', kit / 'run.py']
        subprocess.run([*run, 'check'], cwd=host, env=env, check=True)
    rc = subprocess.run([*run, 'run', '--serial', 'emulator-5554', '--kind', 'physical'], cwd=host, env=env).returncode
    print('SDK 35 kit against Infinix exit=' + str(rc), flush=True)
    evidence, = (kit / 'cache').glob('m5u-run-35-*')
    saved = root / 'cache' / 'm5v' / evidence.name
    shutil.copytree(evidence, saved)
    print('Saved:', saved.relative_to(root))
    print((evidence / 'identity.log').read_text(), end='')
    print((evidence / 'result.json').read_text(), end='')
    assert rc == 1 and 'got SDK 36' in (evidence / 'result.json').read_text()
PY
M5v SDK 33: verified 57 files
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
package sha256=72cb061616bc349b51f01940b7ef283abb89b69928371f025f491278154147a8
trial SDK 33: 51 imports, 4/16 KiB OK, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libc++.so', 'libdl.so', 'libc.so'] sha256=74584cbb91ffdd87b566046b7649639e12354689feed56a497e7a62687ec8e26
Android Debug Bridge version 1.0.41 llvm-readelf: /data/data/com.termux/files/usr/tmp/M5v extracted 8auz0jg2/tools/llvm-readelf
M5v SDK 33: host checks passed
M5v SDK 34: verified 54 files
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
package sha256=72cb061616bc349b51f01940b7ef283abb89b69928371f025f491278154147a8
trial SDK 34: 55 imports, 4/16 KiB OK, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'] sha256=26ff2d8ef3f5bd668c70cb09610804cac291f6e87ed41c45d590dcd3f355f5bd
Android Debug Bridge version 1.0.41 llvm-readelf: /data/data/com.termux/files/usr/tmp/M5v extracted 8auz0jg2/tools/llvm-readelf
M5v SDK 34: host checks passed
M5v SDK 35: verified 54 files
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
package sha256=72cb061616bc349b51f01940b7ef283abb89b69928371f025f491278154147a8
trial SDK 35: 55 imports, 4/16 KiB OK, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'] sha256=76b928fe1f458d83b68a8e6552e7f6ee48851555fdef2da173467778acf6872f
Android Debug Bridge version 1.0.41 llvm-readelf: /data/data/com.termux/files/usr/tmp/M5v extracted 8auz0jg2/tools/llvm-readelf
M5v SDK 35: host checks passed
M5v SDK 35: verified 54 files
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
package sha256=72cb061616bc349b51f01940b7ef283abb89b69928371f025f491278154147a8
trial SDK 35: 55 imports, 4/16 KiB OK, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'] sha256=76b928fe1f458d83b68a8e6552e7f6ee48851555fdef2da173467778acf6872f
Android Debug Bridge version 1.0.41 llvm-readelf: /data/data/com.termux/files/usr/tmp/M5v extracted 8auz0jg2/tools/llvm-readelf
M5v SDK 35: host checks passed
Evidence: cache/m5u-run-35-bu_kc_ao
M5u: need ARM64 SDK 35 and 4/16 KiB pages; got SDK 36, arm64-v8a, page=4096
M5u run SDK 35: failed
SDK 35 kit against Infinix exit=1
Saved: cache/m5v/m5u-run-35-bu_kc_ao
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.version.sdk'
36
exit=0
$ adb shell 'getprop ro.product.cpu.abi'
arm64-v8a
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
{
  "action": "run",
  "sdk": "35",
  "serial": "emulator-5554",
  "kind": "physical",
  "status": "failed",
  "stages": {
    "terminal": {
      "status": "blocked",
      "reason": "workflow stopped"
    },
    "move": {
      "status": "blocked",
      "reason": "workflow stopped"
    },
    "stress": {
      "status": "blocked",
      "reason": "workflow stopped"
    },
    "rotation": {
      "status": "blocked",
      "reason": "workflow stopped"
    }
  },
  "evidence": "cache/m5u-run-35-bu_kc_ao",
  "error": "need ARM64 SDK 35 and 4/16 KiB pages; got SDK 36, arm64-v8a, page=4096"
}
exit=0
```

</details>

## M5w returned evidence (2026-12-27)

[Review command and exit codes](../qualification.md#send-a-kit-and-review-its-results). The replay near the end of this section used line numbers from `docs/testing.md` before the logs were split into separate files.
The M5w end-to-end tests use synthetic returns for SDKs 33–35, a renamed
folder and a separately retained receipt. The CLI runs outside the checkout
with site packages disabled and no tools on PATH. M5v also runs an extracted
SDK 33 kit against a simulated staging refusal, moves its actual output, and
reviews that copy without further ADB calls. No matching Android 13–15 target
was available. Passing fixtures are not live qualification.

<details>
<summary>Transcript 16 · 70 lines</summary>

```text
python3 -B -m unittest discover -s tests -p 'm5u_*.py' -v
test_evidence_routing (m5u_helpers.Helpers.test_evidence_routing) ... ok
test_pinned_preflight (m5u_helpers.Helpers.test_pinned_preflight) ... ok
test_stale_callback_probe_before_adb (m5u_helpers.Helpers.test_stale_callback_probe_before_adb) ... ok
test_graphics (m5u_report_tests.Reports.test_graphics) ... ok
test_recovery (m5u_report_tests.Reports.test_recovery) ... ok
test_terminal (m5u_report_tests.Reports.test_terminal) ... ok
test_adapter_failure_does_not_hide_fps (m5u_workflow.Workflow.test_adapter_failure_does_not_hide_fps) ... ok
test_full_33 (m5u_workflow.Workflow.test_full_33) ... ok
test_incomplete_reports_despite_clean_exit (m5u_workflow.Workflow.test_incomplete_reports_despite_clean_exit) ... ok
test_inconclusive_callbacks (m5u_workflow.Workflow.test_inconclusive_callbacks) ... ok
test_interrupted_trial (m5u_workflow.Workflow.test_interrupted_trial) ... ok
test_partial_preparation_rejected (m5u_workflow.Workflow.test_partial_preparation_rejected) ... ok
test_rebuild_invalidates_previous_receipt (m5u_workflow.Workflow.test_rebuild_invalidates_previous_receipt) ... ok
test_stale_factory (m5u_workflow.Workflow.test_stale_factory) ... ok
test_target_changed_after_terminal (m5u_workflow.Workflow.test_target_changed_after_terminal) ... ok

----------------------------------------------------------------------
Ran 15 tests in 0.133s

OK
exit=0

python3 -B tests/m5v_workflow.py -v
test_children_reach_staging_and_record_failure (__main__.PortableKit.test_children_reach_staging_and_record_failure) ... ok
test_invalid_cli (__main__.PortableKit.test_invalid_cli) ... ok
test_inventory_and_host_preflight (__main__.PortableKit.test_inventory_and_host_preflight) ... ok
test_manifest_cannot_change_target_or_drop_files (__main__.PortableKit.test_manifest_cannot_change_target_or_drop_files) ... ok
test_missing_host_tools_block_run (__main__.PortableKit.test_missing_host_tools_block_run) ... ok
test_missing_stale_or_substituted_inputs (__main__.PortableKit.test_missing_stale_or_substituted_inputs) ... ok
test_packager_requires_current_preparation (__main__.PortableKit.test_packager_requires_current_preparation) ... ok
test_reproducible_and_checksum (__main__.PortableKit.test_reproducible_and_checksum) ... ok
test_wrong_target_rejected_before_staging (__main__.PortableKit.test_wrong_target_rejected_before_staging) ... ok

----------------------------------------------------------------------
Ran 9 tests in 19.580s

OK
exit=0

python3 -B -S -m unittest discover -s tests -p 'm5w_*.py' -v
test_callback_sequences (m5w_fps_tests.FPSReview.test_callback_sequences) ... ok
test_idle_home_and_sample_lifetime (m5w_fps_tests.FPSReview.test_idle_home_and_sample_lifetime) ... ok
test_passive_identity_and_resolver (m5w_fps_tests.FPSReview.test_passive_identity_and_resolver) ... ok
test_pre_kill_callback_timestamps (m5w_fps_tests.FPSReview.test_pre_kill_callback_timestamps) ... ok
test_recovery (m5w_fps_tests.FPSReview.test_recovery) ... ok
test_terminal_gates_and_stats_reset (m5w_fps_tests.FPSReview.test_terminal_gates_and_stats_reset) ... ok
test_move (m5w_graphics_tests.Graphics.test_move) ... ok
test_observations (m5w_graphics_tests.Graphics.test_observations) ... ok
test_prerequisites (m5w_graphics_tests.Graphics.test_prerequisites) ... ok
test_rotation (m5w_graphics_tests.Graphics.test_rotation) ... ok
test_stress (m5w_graphics_tests.Graphics.test_stress) ... ok
test_baseline (m5w_identity_tests.Identity.test_baseline) ... ok
test_child_snapshots (m5w_identity_tests.Identity.test_child_snapshots) ... ok
test_damaged_transfers (m5w_transfer_tests.Transfers.test_damaged_transfers) ... ok
test_staging (m5w_transfer_tests.Transfers.test_staging) ... ok
test_damaged_tail_cannot_hide_a_bad_pass (m5w_workflow.ReturnedRun.test_damaged_tail_cannot_hide_a_bad_pass) ... ok
test_failed_move_blocks_remaining_graphics (m5w_workflow.ReturnedRun.test_failed_move_blocks_remaining_graphics) ... ok
test_focus_change_keeps_partial_trace_inconclusive (m5w_workflow.ReturnedRun.test_focus_change_keeps_partial_trace_inconclusive) ... ok
test_inconclusive_is_not_failure_or_pass (m5w_workflow.ReturnedRun.test_inconclusive_is_not_failure_or_pass) ... ok
test_no_linked_files_or_directories (m5w_workflow.ReturnedRun.test_no_linked_files_or_directories) ... ok
test_receipt_and_filters (m5w_workflow.ReturnedRun.test_receipt_and_filters) ... ok
test_reject_mixed_or_truncated_reports (m5w_workflow.ReturnedRun.test_reject_mixed_or_truncated_reports) ... ok
test_relocated_pass_without_host_tools (m5w_workflow.ReturnedRun.test_relocated_pass_without_host_tools) ... ok

----------------------------------------------------------------------
Ran 23 tests in 3.644s

OK
exit=0
```

</details>

The original M5u receipts match the reduced receipts in the three existing
M5v ZIPs. Re-encoding the factory and draw manifests from a report reproduces
those hashes. Reviewing the saved SDK 35 kit run on the SDK 36 Infinix
correctly returns **1**: a preflight refusal before a build receipt was copied.

```text
python3 -B -S - <<'PY'
from pathlib import Path
from zipfile import ZipFile
import json, sys
sys.path.insert(0, 'tests')
from m5w_review import _receipt
from m5w_stage import _manifest
from tempfile import TemporaryDirectory
for sdk in ('33', '34', '35'):
    path = Path(f'target/m5u/{sdk}.json')
    original = _receipt(json.loads(path.read_text()), sdk)
    with ZipFile(f'target/m5v/fps-qualification-sdk{sdk}.zip') as kit, TemporaryDirectory() as tmp:
        assert original == _receipt(json.loads(kit.read(str(path))), sdk)
        for group in ('factory', 'move', 'stress', 'rotation'):
            name, = [k for k in original[group][1] if k.endswith('manifest.json')]
            field = 'manifest' if group == 'factory' else 'native'
            trial = Path(tmp) / 'run.json'
            trial.write_text(json.dumps({field:json.loads(kit.read(name))}))
            _manifest(trial, field, original[group][1][name])
        print(f'SDK {sdk}: retained and archived receipts agree; four manifests round-trip')
PY
SDK 33: retained and archived receipts agree; four manifests round-trip
SDK 34: retained and archived receipts agree; four manifests round-trip
SDK 35: retained and archived receipts agree; four manifests round-trip
exit=0

python3 -B -S tests/m5w_review.py cache/m5v/m5u-run-35-bu_kc_ao --sdk 35 --kind physical --serial emulator-5554
M5w SDK 35 physical emulator-5554: failed
  terminal: blocked
  move: blocked
  stress: blocked
  rotation: blocked
Workflow stopped: need ARM64 SDK 35 and 4/16 KiB pages; got SDK 36, arm64-v8a, page=4096
exit=1
```

Historical SDK 36 controls only: replay a terminal log excerpt, recovery
traces and M5r–t observations against their saved reports. The Infinix control
used variant 2 without M5q; the temporary adapter entry and placeholder
factory reply below are confined to this replay. There was no new device run.

```text
python3 -B -S - <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
import json, sys
sys.path.insert(0, 'tests')
from m5w_graphics import ADAPTERS, _draw, check_observations
from m5w_fps import _callbacks, _samples
raw = Path('docs/testing.md').read_text()
_callbacks('recovery', Path('cache/m5n-36-328utslo'))
print('SDK 36 historical control: recovery traces consistent')
print('SDK 36 historical control: first terminal samples', _samples('\n'.join(raw.splitlines()[23010:23021])))
with TemporaryDirectory() as tmp, patch.dict(ADAPTERS, {'36': SimpleNamespace(variant=2)}):
    # The SDK 36 control has no M5q factory step. Stub only its reply.
    reply = dict(exit=0, stdout='control', stderr='')
    (Path(tmp) / 'result.json').write_text(json.dumps(reply))
    for stage, path in [('move', 'm5r-36-pc_p2h9u'), ('stress', 'm5s-36-1zxqo4yv'), ('rotation', 'm5t-36-1ramfgir')]:
        out = Path('cache') / path
        _draw(stage, out, '36')
        lines = raw.split('Evidence: ' + str(out), 1)[1].split('PASS ' + path[:3].capitalize() + ' SDK 36', 1)[0].splitlines()
        check_observations(stage, out, Path(tmp), [str(reply), *lines])
        print('Control observations consistent:', path)
PY
SDK 36 historical control: recovery traces consistent
SDK 36 historical control: first terminal samples ['174']
Control observations consistent: m5r-36-pc_p2h9u
Control observations consistent: m5s-36-1zxqo4yv
Control observations consistent: m5t-36-1ramfgir
exit=0
```

## M6 launcher baseline (2026-12-27)

Planning input for [M6b](../../PLAN.md#m6b--lower-the-launcher-baseline-to-api-30).
This compares the existing M5i launcher's versioned imports with the local
NDK r30 public ARM64 stubs. It does not check dynamic Binder helper lookups,
embedded graphics libraries, service permissions or runtime behavior. The
API 30 gap is a strong import, so a runtime SDK check alone cannot fix it.

```text
python3 -B -S - <<'PY'
import sys
sys.path.insert(0, 'tests')
from m5j_device import OUTPUT, check_package
from loader_bundle import STUBS, symbols
from compat_manifest import describe
check_package()
_, libs, imports = describe(OUTPUT)
print(libs, len(imports))
for sdk in range(30,38):
    stubs = set().union(*(set(symbols(STUBS.parent / str(sdk) / lib,False)) for lib in libs))
    missing = [(n,v,'weak' if weak else 'strong') for n,v,weak in imports if n+('@'+v if v else '') not in stubs]
    print(sdk, 'unmatched:', missing)
PY
package sha256=72cb061616bc349b51f01940b7ef283abb89b69928371f025f491278154147a8
['libdl.so', 'libbinder_ndk.so', 'libc.so'] 122
30 unmatched: [('AParcel_getDataSize', 'LIBBINDER_NDK31', 'strong')]
31 unmatched: []
32 unmatched: []
33 unmatched: []
34 unmatched: []
35 unmatched: []
36 unmatched: []
37 unmatched: []
exit=0
```

## M6a source contracts (2026-12-27)

[Source matrix](../research/compatibility.md#source-revisions) · [release and file pins](../../tests/m6a_sources.py)
· [checksums](../../tests/fixtures/m6a.sha256). The host replay checked decoded
Gitiles bytes against the pinned SHA-256 values, then compared declarations
and call sites. The size and pool columns are the optionality checks for
`AParcel_getDataSize` and `ABinderProcess_isThreadPoolStarted`. The latter
is a query, separate from the required pool helpers. No package build,
service calls, emulator or device run. No new runtime qualification.

```text
python3 -B -S tests/m6a_sources.py
API  files size pool focus    WMS SF     buffer factory         input
30      38    0    0 Stack      0 -      2      standard        pair
31      40    1    0 RootTask   0 legacy 4      standard        InputChannel
32      40    1    0 RootTask   0 legacy 4      standard        InputChannel
33      39    1    0 RootTask   1 legacy 5      standard        InputChannel
34      39    1    1 RootTask   1 AIDL   6      standard        InputChannel
35      40    1    1 RootTask   1 AIDL   7      standard        InputChannelCore
36.0    42    1    1 RootTask   1 AIDL   7      standard        InputChannelCore
36.1    42    1    1 RootTask   1 AIDL   7      standard        InputChannelCore
37.0    42    1    1 RootTask   1 AIDL   7&     standard        InputChannelCore
37.2    43    1    1 RootTask   1 AIDL   7&     WithoutPresence InputChannelCore
Verified 405 files across 10 source pairs.
exit=0
```

The adjacent Android 17 factory declarations illustrate why an API major
number cannot select a parcel codec:

```text
rg -n 'createFromParcel' cache/m6a/37.*/native/libs/gui/include/gui/SurfaceComposerClient.h
cache/m6a/37.0/native/libs/gui/include/gui/SurfaceComposerClient.h:527:        static std::unique_ptr<Transaction> createFromParcel(const Parcel* parcel);
cache/m6a/37.2/native/libs/gui/include/gui/SurfaceComposerClient.h:567:        static std::unique_ptr<Transaction> createFromParcelWithoutPresence(const Parcel* parcel);
exit=0
```

Fetch two missing files into a separate empty cache and replay offline:

```text
python3 -B -S - <<'PY'
import sys, tempfile
from pathlib import Path
sys.path.insert(0, 'tests')
import m6a_sources as m
pins = m.inventory()
with tempfile.TemporaryDirectory() as temp:
    m.CACHE = Path(temp).resolve()
    for api, key in [('30', 'IActivityTaskManager.aidl'), ('37.2', 'SurfaceComposerClient.h')]:
        pin = pins[api][key]
        content = m.read_source(*pin, True)
        assert m.read_source(*pin, False) == content
        print('fetched and replayed', pin[1])
PY
fetched and replayed frameworks/base/+/34a1b9c951c38537ab96b69bc308f6e0884823f5/core/java/android/app/IActivityTaskManager.aidl
fetched and replayed frameworks/native/+/593e3052380a5890d9c5fcefcda1e7275f6a2c01/libs/gui/include/gui/SurfaceComposerClient.h
exit=0
```

Exercise failure cases in a temporary directory with networking forbidden.
The wrong QPR2 header is real source from the 37.0 pin. A conflicting file
must fail even if fetching missing inputs was requested.

```text
python3 -B -S - <<'PY'
import sys, tempfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, 'tests')
import m6a_sources as m

def reject(test, exc, action):
    try:
        action()
    except exc:
        print(test, 'rejected:', exc.__name__)
    else:
        raise RuntimeError('unexpected pass: ' + test)

pins = m.inventory()
pin = pins['37.2']['SurfaceComposerClient.h']
lines = m.FIXTURE.read_text().splitlines()
with tempfile.TemporaryDirectory() as temp, patch('aosp_source.urlopen', side_effect=AssertionError):
    m.CACHE = Path(temp).resolve()
    reject('offline miss', FileNotFoundError, lambda: m.read_source(*pin, False))
    f = m.CACHE / pin[0]
    f.parent.mkdir(parents=True)
    f.write_text('bad')
    reject('corruption with fetch', ValueError, lambda: m.read_source(*pin, True))
    assert f.read_text() == 'bad'
    f.write_bytes((m.ROOT / 'cache/m6a' / pins['37.0'][f.name][0]).read_bytes())
    reject('37.0 as 37.2', ValueError, lambda: m.read_source(*pin, False))
    f.unlink()
    f.symlink_to(m.ROOT / 'cache/m6a' / pin[0])
    reject('linked input', ValueError, lambda: m.read_source(*pin, False))
    m.FIXTURE = m.CACHE / 'trial.sha256'
    for label, data in [('missing pin', lines[1:]), ('duplicate', lines + lines[:1]),
                        ('traversal', [lines[0].replace('/core/', '/../')]+lines[1:])]:
        m.FIXTURE.write_text('\n'.join(data))
        reject(label, ValueError, m.inventory)
PY
offline miss rejected: FileNotFoundError
corruption with fetch rejected: ValueError
37.0 as 37.2 rejected: ValueError
linked input rejected: ValueError
missing pin rejected: ValueError
duplicate rejected: ValueError
traversal rejected: ValueError
exit=0
```

## M6b API 30 launcher (2026-12-27)

Offline build and local Termux checks on the Infinix (ARM64, SDK 36.0,
4 KiB). No ADB, live FPS, compositor or input trial. The API 30 checks
cover the launcher and terminal ELF files, not Android 11 runtime behavior.
The embedded graphics libraries still target Android 16. M5 artifacts stayed
in their original paths. Commands below include combined stdout and stderr.

**Build.** Cached Android 16 link inputs, separate Cargo directories, public
API 30 import audits and independent backend audits.

```text
./scripts/build.sh --offline
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libgui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libc++.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libutils.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libinput.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libnativewindow.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder_ndk.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/liblog.so
cached libs hash-verified against SHA256SUMS
   Compiling libm v0.2.16
   Compiling foldhash v0.1.5
   Compiling libc v0.2.191
   Compiling equivalent v1.0.3
   Compiling allocator-api2 v0.2.22
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
   Compiling hashbrown v0.15.5
   Compiling core_maths v0.1.1
   Compiling ttf-parser v0.25.1
   Compiling fontdue v0.9.5
    Finished `release` profile [optimized] target(s) in 12.59s
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 189/189 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
libfps_draw_v4.so: 70/70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
libfps_qpr2_v4.so: 87/87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/aarch64-linux-android/release/fps-overlay bytes=1199496 sha256=82c9dd1b3ada9276ae13eae65e32969c2a299fe59a789563a0eaa05e32e546b1
== readelf -d target/m6/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 50K Dec 27 12:53 target/m6/compat
== readelf -d target/m6/qpr2-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 49K Dec 27 12:53 target/m6/qpr2-compat
exit=0
./scripts/build_terminal.sh
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 2.76s
fps-overlay: API 30 checked 109 imports ['LIBBINDER_NDK', 'LIBC'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
terminal build: target/m6/terminal/aarch64-linux-android/release/fps-overlay
exit=0
```

**Startup and runtime symbols.** The pinned M5i package is the negative
control. The NDK note, public stubs, cached platform fixture and pinned
AOSP maps are checked independently. The M6 package must match the audited
launcher plus exactly the three v4 libraries.

<details>
<summary>Transcript 17 · 69 lines</summary>

```text
python3 -B -S - <<'PY'
import sys
sys.path.insert(0, 'tests')
from m5j_device import check_package, OUTPUT
from loader_bundle import audit_launcher
check_package()
try:
    audit_launcher(OUTPUT)
except ValueError as e:
    if str(e) != "fps-overlay: symbols outside API 30 stubs: ['AParcel_getDataSize@LIBBINDER_NDK31']":
        raise
    print('PASS rejected M5i at API 30:', e)
else:
    raise RuntimeError('unexpected API 30 pass for M5i')
PY
package sha256=72cb061616bc349b51f01940b7ef283abb89b69928371f025f491278154147a8
PASS rejected M5i at API 30: fps-overlay: symbols outside API 30 stubs: ['AParcel_getDataSize@LIBBINDER_NDK31']
exit=0
python3 -B -S - <<'PY'
import sys
sys.path.insert(0, 'scripts')
from loader_bundle import ROOT, readelf, exports, symbols
from build_backends import RELEASE, LIBS
print(readelf(ROOT / 'target/m6/launcher' / RELEASE, '--hex-dump=.note.android.ident').strip())
for api in range(30, 38):
    print(api, sorted(v for v in exports('libbinder_ndk.so', api) if v.startswith(('ABinderProcess_', 'AServiceManager_checkService', 'AParcel_getDataSize'))))
print('cached', sorted(v for v in symbols(LIBS / 'libbinder_ndk.so', False) if v.startswith(('ABinderProcess_', 'AServiceManager_checkService', 'AParcel_getDataSize'))))
print('zlib', sorted(v for v in exports('libz.so', 30) if v.startswith(('inflate@', 'inflateInit2_', 'inflateEnd'))))
PY
Hex dump of section '.note.android.ident':
0x000002f8 08000000 84000000 01000000 416e6472 ............Andr
0x00000308 6f696400 1e000000 72333000 00000000 oid.....r30.....
0x00000318 00000000 00000000 00000000 00000000 ................
0x00000328 00000000 00000000 00000000 00000000 ................
0x00000338 00000000 00000000 00000000 00000000 ................
0x00000348 00000000 00000000 31363234 38333730 ........16248370
0x00000358 00000000 00000000 00000000 00000000 ................
0x00000368 00000000 00000000 00000000 00000000 ................
0x00000378 00000000 00000000 00000000 00000000 ................
0x00000388 00000000 00000000                   ........
30 []
31 ['AParcel_getDataSize@LIBBINDER_NDK31']
32 ['AParcel_getDataSize@LIBBINDER_NDK31']
33 ['AParcel_getDataSize@LIBBINDER_NDK31']
34 ['AParcel_getDataSize@LIBBINDER_NDK31']
35 ['AParcel_getDataSize@LIBBINDER_NDK31']
36 ['AParcel_getDataSize@LIBBINDER_NDK31']
37 ['AParcel_getDataSize@LIBBINDER_NDK31']
cached ['ABinderProcess_disableBackgroundScheduling@LIBBINDER_NDK_PLATFORM', 'ABinderProcess_handlePolledCommands@LIBBINDER_NDK31', 'ABinderProcess_isThreadPoolStarted@LIBBINDER_NDK34', 'ABinderProcess_joinThreadPool@LIBBINDER_NDK', 'ABinderProcess_setThreadPoolMaxThreadCount@LIBBINDER_NDK', 'ABinderProcess_setupPolling@LIBBINDER_NDK31', 'ABinderProcess_startThreadPool@LIBBINDER_NDK', 'AParcel_getDataSize@LIBBINDER_NDK31', 'AServiceManager_checkService@LIBBINDER_NDK']
zlib ['inflateEnd', 'inflateInit2_']
exit=0
python3 -B -S tests/m6b_imports.py
API 30: platform helpers=3 public=0 parcelSize=False optionalPoolCheck=False
API 31: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 32: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 33: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 34: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 35: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.1: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.2: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
target/m6/launcher/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/terminal/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 109 imports ['LIBBINDER_NDK', 'LIBC'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS API 30 startup, Binder, zlib and backend lookups; sha256=82c9dd1b3ada9276ae13eae65e32969c2a299fe59a789563a0eaa05e32e546b1
exit=0
```

</details>

**Passive execution.** Trace help and compatibility on the local build host.
The launcher reads its bundle; the terminal build rejects the graphics-only
option. Neither needs a Binder driver, a graphics trial or a layer.

```text
python3 -B -S tests/m6b_passive.py target/m6/aarch64-linux-android/release/fps-overlay target/m6/terminal/aarch64-linux-android/release/fps-overlay
PASS /data/data/com.termux/files/home/fps-overlay/target/m6/aarch64-linux-android/release/fps-overlay: --help, -h, --compat (package read-only), no Binder or graphics activity
PASS /data/data/com.termux/files/home/fps-overlay/target/m6/terminal/aarch64-linux-android/release/fps-overlay: --help, -h, --compat (terminal rejected --compat), no Binder or graphics activity
exit=0
target/m6/aarch64-linux-android/release/fps-overlay --compat
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
```

**Standalone scanners.** Rebuilt after adding the separate Binder lookup
report. Replay covers missing and partial exports; the last command reads
the host's library without loading it.

```text
sh scripts/build_compat_probe.sh target/m6/aarch64-linux-android/release/fps-overlay target/m6/compat
== readelf -d target/m6/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 50K Dec 27 13:03 target/m6/compat
exit=0
sh scripts/build_compat_probe.sh target/m6/backends/libfps_qpr2_v4.so target/m6/qpr2-compat
== readelf -d target/m6/qpr2-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 49K Dec 27 13:03 target/m6/qpr2-compat
exit=0
python3 -B -S tests/compat_probe.py
PASS Binder lookups: unreadable, near matches, API 30, API 31 and all five exports
PASS transaction and QPR2 lookups: unreadable, partial, const and non-const exports
PASS setBuffer: unreadable, neither, SDK 34 only, SDK 35 only and both exports
PASS SDK 33 libgui lookups: unreadable, newer overloads and exact matches
PASS complete, absent, weak, conflicting providers, version mismatch, stripped, malformed, unreadable
exit=0
target/m6/compat --binder-symbols
{"library":"libbinder_ndk.so","build_id":"a3a2cb0fa423dbe7c8185cb13a1332da","status":"ok","lookups":{"ABinderProcess_isThreadPoolStarted":"found","ABinderProcess_setThreadPoolMaxThreadCount":"found","ABinderProcess_startThreadPool":"found","AParcel_getDataSize":"found","AServiceManager_checkService":"found"}}
exit=0
```

**Rust tests.** Includes unavailable helpers, impossible parcel bounds,
malformed status and focus replies, and valid reads from a local parcel.

<details>
<summary>Transcript 18 · 124 lines</summary>

```text
cargo test --offline --locked --target-dir target/m6/launcher --target aarch64-linux-android
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.50s
     Running unittests src/main.rs (target/m6/launcher/aarch64-linux-android/debug/deps/fps_overlay-c7f87e9423e6a9df)

running 73 tests
test backend::tests::qualification_is_exact_and_experiments_stop_at_sdk_boundary ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::method_groups_are_independent_and_fail_closed ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test dispatcher::tests::removal_distinguishes_other_identifiers_from_renamed_layers ... ok
test binder::tests::parse_child_tasks_structured ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test dumpsys::tests::fallback_top_resumed_activity ... ok
test dumpsys::tests::parses_top_display_focused_root_task ... ok
test dumpsys::tests::rejects_missing_or_malformed ... ok
test dumpsys::tests::resumed_child_differs_from_root ... ok
test dumpsys::tests::primary_marker_wins_over_fallback_line ... ok
test fps::fmt_tests::half_up_ties ... ok
test fps::fmt_tests::integer_rounding ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test input::tests::ack_layout ... ok
test input::tests::ack_queue_retains_packets_until_whole_send_succeeds ... ok
test input::tests::aosp_pointer_base_168 ... ok
test input::tests::ack_queue_survives_real_seqpacket_backpressure ... ok
test input::tests::golden_landscape ... ok
test input::tests::backpressure_cannot_extend_deadline_or_grow_queue ... ok
test input::tests::golden_reverse_landscape ... ok
test input::tests::multi_pointer_selection ... ok
test input::tests::rejects_duplicate_ids_and_unsupported_fixed_body ... ok
test input::tests::rejects_incomplete_records_and_invalid_pointer_counts ... ok
test input::tests::rejects_nonfinite_coords ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test input::tests::rejects_truncated_and_nonmotion ... ok
test input::tests::validate_every_pointer_and_action_on_both_layouts ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test model::tests::clamp_edges ... ok
test model::tests::multi_pointer_active_only ... ok
test model::tests::rotation_recovers_overlay_without_a_touch ... ok
test model::tests::slop_boundary ... ok
test model::tests::slop_diagonal_exact ... ok
test input::tests::golden_portrait ... ok
test render::tests::circle_corners_transparent_center_opaque ... ok
test model::tests::nonfinite_state_rejected_and_clamped ... ok
test render::tests::premultiplied_alpha_scales_rgb ... ok
test terminal_cli ... ok
test tests::cli_edge_cases_exit2 ... ok
test tests::cli_help_is_flag_token_not_value ... ok
test tests::cli_rejects_nonfinite_and_huge_hold ... ok
test tests::cli_spec_flags ... ok
test tests::cli_verbose_flag ... ok
test tests::fps_color_rgba_byte_order ... ok
test tests::passive_cli_needs_no_loaded_shim ... ok
test tests::poll_timeout_exact_not_capped ... ok
test tests::pollhup_on_socketpair_peer_close ... ok
test tests::synthetic_timer_ignores_expired_binder_timers ... ok
test model::tests::tap_without_drag ... ok
test tests::wake_eventfd_is_valid ... ok
test tests::window_info_profile_table ... ok
test tests::wm_density_prefers_override ... ok
test touch::tests::down_after_rotation_validates_against_new_bounds_and_pins_layout ... ok
test render::tests::pill_corners_transparent_center_opaque ... ok
test touch::tests::seqpacket_drag_cancel_and_malformed_input ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test dispatcher::tests::require_one_matching_window_and_responsive_channel ... ok
test model::tests::state_roundtrip_atomic ... ok
test model::tests::failed_rename_removes_only_our_temp_file ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok

test result: ok. 73 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.22s
exit=0
cargo test --offline --locked --no-default-features --target-dir target/m6/terminal --target aarch64-linux-android
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.46s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 29 tests
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::method_groups_are_independent_and_fail_closed ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test binder::tests::parse_child_tasks_structured ... ok
test dumpsys::tests::parses_top_display_focused_root_task ... ok
test fps::fmt_tests::half_up_ties ... ok
test fps::fmt_tests::integer_rounding ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test dumpsys::tests::fallback_top_resumed_activity ... ok
test dumpsys::tests::rejects_missing_or_malformed ... ok
test dumpsys::tests::resumed_child_differs_from_root ... ok
test dumpsys::tests::primary_marker_wins_over_fallback_line ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test terminal_cli ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok

test result: ok. 29 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.21s
exit=0
```

</details>

## M6c independent focus and FPS (2026-12-27)

Offline replays and local Termux checks on the Infinix X6873 (ARM64,
SDK 36.0, 4 KiB). No ADB, live service registration, compositor or input
trials. The commands below include combined stdout and stderr and exit codes.

The resolver replays the original diagnostics as well as independent live
query, listener and WindowManager groups. The legacy stack query cannot
substitute for a modern root task query.

```text
python3 -B -S tests/m6c_resolver.py
PASS DEX 039/041, stored/deflated, optional groups, wrong types/order, duplicate, collision, incomplete scans
PASS live resolver: independent query, listener and FPS groups, legacy stack, invalid codes, collisions, duplicate definitions and incomplete scans
exit=0
python3 -B -S tests/compat_probe.py
PASS Binder lookups: unreadable, near matches, API 30, API 31 and all five exports
PASS transaction and QPR2 lookups: unreadable, partial, const and non-const exports
PASS setBuffer: unreadable, neither, SDK 34 only, SDK 35 only and both exports
PASS SDK 33 libgui lookups: unreadable, newer overloads and exact matches
PASS complete, absent, weak, conflicting providers, version mismatch, stripped, malformed, unreadable
exit=0
```

**Before the recovery fix:** with no focus query and dumps denied, switching
from 42 to 7 triggered a transient removal failure. The retry removed 42 but
lost 7. This is the failing test before the change.

```text
cargo test --offline --locked --no-default-features --target-dir target/m6/terminal --target aarch64-linux-android listener_gain_that_triggered_failed_removal
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 2.11s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... FAILED

failures:

---- live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot stdout ----
stack listener registered epoch=1
live unavailable: no reliable focus source
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
live unavailable: no reliable focus source

thread 'live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot' (26951) panicked at src/live/tests.rs:621:5:
assertion `left == right` failed
  left: None
 right: Some(7)
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
stack listener unregistered


failures:
    live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 39 filtered out; finished in 0.00s

error: test failed, to rerun pass `--bin fps-overlay`
exit=101
```

**After the fix:** the pending listener gain survives failed removal. A
new gain can replace it; a stale-task rejection still requires fresh focus.
Both suites below include this case. They also cover late callbacks, service
death, provider changes, idle, focus loss, denied calls and shutdown.

<details>
<summary>Transcript 19 · 145 lines</summary>

```text
cargo test --offline --locked --target-dir target/m6/launcher --target aarch64-linux-android
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 2.43s
     Running unittests src/main.rs (target/m6/launcher/aarch64-linux-android/debug/deps/fps_overlay-c7f87e9423e6a9df)

running 84 tests
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test backend::tests::qualification_is_exact_and_experiments_stop_at_sdk_boundary ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test binder::tests::parse_child_tasks_structured ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test dispatcher::tests::removal_distinguishes_other_identifiers_from_renamed_layers ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test fps::fmt_tests::half_up_ties ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test input::tests::ack_layout ... ok
test input::tests::aosp_pointer_base_168 ... ok
test input::tests::ack_queue_retains_packets_until_whole_send_succeeds ... ok
test input::tests::golden_landscape ... ok
test input::tests::golden_portrait ... ok
test fps::fmt_tests::integer_rounding ... ok
test input::tests::golden_reverse_landscape ... ok
test input::tests::multi_pointer_selection ... ok
test input::tests::rejects_duplicate_ids_and_unsupported_fixed_body ... ok
test input::tests::rejects_nonfinite_coords ... ok
test input::tests::rejects_truncated_and_nonmotion ... ok
test input::tests::validate_every_pointer_and_action_on_both_layouts ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test input::tests::rejects_incomplete_records_and_invalid_pointer_counts ... ok
test input::tests::backpressure_cannot_extend_deadline_or_grow_queue ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test input::tests::ack_queue_survives_real_seqpacket_backpressure ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
test model::tests::clamp_edges ... ok
test model::tests::multi_pointer_active_only ... ok
test model::tests::slop_boundary ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test model::tests::slop_diagonal_exact ... ok
test model::tests::rotation_recovers_overlay_without_a_touch ... ok
test model::tests::tap_without_drag ... ok
test model::tests::nonfinite_state_rejected_and_clamped ... ok
test render::tests::premultiplied_alpha_scales_rgb ... ok
test terminal_cli ... ok
test tests::cli_edge_cases_exit2 ... ok
test tests::cli_help_is_flag_token_not_value ... ok
test tests::cli_rejects_nonfinite_and_huge_hold ... ok
test render::tests::circle_corners_transparent_center_opaque ... ok
test tests::cli_spec_flags ... ok
test tests::cli_verbose_flag ... ok
test tests::fps_color_rgba_byte_order ... ok
test tests::passive_cli_needs_no_loaded_shim ... ok
test tests::poll_timeout_exact_not_capped ... ok
test tests::synthetic_timer_ignores_expired_binder_timers ... ok
test tests::wake_eventfd_is_valid ... ok
test tests::window_info_profile_table ... ok
test render::tests::pill_corners_transparent_center_opaque ... ok
test tests::pollhup_on_socketpair_peer_close ... ok
test tests::wm_density_prefers_override ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test touch::tests::down_after_rotation_validates_against_new_bounds_and_pins_layout ... ok
test touch::tests::seqpacket_drag_cancel_and_malformed_input ... ok
test dispatcher::tests::require_one_matching_window_and_responsive_channel ... ok
test model::tests::failed_rename_removes_only_our_temp_file ... ok
test model::tests::state_roundtrip_atomic ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok

test result: ok. 84 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.22s
exit=0
cargo test --offline --locked --no-default-features --target-dir target/m6/terminal --target aarch64-linux-android
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 2.15s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 40 tests
test binder::tests::focused_child_selection ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test binder::tests::parse_child_tasks_structured ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test fps::fmt_tests::half_up_ties ... ok
test fps::fmt_tests::integer_rounding ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test terminal_cli ... ok
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok

test result: ok. 40 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.21s
exit=0
```

</details>

Final builds using cached link inputs and the API 30 startup audit:

```text
./scripts/build.sh --offline
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libgui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libc++.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libutils.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libinput.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libnativewindow.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder_ndk.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/liblog.so
cached libs hash-verified against SHA256SUMS
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 6.90s
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 189/189 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
libfps_draw_v4.so: 70/70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
libfps_qpr2_v4.so: 87/87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/aarch64-linux-android/release/fps-overlay bytes=1215880 sha256=da8e59e0e609b67a59fc042647dfe257c2c929829e123b226b5d590763ffd1aa
== readelf -d target/m6/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 51K Dec 27 13:43 target/m6/compat
== readelf -d target/m6/qpr2-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 50K Dec 27 13:43 target/m6/qpr2-compat
exit=0
./scripts/build_terminal.sh
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 4.87s
fps-overlay: API 30 checked 109 imports ['LIBBINDER_NDK', 'LIBC'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
terminal build: target/m6/terminal/aarch64-linux-android/release/fps-overlay
exit=0
python3 -B -S tests/m6b_imports.py
API 30: platform helpers=3 public=0 parcelSize=False optionalPoolCheck=False
API 31: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 32: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 33: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 34: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 35: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.1: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.2: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
target/m6/launcher/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/terminal/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 109 imports ['LIBBINDER_NDK', 'LIBC'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS API 30 startup, Binder, zlib and backend lookups; sha256=da8e59e0e609b67a59fc042647dfe257c2c929829e123b226b5d590763ffd1aa
exit=0
```

Passive checks on both executables. The environment flag below requests no
WindowManager FPS. Passive mode never starts a live client; the resolver and
Rust replays above exercise missing methods and provider availability.

```text
python3 -B -S tests/m6b_passive.py target/m6/aarch64-linux-android/release/fps-overlay target/m6/terminal/aarch64-linux-android/release/fps-overlay
PASS /data/data/com.termux/files/home/fps-overlay/target/m6/aarch64-linux-android/release/fps-overlay: --help, -h, --compat (package read-only), no Binder or graphics activity
PASS /data/data/com.termux/files/home/fps-overlay/target/m6/terminal/aarch64-linux-android/release/fps-overlay: --help, -h, --compat (terminal rejected --compat), no Binder or graphics activity
exit=0
FPS_OVERLAY_FORCE_NO_FPS=1 target/m6/aarch64-linux-android/release/fps-overlay --compat
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
```

## M6d Android 12 and 12L task FPS (2026-12-27)

ARM64 Termux on Infinix X6873, Android 16 (SDK 36.0), 4 KiB pages. These
are offline checks; no ADB or real SurfaceFlinger registration. Commands,
combined stdout/stderr and exit codes follow.

[Source comparison](../research/fps.md#android-12-and-12l) and isolated
builds. The production bridge calls platform methods, not the numeric
service codes printed here. Link inputs are hash-checked SDK 36 fixtures;
public symbols are checked against each target's NDK stubs. The build does
not establish the actual private exports on either target.

```text
python3 -B -S tests/m6d_sources.py
API 31: add=56 remove=57 callback=1 oneway float, READ_FRAME_BUFFER
API 32: add=56 remove=57 callback=1 oneway float, READ_FRAME_BUFFER
PASS static prototypes, platform Binder conversion, synchronous status, listener identity and AIDL
exit=0
python3 -B -S scripts/build_listener.py --fixture
API 36 private link fixtures verified. Runtime qualification remains pending.
API 31 libfps_listener_v1.so: 20 imports verified, 4/16 KiB OK sha256=5b26497e10cce831af3908db37bf42c95d48ff97cb488ecf1ac6fd6b14d5a834
API 31 libfps_listener_fixture.so: 49 imports verified, 4/16 KiB OK sha256=e49aa32a7483064e3c7cff6b372605738599cd72066397cbe0c4829b8fc08beb
API 32 libfps_listener_v1.so: 20 imports verified, 4/16 KiB OK sha256=89cef30fb331de81098c5db55faacfa15d26bbe2f08f1eca0255a6c915a25c26
API 32 libfps_listener_fixture.so: 49 imports verified, 4/16 KiB OK sha256=4cd5ac88002057f085fc99acd7694509bbf2f5680fa90c47e34ab06f5a537246
exit=0
```

The normal suites check bad C tables, SDK boundaries and missing service
lookup. The two tests marked ignored here require a separate local library
and run explicitly below, in a fresh process for each test and API.

<details>
<summary>Transcript 20 · 152 lines</summary>

```text
cargo test --offline --locked --target-dir target/m6/launcher --target aarch64-linux-android
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 3.82s
     Running unittests src/main.rs (target/m6/launcher/aarch64-linux-android/debug/deps/fps_overlay-c7f87e9423e6a9df)

running 87 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test backend::tests::qualification_is_exact_and_experiments_stop_at_sdk_boundary ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test dispatcher::tests::removal_distinguishes_other_identifiers_from_renamed_layers ... ok
test binder::tests::parse_child_tasks_structured ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test fps::fmt_tests::half_up_ties ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test fps::fmt_tests::integer_rounding ... ok
test input::tests::ack_layout ... ok
test input::tests::ack_queue_retains_packets_until_whole_send_succeeds ... ok
test input::tests::aosp_pointer_base_168 ... ok
test input::tests::golden_landscape ... ok
test input::tests::golden_portrait ... ok
test input::tests::ack_queue_survives_real_seqpacket_backpressure ... ok
test input::tests::backpressure_cannot_extend_deadline_or_grow_queue ... ok
test input::tests::golden_reverse_landscape ... ok
test input::tests::multi_pointer_selection ... ok
test input::tests::rejects_truncated_and_nonmotion ... ok
test input::tests::rejects_incomplete_records_and_invalid_pointer_counts ... ok
test input::tests::rejects_duplicate_ids_and_unsupported_fixed_body ... ok
test input::tests::rejects_nonfinite_coords ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test input::tests::validate_every_pointer_and_action_on_both_layouts ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test model::tests::clamp_edges ... ok
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
test model::tests::multi_pointer_active_only ... ok
test model::tests::rotation_recovers_overlay_without_a_touch ... ok
test model::tests::slop_boundary ... ok
test model::tests::slop_diagonal_exact ... ok
test model::tests::nonfinite_state_rejected_and_clamped ... ok
test model::tests::tap_without_drag ... ok
test render::tests::premultiplied_alpha_scales_rgb ... ok
test terminal_cli ... ok
test tests::cli_edge_cases_exit2 ... ok
test render::tests::circle_corners_transparent_center_opaque ... ok
test tests::cli_help_is_flag_token_not_value ... ok
test tests::cli_rejects_nonfinite_and_huge_hold ... ok
test tests::cli_spec_flags ... ok
test tests::cli_verbose_flag ... ok
test tests::fps_color_rgba_byte_order ... ok
test tests::poll_timeout_exact_not_capped ... ok
test tests::passive_cli_needs_no_loaded_shim ... ok
test tests::pollhup_on_socketpair_peer_close ... ok
test tests::synthetic_timer_ignores_expired_binder_timers ... ok
test tests::window_info_profile_table ... ok
test tests::wake_eventfd_is_valid ... ok
test tests::wm_density_prefers_override ... ok
test touch::tests::down_after_rotation_validates_against_new_bounds_and_pins_layout ... ok
test touch::tests::seqpacket_drag_cancel_and_malformed_input ... ok
test dispatcher::tests::require_one_matching_window_and_responsive_channel ... ok
test render::tests::pill_corners_transparent_center_opaque ... ok
test model::tests::failed_rename_removes_only_our_temp_file ... ok
test model::tests::state_roundtrip_atomic ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok

test result: ok. 85 passed; 0 failed; 2 ignored; 0 measured; 0 filtered out; finished in 0.22s
exit=0
cargo test --offline --locked --no-default-features --target-dir target/m6/terminal --target aarch64-linux-android
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 3.02s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 43 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test binder::tests::parse_child_tasks_structured ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test fps::fmt_tests::half_up_ties ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
test fps::fmt_tests::integer_rounding ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
test terminal_cli ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok

test result: ok. 41 passed; 0 failed; 2 ignored; 0 measured; 0 filtered out; finished in 0.21s
exit=0
```

</details>

The [runner](../../tests/m6d_listener.py) verifies and loads only the local
fixture. It replaces both SurfaceComposerClient methods. The real platform
proxy calls the local NDK Binder and the Rust provider accepts or rejects
samples. Errors and service death are injected. A separate child receives
a sample and terminates by SIGKILL. This checks abrupt client exit, not
remote removal on client death. M6k requires live samples, switch and
removal evidence separately for 31 and 32.

<details>
<summary>Transcript 21 · 81 lines</summary>

```text
python3 -B -S tests/m6d_listener.py
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.03s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
FPS callback unregistered task=7 generation=2
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
FPS callback unregistered task=42 generation=3
live unavailable: addFpsListener denied (READ_FRAME_BUFFER)
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
live unavailable: removeFpsListener denied (READ_FRAME_BUFFER)
live unavailable: FPS registration failed; re-seed in 2s
FPS callback unregistered task=7 generation=1
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
live unavailable: FPS service disconnected
live focus task=7 (stats reset)
FPS callback registered task=7 generation=3; waiting for first sample
FPS callback unregistered task=7 generation=3
M6d native fixture API 31: PASS
test binder::surface_flinger::tests::native_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 42 filtered out; finished in 0.05s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.03s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
M6d death fixture API 31: PASS
test binder::surface_flinger::tests::death_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 42 filtered out; finished in 0.05s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.02s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
FPS callback unregistered task=7 generation=2
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
FPS callback unregistered task=42 generation=3
live unavailable: addFpsListener denied (READ_FRAME_BUFFER)
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
live unavailable: removeFpsListener denied (READ_FRAME_BUFFER)
live unavailable: FPS registration failed; re-seed in 2s
FPS callback unregistered task=7 generation=1
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
live unavailable: FPS service disconnected
live focus task=7 (stats reset)
FPS callback registered task=7 generation=3; waiting for first sample
FPS callback unregistered task=7 generation=3
M6d native fixture API 32: PASS
test binder::surface_flinger::tests::native_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 42 filtered out; finished in 0.02s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.02s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
M6d death fixture API 32: PASS
test binder::surface_flinger::tests::death_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 42 filtered out; finished in 0.04s
exit=0
```

</details>

Launcher and terminal regression checks. The package still embeds only the
three Android 16 graphics backends. Runtime provider selection and packaging
are M6i and M6j.

```text
./scripts/build.sh --offline
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libgui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libc++.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libutils.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libinput.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libnativewindow.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder_ndk.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/liblog.so
cached libs hash-verified against SHA256SUMS
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 5.10s
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 189/189 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
libfps_draw_v4.so: 70/70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
libfps_qpr2_v4.so: 87/87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/aarch64-linux-android/release/fps-overlay bytes=1215880 sha256=05c4cda353366e797cec6830b7af031c4065352588cb6c02630fce028cb81e80
== readelf -d target/m6/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 51K Dec 27 14:03 target/m6/compat
== readelf -d target/m6/qpr2-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 50K Dec 27 14:03 target/m6/qpr2-compat
exit=0
./scripts/build_terminal.sh
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 2.81s
fps-overlay: API 30 checked 109 imports ['LIBBINDER_NDK', 'LIBC'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
terminal build: target/m6/terminal/aarch64-linux-android/release/fps-overlay
exit=0
python3 -B -S tests/m6b_imports.py
API 30: platform helpers=3 public=0 parcelSize=False optionalPoolCheck=False
API 31: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 32: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 33: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 34: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 35: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.1: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.2: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
target/m6/launcher/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/terminal/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 109 imports ['LIBBINDER_NDK', 'LIBC'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS API 30 startup, Binder, zlib and backend lookups; sha256=05c4cda353366e797cec6830b7af031c4065352588cb6c02630fce028cb81e80
exit=0
python3 -B -S tests/m6b_passive.py target/m6/aarch64-linux-android/release/fps-overlay target/m6/terminal/aarch64-linux-android/release/fps-overlay
PASS /data/data/com.termux/files/home/fps-overlay/target/m6/aarch64-linux-android/release/fps-overlay: --help, -h, --compat (package read-only), no Binder or graphics activity
PASS /data/data/com.termux/files/home/fps-overlay/target/m6/terminal/aarch64-linux-android/release/fps-overlay: --help, -h, --compat (terminal rejected --compat), no Binder or graphics activity
exit=0
```

## M6e Android 11 layer FPS (2026-12-27)

ARM64 Termux on the Infinix X6873, SDK 36.0, 4 KiB pages. The
[SDK 30 source contracts](../research/fps.md#android-11-layer-estimate)
and synthetic inputs establish the offline behavior only. Neither Android 11
presentation accuracy nor the cost of polling was measured here. Commands,
combined stdout/stderr and exit codes follow.

Source replay, shell syntax and Rust suites. The layer fixtures include a
50 FPS capture, changing intervals yielding 75 and 100 FPS, ring wrap,
repeated and fallback-only polls, a timeout in the final identity check,
same-name replacement, task changes and a late permission denial. The
command tests include a blocked pipe and a child alive after stdout EOF.

<details>
<summary>Transcript 22 · 193 lines</summary>

```text
python3 -B -S tests/m6e_sources.py
API 30: verified 36 sources (10 M6a, 26 M6e)
PASS SurfaceFlinger --proto, primary stack, task ancestry, window owner and focus
PASS exact --latency name, period + 127 rows, pending display fence vs refresh fallback
exit=0
sh -n scripts/device_run.sh
exit=0
cargo test --offline --locked --target-dir target/m6/launcher --target aarch64-linux-android
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 8.73s
     Running unittests src/main.rs (target/m6/launcher/aarch64-linux-android/debug/deps/fps_overlay-c7f87e9423e6a9df)

running 103 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test backend::tests::qualification_is_exact_and_experiments_stop_at_sdk_boundary ... ok
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test binder::tests::parse_child_tasks_structured ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test dispatcher::tests::removal_distinguishes_other_identifiers_from_renamed_layers ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test fps::fmt_tests::half_up_ties ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test fps::fmt_tests::integer_rounding ... ok
test input::tests::aosp_pointer_base_168 ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test input::tests::backpressure_cannot_extend_deadline_or_grow_queue ... ok
test input::tests::golden_landscape ... ok
test input::tests::ack_queue_retains_packets_until_whole_send_succeeds ... ok
test input::tests::golden_reverse_landscape ... ok
test input::tests::golden_portrait ... ok
test input::tests::ack_queue_survives_real_seqpacket_backpressure ... ok
test input::tests::multi_pointer_selection ... ok
test input::tests::ack_layout ... ok
test input::tests::rejects_duplicate_ids_and_unsupported_fixed_body ... ok
test layer::identity::tests::a_second_buffer_needs_no_window_metadata_to_be_ambiguous ... ok
test input::tests::validate_every_pointer_and_action_on_both_layouts ... ok
test input::tests::rejects_incomplete_records_and_invalid_pointer_counts ... ok
test layer::identity::tests::blast_focus_is_on_child_below_leaf_task ... ok
test layer::identity::tests::exact_name_is_not_identity ... ok
test input::tests::rejects_truncated_and_nonmotion ... ok
test input::tests::rejects_nonfinite_coords ... ok
test layer::identity::tests::require_unique_identity_and_primary_focus_across_entire_snapshot ... ok
test layer::identity::tests::reject_overlay_system_hidden_or_unfocused_content ... ok
test layer::timing::tests::fence_endpoints_count_latches_across_variable_refresh_once ... ok
test dispatcher::tests::require_one_matching_window_and_responsive_channel ... ok
test layer::tests::bracketed_latency_requires_stable_layer_and_unbroken_evidence ... ok
test layer::timing::tests::no_fence_evidence_no_sample_even_at_regular_intervals ... ok
test layer::timing::tests::require_one_complete_well_formed_history ... ok
test layer_metric_is_explicit_and_cannot_be_hidden_or_simulated ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test layer::timing::tests::ring_wrap_retains_a_unique_pivot_and_stable_ready_values ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test live::tests::layer_readings_never_cross_layer_or_focus_generations ... ok
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test layer::timing::tests::idle_expires_anchor_and_stale_pending_transitions ... ok
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test layer::timing::tests::replacement_invalid_gaps_and_unstable_fields_cannot_make_endpoints ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test model::tests::rotation_recovers_overlay_without_a_touch ... ok
test model::tests::clamp_edges ... ok
test model::tests::multi_pointer_active_only ... ok
test model::tests::slop_boundary ... ok
test model::tests::nonfinite_state_rejected_and_clamped ... ok
test model::tests::tap_without_drag ... ok
test model::tests::slop_diagonal_exact ... ok
test render::tests::circle_corners_transparent_center_opaque ... ok
test render::tests::premultiplied_alpha_scales_rgb ... ok
test tests::cli_edge_cases_exit2 ... ok
test terminal_cli ... ok
test tests::cli_rejects_nonfinite_and_huge_hold ... ok
test tests::cli_help_is_flag_token_not_value ... ok
test tests::cli_verbose_flag ... ok
test tests::cli_spec_flags ... ok
test tests::passive_cli_needs_no_loaded_shim ... ok
test tests::poll_timeout_exact_not_capped ... ok
test tests::fps_color_rgba_byte_order ... ok
test render::tests::pill_corners_transparent_center_opaque ... ok
test tests::synthetic_timer_ignores_expired_binder_timers ... ok
test tests::pollhup_on_socketpair_peer_close ... ok
test tests::wake_eventfd_is_valid ... ok
test tests::window_info_profile_table ... ok
test tests::wm_density_prefers_override ... ok
test touch::tests::seqpacket_drag_cancel_and_malformed_input ... ok
test touch::tests::down_after_rotation_validates_against_new_bounds_and_pins_layout ... ok
test layer::identity::tests::reject_damage_and_unbounded_or_inconsistent_trees ... ok
test model::tests::failed_rename_removes_only_our_temp_file ... ok
test model::tests::state_roundtrip_atomic ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok
test layer::tests::worker_discards_history_after_retarget_and_stops_after_denial ... ok

test result: ok. 101 passed; 0 failed; 2 ignored; 0 measured; 0 filtered out; finished in 0.31s

exit=0
cargo test --offline --locked --no-default-features --target-dir target/m6/terminal --target aarch64-linux-android
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 10.23s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 59 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test binder::tests::focused_child_selection ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test fps::fmt_tests::half_up_ties ... ok
test fps::fmt_tests::integer_rounding ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test layer::identity::tests::blast_focus_is_on_child_below_leaf_task ... ok
test layer::identity::tests::a_second_buffer_needs_no_window_metadata_to_be_ambiguous ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test layer::identity::tests::require_unique_identity_and_primary_focus_across_entire_snapshot ... ok
test layer::identity::tests::reject_overlay_system_hidden_or_unfocused_content ... ok
test layer::timing::tests::fence_endpoints_count_latches_across_variable_refresh_once ... ok
test layer::timing::tests::idle_expires_anchor_and_stale_pending_transitions ... ok
test binder::tests::parse_child_tasks_structured ... ok
test layer::identity::tests::exact_name_is_not_identity ... ok
test layer::timing::tests::no_fence_evidence_no_sample_even_at_regular_intervals ... ok
test layer::timing::tests::require_one_complete_well_formed_history ... ok
test layer::tests::bracketed_latency_requires_stable_layer_and_unbroken_evidence ... ok
test layer::timing::tests::replacement_invalid_gaps_and_unstable_fields_cannot_make_endpoints ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test layer::timing::tests::ring_wrap_retains_a_unique_pivot_and_stable_ready_values ... ok
test layer_metric_is_explicit_and_cannot_be_hidden_or_simulated ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::layer_readings_never_cross_layer_or_focus_generations ... ok
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
test terminal_cli ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test layer::identity::tests::reject_damage_and_unbounded_or_inconsistent_trees ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok
test layer::tests::worker_discards_history_after_retarget_and_stops_after_denial ... ok

test result: ok. 57 passed; 0 failed; 2 ignored; 0 measured; 0 filtered out; finished in 0.31s

exit=0
```

</details>

The two ignored Binder fixtures above require a separate process per API and
case. Both ran for SDKs 31 and 32 against the M6d local fixture libraries.

<details>
<summary>Transcript 23 · 82 lines</summary>

```text
python3 -B -S tests/m6d_listener.py
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.12s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
FPS callback unregistered task=7 generation=2
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
FPS callback unregistered task=42 generation=3
live unavailable: addFpsListener denied (READ_FRAME_BUFFER)
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
live unavailable: removeFpsListener denied (READ_FRAME_BUFFER)
live unavailable: FPS registration failed; re-seed in 2s
FPS callback unregistered task=7 generation=1
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
live unavailable: FPS service disconnected
live focus task=7 (stats reset)
FPS callback registered task=7 generation=3; waiting for first sample
FPS callback unregistered task=7 generation=3
M6d native fixture API 31: PASS
test binder::surface_flinger::tests::native_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 58 filtered out; finished in 0.13s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.03s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
M6d death fixture API 31: PASS
test binder::surface_flinger::tests::death_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 58 filtered out; finished in 0.09s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.03s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
FPS callback unregistered task=7 generation=2
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
FPS callback unregistered task=42 generation=3
live unavailable: addFpsListener denied (READ_FRAME_BUFFER)
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
live unavailable: removeFpsListener denied (READ_FRAME_BUFFER)
live unavailable: FPS registration failed; re-seed in 2s
FPS callback unregistered task=7 generation=1
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
live unavailable: FPS service disconnected
live focus task=7 (stats reset)
FPS callback registered task=7 generation=3; waiting for first sample
FPS callback unregistered task=7 generation=3
M6d native fixture API 32: PASS
test binder::surface_flinger::tests::native_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 58 filtered out; finished in 0.02s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.03s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
M6d death fixture API 32: PASS
test binder::surface_flinger::tests::death_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 58 filtered out; finished in 0.05s

exit=0
```

</details>

Release builds, startup and passive checks. SDK 36 must reject the SDK 30
flag before the lock, Binder, a child process or a graphics trial. No SDK 30
graphics adapter is bundled. The terminal executable now also reads the SDK
property, bringing its API 30 import count to 110.

<details>
<summary>Transcript 24 · 64 lines</summary>

```text
./scripts/build.sh --offline
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libgui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libc++.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libutils.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libinput.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libnativewindow.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder_ndk.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/liblog.so
cached libs hash-verified against SHA256SUMS
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 11.97s
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 189/189 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
libfps_draw_v4.so: 70/70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
libfps_qpr2_v4.so: 87/87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/aarch64-linux-android/release/fps-overlay bytes=1281416 sha256=9063d6f2f85b2979119da41862fc78abc901f1bb016c9fb8a25e4db7cf16bb4d
== readelf -d target/m6/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 51K Dec 27 17:50 target/m6/compat
== readelf -d target/m6/qpr2-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 50K Dec 27 17:50 target/m6/qpr2-compat
exit=0
./scripts/build_terminal.sh
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 9.88s
fps-overlay: API 30 checked 110 imports ['LIBBINDER_NDK', 'LIBC'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
terminal build: target/m6/terminal/aarch64-linux-android/release/fps-overlay
exit=0
python3 -B -S tests/m6b_imports.py
API 30: platform helpers=3 public=0 parcelSize=False optionalPoolCheck=False
API 31: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 32: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 33: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 34: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 35: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.1: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.2: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
target/m6/launcher/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/terminal/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 110 imports ['LIBBINDER_NDK', 'LIBC'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS API 30 startup, Binder, zlib and backend lookups; sha256=9063d6f2f85b2979119da41862fc78abc901f1bb016c9fb8a25e4db7cf16bb4d
exit=0
python3 -B -S tests/m6b_passive.py target/m6/aarch64-linux-android/release/fps-overlay target/m6/terminal/aarch64-linux-android/release/fps-overlay
PASS SDK 36: --layer-fps refused without lock, child process or Binder activity
PASS /data/data/com.termux/files/home/fps-overlay/target/m6/aarch64-linux-android/release/fps-overlay: --help, -h, --compat (package read-only), no Binder or graphics activity
PASS SDK 36: --layer-fps refused without lock, child process or Binder activity
PASS /data/data/com.termux/files/home/fps-overlay/target/m6/terminal/aarch64-linux-android/release/fps-overlay: --help, -h, --compat (terminal rejected --compat), no Binder or graphics activity
exit=0
```

</details>

## M6f Android 17 draw trials (2026-12-27)

[Commands](../qualification.md#android-17) ·
[Contracts](../research/graphics.md#android-17).
Local ARM64 Termux checks only. The SDK 36.0 device is a negative control.
No ADB staging, target compositor submissions or display changes. The
M6e package hash and all three embedded backend hashes were preserved.
Commands below include stdout and stderr together, followed by the exit code.

**Build and ELF checks.** The cached SDK 36 libraries serve only as link
fixtures. The 37.0 draw library has two deliberately unresolved strong
imports there (const metadata and callback). QPR2 adds two more (unframed
factory and writer). All four libraries require immediate binding on target.

```text
python3 -B -S scripts/build_android17.py
37.0 factory.so: 49 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=3a14ac077d5d7749ebfcf3b3ca4fbbd2518aca7d889d7d4144d0d8338d934bea
compat-factory: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
37.0 libfps_android17_v4.so: 89 imports, 2 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=1768e0a4b49ff2af33a63d223ab3515fea73a7f4474cd13f6e1104cd98a9b97c
compat-draw: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 14 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 22 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6f target/m6/draw/37.0 manifest sha256=a6d0f3607f8d296ec6bb05aa6875d4dfcca0c80c89533ed55d8c5143eaff9071
37.2 factory.so: 50 imports, 2 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=3c77d24877449d974cca1a56b62097a5b69a415a7d00ae58e9ca566001810ef7
compat-factory: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
37.2 libfps_android17_qpr2_v4.so: 90 imports, 4 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=c99fc5341e847b1f6c68adb1d97bb8ead8f8f0bef61c3ed1c3afd664991aadd7
compat-draw: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 14 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 22 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6f target/m6/draw/37.2 manifest sha256=6807bcd0a1e3b1429684aeda018118281810dc8caa12b0009adf860ad75ba6d0
exit=0
```

**Local native replays.** Real Binder parcels, generated timeline codecs and
pinned TransactionState methods use a fixture outer transaction with empty
input and callback collections. Separate fixtures exercise the production
shim with pinned libgui methods, local buffers and eventfd fences, and test
the public loaders with property and library substitutes. The failed
destructor is a deliberately terminating child. It must exit 71.

```text
python3 -B -S tests/m6f_parcel.py
PASS 37.0 timeline=68 oopr=0 body=172 virtual=172 cycles=2 destroyed=2; fresh IDs, framing, cursor, ownership and rejection paths
PASS 37.0 refused 148-byte SDK 36.1 writer; failed destructor child exit=71
PASS 37.0 native factory gate: SDK/minor, dynamic exports and flag checks
PASS 37.2 timeline=76 oopr=0 body=188 virtual=192 cycles=2 destroyed=2; fresh IDs, framing, cursor, ownership and rejection paths
PASS 37.2 timeline=76 oopr=1 body=192 virtual=196 cycles=2 destroyed=2; fresh IDs, framing, cursor, ownership and rejection paths
PASS 37.2 refused 148-byte SDK 36.1 writer; failed destructor child exit=71
PASS 37.2 native factory gate: SDK/minor, dynamic exports and flag checks
exit=0
python3 -B -S tests/m6f_release.py
PASS 37.0: draw-only shim, display/creation failures, copied callbacks, cache drop, duplicate and stale IDs, delayed fences, timeout and late release
PASS 37.2: draw-only shim, display/creation failures, copied callbacks, cache drop, duplicate and stale IDs, delayed fences, timeout and late release
exit=0
python3 -B -S tests/m6f_loader.py
PASS 37.0 loader: SDK/minor rejection before dlopen, factory success/failure, wrong variant and input rejection, v4 variant=64 show/move/drain
PASS 37.2 loader: SDK/minor rejection before dlopen, factory success/failure, wrong variant and input rejection, v4 variant=128 show/move/drain
exit=0
```

**Passive scans and watched refusals.** Each scanner reads the actual SDK
36.0 exports. Synthetic reports change identity, markers and missing providers
in memory only. They cannot qualify a firmware. The gate also rejects a
missing thread pool starter or a different Binder library build ID.

```text
python3 -B -S tests/m6f_device.py offline
Host: Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys 4096 36.0
37.0 factory.so: 49 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=3a14ac077d5d7749ebfcf3b3ca4fbbd2518aca7d889d7d4144d0d8338d934bea
37.0 libfps_android17_v4.so: 89 imports, 2 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=1768e0a4b49ff2af33a63d223ab3515fea73a7f4474cd13f6e1104cd98a9b97c
PASS passive factory.so: 49 imports, 7 libraries
PASS passive libfps_android17_v4.so: 89 imports, 8 libraries, 2 expected absent
PASS 37.0 SDK 36.0 libgui=fef25475422c7dc24210d3a914952695: base factory + const getId only
PASS 37.0 watched factory, movement, stress and rotation refused SDK 36.0
PASS 37.0 synthetic gate: identity, build IDs, hashes, exports, providers, factory result
37.2 factory.so: 50 imports, 2 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=3c77d24877449d974cca1a56b62097a5b69a415a7d00ae58e9ca566001810ef7
37.2 libfps_android17_qpr2_v4.so: 90 imports, 4 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=c99fc5341e847b1f6c68adb1d97bb8ead8f8f0bef61c3ed1c3afd664991aadd7
PASS passive factory.so: 50 imports, 7 libraries, 2 expected absent
PASS passive libfps_android17_qpr2_v4.so: 90 imports, 8 libraries, 4 expected absent
PASS 37.2 SDK 36.0 libgui=fef25475422c7dc24210d3a914952695: base factory + const getId only
PASS 37.2 watched factory, movement, stress and rotation refused SDK 36.0
PASS 37.2 synthetic gate: identity, build IDs, hashes, exports, providers, factory result
PASS watchdog: success, late failure, SIGKILL, 3 s timeout after EOF and reaping
exit=0
```

**Release regression.** The API 30 launcher still contains variants 1, 2 and 4.

```text
./scripts/build.sh --offline
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libgui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libc++.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libutils.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libinput.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libnativewindow.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder_ndk.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/liblog.so
cached libs hash-verified against SHA256SUMS
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 7.49s
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 189/189 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
libfps_draw_v4.so: 70/70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
libfps_qpr2_v4.so: 87/87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/aarch64-linux-android/release/fps-overlay bytes=1281416 sha256=9063d6f2f85b2979119da41862fc78abc901f1bb016c9fb8a25e4db7cf16bb4d
== readelf -d target/m6/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 51K Dec 27 18:09 target/m6/compat
== readelf -d target/m6/qpr2-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 50K Dec 27 18:09 target/m6/qpr2-compat
exit=0
python3 -B -S tests/m6b_imports.py
API 30: platform helpers=3 public=0 parcelSize=False optionalPoolCheck=False
API 31: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 32: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 33: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 34: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 35: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.1: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.2: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
target/m6/launcher/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/terminal/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 110 imports ['LIBBINDER_NDK', 'LIBC'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS API 30 startup, Binder, zlib and backend lookups; sha256=9063d6f2f85b2979119da41862fc78abc901f1bb016c9fb8a25e4db7cf16bb4d
exit=0
```

## M6g Android 11–12L draw trials (2026-12-27)

Offline on the Infinix SDK 36.0 ARM64 Termux host. The [three adapters](../qualification.md#android-11-through-12l)
are isolated candidates. Header and source replays run selected platform
methods with local Binder, fake buffers, transactions, fences, commands and
snapshots as appropriate. Only the passive scans and **wrong-SDK refusals**
exercise the built candidates' trial packages against this host. No ADB,
rotation changes or matching Android 11, 12 or 12L device tests ran here.
The factory, display, release and observer assumptions still require live
qualification on each firmware. See [ABI notes](../research/graphics.md#android-11-through-12l).

The API 30 guard was rebuilt after the three-way build to use the Android 11
rotation command. The last SDK 30 manifest below supersedes the first one.
Commands include combined stdout/stderr and exit status.

<details>
<summary>Transcript 25 · 116 lines</summary>

```text
python3 -B -S scripts/build_legacy.py
30 factory.so: 42 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=036740eeff5451466a2fe2db5aaef6a33859b2942bf1f89b83e8902e32d7234d
compat-factory: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
30 libfps_android11_v4.so: 114 imports, 7 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=9cac88da37e311b1aa2e4c798667ceab65be281bf834ab7d2b2fb30fd3de6e23
compat-draw: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 15 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6g target/m6/draw/30 manifest sha256=739d9a26b8aabd2a211e344c7ffd62743ef2f594fba7575794242c196ac30453
31 factory.so: 47 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=b3af37bd16edcaf4255b528bcb44dc58e63f25e28cb8a99704103d762b5b17b8
compat-factory: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
31 libfps_android12_v4.so: 119 imports, 6 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=b2f7d512e9b55efbdafaf9c3c2a1b0fadd68a8ef2a3d35c24d6014b8dbb41e54
compat-draw: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 15 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6g target/m6/draw/31 manifest sha256=cceefc73defa652008635c64d0847b90b008d1bc123d4594707c145774590299
32 factory.so: 47 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=edb01dfdd9f2ff5665176e906d548ac1c20fa15e09a14854b628b0b47a81c4c4
compat-factory: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
32 libfps_android12l_v4.so: 120 imports, 7 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=9a20167dfc399dae2c8cadc152b0a610859212f3276a2cd60ebe75e415baaf02
compat-draw: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 15 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6g target/m6/draw/32 manifest sha256=97f838e80c671a4e24c6879a66241614c3406c69fa9dddcb27d450782cca6fb1
exit=0
python3 -B -S scripts/build_legacy.py --sdk 30
30 factory.so: 42 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=036740eeff5451466a2fe2db5aaef6a33859b2942bf1f89b83e8902e32d7234d
compat-factory: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
30 libfps_android11_v4.so: 114 imports, 7 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=9cac88da37e311b1aa2e4c798667ceab65be281bf834ab7d2b2fb30fd3de6e23
compat-draw: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 15 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6g target/m6/draw/30 manifest sha256=1c8e6e86ff62e739b1d31260c0debd0f02bfd1cfb244b5254d82f7c1cd188998
exit=0
python3 -B -S tests/m6g_parcel.py
PASS SDK 30 pinned methods, 52-byte round trip, two virtual deletions and rejection paths
PASS SDK 30 version checks, all eight export markers and isolated terminal failures
PASS SDK 31 pinned methods, 96-byte round trip, two virtual deletions and rejection paths
PASS SDK 31 version checks, all eight export markers and isolated terminal failures
PASS SDK 32 pinned methods, 96-byte round trip, two virtual deletions and rejection paths
PASS SDK 32 version checks, all eight export markers and isolated terminal failures
exit=0
python3 -B -S tests/m6g_release.py
PASS SDK 30: pinned release and completion routing, skipped and stale frames, delayed fences, single-use replacement, invalid proof, timeout and late delivery
PASS SDK 31: pinned release and completion routing, skipped and stale frames, delayed fences, single-use replacement, invalid proof, timeout and late delivery
PASS SDK 32: pinned release and completion routing, skipped and stale frames, delayed fences, single-use replacement, invalid proof, timeout and late delivery
exit=0
python3 -B -S tests/m6g_draw.py
PASS SDK 30: draw ABI, root, display, padded writes, lock retry, retirement, movement, transparent replacement and observed cleanup
PASS SDK 31: draw ABI, root, display, padded writes, lock retry, retirement, movement, transparent replacement and observed cleanup
PASS SDK 32: draw ABI, root, display, padded writes, lock retry, retirement, movement, transparent replacement and observed cleanup
exit=0
python3 -B -S tests/m6g_observe.py --sources
PASS M6g Layer and InputDispatcher source pins and dump fields
PASS M6g observer SDK 30–32 layer names, child collisions, ownership, channel absence, cycle changes and removal
exit=0
python3 -B -S tests/m6g_rotation_sources.py
PASS M6g rotation SDK 30 default display writes and SDK 31/32 policy readback
exit=0
python3 -B -S tests/m6g_rotation.py
PASS M5t guard: lock/free restoration, child failure, restore failure, SIGHUP and restore-only retry
PASS M5t restored: ('1', '3')
PASS SDK 30 rotation: setters, saved settings, retry, failed restoration and no policy writes
exit=0
python3 -B -S tests/m6g_loader.py
PASS SDK 30 variant 256 pre-load SDK/minor checks on four runners, factory and DSO failures, v4 checks, movement, 20 stress cycles and rotation
PASS SDK 31 variant 512 pre-load SDK/minor checks on four runners, factory and DSO failures, v4 checks, movement, 20 stress cycles and rotation
PASS SDK 32 variant 1024 pre-load SDK/minor checks on four runners, factory and DSO failures, v4 checks, movement, 20 stress cycles and rotation
exit=0
python3 -B -S tests/m6g_device.py offline
Host: Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys 4096 36.0
30 factory.so: 42 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=036740eeff5451466a2fe2db5aaef6a33859b2942bf1f89b83e8902e32d7234d
30 libfps_android11_v4.so: 114 imports, 7 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=9cac88da37e311b1aa2e4c798667ceab65be281bf834ab7d2b2fb30fd3de6e23
PASS passive factory.so: 42 imports, 5 libraries
PASS passive libfps_android11_v4.so: 114 imports, 7 libraries, 7 expected absent
PASS 30 SDK 36.0 libgui=fef25475422c7dc24210d3a914952695: base factory + const getId + apply(bool,bool) only
PASS 30 watched factory, movement, stress and rotation refused SDK 36.0
PASS 30 synthetic gate: identity, build IDs, hashes, exports, providers, factory result
31 factory.so: 47 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=b3af37bd16edcaf4255b528bcb44dc58e63f25e28cb8a99704103d762b5b17b8
31 libfps_android12_v4.so: 119 imports, 6 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=b2f7d512e9b55efbdafaf9c3c2a1b0fadd68a8ef2a3d35c24d6014b8dbb41e54
PASS passive factory.so: 47 imports, 6 libraries
PASS passive libfps_android12_v4.so: 119 imports, 7 libraries, 6 expected absent
PASS 31 SDK 36.0 libgui=fef25475422c7dc24210d3a914952695: base factory + const getId + apply(bool,bool) only
PASS 31 watched factory, movement, stress and rotation refused SDK 36.0
PASS 31 synthetic gate: identity, build IDs, hashes, exports, providers, factory result
32 factory.so: 47 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=edb01dfdd9f2ff5665176e906d548ac1c20fa15e09a14854b628b0b47a81c4c4
32 libfps_android12l_v4.so: 120 imports, 7 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=9a20167dfc399dae2c8cadc152b0a610859212f3276a2cd60ebe75e415baaf02
PASS passive factory.so: 47 imports, 6 libraries
PASS passive libfps_android12l_v4.so: 120 imports, 7 libraries, 7 expected absent
PASS 32 SDK 36.0 libgui=fef25475422c7dc24210d3a914952695: base factory + const getId + apply(bool,bool) only
PASS 32 watched factory, movement, stress and rotation refused SDK 36.0
PASS 32 synthetic gate: identity, build IDs, hashes, exports, providers, factory result
PASS watchdog: success, late failure, SIGKILL, 3 s timeout after EOF and reaping
exit=0
```

</details>

Shared runner, observer, release and launcher regressions. Both Android 17
manifest hashes match M6f. The packaged launcher hash matches M6e.

<details>
<summary>Transcript 26 · 144 lines</summary>

```text
clang++ -std=c++20 -Wall -Wextra -Werror -Ishim tests/release_slots.cpp -o target/release-slots
exit=0
target/release-slots
PASS reservation cancellation, retirement, handoff, invalid indices, delayed fence, dropped frame, duplicate/stale releases, late callback, HUP and invalid fd
exit=0
clang++ -std=c++20 -Wall -Wextra -Werror -Ishim tests/m5p_observer.cpp -o target/m6/m5p-observer
exit=0
target/m6/m5p-observer
PASS SDK 33 removal observer: exact layer ID, strict lists, overflow, timeouts and child cleanup
exit=0
python3 -B tests/m5r_device.py offline
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS M5r gate: firmware, DSO hash, active factory, library build IDs and stale evidence
PASS M5r observer: exact layer ID, owner, empty region, channel absence and removal
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
PASS watchdog: success, late failure, SIGKILL, 30 s timeout after EOF and reaping
PASS native draw fixture: pixels, move, API rejection, portrait gate, EOF, skip, failed present/move/drain, exactly one checked teardown per layer
PASS M5r handshake: ordered barriers, partial/trailing replies and failure after drain
PASS m5r offline watchdog=30s sha256: {'watch': '407dbc4fa4bafd1b18557b4e5f421ddd98617f5e8f1fa55e9fbdb661bdabdef1', 'trial': '4f8a158dc509a96f2022670959cbe15debd5024d57a8246694012eaa3d318f69'}
exit=0
python3 -B tests/m5r_device.py offline --stress
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS M5r gate: firmware, DSO hash, active factory, library build IDs and stale evidence
PASS M5r observer: exact layer ID, owner, empty region, channel absence and removal
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
PASS M5s resources: PID, PSS retry, warmup, incomplete samples and FD/PSS limits
PASS M5s handshake: 20 cycles, identity, counts, drain order, missing/partial/extra replies, abort and late exit
PASS watchdog: success, late failure, SIGKILL, 3 s timeout after EOF and reaping
PASS M5s native: 1200 accepted, 30 retries, 20 checked drains, EOF, failed present, final drain failure and persistent skips bounded
PASS m5s offline watchdog=120s sha256: {'watch': '3084f6116c79a8d29d729d72f6280c0c178ff2891c35c9b0631ba491977e19a0', 'trial': '202abc826a5fca5276a7de8d09297a6885d5260365bc894d6ae81f5c9de74c22'}
exit=0
python3 -B tests/m5r_device.py offline --rotation
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS M5r gate: firmware, DSO hash, active factory, library build IDs and stale evidence
PASS M5r observer: exact layer ID, owner, empty region, channel absence and removal
PASS M5r/M5t pixels: colors, movement, landscape, stale/partial layers, removal and screenshot errors
PASS M5t guard: lock/free restoration, child failure, restore failure, SIGHUP and restore-only retry
PASS M5t settings: validated snapshot, retry after mismatch and failure on missing restoration
PASS M5t handshake: rotation order, orientation, dimensions, position, abort, drain and late exit
PASS watchdog: success, late failure, SIGKILL, 3 s timeout after EOF and reaping
PASS M5t native: single submit, two moves, stale samples, wrong orientation/size, display/move failures, abort, EOF, failed drain and bounded rotation timeout
PASS m5t offline watchdog=60s sha256: {'watch': '91c0f75b6130eb1fbed2ae13007c2f145a0f30f9d328b45ebba70863591e12b6', 'trial': '1c73cf72200101dc8d7c586aa3c0aabeb9d88a4c0073972f1f649e4b6c579f5a', 'guard.sh': '8523917e9ad5f48808892c659854bb8c232440ac725730fd7973f78f69ca447d'}
exit=0
python3 -B -S scripts/build_android17.py
37.0 factory.so: 49 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=3a14ac077d5d7749ebfcf3b3ca4fbbd2518aca7d889d7d4144d0d8338d934bea
compat-factory: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
37.0 libfps_android17_v4.so: 89 imports, 2 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=1768e0a4b49ff2af33a63d223ab3515fea73a7f4474cd13f6e1104cd98a9b97c
compat-draw: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 14 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 22 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6f target/m6/draw/37.0 manifest sha256=a6d0f3607f8d296ec6bb05aa6875d4dfcca0c80c89533ed55d8c5143eaff9071
37.2 factory.so: 50 imports, 2 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=3c77d24877449d974cca1a56b62097a5b69a415a7d00ae58e9ca566001810ef7
compat-factory: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
37.2 libfps_android17_qpr2_v4.so: 90 imports, 4 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=c99fc5341e847b1f6c68adb1d97bb8ead8f8f0bef61c3ed1c3afd664991aadd7
compat-draw: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 14 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 22 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6f target/m6/draw/37.2 manifest sha256=6807bcd0a1e3b1429684aeda018118281810dc8caa12b0009adf860ad75ba6d0
exit=0
python3 -B -S tests/m6f_loader.py
PASS 37.0 loader: SDK/minor rejection before dlopen, factory success/failure, wrong variant and input rejection, v4 variant=64 show/move/drain
PASS 37.2 loader: SDK/minor rejection before dlopen, factory success/failure, wrong variant and input rejection, v4 variant=128 show/move/drain
exit=0
python3 -B -S tests/m6f_device.py offline
Host: Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys 4096 36.0
37.0 factory.so: 49 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=3a14ac077d5d7749ebfcf3b3ca4fbbd2518aca7d889d7d4144d0d8338d934bea
37.0 libfps_android17_v4.so: 89 imports, 2 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=1768e0a4b49ff2af33a63d223ab3515fea73a7f4474cd13f6e1104cd98a9b97c
PASS passive factory.so: 49 imports, 7 libraries
PASS passive libfps_android17_v4.so: 89 imports, 8 libraries, 2 expected absent
PASS 37.0 SDK 36.0 libgui=fef25475422c7dc24210d3a914952695: base factory + const getId only
PASS 37.0 watched factory, movement, stress and rotation refused SDK 36.0
PASS 37.0 synthetic gate: identity, build IDs, hashes, exports, providers, factory result
37.2 factory.so: 50 imports, 2 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=3c77d24877449d974cca1a56b62097a5b69a415a7d00ae58e9ca566001810ef7
37.2 libfps_android17_qpr2_v4.so: 90 imports, 4 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=c99fc5341e847b1f6c68adb1d97bb8ead8f8f0bef61c3ed1c3afd664991aadd7
PASS passive factory.so: 50 imports, 7 libraries, 2 expected absent
PASS passive libfps_android17_qpr2_v4.so: 90 imports, 8 libraries, 4 expected absent
PASS 37.2 SDK 36.0 libgui=fef25475422c7dc24210d3a914952695: base factory + const getId only
PASS 37.2 watched factory, movement, stress and rotation refused SDK 36.0
PASS 37.2 synthetic gate: identity, build IDs, hashes, exports, providers, factory result
PASS watchdog: success, late failure, SIGKILL, 3 s timeout after EOF and reaping
exit=0
./scripts/build.sh --offline
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libgui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libc++.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libutils.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libinput.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libnativewindow.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder_ndk.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/liblog.so
cached libs hash-verified against SHA256SUMS
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 9.76s
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 189/189 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
libfps_draw_v4.so: 70/70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
libfps_qpr2_v4.so: 87/87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/aarch64-linux-android/release/fps-overlay bytes=1281416 sha256=9063d6f2f85b2979119da41862fc78abc901f1bb016c9fb8a25e4db7cf16bb4d
== readelf -d target/m6/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 51K Dec 27 18:47 target/m6/compat
== readelf -d target/m6/qpr2-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 50K Dec 27 18:47 target/m6/qpr2-compat
exit=0
python3 -B -S tests/m6b_imports.py
API 30: platform helpers=3 public=0 parcelSize=False optionalPoolCheck=False
API 31: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 32: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 33: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 34: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 35: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.1: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.2: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
target/m6/launcher/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/terminal/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 110 imports ['LIBBINDER_NDK', 'LIBC'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS API 30 startup, Binder, zlib and backend lookups; sha256=9063d6f2f85b2979119da41862fc78abc901f1bb016c9fb8a25e4db7cf16bb4d
exit=0
```

</details>

## M6h native touch adapters (2026-12-27)

The [source candidates](../research/input.md#replay-and-device-checks) passed
local channel and window replay on the ARM64 SDK 36.0 host. The SDK 30
nested application implementation is cached at `cache/m6h/30/libs/input/InputApplication.cpp`;
use `tests/m6h_window.py --fetch` for a missing pin. The channel tests use
local Binder endpoints. No additional device or wire layout is qualified.

<details>
<summary>Transcript 27 · 221 lines</summary>

```text
python3 -B -S tests/m6h_channel.py
PASS SDK 30 register 2/3 suffix: local Parcel, sockets, denials, failure and cleanup checks
PASS SDK 31 custom 2/3 suffix: local Parcel, sockets, denials, failure and cleanup checks
PASS SDK 32 custom 1/2 suffix: local Parcel, sockets, denials, failure and cleanup checks
PASS SDK 33 custom 1/2 suffix: local Parcel, sockets, denials, failure and cleanup checks
PASS SDK 34 custom 1/2 suffix: local Parcel, sockets, denials, failure and cleanup checks
PASS SDK 35 Core 1/2 suffix: local Parcel, sockets, denials, failure and cleanup checks
PASS SDK 36.0 Core 1/2 direct: local Parcel, sockets, denials, failure and cleanup checks
PASS SDK 36.1 Core 1/2 direct: local Parcel, sockets, denials, failure and cleanup checks
PASS SDK 37.0 Core 1/2 direct: local Parcel, sockets, denials, failure and cleanup checks
PASS SDK 37.2 Core 1/2 direct: local Parcel, sockets, denials, failure and cleanup checks
exit=0
python3 -B -S tests/m6h_window.py
PASS 30   info=288 handle=0 offsets=0/200 local-active=240
PASS 31   info=384 handle=400 offsets=16/260 local-active=336
PASS 32   info=392 handle=408 offsets=16/268 local-active=368
PASS 33   info=376 handle=392 offsets=16/244 local-active=336
PASS 34   info=376 handle=392 offsets=16/244 local-active=360
PASS 35   info=392 handle=408 offsets=16/252 local-active=372
PASS 36.0 info=432 handle=448 offsets=16/292 local-active=376
PASS 36.1 info=432 handle=448 offsets=16/292 local-active=376
PASS 37.0 info=432 handle=448 offsets=16/292 local-active=376
PASS 37.2 info=544 handle=560 offsets=16/304 local-active=408
exit=0
rustfmt --edition 2021 --check src/input.rs src/dispatcher.rs src/backend.rs src/touch.rs
exit=0
cargo test --offline -j 1
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 5.05s
     Running unittests src/main.rs (target/debug/deps/fps_overlay-7e844f2cfe54fa3b)

running 113 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test backend::tests::qualification_is_exact_and_experiments_stop_at_sdk_boundary ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test binder::tests::parse_child_tasks_structured ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test dispatcher::tests::removal_distinguishes_other_identifiers_from_renamed_layers ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test dispatcher::tests::versioned_dispatcher_requires_both_live_lists_and_one_exact_owner ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test fps::fmt_tests::half_up_ties ... ok
test fps::fmt_tests::integer_rounding ... ok
test input::replay::do_not_guess_the_wire_or_change_bases_mid_gesture ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test input::replay::dispatch_and_consumer_message_contracts ... ok
test input::tests::ack_layout ... ok
test input::tests::ack_queue_retains_packets_until_whole_send_succeeds ... ok
test input::replay::motion_lengths_counts_and_actions ... ok
test input::replay::malformed_secondary_pointer_cannot_pin_a_layout ... ok
test input::tests::ack_queue_survives_real_seqpacket_backpressure ... ok
test input::replay::both_finished_formats_survive_short_writes ... ok
test input::tests::golden_portrait ... ok
test input::tests::aosp_pointer_base_168 ... ok
test input::tests::backpressure_cannot_extend_deadline_or_grow_queue ... ok
test input::tests::golden_reverse_landscape ... ok
test input::tests::rejects_duplicate_ids_and_unsupported_fixed_body ... ok
test input::tests::rejects_incomplete_records_and_invalid_pointer_counts ... ok
test input::tests::golden_landscape ... ok
test input::tests::multi_pointer_selection ... ok
test input::replay::raw_rotations_follow_the_selected_wire ... ok
test input::tests::validate_every_pointer_and_action_on_both_layouts ... ok
test input::tests::rejects_truncated_and_nonmotion ... ok
test layer::identity::tests::a_second_buffer_needs_no_window_metadata_to_be_ambiguous ... ok
test layer::identity::tests::blast_focus_is_on_child_below_leaf_task ... ok
test layer::identity::tests::exact_name_is_not_identity ... ok
test layer::identity::tests::require_unique_identity_and_primary_focus_across_entire_snapshot ... ok
test layer::identity::tests::reject_overlay_system_hidden_or_unfocused_content ... ok
test layer::timing::tests::fence_endpoints_count_latches_across_variable_refresh_once ... ok
test input::tests::rejects_nonfinite_coords ... ok
test layer::tests::bracketed_latency_requires_stable_layer_and_unbroken_evidence ... ok
test layer::timing::tests::idle_expires_anchor_and_stale_pending_transitions ... ok
test layer::timing::tests::no_fence_evidence_no_sample_even_at_regular_intervals ... ok
test layer::timing::tests::ring_wrap_retains_a_unique_pivot_and_stable_ready_values ... ok
test dispatcher::tests::require_one_matching_window_and_responsive_channel ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test layer::timing::tests::replacement_invalid_gaps_and_unstable_fields_cannot_make_endpoints ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test layer::timing::tests::require_one_complete_well_formed_history ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test live::tests::layer_readings_never_cross_layer_or_focus_generations ... ok
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
test layer_metric_is_explicit_and_cannot_be_hidden_or_simulated ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
test model::tests::clamp_edges ... ok
test model::tests::rotation_recovers_overlay_without_a_touch ... ok
test model::tests::nonfinite_state_rejected_and_clamped ... ok
test model::tests::slop_boundary ... ok
test model::tests::tap_without_drag ... ok
test model::tests::multi_pointer_active_only ... ok
test render::tests::circle_corners_transparent_center_opaque ... ok
test render::tests::premultiplied_alpha_scales_rgb ... ok
test terminal_cli ... ok
test render::tests::pill_corners_transparent_center_opaque ... ok
test tests::cli_edge_cases_exit2 ... ok
test tests::cli_help_is_flag_token_not_value ... ok
test tests::cli_rejects_nonfinite_and_huge_hold ... ok
test tests::cli_spec_flags ... ok
test tests::cli_verbose_flag ... ok
test tests::passive_cli_needs_no_loaded_shim ... ok
test tests::poll_timeout_exact_not_capped ... ok
test tests::pollhup_on_socketpair_peer_close ... ok
test tests::fps_color_rgba_byte_order ... ok
test tests::synthetic_timer_ignores_expired_binder_timers ... ok
test tests::wake_eventfd_is_valid ... ok
test tests::window_info_profile_table ... ok
test tests::wm_density_prefers_override ... ok
test touch::tests::down_after_rotation_validates_against_new_bounds_and_pins_layout ... ok
test touch::tests::all_wires_keep_reply_order_and_receipt_time_across_backpressure ... ok
test touch::tests::mouse_and_pen_hover_neither_break_a_drag_nor_choose_its_layout ... ok
test touch::tests::seqpacket_drag_cancel_and_malformed_input ... ok
test model::tests::slop_diagonal_exact ... ok
test touch::tests::timeline_gets_no_reply_and_invalid_dispatch_cancels_drag ... ok
test model::tests::failed_rename_removes_only_our_temp_file ... ok
test model::tests::state_roundtrip_atomic ... ok
test layer::identity::tests::reject_damage_and_unbounded_or_inconsistent_trees ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok
test layer::tests::worker_discards_history_after_retarget_and_stops_after_denial ... ok

test result: ok. 111 passed; 0 failed; 2 ignored; 0 measured; 0 filtered out; finished in 0.33s

exit=0
cargo test --offline -j 1 --no-default-features --target-dir target/terminal
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 10.65s
     Running unittests src/main.rs (target/terminal/debug/deps/fps_overlay-aded842a6adcb87e)

running 59 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::tests::focused_child_selection ... ok
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test binder::tests::parse_child_tasks_structured ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test fps::fmt_tests::half_up_ties ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test fps::fmt_tests::integer_rounding ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test layer::identity::tests::blast_focus_is_on_child_below_leaf_task ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test layer::identity::tests::exact_name_is_not_identity ... ok
test layer::identity::tests::reject_overlay_system_hidden_or_unfocused_content ... ok
test layer::tests::bracketed_latency_requires_stable_layer_and_unbroken_evidence ... ok
test layer::identity::tests::require_unique_identity_and_primary_focus_across_entire_snapshot ... ok
test layer::timing::tests::idle_expires_anchor_and_stale_pending_transitions ... ok
test layer::identity::tests::a_second_buffer_needs_no_window_metadata_to_be_ambiguous ... ok
test layer::timing::tests::no_fence_evidence_no_sample_even_at_regular_intervals ... ok
test layer::timing::tests::require_one_complete_well_formed_history ... ok
test layer::timing::tests::fence_endpoints_count_latches_across_variable_refresh_once ... ok
test layer_metric_is_explicit_and_cannot_be_hidden_or_simulated ... ok
test layer::timing::tests::ring_wrap_retains_a_unique_pivot_and_stable_ready_values ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
test layer::timing::tests::replacement_invalid_gaps_and_unstable_fields_cannot_make_endpoints ... ok
test live::tests::layer_readings_never_cross_layer_or_focus_generations ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test terminal_cli ... ok
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test layer::identity::tests::reject_damage_and_unbounded_or_inconsistent_trees ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok
test layer::tests::worker_discards_history_after_retarget_and_stops_after_denial ... ok

test result: ok. 57 passed; 0 failed; 2 ignored; 0 measured; 0 filtered out; finished in 0.28s

exit=0
```

</details>

The two ignored tests in each cargo run need the separate M6d listener
fixture. The build below keeps the three release backends. The matrix
checks each isolated draw ELF as well, including weak imports, and uses
the SDK 36.0 full backend as the positive control.

<details>
<summary>Transcript 28 · 63 lines</summary>

```text
./scripts/build.sh --offline
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libgui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libc++.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libutils.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libinput.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libnativewindow.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder_ndk.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/liblog.so
cached libs hash-verified against SHA256SUMS
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 9.21s
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 189/189 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
libfps_draw_v4.so: 70/70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
libfps_qpr2_v4.so: 87/87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/aarch64-linux-android/release/fps-overlay bytes=1281416 sha256=58dfba516646729f30017778429a4601c56a7794ec1a4317d78afc346c8bf692
== readelf -d target/m6/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 51K Dec 27 19:21 target/m6/compat
== readelf -d target/m6/qpr2-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 50K Dec 27 19:21 target/m6/qpr2-compat
exit=0
python3 -B -S tests/m6b_imports.py
API 30: platform helpers=3 public=0 parcelSize=False optionalPoolCheck=False
API 31: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 32: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 33: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 34: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 35: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.1: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.2: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
target/m6/launcher/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/terminal/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 110 imports ['LIBBINDER_NDK', 'LIBC'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay: API 30 checked 121 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS API 30 startup, Binder, zlib and backend lookups; sha256=58dfba516646729f30017778429a4601c56a7794ec1a4317d78afc346c8bf692
exit=0
python3 -B -S tests/m6h_matrix.py
PASS ARM64 InputMessage offsets, lengths and strides: 10 revisions
30   libfps_android11_v4.so: input=False sha256=9cac88da37e311b1aa2e4c798667ceab65be281bf834ab7d2b2fb30fd3de6e23
31   libfps_android12_v4.so: input=False sha256=b2f7d512e9b55efbdafaf9c3c2a1b0fadd68a8ef2a3d35c24d6014b8dbb41e54
32   libfps_android12l_v4.so: input=False sha256=9a20167dfc399dae2c8cadc152b0a610859212f3276a2cd60ebe75e415baaf02
33   libfps_android13_v4.so: input=False sha256=4df6c605d71c6c19e9a25b87b0378e28b072c092720460786d54c6e3f3c016bd
34   libfps_android14_v4.so: input=False sha256=d06fa3d62a3784d85790ef77ba38c00546781df07aad07a4c4f8305bc683f2b1
35   libfps_android15_v4.so: input=False sha256=0fa53a8eeedab8eac9cc64a0927d11047bd7792b4ba2e8fe7bddc16701878817
36.0 libfps_draw_v4.so: input=False sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
36.1 libfps_qpr2_v4.so: input=False sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
37.0 libfps_android17_v4.so: input=False sha256=1768e0a4b49ff2af33a63d223ab3515fea73a7f4474cd13f6e1104cd98a9b97c
37.2 libfps_android17_qpr2_v4.so: input=False sha256=c99fc5341e847b1f6c68adb1d97bb8ead8f8f0bef61c3ed1c3afd664991aadd7
36.0 libfps_full_v4.so: input=True sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
PASS draw-only imports and SDK 36.0 full positive control
exit=0
```

</details>

**Infinix control.** Short synthetic run as shell, including the transparent
full probe's first frame, attach, move and removal gates, followed by the
visible pill and final teardown. No gesture injection, application switch,
rotation or live FPS check. No OPPO rerun.

```text
python3 -B -S - <<'PY'
import re, subprocess, time
binary = 'target/m6/aarch64-linux-android/release/fps-overlay'
def adb(*args):
    return subprocess.check_output(['adb', '-s', 'emulator-5554', *args], text=True, timeout=15).strip()
def shell(*args):
    return adb('shell', *args)
def clear():
    return all(not re.search('fps_probe_|fps_overlay', shell('dumpsys', *args))
               for args in [('input',), ('SurfaceFlinger', '--list')])
fp = shell('getprop', 'ro.build.fingerprint')
print(fp, flush=True)
assert fp == 'Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys'
assert shell('id', '-u') == '2000' and clear()
d = shell('mktemp', '-d', '/data/local/tmp/fps-m6h.XXXXXXXX')
assert re.fullmatch(r'/data/local/tmp/fps-m6h\.[a-zA-Z0-9]{8}', d)
try:
    exe = d + '/fps-overlay'
    print(adb('push', binary, exe))
    shell('chmod', '700', exe)
    print(shell('sha256sum', exe))
    log = shell(exe, '--synthetic', '--verbose', '--stats', '--hold-secs', '2')
    print(log, flush=True)
    assert 'backend=full abi=4' in log and 'dispatcher=verified' in log
    assert 'exiting cleanly' in log and 'WARN draw-only' not in log
finally:
    shell('rm', '-f', d + '/fps-overlay')
    shell('rmdir', d)
    time.sleep(0.25)
    assert clear()
    print('PASS no staged directory, dispatcher or SurfaceFlinger targets left')
PY
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
target/m6/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 99.4 MB/s (1281416 bytes in 0.012s)

58dfba516646729f30017778429a4601c56a7794ec1a4317d78afc346c8bf692  /data/local/tmp/fps-m6h.VCRDCYfp/fps-overlay
probe backend=full pid=9511 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=9508 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
loop done presented=4 skipped=0 wakeups=3
exiting cleanly pos=(40,300)
PASS no staged directory, dispatcher or SurfaceFlinger targets left
exit=0
```

## M6i runtime capability selection (2026-12-27)

The final three-module ARM64 build has SHA-256
`af1e0f983460001d4ccee89914343dc0003b0ea56e260a3817494b69670474de`.
The two Rust suites passed 119 and 60 tests. The two ignored listener
fixtures in each suite ran separately on the local API 31/32 fixtures.
The ELF tests read a temporary copy of the M5h link fixture and API 36 NDK
libc/libdl stubs with fixture IDs. They do not load the modified libraries.
The registry tests use inert libraries for the native-only check. The
probe tests run real children, including cancellation, a signal, a timeout,
malformed replies, an inherited pipe writer and missing reap evidence.

Commands below are from the repository root, with captured output and
exit codes. The passive trace accounts for the NDK Binder library's startup
dependencies. It checks each read-only package mapping against the payload
index and rejects Binder IO, child creation, the lock, input/graphics loads
and executable mappings of the inspected libraries.

<details>
<summary>Transcript 29 · 415 lines</summary>

```text
cargo test --offline -j 1
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 8.64s
     Running unittests src/main.rs (target/debug/deps/fps_overlay-7e844f2cfe54fa3b)

running 121 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test backend::tests::qualification_is_exact_and_experiments_stop_at_sdk_boundary ... ok
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test backend::probe::tests::unknown_exit_status_stops_selection ... ok
test binder::tests::parse_child_tasks_structured ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test dispatcher::tests::removal_distinguishes_other_identifiers_from_renamed_layers ... ok
test dispatcher::tests::versioned_dispatcher_requires_both_live_lists_and_one_exact_owner ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test fps::fmt_tests::half_up_ties ... ok
test fps::fmt_tests::integer_rounding ... ok
test input::replay::both_finished_formats_survive_short_writes ... ok
test input::replay::dispatch_and_consumer_message_contracts ... ok
test input::replay::do_not_guess_the_wire_or_change_bases_mid_gesture ... ok
test backend::probe::tests::an_open_writer_cannot_block_or_certify_a_reply_after_exit ... ok
test input::replay::malformed_secondary_pointer_cannot_pin_a_layout ... ok
test input::replay::raw_rotations_follow_the_selected_wire ... ok
test input::tests::ack_layout ... ok
test input::replay::motion_lengths_counts_and_actions ... ok
test input::tests::ack_queue_retains_packets_until_whole_send_succeeds ... ok
test input::tests::aosp_pointer_base_168 ... ok
test input::tests::ack_queue_survives_real_seqpacket_backpressure ... ok
test input::tests::golden_landscape ... ok
test input::tests::golden_portrait ... ok
test input::tests::golden_reverse_landscape ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test input::tests::backpressure_cannot_extend_deadline_or_grow_queue ... ok
test input::tests::multi_pointer_selection ... ok
test input::tests::rejects_duplicate_ids_and_unsupported_fixed_body ... ok
test input::tests::rejects_nonfinite_coords ... ok
test input::tests::rejects_incomplete_records_and_invalid_pointer_counts ... ok
test input::tests::rejects_truncated_and_nonmotion ... ok
test layer::identity::tests::a_second_buffer_needs_no_window_metadata_to_be_ambiguous ... ok
test layer::identity::tests::blast_focus_is_on_child_below_leaf_task ... ok
test input::tests::validate_every_pointer_and_action_on_both_layouts ... ok
test layer::identity::tests::exact_name_is_not_identity ... ok
test layer::identity::tests::reject_overlay_system_hidden_or_unfocused_content ... ok
test layer::tests::bracketed_latency_requires_stable_layer_and_unbroken_evidence ... ok
test layer::identity::tests::require_unique_identity_and_primary_focus_across_entire_snapshot ... ok
test layer::timing::tests::fence_endpoints_count_latches_across_variable_refresh_once ... ok
test layer::timing::tests::idle_expires_anchor_and_stale_pending_transitions ... ok
test layer::timing::tests::no_fence_evidence_no_sample_even_at_regular_intervals ... ok
test dispatcher::tests::require_one_matching_window_and_responsive_channel ... ok
test layer::timing::tests::replacement_invalid_gaps_and_unstable_fields_cannot_make_endpoints ... ok
test layer::timing::tests::require_one_complete_well_formed_history ... ok
test layer::timing::tests::ring_wrap_retains_a_unique_pivot_and_stable_ready_values ... ok
test layer_metric_is_explicit_and_cannot_be_hidden_or_simulated ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test live::tests::layer_readings_never_cross_layer_or_focus_generations ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
test live::tests::measurement_requires_both_focus_and_a_current_sample ... ok
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
test live::tests::unavailable_and_unbundled_sources_do_not_start_a_live_session ... ok
test model::tests::clamp_edges ... ok
test model::tests::multi_pointer_active_only ... ok
test model::tests::nonfinite_state_rejected_and_clamped ... ok
test model::tests::rotation_recovers_overlay_without_a_touch ... ok
test model::tests::slop_boundary ... ok
test model::tests::slop_diagonal_exact ... ok
test backend::probe::tests::failed_full_trial_requires_removal_after_death_before_retry ... ok
test model::tests::failed_rename_removes_only_our_temp_file ... ok
test model::tests::tap_without_drag ... ok
test registry::tests::source_does_not_depend_on_graphics_or_guess_at_a_neighbor ... ok
test render::tests::circle_corners_transparent_center_opaque ... ok
test render::tests::premultiplied_alpha_scales_rgb ... ok
test terminal_cli ... ok
test tests::cli_edge_cases_exit2 ... ok
test tests::cli_help_is_flag_token_not_value ... ok
test tests::cli_rejects_nonfinite_and_huge_hold ... ok
test model::tests::state_roundtrip_atomic ... ok
test layer::identity::tests::reject_damage_and_unbounded_or_inconsistent_trees ... ok
test tests::cli_spec_flags ... ok
test tests::cli_verbose_flag ... ok
test tests::fps_color_rgba_byte_order ... ok
test tests::passive_cli_needs_no_loaded_shim ... ok
test tests::poll_timeout_exact_not_capped ... ok
test tests::pollhup_on_socketpair_peer_close ... ok
test tests::synthetic_timer_ignores_expired_binder_timers ... ok
test tests::wake_eventfd_is_valid ... ok
test tests::window_info_profile_table ... ok
test backend::probe::tests::timeout_and_cancellation_kill_reap_and_check_input_even_after_stdout_eof ... ok
test tests::wm_density_prefers_override ... ok
test touch::tests::down_after_rotation_validates_against_new_bounds_and_pins_layout ... ok
test render::tests::pill_corners_transparent_center_opaque ... ok
test touch::tests::mouse_and_pen_hover_neither_break_a_drag_nor_choose_its_layout ... ok
test touch::tests::timeline_gets_no_reply_and_invalid_dispatch_cancels_drag ... ok
test touch::tests::seqpacket_drag_cancel_and_malformed_input ... ok
test backend::probe::tests::exact_reply_and_successful_exit_must_agree_with_candidate ... ok
test touch::tests::all_wires_keep_reply_order_and_receipt_time_across_backpressure ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok
test layer::tests::worker_discards_history_after_retarget_and_stops_after_denial ... ok

test result: ok. 119 passed; 0 failed; 2 ignored; 0 measured; 0 filtered out; finished in 0.32s

exit=0
cargo test --offline -j 1 --no-default-features --target-dir target/terminal
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 7.94s
     Running unittests src/main.rs (target/terminal/debug/deps/fps_overlay-aded842a6adcb87e)

running 62 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::parse_child_tasks_structured ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test fps::fmt_tests::half_up_ties ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test fps::fmt_tests::integer_rounding ... ok
test layer::identity::tests::a_second_buffer_needs_no_window_metadata_to_be_ambiguous ... ok
test layer::identity::tests::blast_focus_is_on_child_below_leaf_task ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test layer::identity::tests::exact_name_is_not_identity ... ok
test layer::identity::tests::reject_overlay_system_hidden_or_unfocused_content ... ok
test layer::identity::tests::require_unique_identity_and_primary_focus_across_entire_snapshot ... ok
test layer::tests::bracketed_latency_requires_stable_layer_and_unbroken_evidence ... ok
test layer::timing::tests::idle_expires_anchor_and_stale_pending_transitions ... ok
test layer::timing::tests::fence_endpoints_count_latches_across_variable_refresh_once ... ok
test layer::timing::tests::no_fence_evidence_no_sample_even_at_regular_intervals ... ok
test layer::timing::tests::replacement_invalid_gaps_and_unstable_fields_cannot_make_endpoints ... ok
test layer_metric_is_explicit_and_cannot_be_hidden_or_simulated ... ok
test layer::timing::tests::require_one_complete_well_formed_history ... ok
test layer::timing::tests::ring_wrap_retains_a_unique_pivot_and_stable_ready_values ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test live::tests::layer_readings_never_cross_layer_or_focus_generations ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
test live::tests::unavailable_and_unbundled_sources_do_not_start_a_live_session ... ok
test registry::tests::source_does_not_depend_on_graphics_or_guess_at_a_neighbor ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test terminal_cli ... ok
test live::tests::measurement_requires_both_focus_and_a_current_sample ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test layer::identity::tests::reject_damage_and_unbounded_or_inconsistent_trees ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok
test layer::tests::worker_discards_history_after_retarget_and_stops_after_denial ... ok

test result: ok. 60 passed; 0 failed; 2 ignored; 0 measured; 0 filtered out; finished in 0.28s

exit=0
./scripts/build.sh --offline
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libgui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libc++.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libutils.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libinput.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libnativewindow.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder_ndk.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/liblog.so
cached libs hash-verified against SHA256SUMS
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 8.74s
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 189/189 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
libfps_draw_v4.so: 70/70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
libfps_qpr2_v4.so: 87/87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/aarch64-linux-android/release/fps-overlay bytes=1297800 sha256=af1e0f983460001d4ccee89914343dc0003b0ea56e260a3817494b69670474de
== readelf -d target/m6/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 51K Dec 27 19:53 target/m6/compat
== readelf -d target/m6/qpr2-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 50K Dec 27 19:53 target/m6/qpr2-compat
exit=0
./scripts/build_terminal.sh
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 4.59s
fps-overlay: API 30 checked 111 imports ['LIBBINDER_NDK', 'LIBC'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
terminal build: target/m6/terminal/aarch64-linux-android/release/fps-overlay
exit=0
python3 -B -S tests/m6b_imports.py
API 30: platform helpers=3 public=0 parcelSize=False optionalPoolCheck=False
API 31: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 32: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 33: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 34: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 35: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.1: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.2: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
target/m6/launcher/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/terminal/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 111 imports ['LIBBINDER_NDK', 'LIBC'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS API 30 startup, Binder, zlib and backend lookups; sha256=af1e0f983460001d4ccee89914343dc0003b0ea56e260a3817494b69670474de
exit=0
python3 -B -S tests/m6b_passive.py target/m6/aarch64-linux-android/release/fps-overlay target/m6/terminal/aarch64-linux-android/release/fps-overlay
PASS SDK 36: --layer-fps refused without lock, child process or Binder activity
PASS /data/data/com.termux/files/home/fps-overlay/target/m6/aarch64-linux-android/release/fps-overlay: --help, -h, --compat (package read-only), no Binder or graphics activity
PASS SDK 36: --layer-fps refused without lock, child process or Binder activity
PASS /data/data/com.termux/files/home/fps-overlay/target/m6/terminal/aarch64-linux-android/release/fps-overlay: --help, -h, --compat (terminal rejected --compat), no Binder or graphics activity
exit=0
python3 -B -S tests/m6i_registry.py
PASS registry v1: 13 unique IDs, 3 packaged, unknown/composite/reserved IDs and wrong ABI rejected
PASS native-only: inert runtime names refused before load and during load, query and version
PASS full/draw/qpr2: exact SONAME, v4 table, input capabilities and single activation after success or failure
exit=0
python3 -B -S tests/m6i_attest.py
PASS packaged ELF import counts, ABI, SDK/minor, page, firmware and Transaction family
PASS input-only build ID change, missing or truncated library, draw isolation and rollback
PASS re-packed missing export, wrong GNU version, dependency, SONAME and query rejection
exit=0
python3 -B -S tests/m6i_status.py
PASS M6i status: independent downgrade, focus, idle, recovery, layer, synthetic and stress
exit=0
python3 -B -S tests/m6d_listener.py
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 5.72s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=7 generation=2
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=42 generation=3
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=unavailable reason=addFpsListener denied (READ_FRAME_BUFFER)
live unavailable: addFpsListener denied (READ_FRAME_BUFFER)
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=sf_listener metric=task_fps state=unavailable reason=removeFpsListener denied (READ_FRAME_BUFFER)
live unavailable: removeFpsListener denied (READ_FRAME_BUFFER)
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS registration failed; re-seed in 2s
live unavailable: FPS registration failed; re-seed in 2s
FPS callback unregistered task=7 generation=1
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS service disconnected
live unavailable: FPS service disconnected
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=3; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=7 generation=3
M6d native fixture API 31: PASS
test binder::surface_flinger::tests::native_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 61 filtered out; finished in 0.08s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.05s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
M6d death fixture API 31: PASS
test binder::surface_flinger::tests::death_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 61 filtered out; finished in 0.04s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.02s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=7 generation=2
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=42 generation=3
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=unavailable reason=addFpsListener denied (READ_FRAME_BUFFER)
live unavailable: addFpsListener denied (READ_FRAME_BUFFER)
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=sf_listener metric=task_fps state=unavailable reason=removeFpsListener denied (READ_FRAME_BUFFER)
live unavailable: removeFpsListener denied (READ_FRAME_BUFFER)
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS registration failed; re-seed in 2s
live unavailable: FPS registration failed; re-seed in 2s
FPS callback unregistered task=7 generation=1
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS service disconnected
live unavailable: FPS service disconnected
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=3; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=7 generation=3
M6d native fixture API 32: PASS
test binder::surface_flinger::tests::native_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 61 filtered out; finished in 0.02s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.02s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
M6d death fixture API 32: PASS
test binder::surface_flinger::tests::death_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 61 filtered out; finished in 0.05s

exit=0
rustfmt --edition 2021 --check src/registry.rs src/backend.rs src/live.rs src/provider.rs
exit=0
```

</details>

**Infinix X6873, SDK 36.0, 4 KiB, shell UID 2000.** The local ADB serial
identifies this physical phone. Full mode verified the dispatcher region,
received live callbacks and unregistered. Forced draw used synthetic data;
explicit terminal received live callbacks. Two reduced inventories then
verified automatic downgrades and `--status` with live samples. The QPR2-only
inventory did not start a probe on 36.0. Each staged copy was removed and
both target lists checked. No input gestures or settings changes. These
short checks do not qualify the package on other firmware, attest FPS
accuracy, exercise a real OTA or replace M6k's stress and soak requirements.

<details>
<summary>Transcript 30 · 207 lines</summary>

```text
python3 -B -S - <<'PY'
import re, subprocess, time
binary = 'target/m6/aarch64-linux-android/release/fps-overlay'
def adb(*args):
    return subprocess.check_output(['adb', '-s', 'emulator-5554', *args], text=True, timeout=15).strip()
def shell(*args):
    return adb('shell', *args)
def clear():
    return all(not re.search('fps_probe_|fps_overlay', shell('dumpsys', *args))
               for args in [('input',), ('SurfaceFlinger', '--list')])
fp = shell('getprop', 'ro.build.fingerprint')
print(fp, shell('id', '-u'), shell('getenforce'), flush=True)
assert fp == 'Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys'
assert shell('id', '-u') == '2000' and clear()
d = shell('mktemp', '-d', '/data/local/tmp/fps-m6i.XXXXXXXX')
assert re.fullmatch(r'/data/local/tmp/fps-m6i\.[a-zA-Z0-9]{8}', d)
try:
    exe = d + '/fps-overlay'
    print(adb('push', binary, exe))
    shell('chmod', '700', exe)
    print(shell('sha256sum', exe))
    report = shell(exe, '--compat')
    print(report, flush=True)
    assert report.count('attestation=ok') == 2 and report.count('ids=pinned') == 2
    log = shell(exe, '--verbose', '--stats', '--hold-secs', '4')
    print(log, flush=True)
    assert 'backend=full abi=4' in log and 'dispatcher=verified' in log
    assert 'exiting cleanly' in log and 'WARN draw-only' not in log
    assert 'parentPoolStarts=0' in log and 'presentation mode=full downgrade=none' in log
    assert 'measurement source=window_manager metric=task_fps state=' in log
    assert clear()
    draw = shell('FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1', exe, '--synthetic', '--verbose', '--hold-secs', '2')
    print(draw, flush=True)
    assert 'backend=draw abi=4' in draw and 'probe backend=full' not in draw
    assert 'state=synthetic' in draw and 'presentation mode=draw-only downgrade=fingerprint mismatch' in draw
    assert 'exiting cleanly' in draw
    term = shell(exe, '--terminal', '--verbose', '--hold-secs', '2')
    print(term, flush=True)
    assert 'presentation mode=terminal downgrade=none' in term and 'probe backend=' not in term
    assert 'measurement source=window_manager metric=task_fps' in term and 'terminal exiting cleanly' in term
finally:
    shell('rm', '-f', d + '/fps-overlay')
    shell('rmdir', d)
    time.sleep(0.25)
    assert clear()
    print('PASS no staged directory, dispatcher or SurfaceFlinger targets left')
PY
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys 2000 Enforcing
target/m6/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 200.5 MB/s (1297800 bytes in 0.006s)

af1e0f983460001d4ccee89914343dc0003b0ea56e260a3817494b69670474de  /data/local/tmp/fps-m6i.8TVoYRqL/fps-overlay
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=29124 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=29121 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=346 (children=Some([346]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=346 (stats reset)
FPS callback registered task=346 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=346 fps=17 samples=1 avg=17 min=17 max=17
live fps task=346 fps=13 samples=2 avg=15 min=13 max=17
live fps task=346 fps=80 samples=3 avg=37 min=13 max=80
live fps task=346 fps=69 samples=4 avg=45 min=13 max=80
live fps task=346 fps=37 samples=5 avg=43 min=13 max=80
live fps task=346 fps=25 samples=6 avg=40 min=13 max=80
loop done presented=7 skipped=0 wakeups=74
FPS callback unregistered task=346 generation=1
stack listener unregistered
exiting cleanly pos=(631.5,105.25)
measurement source=none metric=none state=synthetic
attestation backend=draw abi=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=draw pid=29211 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=29210 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(40,300)
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=2s input=false
loop done presented=4 skipped=0 wakeups=3
exiting cleanly pos=(40,300)
presentation mode=terminal downgrade=none
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=346 (children=Some([346]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=346 (stats reset)
FPS callback registered task=346 generation=1; waiting for first sample
fps-overlay terminal pid=29256 binderPoolStarts=1
measurement source=window_manager metric=task_fps state=active
live fps task=346 fps=112 samples=1 avg=112 min=112 max=112
live fps task=346 fps=33 samples=2 avg=72 min=33 max=112
live fps task=346 fps=29 samples=3 avg=58 min=29 max=112
FPS callback unregistered task=346 generation=1
stack listener unregistered
terminal exiting cleanly
PASS no staged directory, dispatcher or SurfaceFlinger targets left
exit=0
python3 -B -S - <<'PY'
import re, subprocess, time, tempfile, sys
from pathlib import Path
sys.path.insert(0, 'scripts')
from loader_bundle import pack
from build_backends import RELEASE, VARIANTS
base = Path('target/m6')
launcher = (base / 'launcher' / RELEASE).read_bytes()
modules = {n: (base / 'backends' / lib).read_bytes() for n, lib in VARIANTS.items()}
assert pack(launcher, modules, abi=4) == (base / RELEASE).read_bytes()
binary = 'target/m6/aarch64-linux-android/release/fps-overlay'
def adb(*args):
    return subprocess.check_output(['adb', '-s', 'emulator-5554', *args], text=True, timeout=15).strip()
def shell(*args):
    return adb('shell', *args)
def clear():
    return all(not re.search('fps_probe_|fps_overlay', shell('dumpsys', *args))
               for args in [('input',), ('SurfaceFlinger', '--list')])
fp = shell('getprop', 'ro.build.fingerprint')
print(fp, shell('id', '-u'), shell('getenforce'), flush=True)
assert fp == 'Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys'
assert shell('id', '-u') == '2000' and clear()
d = shell('mktemp', '-d', '/data/local/tmp/fps-m6i.XXXXXXXX')
assert re.fullmatch(r'/data/local/tmp/fps-m6i\.[a-zA-Z0-9]{8}', d)
exe, ctl = d + '/fps-overlay', d + '/fps_overlay.sh'
try:
    print(adb('push', 'scripts/device_run.sh', ctl))
    shell('chmod', '700', ctl)
    with tempfile.TemporaryDirectory() as tmp:
        package = Path(tmp) / 'fps-overlay'
        for mode, ids, reason in [('draw-only', (2, 4), 'full absent'),
                                  ('terminal', (4,), 'full absent; draw absent')]:
            package.write_bytes(pack(launcher, {n:modules[n] for n in ids}, abi=4))
            print(adb('push', str(package), exe))
            shell('chmod', '700', exe)
            print(shell('sha256sum', exe))
            print(shell(ctl, '--verbose', '--hold-secs', '8'))
            try:
                for i in range(16):
                    time.sleep(.25)
                    status = shell(ctl, '--status')
                    if 'state=active' in status and 'presentation mode=' in status: break
                print(status, flush=True)
                assert 'presentation mode=' + mode + ' downgrade=' + reason in status
                assert 'measurement source=window_manager metric=task_fps state=active' in status
                assert 'probe backend=full' not in shell(ctl, '--log')
                if mode == 'terminal': assert 'probe backend=' not in shell(ctl, '--log')
            finally:
                print(shell(ctl, '--stop'))
            assert clear()
    print(adb('push', binary, exe))
    shell('chmod', '700', exe)
    assert shell(exe, '--compat').count('attestation=ok') == 2
    print('PASS automatic draw and terminal fallback, live status and original inventory restored')
finally:
    shell('rm', '-f', exe, ctl, d + '/fps_overlay.log')
    shell('rmdir', d)
    assert clear()
    print('PASS no staged directory, dispatcher or SurfaceFlinger targets left')
PY
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys 2000 Enforcing
scripts/device_run.sh: 1 file pushed, 0 skipped. 10.0 MB/s (3453 bytes in 0.000s)
/data/data/com.termux/files/usr/tmp/tmp9sk5osx9/fps-overlay: 1 file pushed, 0 skipped. 174.2 MB/s (1199440 bytes in 0.007s)


4f0223951d805dfc7857239d40ddc4a61d06c3da0a0a0ac744e876b07b43a7a0  /data/local/tmp/fps-m6i.K2xC6xUN/fps-overlay
started pid=29524 log=/data/local/tmp/fps-m6i.K2xC6xUN/fps_overlay.log
running pid=29524 log=/data/local/tmp/fps-m6i.K2xC6xUN/fps_overlay.log
backend=draw abi=4
WARN draw-only: full absent
presentation mode=draw-only downgrade=full absent
measurement source=window_manager metric=task_fps state=active
live fps task=312 fps=40 samples=1 avg=40 min=40 max=40
/data/data/com.termux/files/usr/tmp/tmp9sk5osx9/fps-overlay: 1 file pushed, 0 skipped. 95.0 MB/s (1150232 bytes in 0.012s)
stopped

578076d526f5e2684ac5a55723fd21d9a2e77948080ca6057e4d95d0ac9d09af  /data/local/tmp/fps-m6i.K2xC6xUN/fps-overlay
started pid=29622 log=/data/local/tmp/fps-m6i.K2xC6xUN/fps_overlay.log
running pid=29622 log=/data/local/tmp/fps-m6i.K2xC6xUN/fps_overlay.log
WARN terminal: full absent; draw absent
fps-overlay terminal pid=29622 binderPoolStarts=1
presentation mode=terminal downgrade=full absent; draw absent
measurement source=window_manager metric=task_fps state=active
live fps task=312 fps=61 samples=1 avg=61 min=61 max=61
target/m6/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 52.7 MB/s (1297800 bytes in 0.024s)
stopped

PASS automatic draw and terminal fallback, live status and original inventory restored
PASS no staged directory, dispatcher or SurfaceFlinger targets left
exit=0
```

</details>

## M6j offline candidate and portable kits (2026-12-27)

[Matrix and hashes](../m6j-matrix.md) · [Reproduction and handoff](../qualification.md#build-the-candidate-and-kits).
Termux ARM64, cached link inputs, local processes only. No ADB session,
remote install, actual callback, graphics trial or new qualification here.
The passive profile flag describes firmware, not validation of this package.

### Candidate assembly

The rebuild calls `./scripts/build.sh --offline` for the three-entry v1
package. The separate v2 assembly audits snapshots of those modules plus
eight draw candidates and two listener candidates. The second rebuild below
uses the same inputs, toolchain and Cargo cache. `--check` reassembles both
formats and compares the bytes, including the external v2 inventory.

<details>
<summary>Transcript 31 · 272 lines</summary>

```text
python3 -B -S scripts/m6j_modules.py --rebuild
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libgui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libc++.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libutils.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libinput.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libnativewindow.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder_ndk.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/liblog.so
cached libs hash-verified against SHA256SUMS
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 14.24s
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 189/189 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
libfps_draw_v4.so: 70/70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
libfps_qpr2_v4.so: 87/87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/aarch64-linux-android/release/fps-overlay bytes=1297800 sha256=726a17639f889441214ed1f78ec4346b2a6b73535b9668b499d8bddc54f7428a
== readelf -d target/m6/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 51K Dec 27 21:10 target/m6/compat
== readelf -d target/m6/qpr2-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 50K Dec 27 21:10 target/m6/qpr2-compat
API 36 private link fixtures verified. Runtime qualification remains pending.
API 31 libfps_listener_v1.so: 20 imports verified, 4/16 KiB OK sha256=5b26497e10cce831af3908db37bf42c95d48ff97cb488ecf1ac6fd6b14d5a834
API 32 libfps_listener_v1.so: 20 imports verified, 4/16 KiB OK sha256=89cef30fb331de81098c5db55faacfa15d26bbe2f08f1eca0255a6c915a25c26
30 factory.so: 42 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=036740eeff5451466a2fe2db5aaef6a33859b2942bf1f89b83e8902e32d7234d
compat-factory: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
30 libfps_android11_v4.so: 114 imports, 7 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=9cac88da37e311b1aa2e4c798667ceab65be281bf834ab7d2b2fb30fd3de6e23
compat-draw: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 15 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6g target/m6/draw/30 manifest sha256=1c8e6e86ff62e739b1d31260c0debd0f02bfd1cfb244b5254d82f7c1cd188998
31 factory.so: 47 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=b3af37bd16edcaf4255b528bcb44dc58e63f25e28cb8a99704103d762b5b17b8
compat-factory: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
31 libfps_android12_v4.so: 119 imports, 6 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=b2f7d512e9b55efbdafaf9c3c2a1b0fadd68a8ef2a3d35c24d6014b8dbb41e54
compat-draw: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 15 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6g target/m6/draw/31 manifest sha256=cceefc73defa652008635c64d0847b90b008d1bc123d4594707c145774590299
32 factory.so: 47 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=edb01dfdd9f2ff5665176e906d548ac1c20fa15e09a14854b628b0b47a81c4c4
compat-factory: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
32 libfps_android12l_v4.so: 120 imports, 7 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=9a20167dfc399dae2c8cadc152b0a610859212f3276a2cd60ebe75e415baaf02
compat-draw: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 15 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6g target/m6/draw/32 manifest sha256=97f838e80c671a4e24c6879a66241614c3406c69fa9dddcb27d450782cca6fb1
37.0 factory.so: 49 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=3a14ac077d5d7749ebfcf3b3ca4fbbd2518aca7d889d7d4144d0d8338d934bea
compat-factory: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
37.0 libfps_android17_v4.so: 89 imports, 2 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=1768e0a4b49ff2af33a63d223ab3515fea73a7f4474cd13f6e1104cd98a9b97c
compat-draw: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 14 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 22 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6f target/m6/draw/37.0 manifest sha256=a6d0f3607f8d296ec6bb05aa6875d4dfcca0c80c89533ed55d8c5143eaff9071
37.2 factory.so: 50 imports, 2 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=3c77d24877449d974cca1a56b62097a5b69a415a7d00ae58e9ca566001810ef7
compat-factory: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
37.2 libfps_android17_qpr2_v4.so: 90 imports, 4 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=c99fc5341e847b1f6c68adb1d97bb8ead8f8f0bef61c3ed1c3afd664991aadd7
compat-draw: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 14 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 22 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6f target/m6/draw/37.2 manifest sha256=6807bcd0a1e3b1429684aeda018118281810dc8caa12b0009adf860ad75ba6d0
libfps_android13_v4.so: 106/110 imports verified; 4 expected absent from link fixtures, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=c67142f0697c8c470f462e4d2844149028ac55da10a82f11e4ee9d2f34592b6f
libfps_android14_v4.so: 90/91 imports verified; 1 expected absent from link fixtures, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=d06fa3d62a3784d85790ef77ba38c00546781df07aad07a4c4f8305bc683f2b1
libfps_android15_v4.so: 91/91 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=0fa53a8eeedab8eac9cc64a0927d11047bd7792b4ba2e8fe7bddc16701878817
PASS 1 SDK 36.0 libfps_full_v4.so: 189 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
PASS 2 SDK 36.0 libfps_draw_v4.so: 70 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
PASS 4 SDK 36.1 libfps_qpr2_v4.so: 87 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
PASS 8 SDK 35 libfps_android15_v4.so: 91 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=0fa53a8eeedab8eac9cc64a0927d11047bd7792b4ba2e8fe7bddc16701878817
PASS 16 SDK 34 libfps_android14_v4.so: 91 imports, 1 expected SDK 36 gaps, 4/16 KiB OK sha256=d06fa3d62a3784d85790ef77ba38c00546781df07aad07a4c4f8305bc683f2b1
PASS 32 SDK 33 libfps_android13_v4.so: 110 imports, 4 expected SDK 36 gaps, 4/16 KiB OK sha256=c67142f0697c8c470f462e4d2844149028ac55da10a82f11e4ee9d2f34592b6f
PASS 64 SDK 37.0 libfps_android17_v4.so: 89 imports, 2 expected SDK 36 gaps, 4/16 KiB OK sha256=1768e0a4b49ff2af33a63d223ab3515fea73a7f4474cd13f6e1104cd98a9b97c
PASS 128 SDK 37.2 libfps_android17_qpr2_v4.so: 90 imports, 4 expected SDK 36 gaps, 4/16 KiB OK sha256=c99fc5341e847b1f6c68adb1d97bb8ead8f8f0bef61c3ed1c3afd664991aadd7
PASS 256 SDK 30 libfps_android11_v4.so: 114 imports, 7 expected SDK 36 gaps, 4/16 KiB OK sha256=9cac88da37e311b1aa2e4c798667ceab65be281bf834ab7d2b2fb30fd3de6e23
PASS 512 SDK 31 libfps_android12_v4.so: 119 imports, 6 expected SDK 36 gaps, 4/16 KiB OK sha256=b2f7d512e9b55efbdafaf9c3c2a1b0fadd68a8ef2a3d35c24d6014b8dbb41e54
PASS 1024 SDK 32 libfps_android12l_v4.so: 120 imports, 7 expected SDK 36 gaps, 4/16 KiB OK sha256=9a20167dfc399dae2c8cadc152b0a610859212f3276a2cd60ebe75e415baaf02
PASS 2048 SDK 31 libfps_listener_v1.so: 20 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=5b26497e10cce831af3908db37bf42c95d48ff97cb488ecf1ac6fd6b14d5a834
PASS 4096 SDK 32 libfps_listener_v1.so: 20 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=89cef30fb331de81098c5db55faacfa15d26bbe2f08f1eca0255a6c915a25c26
exit=0
python3 -B -S scripts/m6j_package.py
launcher: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay bytes=1892376 sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
inventory.json bytes=70823 sha256=9e3f20310ddb9c0536b5fb0ccef4187ee71f0ea4dd5c825f8a3ff7f532a3a4cf
   1 SDK 36.0 full     profile-or-experimental imports=189 fixtureGaps=0
   2 SDK 36.0 draw     profile-or-experimental imports=70 fixtureGaps=0
   4 SDK 36.1 draw     experimental            imports=87 fixtureGaps=0
   8 SDK 35   draw     offline                 imports=91 fixtureGaps=0
  16 SDK 34   draw     offline                 imports=91 fixtureGaps=1
  32 SDK 33   draw     offline                 imports=110 fixtureGaps=4
  64 SDK 37.0 draw     offline                 imports=89 fixtureGaps=2
 128 SDK 37.2 draw     offline                 imports=90 fixtureGaps=4
 256 SDK 30   draw     offline                 imports=114 fixtureGaps=7
 512 SDK 31   draw     offline                 imports=119 fixtureGaps=6
1024 SDK 32   draw     offline                 imports=120 fixtureGaps=7
2048 SDK 31   listener offline                 imports=20 fixtureGaps=0
4096 SDK 32   listener offline                 imports=20 fixtureGaps=0
PASS FPSPACK2 candidate and matching FPSPACK1 rollback; no qualification
exit=0
python3 -B -S scripts/m6j_modules.py --rebuild
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libgui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libc++.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libutils.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libui.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libinput.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libnativewindow.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/libbinder_ndk.so
using cached /data/data/com.termux/files/home/fps-overlay/build/full-lib/liblog.so
cached libs hash-verified against SHA256SUMS
    Finished `release` profile [optimized] target(s) in 0.34s
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 189/189 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
libfps_draw_v4.so: 70/70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
libfps_qpr2_v4.so: 87/87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/aarch64-linux-android/release/fps-overlay bytes=1297800 sha256=726a17639f889441214ed1f78ec4346b2a6b73535b9668b499d8bddc54f7428a
== readelf -d target/m6/compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 51K Dec 27 21:15 target/m6/compat
== readelf -d target/m6/qpr2-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 50K Dec 27 21:15 target/m6/qpr2-compat
API 36 private link fixtures verified. Runtime qualification remains pending.
API 31 libfps_listener_v1.so: 20 imports verified, 4/16 KiB OK sha256=5b26497e10cce831af3908db37bf42c95d48ff97cb488ecf1ac6fd6b14d5a834
API 32 libfps_listener_v1.so: 20 imports verified, 4/16 KiB OK sha256=89cef30fb331de81098c5db55faacfa15d26bbe2f08f1eca0255a6c915a25c26
30 factory.so: 42 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=036740eeff5451466a2fe2db5aaef6a33859b2942bf1f89b83e8902e32d7234d
compat-factory: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
30 libfps_android11_v4.so: 114 imports, 7 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=9cac88da37e311b1aa2e4c798667ceab65be281bf834ab7d2b2fb30fd3de6e23
compat-draw: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 15 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6g target/m6/draw/30 manifest sha256=1c8e6e86ff62e739b1d31260c0debd0f02bfd1cfb244b5254d82f7c1cd188998
31 factory.so: 47 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=b3af37bd16edcaf4255b528bcb44dc58e63f25e28cb8a99704103d762b5b17b8
compat-factory: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
31 libfps_android12_v4.so: 119 imports, 6 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=b2f7d512e9b55efbdafaf9c3c2a1b0fadd68a8ef2a3d35c24d6014b8dbb41e54
compat-draw: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 15 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6g target/m6/draw/31 manifest sha256=cceefc73defa652008635c64d0847b90b008d1bc123d4594707c145774590299
32 factory.so: 47 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=edb01dfdd9f2ff5665176e906d548ac1c20fa15e09a14854b628b0b47a81c4c4
compat-factory: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
32 libfps_android12l_v4.so: 120 imports, 7 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=9a20167dfc399dae2c8cadc152b0a610859212f3276a2cd60ebe75e415baaf02
compat-draw: API 30 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 15 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 30 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 30 checked 25 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6g target/m6/draw/32 manifest sha256=97f838e80c671a4e24c6879a66241614c3406c69fa9dddcb27d450782cca6fb1
37.0 factory.so: 49 imports, 0 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=3a14ac077d5d7749ebfcf3b3ca4fbbd2518aca7d889d7d4144d0d8338d934bea
compat-factory: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
37.0 libfps_android17_v4.so: 89 imports, 2 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=1768e0a4b49ff2af33a63d223ab3515fea73a7f4474cd13f6e1104cd98a9b97c
compat-draw: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 14 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 22 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6f target/m6/draw/37.0 manifest sha256=a6d0f3607f8d296ec6bb05aa6875d4dfcca0c80c89533ed55d8c5143eaff9071
37.2 factory.so: 50 imports, 2 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=3c77d24877449d974cca1a56b62097a5b69a415a7d00ae58e9ca566001810ef7
compat-factory: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
37.2 libfps_android17_qpr2_v4.so: 90 imports, 4 expected SDK 36 gaps, no input, 4/16 KiB OK sha256=c99fc5341e847b1f6c68adb1d97bb8ead8f8f0bef61c3ed1c3afd664991aadd7
compat-draw: API 33 checked 45 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 14 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 22 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 23 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
watch: API 33 checked 21 imports ['LIBC'], NEEDED=['libc.so'], 4 LOAD segments 4/16 KiB OK
trial: API 33 checked 24 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
M6f target/m6/draw/37.2 manifest sha256=6807bcd0a1e3b1429684aeda018118281810dc8caa12b0009adf860ad75ba6d0
libfps_android13_v4.so: 106/110 imports verified; 4 expected absent from link fixtures, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=c67142f0697c8c470f462e4d2844149028ac55da10a82f11e4ee9d2f34592b6f
libfps_android14_v4.so: 90/91 imports verified; 1 expected absent from link fixtures, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=d06fa3d62a3784d85790ef77ba38c00546781df07aad07a4c4f8305bc683f2b1
libfps_android15_v4.so: 91/91 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=0fa53a8eeedab8eac9cc64a0927d11047bd7792b4ba2e8fe7bddc16701878817
PASS 1 SDK 36.0 libfps_full_v4.so: 189 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
PASS 2 SDK 36.0 libfps_draw_v4.so: 70 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
PASS 4 SDK 36.1 libfps_qpr2_v4.so: 87 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
PASS 8 SDK 35 libfps_android15_v4.so: 91 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=0fa53a8eeedab8eac9cc64a0927d11047bd7792b4ba2e8fe7bddc16701878817
PASS 16 SDK 34 libfps_android14_v4.so: 91 imports, 1 expected SDK 36 gaps, 4/16 KiB OK sha256=d06fa3d62a3784d85790ef77ba38c00546781df07aad07a4c4f8305bc683f2b1
PASS 32 SDK 33 libfps_android13_v4.so: 110 imports, 4 expected SDK 36 gaps, 4/16 KiB OK sha256=c67142f0697c8c470f462e4d2844149028ac55da10a82f11e4ee9d2f34592b6f
PASS 64 SDK 37.0 libfps_android17_v4.so: 89 imports, 2 expected SDK 36 gaps, 4/16 KiB OK sha256=1768e0a4b49ff2af33a63d223ab3515fea73a7f4474cd13f6e1104cd98a9b97c
PASS 128 SDK 37.2 libfps_android17_qpr2_v4.so: 90 imports, 4 expected SDK 36 gaps, 4/16 KiB OK sha256=c99fc5341e847b1f6c68adb1d97bb8ead8f8f0bef61c3ed1c3afd664991aadd7
PASS 256 SDK 30 libfps_android11_v4.so: 114 imports, 7 expected SDK 36 gaps, 4/16 KiB OK sha256=9cac88da37e311b1aa2e4c798667ceab65be281bf834ab7d2b2fb30fd3de6e23
PASS 512 SDK 31 libfps_android12_v4.so: 119 imports, 6 expected SDK 36 gaps, 4/16 KiB OK sha256=b2f7d512e9b55efbdafaf9c3c2a1b0fadd68a8ef2a3d35c24d6014b8dbb41e54
PASS 1024 SDK 32 libfps_android12l_v4.so: 120 imports, 7 expected SDK 36 gaps, 4/16 KiB OK sha256=9a20167dfc399dae2c8cadc152b0a610859212f3276a2cd60ebe75e415baaf02
PASS 2048 SDK 31 libfps_listener_v1.so: 20 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=5b26497e10cce831af3908db37bf42c95d48ff97cb488ecf1ac6fd6b14d5a834
PASS 4096 SDK 32 libfps_listener_v1.so: 20 imports, 0 expected SDK 36 gaps, 4/16 KiB OK sha256=89cef30fb331de81098c5db55faacfa15d26bbe2f08f1eca0255a6c915a25c26
exit=0
python3 -B -S scripts/m6j_package.py --check
launcher: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay bytes=1892376 sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
inventory.json bytes=70823 sha256=9e3f20310ddb9c0536b5fb0ccef4187ee71f0ea4dd5c825f8a3ff7f532a3a4cf
   1 SDK 36.0 full     profile-or-experimental imports=189 fixtureGaps=0
   2 SDK 36.0 draw     profile-or-experimental imports=70 fixtureGaps=0
   4 SDK 36.1 draw     experimental            imports=87 fixtureGaps=0
   8 SDK 35   draw     offline                 imports=91 fixtureGaps=0
  16 SDK 34   draw     offline                 imports=91 fixtureGaps=1
  32 SDK 33   draw     offline                 imports=110 fixtureGaps=4
  64 SDK 37.0 draw     offline                 imports=89 fixtureGaps=2
 128 SDK 37.2 draw     offline                 imports=90 fixtureGaps=4
 256 SDK 30   draw     offline                 imports=114 fixtureGaps=7
 512 SDK 31   draw     offline                 imports=119 fixtureGaps=6
1024 SDK 32   draw     offline                 imports=120 fixtureGaps=7
2048 SDK 31   listener offline                 imports=20 fixtureGaps=0
4096 SDK 32   listener offline                 imports=20 fixtureGaps=0
PASS FPSPACK2 byte comparison and matching FPSPACK1 rollback; no qualification
exit=0
sha256sum target/m6/aarch64-linux-android/release/fps-overlay target/m6/candidate/fps-overlay target/m6/candidate/inventory.json
726a17639f889441214ed1f78ec4346b2a6b73535b9668b499d8bddc54f7428a  target/m6/aarch64-linux-android/release/fps-overlay
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  target/m6/candidate/fps-overlay
9e3f20310ddb9c0536b5fb0ccef4187ee71f0ea4dd5c825f8a3ff7f532a3a4cf  target/m6/candidate/inventory.json
exit=0
```

</details>

### Passive launch, package failures and rollback

The passive trace checks file operations, child processes, Binder and graphics.
The package tests use temporary copies, including the preserved M5g launcher.
The registry fixture substitutes the bundle boundary for activation tests;
the real v2 candidate only ran passive commands.

<details>
<summary>Transcript 32 · 169 lines</summary>

```text
./scripts/build_terminal.sh
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 10.12s
fps-overlay: API 30 checked 111 imports ['LIBBINDER_NDK', 'LIBC'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
terminal build: target/m6/terminal/aarch64-linux-android/release/fps-overlay
exit=0
python3 -B -S tests/m6b_imports.py
API 30: platform helpers=3 public=0 parcelSize=False optionalPoolCheck=False
API 31: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 32: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 33: platform helpers=4 public=1 parcelSize=True optionalPoolCheck=False
API 34: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 35: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 36.1: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.0: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
API 37.2: platform helpers=5 public=1 parcelSize=True optionalPoolCheck=True
target/m6/launcher/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
target/m6/terminal/aarch64-linux-android/release/fps-overlay
fps-overlay: API 30 checked 111 imports ['LIBBINDER_NDK', 'LIBC'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
fps-overlay: API 30 checked 122 imports ['LIBBINDER_NDK', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
PASS API 30 startup, Binder, zlib and backend lookups; sha256=726a17639f889441214ed1f78ec4346b2a6b73535b9668b499d8bddc54f7428a
exit=0
target/m6/candidate/fps-overlay --compat
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
python3 -B -S tests/m6b_passive.py target/m6/aarch64-linux-android/release/fps-overlay target/m6/terminal/aarch64-linux-android/release/fps-overlay
PASS SDK 36: --layer-fps refused without lock, child process or Binder activity
PASS /data/data/com.termux/files/home/fps-overlay/target/m6/aarch64-linux-android/release/fps-overlay: --help, -h, --compat (v1 package read-only, no extraction), no Binder or graphics activity
PASS SDK 36: --layer-fps refused without lock, child process or Binder activity
PASS /data/data/com.termux/files/home/fps-overlay/target/m6/terminal/aarch64-linux-android/release/fps-overlay: --help, -h, --compat (terminal rejected --compat), no Binder or graphics activity
exit=0
python3 -B -S tests/m6b_passive.py target/m6/candidate/fps-overlay target/m6/terminal/aarch64-linux-android/release/fps-overlay
PASS SDK 36: --layer-fps refused without lock, child process or Binder activity
PASS /data/data/com.termux/files/home/fps-overlay/target/m6/candidate/fps-overlay: --help, -h, --compat (v2 package read-only, no extraction), no Binder or graphics activity
PASS SDK 36: --layer-fps refused without lock, child process or Binder activity
PASS /data/data/com.termux/files/home/fps-overlay/target/m6/terminal/aarch64-linux-android/release/fps-overlay: --help, -h, --compat (terminal rejected --compat), no Binder or graphics activity
exit=0
python3 -B -S tests/m6j_bundle.py
PASS v1 to v2: complete inventory, eligible mask 7, offline mask 8184
PASS index: index digest mismatch
PASS payload: index digest mismatch
PASS digest: index digest mismatch
PASS payload hash: payload digest mismatch
PASS padding hash: index digest mismatch
PASS padding: nonzero v2 padding
PASS truncated: invalid footer
PASS trailing byte: unexpected trailing bytes
PASS missing listener: incomplete v2 inventory
PASS version: invalid footer
PASS empty: invalid entry count
PASS capacity: invalid entry count
PASS duplicate: duplicate backend
PASS unknown: wrong v2 module ID or ABI
PASS composite: wrong v2 module ID or ABI
PASS graphics ABI: wrong v2 module ID or ABI
PASS listener ABI: wrong v2 module ID or ABI
PASS misaligned: invalid payload range
PASS overlap: invalid payload range
PASS overflow: invalid payload range
PASS listener SDK swap: wrong v2 module ELF
PASS class: invalid backend ELF
PASS dependency: wrong v2 module ELF
PASS SONAME: wrong v2 module ELF
PASS query: wrong v2 module ELF
PASS sparse oversize file: invalid package size
PASS M5g launcher refuses v2 inventory
PASS rejected stages preserved v2; rollback restored v1 and its report; no extraction
exit=0
python3 -B -S tests/m6i_registry.py
PASS registry v1: 13 unique IDs, 3 eligible, unknown/composite/reserved IDs and wrong ABI rejected
PASS native-only: inert runtime names refused before load and during load, query and version
PASS FPSPACK2 fixture: all 10 offline IDs and composite requests refused before load
PASS full/draw/qpr2: exact SONAME, v4 table, input capabilities and single activation after success or failure
exit=0
python3 -B -S tests/m6i_attest.py
PASS packaged ELF import counts, ABI, SDK/minor, page, firmware and Transaction family
PASS input-only build ID change, missing or truncated library, draw isolation and rollback
PASS re-packed missing export, wrong GNU version, dependency, SONAME and query rejection
exit=0
python3 -B -S tests/m6j_modules.py
PASS listener API, QPR2 SONAME, composite ID refusals
PASS wrong ELF class, dependency, query, GNU version and unavailable symbol
PASS refusal of a 4 KiB-only PT_LOAD
PASS refusal of a valid version attributed to the wrong direct library
exit=0
python3 -B -S tests/loader_probe.py
launcher: API 33 checked 21 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_probe_1.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
libfps_probe_2.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
target/loader-probe/fps-loader-probe bytes=36456 sha256=2739612aecacaa073a7aa6352a9f5ada02ce10dfaf518ec7af6ca3f593e98535
initial sha256=2739612aecacaa073a7aa6352a9f5ada02ce10dfaf518ec7af6ca3f593e98535
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3520
backend=2 abi=1 offset=32768 length=3520
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=11 local=yes
backend=2 result=21 local=yes
libfps_probe_1.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
libfps_probe_2.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
update sha256=b326ae99abe6d2db8326c0ad04c9ffc09e6cc77fc76855586e2ed9c6899dd2d5
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3520
backend=2 abi=1 offset=32768 length=3520
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=12 local=yes
backend=2 result=22 local=yes
reject corrupt update and keep installed revision
--help exit=0 usage: fps-loader-probe --compat | --run
--run exit=1 package: invalid footer
--run exit=1 package: index digest mismatch
--run exit=1 package: duplicate backend
--run exit=1 backend=1 unsupported ABI
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
--run exit=1 package: invalid payload range
--run exit=1 package: invalid payload range
--run exit=1 package: payload digest mismatch
--run exit=1 package: invalid backend ELF
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=12 local=yes
backend=2 result=22 local=yes
libfps_probe_99.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
--help exit=0 usage: fps-loader-probe --compat | --run
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3584
backend=2 abi=1 offset=32768 length=3520
--run exit=1 backend=1 load failed: dlopen failed: library "libfps_probe_99.so" not found: needed by /data/data/com.termux/files/usr/tmp/tmpu20ng6tf/local/probe.next in namespace (default)
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
--run exit=1 backend=1 load failed: dlopen failed: cannot locate symbol "fps_probe_unavailable" referenced by "/data/data/com.termux/files/usr/tmp/tmpu20ng6tf/local/probe.next"...
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
--run exit=1 backend=1 incompatible table
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
--run exit=1 backend=1 incompatible table
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
rollback sha256=2739612aecacaa073a7aa6352a9f5ada02ce10dfaf518ec7af6ca3f593e98535
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3520
backend=2 abi=1 offset=32768 length=3520
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=11 local=yes
backend=2 result=21 local=yes
PASS package checks, isolated loads, update, rejection, rollback and cleanup
exit=0
python3 -B -S tests/m6h_matrix.py
PASS ARM64 InputMessage offsets, lengths and strides: 10 revisions
30   libfps_android11_v4.so: input=False sha256=9cac88da37e311b1aa2e4c798667ceab65be281bf834ab7d2b2fb30fd3de6e23
31   libfps_android12_v4.so: input=False sha256=b2f7d512e9b55efbdafaf9c3c2a1b0fadd68a8ef2a3d35c24d6014b8dbb41e54
32   libfps_android12l_v4.so: input=False sha256=9a20167dfc399dae2c8cadc152b0a610859212f3276a2cd60ebe75e415baaf02
33   libfps_android13_v4.so: input=False sha256=4df6c605d71c6c19e9a25b87b0378e28b072c092720460786d54c6e3f3c016bd
34   libfps_android14_v4.so: input=False sha256=d06fa3d62a3784d85790ef77ba38c00546781df07aad07a4c4f8305bc683f2b1
35   libfps_android15_v4.so: input=False sha256=0fa53a8eeedab8eac9cc64a0927d11047bd7792b4ba2e8fe7bddc16701878817
36.0 libfps_draw_v4.so: input=False sha256=73a1009f9ff4bf8caf2ef53b2ec6d1898f6fccb065d14de35d48134aea5e5ad0
36.1 libfps_qpr2_v4.so: input=False sha256=58f707af3ba8a1019c2b449b58b9553318a185d990adcee33dfc2d58ee20d05e
37.0 libfps_android17_v4.so: input=False sha256=1768e0a4b49ff2af33a63d223ab3515fea73a7f4474cd13f6e1104cd98a9b97c
37.2 libfps_android17_qpr2_v4.so: input=False sha256=c99fc5341e847b1f6c68adb1d97bb8ead8f8f0bef61c3ed1c3afd664991aadd7
36.0 libfps_full_v4.so: input=True sha256=67ad6539886f829a7f13559e3a1611d026bee05a7348234ae3d6d0caa5359710
PASS draw-only imports and SDK 36.0 full positive control
exit=0
```

</details>

### Unit and adapter regressions

Two development runs failed in the graphics trial reply test during
concurrent process creation. Adding the rejected reply to the assertion
exposed EAGAIN while the parent was waiting for pipe EOF. A concurrent
fork can briefly inherit the writer before exec closes it. Retry only
WouldBlock for up to 100 ms within the original 3 s budget. Keep the size
limit, require EOF and a matching exit status, and reject persistent writers.
The original failures precede the passing runs below.

<details>
<summary>Transcript 33 · 291 lines</summary>

```text
cargo test --offline -j 1
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 21.03s
     Running unittests src/main.rs (target/debug/deps/fps_overlay-7e844f2cfe54fa3b)

running 122 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test backend::tests::qualification_is_exact_and_experiments_stop_at_sdk_boundary ... ok
test backend::probe::tests::unknown_exit_status_stops_selection ... ok
test binder::surface_flinger::tests::supervised_fixture ... ignored, use tests/m6j_listener.py: checked local fixture, no platform service
test backend::probe::tests::exact_reply_and_successful_exit_must_agree_with_candidate ... FAILED
test backend::probe::tests::an_open_writer_cannot_block_or_certify_a_reply_after_exit ... ok
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test dispatcher::tests::removal_distinguishes_other_identifiers_from_renamed_layers ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::parse_child_tasks_structured ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test dispatcher::tests::versioned_dispatcher_requires_both_live_lists_and_one_exact_owner ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test fps::fmt_tests::half_up_ties ... ok
test input::replay::both_finished_formats_survive_short_writes ... ok
test input::replay::dispatch_and_consumer_message_contracts ... ok
test input::replay::do_not_guess_the_wire_or_change_bases_mid_gesture ... ok
test input::replay::malformed_secondary_pointer_cannot_pin_a_layout ... ok
test fps::fmt_tests::integer_rounding ... ok
test input::tests::ack_layout ... ok
test input::tests::ack_queue_retains_packets_until_whole_send_succeeds ... ok
test input::tests::ack_queue_survives_real_seqpacket_backpressure ... ok
test dispatcher::tests::require_one_matching_window_and_responsive_channel ... ok
test input::replay::raw_rotations_follow_the_selected_wire ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test input::tests::golden_landscape ... ok
test input::tests::aosp_pointer_base_168 ... ok
test input::tests::golden_portrait ... ok
test input::tests::rejects_duplicate_ids_and_unsupported_fixed_body ... ok
test input::replay::motion_lengths_counts_and_actions ... ok
test input::tests::golden_reverse_landscape ... ok
test input::tests::rejects_incomplete_records_and_invalid_pointer_counts ... ok
test input::tests::rejects_truncated_and_nonmotion ... ok
test layer::identity::tests::a_second_buffer_needs_no_window_metadata_to_be_ambiguous ... ok
test layer::identity::tests::blast_focus_is_on_child_below_leaf_task ... ok
test input::tests::validate_every_pointer_and_action_on_both_layouts ... ok
test layer::identity::tests::exact_name_is_not_identity ... ok
test input::tests::multi_pointer_selection ... ok
test input::tests::rejects_nonfinite_coords ... ok
test backend::probe::tests::failed_full_trial_requires_removal_after_death_before_retry ... ok
test input::tests::backpressure_cannot_extend_deadline_or_grow_queue ... ok
test layer::identity::tests::reject_overlay_system_hidden_or_unfocused_content ... ok
test layer::timing::tests::fence_endpoints_count_latches_across_variable_refresh_once ... ok
test layer::identity::tests::require_unique_identity_and_primary_focus_across_entire_snapshot ... ok
test layer::tests::bracketed_latency_requires_stable_layer_and_unbroken_evidence ... ok
test layer::timing::tests::replacement_invalid_gaps_and_unstable_fields_cannot_make_endpoints ... ok
test layer::timing::tests::no_fence_evidence_no_sample_even_at_regular_intervals ... ok
test backend::probe::tests::timeout_and_cancellation_kill_reap_and_check_input_even_after_stdout_eof ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test layer::timing::tests::idle_expires_anchor_and_stale_pending_transitions ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test layer::timing::tests::require_one_complete_well_formed_history ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test layer::timing::tests::ring_wrap_retains_a_unique_pivot_and_stable_ready_values ... ok
test layer_metric_is_explicit_and_cannot_be_hidden_or_simulated ... ok
test live::tests::layer_readings_never_cross_layer_or_focus_generations ... ok
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
test live::tests::measurement_requires_both_focus_and_a_current_sample ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
test model::tests::clamp_edges ... ok
test live::tests::unavailable_and_unbundled_sources_do_not_start_a_live_session ... ok
test model::tests::rotation_recovers_overlay_without_a_touch ... ok
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test model::tests::nonfinite_state_rejected_and_clamped ... ok
test model::tests::slop_diagonal_exact ... ok
test model::tests::tap_without_drag ... ok
test registry::tests::source_does_not_depend_on_graphics_or_guess_at_a_neighbor ... ok
test model::tests::slop_boundary ... ok
test render::tests::circle_corners_transparent_center_opaque ... ok
test model::tests::multi_pointer_active_only ... ok
test terminal_cli ... ok
test tests::cli_edge_cases_exit2 ... ok
test render::tests::premultiplied_alpha_scales_rgb ... ok
test render::tests::pill_corners_transparent_center_opaque ... ok
test tests::cli_spec_flags ... ok
test tests::cli_verbose_flag ... ok
test tests::cli_rejects_nonfinite_and_huge_hold ... ok
test tests::fps_color_rgba_byte_order ... ok
test tests::cli_help_is_flag_token_not_value ... ok
test tests::pollhup_on_socketpair_peer_close ... ok
test tests::poll_timeout_exact_not_capped ... ok
test tests::passive_cli_needs_no_loaded_shim ... ok
test tests::synthetic_timer_ignores_expired_binder_timers ... ok
test tests::window_info_profile_table ... ok
test tests::wm_density_prefers_override ... ok
test touch::tests::down_after_rotation_validates_against_new_bounds_and_pins_layout ... ok
test touch::tests::mouse_and_pen_hover_neither_break_a_drag_nor_choose_its_layout ... ok
test touch::tests::seqpacket_drag_cancel_and_malformed_input ... ok
test touch::tests::timeline_gets_no_reply_and_invalid_dispatch_cancels_drag ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok
test layer::identity::tests::reject_damage_and_unbounded_or_inconsistent_trees ... ok
test tests::wake_eventfd_is_valid ... ok
test touch::tests::all_wires_keep_reply_order_and_receipt_time_across_backpressure ... ok
test model::tests::failed_rename_removes_only_our_temp_file ... ok
test model::tests::state_roundtrip_atomic ... ok
test layer::tests::worker_discards_history_after_retarget_and_stops_after_denial ... ok

failures:

---- backend::probe::tests::exact_reply_and_successful_exit_must_agree_with_candidate stdout ----

thread 'backend::probe::tests::exact_reply_and_successful_exit_must_agree_with_candidate' (14635) panicked at src/backend/probe.rs:185:17:
no parent input check expected for draw or certified success
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace


failures:
    backend::probe::tests::exact_reply_and_successful_exit_must_agree_with_candidate

test result: FAILED. 118 passed; 1 failed; 3 ignored; 0 measured; 0 filtered out; finished in 0.40s

error: test failed, to rerun pass `--bin fps-overlay`
exit=101
cargo test --offline -j 1
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 3.13s
     Running unittests src/main.rs (target/debug/deps/fps_overlay-7e844f2cfe54fa3b)

running 122 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::supervised_fixture ... ignored, use tests/m6j_listener.py: checked local fixture, no platform service
test backend::tests::qualification_is_exact_and_experiments_stop_at_sdk_boundary ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test binder::tests::parse_child_tasks_structured ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test dispatcher::tests::removal_distinguishes_other_identifiers_from_renamed_layers ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test backend::probe::tests::unknown_exit_status_stops_selection ... ok
test backend::probe::tests::an_open_writer_cannot_block_or_certify_a_reply_after_exit ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test dispatcher::tests::versioned_dispatcher_requires_both_live_lists_and_one_exact_owner ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test fps::fmt_tests::integer_rounding ... ok
test dispatcher::tests::require_one_matching_window_and_responsive_channel ... ok
test fps::fmt_tests::half_up_ties ... ok
test input::replay::both_finished_formats_survive_short_writes ... ok
test input::replay::do_not_guess_the_wire_or_change_bases_mid_gesture ... ok
test input::replay::malformed_secondary_pointer_cannot_pin_a_layout ... ok
test input::replay::raw_rotations_follow_the_selected_wire ... ok
test input::replay::dispatch_and_consumer_message_contracts ... ok
test input::tests::ack_layout ... ok
test input::tests::ack_queue_survives_real_seqpacket_backpressure ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test input::replay::motion_lengths_counts_and_actions ... ok
test input::tests::ack_queue_retains_packets_until_whole_send_succeeds ... ok
test input::tests::golden_landscape ... ok
test input::tests::golden_reverse_landscape ... ok
test input::tests::backpressure_cannot_extend_deadline_or_grow_queue ... ok
test input::tests::multi_pointer_selection ... ok
test input::tests::golden_portrait ... ok
test input::tests::rejects_nonfinite_coords ... ok
test input::tests::aosp_pointer_base_168 ... ok
test input::tests::rejects_duplicate_ids_and_unsupported_fixed_body ... ok
test input::tests::rejects_incomplete_records_and_invalid_pointer_counts ... ok
test layer::identity::tests::blast_focus_is_on_child_below_leaf_task ... ok
test input::tests::validate_every_pointer_and_action_on_both_layouts ... ok
test input::tests::rejects_truncated_and_nonmotion ... ok
test backend::probe::tests::timeout_and_cancellation_kill_reap_and_check_input_even_after_stdout_eof ... ok
test layer::identity::tests::a_second_buffer_needs_no_window_metadata_to_be_ambiguous ... ok
test layer::identity::tests::exact_name_is_not_identity ... ok
test layer::identity::tests::reject_overlay_system_hidden_or_unfocused_content ... ok
test backend::probe::tests::exact_reply_and_successful_exit_must_agree_with_candidate ... FAILED
test layer::tests::bracketed_latency_requires_stable_layer_and_unbroken_evidence ... ok
test layer::identity::tests::require_unique_identity_and_primary_focus_across_entire_snapshot ... ok
test layer::timing::tests::fence_endpoints_count_latches_across_variable_refresh_once ... ok
test layer::timing::tests::idle_expires_anchor_and_stale_pending_transitions ... ok
test layer::timing::tests::no_fence_evidence_no_sample_even_at_regular_intervals ... ok
test layer::timing::tests::replacement_invalid_gaps_and_unstable_fields_cannot_make_endpoints ... ok
test layer::timing::tests::require_one_complete_well_formed_history ... ok
test layer::timing::tests::ring_wrap_retains_a_unique_pivot_and_stable_ready_values ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test layer_metric_is_explicit_and_cannot_be_hidden_or_simulated ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
test live::tests::layer_readings_never_cross_layer_or_focus_generations ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::measurement_requires_both_focus_and_a_current_sample ... ok
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
test live::tests::unavailable_and_unbundled_sources_do_not_start_a_live_session ... ok
test model::tests::clamp_edges ... ok
test model::tests::rotation_recovers_overlay_without_a_touch ... ok
test model::tests::multi_pointer_active_only ... ok
test model::tests::slop_boundary ... ok
test model::tests::slop_diagonal_exact ... ok
test model::tests::tap_without_drag ... ok
test registry::tests::source_does_not_depend_on_graphics_or_guess_at_a_neighbor ... ok
test render::tests::circle_corners_transparent_center_opaque ... ok
test layer::identity::tests::reject_damage_and_unbounded_or_inconsistent_trees ... ok
test backend::probe::tests::failed_full_trial_requires_removal_after_death_before_retry ... ok
test render::tests::premultiplied_alpha_scales_rgb ... ok
test terminal_cli ... ok
test tests::cli_edge_cases_exit2 ... ok
test tests::cli_rejects_nonfinite_and_huge_hold ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok
test tests::cli_help_is_flag_token_not_value ... ok
test tests::cli_spec_flags ... ok
test tests::passive_cli_needs_no_loaded_shim ... ok
test tests::fps_color_rgba_byte_order ... ok
test tests::poll_timeout_exact_not_capped ... ok
test tests::cli_verbose_flag ... ok
test tests::synthetic_timer_ignores_expired_binder_timers ... ok
test tests::wake_eventfd_is_valid ... ok
test tests::pollhup_on_socketpair_peer_close ... ok
test tests::window_info_profile_table ... ok
test render::tests::pill_corners_transparent_center_opaque ... ok
test tests::wm_density_prefers_override ... ok
test touch::tests::down_after_rotation_validates_against_new_bounds_and_pins_layout ... ok
test touch::tests::mouse_and_pen_hover_neither_break_a_drag_nor_choose_its_layout ... ok
test touch::tests::seqpacket_drag_cancel_and_malformed_input ... ok
test touch::tests::timeline_gets_no_reply_and_invalid_dispatch_cancels_drag ... ok
test touch::tests::all_wires_keep_reply_order_and_receipt_time_across_backpressure ... ok
test model::tests::failed_rename_removes_only_our_temp_file ... ok
test model::tests::nonfinite_state_rejected_and_clamped ... ok
test model::tests::state_roundtrip_atomic ... ok
test layer::tests::worker_discards_history_after_retarget_and_stops_after_denial ... ok

failures:

---- backend::probe::tests::exact_reply_and_successful_exit_must_agree_with_candidate stdout ----

thread 'backend::probe::tests::exact_reply_and_successful_exit_must_agree_with_candidate' (20288) panicked at src/backend/probe.rs:211:13:
"printf error:denied": Err(Rejected("pipe: Try again (os error 11)"))
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace


failures:
    backend::probe::tests::exact_reply_and_successful_exit_must_agree_with_candidate

test result: FAILED. 118 passed; 1 failed; 3 ignored; 0 measured; 0 filtered out; finished in 0.41s

error: test failed, to rerun pass `--bin fps-overlay`
exit=101
```

</details>

The three ignored tests in each normal suite require native fixtures.
The two explicit runners below cover them on both listener revisions;
they do not invoke a platform listener service.

<details>
<summary>Transcript 34 · 350 lines</summary>

```text
cargo test --offline -j 1
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 10.42s
     Running unittests src/main.rs (target/debug/deps/fps_overlay-7e844f2cfe54fa3b)

running 122 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::supervised_fixture ... ignored, use tests/m6j_listener.py: checked local fixture, no platform service
test backend::tests::qualification_is_exact_and_experiments_stop_at_sdk_boundary ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test backend::probe::tests::unknown_exit_status_stops_selection ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test dispatcher::tests::removal_distinguishes_other_identifiers_from_renamed_layers ... ok
test binder::tests::parse_child_tasks_structured ... ok
test dispatcher::tests::versioned_dispatcher_requires_both_live_lists_and_one_exact_owner ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test dispatcher::tests::require_one_matching_window_and_responsive_channel ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test fps::fmt_tests::half_up_ties ... ok
test input::replay::both_finished_formats_survive_short_writes ... ok
test input::replay::dispatch_and_consumer_message_contracts ... ok
test fps::fmt_tests::integer_rounding ... ok
test input::replay::do_not_guess_the_wire_or_change_bases_mid_gesture ... ok
test input::replay::raw_rotations_follow_the_selected_wire ... ok
test input::replay::malformed_secondary_pointer_cannot_pin_a_layout ... ok
test input::replay::motion_lengths_counts_and_actions ... ok
test backend::probe::tests::timeout_and_cancellation_kill_reap_and_check_input_even_after_stdout_eof ... ok
test input::tests::ack_layout ... ok
test input::tests::ack_queue_retains_packets_until_whole_send_succeeds ... ok
test input::tests::aosp_pointer_base_168 ... ok
test backend::probe::tests::an_open_writer_cannot_block_or_certify_a_reply_after_exit ... ok
test input::tests::backpressure_cannot_extend_deadline_or_grow_queue ... ok
test input::tests::ack_queue_survives_real_seqpacket_backpressure ... ok
test input::tests::golden_landscape ... ok
test input::tests::golden_portrait ... ok
test input::tests::golden_reverse_landscape ... ok
test input::tests::multi_pointer_selection ... ok
test input::tests::rejects_nonfinite_coords ... ok
test input::tests::rejects_incomplete_records_and_invalid_pointer_counts ... ok
test input::tests::rejects_duplicate_ids_and_unsupported_fixed_body ... ok
test input::tests::rejects_truncated_and_nonmotion ... ok
test input::tests::validate_every_pointer_and_action_on_both_layouts ... ok
test layer::identity::tests::a_second_buffer_needs_no_window_metadata_to_be_ambiguous ... ok
test layer::identity::tests::reject_overlay_system_hidden_or_unfocused_content ... ok
test layer::identity::tests::require_unique_identity_and_primary_focus_across_entire_snapshot ... ok
test layer::identity::tests::blast_focus_is_on_child_below_leaf_task ... ok
test backend::probe::tests::failed_full_trial_requires_removal_after_death_before_retry ... ok
test layer::timing::tests::idle_expires_anchor_and_stale_pending_transitions ... ok
test layer::timing::tests::no_fence_evidence_no_sample_even_at_regular_intervals ... ok
test layer::identity::tests::exact_name_is_not_identity ... ok
test layer::timing::tests::require_one_complete_well_formed_history ... ok
test layer::timing::tests::fence_endpoints_count_latches_across_variable_refresh_once ... ok
test layer_metric_is_explicit_and_cannot_be_hidden_or_simulated ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test layer::timing::tests::ring_wrap_retains_a_unique_pivot_and_stable_ready_values ... ok
test layer::tests::bracketed_latency_requires_stable_layer_and_unbroken_evidence ... ok
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test layer::timing::tests::replacement_invalid_gaps_and_unstable_fields_cannot_make_endpoints ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
test live::tests::measurement_requires_both_focus_and_a_current_sample ... ok
test live::tests::layer_readings_never_cross_layer_or_focus_generations ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
test live::tests::unavailable_and_unbundled_sources_do_not_start_a_live_session ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test model::tests::clamp_edges ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test model::tests::multi_pointer_active_only ... ok
test model::tests::nonfinite_state_rejected_and_clamped ... ok
test model::tests::slop_diagonal_exact ... ok
test model::tests::slop_boundary ... ok
test model::tests::tap_without_drag ... ok
test registry::tests::source_does_not_depend_on_graphics_or_guess_at_a_neighbor ... ok
test render::tests::circle_corners_transparent_center_opaque ... ok
test model::tests::rotation_recovers_overlay_without_a_touch ... ok
test render::tests::premultiplied_alpha_scales_rgb ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok
test render::tests::pill_corners_transparent_center_opaque ... ok
test terminal_cli ... ok
test tests::cli_help_is_flag_token_not_value ... ok
test tests::cli_rejects_nonfinite_and_huge_hold ... ok
test tests::cli_verbose_flag ... ok
test tests::cli_spec_flags ... ok
test tests::cli_edge_cases_exit2 ... ok
test tests::fps_color_rgba_byte_order ... ok
test tests::poll_timeout_exact_not_capped ... ok
test tests::synthetic_timer_ignores_expired_binder_timers ... ok
test tests::pollhup_on_socketpair_peer_close ... ok
test tests::wake_eventfd_is_valid ... ok
test tests::wm_density_prefers_override ... ok
test tests::window_info_profile_table ... ok
test tests::passive_cli_needs_no_loaded_shim ... ok
test touch::tests::down_after_rotation_validates_against_new_bounds_and_pins_layout ... ok
test touch::tests::all_wires_keep_reply_order_and_receipt_time_across_backpressure ... ok
test touch::tests::mouse_and_pen_hover_neither_break_a_drag_nor_choose_its_layout ... ok
test touch::tests::seqpacket_drag_cancel_and_malformed_input ... ok
test touch::tests::timeline_gets_no_reply_and_invalid_dispatch_cancels_drag ... ok
test layer::identity::tests::reject_damage_and_unbounded_or_inconsistent_trees ... ok
test model::tests::failed_rename_removes_only_our_temp_file ... ok
test backend::probe::tests::exact_reply_and_successful_exit_must_agree_with_candidate ... ok
test model::tests::state_roundtrip_atomic ... ok
test layer::tests::worker_discards_history_after_retarget_and_stops_after_denial ... ok

test result: ok. 119 passed; 0 failed; 3 ignored; 0 measured; 0 filtered out; finished in 0.48s

exit=0
cargo test --offline -j 1 --no-default-features --target-dir target/terminal
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 6.77s
     Running unittests src/main.rs (target/terminal/debug/deps/fps_overlay-aded842a6adcb87e)

running 63 tests
test binder::surface_flinger::tests::death_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::native_fixture ... ignored, use tests/m6d_listener.py: requires the isolated native fixture
test binder::surface_flinger::tests::supervised_fixture ... ignored, use tests/m6j_listener.py: checked local fixture, no platform service
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::missing_live_helpers_disable_the_client ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test binder::surface_flinger::tests::rejects_bad_tables_and_unsupported_devices_before_service_lookup ... ok
test binder::tests::parse_child_tasks_structured ... ok
test binder::tests::unavailable_binder_keeps_focus_fallback_and_disables_transactions ... ok
test binder::tests::bounded_status_and_truncated_focus_replies ... ok
test binder::tests::focus_and_window_attach_only_to_their_own_services ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::parcel_bounds_reject_impossible_or_misaligned_offsets ... ok
test dumpsys::tests::captured_markers_are_independent ... ok
test dumpsys::tests::malformed_or_conflicting_evidence_invalidates_the_snapshot ... ok
test dumpsys::tests::never_returns_a_partial_or_denied_result ... ok
test dumpsys::tests::rejects_wrong_or_unattributed_display ... ok
test layer::identity::tests::a_second_buffer_needs_no_window_metadata_to_be_ambiguous ... ok
test layer::identity::tests::blast_focus_is_on_child_below_leaf_task ... ok
test layer::identity::tests::exact_name_is_not_identity ... ok
test dumpsys::tests::stack_and_root_task_dumps_keep_the_resumed_child ... ok
test dumpsys::tests::simultaneous_resumes_need_a_unique_focused_leaf ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test fps::fmt_tests::half_up_ties ... ok
test fps::fmt_tests::integer_rounding ... ok
test layer::identity::tests::reject_overlay_system_hidden_or_unfocused_content ... ok
test layer::tests::bracketed_latency_requires_stable_layer_and_unbroken_evidence ... ok
test layer::identity::tests::require_unique_identity_and_primary_focus_across_entire_snapshot ... ok
test layer::timing::tests::no_fence_evidence_no_sample_even_at_regular_intervals ... ok
test layer::timing::tests::fence_endpoints_count_latches_across_variable_refresh_once ... ok
test layer::timing::tests::idle_expires_anchor_and_stale_pending_transitions ... ok
test layer_metric_is_explicit_and_cannot_be_hidden_or_simulated ... ok
test layer::timing::tests::require_one_complete_well_formed_history ... ok
test layer::timing::tests::replacement_invalid_gaps_and_unstable_fields_cannot_make_endpoints ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test live::tests::idle_expires_current_value_only_and_rejects_stale_or_invalid_timestamps ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test live::tests::late_dump_cannot_override_new_focus_or_a_reconnected_session ... ok
test live::tests::layer_readings_never_cross_layer_or_focus_generations ... ok
test layer::timing::tests::ring_wrap_retains_a_unique_pivot_and_stable_ready_values ... ok
test live::tests::listener_gain_that_triggered_failed_removal_is_retried_without_a_snapshot ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test live::tests::measurement_requires_both_focus_and_a_current_sample ... ok
test live::tests::malformed_registration_is_retired_before_retarget_and_shutdown_is_idempotent ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::missing_provider_keeps_listener_and_asynchronous_dump_independent ... ok
test dumpsys::command::tests::reject_overflow_instead_of_parsing_a_valid_prefix ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::new_listener_gain_during_removal_backoff_survives_without_snapshot_access ... ok
test live::tests::provider_recovers_without_tearing_down_focus_or_accepting_an_old_source ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test live::tests::removal_denial_permanently_disables_only_the_provider ... ok
test registry::tests::source_does_not_depend_on_graphics_or_guess_at_a_neighbor ... ok
test live::tests::transient_focus_lookup_miss_polls_during_backoff_then_subscribes ... ok
test live::tests::unavailable_and_unbundled_sources_do_not_start_a_live_session ... ok
test live::tests::superseded_dump_latches_permission_denial_but_not_task ... ok
test terminal_cli ... ok
test layer::identity::tests::reject_damage_and_unbounded_or_inconsistent_trees ... ok
test live::tests::provider_retry_does_not_accept_a_pre_restart_snapshot ... ok
test dumpsys::command::tests::deadline_bounds_both_blocked_stdout_and_a_child_alive_after_eof ... ok
test layer::tests::worker_discards_history_after_retarget_and_stops_after_denial ... ok

test result: ok. 60 passed; 0 failed; 3 ignored; 0 measured; 0 filtered out; finished in 0.37s

exit=0
python3 -B -S tests/m6d_listener.py
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 5.45s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=7 generation=2
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=42 generation=3
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=unavailable reason=addFpsListener denied (READ_FRAME_BUFFER)
live unavailable: addFpsListener denied (READ_FRAME_BUFFER)
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=sf_listener metric=task_fps state=unavailable reason=removeFpsListener denied (READ_FRAME_BUFFER)
live unavailable: removeFpsListener denied (READ_FRAME_BUFFER)
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS registration failed; re-seed in 2s
live unavailable: FPS registration failed; re-seed in 2s
FPS callback unregistered task=7 generation=1
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS service disconnected
live unavailable: FPS service disconnected
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=3; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=7 generation=3
M6d native fixture API 31: PASS
test binder::surface_flinger::tests::native_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 62 filtered out; finished in 0.05s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.06s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
M6d death fixture API 31: PASS
test binder::surface_flinger::tests::death_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 62 filtered out; finished in 0.04s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.03s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS unregister failed; retry in 2s
live unavailable: FPS unregister failed; retry in 2s
FPS callback unregistered task=42 generation=1
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=7 generation=2
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=3; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=42 generation=3
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=unavailable reason=addFpsListener denied (READ_FRAME_BUFFER)
live unavailable: addFpsListener denied (READ_FRAME_BUFFER)
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=42 (stats reset)
FPS callback registered task=42 generation=1; waiting for first sample
measurement source=sf_listener metric=task_fps state=unavailable reason=removeFpsListener denied (READ_FRAME_BUFFER)
live unavailable: removeFpsListener denied (READ_FRAME_BUFFER)
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS registration failed; re-seed in 2s
live unavailable: FPS registration failed; re-seed in 2s
FPS callback unregistered task=7 generation=1
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=2; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
measurement source=sf_listener metric=task_fps state=unavailable reason=FPS service disconnected
live unavailable: FPS service disconnected
measurement source=sf_listener metric=task_fps state=waiting reason=focus
measurement source=sf_listener metric=task_fps state=waiting reason=first sample
live focus task=7 (stats reset)
FPS callback registered task=7 generation=3; waiting for first sample
measurement source=sf_listener metric=task_fps state=active
FPS callback unregistered task=7 generation=3
M6d native fixture API 32: PASS
test binder::surface_flinger::tests::native_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 62 filtered out; finished in 0.04s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.08s
     Running unittests src/main.rs (target/m6/terminal/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
M6d death fixture API 32: PASS
test binder::surface_flinger::tests::death_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 62 filtered out; finished in 0.05s

exit=0
python3 -B -S tests/m6j_listener.py
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.40s
     Running unittests src/main.rs (target/m6/worker/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
M6j supervised fixture API 31: PASS (16 workers, bounded wait, reaping, recovery)
test binder::surface_flinger::tests::supervised_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 62 filtered out; finished in 4.64s

    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.14s
     Running unittests src/main.rs (target/m6/worker/aarch64-linux-android/debug/deps/fps_overlay-186a0523ab924b53)

running 1 test
M6j supervised fixture API 32: PASS (16 workers, bounded wait, reaping, recovery)
test binder::surface_flinger::tests::supervised_fixture ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 62 filtered out; finished in 4.60s

exit=0
```

</details>

### Portable kit checks and evidence review

M5w uses its original review path. M6j uses simulated ADB replies for the
collection, cancellation, identity, damage and offline replay tests. Finally
extract all ten real kits, check the trusted receipts and run the passive
report locally from the SDK 36.0 copy.

<details>
<summary>Transcript 35 · 69 lines</summary>

```text
python3 -B tests/m5w_workflow.py
........
----------------------------------------------------------------------
Ran 8 tests in 10.409s

OK
exit=0
python3 -B -S tests/m6j_kit.py
test_failures_and_cleanup (__main__.Kits.test_failures_and_cleanup) ... ok
test_partial_and_damaged (__main__.Kits.test_partial_and_damaged) ... ok
test_profile_and_graphics_evidence (__main__.Kits.test_profile_and_graphics_evidence) ... ok
test_reproducible_and_extractable (__main__.Kits.test_reproducible_and_extractable) ... ok
test_returned_runs (__main__.Kits.test_returned_runs) ... ok

----------------------------------------------------------------------
Ran 5 tests in 6.461s

OK
exit=0
python3 -B -S scripts/m6j_kit.py prepare --sdk all
9df0a95dc4961461078c66f2927b7eef03bd02b34e991d6ba2a85baa982c3a62  fps-sdk30.zip
b221ff252a7f50c3dd99986f1cdd565f4fdf4d1d9992339b6b438c979f119212  fps-sdk31.zip
edc3a43d9e54cbe4f5d9f003481ae737897d07858642b367f616d811ea4d30e0  fps-sdk32.zip
99073e11b97dd7e6dc4125d2449bbf426862c9dc5fe35eb56886682765b07197  fps-sdk33.zip
301057d5ba0a6c925aa1ea6d9c168e4db8cc3a258d664aec4d267331c484cec9  fps-sdk34.zip
244d8d381790aad7e7cc06658099785f8fac2a7f3b739ba5e4b8fe3826e61a9d  fps-sdk35.zip
68c4feb31036ef9c4d4bc0d271a8e1ddfae271352a8e78c38729339da7a7594c  fps-sdk36.0.zip
bbf978bd2ab153707114cb3ec79a5c54fae44201090ef4667a7a5692a292bea8  fps-sdk36.1.zip
e6581576dd9b30c6c06b145babfbefbc03669e985f58600b596338c8aba87813  fps-sdk37.0.zip
21190c7c0732f73dad3edaa502ab80e3a483b8b205a5cdf1058db373c7dee019  fps-sdk37.2.zip
exit=0
python3 -B -S - <<'PY'
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import subprocess, sys
sys.path.insert(0, 'scripts')
import m6j_run as runner
kits = Path('target/m6/kits')
with TemporaryDirectory() as tmp:
    for sdk in runner.SDKS:
        archive = kits / f'fps-sdk{sdk}.zip'
        check = sha256(archive.read_bytes()).hexdigest() + '  ' + archive.name
        assert archive.with_suffix('.zip.sha256').read_text().strip() == check
        root = Path(tmp) / sdk
        with ZipFile(archive) as z:
            z.extractall(root)
        assert (root / 'preparation.json').read_bytes() == (kits / (sdk + '.json')).read_bytes()
        subprocess.run([sys.executable, '-B', '-S', 'run.py', 'check'], cwd=root, check=True, timeout=10)
        if sdk == '36.0':
            exe = root / 'fps-overlay'
            exe.chmod(0o700)
            log = subprocess.check_output([exe, '--compat'], text=True, timeout=10)
            target = dict(sdk='36', sdk_full='36.0', fingerprint='Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys', page=4096)
            print('Local passive report:', runner.passive(log, sdk, target), flush=True)
PY
M6j SDK 30 package 9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324 verified; qualification pending
M6j SDK 31 package 9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324 verified; qualification pending
M6j SDK 32 package 9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324 verified; qualification pending
M6j SDK 33 package 9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324 verified; qualification pending
M6j SDK 34 package 9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324 verified; qualification pending
M6j SDK 35 package 9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324 verified; qualification pending
M6j SDK 36.0 package 9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324 verified; qualification pending
Local passive report: {'profile': True, 'eligible': ['full', 'draw']}
M6j SDK 36.1 package 9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324 verified; qualification pending
M6j SDK 37.0 package 9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324 verified; qualification pending
M6j SDK 37.2 package 9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324 verified; qualification pending
exit=0
```

</details>
