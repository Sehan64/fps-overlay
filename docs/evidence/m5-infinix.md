# Infinix X6873: the first packaged overlay

[Test index](../testing.md) · [How to run the checks](../qualification.md)

The [sanitized transcripts](../testing.md#find-a-run) use example names for
foreground apps. Screenshot paths refer to the private archive.

The first package combined a native launcher and separate graphics backends. The M5g release used the same bytes as the final M5f touch test.

[Baseline](#m5a-infinix-baseline-2026-12-23) · [Loader](#m5b-one-file-loader-2026-12-23) · [Task FPS](#m5c-independent-task-fps-2026-12-23) · [Backends](#m5d-isolated-backends-2026-12-23) ·
[Graphics](#m5e-graphics-2026-12-23) · [Touch](#m5f-touch-2026-12-23) · [Release](#m5g-release-2026-12-23) · [Soak](#packaged-live-soak) ·
[Cleanup](#final-device-state-and-rollback-identity)

## M5a Infinix baseline (2026-12-23)

The [raw schema 2 report](../m5a-infinix.json) is stdout from the final probe.
It lists all 268 imports with candidate providers and all eight library build
IDs. All eight framework codes resolved. This is a passive comparison on one
4 KiB device. The live measurement below used the existing v4 release, no
app switching script and no display changes. Time to the first observed event
loop log was 320 ms with polling overhead and a warm filesystem cache. PSS fell
between minutes 3 and 4. The samples do not establish why. No sustained growth
in PSS or FDs in the final six minutes. This was not a battery measurement.

```text
$ ./scripts/build_compat_probe.sh
== readelf -d probes/fps-overlay-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 59K Dec 23 01:31 probes/fps-overlay-compat
exit=0
$ python3 tests/compat_probe.py
PASS complete, absent, weak, conflicting providers, version mismatch, stripped, malformed, unreadable
exit=0
$ adb push probes/fps-overlay-compat /data/local/tmp/m5a-compat
probes/fps-overlay-compat: 1 file pushed, 0 skipped. 181.1 MB/s (59776 bytes in 0.000s)
exit=0
$ adb shell chmod 755 /data/local/tmp/m5a-compat
exit=0
$ adb shell /data/local/tmp/m5a-compat --json > cache/m5a.json
exit=0
$ adb shell rm -f /data/local/tmp/m5a-compat
exit=0
$ adb shell sh -s < scripts/compat_baseline.sh
9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d  /data/local/tmp/fps-overlay
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
pid=18793 start_uptime=52233.50 ready_uptime=52233.82
uptime_s Pss_kB FDs threads user_ticks system_ticks
52233.82 20149 25 4 5 7
52293.89 20138 26 4 33 42
52353.95 20031 26 4 71 80
52414.04 18591 26 4 111 120
52474.13 2134 27 4 141 157
52534.24 1959 27 4 169 187
52594.32 1967 27 4 203 219
52654.38 1958 27 4 240 258
52714.45 1952 27 4 277 297
52774.53 1940 27 4 310 330
52834.59 1940 27 4 330 351
exit=0
$ adb shell pidof fps-overlay
18793
exit=0
```

## M5b one-file loader (2026-12-23)

**Pass on Infinix X6873, Android 16, 4 KiB pages.** Local tests ran in Termux
on the same phone. The second run used adb shell, UID 2000, enforcing, no su.
No screenshot applies to this command-line probe. Source lives in
[probes/loader](../../probes/loader) and [scripts/loader_bundle.py](../../scripts/loader_bundle.py).
The final 36,456-byte executable loaded two test DSOs from its own read-only
file descriptor. Their entry points shared a name and remained local. The
launcher checked loaded objects for ART and libandroid_runtime. Neither was
reported. The public-domain SHA-256 code in third_party/xz-sha256 comes from
XZ Utils 5.2.5 with a local adapter for the standalone build.

The nested exit=1 lines below are expected fixture rejections. They exercise
truncation, index integrity, duplicate ID, incompatible declared ABI, bad
offset and length, payload corruption, wrong ELF machine, missing dependency,
unresolved import, wrong table ABI and short table. Backends with load or table
failures left backend 2 usable. The harness staged replacements in the same
directory, checked the transferred digest, renamed validated revisions and
reinstalled the original bytes for rollback. Only the probe was updated.

The API 33 symbol checks use the NDK stubs. LOAD alignment checks cover both
page sizes statically. No 16 KiB device or emulator was available. This run
qualifies the loader mechanism on the measured firmware only. It does not
exercise private graphics dependencies, which are scheduled for M5d.

<details>
<summary>Transcript 1 · 181 lines</summary>

```text
$ target/loader-probe/fps-loader-probe --compat
package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3520
backend=2 abi=1 offset=32768 length=3520
exit=0
$ target/loader-probe/fps-loader-probe --run
package=1 page=4096 entries=2 mode=run
backend=1 result=11 local=yes
backend=2 result=21 local=yes
exit=0
$ python3 -B tests/loader_probe.py
launcher: API 33 checked 21 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_probe_1.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
libfps_probe_2.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
target/loader-probe/fps-loader-probe bytes=36456 sha256=a7abea877642f945f2cf8504e20239e7590fc7e8ce6fabfa246e9ca4b9c0b429
initial sha256=a7abea877642f945f2cf8504e20239e7590fc7e8ce6fabfa246e9ca4b9c0b429
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3520
backend=2 abi=1 offset=32768 length=3520
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=11 local=yes
backend=2 result=21 local=yes
libfps_probe_1.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
libfps_probe_2.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
update sha256=fb91d9a98e1d49fc85ea9fb2d41a50a1abfed6bc016a9868e65fe740a605ab73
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
--run exit=1 backend=1 load failed: dlopen failed: library "libfps_probe_99.so" not found: needed by /data/data/com.termux/files/usr/tmp/tmpio1y0n0y/local/probe.next in namespace (default)
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
--run exit=1 backend=1 load failed: dlopen failed: cannot locate symbol "fps_probe_unavailable" referenced by "/data/data/com.termux/files/usr/tmp/tmpio1y0n0y/local/probe.next"...
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
--run exit=1 backend=1 incompatible table
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
--run exit=1 backend=1 incompatible table
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
rollback sha256=a7abea877642f945f2cf8504e20239e7590fc7e8ce6fabfa246e9ca4b9c0b429
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3520
backend=2 abi=1 offset=32768 length=3520
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=11 local=yes
backend=2 result=21 local=yes
PASS package checks, isolated loads, update, rejection, rollback and cleanup
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getprop ro.build.fingerprint
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell wm size
Physical size: 1224x2720
exit=0
$ adb shell getconf PAGE_SIZE
4096
exit=0
$ adb shell pidof fps-overlay
18793
exit=0
$ adb shell sha256sum /data/local/tmp/fps-overlay
9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d  /data/local/tmp/fps-overlay
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ ./scripts/run_adb.sh --loader-probe
launcher: API 33 checked 21 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_probe_1.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
libfps_probe_2.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
target/loader-probe/fps-loader-probe bytes=36456 sha256=a7abea877642f945f2cf8504e20239e7590fc7e8ce6fabfa246e9ca4b9c0b429
initial sha256=a7abea877642f945f2cf8504e20239e7590fc7e8ce6fabfa246e9ca4b9c0b429
/data/data/com.termux/files/usr/tmp/tmp_j04bwe0/upload: 1 file pushed, 0 skipped. 52.0 MB/s (36456 bytes in 0.001s)
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3520
backend=2 abi=1 offset=32768 length=3520
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=11 local=yes
backend=2 result=21 local=yes
libfps_probe_1.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
libfps_probe_2.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
update sha256=fb91d9a98e1d49fc85ea9fb2d41a50a1abfed6bc016a9868e65fe740a605ab73
/data/data/com.termux/files/usr/tmp/tmp_j04bwe0/upload: 1 file pushed, 0 skipped. 32.6 MB/s (36456 bytes in 0.001s)
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3520
backend=2 abi=1 offset=32768 length=3520
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=12 local=yes
backend=2 result=22 local=yes
reject corrupt update and keep installed revision
/data/data/com.termux/files/usr/tmp/tmp_j04bwe0/upload: 1 file pushed, 0 skipped. 18.4 MB/s (36455 bytes in 0.002s)
--help exit=0 usage: fps-loader-probe --compat | --run
--run exit=1 package: invalid footer
/data/data/com.termux/files/usr/tmp/tmp_j04bwe0/upload: 1 file pushed, 0 skipped. 49.9 MB/s (36456 bytes in 0.001s)
--run exit=1 package: index digest mismatch
/data/data/com.termux/files/usr/tmp/tmp_j04bwe0/upload: 1 file pushed, 0 skipped. 68.7 MB/s (36456 bytes in 0.001s)
--run exit=1 package: duplicate backend
/data/data/com.termux/files/usr/tmp/tmp_j04bwe0/upload: 1 file pushed, 0 skipped. 61.0 MB/s (36456 bytes in 0.001s)
--run exit=1 package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
backend=1 unsupported ABI
/data/data/com.termux/files/usr/tmp/tmp_j04bwe0/upload: 1 file pushed, 0 skipped. 87.9 MB/s (36456 bytes in 0.000s)
--run exit=1 package: invalid payload range
/data/data/com.termux/files/usr/tmp/tmp_j04bwe0/upload: 1 file pushed, 0 skipped. 131.8 MB/s (36456 bytes in 0.000s)
--run exit=1 package: invalid payload range
/data/data/com.termux/files/usr/tmp/tmp_j04bwe0/upload: 1 file pushed, 0 skipped. 41.4 MB/s (36456 bytes in 0.001s)
--run exit=1 package: payload digest mismatch
/data/data/com.termux/files/usr/tmp/tmp_j04bwe0/upload: 1 file pushed, 0 skipped. 133.6 MB/s (36456 bytes in 0.000s)
--run exit=1 package: invalid backend ELF
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=12 local=yes
backend=2 result=22 local=yes
libfps_probe_99.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
/data/data/com.termux/files/usr/tmp/tmp_j04bwe0/upload: 1 file pushed, 0 skipped. 92.6 MB/s (36456 bytes in 0.000s)
--help exit=0 usage: fps-loader-probe --compat | --run
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3584
backend=2 abi=1 offset=32768 length=3520
--run exit=1 backend=1 load failed: dlopen failed: library "libfps_probe_99.so" not found: needed by /data/local/tmp/fps-loader.skCBUZ/probe.next in namespace (default)
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
/data/data/com.termux/files/usr/tmp/tmp_j04bwe0/upload: 1 file pushed, 0 skipped. 64.8 MB/s (36456 bytes in 0.001s)
--run exit=1 backend=1 load failed: dlopen failed: cannot locate symbol "fps_probe_unavailable" referenced by "/data/local/tmp/fps-loader.skCBUZ/probe.next"...
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
/data/data/com.termux/files/usr/tmp/tmp_j04bwe0/upload: 1 file pushed, 0 skipped. 45.5 MB/s (36456 bytes in 0.001s)
--run exit=1 backend=1 incompatible table
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
/data/data/com.termux/files/usr/tmp/tmp_j04bwe0/upload: 1 file pushed, 0 skipped. 84.8 MB/s (36456 bytes in 0.000s)
--run exit=1 package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
backend=1 incompatible table
rollback sha256=a7abea877642f945f2cf8504e20239e7590fc7e8ce6fabfa246e9ca4b9c0b429
/data/data/com.termux/files/usr/tmp/tmp_j04bwe0/upload: 1 file pushed, 0 skipped. 72.9 MB/s (36456 bytes in 0.000s)
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3520
backend=2 abi=1 offset=32768 length=3520
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=11 local=yes
backend=2 result=21 local=yes
PASS package checks, isolated loads, update, rejection, rollback and cleanup
exit=0
$ adb shell pidof fps-overlay
18793
exit=0
$ adb shell sha256sum /data/local/tmp/fps-overlay
9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d  /data/local/tmp/fps-overlay
exit=0
$ adb shell /data/local/tmp/fps_overlay.sh --status
running pid=18793 log=/data/local/tmp/fps_overlay.log
exit=0
$ sh -n scripts/run_adb.sh
exit=0
```

</details>

## M5c independent task FPS (2026-12-23)

Infinix X6873, Android 16, adb shell, no su or screenshots. The independent
terminal build and the combined v4 client both passed. The on-device run below
exercised A → Settings → A, generations and balanced teardown, a missing stack
listener with failed seed, and one pool in the combined client. Service death,
late callbacks, protocol errors and permission denials were simulated locally;
system_server was not restarted. Earlier setup runs could not find a resumed
activity while dozing, and the first log assertion matched the word FAIL inside
the test hook name. The harness retries foreground detection and checks actual
failure lines. These are the completed runs before M5d packaging.

<details>
<summary>Transcript 2 · 228 lines</summary>

```text
$ ./scripts/build.sh
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 18.97s
== readelf -d target/aarch64-linux-android/release/fps-overlay
  0x0000000000000001 (NEEDED)          Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)          Shared library: [libgui.so]
  0x0000000000000001 (NEEDED)          Shared library: [libbinder.so]
  0x0000000000000001 (NEEDED)          Shared library: [libutils.so]
  0x0000000000000001 (NEEDED)          Shared library: [libnativewindow.so]
  0x0000000000000001 (NEEDED)          Shared library: [libc++.so]
  0x0000000000000001 (NEEDED)          Shared library: [libc.so]
  0x0000000000000001 (NEEDED)          Shared library: [libbinder_ndk.so]
readelf gate PASS
exit=0
$ ./scripts/build_terminal.sh
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 2.42s
fps-overlay: API 33 checked 101 imports ['LIBBINDER_NDK', 'LIBBINDER_NDK31', 'LIBC'], NEEDED=['libdl.so', 'libc.so', 'libbinder_ndk.so'], 4 LOAD segments 4/16 KiB OK
terminal build: target/terminal/aarch64-linux-android/release/fps-overlay
exit=0
$ adb shell getconf PAGE_SIZE
4096
exit=0
$ adb shell getprop ro.build.fingerprint
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell pidof fps-overlay
exit=1
$ adb shell rm /data/local/tmp/fps-m5c-term
exit=0
$ adb shell wm density
Physical density: 480
Override density: 356
exit=0
$ adb shell wm size
Physical size: 1224x2720
exit=0
$ cache/m5c-resolve
win_register_fps=138
win_unregister_fps=139
atm_register_stack=46
atm_unregister_stack=47
atm_get_focused=31
cb_fps_reported=1
cb_focus_changed=23
cb_moved_to_front=11
fps_resolve: rc=0 dex=6 stored=6 inflated=0 skipped_deflate=0 baddex=0 unreadable=0
exit=0
$ cargo test --offline --no-default-features --quiet --target-dir target/terminal

running 23 tests
.......................
test result: ok. 23 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s

exit=0
$ cargo test --offline --quiet

running 59 tests
...........................................................
test result: ok. 59 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.04s

exit=0
$ git diff --check
exit=0
$ python3 -B tests/m5c_device.py
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5c.XXXXXXXX'
/data/local/tmp/m5c.x3Orp5bB
exit=0
$ adb push target/terminal/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5c.x3Orp5bB/terminal
target/terminal/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 55.5 MB/s (736248 bytes in 0.013s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5c.x3Orp5bB/terminal'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5c.x3Orp5bB/terminal'
79537c72c29d5dad1f90835ab5b9a09029ee066c89be011dfbb378f79884f9a8  /data/local/tmp/m5c.x3Orp5bB/terminal
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5c.x3Orp5bB/combined
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 105.2 MB/s (985832 bytes in 0.009s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5c.x3Orp5bB/combined'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5c.x3Orp5bB/combined'
fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97  /data/local/tmp/m5c.x3Orp5bB/combined
exit=0
$ adb shell '/data/local/tmp/m5c.x3Orp5bB/terminal --help'
usage: fps-overlay [--terminal] [--stats] [--decimal] [--verbose] [--hold-secs N] [-h|--help]
exit=0
$ adb shell '/data/local/tmp/m5c.x3Orp5bB/terminal --terminal --synthetic'
fps-overlay: --synthetic requires graphics
usage: fps-overlay [--terminal] [--stats] [--decimal] [--verbose] [--hold-secs N] [-h|--help]
exit=2
$ adb shell 'dumpsys activity activities | grep -e topResumedActivity -e topDisplayFocusedRootTask | head -5'
    topResumedActivity=ActivityRecord{90424147 u0 example.app4/example.app4.MainActivity t15386}
  topDisplayFocusedRootTask=Task{985358e #15386 type=standard A=10299:example.app4}
exit=0
$ adb shell 'nohup /data/local/tmp/m5c.x3Orp5bB/terminal --terminal --decimal --hold-secs 20 >/data/local/tmp/m5c.x3Orp5bB/live.log 2>&1 </dev/null & echo $!'
3963
exit=0
$ adb shell 'cat /proc/3963/maps | grep -E "lib(art|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
exit=0
$ adb shell 'am start -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
exit=0
$ adb shell 'dumpsys activity activities | grep -e topResumedActivity -e topDisplayFocusedRootTask | head -5'
    topResumedActivity=ActivityRecord{130713062 u0 com.android.settings/com.transsion.settings.homepage.SettingsHomeActivity t15387}
  topDisplayFocusedRootTask=Task{4d7bb7d #15387 type=standard A=1000:com.android.settings.root nonResizable}
exit=0
$ adb shell 'am start --activity-reorder-to-front -n example.app4/example.app4.MainActivity'
Starting: Intent { flg=0x20000 cmp=example.app4/example.app4.MainActivity }
Warning: Activity not started, its current task has been brought to the front
exit=0
$ adb shell 'dumpsys activity activities | grep -e topResumedActivity -e topDisplayFocusedRootTask | head -5'
    topResumedActivity=ActivityRecord{90424147 u0 example.app4/example.app4.MainActivity t15386}
  topDisplayFocusedRootTask=Task{985358e #15386 type=standard A=10299:example.app4}
exit=0
$ adb shell 'kill -TERM 3963'
exit=0
$ adb shell 'cat /data/local/tmp/m5c.x3Orp5bB/live.log'
fps-overlay terminal pid=3963 binderPoolStarts=1
stack listener registered epoch=1
live seed task=15386 (children=Some([15386]) dumpsys_resumed=Some(15386) dumpsys_root=Some(15386))
live focus task=15386 (stats reset)
FPS callback registered task=15386 generation=1; waiting for first sample
live fps task=15386 fps=32.3 samples=1 avg=32.3 min=32.3 max=32.3
live fps task=15386 fps=32.6 samples=2 avg=32.5 min=32.3 max=32.6
live fps task=15386 fps=32.6 samples=3 avg=32.5 min=32.3 max=32.6
live fps task=15386 fps=37.0 samples=4 avg=33.6 min=32.3 max=37.0
live fps task=15386 fps=36.4 samples=5 avg=34.2 min=32.3 max=37.0
FPS callback unregistered task=15386 generation=1
live focus task=15387 (stats reset)
FPS callback registered task=15387 generation=2; waiting for first sample
live fps task=15387 fps=116.8 samples=1 avg=116.8 min=116.8 max=116.8
live fps task=15387 fps=116.8 samples=2 avg=116.8 min=116.8 max=116.8
live fps task=15387 fps=116.8 samples=3 avg=116.8 min=116.8 max=116.8
FPS callback unregistered task=15387 generation=2
live focus task=15386 (stats reset)
FPS callback registered task=15386 generation=3; waiting for first sample
live fps task=15386 fps=19.5 samples=1 avg=19.5 min=19.5 max=19.5
live fps task=15386 fps=56.0 samples=2 avg=37.7 min=19.5 max=56.0
live fps task=15386 fps=46.2 samples=3 avg=40.6 min=19.5 max=56.0
live fps task=15386 fps=41.2 samples=4 avg=40.7 min=19.5 max=56.0
FPS callback unregistered task=15386 generation=3
stack listener unregistered
terminal exiting cleanly
exit=0
PASS terminal A-B-A, reset, registration balance, maps, SIGTERM
$ adb shell 'FPS_OVERLAY_FORCE_NO_STACK=1 FPS_OVERLAY_FORCE_SEED_FAIL=1 /data/local/tmp/m5c.x3Orp5bB/terminal --terminal --hold-secs 2'
fps-overlay terminal pid=4178 binderPoolStarts=1
WARN stack listener Failed(-38); focus poller active (500ms)
[binder] focused_task forced failure (FPS_OVERLAY_FORCE_SEED_FAIL)
live seed task=15386 (children=None dumpsys_resumed=Some(15386) dumpsys_root=Some(15386))
live focus task=15386 (stats reset)
FPS callback registered task=15386 generation=1; waiting for first sample
live fps task=15386 fps=40 samples=1 avg=40 min=40 max=40
[binder] focused_task forced failure (FPS_OVERLAY_FORCE_SEED_FAIL)
live fps task=15386 fps=34 samples=2 avg=37 min=34 max=40
[binder] focused_task forced failure (FPS_OVERLAY_FORCE_SEED_FAIL)
live fps task=15386 fps=31 samples=3 avg=35 min=31 max=40
[binder] focused_task forced failure (FPS_OVERLAY_FORCE_SEED_FAIL)
live fps task=15386 fps=43 samples=4 avg=37 min=31 max=43
[binder] focused_task forced failure (FPS_OVERLAY_FORCE_SEED_FAIL)
FPS callback unregistered task=15386 generation=1
terminal exiting cleanly
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_WI_TIER=invalid /data/local/tmp/m5c.x3Orp5bB/combined --terminal --hold-secs 2'
fps-overlay terminal pid=4238 binderPoolStarts=1
stack listener registered epoch=1
live seed task=15386 (children=Some([15386]) dumpsys_resumed=Some(15386) dumpsys_root=Some(15386))
live focus task=15386 (stats reset)
FPS callback registered task=15386 generation=1; waiting for first sample
live fps task=15386 fps=55 samples=1 avg=55 min=55 max=55
live fps task=15386 fps=44 samples=2 avg=50 min=44 max=55
live fps task=15386 fps=39 samples=3 avg=46 min=39 max=55
live fps task=15386 fps=41 samples=4 avg=45 min=39 max=55
FPS callback unregistered task=15386 generation=1
stack listener unregistered
terminal exiting cleanly
exit=0
$ adb shell '/data/local/tmp/m5c.x3Orp5bB/combined --stats --verbose --hold-secs 4'
fps-overlay 0.1.0 shimVersion=4 pid=4254 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stack listener registered epoch=1
live seed task=15386 (children=Some([15386]) dumpsys_resumed=Some(15386) dumpsys_root=Some(15386))
live focus task=15386 (stats reset)
FPS callback registered task=15386 generation=1; waiting for first sample
event loop hold=4s input=true
live fps task=15386 fps=41 samples=1 avg=41 min=41 max=41
live fps task=15386 fps=33 samples=2 avg=37 min=33 max=41
live fps task=15386 fps=30 samples=3 avg=35 min=30 max=41
live fps task=15386 fps=37 samples=5 avg=34 min=30 max=41
live fps task=15386 fps=39 samples=6 avg=35 min=30 max=41
live fps task=15386 fps=41 samples=7 avg=36 min=30 max=41
live fps task=15386 fps=44 samples=8 avg=37 min=30 max=44
loop done presented=9 skipped=0 wakeups=16
FPS callback unregistered task=15386 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
exit=1
$ adb shell 'dumpsys input | grep fps_overlay'
exit=1
$ adb shell 'rm -f /data/local/tmp/m5c.x3Orp5bB/terminal /data/local/tmp/m5c.x3Orp5bB/combined /data/local/tmp/m5c.x3Orp5bB/live.log'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5c.x3Orp5bB'
exit=0
PASS poll fallback, combined terminal, live graphics/input, teardown
exit=0
$ sh -n scripts/device_run.sh
exit=0
$ sh -n scripts/run_adb.sh
exit=0
$ sha256sum target/terminal/aarch64-linux-android/release/fps-overlay target/aarch64-linux-android/release/fps-overlay
79537c72c29d5dad1f90835ab5b9a09029ee066c89be011dfbb378f79884f9a8  target/terminal/aarch64-linux-android/release/fps-overlay
fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97  target/aarch64-linux-android/release/fps-overlay
exit=0
```

</details>

## M5d isolated backends (2026-12-23)

Infinix X6873, Android 16 SDK 36, 4 KiB pages, shell UID 2000, SELinux enforcing,
no su. Device tests used temporary staging directories; the installed executable
was not replaced. There was no OPPO, 16 KiB runtime or experimental firmware.
The M5c binary was retained locally as target/m5c-v4 for pixel comparison.

Decision: keep the API 33 launcher and the separate Android 16 full/draw v4
backends. The manifests below apply to the stripped DSOs, whose hashes are
identical across the two packaging runs. The 115-import launcher needs only
libdl, libbinder_ndk and libc. The passive package check validates the bundle
and reports profile eligibility; the separate M5a export scans compare both
manifests, including symbol versions. Neither check starts Binder or a backend.
The final release hash is bc824ee67f8191cdf7cd4b22c4af4c104cc177fa3d3a9bbc6a538a24d0503e9a.

### Build, local checks and device export scans

<details>
<summary>Transcript 3 · 186 lines</summary>

```text
$ ./scripts/build.sh
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 3.71s
fps-overlay: API 33 checked 115 imports ['LIBBINDER_NDK', 'LIBBINDER_NDK31', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 181 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=cfb4d579740f298693694c3d20584158f9170732199c17424f918e66b4fd3cad
libfps_draw_v4.so: 65 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=fda3ad718345c664de9898d4024102cceae0a8c566df298b7cf7cede0c29c4ca
target/aarch64-linux-android/release/fps-overlay bytes=1095440 sha256=bc824ee67f8191cdf7cd4b22c4af4c104cc177fa3d3a9bbc6a538a24d0503e9a
exit=0
$ ./scripts/build_terminal.sh
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 3.19s
fps-overlay: API 33 checked 101 imports ['LIBBINDER_NDK', 'LIBBINDER_NDK31', 'LIBC'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
terminal build: target/terminal/aarch64-linux-android/release/fps-overlay
exit=0
$ adb shell getconf PAGE_SIZE
4096
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell getprop ro.build.fingerprint
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell pidof fps-overlay
exit=1
$ adb shell wm density
Physical density: 480
Override density: 356
exit=0
$ adb shell wm size
Physical size: 1224x2720
exit=0
$ cargo test --offline --no-default-features --quiet --target-dir target/terminal

running 23 tests
.......................
test result: ok. 23 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s

exit=0
$ cargo test --offline --quiet

running 60 tests
............................................................
test result: ok. 60 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.05s

exit=0
$ python3 -B tests/compat_probe.py
PASS complete, absent, weak, conflicting providers, version mismatch, stripped, malformed, unreadable
exit=0
$ python3 -B tests/loader_probe.py
launcher: API 33 checked 21 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_probe_1.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
libfps_probe_2.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
target/loader-probe/fps-loader-probe bytes=36456 sha256=cf1442e1f233840b1d44122b26dd8ad977b3e8f86b4184499a19c20d85af2357
initial sha256=cf1442e1f233840b1d44122b26dd8ad977b3e8f86b4184499a19c20d85af2357
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3520
backend=2 abi=1 offset=32768 length=3520
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=11 local=yes
backend=2 result=21 local=yes
libfps_probe_1.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
libfps_probe_2.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
update sha256=10fd634a6c4943de5def59057cefd49a1bd8beadb2d149895181d30a48797f83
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
--run exit=1 backend=1 load failed: dlopen failed: library "libfps_probe_99.so" not found: needed by /data/data/com.termux/files/usr/tmp/tmp1bx4bezz/local/probe.next in namespace (default)
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
--run exit=1 backend=1 load failed: dlopen failed: cannot locate symbol "fps_probe_unavailable" referenced by "/data/data/com.termux/files/usr/tmp/tmp1bx4bezz/local/probe.next"...
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
--run exit=1 backend=1 incompatible table
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
--run exit=1 backend=1 incompatible table
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
rollback sha256=cf1442e1f233840b1d44122b26dd8ad977b3e8f86b4184499a19c20d85af2357
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3520
backend=2 abi=1 offset=32768 length=3520
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=11 local=yes
backend=2 result=21 local=yes
PASS package checks, isolated loads, update, rejection, rollback and cleanup
exit=0
$ python3 -B tests/m5c_resolver.py
PASS DEX 039/041, stored/deflated, optional groups, wrong types/order, duplicate, collision, incomplete scans
exit=0
$ python3 -B tests/m5d_device.py manifests
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5d.XXXXXXXX'
/data/local/tmp/m5d.5PGuR75k
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5d.5PGuR75k/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 1.3 MB/s (2251 bytes in 0.002s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.5PGuR75k/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.5PGuR75k/fps_overlay.sh'
9772dfbf2f15a377b3c046228e122e996a453bee4fa48da01f7b8a234a458f76  /data/local/tmp/m5d.5PGuR75k/fps_overlay.sh
exit=0
== readelf -d probes/fps-overlay-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 55K Dec 23 12:17 probes/fps-overlay-compat
$ adb push probes/fps-overlay-compat /data/local/tmp/m5d.5PGuR75k/compat
probes/fps-overlay-compat: 1 file pushed, 0 skipped. 67.4 MB/s (55832 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.5PGuR75k/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.5PGuR75k/compat'
d32408e3e66822ba80b67739506eb355d52f54df05052c0978e2673b96052329  /data/local/tmp/m5d.5PGuR75k/compat
exit=0
PASS device exports libfps_full_v4.so sha256=cfb4d579740f298693694c3d20584158f9170732199c17424f918e66b4fd3cad matched= 181
== readelf -d probes/fps-overlay-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 43K Dec 23 12:18 probes/fps-overlay-compat
$ adb push probes/fps-overlay-compat /data/local/tmp/m5d.5PGuR75k/compat
probes/fps-overlay-compat: 1 file pushed, 0 skipped. 47.2 MB/s (43112 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.5PGuR75k/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.5PGuR75k/compat'
edee70d8f6f1ef1a334062e03179607a17d31bdf1e303f2fa3f220f6c6e57ba9  /data/local/tmp/m5d.5PGuR75k/compat
exit=0
PASS device exports libfps_draw_v4.so sha256=fda3ad718345c664de9898d4024102cceae0a8c566df298b7cf7cede0c29c4ca matched= 65
$ adb shell 'rm -f /data/local/tmp/m5d.5PGuR75k/fps-overlay /data/local/tmp/m5d.5PGuR75k/fps_overlay.sh /data/local/tmp/m5d.5PGuR75k/fps_overlay.log /data/local/tmp/m5d.5PGuR75k/state /data/local/tmp/m5d.5PGuR75k/compat'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5d.5PGuR75k'
exit=0
exit=0
$ sh -n scripts/build.sh
exit=0
$ sh -n scripts/cc-ndk.sh
exit=0
$ sh -n scripts/device_run.sh
exit=0
$ sh -n scripts/run_adb.sh
exit=0
$ sha256sum target/m5c-v4 target/aarch64-linux-android/release/fps-overlay
fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97  target/m5c-v4
bc824ee67f8191cdf7cd4b22c4af4c104cc177fa3d3a9bbc6a538a24d0503e9a  target/aarch64-linux-android/release/fps-overlay
exit=0
$ target/aarch64-linux-android/release/fps-overlay --compat
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none
exit=0
```

</details>

### Initial full overlay smoke test

First packaged launcher before the production-sized presentation fallback.

```text
$ ./scripts/build.sh
   Compiling libm v0.2.16
   Compiling allocator-api2 v0.2.22
   Compiling libc v0.2.191
   Compiling equivalent v1.0.3
   Compiling foldhash v0.1.5
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
   Compiling hashbrown v0.15.5
   Compiling core_maths v0.1.1
   Compiling ttf-parser v0.25.1
   Compiling fontdue v0.9.5
    Finished `release` profile [optimized] target(s) in 11.70s
fps-overlay: API 33 checked 115 imports ['LIBBINDER_NDK', 'LIBBINDER_NDK31', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 181 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=cfb4d579740f298693694c3d20584158f9170732199c17424f918e66b4fd3cad
libfps_draw_v4.so: 65 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=fda3ad718345c664de9898d4024102cceae0a8c566df298b7cf7cede0c29c4ca
target/aarch64-linux-android/release/fps-overlay bytes=1095440 sha256=6f6a00c3d7e0d149421b76a9a2ef711f31fe03f005fb1f60975e56a7c4ed86b8
exit=0
$ adb shell mktemp -d /data/local/tmp/m5d.XXXXXXXX
/data/local/tmp/m5d.uUkzISVS
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5d.uUkzISVS/client
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 95.5 MB/s (1095440 bytes in 0.011s)
exit=0
$ adb shell /data/local/tmp/m5d.uUkzISVS/client --stats --verbose --hold-secs 3
probe backend=full pid=19438 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=19435 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stack listener registered epoch=1
live seed task=15383 (children=Some([15383]) dumpsys_resumed=Some(15383) dumpsys_root=Some(15383))
live focus task=15383 (stats reset)
FPS callback registered task=15383 generation=1; waiting for first sample
event loop hold=3s input=true
live fps task=15383 fps=42 samples=1 avg=42 min=42 max=42
live fps task=15383 fps=33 samples=2 avg=38 min=33 max=42
live fps task=15383 fps=27 samples=4 avg=34 min=27 max=42
loop done presented=5 skipped=0 wakeups=8
FPS callback unregistered task=15383 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell rm /data/local/tmp/m5d.uUkzISVS/client
exit=0
$ adb shell rmdir /data/local/tmp/m5d.uUkzISVS
exit=0
```

### Stop race during early visual tests

Two attempts timed out awaiting --stop even though the overlay exited. The
command line reader left two spinning tr processes. Their PIDs were verified
against the two temporary directories and those helpers were stopped. Replaced
the pipeline with one Android shell builtin read. Both failed attempts restored
window policy and rotation. Final lifecycle checks with the corrected script
follow the failure logs.

<details>
<summary>Transcript 4 · 120 lines</summary>

```text
$ python3 -B tests/m5d_device.py visual
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5d.XXXXXXXX'
/data/local/tmp/m5d.L9L6b75y
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5d.L9L6b75y/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 8.4 MB/s (2251 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.L9L6b75y/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.L9L6b75y/fps_overlay.sh'
9772dfbf2f15a377b3c046228e122e996a453bee4fa48da01f7b8a234a458f76  /data/local/tmp/m5d.L9L6b75y/fps_overlay.sh
exit=0
$ adb shell 'getprop ro.product.model'
Infinix X6873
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
$ adb push target/m5c-v4 /data/local/tmp/m5d.L9L6b75y/fps-overlay
target/m5c-v4: 1 file pushed, 0 skipped. 70.0 MB/s (985832 bytes in 0.013s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.L9L6b75y/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.L9L6b75y/fps-overlay'
fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97  /data/local/tmp/m5d.L9L6b75y/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.L9L6b75y/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose'
started pid=22604 log=/data/local/tmp/m5d.L9L6b75y/fps_overlay.log
exit=0
adb exec-out screencap -p exit=0 (1224, 2720) cache/m5d-v4.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'sh /data/local/tmp/m5d.L9L6b75y/fps_overlay.sh --stop'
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
$ adb shell 'rm -f /data/local/tmp/m5d.L9L6b75y/fps-overlay /data/local/tmp/m5d.L9L6b75y/fps_overlay.sh /data/local/tmp/m5d.L9L6b75y/fps_overlay.log /data/local/tmp/m5d.L9L6b75y/state /data/local/tmp/m5d.L9L6b75y/compat'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5d.L9L6b75y'
exit=0
Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5d_device.py", line 241, in <module>
    main()
    ~~~~^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5d_device.py", line 233, in main
    visual(directory, ctl, program)
    ~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5d_device.py", line 173, in visual
    with background(ctl, args):
         ~~~~~~~~~~^^^^^^^^^^^
  File "/data/data/com.termux/files/usr/lib/python3.14/contextlib.py", line 148, in __exit__
    next(self.gen)
    ~~~~^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5d_device.py", line 66, in background
    assert shell(ctl + ' --stop') == 'stopped'
           ~~~~~^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5c_device.py", line 27, in shell
    return adb('shell', command, **kw)
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5c_device.py", line 18, in adb
    result = subprocess.run(['adb', *args], text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, timeout=20)
  File "/data/data/com.termux/files/usr/lib/python3.14/subprocess.py", line 557, in run
    stdout, stderr = process.communicate(input, timeout=timeout)
                     ~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/usr/lib/python3.14/subprocess.py", line 1221, in communicate
    stdout, stderr = self._communicate(input, endtime, timeout)
                     ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/usr/lib/python3.14/subprocess.py", line 2152, in _communicate
    self._check_timeout(endtime, orig_timeout, stdout, stderr)
    ~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/usr/lib/python3.14/subprocess.py", line 1268, in _check_timeout
    raise TimeoutExpired(
    ...<2 lines>...
            stderr=b''.join(stderr_seq) if stderr_seq else None)
subprocess.TimeoutExpired: Command '['adb', 'shell', 'sh /data/local/tmp/m5d.L9L6b75y/fps_overlay.sh --stop']' timed out after 20 seconds
exit=1
```

</details>

<details>
<summary>Transcript 5 · 212 lines</summary>

```text
$ python3 -B tests/m5d_device.py visual
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5d.XXXXXXXX'
/data/local/tmp/m5d.deExs14Y
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5d.deExs14Y/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 7.9 MB/s (2251 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.deExs14Y/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.deExs14Y/fps_overlay.sh'
9772dfbf2f15a377b3c046228e122e996a453bee4fa48da01f7b8a234a458f76  /data/local/tmp/m5d.deExs14Y/fps_overlay.sh
exit=0
$ adb shell 'getprop ro.product.model'
Infinix X6873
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
$ adb push target/m5c-v4 /data/local/tmp/m5d.deExs14Y/fps-overlay
target/m5c-v4: 1 file pushed, 0 skipped. 83.8 MB/s (985832 bytes in 0.011s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.deExs14Y/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.deExs14Y/fps-overlay'
fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97  /data/local/tmp/m5d.deExs14Y/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.deExs14Y/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose'
started pid=23051 log=/data/local/tmp/m5d.deExs14Y/fps_overlay.log
exit=0
adb exec-out screencap -p exit=0 (1224, 2720) cache/m5d-v4.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'sh /data/local/tmp/m5d.deExs14Y/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.deExs14Y/fps_overlay.sh --status'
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
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5d.deExs14Y/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 79.6 MB/s (1095440 bytes in 0.013s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.deExs14Y/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.deExs14Y/fps-overlay'
6f6a00c3d7e0d149421b76a9a2ef711f31fe03f005fb1f60975e56a7c4ed86b8  /data/local/tmp/m5d.deExs14Y/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.deExs14Y/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --state /data/local/tmp/m5d.deExs14Y/state'
started pid=23219 log=/data/local/tmp/m5d.deExs14Y/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.deExs14Y/fps_overlay.sh --status'
running pid=23219 log=/data/local/tmp/m5d.deExs14Y/fps_overlay.log
backend=full abi=4
exit=0
$ adb shell 'cat /proc/23219/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
adb exec-out screencap -p exit=0 (1224, 2720) cache/m5d-full.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=9778, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=23219, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9e7bc90, touchOcclusionMode=BLOCK_UNTRUSTED
    938: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 200 360 400 560 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5d.deExs14Y/state'
240 500
exit=0
$ adb shell 'sh /data/local/tmp/m5d.deExs14Y/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.deExs14Y/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.deExs14Y/fps_overlay.sh --log'
probe backend=full pid=23220 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=23219 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=1 skipped=0 finalColor=red
event loop hold=20s input=true
state saved (240.66699,500.667)
loop done presented=1 skipped=0 wakeups=38
state saved on exit (240.66699,500.667)
exiting cleanly pos=(240.66699,500.667)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sh /data/local/tmp/m5d.deExs14Y/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --state /data/local/tmp/m5d.deExs14Y/state'
started pid=23480 log=/data/local/tmp/m5d.deExs14Y/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.deExs14Y/fps_overlay.sh --log'
probe backend=full pid=23481 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=23480 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(240,500)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=1 skipped=0 finalColor=red
event loop hold=20s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m5d.deExs14Y/fps_overlay.sh --stop'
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
$ adb shell 'rm -f /data/local/tmp/m5d.deExs14Y/fps-overlay /data/local/tmp/m5d.deExs14Y/fps_overlay.sh /data/local/tmp/m5d.deExs14Y/fps_overlay.log /data/local/tmp/m5d.deExs14Y/state /data/local/tmp/m5d.deExs14Y/compat'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5d.deExs14Y'
exit=0
Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5d_device.py", line 241, in <module>
    main()
    ~~~~^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5d_device.py", line 233, in main
    visual(directory, ctl, program)
    ~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5d_device.py", line 191, in visual
    with background(ctl, args + ' --state ' + state):
         ~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/usr/lib/python3.14/contextlib.py", line 148, in __exit__
    next(self.gen)
    ~~~~^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5d_device.py", line 66, in background
    assert shell(ctl + ' --stop') == 'stopped'
           ~~~~~^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5c_device.py", line 27, in shell
    return adb('shell', command, **kw)
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5c_device.py", line 18, in adb
    result = subprocess.run(['adb', *args], text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, timeout=20)
  File "/data/data/com.termux/files/usr/lib/python3.14/subprocess.py", line 557, in run
    stdout, stderr = process.communicate(input, timeout=timeout)
                     ~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/usr/lib/python3.14/subprocess.py", line 1221, in communicate
    stdout, stderr = self._communicate(input, endtime, timeout)
                     ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/usr/lib/python3.14/subprocess.py", line 2152, in _communicate
    self._check_timeout(endtime, orig_timeout, stdout, stderr)
    ~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/usr/lib/python3.14/subprocess.py", line 1268, in _check_timeout
    raise TimeoutExpired(
    ...<2 lines>...
            stderr=b''.join(stderr_seq) if stderr_seq else None)
subprocess.TimeoutExpired: Command '['adb', 'shell', 'sh /data/local/tmp/m5d.deExs14Y/fps_overlay.sh --stop']' timed out after 20 seconds
exit=1
```

</details>

```text
$ adb shell 'ps -A -o PID,PPID,STAT,ARGS | grep -E "^ *(22622|22631|22633|22634|23513|23523|23525|23526) "'
22622  1566 Ss    sh /data/local/tmp/m5d.L9L6b75y/fps_overlay.sh --stop
22631 22622 S     sh /data/local/tmp/m5d.L9L6b75y/fps_overlay.sh --stop
22633 22631 R     tr \000 \n
22634 22631 S     head -n 1
23513  1566 Ss    sh /data/local/tmp/m5d.deExs14Y/fps_overlay.sh --stop
23523 23513 S     sh /data/local/tmp/m5d.deExs14Y/fps_overlay.sh --stop
23525 23523 R     tr \000 \n
23526 23523 S     head -n 1
exit=0
$ adb shell kill -TERM 22633 23525
exit=0
```

```text
$ adb shell 'ps -A -o PID,PPID,STAT,ARGS | grep -E "^ *(22622|22631|22633|22634|23513|23523|23525|23526) "'
exit=1
```

### Failure recovery on the final launcher

The harness repackages valid indices around intentionally incompatible input
and graphics imports, an incorrect variant, and test-only crash, sleep and
first-present failures. The crash and sleep occur after attach. The last
fixture fails only on real layer dimensions after a successful probe. Each
run checks the reported mode, callback balance and cleanup. Empty grep/pgrep
results and stopped status return 1 as expected. No screenshots.

<details>
<summary>Transcript 6 · 544 lines</summary>

```text
$ python3 -B tests/m5d_device.py failures
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5d.XXXXXXXX'
/data/local/tmp/m5d.P5leuYXE
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 1.8 MB/s (2407 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh
exit=0
TEST input
$ adb push target/tmp48g80l7c/input /data/local/tmp/m5d.P5leuYXE/fps-overlay
target/tmp48g80l7c/input: 1 file pushed, 0 skipped. 152.1 MB/s (1095440 bytes in 0.007s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.P5leuYXE/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.P5leuYXE/fps-overlay'
079febbb4f27818f188ba6dfb9cab47351044d99332eddb07426d4cfa31838b9  /data/local/tmp/m5d.P5leuYXE/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none
exit=0
$ adb shell '/data/local/tmp/m5d.P5leuYXE/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.P5leuYXE/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=28673 log=/data/local/tmp/m5d.P5leuYXE/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --status'
running pid=28673 log=/data/local/tmp/m5d.P5leuYXE/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: load: dlopen failed: cannot locate symbol "_ZN7android3gui16XindowInfoHandleC1Ev" referenced by "/data/local/tmp/m5d.P5leuYXE/fps-overlay"...
live fps task=15397 fps=58 samples=4 avg=45 min=14 max=90
exit=0
$ adb shell 'cat /proc/28673/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#10376, id=10376, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=28673, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --log'
probe backend=full pid=28674 parentPoolStarts=0
probe backend=draw pid=28675 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: load: dlopen failed: cannot locate symbol "_ZN7android3gui16XindowInfoHandleC1Ev" referenced by "/data/local/tmp/m5d.P5leuYXE/fps-overlay"...
fps-overlay 0.1.0 shimVersion=4 pid=28673 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15397 (children=Some([15397]) dumpsys_resumed=Some(15397) dumpsys_root=Some(15397))
live focus task=15397 (stats reset)
FPS callback registered task=15397 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=15397 fps=14 samples=1 avg=14 min=14 max=14
live fps task=15397 fps=17 samples=2 avg=15 min=14 max=17
live fps task=15397 fps=90 samples=3 avg=40 min=14 max=90
live fps task=15397 fps=58 samples=4 avg=45 min=14 max=90
live fps task=15397 fps=41 samples=5 avg=44 min=14 max=90
loop done presented=6 skipped=0 wakeups=10
FPS callback unregistered task=15397 generation=1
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
TEST gui
$ adb push target/tmp48g80l7c/gui /data/local/tmp/m5d.P5leuYXE/fps-overlay
target/tmp48g80l7c/gui: 1 file pushed, 0 skipped. 141.2 MB/s (1095440 bytes in 0.007s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.P5leuYXE/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.P5leuYXE/fps-overlay'
ab2bcb929d476712f0bd581d5cc111aa55fe20ff147b20cbb8515138a3da80a6  /data/local/tmp/m5d.P5leuYXE/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none
exit=0
$ adb shell '/data/local/tmp/m5d.P5leuYXE/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.P5leuYXE/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --verbose]
exit=2
$ adb shell '/data/local/tmp/m5d.P5leuYXE/fps-overlay --synthetic --hold-secs 1'
graphics test unavailable: full probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.P5leuYXE/fps-overlay"...; draw probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.P5leuYXE/fps-overlay"...
exit=1
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=28824 log=/data/local/tmp/m5d.P5leuYXE/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --status'
running pid=28824 log=/data/local/tmp/m5d.P5leuYXE/fps_overlay.log
WARN terminal: full probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.P5leuYXE/fps-overlay"...; draw probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.P5leuYXE/fps-overlay"...
fps-overlay terminal pid=28824 binderPoolStarts=1
live fps task=15397 fps=42 samples=3 avg=48 min=42 max=52
exit=0
$ adb shell 'cat /proc/28824/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --log'
probe backend=full pid=28825 parentPoolStarts=0
probe backend=draw pid=28826 parentPoolStarts=0
WARN terminal: full probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.P5leuYXE/fps-overlay"...; draw probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.P5leuYXE/fps-overlay"...
fps-overlay terminal pid=28824 binderPoolStarts=1
stack listener registered epoch=1
live seed task=15397 (children=Some([15397]) dumpsys_resumed=Some(15397) dumpsys_root=Some(15397))
live focus task=15397 (stats reset)
FPS callback registered task=15397 generation=1; waiting for first sample
live fps task=15397 fps=52 samples=1 avg=52 min=52 max=52
live fps task=15397 fps=51 samples=2 avg=51 min=51 max=52
live fps task=15397 fps=42 samples=3 avg=48 min=42 max=52
FPS callback unregistered task=15397 generation=1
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
$ adb push target/tmp48g80l7c/variant /data/local/tmp/m5d.P5leuYXE/fps-overlay
target/tmp48g80l7c/variant: 1 file pushed, 0 skipped. 127.7 MB/s (1046288 bytes in 0.008s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.P5leuYXE/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.P5leuYXE/fps-overlay'
4e2453b8be7be0c4b1660714afb53a8b371ac489f60092eafa43a78ea5174ebb  /data/local/tmp/m5d.P5leuYXE/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none
exit=0
$ adb shell '/data/local/tmp/m5d.P5leuYXE/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.P5leuYXE/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=28950 log=/data/local/tmp/m5d.P5leuYXE/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --status'
running pid=28950 log=/data/local/tmp/m5d.P5leuYXE/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: entry: incompatible v4 table
live fps task=15397 fps=71 samples=4 avg=50 min=12 max=79
exit=0
$ adb shell 'cat /proc/28950/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#10378, id=10378, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=28950, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --log'
probe backend=full pid=28951 parentPoolStarts=0
probe backend=draw pid=28952 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: entry: incompatible v4 table
fps-overlay 0.1.0 shimVersion=4 pid=28950 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15397 (children=Some([15397]) dumpsys_resumed=Some(15397) dumpsys_root=Some(15397))
live focus task=15397 (stats reset)
FPS callback registered task=15397 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=15397 fps=39 samples=1 avg=39 min=39 max=39
live fps task=15397 fps=12 samples=2 avg=25 min=12 max=39
live fps task=15397 fps=79 samples=3 avg=43 min=12 max=79
live fps task=15397 fps=71 samples=4 avg=50 min=12 max=79
live fps task=15397 fps=46 samples=5 avg=49 min=12 max=79
loop done presented=6 skipped=0 wakeups=10
FPS callback unregistered task=15397 generation=1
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
$ adb push target/tmp48g80l7c/crash /data/local/tmp/m5d.P5leuYXE/fps-overlay
target/tmp48g80l7c/crash: 1 file pushed, 0 skipped. 129.9 MB/s (1095440 bytes in 0.008s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.P5leuYXE/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.P5leuYXE/fps-overlay'
21bf78e336544d8ef983ce5441b61c33a15dae10c0ae59845656397b53eb3718  /data/local/tmp/m5d.P5leuYXE/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none
exit=0
$ adb shell '/data/local/tmp/m5d.P5leuYXE/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.P5leuYXE/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=29596 log=/data/local/tmp/m5d.P5leuYXE/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --status'
running pid=29596 log=/data/local/tmp/m5d.P5leuYXE/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: signal 5
live fps task=15397 fps=23 samples=3 avg=28 min=21 max=40
exit=0
$ adb shell 'cat /proc/29596/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#10393, id=10393, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=29596, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --log'
probe backend=full pid=29597 parentPoolStarts=0
probe backend=draw pid=29607 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: signal 5
fps-overlay 0.1.0 shimVersion=4 pid=29596 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15397 (children=Some([15397]) dumpsys_resumed=Some(15397) dumpsys_root=Some(15397))
live focus task=15397 (stats reset)
FPS callback registered task=15397 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=15397 fps=40 samples=1 avg=40 min=40 max=40
live fps task=15397 fps=21 samples=2 avg=31 min=21 max=40
live fps task=15397 fps=23 samples=3 avg=28 min=21 max=40
live fps task=15397 fps=43 samples=5 avg=30 min=21 max=43
loop done presented=6 skipped=0 wakeups=9
FPS callback unregistered task=15397 generation=1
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
$ adb push target/tmp48g80l7c/timeout /data/local/tmp/m5d.P5leuYXE/fps-overlay
target/tmp48g80l7c/timeout: 1 file pushed, 0 skipped. 117.7 MB/s (1095440 bytes in 0.009s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.P5leuYXE/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.P5leuYXE/fps-overlay'
c010fc53e08070ff4cac8237678b4f1f9cec1810b75a6a79178fcb6ba3326e80  /data/local/tmp/m5d.P5leuYXE/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none
exit=0
$ adb shell '/data/local/tmp/m5d.P5leuYXE/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.P5leuYXE/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --hold-secs 20 --verbose --state /data/local/tmp/m5d.P5leuYXE/state'
started pid=29820 log=/data/local/tmp/m5d.P5leuYXE/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --status'
running pid=29820 log=/data/local/tmp/m5d.P5leuYXE/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --log'
probe backend=full pid=29821 parentPoolStarts=0
exit=0
$ adb shell 'ls -l /proc/29821/fd | grep fps_overlay.lock'
exit=1
$ adb shell 'dumpsys input | grep fps_probe_'
      0: name=fps_probe_29821, id=10409, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[-31,-31][-23,-23], ownerPid=29821, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9e1c810, touchOcclusionMode=BLOCK_UNTRUSTED
    938: channelName='fps_probe_29821', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell '/data/local/tmp/m5d.P5leuYXE/fps-overlay --terminal --hold-secs 1'
fps-overlay already running (lock held); exiting
exit=1
$ adb shell 'test ! -e /data/local/tmp/m5d.P5leuYXE/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --status'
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
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=29929 log=/data/local/tmp/m5d.P5leuYXE/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --status'
running pid=29929 log=/data/local/tmp/m5d.P5leuYXE/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: timeout
live fps task=15398 fps=75 samples=4 avg=55 min=22 max=95
exit=0
$ adb shell 'cat /proc/29929/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#10458, id=10458, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=29929, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --log'
probe backend=full pid=29930 parentPoolStarts=0
probe backend=draw pid=30147 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: timeout
fps-overlay 0.1.0 shimVersion=4 pid=29929 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15398 (children=Some([15398]) dumpsys_resumed=Some(15398) dumpsys_root=Some(15398))
live focus task=15398 (stats reset)
FPS callback registered task=15398 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=15398 fps=22 samples=1 avg=22 min=22 max=22
live fps task=15398 fps=27 samples=2 avg=24 min=22 max=27
live fps task=15398 fps=95 samples=3 avg=48 min=22 max=95
live fps task=15398 fps=75 samples=4 avg=55 min=22 max=95
live fps task=15398 fps=45 samples=5 avg=53 min=22 max=95
loop done presented=6 skipped=0 wakeups=10
FPS callback unregistered task=15398 generation=1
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
$ adb push target/tmp48g80l7c/present /data/local/tmp/m5d.P5leuYXE/fps-overlay
target/tmp48g80l7c/present: 1 file pushed, 0 skipped. 94.9 MB/s (1095440 bytes in 0.011s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.P5leuYXE/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.P5leuYXE/fps-overlay'
ffbcf9f661659d164e69d2f8d5189109e5a5c4710b01940e92598c67df436a0c  /data/local/tmp/m5d.P5leuYXE/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none
exit=0
$ adb shell '/data/local/tmp/m5d.P5leuYXE/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.P5leuYXE/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=30687 log=/data/local/tmp/m5d.P5leuYXE/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --status'
running pid=30687 log=/data/local/tmp/m5d.P5leuYXE/fps_overlay.log
backend=full abi=4
WARN terminal: first present: rc=-12
fps-overlay terminal pid=30687 binderPoolStarts=1
live fps task=15397 fps=87 samples=4 avg=86 min=82 max=89
exit=0
$ adb shell 'cat /proc/30687/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh --log'
probe backend=full pid=30688 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=30687 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
event loop hold=20s input=true
loop done presented=0 skipped=0 wakeups=0
WARN terminal: first present: rc=-12
fps-overlay terminal pid=30687 binderPoolStarts=1
stack listener registered epoch=1
live seed task=15397 (children=Some([15397]) dumpsys_resumed=Some(15397) dumpsys_root=Some(15397))
live focus task=15397 (stats reset)
FPS callback registered task=15397 generation=1; waiting for first sample
live fps task=15397 fps=89 samples=1 avg=89 min=89 max=89
live fps task=15397 fps=86 samples=2 avg=87 min=86 max=89
live fps task=15397 fps=82 samples=3 avg=86 min=82 max=89
live fps task=15397 fps=87 samples=4 avg=86 min=82 max=89
live fps task=15397 fps=89 samples=5 avg=86 min=82 max=89
FPS callback unregistered task=15397 generation=1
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
$ adb shell 'rm -f /data/local/tmp/m5d.P5leuYXE/fps-overlay /data/local/tmp/m5d.P5leuYXE/fps_overlay.sh /data/local/tmp/m5d.P5leuYXE/fps_overlay.log /data/local/tmp/m5d.P5leuYXE/state /data/local/tmp/m5d.P5leuYXE/compat'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5d.P5leuYXE'
exit=0
exit=0
```

</details>

### Final live, pixel, drag and rotation regression

Explicit terminal bypassed the bad input hook. Live full mode presented five
frames. The static comparison used the first frame of --stress-frames 1 and
--text 59, not live data. The log's palette label for frame 1 is historical;
the actual pixels include glyphs, verified by the harness. Saved only the
masked 500×125 RGB crops under cache/; transparent edges and unrelated screen
content are excluded. All four masked digests match exactly. The drag saved
and restored (242,502). Full and draw-only rotated to (40,1099) without touch.
The final four settings match their original values. No leftover layer, input
channel, probe or daemon was found.

<details>
<summary>Transcript 7 · 339 lines</summary>

```text
$ python3 -B tests/m5d_device.py visual
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5d.XXXXXXXX'
/data/local/tmp/m5d.bqzhlY05
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 3.2 MB/s (2407 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh
exit=0
$ adb shell 'getprop ro.product.model'
Infinix X6873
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
$ adb push target/m5c-v4 /data/local/tmp/m5d.bqzhlY05/fps-overlay
target/m5c-v4: 1 file pushed, 0 skipped. 100.5 MB/s (985832 bytes in 0.009s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.bqzhlY05/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.bqzhlY05/fps-overlay'
fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97  /data/local/tmp/m5d.bqzhlY05/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose'
started pid=31154 log=/data/local/tmp/m5d.bqzhlY05/fps_overlay.log
exit=0
adb exec-out screencap -p exit=0 (1224, 2720) cache/m5d-v4.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --status'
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
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5d.bqzhlY05/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 85.1 MB/s (1095440 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.bqzhlY05/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.bqzhlY05/fps-overlay'
bc824ee67f8191cdf7cd4b22c4af4c104cc177fa3d3a9bbc6a538a24d0503e9a  /data/local/tmp/m5d.bqzhlY05/fps-overlay
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_WI_TIER=invalid /data/local/tmp/m5d.bqzhlY05/fps-overlay --terminal --hold-secs 2'
fps-overlay terminal pid=31233 binderPoolStarts=1
stack listener registered epoch=1
live seed task=15383 (children=Some([15383]) dumpsys_resumed=Some(15383) dumpsys_root=Some(15383))
live focus task=15383 (stats reset)
FPS callback registered task=15383 generation=1; waiting for first sample
live fps task=15383 fps=59 samples=1 avg=59 min=59 max=59
live fps task=15383 fps=58 samples=2 avg=58 min=58 max=59
live fps task=15383 fps=38 samples=3 avg=52 min=38 max=59
live fps task=15383 fps=38 samples=4 avg=48 min=38 max=59
FPS callback unregistered task=15383 generation=1
stack listener unregistered
terminal exiting cleanly
exit=0
$ adb shell '/data/local/tmp/m5d.bqzhlY05/fps-overlay --stats --verbose --hold-secs 3'
probe backend=full pid=31249 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=31246 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stack listener registered epoch=1
live seed task=15383 (children=Some([15383]) dumpsys_resumed=Some(15383) dumpsys_root=Some(15383))
live focus task=15383 (stats reset)
FPS callback registered task=15383 generation=1; waiting for first sample
event loop hold=3s input=true
live fps task=15383 fps=58 samples=1 avg=58 min=58 max=58
live fps task=15383 fps=59 samples=2 avg=59 min=58 max=59
live fps task=15383 fps=60 samples=3 avg=59 min=58 max=60
live fps task=15383 fps=59 samples=4 avg=59 min=58 max=60
loop done presented=5 skipped=0 wakeups=9
FPS callback unregistered task=15383 generation=1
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
$ adb shell 'sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --state /data/local/tmp/m5d.bqzhlY05/state'
started pid=31303 log=/data/local/tmp/m5d.bqzhlY05/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --status'
running pid=31303 log=/data/local/tmp/m5d.bqzhlY05/fps_overlay.log
backend=full abi=4
exit=0
$ adb shell 'cat /proc/31303/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
adb exec-out screencap -p exit=0 (1224, 2720) cache/m5d-full.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=10557, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=31303, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9e60750, touchOcclusionMode=BLOCK_UNTRUSTED
    1117: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 200 360 400 560 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5d.bqzhlY05/state'
242 502
exit=0
$ adb shell 'sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --log'
probe backend=full pid=31304 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=31303 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=1 skipped=0 finalColor=red
event loop hold=20s input=true
state saved (242,502)
loop done presented=1 skipped=0 wakeups=38
state saved on exit (242,502)
exiting cleanly pos=(242,502)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --state /data/local/tmp/m5d.bqzhlY05/state'
started pid=31418 log=/data/local/tmp/m5d.bqzhlY05/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --log'
probe backend=full pid=31419 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=31418 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (242,502)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(242,502)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=1 skipped=0 finalColor=red
event loop hold=20s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --status'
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
$ adb shell 'sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --x 40 --y 2500 --state /data/local/tmp/m5d.bqzhlY05/state'
started pid=31495 log=/data/local/tmp/m5d.bqzhlY05/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --status'
running pid=31495 log=/data/local/tmp/m5d.bqzhlY05/fps_overlay.log
backend=full abi=4
exit=0
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=10561, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[1224,0][1224,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[0,40][125,540], ownerPid=31495, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9e658d0, touchOcclusionMode=BLOCK_UNTRUSTED
    1117: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
adb exec-out screencap -p exit=0 (2720, 1224) cache/m5d-full-landscape.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --log'
probe backend=full pid=31496 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=31495 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (242,502)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2500)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=1 skipped=0 finalColor=red
event loop hold=20s input=true
display changed=2720x1224 orientation=1 pos=(40,1099)
loop done presented=1 skipped=0 wakeups=0
state saved on exit (40,1099)
exiting cleanly pos=(40,1099)
exit=0
$ adb shell 'cat /data/local/tmp/m5d.bqzhlY05/state'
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
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --x 40 --y 2500 --state /data/local/tmp/m5d.bqzhlY05/state'
started pid=31636 log=/data/local/tmp/m5d.bqzhlY05/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --status'
running pid=31636 log=/data/local/tmp/m5d.bqzhlY05/fps_overlay.log
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
exit=0
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#10591, id=10591, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[1224,0][1224,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=31636, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
adb exec-out screencap -p exit=0 (2720, 1224) cache/m5d-draw-landscape.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh --log'
probe backend=draw pid=31637 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=31636 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (40,1099)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2500)
stress presented=1 skipped=0 finalColor=red
event loop hold=20s input=false
display changed=2720x1224 orientation=1 pos=(40,1099)
loop done presented=1 skipped=0 wakeups=0
state saved on exit (40,1099)
exiting cleanly pos=(40,1099)
exit=0
$ adb shell 'cat /data/local/tmp/m5d.bqzhlY05/state'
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
$ adb shell 'rm -f /data/local/tmp/m5d.bqzhlY05/fps-overlay /data/local/tmp/m5d.bqzhlY05/fps_overlay.sh /data/local/tmp/m5d.bqzhlY05/fps_overlay.log /data/local/tmp/m5d.bqzhlY05/state /data/local/tmp/m5d.bqzhlY05/compat'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5d.bqzhlY05'
exit=0
exit=0
```

</details>

## M5e graphics (2026-12-23)

Infinix X6873, Android 16 SDK 36.0, 4 KiB, 1224×2720, density override 356.
ADB shell UID 2000, SELinux enforcing, no su. The two stress logs include the
fingerprint, display, package SHA-256, UID and page size. The tests used
private staging directories. Rotation and density were checked after the
visual test. Screenshot paths below are local crops, not full-screen captures.

Decision: keep both 36.0 paths. Each submitted 1,200 frames over 20 layer
lifetimes in a single process with a single Binder pool. Every cycle detached
and drained before the next one. The skipped counts are attempts retried when
slots were unavailable, not a count of compositor drops. First and last color
samples were blue in both modes. Sampled FD counts were 26 for draw and 26–27
for full; PSS at runs 5 and 20 was 18,865 → 18,866 KiB for draw and 19,208 →
18,331 KiB for full. This is a short stress test, not the long soak. Synthetic
fence delays, drop ordering, stale callbacks and poll errors were tested with
local descriptors. The visual test verified saved drag position and clamping
on rotation with and without input. All six fault cases recovered.

QPR2: **PENDING on SDK 36.1 hardware.** The ARM64 compiler checks 480 bytes
and a virtual Transaction destructor with the pinned headers. The Infinix
provides the direct imports but has the old const getId and no matching
transaction vtable. The standalone entry test requires a successful load
followed by rejection before activation. The manifest scan alone cannot test
dynamic lookups, transaction serialization or actual QPR2 rendering. The
hybrid path stays disabled: this phone's libandroid.so needs android_runtime.

The first draw test used Pillow getdata for its pixel tally (warning below);
the test now uses getcolors. Commands inside each device log include exit 1
for expected absence checks (no layer, channel, process or lock owner).

### Build, local tests and export checks

<details>
<summary>Transcript 8 · 104 lines</summary>

```text
$ ./scripts/build.sh
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 4.97s
fps-overlay: API 33 checked 115 imports ['LIBBINDER_NDK', 'LIBBINDER_NDK31', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 186 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=d7375b7f924bfff662f1b7888396690a881c4e2d8f9a3fac57e3afb59f3b7207
libfps_draw_v4.so: 70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=7edbc297c86f69966b47f698a470a362c3f93a305495d3f6bb8332fa08a21450
libfps_qpr2_v4.so: 87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=b538e163b4883c8d7ef586ffb86bbbeee0fb4cbd9f445e228ade59da39723b49
target/aarch64-linux-android/release/fps-overlay bytes=1149712 sha256=e3932c2d98c7a3a308ca4ccd91a03b0fff2a63760dbfb0d5fbcbca45e8f4bf73
exit=0
$ cargo test --offline --quiet

running 60 tests
............................................................
test result: ok. 60 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.14s

exit=0
$ cargo test --offline --no-default-features --quiet --target-dir target/terminal

running 23 tests
.......................
test result: ok. 23 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s

exit=0
$ clang++ -std=c++20 -Wall -Wextra -Werror -Ishim tests/release_slots.cpp -o target/release-slots
exit=0
$ target/release-slots
PASS delayed fence, dropped frame, duplicate/stale releases, late callback, HUP and invalid fd
exit=0
$ ./scripts/cc-ndk.sh -Ishim -Wall -Wextra -Werror tests/qpr2_gate.c -ldl -o target/qpr2-gate
exit=0
$ nm -D build/full-lib/libgui.so | rg '(_ZTVN7android21SurfaceComposerClient11TransactionE|11Transaction5getIdEv|11Transaction16createFromParcel)'
00000000000c3180 T _ZN7android21SurfaceComposerClient11Transaction16createFromParcelEPKNS_6ParcelE
000000000013e680 T _ZNK7android21SurfaceComposerClient11Transaction5getIdEv
exit=0
$ readelf -d /system/lib64/libandroid.so | rg 'NEEDED.*(android_runtime|libart)'
  0x0000000000000001 (NEEDED)         Shared library: [libandroid_runtime.so]
exit=0
$ python3 -B tests/m5d_device.py manifests
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5d.XXXXXXXX'
/data/local/tmp/m5d.DfPqXJLn
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5d.DfPqXJLn/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 1.8 MB/s (2407 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.DfPqXJLn/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.DfPqXJLn/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5d.DfPqXJLn/fps_overlay.sh
exit=0
== readelf -d probes/fps-overlay-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 55K Dec 23 18:01 probes/fps-overlay-compat
$ adb push probes/fps-overlay-compat /data/local/tmp/m5d.DfPqXJLn/compat
probes/fps-overlay-compat: 1 file pushed, 0 skipped. 69.0 MB/s (56184 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.DfPqXJLn/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.DfPqXJLn/compat'
ea8e541d9da6b4e24ada3aa09097396f5d638cb372b95e06667c953e8848b490  /data/local/tmp/m5d.DfPqXJLn/compat
exit=0
PASS device exports libfps_full_v4.so sha256=d7375b7f924bfff662f1b7888396690a881c4e2d8f9a3fac57e3afb59f3b7207 matched= 186
== readelf -d probes/fps-overlay-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 43K Dec 23 18:01 probes/fps-overlay-compat
$ adb push probes/fps-overlay-compat /data/local/tmp/m5d.DfPqXJLn/compat
probes/fps-overlay-compat: 1 file pushed, 0 skipped. 35.5 MB/s (43536 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.DfPqXJLn/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.DfPqXJLn/compat'
0441881ef394e547e047ed099c69b27f1a3fda362b1e5191ec062e0d8687a8fd  /data/local/tmp/m5d.DfPqXJLn/compat
exit=0
PASS device exports libfps_draw_v4.so sha256=7edbc297c86f69966b47f698a470a362c3f93a305495d3f6bb8332fa08a21450 matched= 70
== readelf -d probes/fps-overlay-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 45K Dec 23 18:01 probes/fps-overlay-compat
$ adb push probes/fps-overlay-compat /data/local/tmp/m5d.DfPqXJLn/compat
probes/fps-overlay-compat: 1 file pushed, 0 skipped. 70.6 MB/s (45432 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.DfPqXJLn/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.DfPqXJLn/compat'
88b58a76dffd24d78cc78ad52e406a78a6ad0131e6990d7d4b2d51da9a32f385  /data/local/tmp/m5d.DfPqXJLn/compat
exit=0
PASS device exports libfps_qpr2_v4.so sha256=b538e163b4883c8d7ef586ffb86bbbeee0fb4cbd9f445e228ade59da39723b49 matched= 87
$ adb shell 'rm -f /data/local/tmp/m5d.DfPqXJLn/fps-overlay /data/local/tmp/m5d.DfPqXJLn/fps_overlay.sh /data/local/tmp/m5d.DfPqXJLn/fps_overlay.log /data/local/tmp/m5d.DfPqXJLn/state /data/local/tmp/m5d.DfPqXJLn/compat'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5d.DfPqXJLn'
exit=0
exit=0
```

</details>

### Visual, rotation and input checks

<details>
<summary>Transcript 9 · 333 lines</summary>

```text
$ python3 -B tests/m5d_device.py visual
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5d.XXXXXXXX'
/data/local/tmp/m5d.tPtnH0q0
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 0.9 MB/s (2407 bytes in 0.002s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh
exit=0
$ adb shell 'getprop ro.product.model'
Infinix X6873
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
$ adb push target/m5c-v4 /data/local/tmp/m5d.tPtnH0q0/fps-overlay
target/m5c-v4: 1 file pushed, 0 skipped. 82.6 MB/s (985832 bytes in 0.011s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.tPtnH0q0/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.tPtnH0q0/fps-overlay'
fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97  /data/local/tmp/m5d.tPtnH0q0/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose'
started pid=8272 log=/data/local/tmp/m5d.tPtnH0q0/fps_overlay.log
exit=0
adb exec-out screencap -p exit=0 (1224, 2720) cache/m5d-v4.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --status'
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
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5d.tPtnH0q0/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 97.8 MB/s (1149712 bytes in 0.011s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.tPtnH0q0/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.tPtnH0q0/fps-overlay'
e3932c2d98c7a3a308ca4ccd91a03b0fff2a63760dbfb0d5fbcbca45e8f4bf73  /data/local/tmp/m5d.tPtnH0q0/fps-overlay
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_WI_TIER=invalid /data/local/tmp/m5d.tPtnH0q0/fps-overlay --terminal --hold-secs 2'
fps-overlay terminal pid=8365 binderPoolStarts=1
stack listener registered epoch=1
live seed task=15423 (children=Some([15423]) dumpsys_resumed=Some(15423) dumpsys_root=Some(15423))
live focus task=15423 (stats reset)
FPS callback registered task=15423 generation=1; waiting for first sample
live fps task=15423 fps=11 samples=1 avg=11 min=11 max=11
FPS callback unregistered task=15423 generation=1
stack listener unregistered
terminal exiting cleanly
exit=0
$ adb shell '/data/local/tmp/m5d.tPtnH0q0/fps-overlay --stats --verbose --hold-secs 3'
probe backend=full pid=8380 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=8377 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stack listener registered epoch=1
live seed task=15423 (children=Some([15423]) dumpsys_resumed=Some(15423) dumpsys_root=Some(15423))
live focus task=15423 (stats reset)
FPS callback registered task=15423 generation=1; waiting for first sample
event loop hold=3s input=true
live fps task=15423 fps=7 samples=1 avg=7 min=7 max=7
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=15423 generation=1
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
$ adb shell 'sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --state /data/local/tmp/m5d.tPtnH0q0/state'
started pid=8436 log=/data/local/tmp/m5d.tPtnH0q0/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --status'
running pid=8436 log=/data/local/tmp/m5d.tPtnH0q0/fps_overlay.log
backend=full abi=4
exit=0
$ adb shell 'cat /proc/8436/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
adb exec-out screencap -p exit=0 (1224, 2720) cache/m5d-full.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=26738, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=8436, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9fc0790, touchOcclusionMode=BLOCK_UNTRUSTED
    1192: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 200 360 400 560 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5d.tPtnH0q0/state'
240 500
exit=0
$ adb shell 'sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --log'
probe backend=full pid=8437 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=8436 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=1 skipped=0 finalColor=initial
event loop hold=20s input=true
state saved (240.66699,500.667)
loop done presented=1 skipped=0 wakeups=38
state saved on exit (240.66699,500.667)
exiting cleanly pos=(240.66699,500.667)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --state /data/local/tmp/m5d.tPtnH0q0/state'
started pid=8645 log=/data/local/tmp/m5d.tPtnH0q0/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --log'
probe backend=full pid=8649 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=8645 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(240,500)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=1 skipped=0 finalColor=initial
event loop hold=20s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --status'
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
$ adb shell 'sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --x 40 --y 2500 --state /data/local/tmp/m5d.tPtnH0q0/state'
started pid=8740 log=/data/local/tmp/m5d.tPtnH0q0/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --status'
running pid=8740 log=/data/local/tmp/m5d.tPtnH0q0/fps_overlay.log
backend=full abi=4
exit=0
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=26744, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[1224,0][1224,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[0,40][125,540], ownerPid=8740, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9fbd090, touchOcclusionMode=BLOCK_UNTRUSTED
    1192: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
adb exec-out screencap -p exit=0 (2720, 1224) cache/m5d-full-landscape.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --log'
probe backend=full pid=8743 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=8740 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2500)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=1 skipped=0 finalColor=initial
event loop hold=20s input=true
display changed=2720x1224 orientation=1 pos=(40,1099)
loop done presented=1 skipped=0 wakeups=0
state saved on exit (40,1099)
exiting cleanly pos=(40,1099)
exit=0
$ adb shell 'cat /data/local/tmp/m5d.tPtnH0q0/state'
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
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --x 40 --y 2500 --state /data/local/tmp/m5d.tPtnH0q0/state'
started pid=9126 log=/data/local/tmp/m5d.tPtnH0q0/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --status'
running pid=9126 log=/data/local/tmp/m5d.tPtnH0q0/fps_overlay.log
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
exit=0
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#26776, id=26776, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[1224,0][1224,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=9126, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
adb exec-out screencap -p exit=0 (2720, 1224) cache/m5d-draw-landscape.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh --log'
probe backend=draw pid=9128 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=9126 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (40,1099)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2500)
stress presented=1 skipped=0 finalColor=initial
event loop hold=20s input=false
display changed=2720x1224 orientation=1 pos=(40,1099)
loop done presented=1 skipped=0 wakeups=0
state saved on exit (40,1099)
exiting cleanly pos=(40,1099)
exit=0
$ adb shell 'cat /data/local/tmp/m5d.tPtnH0q0/state'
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
$ adb shell 'rm -f /data/local/tmp/m5d.tPtnH0q0/fps-overlay /data/local/tmp/m5d.tPtnH0q0/fps_overlay.sh /data/local/tmp/m5d.tPtnH0q0/fps_overlay.log /data/local/tmp/m5d.tPtnH0q0/state /data/local/tmp/m5d.tPtnH0q0/compat'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5d.tPtnH0q0'
exit=0
exit=0
```

</details>

### Fault injection and recovery

<details>
<summary>Transcript 10 · 547 lines</summary>

```text
$ python3 -B tests/m5d_device.py failures
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5d.XXXXXXXX'
/data/local/tmp/m5d.O0kaYY2y
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 0.7 MB/s (2407 bytes in 0.003s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh
exit=0
TEST input
$ adb push target/tmpw08p418g/input /data/local/tmp/m5d.O0kaYY2y/fps-overlay
target/tmpw08p418g/input: 1 file pushed, 0 skipped. 156.0 MB/s (1097120 bytes in 0.007s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.O0kaYY2y/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.O0kaYY2y/fps-overlay'
30ffc9e2df8bb813ec1d3568986b455e87268d4798fa89f3012d744dc1785418  /data/local/tmp/m5d.O0kaYY2y/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.O0kaYY2y/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.O0kaYY2y/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=9482 log=/data/local/tmp/m5d.O0kaYY2y/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --status'
running pid=9482 log=/data/local/tmp/m5d.O0kaYY2y/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: load: dlopen failed: cannot locate symbol "_ZN7android3gui16XindowInfoHandleC1Ev" referenced by "/data/local/tmp/m5d.O0kaYY2y/fps-overlay"...
live fps task=15423 fps=63 samples=4 avg=61 min=23 max=90
exit=0
$ adb shell 'cat /proc/9482/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#26805, id=26805, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=9482, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --log'
probe backend=full pid=9483 parentPoolStarts=0
probe backend=draw pid=9485 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: load: dlopen failed: cannot locate symbol "_ZN7android3gui16XindowInfoHandleC1Ev" referenced by "/data/local/tmp/m5d.O0kaYY2y/fps-overlay"...
fps-overlay 0.1.0 shimVersion=4 pid=9482 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15423 (children=Some([15423]) dumpsys_resumed=Some(15423) dumpsys_root=Some(15423))
live focus task=15423 (stats reset)
FPS callback registered task=15423 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=15423 fps=23 samples=1 avg=23 min=23 max=23
live fps task=15423 fps=66 samples=2 avg=44 min=23 max=66
live fps task=15423 fps=90 samples=3 avg=60 min=23 max=90
live fps task=15423 fps=63 samples=4 avg=61 min=23 max=90
live fps task=15423 fps=55 samples=5 avg=59 min=23 max=90
loop done presented=6 skipped=0 wakeups=10
FPS callback unregistered task=15423 generation=1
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
TEST gui
$ adb push target/tmpw08p418g/gui /data/local/tmp/m5d.O0kaYY2y/fps-overlay
target/tmpw08p418g/gui: 1 file pushed, 0 skipped. 69.8 MB/s (1097120 bytes in 0.015s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.O0kaYY2y/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.O0kaYY2y/fps-overlay'
449b824d09649f10cba9c10a8f896d0efb3edb4751309b88bb77091b4ee7e48d  /data/local/tmp/m5d.O0kaYY2y/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.O0kaYY2y/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.O0kaYY2y/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell '/data/local/tmp/m5d.O0kaYY2y/fps-overlay --synthetic --hold-secs 1'
graphics test unavailable: full probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.O0kaYY2y/fps-overlay"...; draw probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.O0kaYY2y/fps-overlay"...
exit=1
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=9685 log=/data/local/tmp/m5d.O0kaYY2y/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --status'
running pid=9685 log=/data/local/tmp/m5d.O0kaYY2y/fps_overlay.log
WARN terminal: full probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.O0kaYY2y/fps-overlay"...; draw probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.O0kaYY2y/fps-overlay"...
fps-overlay terminal pid=9685 binderPoolStarts=1
live fps task=15423 fps=50 samples=5 avg=56 min=45 max=73
exit=0
$ adb shell 'cat /proc/9685/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --log'
probe backend=full pid=9686 parentPoolStarts=0
probe backend=draw pid=9687 parentPoolStarts=0
WARN terminal: full probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.O0kaYY2y/fps-overlay"...; draw probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.O0kaYY2y/fps-overlay"...
fps-overlay terminal pid=9685 binderPoolStarts=1
stack listener registered epoch=1
live seed task=15423 (children=Some([15423]) dumpsys_resumed=Some(15423) dumpsys_root=Some(15423))
live focus task=15423 (stats reset)
FPS callback registered task=15423 generation=1; waiting for first sample
live fps task=15423 fps=45 samples=1 avg=45 min=45 max=45
live fps task=15423 fps=73 samples=2 avg=59 min=45 max=73
live fps task=15423 fps=58 samples=3 avg=59 min=45 max=73
live fps task=15423 fps=53 samples=4 avg=57 min=45 max=73
live fps task=15423 fps=50 samples=5 avg=56 min=45 max=73
live fps task=15423 fps=54 samples=6 avg=56 min=45 max=73
FPS callback unregistered task=15423 generation=1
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
$ adb push target/tmpw08p418g/variant /data/local/tmp/m5d.O0kaYY2y/fps-overlay
target/tmpw08p418g/variant: 1 file pushed, 0 skipped. 112.5 MB/s (1047968 bytes in 0.009s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.O0kaYY2y/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.O0kaYY2y/fps-overlay'
9d57b9e579adbdc9bb4a96a16648e008a15f216c55a69c401ee5b424aca1035f  /data/local/tmp/m5d.O0kaYY2y/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.O0kaYY2y/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.O0kaYY2y/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=9824 log=/data/local/tmp/m5d.O0kaYY2y/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --status'
running pid=9824 log=/data/local/tmp/m5d.O0kaYY2y/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: entry: incompatible v4 table
live fps task=15423 fps=37 samples=4 avg=65 min=37 max=90
exit=0
$ adb shell 'cat /proc/9824/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#26807, id=26807, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=9824, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --log'
probe backend=full pid=9825 parentPoolStarts=0
probe backend=draw pid=9826 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: entry: incompatible v4 table
fps-overlay 0.1.0 shimVersion=4 pid=9824 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15423 (children=Some([15423]) dumpsys_resumed=Some(15423) dumpsys_root=Some(15423))
live focus task=15423 (stats reset)
FPS callback registered task=15423 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=15423 fps=90 samples=1 avg=90 min=90 max=90
live fps task=15423 fps=43 samples=3 avg=74 min=43 max=90
live fps task=15423 fps=37 samples=4 avg=65 min=37 max=90
live fps task=15423 fps=48 samples=5 avg=62 min=37 max=90
loop done presented=5 skipped=0 wakeups=9
FPS callback unregistered task=15423 generation=1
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
$ adb push target/tmpw08p418g/crash /data/local/tmp/m5d.O0kaYY2y/fps-overlay
target/tmpw08p418g/crash: 1 file pushed, 0 skipped. 140.1 MB/s (1097120 bytes in 0.007s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.O0kaYY2y/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.O0kaYY2y/fps-overlay'
0d59f043fdaa9bc15b94402c26a2318ffeaf51c268464d8250c34dd3d8a516f8  /data/local/tmp/m5d.O0kaYY2y/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.O0kaYY2y/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.O0kaYY2y/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=10033 log=/data/local/tmp/m5d.O0kaYY2y/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --status'
running pid=10033 log=/data/local/tmp/m5d.O0kaYY2y/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: signal 5
live fps task=15423 fps=10 samples=2 avg=11 min=10 max=11
exit=0
$ adb shell 'cat /proc/10033/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#26810, id=26810, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=10033, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --log'
probe backend=full pid=10034 parentPoolStarts=0
probe backend=draw pid=10043 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: signal 5
fps-overlay 0.1.0 shimVersion=4 pid=10033 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15423 (children=Some([15423]) dumpsys_resumed=Some(15423) dumpsys_root=Some(15423))
live focus task=15423 (stats reset)
FPS callback registered task=15423 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=15423 fps=11 samples=1 avg=11 min=11 max=11
live fps task=15423 fps=10 samples=2 avg=11 min=10 max=11
live fps task=15423 fps=7 samples=3 avg=10 min=7 max=11
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=15423 generation=1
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
$ adb push target/tmpw08p418g/timeout /data/local/tmp/m5d.O0kaYY2y/fps-overlay
target/tmpw08p418g/timeout: 1 file pushed, 0 skipped. 66.2 MB/s (1097120 bytes in 0.016s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.O0kaYY2y/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.O0kaYY2y/fps-overlay'
9741a395e2c72d50bdfe0f7baf8f21a1902704c2f8b0237b517d7ae2f268300c  /data/local/tmp/m5d.O0kaYY2y/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.O0kaYY2y/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.O0kaYY2y/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --hold-secs 20 --verbose --state /data/local/tmp/m5d.O0kaYY2y/state'
started pid=10254 log=/data/local/tmp/m5d.O0kaYY2y/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --status'
running pid=10254 log=/data/local/tmp/m5d.O0kaYY2y/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --log'
probe backend=full pid=10255 parentPoolStarts=0
exit=0
$ adb shell 'ls -l /proc/10255/fd | grep fps_overlay.lock'
exit=1
$ adb shell 'dumpsys input | grep fps_probe_'
      0: name=fps_probe_10255, id=26811, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[-31,-31][-23,-23], ownerPid=10255, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9fb2e50, touchOcclusionMode=BLOCK_UNTRUSTED
    1019: channelName='fps_probe_10255', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell '/data/local/tmp/m5d.O0kaYY2y/fps-overlay --terminal --hold-secs 1'
fps-overlay already running (lock held); exiting
exit=1
$ adb shell 'test ! -e /data/local/tmp/m5d.O0kaYY2y/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --status'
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
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=10363 log=/data/local/tmp/m5d.O0kaYY2y/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --status'
running pid=10363 log=/data/local/tmp/m5d.O0kaYY2y/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: timeout
live fps task=15423 fps=17 samples=3 avg=18 min=17 max=20
exit=0
$ adb shell 'cat /proc/10363/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#26814, id=26814, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=10363, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --log'
probe backend=full pid=10364 parentPoolStarts=0
probe backend=draw pid=10375 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: timeout
fps-overlay 0.1.0 shimVersion=4 pid=10363 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15423 (children=Some([15423]) dumpsys_resumed=Some(15423) dumpsys_root=Some(15423))
live focus task=15423 (stats reset)
FPS callback registered task=15423 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=15423 fps=20 samples=1 avg=20 min=20 max=20
live fps task=15423 fps=18 samples=2 avg=19 min=18 max=20
live fps task=15423 fps=17 samples=3 avg=18 min=17 max=20
live fps task=15423 fps=18 samples=4 avg=18 min=17 max=20
FPS callback unregistered task=15423 generation=1
live focus task=2 (stats reset)
FPS callback registered task=2 generation=2; waiting for first sample
live fps task=2 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=7 skipped=0 wakeups=13
FPS callback unregistered task=2 generation=2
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
$ adb push target/tmpw08p418g/present /data/local/tmp/m5d.O0kaYY2y/fps-overlay
target/tmpw08p418g/present: 1 file pushed, 0 skipped. 188.1 MB/s (1097120 bytes in 0.006s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.O0kaYY2y/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.O0kaYY2y/fps-overlay'
ec9bcce66f0ac8a28f40bc8c28499ac457b66600eaa183299b37f57de8a7b001  /data/local/tmp/m5d.O0kaYY2y/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.O0kaYY2y/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.O0kaYY2y/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=10873 log=/data/local/tmp/m5d.O0kaYY2y/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --status'
running pid=10873 log=/data/local/tmp/m5d.O0kaYY2y/fps_overlay.log
backend=full abi=4
WARN terminal: first present: rc=-12
fps-overlay terminal pid=10873 binderPoolStarts=1
live fps task=15427 fps=70 samples=3 avg=77 min=70 max=83
exit=0
$ adb shell 'cat /proc/10873/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh --log'
probe backend=full pid=10874 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=10873 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
event loop hold=20s input=true
loop done presented=0 skipped=0 wakeups=0
WARN terminal: first present: rc=-12
fps-overlay terminal pid=10873 binderPoolStarts=1
stack listener registered epoch=1
live seed task=15427 (children=Some([15427]) dumpsys_resumed=Some(15427) dumpsys_root=Some(15427))
live focus task=15427 (stats reset)
FPS callback registered task=15427 generation=1; waiting for first sample
live fps task=15427 fps=83 samples=1 avg=83 min=83 max=83
live fps task=15427 fps=78 samples=2 avg=81 min=78 max=83
live fps task=15427 fps=70 samples=3 avg=77 min=70 max=83
live fps task=15427 fps=70 samples=4 avg=75 min=70 max=83
FPS callback unregistered task=15427 generation=1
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
$ adb shell 'rm -f /data/local/tmp/m5d.O0kaYY2y/fps-overlay /data/local/tmp/m5d.O0kaYY2y/fps_overlay.sh /data/local/tmp/m5d.O0kaYY2y/fps_overlay.log /data/local/tmp/m5d.O0kaYY2y/state /data/local/tmp/m5d.O0kaYY2y/compat'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5d.O0kaYY2y'
exit=0
exit=0
```

</details>

### Draw-only cycles and rejection of the QPR2 library on 36.0

<details>
<summary>Transcript 11 · 363 lines</summary>

```text
$ python3 -B tests/m5e_device.py draw
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'mktemp -d /data/local/tmp/m5e.XXXXXXXX'
/data/local/tmp/m5e.883FkfHg
exit=0
$ adb push target/qpr2-gate /data/local/tmp/m5e.883FkfHg/gate
target/qpr2-gate: 1 file pushed, 0 skipped. 11.2 MB/s (7200 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5e.883FkfHg/gate'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5e.883FkfHg/gate'
1ea8a81f16e2bc61bed5076ccc378b48eec8145adb9aeb897e039f42b678eb32  /data/local/tmp/m5e.883FkfHg/gate
exit=0
$ adb push target/backends/libfps_qpr2_v4.so /data/local/tmp/m5e.883FkfHg/qpr2.so
target/backends/libfps_qpr2_v4.so: 1 file pushed, 0 skipped. 43.2 MB/s (51760 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5e.883FkfHg/qpr2.so'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5e.883FkfHg/qpr2.so'
b538e163b4883c8d7ef586ffb86bbbeee0fb4cbd9f445e228ade59da39723b49  /data/local/tmp/m5e.883FkfHg/qpr2.so
exit=0
$ adb shell '/data/local/tmp/m5e.883FkfHg/gate /data/local/tmp/m5e.883FkfHg/qpr2.so'
PASS SDK 36.0: QPR2 DSO loaded, entry refused activation
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5e.883FkfHg/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 68.0 MB/s (1149712 bytes in 0.016s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5e.883FkfHg/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5e.883FkfHg/fps-overlay'
e3932c2d98c7a3a308ca4ccd91a03b0fff2a63760dbfb0d5fbcbca45e8f4bf73  /data/local/tmp/m5e.883FkfHg/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5e.883FkfHg/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell 'timeout 90 env FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 /data/local/tmp/m5e.883FkfHg/fps-overlay --stats --stress-frames 60 --stress-runs 20 --hold-secs 1 --verbose'
probe backend=draw pid=11225 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
$ adb shell 'ls /proc/11224/fd | wc -l'
26
exit=0
$ adb shell 'dumpsys meminfo -s 11224 | grep "TOTAL PSS:"'
           TOTAL PSS:    18825            TOTAL RSS:    28864      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/11224/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
/data/data/com.termux/files/home/fps-overlay/tests/m5e_device.py:22: DeprecationWarning: Image.Image.getdata is deprecated and will be removed in Pillow 14 (2027-10-15). Use get_flattened_data instead.
  color, count = Counter(crop.getdata()).most_common(1)[0]
adb exec-out screencap -p exit=0 (1224, 2720) cache/m5e-draw1.png (0, 0, 255) 57564
event loop hold=1s input=false
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=1/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
event loop hold=1s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=2/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
event loop hold=1s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=3/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
event loop hold=1s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=4/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
$ adb shell 'ls /proc/11224/fd | wc -l'
26
exit=0
$ adb shell 'dumpsys meminfo -s 11224 | grep "TOTAL PSS:"'
           TOTAL PSS:    18865            TOTAL RSS:    28904      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/11224/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
event loop hold=1s input=false
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=5/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
event loop hold=1s input=false
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=6/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
event loop hold=1s input=false
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=7/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
event loop hold=1s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=8/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
event loop hold=1s input=false
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=9/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
$ adb shell 'ls /proc/11224/fd | wc -l'
26
exit=0
$ adb shell 'dumpsys meminfo -s 11224 | grep "TOTAL PSS:"'
           TOTAL PSS:    18866            TOTAL RSS:    28904      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/11224/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
event loop hold=1s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=10/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
event loop hold=1s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=11/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
event loop hold=1s input=false
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=12/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
event loop hold=1s input=false
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=13/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
event loop hold=1s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=14/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
$ adb shell 'ls /proc/11224/fd | wc -l'
26
exit=0
$ adb shell 'dumpsys meminfo -s 11224 | grep "TOTAL PSS:"'
           TOTAL PSS:    18867            TOTAL RSS:    28904      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/11224/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
event loop hold=1s input=false
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=15/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
event loop hold=1s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=16/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
event loop hold=1s input=false
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=17/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
event loop hold=1s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=18/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
event loop hold=1s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=19/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=11224 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
$ adb shell 'ls /proc/11224/fd | wc -l'
26
exit=0
$ adb shell 'dumpsys meminfo -s 11224 | grep "TOTAL PSS:"'
           TOTAL PSS:    18866            TOTAL RSS:    28904      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/11224/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
/data/data/com.termux/files/home/fps-overlay/tests/m5e_device.py:22: DeprecationWarning: Image.Image.getdata is deprecated and will be removed in Pillow 14 (2027-10-15). Use get_flattened_data instead.
  color, count = Counter(crop.getdata()).most_common(1)[0]
adb exec-out screencap -p exit=0 (1224, 2720) cache/m5e-draw20.png (0, 0, 255) 57564
event loop hold=1s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=20/20 detached=true drained=true
exit=0
PASS draw pid=11224 20x60 drained, retries=1151, (FD, PSS KiB)=[(26, 18825), (26, 18865), (26, 18866), (26, 18867), (26, 18866)]
$ adb shell 'rm -f /data/local/tmp/m5e.883FkfHg/fps-overlay /data/local/tmp/m5e.883FkfHg/gate /data/local/tmp/m5e.883FkfHg/qpr2.so'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5e.883FkfHg'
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

### Full cycles

<details>
<summary>Transcript 12 · 359 lines</summary>

```text
$ python3 -B tests/m5e_device.py full
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'mktemp -d /data/local/tmp/m5e.XXXXXXXX'
/data/local/tmp/m5e.ua6aVmMj
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5e.ua6aVmMj/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 161.5 MB/s (1149712 bytes in 0.007s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5e.ua6aVmMj/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5e.ua6aVmMj/fps-overlay'
e3932c2d98c7a3a308ca4ccd91a03b0fff2a63760dbfb0d5fbcbca45e8f4bf73  /data/local/tmp/m5e.ua6aVmMj/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5e.ua6aVmMj/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell 'timeout 90 /data/local/tmp/m5e.ua6aVmMj/fps-overlay --stats --stress-frames 60 --stress-runs 20 --hold-secs 1 --verbose'
probe backend=full pid=12734 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=65 finalColor=blue
$ adb shell 'ls /proc/12733/fd | wc -l'
26
exit=0
$ adb shell 'dumpsys meminfo -s 12733 | grep "TOTAL PSS:"'
           TOTAL PSS:    19089            TOTAL RSS:    29056      TOTAL SWAP (KB):        8
exit=0
$ adb shell 'cat /proc/12733/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
adb exec-out screencap -p exit=0 (1224, 2720) cache/m5e-full1.png (0, 0, 255) 57564
event loop hold=1s input=true
loop done presented=60 skipped=65 wakeups=2
exiting cleanly pos=(40,300)
stress run=1/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=61 finalColor=blue
event loop hold=1s input=true
loop done presented=60 skipped=61 wakeups=1
exiting cleanly pos=(40,300)
stress run=2/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=68 finalColor=blue
event loop hold=1s input=true
loop done presented=60 skipped=68 wakeups=1
exiting cleanly pos=(40,300)
stress run=3/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=60 finalColor=blue
event loop hold=1s input=true
loop done presented=60 skipped=60 wakeups=1
exiting cleanly pos=(40,300)
stress run=4/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=60 finalColor=blue
$ adb shell 'ls /proc/12733/fd | wc -l'
27
exit=0
$ adb shell 'dumpsys meminfo -s 12733 | grep "TOTAL PSS:"'
           TOTAL PSS:    19208            TOTAL RSS:    29104      TOTAL SWAP (KB):       48
exit=0
$ adb shell 'cat /proc/12733/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
event loop hold=1s input=true
loop done presented=60 skipped=60 wakeups=1
exiting cleanly pos=(40,300)
stress run=5/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=63 finalColor=blue
event loop hold=1s input=true
loop done presented=60 skipped=63 wakeups=2
exiting cleanly pos=(40,300)
stress run=6/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=60 finalColor=blue
event loop hold=1s input=true
loop done presented=60 skipped=60 wakeups=1
exiting cleanly pos=(40,300)
stress run=7/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=67 finalColor=blue
event loop hold=1s input=true
loop done presented=60 skipped=67 wakeups=1
exiting cleanly pos=(40,300)
stress run=8/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=66 finalColor=blue
event loop hold=1s input=true
loop done presented=60 skipped=66 wakeups=1
exiting cleanly pos=(40,300)
stress run=9/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=63 finalColor=blue
$ adb shell 'ls /proc/12733/fd | wc -l'
26
exit=0
$ adb shell 'dumpsys meminfo -s 12733 | grep "TOTAL PSS:"'
           TOTAL PSS:    19133            TOTAL RSS:    29036      TOTAL SWAP (KB):       28
exit=0
$ adb shell 'cat /proc/12733/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
event loop hold=1s input=true
loop done presented=60 skipped=63 wakeups=2
exiting cleanly pos=(40,300)
stress run=10/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=60 finalColor=blue
event loop hold=1s input=true
loop done presented=60 skipped=60 wakeups=1
exiting cleanly pos=(40,300)
stress run=11/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=67 finalColor=blue
event loop hold=1s input=true
loop done presented=60 skipped=67 wakeups=1
exiting cleanly pos=(40,300)
stress run=12/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=64 finalColor=blue
event loop hold=1s input=true
loop done presented=60 skipped=64 wakeups=1
exiting cleanly pos=(40,300)
stress run=13/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=64 finalColor=blue
event loop hold=1s input=true
loop done presented=60 skipped=64 wakeups=2
exiting cleanly pos=(40,300)
stress run=14/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=63 finalColor=blue
$ adb shell 'ls /proc/12733/fd | wc -l'
27
exit=0
$ adb shell 'dumpsys meminfo -s 12733 | grep "TOTAL PSS:"'
           TOTAL PSS:    19128            TOTAL RSS:    29028      TOTAL SWAP (KB):       28
exit=0
$ adb shell 'cat /proc/12733/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
event loop hold=1s input=true
loop done presented=60 skipped=63 wakeups=1
exiting cleanly pos=(40,300)
stress run=15/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=58 finalColor=blue
event loop hold=1s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=16/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=59 finalColor=blue
event loop hold=1s input=true
loop done presented=60 skipped=59 wakeups=2
exiting cleanly pos=(40,300)
stress run=17/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=70 finalColor=blue
event loop hold=1s input=true
loop done presented=60 skipped=70 wakeups=2
exiting cleanly pos=(40,300)
stress run=18/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=76 finalColor=blue
event loop hold=1s input=true
loop done presented=60 skipped=76 wakeups=2
exiting cleanly pos=(40,300)
stress run=19/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=12733 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stress presented=60 skipped=74 finalColor=blue
$ adb shell 'ls /proc/12733/fd | wc -l'
27
exit=0
$ adb shell 'dumpsys meminfo -s 12733 | grep "TOTAL PSS:"'
           TOTAL PSS:    18331            TOTAL RSS:    27048       TOTAL SWAP PSS:     1064
exit=0
$ adb shell 'cat /proc/12733/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
adb exec-out screencap -p exit=0 (1224, 2720) cache/m5e-full20.png (0, 0, 255) 57564
event loop hold=1s input=true
loop done presented=60 skipped=74 wakeups=2
exiting cleanly pos=(40,300)
stress run=20/20 detached=true drained=true
exit=0
PASS full pid=12733 20x60 drained, retries=1288, (FD, PSS KiB)=[(26, 19089), (27, 19208), (26, 19133), (27, 19128), (27, 18331)]
$ adb shell 'rm -f /data/local/tmp/m5e.ua6aVmMj/fps-overlay /data/local/tmp/m5e.ua6aVmMj/gate /data/local/tmp/m5e.ua6aVmMj/qpr2.so'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5e.ua6aVmMj'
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

## M5f touch (2026-12-23)

Infinix X6873, Android 16 SDK 36.0, build BP2A.250605.031.A3/301500018,
4 KiB, 1224×2720, density override 356. Termux build, adb shell uid 2000,
no su. Final packaged SHA-256:
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0.
Logs: cache/m5f-*.log. Only the overlay crops listed in the logs were saved;
the visual/stress scripts reuse their M5d/M5e filenames. Test copies ran in
private temporary directories. The visual test restored the rotation settings.

**Verdict: PASS on this firmware.** 65 graphics and 23 terminal tests passed.
All three packaged backend import sets matched the device exports; this does
not qualify 36.1. The live checks covered profile, forced ELF and forced Parcel,
portrait to landscape, startup while already rotated and a landscape swipe.
A second native test receiver used the same backends with a unique layer and
private lock. Android named that receiver as the foreground target for a DOWN
five pixels beyond the right edge. Its drag saved the expected position; the
upper pill did not move. A separate MOVE/CANCEL saved the upper position.
SIGKILL removed the upper window and channel and a subsequent drag reached
the lower receiver. The two-pointer ordering and lift tests use synthetic
records over a real nonblocking seqpacket socket, not a new hardware capture.

The test-only full backend substitutes a socket pair for the receiver fd after
real channel creation, or shifts the submitted trial-qualified production layer
10 px after local Parcel validation. The real channel stays owned by the shim
until teardown. Truncated motion, disconnect, blocked FINISHED and region
mismatch each left one draw-only layer, an empty region and no channel; a drag
through the overlap reached the lower receiver. Reporting a destruction timeout
after actual removal stopped graphics without creating a new layer. No fault
hooks are in the release. The earlier build also passed the M5d failure matrix.

Two initial stress attempts failed: one produced no PSS sample, and terminating
local adb left a remote layer briefly visible (the separate cleanup recheck
passed); another sampled black pixels. The latter's precise cause is unproven.
The revised harness waits for event-loop readiness, captures before the memory
queries, holds each frame for two seconds, retries missing PSS samples, and
signals the staged executable on early failure. The same final binary passed
20 × 60 submissions with 20 verified attachments and drained teardowns, 27 FDs
at all five samples, warm PSS 19,542–19,544 KiB, blue first and last crops, and
no remaining overlay, channel, probe or process. No claims for other devices.

### First build, device smoke and dispatcher format

```text
$ cargo test --offline --quiet

running 61 tests
.............................................................
test result: ok. 61 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.10s

exit=0
```

```text
$ ./scripts/build.sh
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 5.53s
fps-overlay: API 33 checked 115 imports ['LIBBINDER_NDK', 'LIBBINDER_NDK31', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 189 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=ae1c15b7a1146ef7f212abee671ec7d519c72a2db76b9ec2c43de724221dd90f
libfps_draw_v4.so: 70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=2c6bfdd4f91d47f2d3e230e666a87056d8fee22fe2177f7a81178a95e4c3409b
libfps_qpr2_v4.so: 87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=629b71950910bcf2f127a1ca9a774988475141c98a5844c78a77743e1a6e1afd
target/aarch64-linux-android/release/fps-overlay bytes=1166104 sha256=62170f9132f3866005ea9dbd4cc6a6f8a81d7bf0ce51453ba7b3604f15fbd9aa
exit=0
```

<details>
<summary>Transcript 13 · 61 lines</summary>

```text
$ cat cache/m5f_smoke.py
from m5d_device import *
cleanup()
d=shell('mktemp -d /data/local/tmp/m5f.XXXXXXXX')
p=d+'/fps-overlay'
try:
    install(OUTPUT,p)
    raw=shell(p+' --stats --stress-frames 1 --verbose --hold-secs 1')
    assert 'dispatcher=verified' in raw
finally:
    shell('rm -f '+p)
    shell('rmdir '+d)
    cleanup()
$ PYTHONPATH=tests python3 -B cache/m5f_smoke.py
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5f.XXXXXXXX'
/data/local/tmp/m5f.YJ3NIyqm
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5f.YJ3NIyqm/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 66.1 MB/s (1166104 bytes in 0.017s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.YJ3NIyqm/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.YJ3NIyqm/fps-overlay'
62170f9132f3866005ea9dbd4cc6a6f8a81d7bf0ce51453ba7b3604f15fbd9aa  /data/local/tmp/m5f.YJ3NIyqm/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5f.YJ3NIyqm/fps-overlay --stats --stress-frames 1 --verbose --hold-secs 1'
probe backend=full pid=23699 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=23696 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
stress presented=1 skipped=0 finalColor=initial
event loop hold=1s input=true
loop done presented=1 skipped=0 wakeups=0
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.YJ3NIyqm/fps-overlay'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5f.YJ3NIyqm'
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

```text
$ adb shell 'dumpsys input | grep -E "^  DispatchEnabled:|^  DispatchFrozen:|^    Windows:|^  Connections:|^  RecentQueue:"'
  DispatchEnabled: true
  DispatchFrozen: false
    Windows:
  Connections:
  RecentQueue: length=10
exit=0
```

### Initial integration and export checks

```text
$ cargo test --offline --quiet

running 64 tests
................................................................
test result: ok. 64 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.11s

exit=0
```

```text
$ cargo test --offline --no-default-features --quiet --target-dir target/terminal

running 23 tests
.......................
test result: ok. 23 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s

exit=0
```

```text
$ ./scripts/build.sh
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 5.24s
fps-overlay: API 33 checked 115 imports ['LIBBINDER_NDK', 'LIBBINDER_NDK31', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 189 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=ae1c15b7a1146ef7f212abee671ec7d519c72a2db76b9ec2c43de724221dd90f
libfps_draw_v4.so: 70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=2c6bfdd4f91d47f2d3e230e666a87056d8fee22fe2177f7a81178a95e4c3409b
libfps_qpr2_v4.so: 87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=629b71950910bcf2f127a1ca9a774988475141c98a5844c78a77743e1a6e1afd
target/aarch64-linux-android/release/fps-overlay bytes=1166104 sha256=44ef646bb4276280e15c080b83926fbeea8857a1329306f4b8ffdc085a15fefc
exit=0
```

<details>
<summary>Transcript 14 · 339 lines</summary>

```text
$ python3 -B tests/m5d_device.py visual
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5d.XXXXXXXX'
/data/local/tmp/m5d.eBhlh96v
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 0.8 MB/s (2407 bytes in 0.003s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh
exit=0
$ adb shell 'getprop ro.product.model'
Infinix X6873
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
$ adb push target/m5c-v4 /data/local/tmp/m5d.eBhlh96v/fps-overlay
target/m5c-v4: 1 file pushed, 0 skipped. 56.0 MB/s (985832 bytes in 0.017s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.eBhlh96v/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.eBhlh96v/fps-overlay'
fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97  /data/local/tmp/m5d.eBhlh96v/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose'
started pid=25377 log=/data/local/tmp/m5d.eBhlh96v/fps_overlay.log
exit=0
adb exec-out screencap -p exit=0 (1224, 2720) cache/m5d-v4.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --status'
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
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5d.eBhlh96v/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 87.3 MB/s (1166104 bytes in 0.013s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.eBhlh96v/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.eBhlh96v/fps-overlay'
44ef646bb4276280e15c080b83926fbeea8857a1329306f4b8ffdc085a15fefc  /data/local/tmp/m5d.eBhlh96v/fps-overlay
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_WI_TIER=invalid /data/local/tmp/m5d.eBhlh96v/fps-overlay --terminal --hold-secs 2'
fps-overlay terminal pid=25449 binderPoolStarts=1
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
live fps task=15412 fps=60 samples=1 avg=60 min=60 max=60
live fps task=15412 fps=47 samples=2 avg=54 min=47 max=60
live fps task=15412 fps=47 samples=3 avg=51 min=47 max=60
live fps task=15412 fps=47 samples=4 avg=50 min=47 max=60
FPS callback unregistered task=15412 generation=1
stack listener unregistered
terminal exiting cleanly
exit=0
$ adb shell '/data/local/tmp/m5d.eBhlh96v/fps-overlay --stats --verbose --hold-secs 3'
probe backend=full pid=25504 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=25501 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
event loop hold=3s input=true
live fps task=15412 fps=58 samples=1 avg=58 min=58 max=58
live fps task=15412 fps=46 samples=2 avg=52 min=46 max=58
live fps task=15412 fps=58 samples=4 avg=52 min=46 max=58
live fps task=15412 fps=48 samples=5 avg=51 min=46 max=58
loop done presented=6 skipped=0 wakeups=11
FPS callback unregistered task=15412 generation=1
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
$ adb shell 'sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --state /data/local/tmp/m5d.eBhlh96v/state'
started pid=25559 log=/data/local/tmp/m5d.eBhlh96v/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --status'
running pid=25559 log=/data/local/tmp/m5d.eBhlh96v/fps_overlay.log
backend=full abi=4
exit=0
$ adb shell 'cat /proc/25559/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
adb exec-out screencap -p exit=0 (1224, 2720) cache/m5d-full.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28359, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=25559, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9df4110, touchOcclusionMode=BLOCK_UNTRUSTED
    945: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 200 360 400 560 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5d.eBhlh96v/state'
240 500
exit=0
$ adb shell 'sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --log'
probe backend=full pid=25560 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=25559 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=20s input=true
state saved (240.66699,500.667)
loop done presented=1 skipped=0 wakeups=38
state saved on exit (240.66699,500.667)
exiting cleanly pos=(240.66699,500.667)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --state /data/local/tmp/m5d.eBhlh96v/state'
started pid=25688 log=/data/local/tmp/m5d.eBhlh96v/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --log'
probe backend=full pid=25689 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=25688 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(240,500)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=20s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --status'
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
$ adb shell 'sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --x 40 --y 2500 --state /data/local/tmp/m5d.eBhlh96v/state'
started pid=25776 log=/data/local/tmp/m5d.eBhlh96v/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --status'
running pid=25776 log=/data/local/tmp/m5d.eBhlh96v/fps_overlay.log
backend=full abi=4
exit=0
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28372, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[1224,0][1224,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[0,40][125,540], ownerPid=25776, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9d95150, touchOcclusionMode=BLOCK_UNTRUSTED
    945: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
adb exec-out screencap -p exit=0 (2720, 1224) cache/m5d-full-landscape.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --log'
probe backend=full pid=25777 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=25776 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (240,500)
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
$ adb shell 'cat /data/local/tmp/m5d.eBhlh96v/state'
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
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --x 40 --y 2500 --state /data/local/tmp/m5d.eBhlh96v/state'
started pid=25959 log=/data/local/tmp/m5d.eBhlh96v/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --status'
running pid=25959 log=/data/local/tmp/m5d.eBhlh96v/fps_overlay.log
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
exit=0
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#28397, id=28397, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[1224,0][1224,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=25959, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
adb exec-out screencap -p exit=0 (2720, 1224) cache/m5d-draw-landscape.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh --log'
probe backend=draw pid=25960 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=25959 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (40,1099)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2500)
stress presented=1 skipped=0 finalColor=initial
event loop hold=20s input=false
display changed=2720x1224 orientation=1 pos=(40,1099)
loop done presented=1 skipped=0 wakeups=0
state saved on exit (40,1099)
exiting cleanly pos=(40,1099)
exit=0
$ adb shell 'cat /data/local/tmp/m5d.eBhlh96v/state'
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
$ adb shell 'rm -f /data/local/tmp/m5d.eBhlh96v/fps-overlay /data/local/tmp/m5d.eBhlh96v/fps_overlay.sh /data/local/tmp/m5d.eBhlh96v/fps_overlay.log /data/local/tmp/m5d.eBhlh96v/state /data/local/tmp/m5d.eBhlh96v/compat'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5d.eBhlh96v'
exit=0
exit=0
```

</details>

<details>
<summary>Transcript 15 · 549 lines</summary>

```text
$ python3 -B tests/m5d_device.py failures
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5d.XXXXXXXX'
/data/local/tmp/m5d.Sr9ileP5
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 0.6 MB/s (2407 bytes in 0.004s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh
exit=0
TEST input
$ adb push target/tmpjcybcwcn/input /data/local/tmp/m5d.Sr9ileP5/fps-overlay
target/tmpjcybcwcn/input: 1 file pushed, 0 skipped. 85.7 MB/s (1113512 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.Sr9ileP5/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.Sr9ileP5/fps-overlay'
922e4c4175259777d8510ab9307e2f179d293a586dc94be190e945e58f357a2d  /data/local/tmp/m5d.Sr9ileP5/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.Sr9ileP5/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.Sr9ileP5/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=26319 log=/data/local/tmp/m5d.Sr9ileP5/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --status'
running pid=26319 log=/data/local/tmp/m5d.Sr9ileP5/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: load: dlopen failed: cannot locate symbol "_ZN7android3gui16XindowInfoHandleC1Ev" referenced by "/data/local/tmp/m5d.Sr9ileP5/fps-overlay"...
live fps task=15421 fps=44 samples=4 avg=39 min=37 max=44
exit=0
$ adb shell 'cat /proc/26319/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#28481, id=28481, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=26319, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --log'
probe backend=full pid=26320 parentPoolStarts=0
probe backend=draw pid=26321 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: load: dlopen failed: cannot locate symbol "_ZN7android3gui16XindowInfoHandleC1Ev" referenced by "/data/local/tmp/m5d.Sr9ileP5/fps-overlay"...
fps-overlay 0.1.0 shimVersion=4 pid=26319 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15421 (children=Some([15421]) dumpsys_resumed=Some(15421) dumpsys_root=Some(15421))
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=15421 fps=37 samples=1 avg=37 min=37 max=37
live fps task=15421 fps=38 samples=2 avg=37 min=37 max=38
live fps task=15421 fps=44 samples=4 avg=39 min=37 max=44
live fps task=15421 fps=50 samples=5 avg=41 min=37 max=50
live fps task=15421 fps=51 samples=6 avg=43 min=37 max=51
loop done presented=6 skipped=0 wakeups=11
FPS callback unregistered task=15421 generation=1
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
TEST gui
$ adb push target/tmpjcybcwcn/gui /data/local/tmp/m5d.Sr9ileP5/fps-overlay
target/tmpjcybcwcn/gui: 1 file pushed, 0 skipped. 110.7 MB/s (1113512 bytes in 0.010s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.Sr9ileP5/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.Sr9ileP5/fps-overlay'
23d90c9b1a4a26d6c1eb92ff3f6437ec167ab51802a69b46ce5e3d01da26914b  /data/local/tmp/m5d.Sr9ileP5/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.Sr9ileP5/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.Sr9ileP5/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell '/data/local/tmp/m5d.Sr9ileP5/fps-overlay --synthetic --hold-secs 1'
graphics test unavailable: full probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.Sr9ileP5/fps-overlay"...; draw probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.Sr9ileP5/fps-overlay"...
exit=1
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=26471 log=/data/local/tmp/m5d.Sr9ileP5/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --status'
running pid=26471 log=/data/local/tmp/m5d.Sr9ileP5/fps_overlay.log
WARN terminal: full probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.Sr9ileP5/fps-overlay"...; draw probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.Sr9ileP5/fps-overlay"...
fps-overlay terminal pid=26471 binderPoolStarts=1
live fps task=2 fps=120 samples=2 avg=108 min=96 max=120
exit=0
$ adb shell 'cat /proc/26471/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --log'
probe backend=full pid=26472 parentPoolStarts=0
probe backend=draw pid=26473 parentPoolStarts=0
WARN terminal: full probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.Sr9ileP5/fps-overlay"...; draw probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.Sr9ileP5/fps-overlay"...
fps-overlay terminal pid=26471 binderPoolStarts=1
stack listener registered epoch=1
live seed task=15421 (children=Some([15421]) dumpsys_resumed=Some(15421) dumpsys_root=Some(15421))
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=1; waiting for first sample
live fps task=15421 fps=38 samples=1 avg=38 min=38 max=38
live fps task=15421 fps=38 samples=2 avg=38 min=38 max=38
live fps task=15421 fps=36 samples=3 avg=37 min=36 max=38
FPS callback unregistered task=15421 generation=1
live focus task=2 (stats reset)
FPS callback registered task=2 generation=2; waiting for first sample
live fps task=2 fps=96 samples=1 avg=96 min=96 max=96
live fps task=2 fps=120 samples=2 avg=108 min=96 max=120
FPS callback unregistered task=2 generation=2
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
$ adb push target/tmpjcybcwcn/variant /data/local/tmp/m5d.Sr9ileP5/fps-overlay
target/tmpjcybcwcn/variant: 1 file pushed, 0 skipped. 147.3 MB/s (1064360 bytes in 0.007s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.Sr9ileP5/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.Sr9ileP5/fps-overlay'
485ce6397272f80860ab9036d4b78c478cd96d473581ccddbb42e41d3499333f  /data/local/tmp/m5d.Sr9ileP5/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.Sr9ileP5/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.Sr9ileP5/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=26620 log=/data/local/tmp/m5d.Sr9ileP5/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --status'
running pid=26620 log=/data/local/tmp/m5d.Sr9ileP5/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: entry: incompatible v4 table
live fps task=15415 fps=112 samples=1 avg=112 min=112 max=112
exit=0
$ adb shell 'cat /proc/26620/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#28496, id=28496, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=26620, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --log'
probe backend=full pid=26621 parentPoolStarts=0
probe backend=draw pid=26622 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: entry: incompatible v4 table
fps-overlay 0.1.0 shimVersion=4 pid=26620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=2 (children=Some([2]) dumpsys_resumed=Some(2) dumpsys_root=Some(1))
live focus task=2 (stats reset)
FPS callback registered task=2 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=2 fps=91 samples=1 avg=91 min=91 max=91
live fps task=2 fps=89 samples=2 avg=90 min=89 max=91
FPS callback unregistered task=2 generation=1
live focus task=15415 (stats reset)
FPS callback registered task=15415 generation=2; waiting for first sample
live fps task=15415 fps=112 samples=1 avg=112 min=112 max=112
live fps task=15415 fps=117 samples=2 avg=114 min=112 max=117
loop done presented=6 skipped=0 wakeups=12
FPS callback unregistered task=15415 generation=2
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
$ adb push target/tmpjcybcwcn/crash /data/local/tmp/m5d.Sr9ileP5/fps-overlay
target/tmpjcybcwcn/crash: 1 file pushed, 0 skipped. 88.8 MB/s (1113512 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.Sr9ileP5/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.Sr9ileP5/fps-overlay'
9ecf6e32c3588f698ad4499dde72a9d3d545500f72af8401da5b91f8ef351f57  /data/local/tmp/m5d.Sr9ileP5/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.Sr9ileP5/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.Sr9ileP5/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=27566 log=/data/local/tmp/m5d.Sr9ileP5/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --status'
running pid=27566 log=/data/local/tmp/m5d.Sr9ileP5/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: signal 5
live fps task=15422 fps=32 samples=4 avg=36 min=32 max=38
exit=0
$ adb shell 'cat /proc/27566/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#28560, id=28560, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=27566, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --log'
probe backend=full pid=27568 parentPoolStarts=0
probe backend=draw pid=27603 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: signal 5
fps-overlay 0.1.0 shimVersion=4 pid=27566 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15422 (children=Some([15422]) dumpsys_resumed=Some(15422) dumpsys_root=Some(15422))
live focus task=15422 (stats reset)
FPS callback registered task=15422 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=15422 fps=38 samples=1 avg=38 min=38 max=38
live fps task=15422 fps=32 samples=4 avg=36 min=32 max=38
live fps task=15422 fps=30 samples=5 avg=35 min=30 max=38
loop done presented=4 skipped=0 wakeups=8
FPS callback unregistered task=15422 generation=1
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
$ adb push target/tmpjcybcwcn/timeout /data/local/tmp/m5d.Sr9ileP5/fps-overlay
target/tmpjcybcwcn/timeout: 1 file pushed, 0 skipped. 89.0 MB/s (1113512 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.Sr9ileP5/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.Sr9ileP5/fps-overlay'
70190df25a1b4dc9f1a98c3012baa4ff2363a3c500000c1b1e146a8a2186636b  /data/local/tmp/m5d.Sr9ileP5/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.Sr9ileP5/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.Sr9ileP5/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --hold-secs 20 --verbose --state /data/local/tmp/m5d.Sr9ileP5/state'
started pid=27886 log=/data/local/tmp/m5d.Sr9ileP5/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --status'
running pid=27886 log=/data/local/tmp/m5d.Sr9ileP5/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --log'
probe backend=full pid=27887 parentPoolStarts=0
exit=0
$ adb shell 'ls -l /proc/27887/fd | grep fps_overlay.lock'
exit=1
$ adb shell 'dumpsys input | grep fps_probe_'
      0: name=fps_probe_27887, id=28566, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[-31,-31][-23,-23], ownerPid=27887, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9dfc350, touchOcclusionMode=BLOCK_UNTRUSTED
    1143: channelName='fps_probe_27887', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell '/data/local/tmp/m5d.Sr9ileP5/fps-overlay --terminal --hold-secs 1'
fps-overlay already running (lock held); exiting
exit=1
$ adb shell 'test ! -e /data/local/tmp/m5d.Sr9ileP5/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --status'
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
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=28030 log=/data/local/tmp/m5d.Sr9ileP5/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --status'
running pid=28030 log=/data/local/tmp/m5d.Sr9ileP5/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: timeout
live fps task=15422 fps=30 samples=4 avg=33 min=30 max=36
exit=0
$ adb shell 'cat /proc/28030/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#28569, id=28569, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=28030, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --log'
probe backend=full pid=28031 parentPoolStarts=0
probe backend=draw pid=28069 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: timeout
fps-overlay 0.1.0 shimVersion=4 pid=28030 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15422 (children=Some([15422]) dumpsys_resumed=Some(15422) dumpsys_root=Some(15422))
live focus task=15422 (stats reset)
FPS callback registered task=15422 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=15422 fps=36 samples=1 avg=36 min=36 max=36
live fps task=15422 fps=33 samples=2 avg=35 min=33 max=36
live fps task=15422 fps=30 samples=4 avg=33 min=30 max=36
live fps task=15422 fps=28 samples=5 avg=32 min=28 max=36
live fps task=15422 fps=43 samples=6 avg=34 min=28 max=43
loop done presented=7 skipped=0 wakeups=12
FPS callback unregistered task=15422 generation=1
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
$ adb push target/tmpjcybcwcn/present /data/local/tmp/m5d.Sr9ileP5/fps-overlay
target/tmpjcybcwcn/present: 1 file pushed, 0 skipped. 108.4 MB/s (1113512 bytes in 0.010s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.Sr9ileP5/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.Sr9ileP5/fps-overlay'
7f4a2ebd6b64110949434d7fd02f45d95c81a5224deb52c20117bcd078080779  /data/local/tmp/m5d.Sr9ileP5/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.Sr9ileP5/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.Sr9ileP5/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=28262 log=/data/local/tmp/m5d.Sr9ileP5/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --status'
running pid=28262 log=/data/local/tmp/m5d.Sr9ileP5/fps_overlay.log
backend=full abi=4
WARN terminal: first present: rc=-12
fps-overlay terminal pid=28262 binderPoolStarts=1
live fps task=15422 fps=27 samples=4 avg=27 min=27 max=27
exit=0
$ adb shell 'cat /proc/28262/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh --log'
probe backend=full pid=28263 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=28262 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
event loop hold=20s input=false
loop done presented=0 skipped=0 wakeups=0
WARN terminal: first present: rc=-12
fps-overlay terminal pid=28262 binderPoolStarts=1
stack listener registered epoch=1
live seed task=15422 (children=Some([15422]) dumpsys_resumed=Some(15422) dumpsys_root=Some(15422))
live focus task=15422 (stats reset)
FPS callback registered task=15422 generation=1; waiting for first sample
live fps task=15422 fps=27 samples=1 avg=27 min=27 max=27
live fps task=15422 fps=27 samples=2 avg=27 min=27 max=27
live fps task=15422 fps=27 samples=3 avg=27 min=27 max=27
live fps task=15422 fps=27 samples=4 avg=27 min=27 max=27
live fps task=15422 fps=27 samples=5 avg=27 min=27 max=27
FPS callback unregistered task=15422 generation=1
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
$ adb shell 'rm -f /data/local/tmp/m5d.Sr9ileP5/fps-overlay /data/local/tmp/m5d.Sr9ileP5/fps_overlay.sh /data/local/tmp/m5d.Sr9ileP5/fps_overlay.log /data/local/tmp/m5d.Sr9ileP5/state /data/local/tmp/m5d.Sr9ileP5/compat'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5d.Sr9ileP5'
exit=0
exit=0
```

</details>

<details>
<summary>Transcript 16 · 281 lines</summary>

```text
$ python3 -B tests/m5f_device.py routing
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell 'getprop ro.product.model'
Infinix X6873
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'mktemp -d /data/local/tmp/m5f.XXXXXXXX'
/data/local/tmp/m5f.uWtHGgOx
exit=0
$ adb shell 'mkdir /data/local/tmp/m5f.uWtHGgOx/under'
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5f.uWtHGgOx/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 3.1 MB/s (2407 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.uWtHGgOx/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.uWtHGgOx/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5f.uWtHGgOx/fps_overlay.sh
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5f.uWtHGgOx/under/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 7.1 MB/s (2407 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.uWtHGgOx/under/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.uWtHGgOx/under/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5f.uWtHGgOx/under/fps_overlay.sh
exit=0
$ adb push target/tmpd9a_h6bk/receiver /data/local/tmp/m5f.uWtHGgOx/under/fps-overlay
target/tmpd9a_h6bk/receiver: 1 file pushed, 0 skipped. 151.5 MB/s (1166104 bytes in 0.007s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.uWtHGgOx/under/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.uWtHGgOx/under/fps-overlay'
15197398038bd7bed3ff7fb0e148114c915534c0f897edc95356a632504a4208  /data/local/tmp/m5f.uWtHGgOx/under/fps-overlay
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5f.uWtHGgOx/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 76.9 MB/s (1166104 bytes in 0.014s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.uWtHGgOx/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.uWtHGgOx/fps-overlay'
44ef646bb4276280e15c080b83926fbeea8857a1329306f4b8ffdc085a15fefc  /data/local/tmp/m5f.uWtHGgOx/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.uWtHGgOx/under/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uWtHGgOx/under/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 300 --y 300 --state /data/local/tmp/m5f.uWtHGgOx/under/state'
started pid=28698 log=/data/local/tmp/m5f.uWtHGgOx/under/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uWtHGgOx/under/fps_overlay.sh --log'
probe backend=full pid=28699 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=28698 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(300,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.uWtHGgOx/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uWtHGgOx/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.uWtHGgOx/state'
started pid=28751 log=/data/local/tmp/m5f.uWtHGgOx/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uWtHGgOx/fps_overlay.sh --log'
probe backend=full pid=28760 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=28751 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'cat /proc/28751/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28595, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=28751, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9e82b50, touchOcclusionMode=BLOCK_UNTRUSTED
    1143: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'dumpsys input | grep fps_underly'
      1: name=fps_underly, id=28593, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[300,300][800,425], ownerPid=28698, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9deb310, touchOcclusionMode=BLOCK_UNTRUSTED
    1105: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input motionevent DOWN 545 360'
exit=0
$ adb shell 'dumpsys input | grep -E "fps_underly|fps_overlay"'
        0 : name='fps_underly', targetFlags=FOREGROUND | SPLIT, forwardingWindowToken=0x0, mDeviceStates=-1:[touchingPointers=[Pointer(id=0, FINGER)], downTimeInTarget=28430209000000, hoveringPointers=[], pilferingPointerIds=<none>]
      0: name=fps_overlay, id=28595, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=28751, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9e82b50, touchOcclusionMode=BLOCK_UNTRUSTED
      1: name=fps_underly, id=28593, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[300,300][800,425], ownerPid=28698, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9deb310, touchOcclusionMode=BLOCK_UNTRUSTED
    1143: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1105: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input motionevent UP 545 360'
exit=0
$ adb shell 'input swipe 545 360 645 360 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.uWtHGgOx/under/state'
400 300
exit=0
$ adb shell 'test ! -e /data/local/tmp/m5f.uWtHGgOx/state'
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28595, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=28751, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9e82b50, touchOcclusionMode=BLOCK_UNTRUSTED
    1143: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input motionevent DOWN 200 360'
exit=0
$ adb shell 'input motionevent MOVE 300 360'
exit=0
$ adb shell 'input motionevent CANCEL 300 360'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.uWtHGgOx/state'
140 300
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28595, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[140,300][640,425], ownerPid=28751, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9e82b50, touchOcclusionMode=BLOCK_UNTRUSTED
    1143: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'kill -KILL 28751'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
exit=1
$ adb shell 'dumpsys input | grep fps_overlay'
exit=1
$ adb shell 'input swipe 500 360 580 360 250'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.uWtHGgOx/under/state'
479 300
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uWtHGgOx/fps_overlay.sh --stop'
not running
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uWtHGgOx/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5f.uWtHGgOx/under/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uWtHGgOx/under/fps_overlay.sh --status'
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
$ adb shell 'rm -f /data/local/tmp/m5f.uWtHGgOx/state'
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_WI_TIER=elf sh /data/local/tmp/m5f.uWtHGgOx/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.uWtHGgOx/state'
started pid=29015 log=/data/local/tmp/m5f.uWtHGgOx/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uWtHGgOx/fps_overlay.sh --log'
probe backend=full pid=29016 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=29015 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Elf layout=Transsion16 pointerBase=None dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28597, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=29015, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9ea56d0, touchOcclusionMode=BLOCK_UNTRUSTED
    1105: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 240 360 340 460 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.uWtHGgOx/state'
140 400
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uWtHGgOx/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uWtHGgOx/fps_overlay.sh --status'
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
$ adb shell 'rm -f /data/local/tmp/m5f.uWtHGgOx/state'
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_WI_TIER=parcel sh /data/local/tmp/m5f.uWtHGgOx/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.uWtHGgOx/state'
started pid=29150 log=/data/local/tmp/m5f.uWtHGgOx/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uWtHGgOx/fps_overlay.sh --log'
probe backend=full pid=29151 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=29150 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Parcel layout=Transsion16 pointerBase=None dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28599, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=29150, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9f10510, touchOcclusionMode=BLOCK_UNTRUSTED
    1105: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 240 360 340 460 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.uWtHGgOx/state'
140 400
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uWtHGgOx/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uWtHGgOx/fps_overlay.sh --status'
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
$ adb shell 'rm -f /data/local/tmp/m5f.uWtHGgOx/lll'
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.uWtHGgOx/under/fps-overlay /data/local/tmp/m5f.uWtHGgOx/under/fps_overlay.sh /data/local/tmp/m5f.uWtHGgOx/under/fps_overlay.log /data/local/tmp/m5f.uWtHGgOx/under/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5f.uWtHGgOx/under'
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.uWtHGgOx/fps-overlay /data/local/tmp/m5f.uWtHGgOx/fps_overlay.sh /data/local/tmp/m5f.uWtHGgOx/fps_overlay.log /data/local/tmp/m5f.uWtHGgOx/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5f.uWtHGgOx'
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
exit=0
```

</details>

<details>
<summary>Transcript 17 · 424 lines</summary>

```text
$ python3 -B tests/m5f_device.py downgrade
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell 'getprop ro.product.model'
Infinix X6873
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'mktemp -d /data/local/tmp/m5f.XXXXXXXX'
/data/local/tmp/m5f.fqq0geR2
exit=0
$ adb shell 'mkdir /data/local/tmp/m5f.fqq0geR2/under'
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 0.7 MB/s (2407 bytes in 0.003s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 14.0 MB/s (2407 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh
exit=0
$ adb push target/tmpfr98gmdp/receiver /data/local/tmp/m5f.fqq0geR2/under/fps-overlay
target/tmpfr98gmdp/receiver: 1 file pushed, 0 skipped. 87.7 MB/s (1166104 bytes in 0.013s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.fqq0geR2/under/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.fqq0geR2/under/fps-overlay'
df892d8df368c113d02f67ccfdcc341032dd978692633af4c59629492a8b6fe1  /data/local/tmp/m5f.fqq0geR2/under/fps-overlay
exit=0
$ adb push target/tmpfr98gmdp/faults /data/local/tmp/m5f.fqq0geR2/fps-overlay
target/tmpfr98gmdp/faults: 1 file pushed, 0 skipped. 97.6 MB/s (1166104 bytes in 0.011s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.fqq0geR2/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.fqq0geR2/fps-overlay'
20c672d18aed169ebac98010e92265b6e6a5e0ac8f9d6c6c8ce6c320ab2f160a  /data/local/tmp/m5f.fqq0geR2/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.fqq0geR2/under/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 300 --y 300 --state /data/local/tmp/m5f.fqq0geR2/under/state'
started pid=29542 log=/data/local/tmp/m5f.fqq0geR2/under/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh --log'
probe backend=full pid=29543 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=29542 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(300,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.fqq0geR2/state'
exit=0
$ adb shell 'M5F_CASE=malformed sh /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.fqq0geR2/state'
started pid=29588 log=/data/local/tmp/m5f.fqq0geR2/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh --log'
probe backend=full pid=29589 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=29588 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=24 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=25s input=true
WARN draw-only: invalid motion packet; old target removed, detach=0
exit=0
$ adb shell 'cat /proc/29588/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#28612, id=28612, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=29588, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#28612 z=2000000}
exit=0
$ adb shell 'dumpsys input | grep fps_underly'
      1: name=fps_underly, id=28609, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[300,300][800,425], ownerPid=29542, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9f23810, touchOcclusionMode=BLOCK_UNTRUSTED
    1105: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 400 360 480 360 250'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.fqq0geR2/under/state'
380 300
exit=0
$ adb shell 'test ! -e /data/local/tmp/m5f.fqq0geR2/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh --status'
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
$ adb shell 'rm -f /data/local/tmp/m5f.fqq0geR2/under/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 300 --y 300 --state /data/local/tmp/m5f.fqq0geR2/under/state'
started pid=29767 log=/data/local/tmp/m5f.fqq0geR2/under/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh --log'
probe backend=full pid=29768 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=29767 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(300,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.fqq0geR2/state'
exit=0
$ adb shell 'M5F_CASE=disconnect sh /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.fqq0geR2/state'
started pid=29807 log=/data/local/tmp/m5f.fqq0geR2/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh --log'
probe backend=full pid=29808 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=29807 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=24 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=25s input=true
WARN draw-only: input channel disconnected; old target removed, detach=0
exit=0
$ adb shell 'cat /proc/29807/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#28617, id=28617, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=29807, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#28617 z=2000000}
exit=0
$ adb shell 'dumpsys input | grep fps_underly'
      1: name=fps_underly, id=28614, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[300,300][800,425], ownerPid=29767, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9e86bd0, touchOcclusionMode=BLOCK_UNTRUSTED
    1105: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 400 360 480 360 250'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.fqq0geR2/under/state'
380 300
exit=0
$ adb shell 'test ! -e /data/local/tmp/m5f.fqq0geR2/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh --status'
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
$ adb shell 'rm -f /data/local/tmp/m5f.fqq0geR2/under/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 300 --y 300 --state /data/local/tmp/m5f.fqq0geR2/under/state'
started pid=30022 log=/data/local/tmp/m5f.fqq0geR2/under/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh --log'
probe backend=full pid=30025 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=30022 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(300,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.fqq0geR2/state'
exit=0
$ adb shell 'M5F_CASE=stall sh /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.fqq0geR2/state'
started pid=30120 log=/data/local/tmp/m5f.fqq0geR2/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh --log'
probe backend=full pid=30122 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=30120 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=24 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=25s input=true
WARN draw-only: input acknowledgement stalled; old target removed, detach=0
exit=0
$ adb shell 'cat /proc/30120/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#28648, id=28648, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=30120, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#28648 z=2000000}
exit=0
$ adb shell 'dumpsys input | grep fps_underly'
      1: name=fps_underly, id=28631, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[300,300][800,425], ownerPid=30022, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9e68a90, touchOcclusionMode=BLOCK_UNTRUSTED
    1105: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 400 360 480 360 250'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.fqq0geR2/under/state'
379 300
exit=0
$ adb shell 'test ! -e /data/local/tmp/m5f.fqq0geR2/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh --status'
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
$ adb shell 'rm -f /data/local/tmp/m5f.fqq0geR2/under/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 300 --y 300 --state /data/local/tmp/m5f.fqq0geR2/under/state'
started pid=30390 log=/data/local/tmp/m5f.fqq0geR2/under/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh --log'
probe backend=full pid=30391 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=30390 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(300,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.fqq0geR2/state'
exit=0
$ adb shell 'M5F_CASE=region sh /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.fqq0geR2/state'
started pid=30447 log=/data/local/tmp/m5f.fqq0geR2/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh --log'
probe backend=full pid=30448 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=30447 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
WARN draw-only: dispatcher did not confirm bounded input rc=0 detach=0; old target removed, detach=0
event loop hold=25s input=false
exit=0
$ adb shell 'cat /proc/30447/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#28654, id=28654, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=30447, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#28654 z=2000000}
exit=0
$ adb shell 'dumpsys input | grep fps_underly'
      1: name=fps_underly, id=28651, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[300,300][800,425], ownerPid=30390, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9e9e950, touchOcclusionMode=BLOCK_UNTRUSTED
    1074: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 400 360 480 360 250'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.fqq0geR2/under/state'
379 300
exit=0
$ adb shell 'test ! -e /data/local/tmp/m5f.fqq0geR2/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh --status'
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
$ adb shell 'M5F_CASE=cleanup /data/local/tmp/m5f.fqq0geR2/fps-overlay --stress-frames 1 --hold-secs 2'
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=30622 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=24 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
loop done presented=1 skipped=0 wakeups=1
graphics test unavailable: input cleanup unconfirmed: invalid motion packet; remove=0 destroy=-110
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
$ adb shell 'rm -f /data/local/tmp/m5f.fqq0geR2/lll'
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.fqq0geR2/under/fps-overlay /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.sh /data/local/tmp/m5f.fqq0geR2/under/fps_overlay.log /data/local/tmp/m5f.fqq0geR2/under/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5f.fqq0geR2/under'
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.fqq0geR2/fps-overlay /data/local/tmp/m5f.fqq0geR2/fps_overlay.sh /data/local/tmp/m5f.fqq0geR2/fps_overlay.log /data/local/tmp/m5f.fqq0geR2/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5f.fqq0geR2'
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
exit=0
```

</details>

<details>
<summary>Transcript 18 · 67 lines</summary>

```text
$ python3 -B tests/m5d_device.py manifests
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5d.XXXXXXXX'
/data/local/tmp/m5d.95ofKvNo
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5d.95ofKvNo/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 4.3 MB/s (2407 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.95ofKvNo/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.95ofKvNo/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5d.95ofKvNo/fps_overlay.sh
exit=0
== readelf -d probes/fps-overlay-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 56K Dec 23 18:38 probes/fps-overlay-compat
$ adb push probes/fps-overlay-compat /data/local/tmp/m5d.95ofKvNo/compat
probes/fps-overlay-compat: 1 file pushed, 0 skipped. 110.8 MB/s (56432 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.95ofKvNo/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.95ofKvNo/compat'
450d97db38d14b555d8fd70973bae92d5426c9cc7b8f25458cad2ebcef532c38  /data/local/tmp/m5d.95ofKvNo/compat
exit=0
PASS device exports libfps_full_v4.so sha256=ae1c15b7a1146ef7f212abee671ec7d519c72a2db76b9ec2c43de724221dd90f matched= 189
== readelf -d probes/fps-overlay-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 43K Dec 23 18:38 probes/fps-overlay-compat
$ adb push probes/fps-overlay-compat /data/local/tmp/m5d.95ofKvNo/compat
probes/fps-overlay-compat: 1 file pushed, 0 skipped. 101.3 MB/s (43536 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.95ofKvNo/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.95ofKvNo/compat'
265149aae9d80fa65dcda189ae7605b5a5319b4e1f022eb5e38efcbff4867e44  /data/local/tmp/m5d.95ofKvNo/compat
exit=0
PASS device exports libfps_draw_v4.so sha256=2c6bfdd4f91d47f2d3e230e666a87056d8fee22fe2177f7a81178a95e4c3409b matched= 70
== readelf -d probes/fps-overlay-compat
  0x0000000000000001 (NEEDED)     Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)     Shared library: [libz.so]
  0x0000000000000001 (NEEDED)     Shared library: [libc.so]
-rwx------. 1 u0_a316 u0_a316 45K Dec 23 18:38 probes/fps-overlay-compat
$ adb push probes/fps-overlay-compat /data/local/tmp/m5d.95ofKvNo/compat
probes/fps-overlay-compat: 1 file pushed, 0 skipped. 61.5 MB/s (45432 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.95ofKvNo/compat'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.95ofKvNo/compat'
681f1fbf23453fac611bfc475ec22fe7a995454d7d5d532e00475ba981f3ec08  /data/local/tmp/m5d.95ofKvNo/compat
exit=0
PASS device exports libfps_qpr2_v4.so sha256=629b71950910bcf2f127a1ca9a774988475141c98a5844c78a77743e1a6e1afd matched= 87
$ adb shell 'rm -f /data/local/tmp/m5d.95ofKvNo/fps-overlay /data/local/tmp/m5d.95ofKvNo/fps_overlay.sh /data/local/tmp/m5d.95ofKvNo/fps_overlay.log /data/local/tmp/m5d.95ofKvNo/state /data/local/tmp/m5d.95ofKvNo/compat'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5d.95ofKvNo'
exit=0
exit=0
```

</details>

### Final build, routing, landscape and downgrade

```text
$ cargo test --offline --quiet

running 65 tests
.................................................................
test result: ok. 65 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.08s

exit=0
```

```text
$ ./scripts/build.sh
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 5.34s
fps-overlay: API 33 checked 115 imports ['LIBBINDER_NDK', 'LIBBINDER_NDK31', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 189 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=ae1c15b7a1146ef7f212abee671ec7d519c72a2db76b9ec2c43de724221dd90f
libfps_draw_v4.so: 70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=2c6bfdd4f91d47f2d3e230e666a87056d8fee22fe2177f7a81178a95e4c3409b
libfps_qpr2_v4.so: 87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=629b71950910bcf2f127a1ca9a774988475141c98a5844c78a77743e1a6e1afd
target/aarch64-linux-android/release/fps-overlay bytes=1166104 sha256=155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0
exit=0
```

<details>
<summary>Transcript 19 · 281 lines</summary>

```text
$ python3 -B tests/m5f_device.py routing
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell 'getprop ro.product.model'
Infinix X6873
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'mktemp -d /data/local/tmp/m5f.XXXXXXXX'
/data/local/tmp/m5f.4IrxWlIx
exit=0
$ adb shell 'mkdir /data/local/tmp/m5f.4IrxWlIx/under'
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5f.4IrxWlIx/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 1.0 MB/s (2407 bytes in 0.002s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.4IrxWlIx/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.4IrxWlIx/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5f.4IrxWlIx/fps_overlay.sh
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5f.4IrxWlIx/under/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 8.9 MB/s (2407 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.4IrxWlIx/under/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.4IrxWlIx/under/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5f.4IrxWlIx/under/fps_overlay.sh
exit=0
$ adb push target/tmp0vpyitp5/receiver /data/local/tmp/m5f.4IrxWlIx/under/fps-overlay
target/tmp0vpyitp5/receiver: 1 file pushed, 0 skipped. 146.0 MB/s (1166104 bytes in 0.008s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.4IrxWlIx/under/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.4IrxWlIx/under/fps-overlay'
af47bc9386daf36173fd5ac39173d84a8be3b7da7bdede9f049a9b5147e40ea7  /data/local/tmp/m5f.4IrxWlIx/under/fps-overlay
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5f.4IrxWlIx/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 116.1 MB/s (1166104 bytes in 0.010s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.4IrxWlIx/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.4IrxWlIx/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5f.4IrxWlIx/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.4IrxWlIx/under/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.4IrxWlIx/under/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 300 --y 300 --state /data/local/tmp/m5f.4IrxWlIx/under/state'
started pid=32467 log=/data/local/tmp/m5f.4IrxWlIx/under/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.4IrxWlIx/under/fps_overlay.sh --log'
probe backend=full pid=32468 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=32467 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(300,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.4IrxWlIx/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.4IrxWlIx/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.4IrxWlIx/state'
started pid=32506 log=/data/local/tmp/m5f.4IrxWlIx/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.4IrxWlIx/fps_overlay.sh --log'
probe backend=full pid=32507 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=32506 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'cat /proc/32506/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28753, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=32506, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9e97410, touchOcclusionMode=BLOCK_UNTRUSTED
    668: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'dumpsys input | grep fps_underly'
      1: name=fps_underly, id=28751, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[300,300][800,425], ownerPid=32467, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9eba5d0, touchOcclusionMode=BLOCK_UNTRUSTED
    1071: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input motionevent DOWN 545 360'
exit=0
$ adb shell 'dumpsys input | grep -E "fps_underly|fps_overlay"'
        0 : name='fps_underly', targetFlags=FOREGROUND | SPLIT, forwardingWindowToken=0x0, mDeviceStates=-1:[touchingPointers=[Pointer(id=0, FINGER)], downTimeInTarget=28686115000000, hoveringPointers=[], pilferingPointerIds=<none>]
      0: name=fps_overlay, id=28753, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=32506, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9e97410, touchOcclusionMode=BLOCK_UNTRUSTED
      1: name=fps_underly, id=28751, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[300,300][800,425], ownerPid=32467, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9eba5d0, touchOcclusionMode=BLOCK_UNTRUSTED
    1071: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
    668: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input motionevent UP 545 360'
exit=0
$ adb shell 'input swipe 545 360 645 360 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.4IrxWlIx/under/state'
400 300
exit=0
$ adb shell 'test ! -e /data/local/tmp/m5f.4IrxWlIx/state'
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28753, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=32506, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9e97410, touchOcclusionMode=BLOCK_UNTRUSTED
    668: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input motionevent DOWN 200 360'
exit=0
$ adb shell 'input motionevent MOVE 300 360'
exit=0
$ adb shell 'input motionevent CANCEL 300 360'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.4IrxWlIx/state'
140 300
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28753, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[140,300][640,425], ownerPid=32506, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9e97410, touchOcclusionMode=BLOCK_UNTRUSTED
    668: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'kill -KILL 32506'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
exit=1
$ adb shell 'dumpsys input | grep fps_overlay'
exit=1
$ adb shell 'input swipe 500 360 580 360 250'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.4IrxWlIx/under/state'
480 300
exit=0
$ adb shell 'sh /data/local/tmp/m5f.4IrxWlIx/fps_overlay.sh --stop'
not running
exit=0
$ adb shell 'sh /data/local/tmp/m5f.4IrxWlIx/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5f.4IrxWlIx/under/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.4IrxWlIx/under/fps_overlay.sh --status'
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
$ adb shell 'rm -f /data/local/tmp/m5f.4IrxWlIx/state'
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_WI_TIER=elf sh /data/local/tmp/m5f.4IrxWlIx/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.4IrxWlIx/state'
started pid=315 log=/data/local/tmp/m5f.4IrxWlIx/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.4IrxWlIx/fps_overlay.sh --log'
probe backend=full pid=324 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=315 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Elf layout=Transsion16 pointerBase=None dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28755, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=315, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9f65dd0, touchOcclusionMode=BLOCK_UNTRUSTED
    668: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 240 360 340 460 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.4IrxWlIx/state'
140 400
exit=0
$ adb shell 'sh /data/local/tmp/m5f.4IrxWlIx/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.4IrxWlIx/fps_overlay.sh --status'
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
$ adb shell 'rm -f /data/local/tmp/m5f.4IrxWlIx/state'
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_WI_TIER=parcel sh /data/local/tmp/m5f.4IrxWlIx/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.4IrxWlIx/state'
started pid=536 log=/data/local/tmp/m5f.4IrxWlIx/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.4IrxWlIx/fps_overlay.sh --log'
probe backend=full pid=539 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=536 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Parcel layout=Transsion16 pointerBase=None dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28757, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=536, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9efb990, touchOcclusionMode=BLOCK_UNTRUSTED
    668: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 240 360 340 460 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.4IrxWlIx/state'
140 400
exit=0
$ adb shell 'sh /data/local/tmp/m5f.4IrxWlIx/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.4IrxWlIx/fps_overlay.sh --status'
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
$ adb shell 'rm -f /data/local/tmp/m5f.4IrxWlIx/lll'
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.4IrxWlIx/under/fps-overlay /data/local/tmp/m5f.4IrxWlIx/under/fps_overlay.sh /data/local/tmp/m5f.4IrxWlIx/under/fps_overlay.log /data/local/tmp/m5f.4IrxWlIx/under/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5f.4IrxWlIx/under'
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.4IrxWlIx/fps-overlay /data/local/tmp/m5f.4IrxWlIx/fps_overlay.sh /data/local/tmp/m5f.4IrxWlIx/fps_overlay.log /data/local/tmp/m5f.4IrxWlIx/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5f.4IrxWlIx'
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
exit=0
```

</details>

<details>
<summary>Transcript 20 · 371 lines</summary>

```text
$ python3 -B tests/m5d_device.py visual
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5d.XXXXXXXX'
/data/local/tmp/m5d.w8j8hLVY
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 3.8 MB/s (2407 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh
exit=0
$ adb shell 'getprop ro.product.model'
Infinix X6873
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
$ adb push target/m5c-v4 /data/local/tmp/m5d.w8j8hLVY/fps-overlay
target/m5c-v4: 1 file pushed, 0 skipped. 87.9 MB/s (985832 bytes in 0.011s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.w8j8hLVY/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.w8j8hLVY/fps-overlay'
fdac3fcc8472b73ca11f628fd0cd9fe7d5768d944603781e97e4ad89b4a34e97  /data/local/tmp/m5d.w8j8hLVY/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose'
started pid=2375 log=/data/local/tmp/m5d.w8j8hLVY/fps_overlay.log
exit=0
adb exec-out screencap -p exit=0 (1224, 2720) cache/m5d-v4.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --status'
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
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5d.w8j8hLVY/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 119.1 MB/s (1166104 bytes in 0.009s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.w8j8hLVY/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.w8j8hLVY/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5d.w8j8hLVY/fps-overlay
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_WI_TIER=invalid /data/local/tmp/m5d.w8j8hLVY/fps-overlay --terminal --hold-secs 2'
fps-overlay terminal pid=2771 binderPoolStarts=1
stack listener registered epoch=1
live seed task=15422 (children=Some([15422]) dumpsys_resumed=Some(15422) dumpsys_root=Some(15422))
live focus task=15422 (stats reset)
FPS callback registered task=15422 generation=1; waiting for first sample
live fps task=15422 fps=16 samples=1 avg=16 min=16 max=16
live fps task=15422 fps=10 samples=2 avg=13 min=10 max=16
FPS callback unregistered task=15422 generation=1
stack listener unregistered
terminal exiting cleanly
exit=0
$ adb shell '/data/local/tmp/m5d.w8j8hLVY/fps-overlay --stats --verbose --hold-secs 3'
probe backend=full pid=2873 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=2851 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15422 (children=Some([15422]) dumpsys_resumed=Some(15422) dumpsys_root=Some(15422))
live focus task=15422 (stats reset)
FPS callback registered task=15422 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=3s input=true
live fps task=15422 fps=17 samples=1 avg=17 min=17 max=17
live fps task=15422 fps=7 samples=3 avg=14 min=7 max=17
live fps task=15422 fps=10 samples=4 avg=13 min=7 max=17
live fps task=15422 fps=62 samples=5 avg=23 min=7 max=62
live fps task=15422 fps=57 samples=6 avg=29 min=7 max=62
loop done presented=6 skipped=0 wakeups=10
FPS callback unregistered task=15422 generation=1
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
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --state /data/local/tmp/m5d.w8j8hLVY/state'
started pid=3130 log=/data/local/tmp/m5d.w8j8hLVY/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --status'
running pid=3130 log=/data/local/tmp/m5d.w8j8hLVY/fps_overlay.log
backend=full abi=4
exit=0
$ adb shell 'cat /proc/3130/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
adb exec-out screencap -p exit=0 (1224, 2720) cache/m5d-full.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28795, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=3130, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9e4dc90, touchOcclusionMode=BLOCK_UNTRUSTED
    668: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 200 360 400 560 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5d.w8j8hLVY/state'
240 500
exit=0
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --log'
probe backend=full pid=3131 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=3130 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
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
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --state /data/local/tmp/m5d.w8j8hLVY/state'
started pid=3614 log=/data/local/tmp/m5d.w8j8hLVY/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --log'
probe backend=full pid=3618 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=3614 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(240,500)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=20s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --status'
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
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --x 40 --y 2500 --state /data/local/tmp/m5d.w8j8hLVY/state'
started pid=3785 log=/data/local/tmp/m5d.w8j8hLVY/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --status'
running pid=3785 log=/data/local/tmp/m5d.w8j8hLVY/fps_overlay.log
backend=full abi=4
exit=0
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28799, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[1224,0][1224,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[0,40][125,540], ownerPid=3785, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9ef2f10, touchOcclusionMode=BLOCK_UNTRUSTED
    668: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
adb exec-out screencap -p exit=0 (2720, 1224) cache/m5d-full-landscape.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --log'
probe backend=full pid=3787 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=3785 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (240,500)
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
$ adb shell 'cat /data/local/tmp/m5d.w8j8hLVY/state'
40 1099
exit=0
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --x 2000 --y 300 --state /data/local/tmp/m5d.w8j8hLVY/state'
started pid=4010 log=/data/local/tmp/m5d.w8j8hLVY/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --log'
probe backend=full pid=4011 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=4010 uid=2000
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
      0: name=fps_overlay, id=28821, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[1224,0][1224,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[799,2000][924,2500], ownerPid=4010, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9f8a410, touchOcclusionMode=BLOCK_UNTRUSTED
    668: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 2160 360 2260 460 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5d.w8j8hLVY/state'
2101 401
exit=0
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --status'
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
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --hold-secs 20 --stats --text 59 --stress-frames 1 --verbose --x 40 --y 2500 --state /data/local/tmp/m5d.w8j8hLVY/state'
started pid=4264 log=/data/local/tmp/m5d.w8j8hLVY/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --status'
running pid=4264 log=/data/local/tmp/m5d.w8j8hLVY/fps_overlay.log
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
exit=0
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#28842, id=28842, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[1224,0][1224,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=4264, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
adb exec-out screencap -p exit=0 (2720, 1224) cache/m5d-draw-landscape.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh --log'
probe backend=draw pid=4265 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=4264 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (2101,401)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2500)
stress presented=1 skipped=0 finalColor=initial
event loop hold=20s input=false
display changed=2720x1224 orientation=1 pos=(40,1099)
loop done presented=1 skipped=0 wakeups=0
state saved on exit (40,1099)
exiting cleanly pos=(40,1099)
exit=0
$ adb shell 'cat /data/local/tmp/m5d.w8j8hLVY/state'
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
$ adb shell 'rm -f /data/local/tmp/m5d.w8j8hLVY/fps-overlay /data/local/tmp/m5d.w8j8hLVY/fps_overlay.sh /data/local/tmp/m5d.w8j8hLVY/fps_overlay.log /data/local/tmp/m5d.w8j8hLVY/state /data/local/tmp/m5d.w8j8hLVY/compat'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5d.w8j8hLVY'
exit=0
exit=0
```

</details>

<details>
<summary>Transcript 21 · 424 lines</summary>

```text
$ python3 -B tests/m5f_device.py downgrade
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell 'getprop ro.product.model'
Infinix X6873
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'mktemp -d /data/local/tmp/m5f.XXXXXXXX'
/data/local/tmp/m5f.uLNnXQwn
exit=0
$ adb shell 'mkdir /data/local/tmp/m5f.uLNnXQwn/under'
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 0.8 MB/s (2407 bytes in 0.003s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 4.1 MB/s (2407 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh
exit=0
$ adb push target/tmpuhm71tnz/receiver /data/local/tmp/m5f.uLNnXQwn/under/fps-overlay
target/tmpuhm71tnz/receiver: 1 file pushed, 0 skipped. 95.6 MB/s (1166104 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.uLNnXQwn/under/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.uLNnXQwn/under/fps-overlay'
bca1ef65514e8d7f7a0f876071997a83beedbc30ff5873071074a7b97b32e092  /data/local/tmp/m5f.uLNnXQwn/under/fps-overlay
exit=0
$ adb push target/tmpuhm71tnz/faults /data/local/tmp/m5f.uLNnXQwn/fps-overlay
target/tmpuhm71tnz/faults: 1 file pushed, 0 skipped. 99.8 MB/s (1166104 bytes in 0.011s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.uLNnXQwn/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.uLNnXQwn/fps-overlay'
1d1c3a2f3037628c9add7c755757b9ad3e9cea50bb4c75d0dabdf416b6377e03  /data/local/tmp/m5f.uLNnXQwn/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.uLNnXQwn/under/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 300 --y 300 --state /data/local/tmp/m5f.uLNnXQwn/under/state'
started pid=4839 log=/data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh --log'
probe backend=full pid=4841 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=4839 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(300,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.uLNnXQwn/state'
exit=0
$ adb shell 'M5F_CASE=malformed sh /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.uLNnXQwn/state'
started pid=4894 log=/data/local/tmp/m5f.uLNnXQwn/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh --log'
probe backend=full pid=4895 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=4894 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=24 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=25s input=true
WARN draw-only: invalid motion packet; old target removed, detach=0
exit=0
$ adb shell 'cat /proc/4894/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#28880, id=28880, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=4894, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#28880 z=2000000}
exit=0
$ adb shell 'dumpsys input | grep fps_underly'
      1: name=fps_underly, id=28877, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[300,300][800,425], ownerPid=4839, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9f4eb50, touchOcclusionMode=BLOCK_UNTRUSTED
    945: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 400 360 480 360 250'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.uLNnXQwn/under/state'
379 300
exit=0
$ adb shell 'test ! -e /data/local/tmp/m5f.uLNnXQwn/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh --status'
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
$ adb shell 'rm -f /data/local/tmp/m5f.uLNnXQwn/under/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 300 --y 300 --state /data/local/tmp/m5f.uLNnXQwn/under/state'
started pid=5105 log=/data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh --log'
probe backend=full pid=5106 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=5105 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(300,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.uLNnXQwn/state'
exit=0
$ adb shell 'M5F_CASE=disconnect sh /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.uLNnXQwn/state'
started pid=5164 log=/data/local/tmp/m5f.uLNnXQwn/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh --log'
probe backend=full pid=5165 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=5164 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=24 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=25s input=true
WARN draw-only: input channel disconnected; old target removed, detach=0
exit=0
$ adb shell 'cat /proc/5164/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#28885, id=28885, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=5164, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#28885 z=2000000}
exit=0
$ adb shell 'dumpsys input | grep fps_underly'
      1: name=fps_underly, id=28882, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[300,300][800,425], ownerPid=5105, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9f0f710, touchOcclusionMode=BLOCK_UNTRUSTED
    945: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 400 360 480 360 250'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.uLNnXQwn/under/state'
379 300
exit=0
$ adb shell 'test ! -e /data/local/tmp/m5f.uLNnXQwn/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh --status'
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
$ adb shell 'rm -f /data/local/tmp/m5f.uLNnXQwn/under/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 300 --y 300 --state /data/local/tmp/m5f.uLNnXQwn/under/state'
started pid=5377 log=/data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh --log'
probe backend=full pid=5378 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=5377 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(300,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.uLNnXQwn/state'
exit=0
$ adb shell 'M5F_CASE=stall sh /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.uLNnXQwn/state'
started pid=5421 log=/data/local/tmp/m5f.uLNnXQwn/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh --log'
probe backend=full pid=5422 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=5421 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=24 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=25s input=true
WARN draw-only: input acknowledgement stalled; old target removed, detach=0
exit=0
$ adb shell 'cat /proc/5421/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#28890, id=28890, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=5421, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#28890 z=2000000}
exit=0
$ adb shell 'dumpsys input | grep fps_underly'
      1: name=fps_underly, id=28887, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[300,300][800,425], ownerPid=5377, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9f5f6d0, touchOcclusionMode=BLOCK_UNTRUSTED
    945: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 400 360 480 360 250'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.uLNnXQwn/under/state'
380 300
exit=0
$ adb shell 'test ! -e /data/local/tmp/m5f.uLNnXQwn/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh --status'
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
$ adb shell 'rm -f /data/local/tmp/m5f.uLNnXQwn/under/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 300 --y 300 --state /data/local/tmp/m5f.uLNnXQwn/under/state'
started pid=5590 log=/data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh --log'
probe backend=full pid=5591 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=5590 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(300,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.uLNnXQwn/state'
exit=0
$ adb shell 'M5F_CASE=region sh /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m5f.uLNnXQwn/state'
started pid=5636 log=/data/local/tmp/m5f.uLNnXQwn/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh --log'
probe backend=full pid=5637 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=5636 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
WARN draw-only: dispatcher did not confirm bounded input rc=0 detach=0; old target removed
event loop hold=25s input=false
exit=0
$ adb shell 'cat /proc/5636/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#28895, id=28895, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=5636, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#28895 z=2000000}
exit=0
$ adb shell 'dumpsys input | grep fps_underly'
      1: name=fps_underly, id=28892, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[300,300][800,425], ownerPid=5590, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9e48f90, touchOcclusionMode=BLOCK_UNTRUSTED
    945: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 400 360 480 360 250'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.uLNnXQwn/under/state'
379 300
exit=0
$ adb shell 'test ! -e /data/local/tmp/m5f.uLNnXQwn/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh --status'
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
$ adb shell 'M5F_CASE=cleanup /data/local/tmp/m5f.uLNnXQwn/fps-overlay --stress-frames 1 --hold-secs 2'
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=5798 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=24 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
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
$ adb shell 'rm -f /data/local/tmp/m5f.uLNnXQwn/lll'
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.uLNnXQwn/under/fps-overlay /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.sh /data/local/tmp/m5f.uLNnXQwn/under/fps_overlay.log /data/local/tmp/m5f.uLNnXQwn/under/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5f.uLNnXQwn/under'
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.uLNnXQwn/fps-overlay /data/local/tmp/m5f.uLNnXQwn/fps_overlay.sh /data/local/tmp/m5f.uLNnXQwn/fps_overlay.log /data/local/tmp/m5f.uLNnXQwn/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5f.uLNnXQwn'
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
exit=0
```

</details>

### Stress sampling failures, cleanup check and revised run

<details>
<summary>Transcript 22 · 105 lines</summary>

```text
$ python3 -B tests/m5e_device.py full
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'mktemp -d /data/local/tmp/m5e.XXXXXXXX'
/data/local/tmp/m5e.SauhNpru
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5e.SauhNpru/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 69.4 MB/s (1166104 bytes in 0.016s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5e.SauhNpru/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5e.SauhNpru/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5e.SauhNpru/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5e.SauhNpru/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell 'timeout 90 /data/local/tmp/m5e.SauhNpru/fps-overlay --stats --stress-frames 60 --stress-runs 20 --hold-secs 1 --verbose'
probe backend=full pid=6261 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=6260 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
$ adb shell 'ls /proc/6260/fd | wc -l'
27
exit=0
$ adb shell 'dumpsys meminfo -s 6260 | grep "TOTAL PSS:"'
exit=1
exit=-15
$ adb shell 'rm -f /data/local/tmp/m5e.SauhNpru/fps-overlay /data/local/tmp/m5e.SauhNpru/gate /data/local/tmp/m5e.SauhNpru/qpr2.so'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5e.SauhNpru'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
RequestedLayerState{fps_overlay#28925 z=2000000}
exit=0
Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5e_device.py", line 100, in main
    stress(program, mode)
    ~~~~~~^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5e_device.py", line 57, in stress
    mem = shell(f'dumpsys meminfo -s {pid} | grep "TOTAL PSS:"')
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5c_device.py", line 27, in shell
    return adb('shell', command, **kw)
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5c_device.py", line 22, in adb
    assert result.returncode == expect, result.stdout
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5e_device.py", line 108, in <module>
    main()
    ~~~~^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5e_device.py", line 104, in main
    cleanup()
    ~~~~~~~^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5d_device.py", line 59, in cleanup
    assert not shell(command + ' | grep -E "fps_overlay|fps_probe_"', expect=1)
               ~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5c_device.py", line 27, in shell
    return adb('shell', command, **kw)
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5c_device.py", line 22, in adb
    assert result.returncode == expect, result.stdout
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: RequestedLayerState{fps_overlay#28925 z=2000000}

exit=1
```

</details>

```text
$ PYTHONPATH=tests python3 -B -c 'from m5d_device import cleanup; cleanup()'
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

<details>
<summary>Transcript 23 · 104 lines</summary>

```text
$ python3 -B tests/m5e_device.py full
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'mktemp -d /data/local/tmp/m5e.XXXXXXXX'
/data/local/tmp/m5e.yHhJYydB
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5e.yHhJYydB/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 101.2 MB/s (1166104 bytes in 0.011s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5e.yHhJYydB/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5e.yHhJYydB/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5e.yHhJYydB/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5e.yHhJYydB/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell 'timeout 90 /data/local/tmp/m5e.yHhJYydB/fps-overlay --stats --stress-frames 60 --stress-runs 20 --hold-secs 1 --verbose'
probe backend=full pid=6807 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=6806 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=1s input=true
$ adb shell 'ls /proc/6806/fd | wc -l'
27
exit=0
$ adb shell 'dumpsys meminfo -s 6806 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    19612            TOTAL RSS:    28904      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/6806/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'readlink /proc/6806/exe'
/data/local/tmp/m5e.yHhJYydB/fps-overlay
exit=0
$ adb shell 'kill -TERM 6806'
exit=0
exit=1
$ adb shell 'rm -f /data/local/tmp/m5e.yHhJYydB/fps-overlay /data/local/tmp/m5e.yHhJYydB/gate /data/local/tmp/m5e.yHhJYydB/qpr2.so'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5e.yHhJYydB'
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
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5e_device.py", line 121, in <module>
    main()
    ~~~~^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5e_device.py", line 113, in main
    stress(program, mode)
    ~~~~~~^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5e_device.py", line 70, in stress
    check_blue(mode + str(runs), bounds)
    ~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5e_device.py", line 21, in check_blue
    assert count > crop.width * crop.height * .98 and color[2] >= 245 and max(color[:2]) < 10, color
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: (0, 0, 0)
exit=1
```

</details>

```text
$ adb shell 'dumpsys power | grep -E "mWakefulness=|Display Power: state="'
  mWakefulness=Awake
exit=0
```

<details>
<summary>Transcript 24 · 359 lines</summary>

```text
$ python3 -B tests/m5e_device.py full
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
exit=0
$ adb shell getenforce
Enforcing
exit=0
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'mktemp -d /data/local/tmp/m5e.XXXXXXXX'
/data/local/tmp/m5e.Pd54YCkV
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5e.Pd54YCkV/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 129.1 MB/s (1166104 bytes in 0.009s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5e.Pd54YCkV/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5e.Pd54YCkV/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5e.Pd54YCkV/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5e.Pd54YCkV/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell 'timeout 90 /data/local/tmp/m5e.Pd54YCkV/fps-overlay --stats --stress-frames 60 --stress-runs 20 --hold-secs 2 --verbose'
probe backend=full pid=7218 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
adb exec-out screencap -p exit=0 (1224, 2720) cache/m5e-full1.png (0, 0, 255) 57564
$ adb shell 'ls /proc/7217/fd | wc -l'
27
exit=0
$ adb shell 'dumpsys meminfo -s 7217 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    19506            TOTAL RSS:    28752      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/7217/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=1/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=2/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=3/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=59 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=59 wakeups=1
exiting cleanly pos=(40,300)
stress run=4/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
$ adb shell 'ls /proc/7217/fd | wc -l'
27
exit=0
$ adb shell 'dumpsys meminfo -s 7217 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    19543            TOTAL RSS:    28764      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/7217/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=5/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=59 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=59 wakeups=1
exiting cleanly pos=(40,300)
stress run=6/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=7/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=59 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=59 wakeups=1
exiting cleanly pos=(40,300)
stress run=8/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=9/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=59 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
$ adb shell 'ls /proc/7217/fd | wc -l'
27
exit=0
$ adb shell 'dumpsys meminfo -s 7217 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    19543            TOTAL RSS:    28764      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/7217/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=59 wakeups=1
exiting cleanly pos=(40,300)
stress run=10/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=11/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=12/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=13/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=14/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
$ adb shell 'ls /proc/7217/fd | wc -l'
27
exit=0
$ adb shell 'dumpsys meminfo -s 7217 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    19544            TOTAL RSS:    28764      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/7217/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=15/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=16/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=17/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=18/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=19/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=7217 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
adb exec-out screencap -p exit=0 (1224, 2720) cache/m5e-full20.png (0, 0, 255) 57564
$ adb shell 'ls /proc/7217/fd | wc -l'
27
exit=0
$ adb shell 'dumpsys meminfo -s 7217 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    19542            TOTAL RSS:    28764      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/7217/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=20/20 detached=true drained=true
exit=0
PASS full pid=7217 20x60 drained, retries=1157, (FD, PSS KiB)=[(27, 19506), (27, 19543), (27, 19543), (27, 19544), (27, 19542)]
$ adb shell 'rm -f /data/local/tmp/m5e.Pd54YCkV/fps-overlay /data/local/tmp/m5e.Pd54YCkV/gate /data/local/tmp/m5e.Pd54YCkV/qpr2.so'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5e.Pd54YCkV'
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

## M5g release (2026-12-23)

**PASS for this Infinix X6873 build only.** Android 16, SDK 36.0, ARM64,
4 KiB pages, 1224×2720, density override 356. Firmware:
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys.
Device runs used adb shell UID 2000 with SELinux enforcing and no su.
The 1,166,104-byte package selected full ABI v4, live task FPS and verified
Transsion16 profile touch. The release and saved rollback (target/m5f-v4)
both have SHA-256 155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0.

### Results and release decision

Keep selection uncached. All 20 timed launches succeeded with the first
candidate. A preference could eliminate no attempts, and each launch must
still validate the backend. OPPO CPH2819 v4, 36.1 hardware, 16 KiB runtime
loading and other firmware remain unqualified.

| Measurement | [M5a baseline](#m5a-infinix-baseline-2026-12-23) | M5g package |
|---|---|---|
| Observed event loop, ms | 320 (one observation) | 430–550; median 500, p90 530, p95 550 |
| First observed live FPS, ms | Not recorded | 460–570; median 520, p90 and p95 560 |
| Live duration | 600.77 s | 602.86 s |
| Process CPU, % of one core | 669 ticks, 1.114% | 445 ticks, 0.738% |
| PSS, KiB (first → last) | 20,149 → 1,940 | 19,606 → 1,946 |
| SwapPss, KiB | Not recorded | 0 → 15,440 |
| FDs / threads | 25 → 27 / 4 | 26 → 27 / 4 |
| FPS registrations / removals | Not counted | 15 / 15 |

Times measure fresh processes with the OS cache warm. Device uptime has 10 ms
resolution; the script polls logs with 20 ms sleeps and checks live FPS after
readiness. These are observation times, not screen latency. The initial run
failed the two-presentation check on launch 19: the task changed after the
first sample, and SIGTERM arrived with only one presentation. The revised
harness waits one second **after** collecting both timestamps before stopping.
All 20 repeats presented at least twice and exited cleanly on SIGTERM.

The soak presented 879 frames with zero skips, a responsive channel at all 11
samples and no persistent increase in FDs or threads. PSS fell as SwapPss rose;
do not interpret the PSS drop as freed memory. CPU uses process user + system
ticks at 100 Hz and excludes helper processes. Workloads and logging differed;
there is no controlled speed or battery comparison. The measurement script
prints the last FPS value at the end of its log reduction, after teardown lines.
The original 600000 ms screen timeout and rotation lock 0 were verified at exit.

The 65 graphics and 23 terminal tests passed, including recovery from a stale
task, delayed callbacks and permission denial. Termux UID 10316 received no
FPS and reported a disconnected Binder service (exit 0 after the bounded run);
this does not identify a specific denied permission. The release audit checked
115 launcher imports and 189/70/87 backend imports. Sampled process maps showed
no ART or android_runtime. The identical package also passed the M5f
[routing, state restore, clamping and rotation tests](#final-build-routing-landscape-and-downgrade)
and [20 × 60 stress run](#stress-sampling-failures-cleanup-check-and-revised-run).

Five Settings round trips restored the original task with eleven balanced
callback generations. Each first sample reset FPS, AVG, MIN and MAX to the same
value. SIGKILL left no layer or input entry; the next launch succeeded. Masked
crops under cache/ show the circle (m5g-circle.png), repositioned amber decimal
without a caption (m5g-no-label.png) and all four labeled cells (m5g-stats.png).
A missing state directory emitted a warning and allowed clean shutdown.

Test packages used the release launcher with deliberately altered backends.
A missing input import, absent InputFlinger lookup, mismatched table, probe
crash and timeout each produced non-touchable draw-only output. Missing graphics
imports and a failed first presentation produced live terminal output. No
system service was stopped. In a separate simulated update, the same test
package with a private provider changed from full to draw-only and back to
full as provider build IDs changed A → B → A. SDK and fingerprint stayed
fixed. No firmware update or system library replacement was involved.

### Raw M5g evidence

Commands below ran from the project root on December 23, 2026 (Manila).
Local logs use cache/m5g-*.log. Exit 1 on a negative grep, pgrep or pidof
means no matching entry. The preliminary focus pipeline closed early (broken
pipe); the task-switch test used the full dumpsys stream instead. The first
failure suite printed all seven passes and
removed its staging directory, but its runner exit code was lost. The repeat
preserves the exit code as well as the individual adb results.

### Preflight, rollback and build

```text
$ PYTHONPATH=tests python3 -B -c 'from m5d_device import cleanup, shell
for cmd in ("id", "getenforce", "getprop ro.build.fingerprint", "getprop ro.build.version.sdk_full", "getconf PAGE_SIZE", "getconf CLK_TCK", "wm size", "wm density", "cmd window user-rotation", "dumpsys power | grep mWakefulness=", "settings get system screen_off_timeout"):
    shell(cmd)
cleanup()'
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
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
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'getconf CLK_TCK'
100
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
$ adb shell 'dumpsys power | grep mWakefulness='
  mWakefulness=Awake
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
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

```text
$ sha256sum target/aarch64-linux-android/release/fps-overlay
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  target/aarch64-linux-android/release/fps-overlay
exit=0
```

```text
$ cp -n target/aarch64-linux-android/release/fps-overlay target/m5f-v4
exit=0
```

```text
$ sha256sum target/m5f-v4
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  target/m5f-v4
exit=0
```

<details>
<summary>Transcript 25 · 76 lines</summary>

```text
$ cargo test --offline --locked
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.07s
     Running unittests src/main.rs (target/debug/deps/fps_overlay-7e844f2cfe54fa3b)

running 65 tests
test backend::tests::qualification_is_exact_and_experiments_stop_at_sdk_boundary ... ok
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::malformed_success_status_requires_cleanup_not_activation ... ok
test binder::tests::method_groups_are_independent_and_fail_closed ... ok
test dumpsys::tests::primary_marker_wins_over_fallback_line ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::parse_child_tasks_structured ... ok
test dumpsys::tests::parses_top_display_focused_root_task ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test dispatcher::tests::require_one_matching_window_and_responsive_channel ... ok
test dumpsys::tests::fallback_top_resumed_activity ... ok
test dumpsys::tests::resumed_child_differs_from_root ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test fps::fmt_tests::integer_rounding ... ok
test fps::fmt_tests::half_up_ties ... ok
test input::tests::ack_queue_retains_packets_until_whole_send_succeeds ... ok
test input::tests::aosp_pointer_base_168 ... ok
test input::tests::ack_queue_survives_real_seqpacket_backpressure ... ok
test input::tests::golden_landscape ... ok
test input::tests::backpressure_cannot_extend_deadline_or_grow_queue ... ok
test input::tests::golden_reverse_landscape ... ok
test input::tests::golden_portrait ... ok
test input::tests::multi_pointer_selection ... ok
test input::tests::rejects_duplicate_ids_and_unsupported_fixed_body ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test input::tests::rejects_truncated_and_nonmotion ... ok
test input::tests::validate_every_pointer_and_action_on_both_layouts ... ok
test input::tests::rejects_nonfinite_coords ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test input::tests::rejects_incomplete_records_and_invalid_pointer_counts ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test model::tests::multi_pointer_active_only ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test model::tests::rotation_recovers_overlay_without_a_touch ... ok
test model::tests::slop_boundary ... ok
test model::tests::slop_diagonal_exact ... ok
test model::tests::nonfinite_state_rejected_and_clamped ... ok
test model::tests::clamp_edges ... ok
test dumpsys::tests::rejects_missing_or_malformed ... ok
test render::tests::circle_corners_transparent_center_opaque ... ok
test tests::cli_edge_cases_exit2 ... ok
test input::tests::ack_layout ... ok
test render::tests::premultiplied_alpha_scales_rgb ... ok
test model::tests::tap_without_drag ... ok
test tests::cli_verbose_flag ... ok
test terminal_cli ... ok
test tests::fps_color_rgba_byte_order ... ok
test tests::poll_timeout_exact_not_capped ... ok
test tests::cli_rejects_nonfinite_and_huge_hold ... ok
test tests::synthetic_timer_ignores_expired_binder_timers ... ok
test tests::pollhup_on_socketpair_peer_close ... ok
test tests::wake_eventfd_is_valid ... ok
test tests::window_info_profile_table ... ok
test tests::cli_spec_flags ... ok
test touch::tests::down_after_rotation_validates_against_new_bounds_and_pins_layout ... ok
test tests::wm_density_prefers_override ... ok
test render::tests::pill_corners_transparent_center_opaque ... ok
test tests::passive_cli_needs_no_loaded_shim ... ok
test tests::cli_help_is_flag_token_not_value ... ok
test touch::tests::seqpacket_drag_cancel_and_malformed_input ... ok
test model::tests::state_roundtrip_atomic ... ok

test result: ok. 65 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.04s

exit=0
```

</details>

```text
$ cargo test --offline --locked --no-default-features --target-dir target/terminal
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
    Blocking waiting for file lock on package cache
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.24s
     Running unittests src/main.rs (target/terminal/debug/deps/fps_overlay-aded842a6adcb87e)

running 23 tests
test binder::tests::exception_outcome_mapping ... ok
test binder::tests::focused_child_selection ... ok
test binder::tests::fps_callback_owns_immutable_userdata_until_last_reference ... ok
test binder::tests::malformed_success_status_requires_cleanup_not_activation ... ok
test binder::tests::method_groups_are_independent_and_fail_closed ... ok
test binder::tests::parse_child_tasks_rejects_structural_garbage ... ok
test binder::tests::parse_child_tasks_structured ... ok
test dumpsys::tests::fallback_top_resumed_activity ... ok
test dumpsys::tests::parses_top_display_focused_root_task ... ok
test dumpsys::tests::primary_marker_wins_over_fallback_line ... ok
test dumpsys::tests::rejects_missing_or_malformed ... ok
test fps::fmt_tests::fps_stats_and_focus_reset ... ok
test dumpsys::tests::resumed_child_differs_from_root ... ok
test fps::fmt_tests::half_up_ties ... ok
test fps::fmt_tests::integer_rounding ... ok
test live::tests::delayed_fps_samples_cannot_cross_registrations ... ok
test live::tests::denied_optional_sources_are_latched_across_reconnects ... ok
test live::tests::permanent_denial_does_not_retry_on_timer_focus_or_service_death ... ok
test live::tests::failed_unregister_retains_ownership_but_rejects_samples_until_retry ... ok
test live::tests::missing_optional_methods_use_polling_and_clear_lost_focus ... ok
test live::tests::service_death_bounds_backoff_and_invalidates_all_old_events ... ok
test terminal_cli ... ok
test live::tests::stale_task_reseeds_and_retries_same_focus_after_backoff ... ok

test result: ok. 23 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

exit=0
```

```text
$ ./scripts/build.sh
    Finished `release` profile [optimized] target(s) in 0.05s
fps-overlay: API 33 checked 115 imports ['LIBBINDER_NDK', 'LIBBINDER_NDK31', 'LIBC', 'LIBC_P'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_full_v4.so: 189 imports verified, input=True, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=ae1c15b7a1146ef7f212abee671ec7d519c72a2db76b9ec2c43de724221dd90f
libfps_draw_v4.so: 70 imports verified, input=False, NEEDED=['libgui.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=2c6bfdd4f91d47f2d3e230e666a87056d8fee22fe2177f7a81178a95e4c3409b
libfps_qpr2_v4.so: 87 imports verified, input=False, NEEDED=['libgui.so', 'libbinder.so', 'libutils.so', 'libnativewindow.so', 'libc++.so', 'libbinder_ndk.so', 'libdl.so', 'libc.so'], 4/16 KiB OK sha256=629b71950910bcf2f127a1ca9a774988475141c98a5844c78a77743e1a6e1afd
target/aarch64-linux-android/release/fps-overlay bytes=1166104 sha256=155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0
exit=0
```

```text
$ readelf -d target/aarch64-linux-android/release/fps-overlay | sed 's/[[:space:]]*$//'
Dynamic section at offset 0x9ce90 contains 25 entries:
  Tag                Type              Name/Value
  0x0000000000000001 (NEEDED)          Shared library: [libdl.so]
  0x0000000000000001 (NEEDED)          Shared library: [libbinder_ndk.so]
  0x0000000000000001 (NEEDED)          Shared library: [libc.so]
  0x000000000000001e (FLAGS)           BIND_NOW
  0x000000006ffffffb (FLAGS_1)         NOW PIE
  0x0000000000000015 (DEBUG)           0x0
  0x0000000000000007 (RELA)            0x1558
  0x0000000000000008 (RELASZ)          120 (bytes)
  0x0000000000000009 (RELAENT)         24 (bytes)
  0x000000006fffe000 (ANDROID_RELR)    0x15d0
  0x000000006fffe001 (ANDROID_RELRSZ)  0x128
  0x000000006fffe003 (ANDROID_RELRENT) 0x8
  0x0000000000000017 (JMPREL)          0x16f8
  0x0000000000000002 (PLTRELSZ)        2712 (bytes)
  0x0000000000000003 (PLTGOT)          0xa5190
  0x0000000000000014 (PLTREL)          RELA
  0x0000000000000006 (SYMTAB)          0x390
  0x000000000000000b (SYMENT)          24 (bytes)
  0x0000000000000005 (STRTAB)          0xff4
  0x000000000000000a (STRSZ)           1379 (bytes)
  0x000000006ffffef5 (GNU_HASH)        0xfd8
  0x000000006ffffff0 (VERSYM)          0xe70
  0x000000006ffffffe (VERNEED)         0xf58
  0x000000006fffffff (VERNEEDNUM)      3
  0x0000000000000000 (NULL)            0x0
exit=0
```

### Local tests and untrusted UID

```text
$ ./scripts/build_terminal.sh
   Compiling fps-overlay v0.1.0 (/data/data/com.termux/files/home/fps-overlay)
    Finished `release` profile [optimized] target(s) in 2.50s
fps-overlay: API 33 checked 101 imports ['LIBBINDER_NDK', 'LIBBINDER_NDK31', 'LIBC'], NEEDED=['libdl.so', 'libbinder_ndk.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
terminal build: target/terminal/aarch64-linux-android/release/fps-overlay
exit=0
```

```text
$ python3 -B tests/m5c_resolver.py
PASS DEX 039/041, stored/deflated, optional groups, wrong types/order, duplicate, collision, incomplete scans
exit=0
```

<details>
<summary>Transcript 26 · 62 lines</summary>

```text
$ python3 -B tests/loader_probe.py
launcher: API 33 checked 21 imports ['LIBC'], NEEDED=['libdl.so', 'libc.so'], 4 LOAD segments 4/16 KiB OK
libfps_probe_1.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
libfps_probe_2.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
target/loader-probe/fps-loader-probe bytes=36456 sha256=cf1442e1f233840b1d44122b26dd8ad977b3e8f86b4184499a19c20d85af2357
initial sha256=cf1442e1f233840b1d44122b26dd8ad977b3e8f86b4184499a19c20d85af2357
--compat exit=0 package=1 page=4096 entries=2 mode=inspect
backend=1 abi=1 offset=16384 length=3520
backend=2 abi=1 offset=32768 length=3520
--run exit=0 package=1 page=4096 entries=2 mode=run
backend=1 result=11 local=yes
backend=2 result=21 local=yes
libfps_probe_1.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
libfps_probe_2.so: API 33 checked 3 imports ['LIBC'], NEEDED=['libc.so'], 3 LOAD segments 4/16 KiB OK
update sha256=10fd634a6c4943de5def59057cefd49a1bd8beadb2d149895181d30a48797f83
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
--run exit=1 backend=1 load failed: dlopen failed: library "libfps_probe_99.so" not found: needed by /data/data/com.termux/files/usr/tmp/tmp376tg_pz/local/probe.next in namespace (default)
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
--run exit=1 backend=1 load failed: dlopen failed: cannot locate symbol "fps_probe_unavailable" referenced by "/data/data/com.termux/files/usr/tmp/tmp376tg_pz/local/probe.next"...
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
--run exit=1 backend=1 incompatible table
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
--run exit=1 backend=1 incompatible table
package=1 page=4096 entries=2 mode=run
backend=2 result=21 local=yes
rollback sha256=cf1442e1f233840b1d44122b26dd8ad977b3e8f86b4184499a19c20d85af2357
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

```text
$ python3 -B tests/compat_probe.py
PASS complete, absent, weak, conflicting providers, version mismatch, stripped, malformed, unreadable
exit=0
```

```text
$ clang++ -std=c++20 -Wall -Wextra -Werror -Ishim tests/release_slots.cpp -o target/release-slots
exit=0
```

```text
$ target/release-slots
PASS delayed fence, dropped frame, duplicate/stale releases, late callback, HUP and invalid fd
exit=0
```

```text
$ id -u
10316
exit=0
```

```text
$ target/aarch64-linux-android/release/fps-overlay --terminal --hold-secs 1
fps-overlay terminal pid=20171 binderPoolStarts=1
live unavailable: Binder service disconnected
terminal exiting cleanly
exit=0
```

### Startup timing, first attempt and revised run

```text
$ adb shell 'dumpsys power | grep -E "mWakefulness=|mUserActivitySummary=|mLastUserActivityTime=|mStayOn=|mScreenOffTimeoutSetting=|mWakeLockSummary=|mScreenOffTimeoutOverrideFromWindowManager="'
  mWakefulness=Awake
  mStayOn=false
  mWakeLockSummary=0x1
  mScreenOffTimeoutSetting=600000
  mWakeLockSummary=0x1
exit=0
```

```text
$ adb shell 'dumpsys activity activities | grep -m 1 "topResumedActivity=" | sed -E "s/.* u0 [^ ]+ t([0-9]+).*/resumed task=\1/"'
Failed to write while dumping service activity: Broken pipe
resumed task=15416
exit=0
```

<details>
<summary>Transcript 27 · 531 lines</summary>

```text
$ python3 -B tests/m5g_device.py cold
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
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
$ adb shell 'mktemp -d /data/local/tmp/m5g.XXXXXXXX'
/data/local/tmp/m5g.LA0JMIuW
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5g.LA0JMIuW/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 138.0 MB/s (1166104 bytes in 0.008s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5g.LA0JMIuW/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5g.LA0JMIuW/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5g.LA0JMIuW/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5g.LA0JMIuW/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb push tests/m5g_measure.sh /data/local/tmp/m5g.LA0JMIuW/measure.sh
tests/m5g_measure.sh: 1 file pushed, 0 skipped. 6.5 MB/s (2450 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5g.LA0JMIuW/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5g.LA0JMIuW/measure.sh'
3b3c105d694780af9365275aca3a3bf0ad5b64482c726f8253bc85c19ccaf367  /data/local/tmp/m5g.LA0JMIuW/measure.sh
exit=0
$ adb shell sh /data/local/tmp/m5g.LA0JMIuW/measure.sh cold
launch 1 pid=11186 start=32451.18 ready=32451.70 first=32451.72
probe backend=full pid=11188 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11186 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=80 samples=1 avg=80 min=80 max=80
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 1 exit=0
launch 2 pid=11232 start=32451.79 ready=32452.28 first=32452.29
probe backend=full pid=11235 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11232 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=74 samples=1 avg=74 min=74 max=74
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 2 exit=0
launch 3 pid=11281 start=32452.36 ready=32452.81 first=32452.83
probe backend=full pid=11283 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11281 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=87 samples=1 avg=87 min=87 max=87
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 3 exit=0
launch 4 pid=11323 start=32452.88 ready=32453.35 first=32453.36
probe backend=full pid=11325 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11323 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=90 samples=1 avg=90 min=90 max=90
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 4 exit=0
launch 5 pid=11363 start=32453.42 ready=32453.93 first=32453.95
probe backend=full pid=11365 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11363 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=87 samples=1 avg=87 min=87 max=87
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 5 exit=0
launch 6 pid=11403 start=32454.00 ready=32454.46 first=32454.49
probe backend=full pid=11405 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11403 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=90 samples=1 avg=90 min=90 max=90
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 6 exit=0
launch 7 pid=11442 start=32454.54 ready=32455.03 first=32455.04
probe backend=full pid=11444 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11442 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=84 samples=1 avg=84 min=84 max=84
loop done presented=2 skipped=0 wakeups=1
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 7 exit=0
launch 8 pid=11485 start=32455.10 ready=32455.61 first=32455.64
probe backend=full pid=11487 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11485 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=82 samples=1 avg=82 min=82 max=82
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 8 exit=0
launch 9 pid=11526 start=32455.71 ready=32456.21 first=32456.22
probe backend=full pid=11528 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11526 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=90 samples=1 avg=90 min=90 max=90
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 9 exit=0
launch 10 pid=11567 start=32456.29 ready=32456.81 first=32456.83
probe backend=full pid=11569 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11567 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=87 samples=1 avg=87 min=87 max=87
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 10 exit=0
launch 11 pid=11609 start=32456.91 ready=32457.46 first=32457.47
probe backend=full pid=11611 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11609 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=86 samples=1 avg=86 min=86 max=86
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 11 exit=0
launch 12 pid=11652 start=32457.55 ready=32458.03 first=32458.05
probe backend=full pid=11654 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11652 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=89 samples=1 avg=89 min=89 max=89
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 12 exit=0
launch 13 pid=11691 start=32458.09 ready=32458.57 first=32458.59
probe backend=full pid=11693 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11691 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=90 samples=1 avg=90 min=90 max=90
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 13 exit=0
launch 14 pid=11730 start=32458.65 ready=32459.17 first=32459.18
probe backend=full pid=11732 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11730 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=90 samples=1 avg=90 min=90 max=90
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 14 exit=0
launch 15 pid=11772 start=32459.22 ready=32459.63 first=32459.65
probe backend=full pid=11774 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11772 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=87 samples=1 avg=87 min=87 max=87
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 15 exit=0
launch 16 pid=11812 start=32459.69 ready=32460.18 first=32460.21
probe backend=full pid=11814 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11812 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=90 samples=1 avg=90 min=90 max=90
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 16 exit=0
launch 17 pid=11854 start=32460.28 ready=32460.79 first=32460.80
probe backend=full pid=11856 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11854 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=90 samples=1 avg=90 min=90 max=90
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 17 exit=0
launch 18 pid=11898 start=32460.92 ready=32461.59 first=32461.61
probe backend=full pid=11902 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11898 uid=2000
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
live fps task=2 fps=120 samples=1 avg=120 min=120 max=120
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=2 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 18 exit=0
launch 19 pid=11946 start=32461.66 ready=32462.22 first=32462.24
probe backend=full pid=11948 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11946 uid=2000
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
live fps task=2 fps=48 samples=1 avg=48 min=48 max=48
FPS callback unregistered task=2 generation=1
live focus task=15416 (stats reset)
FPS callback registered task=15416 generation=2; waiting for first sample
loop done presented=1 skipped=0 wakeups=1
FPS callback unregistered task=15416 generation=2
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 19 exit=0
launch 20 pid=12010 start=32462.31 ready=32462.80 first=32462.82
probe backend=full pid=12023 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12010 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15416 (children=Some([15416]) dumpsys_resumed=Some(15416) dumpsys_root=Some(15416))
live focus task=15416 (stats reset)
FPS callback registered task=15416 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15416 fps=106 samples=1 avg=106 min=106 max=106
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=15416 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 20 exit=0
exit=0
$ adb shell 'rm -f /data/local/tmp/m5g.LA0JMIuW/fps-overlay /data/local/tmp/m5g.LA0JMIuW/measure.sh /data/local/tmp/m5g.LA0JMIuW/session.log /data/local/tmp/m5g.LA0JMIuW/fps_overlay.sh /data/local/tmp/m5g.LA0JMIuW/fps_overlay.log /data/local/tmp/m5g.LA0JMIuW/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5g.LA0JMIuW'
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
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5g_device.py", line 119, in <module>
    measure(directory, sys.argv[1])
    ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5g_device.py", line 113, in measure
    analyze(''.join(lines), mode, ticks)
    ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5g_device.py", line 70, in analyze
    tasks = verify_live(block)
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5g_device.py", line 49, in verify_live
    assert int(re.search(r'loop done presented=(\d+)', log)[1]) >= 2
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
exit=1
```

</details>

<details>
<summary>Transcript 28 · 530 lines</summary>

```text
$ python3 -B tests/m5g_device.py cold
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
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
$ adb shell 'mktemp -d /data/local/tmp/m5g.XXXXXXXX'
/data/local/tmp/m5g.lDXxdKDS
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5g.lDXxdKDS/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 104.2 MB/s (1166104 bytes in 0.011s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5g.lDXxdKDS/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5g.lDXxdKDS/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5g.lDXxdKDS/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5g.lDXxdKDS/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb push tests/m5g_measure.sh /data/local/tmp/m5g.lDXxdKDS/measure.sh
tests/m5g_measure.sh: 1 file pushed, 0 skipped. 17.9 MB/s (3285 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5g.lDXxdKDS/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5g.lDXxdKDS/measure.sh'
5e91a7e30746b4f2497c1d8846e276a0cedd5d0bcc26abe79a655cd800092a6b  /data/local/tmp/m5g.lDXxdKDS/measure.sh
exit=0
$ adb shell sh /data/local/tmp/m5g.lDXxdKDS/measure.sh cold
launch 1 pid=12478 start=32536.02 ready=32536.50 first=32536.52
probe backend=full pid=12481 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12478 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=90 samples=1 avg=90 min=90 max=90
loop done presented=3 skipped=0 wakeups=5
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=15412 fps=64 samples=3 avg=81 min=64 max=90
fps_changes=2
stopped 1 exit=0
launch 2 pid=12526 start=32537.62 ready=32538.11 first=32538.12
probe backend=full pid=12528 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12526 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=63 samples=1 avg=63 min=63 max=63
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=15412 fps=82 samples=3 avg=78 min=63 max=89
fps_changes=3
stopped 2 exit=0
launch 3 pid=12575 start=32539.21 ready=32539.71 first=32539.73
probe backend=full pid=12577 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12575 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=90 samples=1 avg=90 min=90 max=90
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 3 exit=0
launch 4 pid=12617 start=32540.78 ready=32541.21 first=32541.24
probe backend=full pid=12619 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12617 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=90 samples=1 avg=90 min=90 max=90
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 4 exit=0
launch 5 pid=12657 start=32542.32 ready=32542.85 first=32542.88
probe backend=full pid=12659 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12657 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=90 samples=1 avg=90 min=90 max=90
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=15412 fps=90 samples=3 avg=90 min=89 max=90
fps_changes=3
stopped 5 exit=0
launch 6 pid=12702 start=32543.97 ready=32544.43 first=32544.45
probe backend=full pid=12704 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12702 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=90 samples=1 avg=90 min=90 max=90
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 6 exit=0
launch 7 pid=12741 start=32545.53 ready=32545.98 first=32546.00
probe backend=full pid=12743 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12741 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=83 samples=1 avg=83 min=83 max=83
loop done presented=4 skipped=0 wakeups=5
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=15412 fps=60 samples=3 avg=70 min=60 max=83
fps_changes=3
stopped 7 exit=0
launch 8 pid=12783 start=32547.09 ready=32547.62 first=32547.63
probe backend=full pid=12785 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12783 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 8 exit=0
launch 9 pid=12864 start=32548.74 ready=32549.20 first=32549.22
probe backend=full pid=12866 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12864 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=15412 fps=59 samples=2 avg=60 min=59 max=60
fps_changes=2
stopped 9 exit=0
launch 10 pid=12905 start=32550.31 ready=32550.83 first=32550.84
probe backend=full pid=12907 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12905 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=3 skipped=0 wakeups=5
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=15412 fps=59 samples=3 avg=60 min=59 max=60
fps_changes=2
stopped 10 exit=0
launch 11 pid=12950 start=32551.94 ready=32552.44 first=32552.45
probe backend=full pid=12952 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12950 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=59 samples=1 avg=59 min=59 max=59
loop done presented=3 skipped=0 wakeups=5
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=15412 fps=60 samples=2 avg=60 min=59 max=60
fps_changes=2
stopped 11 exit=0
launch 12 pid=12994 start=32553.55 ready=32554.08 first=32554.10
probe backend=full pid=12996 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=12994 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 12 exit=0
launch 13 pid=13035 start=32555.18 ready=32555.69 first=32555.71
probe backend=full pid=13037 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=13035 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 13 exit=0
launch 14 pid=13076 start=32556.82 ready=32557.32 first=32557.33
probe backend=full pid=13078 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=13076 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 14 exit=0
launch 15 pid=13117 start=32558.41 ready=32558.90 first=32558.93
probe backend=full pid=13119 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=13117 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=15412 fps=56 samples=3 avg=58 min=56 max=60
fps_changes=3
stopped 15 exit=0
launch 16 pid=13163 start=32560.03 ready=32560.58 first=32560.59
probe backend=full pid=13165 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=13163 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=59 samples=1 avg=59 min=59 max=59
loop done presented=3 skipped=0 wakeups=5
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=15412 fps=60 samples=2 avg=60 min=59 max=60
fps_changes=2
stopped 16 exit=0
launch 17 pid=13208 start=32561.70 ready=32562.25 first=32562.27
probe backend=full pid=13210 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=13208 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=15412 fps=48 samples=3 avg=53 min=48 max=60
fps_changes=3
stopped 17 exit=0
launch 18 pid=13262 start=32563.34 ready=32563.87 first=32563.89
probe backend=full pid=13264 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=13262 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=53 samples=1 avg=53 min=53 max=53
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=15412 fps=46 samples=3 avg=49 min=46 max=53
fps_changes=3
stopped 18 exit=0
launch 19 pid=13305 start=32564.98 ready=32565.50 first=32565.51
probe backend=full pid=13307 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=13305 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=46 samples=1 avg=46 min=46 max=46
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=15412 fps=60 samples=3 avg=51 min=46 max=60
fps_changes=3
stopped 19 exit=0
launch 20 pid=13350 start=32566.61 ready=32567.09 first=32567.10
probe backend=full pid=13352 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=13350 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=12s input=true
live fps task=15412 fps=46 samples=1 avg=46 min=46 max=46
loop done presented=2 skipped=0 wakeups=3
FPS callback unregistered task=15412 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 20 exit=0
exit=0
ready ms n=20 min=430 median=500 p90=530 p95=550 max=550
first observed live FPS ms n=20 min=460 median=520 p90=560 p95=560 max=570
PASS cold, full live with touch, verified callbacks and SIGTERM
$ adb shell 'rm -f /data/local/tmp/m5g.lDXxdKDS/fps-overlay /data/local/tmp/m5g.lDXxdKDS/measure.sh /data/local/tmp/m5g.lDXxdKDS/session.log /data/local/tmp/m5g.lDXxdKDS/fps_overlay.sh /data/local/tmp/m5g.lDXxdKDS/fps_overlay.log /data/local/tmp/m5g.lDXxdKDS/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5g.lDXxdKDS'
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

### Packaged live soak

<details>
<summary>Transcript 29 · 229 lines</summary>

```text
$ python3 -B tests/m5g_device.py soak
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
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
$ adb shell 'mktemp -d /data/local/tmp/m5g.XXXXXXXX'
/data/local/tmp/m5g.5MSpqMPD
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5g.5MSpqMPD/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 74.0 MB/s (1166104 bytes in 0.015s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5g.5MSpqMPD/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5g.5MSpqMPD/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5g.5MSpqMPD/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5g.5MSpqMPD/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
$ adb push tests/m5g_measure.sh /data/local/tmp/m5g.5MSpqMPD/measure.sh
tests/m5g_measure.sh: 1 file pushed, 0 skipped. 4.3 MB/s (3285 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5g.5MSpqMPD/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5g.5MSpqMPD/measure.sh'
5e91a7e30746b4f2497c1d8846e276a0cedd5d0bcc26abe79a655cd800092a6b  /data/local/tmp/m5g.5MSpqMPD/measure.sh
exit=0
$ adb shell sh /data/local/tmp/m5g.5MSpqMPD/measure.sh soak
temporary screen_off_timeout 600000 -> 1800000
launch 1 pid=14244 start=32603.11 ready=32603.60 first=32603.61
sample uptime_s Pss_kB Anon_kB File_kB SwapPss_kB PrivateDirty_kB FDs threads user_ticks system_ticks
sample 32603.62 19606 16664 2930 0 17288 26 4 5 6
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1448: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=15412 fps=90 samples=1 avg=90 min=90 max=90
sample 32663.82 1854 1208 641 15476 1208 27 4 35 31
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1448: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=15432 fps=60 samples=7 avg=33 min=5 max=60
sample 32724.06 1504 1084 417 15608 1084 27 4 49 45
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1448: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=15432 fps=57 samples=122 avg=50 min=2 max=60
sample 32784.30 1450 1056 391 15652 1052 27 4 64 61
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1448: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=15432 fps=49 samples=238 avg=45 min=2 max=60
sample 32844.62 1449 1064 383 15644 1056 27 4 77 73
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1448: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=15432 fps=29 samples=356 avg=48 min=2 max=60
sample 32905.03 1436 1052 382 15656 1048 27 4 98 92
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1448: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=15432 fps=33 samples=473 avg=46 min=2 max=60
sample 32965.28 1451 1068 380 15640 1056 27 4 127 116
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1448: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=15432 fps=35 samples=588 avg=44 min=2 max=60
sample 33025.59 1455 1072 380 15636 1064 27 4 150 135
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1448: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=15432 fps=31 samples=706 avg=43 min=2 max=60
sample 33085.84 1458 1076 380 15632 1064 27 4 170 152
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1448: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=15432 fps=31 samples=820 avg=42 min=2 max=60
sample 33146.20 1941 1272 667 15436 1244 27 4 204 181
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1448: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=15421 fps=35 samples=18 avg=54 min=35 max=95
sample 33206.48 1946 1272 671 15440 1244 27 4 233 223
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1448: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=15416 fps=118 samples=1 avg=118 min=118 max=118
probe backend=full pid=14246 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=14244 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15412 (children=Some([15412]) dumpsys_resumed=Some(15412) dumpsys_root=Some(15412))
live focus task=15412 (stats reset)
FPS callback registered task=15412 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=700s input=true
live fps task=15412 fps=90 samples=1 avg=90 min=90 max=90
FPS callback unregistered task=15412 generation=1
live focus task=2 (stats reset)
FPS callback registered task=2 generation=2; waiting for first sample
live seed task=15432 (children=Some([15432]) dumpsys_resumed=Some(2) dumpsys_root=Some(1))
FPS callback unregistered task=2 generation=2
live focus task=15432 (stats reset)
FPS callback registered task=15432 generation=3; waiting for first sample
FPS callback unregistered task=15432 generation=3
live focus task=2 (stats reset)
FPS callback registered task=2 generation=4; waiting for first sample
FPS callback unregistered task=2 generation=4
live focus task=15416 (stats reset)
FPS callback registered task=15416 generation=5; waiting for first sample
FPS callback unregistered task=15416 generation=5
live focus task=2 (stats reset)
FPS callback registered task=2 generation=6; waiting for first sample
FPS callback unregistered task=2 generation=6
live focus task=15416 (stats reset)
FPS callback registered task=15416 generation=7; waiting for first sample
FPS callback unregistered task=15416 generation=7
live focus task=2 (stats reset)
FPS callback registered task=2 generation=8; waiting for first sample
FPS callback unregistered task=2 generation=8
live focus task=15432 (stats reset)
FPS callback registered task=15432 generation=9; waiting for first sample
display changed=2720x1224 orientation=1 pos=(40,300)
live seed task=2 (children=Some([2]) dumpsys_resumed=Some(2) dumpsys_root=Some(1))
FPS callback unregistered task=15432 generation=9
live focus task=2 (stats reset)
FPS callback registered task=2 generation=10; waiting for first sample
display changed=1224x2720 orientation=0 pos=(40,300)
FPS callback unregistered task=2 generation=10
live focus task=15416 (stats reset)
FPS callback registered task=15416 generation=11; waiting for first sample
FPS callback unregistered task=15416 generation=11
live focus task=2 (stats reset)
FPS callback registered task=2 generation=12; waiting for first sample
FPS callback unregistered task=2 generation=12
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=13; waiting for first sample
FPS callback unregistered task=15421 generation=13
live focus task=2 (stats reset)
FPS callback registered task=2 generation=14; waiting for first sample
FPS callback unregistered task=2 generation=14
live focus task=15416 (stats reset)
FPS callback registered task=15416 generation=15; waiting for first sample
loop done presented=879 skipped=0 wakeups=2053
FPS callback unregistered task=15416 generation=15
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=15416 fps=118 samples=1 avg=118 min=118 max=118
fps_changes=810
stopped 1 exit=0
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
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
$ adb shell 'rm -f /data/local/tmp/m5g.5MSpqMPD/fps-overlay /data/local/tmp/m5g.5MSpqMPD/measure.sh /data/local/tmp/m5g.5MSpqMPD/session.log /data/local/tmp/m5g.5MSpqMPD/fps_overlay.sh /data/local/tmp/m5g.5MSpqMPD/fps_overlay.log /data/local/tmp/m5g.5MSpqMPD/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5g.5MSpqMPD'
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

### Forced stop, visible output and state error

<details>
<summary>Transcript 30 · 315 lines</summary>

```text
$ python3 -B tests/m5g_device.py visuals
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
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
$ adb shell 'mktemp -d /data/local/tmp/m5g.XXXXXXXX'
/data/local/tmp/m5g.qQZMEe1c
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5g.qQZMEe1c/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 113.4 MB/s (1166104 bytes in 0.010s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5g.qQZMEe1c/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5g.qQZMEe1c/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5g.qQZMEe1c/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5g.qQZMEe1c/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 0.7 MB/s (2407 bytes in 0.003s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh
exit=0
$ adb shell 'sh /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh --stats --verbose --hold-secs 20'
started pid=20828 log=/data/local/tmp/m5g.qQZMEe1c/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh --status'
running pid=20828 log=/data/local/tmp/m5g.qQZMEe1c/fps_overlay.log
backend=full abi=4
live fps task=15421 fps=35 samples=3 avg=36 min=35 max=37
exit=0
$ adb shell 'sh /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh --log'
probe backend=full pid=20829 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=20828 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15421 (children=Some([15421]) dumpsys_resumed=Some(15421) dumpsys_root=Some(15421))
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=20s input=true
live fps task=15421 fps=37 samples=1 avg=37 min=37 max=37
live fps task=15421 fps=36 samples=2 avg=36 min=36 max=37
live fps task=15421 fps=35 samples=3 avg=36 min=35 max=37
exit=0
$ adb shell 'readlink /proc/20828/exe'
/data/local/tmp/m5g.qQZMEe1c/fps-overlay
exit=0
$ adb shell 'kill -KILL 20828'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sh /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh --stop'
not running
exit=0
PASS live SIGKILL and dispatcher cleanup
$ adb shell 'sh /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh --hold-secs 20 --verbose '
started pid=20923 log=/data/local/tmp/m5g.qQZMEe1c/fps_overlay.log
exit=0
$ adb shell 'cat /proc/20923/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=30398, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][165,425], ownerPid=20923, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9edc890, touchOcclusionMode=BLOCK_UNTRUSTED
    1091: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#30398 z=2000000}
exit=0
circle cell=0 number_px=325 label_px=108
adb exec-out screencap -p exit=0 cache/m5g-circle.png masked RGB sha256=094c3b1e1863f9cc4ff794f1f101864108f5a16ef25c4f9fd211656e21ac967a
$ adb shell 'sh /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh --log'
probe backend=full pid=20924 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=20923 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15421 (children=Some([15421]) dumpsys_resumed=Some(15421) dumpsys_root=Some(15421))
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=20s input=true
live fps task=15421 fps=36 samples=1 avg=36 min=36 max=36
live fps task=15421 fps=35 samples=4 avg=36 min=35 max=36
loop done presented=4 skipped=0 wakeups=9
FPS callback unregistered task=15421 generation=1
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
$ adb shell 'sh /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh --hold-secs 20 --verbose --decimal --no-label --color --x 180 --y 480'
started pid=21102 log=/data/local/tmp/m5g.qQZMEe1c/fps_overlay.log
exit=0
$ adb shell 'cat /proc/21102/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=30400, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[180,480][305,605], ownerPid=21102, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9f4ffd0, touchOcclusionMode=BLOCK_UNTRUSTED
    1091: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#30400 z=2000000}
exit=0
no-label cell=0 number_px=400 label_px=0
adb exec-out screencap -p exit=0 cache/m5g-no-label.png masked RGB sha256=33d449d659b601219fb9889b4dce82d683c4c53a15419c78e8e97befea873e12
$ adb shell 'sh /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh --log'
probe backend=full pid=21103 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=21102 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(180,480)
stack listener registered epoch=1
live seed task=15421 (children=Some([15421]) dumpsys_resumed=Some(15421) dumpsys_root=Some(15421))
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=20s input=true
live fps task=15421 fps=39.5 samples=1 avg=39.5 min=39.5 max=39.5
live fps task=15421 fps=39.9 samples=2 avg=39.7 min=39.5 max=39.9
live fps task=15421 fps=37.1 samples=3 avg=38.9 min=37.1 max=39.9
live fps task=15421 fps=36.0 samples=4 avg=38.1 min=36.0 max=39.9
live fps task=15421 fps=35.0 samples=5 avg=37.5 min=35.0 max=39.9
live fps task=15421 fps=34.9 samples=6 avg=37.1 min=34.9 max=39.9
loop done presented=7 skipped=0 wakeups=12
FPS callback unregistered task=15421 generation=1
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
$ adb shell 'sh /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh --hold-secs 20 --verbose --decimal --stats --color'
started pid=21219 log=/data/local/tmp/m5g.qQZMEe1c/fps_overlay.log
exit=0
$ adb shell 'cat /proc/21219/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=30402, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=21219, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9f5a750, touchOcclusionMode=BLOCK_UNTRUSTED
    1091: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#30402 z=2000000}
exit=0
stats cell=0 number_px=378 label_px=108
stats cell=1 number_px=455 label_px=129
stats cell=2 number_px=475 label_px=121
stats cell=3 number_px=453 label_px=149
adb exec-out screencap -p exit=0 cache/m5g-stats.png masked RGB sha256=8529096f8bd514ba40730ec4e00677f4c3655b9a0187afd7d7790b62e69e5968
$ adb shell 'sh /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh --log'
probe backend=full pid=21220 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=21219 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15421 (children=Some([15421]) dumpsys_resumed=Some(15421) dumpsys_root=Some(15421))
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=20s input=true
live fps task=15421 fps=34.5 samples=1 avg=34.5 min=34.5 max=34.5
live fps task=15421 fps=34.9 samples=2 avg=34.7 min=34.5 max=34.9
live fps task=15421 fps=36.3 samples=3 avg=35.2 min=34.5 max=36.3
live fps task=15421 fps=36.7 samples=4 avg=35.6 min=34.5 max=36.7
live fps task=15421 fps=36.4 samples=5 avg=35.7 min=34.5 max=36.7
loop done presented=7 skipped=0 wakeups=12
FPS callback unregistered task=15421 generation=1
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
$ adb shell '/data/local/tmp/m5g.qQZMEe1c/fps-overlay --state /data/local/tmp/m5g.qQZMEe1c/missing/pos --verbose --hold-secs 2'
probe backend=full pid=21429 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=21417 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15421 (children=Some([15421]) dumpsys_resumed=Some(15421) dumpsys_root=Some(15421))
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
live fps task=15421 fps=35 samples=1 avg=35 min=35 max=35
live fps task=15421 fps=36 samples=2 avg=36 min=35 max=36
live fps task=15421 fps=35 samples=3 avg=35 min=35 max=36
live fps task=15421 fps=36 samples=4 avg=36 min=35 max=36
loop done presented=5 skipped=0 wakeups=8
FPS callback unregistered task=15421 generation=1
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
$ adb shell 'rm -f /data/local/tmp/m5g.qQZMEe1c/fps-overlay /data/local/tmp/m5g.qQZMEe1c/measure.sh /data/local/tmp/m5g.qQZMEe1c/session.log /data/local/tmp/m5g.qQZMEe1c/fps_overlay.sh /data/local/tmp/m5g.qQZMEe1c/fps_overlay.log /data/local/tmp/m5g.qQZMEe1c/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5g.qQZMEe1c'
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

### Task switches and fresh statistics

<details>
<summary>Transcript 31 · 330 lines</summary>

```text
$ python3 -B tests/m5g_device.py switches
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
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
$ adb shell 'mktemp -d /data/local/tmp/m5g.XXXXXXXX'
/data/local/tmp/m5g.rgK2Yrpq
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5g.rgK2Yrpq/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 189.4 MB/s (1166104 bytes in 0.006s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5g.rgK2Yrpq/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5g.rgK2Yrpq/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5g.rgK2Yrpq/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5g.rgK2Yrpq/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5g.rgK2Yrpq/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 2.7 MB/s (2407 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5g.rgK2Yrpq/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5g.rgK2Yrpq/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5g.rgK2Yrpq/fps_overlay.sh
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15421 other
exit=0
$ adb shell 'sh /data/local/tmp/m5g.rgK2Yrpq/fps_overlay.sh --hold-secs 90 --stats --decimal --verbose'
started pid=22195 log=/data/local/tmp/m5g.rgK2Yrpq/fps_overlay.log
exit=0
$ adb shell 'cat /proc/22195/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15421 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Status: ok
LaunchState: WARM
Activity: com.android.settings/com.transsion.settings.homepage.SettingsHomeActivity
TotalTime: 548
WaitTime: 558
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15433 settings
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15433 settings
exit=0
$ adb shell 'input keyevent KEYCODE_BACK'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15421 other
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15421 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Status: ok
LaunchState: WARM
Activity: com.android.settings/com.transsion.settings.homepage.SettingsHomeActivity
TotalTime: 166
WaitTime: 171
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15434 settings
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15434 settings
exit=0
$ adb shell 'input keyevent KEYCODE_BACK'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15421 other
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15421 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Status: ok
LaunchState: WARM
Activity: com.android.settings/com.transsion.settings.homepage.SettingsHomeActivity
TotalTime: 157
WaitTime: 176
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15435 settings
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15435 settings
exit=0
$ adb shell 'input keyevent KEYCODE_BACK'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15421 other
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15421 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Status: ok
LaunchState: WARM
Activity: com.android.settings/com.transsion.settings.homepage.SettingsHomeActivity
TotalTime: 135
WaitTime: 139
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15436 settings
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15436 settings
exit=0
$ adb shell 'input keyevent KEYCODE_BACK'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15421 other
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15421 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Status: ok
LaunchState: WARM
Activity: com.android.settings/com.transsion.settings.homepage.SettingsHomeActivity
TotalTime: 115
WaitTime: 121
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15437 settings
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15437 settings
exit=0
$ adb shell 'input keyevent KEYCODE_BACK'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
15421 other
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=30413, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=22195, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9fb88d0, touchOcclusionMode=BLOCK_UNTRUSTED
    1091: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'sh /data/local/tmp/m5g.rgK2Yrpq/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5g.rgK2Yrpq/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5g.rgK2Yrpq/fps_overlay.sh --log'
probe backend=full pid=22196 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=22195 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15421 (children=Some([15421]) dumpsys_resumed=Some(15421) dumpsys_root=Some(15421))
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=90s input=true
live fps task=15421 fps=36.7 samples=1 avg=36.7 min=36.7 max=36.7
live fps task=15421 fps=36.1 samples=3 avg=36.5 min=36.1 max=36.7
live fps task=15421 fps=35.0 samples=4 avg=36.1 min=35.0 max=36.7
FPS callback unregistered task=15421 generation=1
live focus task=15433 (stats reset)
FPS callback registered task=15433 generation=2; waiting for first sample
live fps task=15433 fps=35.0 samples=1 avg=35.0 min=35.0 max=35.0
live fps task=15433 fps=77.8 samples=2 avg=56.4 min=35.0 max=77.8
FPS callback unregistered task=15433 generation=2
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=3; waiting for first sample
live fps task=15421 fps=90.0 samples=1 avg=90.0 min=90.0 max=90.0
live fps task=15421 fps=120.1 samples=2 avg=105.1 min=90.0 max=120.1
live fps task=15421 fps=73.3 samples=3 avg=94.5 min=73.3 max=120.1
live fps task=15421 fps=52.7 samples=4 avg=84.0 min=52.7 max=120.1
FPS callback unregistered task=15421 generation=3
live focus task=15434 (stats reset)
FPS callback registered task=15434 generation=4; waiting for first sample
live fps task=15434 fps=70.6 samples=1 avg=70.6 min=70.6 max=70.6
live fps task=15434 fps=104.8 samples=2 avg=87.7 min=70.6 max=104.8
FPS callback unregistered task=15434 generation=4
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=5; waiting for first sample
live fps task=15421 fps=101.5 samples=1 avg=101.5 min=101.5 max=101.5
live fps task=15421 fps=100.4 samples=2 avg=101.0 min=100.4 max=101.5
live fps task=15421 fps=63.9 samples=3 avg=88.6 min=63.9 max=101.5
live fps task=15421 fps=46.6 samples=4 avg=78.1 min=46.6 max=101.5
FPS callback unregistered task=15421 generation=5
live focus task=15435 (stats reset)
FPS callback registered task=15435 generation=6; waiting for first sample
live fps task=15435 fps=70.0 samples=1 avg=70.0 min=70.0 max=70.0
live fps task=15435 fps=120.1 samples=2 avg=95.0 min=70.0 max=120.1
FPS callback unregistered task=15435 generation=6
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=7; waiting for first sample
live fps task=15421 fps=120.1 samples=1 avg=120.1 min=120.1 max=120.1
live fps task=15421 fps=107.2 samples=2 avg=113.7 min=107.2 max=120.1
live fps task=15421 fps=66.8 samples=3 avg=98.1 min=66.8 max=120.1
live fps task=15421 fps=47.1 samples=4 avg=85.3 min=47.1 max=120.1
FPS callback unregistered task=15421 generation=7
live focus task=15436 (stats reset)
FPS callback registered task=15436 generation=8; waiting for first sample
live fps task=15436 fps=57.0 samples=1 avg=57.0 min=57.0 max=57.0
live fps task=15436 fps=110.1 samples=2 avg=83.5 min=57.0 max=110.1
FPS callback unregistered task=15436 generation=8
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=9; waiting for first sample
live fps task=15421 fps=103.4 samples=1 avg=103.4 min=103.4 max=103.4
live fps task=15421 fps=102.9 samples=2 avg=103.2 min=102.9 max=103.4
live fps task=15421 fps=64.4 samples=3 avg=90.2 min=64.4 max=103.4
live fps task=15421 fps=46.3 samples=4 avg=79.3 min=46.3 max=103.4
FPS callback unregistered task=15421 generation=9
live focus task=15437 (stats reset)
FPS callback registered task=15437 generation=10; waiting for first sample
live fps task=15437 fps=61.7 samples=1 avg=61.7 min=61.7 max=61.7
live fps task=15437 fps=120.1 samples=2 avg=90.9 min=61.7 max=120.1
FPS callback unregistered task=15437 generation=10
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=11; waiting for first sample
live fps task=15421 fps=107.0 samples=1 avg=107.0 min=107.0 max=107.0
live fps task=15421 fps=64.6 samples=2 avg=85.8 min=64.6 max=107.0
live fps task=15421 fps=45.4 samples=3 avg=72.3 min=45.4 max=107.0
loop done presented=43 skipped=0 wakeups=104
FPS callback unregistered task=15421 generation=11
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
PASS ten task switches, original restored, eleven fresh sample sets and balanced callbacks
$ adb shell 'rm -f /data/local/tmp/m5g.rgK2Yrpq/fps-overlay /data/local/tmp/m5g.rgK2Yrpq/measure.sh /data/local/tmp/m5g.rgK2Yrpq/session.log /data/local/tmp/m5g.rgK2Yrpq/fps_overlay.sh /data/local/tmp/m5g.rgK2Yrpq/fps_overlay.log /data/local/tmp/m5g.rgK2Yrpq/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5g.rgK2Yrpq'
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

### Simulated library change and rollback

<details>
<summary>Transcript 32 · 218 lines</summary>

```text
$ python3 -B tests/m5g_device.py ota
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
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
$ adb shell 'mktemp -d /data/local/tmp/m5g.XXXXXXXX'
/data/local/tmp/m5g.RuzEaNED
exit=0
$ adb push target/aarch64-linux-android/release/fps-overlay /data/local/tmp/m5g.RuzEaNED/fps-overlay
target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 101.1 MB/s (1166104 bytes in 0.011s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5g.RuzEaNED/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5g.RuzEaNED/fps-overlay'
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  /data/local/tmp/m5g.RuzEaNED/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5g.RuzEaNED/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb push target/tmpft7sn0kl/ota /data/local/tmp/m5g.RuzEaNED/fps-overlay
target/tmpft7sn0kl/ota: 1 file pushed, 0 skipped. 92.5 MB/s (1166104 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5g.RuzEaNED/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5g.RuzEaNED/fps-overlay'
6e568deed51d8e613f4f04a907e9e839a35a034ff590babca964be936325150a  /data/local/tmp/m5g.RuzEaNED/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5g.RuzEaNED/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
fixture ABI=1 build_id=1c9fc095e1e043e88d0eba4d716d767676ef17a8
$ adb push target/tmpft7sn0kl/provider1.so /data/local/tmp/m5g.RuzEaNED/libfixture.so
target/tmpft7sn0kl/provider1.so: 1 file pushed, 0 skipped. 4.0 MB/s (3600 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5g.RuzEaNED/libfixture.so'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5g.RuzEaNED/libfixture.so'
660b3d96a859aedb2b8f62dd2655887538c005719021d6a47da8e9d0a50cc143  /data/local/tmp/m5g.RuzEaNED/libfixture.so
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5g.RuzEaNED/fps-overlay'
6e568deed51d8e613f4f04a907e9e839a35a034ff590babca964be936325150a  /data/local/tmp/m5g.RuzEaNED/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5g.RuzEaNED/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell '/data/local/tmp/m5g.RuzEaNED/fps-overlay --stats --verbose --hold-secs 2'
probe backend=full pid=21794 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=21791 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15421 (children=Some([15421]) dumpsys_resumed=Some(15421) dumpsys_root=Some(15421))
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
live fps task=15421 fps=36 samples=1 avg=36 min=36 max=36
live fps task=15421 fps=34 samples=3 avg=36 min=34 max=36
live fps task=15421 fps=35 samples=4 avg=36 min=34 max=36
loop done presented=4 skipped=0 wakeups=7
FPS callback unregistered task=15421 generation=1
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
$ adb push target/tmpft7sn0kl/provider2.so /data/local/tmp/m5g.RuzEaNED/libfixture.so
target/tmpft7sn0kl/provider2.so: 1 file pushed, 0 skipped. 8.2 MB/s (3600 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5g.RuzEaNED/libfixture.so'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5g.RuzEaNED/libfixture.so'
009b8d720c6eeb2e19b1e43833f00f7923929103cd02c0b000629072b588de63  /data/local/tmp/m5g.RuzEaNED/libfixture.so
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5g.RuzEaNED/fps-overlay'
6e568deed51d8e613f4f04a907e9e839a35a034ff590babca964be936325150a  /data/local/tmp/m5g.RuzEaNED/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5g.RuzEaNED/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell '/data/local/tmp/m5g.RuzEaNED/fps-overlay --stats --verbose --hold-secs 2'
probe backend=full pid=21864 parentPoolStarts=0
probe backend=draw pid=21867 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: input: channel unavailable
fps-overlay 0.1.0 shimVersion=4 pid=21861 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15421 (children=Some([15421]) dumpsys_resumed=Some(15421) dumpsys_root=Some(15421))
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=1; waiting for first sample
event loop hold=2s input=false
live fps task=15421 fps=35 samples=1 avg=35 min=35 max=35
live fps task=15421 fps=34 samples=4 avg=35 min=34 max=35
loop done presented=3 skipped=0 wakeups=6
FPS callback unregistered task=15421 generation=1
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
$ adb push target/tmpft7sn0kl/provider1.so /data/local/tmp/m5g.RuzEaNED/libfixture.so
target/tmpft7sn0kl/provider1.so: 1 file pushed, 0 skipped. 3.5 MB/s (3600 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5g.RuzEaNED/libfixture.so'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5g.RuzEaNED/libfixture.so'
660b3d96a859aedb2b8f62dd2655887538c005719021d6a47da8e9d0a50cc143  /data/local/tmp/m5g.RuzEaNED/libfixture.so
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5g.RuzEaNED/fps-overlay'
6e568deed51d8e613f4f04a907e9e839a35a034ff590babca964be936325150a  /data/local/tmp/m5g.RuzEaNED/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m5g.RuzEaNED/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
exit=0
$ adb shell '/data/local/tmp/m5g.RuzEaNED/fps-overlay --stats --verbose --hold-secs 2'
probe backend=full pid=21943 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=21940 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15421 (children=Some([15421]) dumpsys_resumed=Some(15421) dumpsys_root=Some(15421))
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=2s input=true
live fps task=15421 fps=35 samples=1 avg=35 min=35 max=35
live fps task=15421 fps=33 samples=2 avg=34 min=33 max=35
live fps task=15421 fps=31 samples=3 avg=33 min=31 max=35
loop done presented=5 skipped=0 wakeups=8
FPS callback unregistered task=15421 generation=1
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
$ adb shell 'rm -f /data/local/tmp/m5g.RuzEaNED/libfixture.so'
exit=0
PASS same SDK, fingerprint and bundle; changed provider then rollback: full -> draw -> full
$ adb shell 'rm -f /data/local/tmp/m5g.RuzEaNED/fps-overlay /data/local/tmp/m5g.RuzEaNED/measure.sh /data/local/tmp/m5g.RuzEaNED/session.log /data/local/tmp/m5g.RuzEaNED/fps_overlay.sh /data/local/tmp/m5g.RuzEaNED/fps_overlay.log /data/local/tmp/m5g.RuzEaNED/state'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5g.RuzEaNED'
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

### Failure cases and cleanup

<details>
<summary>Transcript 33 · 621 lines</summary>

```text
$ python3 -B tests/m5d_device.py failures
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5d.XXXXXXXX'
/data/local/tmp/m5d.qBM4JkCp
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 1.7 MB/s (2407 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh
exit=0
TEST input
$ adb push target/tmphnh8p_as/input /data/local/tmp/m5d.qBM4JkCp/fps-overlay
target/tmphnh8p_as/input: 1 file pushed, 0 skipped. 60.2 MB/s (1113512 bytes in 0.018s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.qBM4JkCp/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.qBM4JkCp/fps-overlay'
ab8cc3119bd033a466e47bbe9d80b49c8585e3d2408a2d42c261f018b22ce815  /data/local/tmp/m5d.qBM4JkCp/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.qBM4JkCp/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.qBM4JkCp/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=22919 log=/data/local/tmp/m5d.qBM4JkCp/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --status'
running pid=22919 log=/data/local/tmp/m5d.qBM4JkCp/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: load: dlopen failed: cannot locate symbol "_ZN7android3gui16XindowInfoHandleC1Ev" referenced by "/data/local/tmp/m5d.qBM4JkCp/fps-overlay"...
live fps task=15421 fps=35 samples=4 avg=36 min=35 max=36
exit=0
$ adb shell 'cat /proc/22919/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#30543, id=30543, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=22919, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --log'
probe backend=full pid=22920 parentPoolStarts=0
probe backend=draw pid=22923 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: load: dlopen failed: cannot locate symbol "_ZN7android3gui16XindowInfoHandleC1Ev" referenced by "/data/local/tmp/m5d.qBM4JkCp/fps-overlay"...
fps-overlay 0.1.0 shimVersion=4 pid=22919 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15421 (children=Some([15421]) dumpsys_resumed=Some(15421) dumpsys_root=Some(15421))
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=15421 fps=36 samples=1 avg=36 min=36 max=36
live fps task=15421 fps=35 samples=4 avg=36 min=35 max=36
live fps task=15421 fps=36 samples=5 avg=36 min=35 max=36
live fps task=15421 fps=37 samples=6 avg=36 min=35 max=37
loop done presented=5 skipped=0 wakeups=9
FPS callback unregistered task=15421 generation=1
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
$ adb push target/tmphnh8p_as/service /data/local/tmp/m5d.qBM4JkCp/fps-overlay
target/tmphnh8p_as/service: 1 file pushed, 0 skipped. 169.0 MB/s (1113512 bytes in 0.006s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.qBM4JkCp/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.qBM4JkCp/fps-overlay'
520b01f355c54187e35e80ef675c14579df34151ac7061c77e058574450f8ff1  /data/local/tmp/m5d.qBM4JkCp/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.qBM4JkCp/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.qBM4JkCp/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=23089 log=/data/local/tmp/m5d.qBM4JkCp/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --status'
running pid=23089 log=/data/local/tmp/m5d.qBM4JkCp/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: input: channel unavailable
live fps task=15421 fps=35 samples=4 avg=37 min=35 max=38
exit=0
$ adb shell 'cat /proc/23089/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#30546, id=30546, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=23089, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --log'
probe backend=full pid=23090 parentPoolStarts=0
probe backend=draw pid=23093 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: input: channel unavailable
fps-overlay 0.1.0 shimVersion=4 pid=23089 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15421 (children=Some([15421]) dumpsys_resumed=Some(15421) dumpsys_root=Some(15421))
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=15421 fps=38 samples=1 avg=38 min=38 max=38
live fps task=15421 fps=37 samples=2 avg=38 min=37 max=38
live fps task=15421 fps=36 samples=3 avg=37 min=36 max=38
live fps task=15421 fps=35 samples=4 avg=37 min=35 max=38
loop done presented=6 skipped=0 wakeups=11
FPS callback unregistered task=15421 generation=1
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
$ adb push target/tmphnh8p_as/gui /data/local/tmp/m5d.qBM4JkCp/fps-overlay
target/tmphnh8p_as/gui: 1 file pushed, 0 skipped. 107.6 MB/s (1113512 bytes in 0.010s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.qBM4JkCp/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.qBM4JkCp/fps-overlay'
d3db2f1db9663940b432554f44ea8f288464cd1c21a9ca64732c020bf03662a9  /data/local/tmp/m5d.qBM4JkCp/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.qBM4JkCp/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.qBM4JkCp/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell '/data/local/tmp/m5d.qBM4JkCp/fps-overlay --synthetic --hold-secs 1'
graphics test unavailable: full probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.qBM4JkCp/fps-overlay"...; draw probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.qBM4JkCp/fps-overlay"...
exit=1
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=23247 log=/data/local/tmp/m5d.qBM4JkCp/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --status'
running pid=23247 log=/data/local/tmp/m5d.qBM4JkCp/fps_overlay.log
WARN terminal: full probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.qBM4JkCp/fps-overlay"...; draw probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.qBM4JkCp/fps-overlay"...
fps-overlay terminal pid=23247 binderPoolStarts=1
live fps task=15421 fps=35 samples=5 avg=35 min=35 max=35
exit=0
$ adb shell 'cat /proc/23247/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --log'
probe backend=full pid=23248 parentPoolStarts=0
probe backend=draw pid=23249 parentPoolStarts=0
WARN terminal: full probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.qBM4JkCp/fps-overlay"...; draw probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.qBM4JkCp/fps-overlay"...
fps-overlay terminal pid=23247 binderPoolStarts=1
stack listener registered epoch=1
live seed task=15421 (children=Some([15421]) dumpsys_resumed=Some(15421) dumpsys_root=Some(15421))
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=1; waiting for first sample
live fps task=15421 fps=35 samples=1 avg=35 min=35 max=35
live fps task=15421 fps=35 samples=2 avg=35 min=35 max=35
live fps task=15421 fps=35 samples=3 avg=35 min=35 max=35
live fps task=15421 fps=35 samples=4 avg=35 min=35 max=35
live fps task=15421 fps=35 samples=5 avg=35 min=35 max=35
live fps task=15421 fps=35 samples=6 avg=35 min=35 max=35
FPS callback unregistered task=15421 generation=1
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
$ adb push target/tmphnh8p_as/variant /data/local/tmp/m5d.qBM4JkCp/fps-overlay
target/tmphnh8p_as/variant: 1 file pushed, 0 skipped. 83.5 MB/s (1064360 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.qBM4JkCp/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.qBM4JkCp/fps-overlay'
6bea1c3b5147fac98b5c9b9f4aa240d9b8d57983b9f512c9d2c022d1059badc6  /data/local/tmp/m5d.qBM4JkCp/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.qBM4JkCp/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.qBM4JkCp/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=23404 log=/data/local/tmp/m5d.qBM4JkCp/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --status'
running pid=23404 log=/data/local/tmp/m5d.qBM4JkCp/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: entry: incompatible v4 table
live fps task=15421 fps=35 samples=3 avg=36 min=35 max=37
exit=0
$ adb shell 'cat /proc/23404/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#30548, id=30548, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=23404, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --log'
probe backend=full pid=23405 parentPoolStarts=0
probe backend=draw pid=23406 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: entry: incompatible v4 table
fps-overlay 0.1.0 shimVersion=4 pid=23404 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15421 (children=Some([15421]) dumpsys_resumed=Some(15421) dumpsys_root=Some(15421))
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=15421 fps=37 samples=1 avg=37 min=37 max=37
live fps task=15421 fps=36 samples=2 avg=37 min=36 max=37
live fps task=15421 fps=35 samples=3 avg=36 min=35 max=37
live fps task=15421 fps=36 samples=6 avg=36 min=35 max=37
loop done presented=5 skipped=0 wakeups=9
FPS callback unregistered task=15421 generation=1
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
$ adb push target/tmphnh8p_as/crash /data/local/tmp/m5d.qBM4JkCp/fps-overlay
target/tmphnh8p_as/crash: 1 file pushed, 0 skipped. 79.9 MB/s (1113512 bytes in 0.013s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.qBM4JkCp/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.qBM4JkCp/fps-overlay'
748e88ee000c94670ebf06b89560f5c86ae371df5d6d9ed450235abbd8e39ff5  /data/local/tmp/m5d.qBM4JkCp/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.qBM4JkCp/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.qBM4JkCp/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=23767 log=/data/local/tmp/m5d.qBM4JkCp/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --status'
running pid=23767 log=/data/local/tmp/m5d.qBM4JkCp/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: signal 5
live fps task=15416 fps=10 samples=2 avg=11 min=10 max=11
exit=0
$ adb shell 'cat /proc/23767/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#30584, id=30584, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=23767, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --log'
probe backend=full pid=23768 parentPoolStarts=0
probe backend=draw pid=23780 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: signal 5
fps-overlay 0.1.0 shimVersion=4 pid=23767 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15416 (children=Some([15416]) dumpsys_resumed=Some(15416) dumpsys_root=Some(15416))
live focus task=15416 (stats reset)
FPS callback registered task=15416 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=15416 fps=11 samples=1 avg=11 min=11 max=11
live fps task=15416 fps=10 samples=2 avg=11 min=10 max=11
live fps task=15416 fps=8 samples=3 avg=10 min=8 max=11
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=15416 generation=1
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
$ adb push target/tmphnh8p_as/timeout /data/local/tmp/m5d.qBM4JkCp/fps-overlay
target/tmphnh8p_as/timeout: 1 file pushed, 0 skipped. 117.2 MB/s (1113512 bytes in 0.009s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.qBM4JkCp/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.qBM4JkCp/fps-overlay'
a6c57a7c8760078f68dbf849c4727cb2cc52db2428c0a1f81177d29a3ec6860b  /data/local/tmp/m5d.qBM4JkCp/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.qBM4JkCp/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.qBM4JkCp/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --hold-secs 20 --verbose --state /data/local/tmp/m5d.qBM4JkCp/state'
started pid=23995 log=/data/local/tmp/m5d.qBM4JkCp/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --status'
running pid=23995 log=/data/local/tmp/m5d.qBM4JkCp/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --log'
probe backend=full pid=23996 parentPoolStarts=0
exit=0
$ adb shell 'ls -l /proc/23996/fd | grep fps_overlay.lock'
exit=1
$ adb shell 'dumpsys input | grep fps_probe_'
      0: name=fps_probe_23996, id=30592, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[-31,-31][-23,-23], ownerPid=23996, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000077a9fdac50, touchOcclusionMode=BLOCK_UNTRUSTED
    934: channelName='fps_probe_23996', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell '/data/local/tmp/m5d.qBM4JkCp/fps-overlay --terminal --hold-secs 1'
fps-overlay already running (lock held); exiting
exit=1
$ adb shell 'test ! -e /data/local/tmp/m5d.qBM4JkCp/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --status'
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
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=24099 log=/data/local/tmp/m5d.qBM4JkCp/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --status'
running pid=24099 log=/data/local/tmp/m5d.qBM4JkCp/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: timeout
live fps task=15416 fps=23 samples=1 avg=23 min=23 max=23
exit=0
$ adb shell 'cat /proc/24099/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#30595, id=30595, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=24099, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --log'
probe backend=full pid=24101 parentPoolStarts=0
probe backend=draw pid=24115 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: timeout
fps-overlay 0.1.0 shimVersion=4 pid=24099 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=15416 (children=Some([15416]) dumpsys_resumed=Some(15416) dumpsys_root=Some(15416))
live focus task=15416 (stats reset)
FPS callback registered task=15416 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=15416 fps=23 samples=1 avg=23 min=23 max=23
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=15416 generation=1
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
$ adb push target/tmphnh8p_as/present /data/local/tmp/m5d.qBM4JkCp/fps-overlay
target/tmphnh8p_as/present: 1 file pushed, 0 skipped. 161.4 MB/s (1113512 bytes in 0.007s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.qBM4JkCp/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.qBM4JkCp/fps-overlay'
b20e005961255557e697ea785c90c64a18e10c8aec1db7bdd147d0e372004558  /data/local/tmp/m5d.qBM4JkCp/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.qBM4JkCp/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.qBM4JkCp/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=24314 log=/data/local/tmp/m5d.qBM4JkCp/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --status'
running pid=24314 log=/data/local/tmp/m5d.qBM4JkCp/fps_overlay.log
backend=full abi=4
WARN terminal: first present: rc=-12
fps-overlay terminal pid=24314 binderPoolStarts=1
live fps task=15421 fps=36 samples=4 avg=48 min=36 max=68
exit=0
$ adb shell 'cat /proc/24314/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh --log'
probe backend=full pid=24315 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=24314 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
event loop hold=20s input=false
loop done presented=0 skipped=0 wakeups=0
WARN terminal: first present: rc=-12
fps-overlay terminal pid=24314 binderPoolStarts=1
stack listener registered epoch=1
live seed task=15421 (children=Some([15421]) dumpsys_resumed=Some(15421) dumpsys_root=Some(15421))
live focus task=15421 (stats reset)
FPS callback registered task=15421 generation=1; waiting for first sample
live fps task=15421 fps=68 samples=1 avg=68 min=68 max=68
live fps task=15421 fps=45 samples=2 avg=57 min=45 max=68
live fps task=15421 fps=42 samples=3 avg=52 min=42 max=68
live fps task=15421 fps=36 samples=4 avg=48 min=36 max=68
live fps task=15421 fps=36 samples=5 avg=46 min=36 max=68
FPS callback unregistered task=15421 generation=1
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
$ adb shell 'rm -f /data/local/tmp/m5d.qBM4JkCp/fps-overlay /data/local/tmp/m5d.qBM4JkCp/fps_overlay.sh /data/local/tmp/m5d.qBM4JkCp/fps_overlay.log /data/local/tmp/m5d.qBM4JkCp/state /data/local/tmp/m5d.qBM4JkCp/compat'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5d.qBM4JkCp'
exit=0
exit=unrecorded (runner session expired)
```

</details>

```text
$ PYTHONPATH=tests python3 -B -c 'from m5d_device import cleanup, shell
for cmd in ("id", "getenforce", "getprop ro.build.fingerprint", "getprop ro.build.version.sdk_full", "getconf PAGE_SIZE", "getconf CLK_TCK", "wm size", "wm density", "cmd window user-rotation", "dumpsys power | grep mWakefulness=", "settings get system screen_off_timeout"):
    shell(cmd)
cleanup()'
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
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
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'getconf CLK_TCK'
100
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
$ adb shell 'dumpsys power | grep mWakefulness='
  mWakefulness=Awake
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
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

<details>
<summary>Transcript 34 · 627 lines</summary>

```text
$ python3 -B tests/m5d_device.py failures
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'mktemp -d /data/local/tmp/m5d.XXXXXXXX'
/data/local/tmp/m5d.6sYqr5Hu
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 2.1 MB/s (2407 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh'
39e4135189a85a5969df1e409193b58c850bd4f3bc034996372b25c0b564a149  /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh
exit=0
TEST input
$ adb push target/tmpuf286chp/input /data/local/tmp/m5d.6sYqr5Hu/fps-overlay
target/tmpuf286chp/input: 1 file pushed, 0 skipped. 141.3 MB/s (1113512 bytes in 0.008s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.6sYqr5Hu/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.6sYqr5Hu/fps-overlay'
ab8cc3119bd033a466e47bbe9d80b49c8585e3d2408a2d42c261f018b22ce815  /data/local/tmp/m5d.6sYqr5Hu/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.6sYqr5Hu/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.6sYqr5Hu/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=4121 log=/data/local/tmp/m5d.6sYqr5Hu/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --status'
running pid=4121 log=/data/local/tmp/m5d.6sYqr5Hu/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: load: dlopen failed: cannot locate symbol "_ZN7android3gui16XindowInfoHandleC1Ev" referenced by "/data/local/tmp/m5d.6sYqr5Hu/fps-overlay"...
FPS callback registered task=6 generation=3; waiting for first sample
exit=0
$ adb shell 'cat /proc/4121/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#1958, id=1958, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=4121, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --log'
probe backend=full pid=4122 parentPoolStarts=0
probe backend=draw pid=4123 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: load: dlopen failed: cannot locate symbol "_ZN7android3gui16XindowInfoHandleC1Ev" referenced by "/data/local/tmp/m5d.6sYqr5Hu/fps-overlay"...
fps-overlay 0.1.0 shimVersion=4 pid=4121 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=6 (children=Some([6]) dumpsys_resumed=Some(6) dumpsys_root=Some(6))
live focus task=6 (stats reset)
FPS callback registered task=6 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=6 fps=9 samples=1 avg=9 min=9 max=9
FPS callback unregistered task=6 generation=1
live focus task=2 (stats reset)
FPS callback registered task=2 generation=2; waiting for first sample
live fps task=2 fps=120 samples=1 avg=120 min=120 max=120
live fps task=2 fps=109 samples=3 avg=116 min=109 max=120
FPS callback unregistered task=2 generation=2
live focus task=6 (stats reset)
FPS callback registered task=6 generation=3; waiting for first sample
live fps task=6 fps=15 samples=1 avg=15 min=15 max=15
loop done presented=7 skipped=0 wakeups=17
FPS callback unregistered task=6 generation=3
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
$ adb push target/tmpuf286chp/service /data/local/tmp/m5d.6sYqr5Hu/fps-overlay
target/tmpuf286chp/service: 1 file pushed, 0 skipped. 194.2 MB/s (1113512 bytes in 0.005s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.6sYqr5Hu/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.6sYqr5Hu/fps-overlay'
520b01f355c54187e35e80ef675c14579df34151ac7061c77e058574450f8ff1  /data/local/tmp/m5d.6sYqr5Hu/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.6sYqr5Hu/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.6sYqr5Hu/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=4425 log=/data/local/tmp/m5d.6sYqr5Hu/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --status'
running pid=4425 log=/data/local/tmp/m5d.6sYqr5Hu/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: input: channel unavailable
live fps task=6 fps=144 samples=3 avg=91 min=53 max=144
exit=0
$ adb shell 'cat /proc/4425/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#1995, id=1995, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=4425, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --log'
probe backend=full pid=4426 parentPoolStarts=0
probe backend=draw pid=4432 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: input: channel unavailable
fps-overlay 0.1.0 shimVersion=4 pid=4425 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=6 (children=Some([6]) dumpsys_resumed=Some(6) dumpsys_root=Some(6))
live focus task=6 (stats reset)
FPS callback registered task=6 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=6 fps=53 samples=1 avg=53 min=53 max=53
live fps task=6 fps=75 samples=2 avg=64 min=53 max=75
live fps task=6 fps=144 samples=3 avg=91 min=53 max=144
live fps task=6 fps=112 samples=5 avg=106 min=53 max=144
live fps task=6 fps=87 samples=6 avg=103 min=53 max=144
loop done presented=7 skipped=0 wakeups=12
FPS callback unregistered task=6 generation=1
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
$ adb push target/tmpuf286chp/gui /data/local/tmp/m5d.6sYqr5Hu/fps-overlay
target/tmpuf286chp/gui: 1 file pushed, 0 skipped. 112.1 MB/s (1113512 bytes in 0.009s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.6sYqr5Hu/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.6sYqr5Hu/fps-overlay'
d3db2f1db9663940b432554f44ea8f288464cd1c21a9ca64732c020bf03662a9  /data/local/tmp/m5d.6sYqr5Hu/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.6sYqr5Hu/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.6sYqr5Hu/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell '/data/local/tmp/m5d.6sYqr5Hu/fps-overlay --synthetic --hold-secs 1'
graphics test unavailable: full probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.6sYqr5Hu/fps-overlay"...; draw probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.6sYqr5Hu/fps-overlay"...
exit=1
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=4654 log=/data/local/tmp/m5d.6sYqr5Hu/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --status'
running pid=4654 log=/data/local/tmp/m5d.6sYqr5Hu/fps_overlay.log
WARN terminal: full probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.6sYqr5Hu/fps-overlay"...; draw probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.6sYqr5Hu/fps-overlay"...
fps-overlay terminal pid=4654 binderPoolStarts=1
live fps task=6 fps=31 samples=5 avg=31 min=31 max=32
exit=0
$ adb shell 'cat /proc/4654/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --log'
probe backend=full pid=4655 parentPoolStarts=0
probe backend=draw pid=4656 parentPoolStarts=0
WARN terminal: full probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.6sYqr5Hu/fps-overlay"...; draw probe: load: dlopen failed: cannot locate symbol "_ZN7android21SurfaceComposerClient13XreateSurfaceERKNS_7String8EjjiiRKNS_2spINS_7IBinderEEENS_3gui13LayerMetadataEPj" referenced by "/data/local/tmp/m5d.6sYqr5Hu/fps-overlay"...
fps-overlay terminal pid=4654 binderPoolStarts=1
stack listener registered epoch=1
live seed task=6 (children=Some([6]) dumpsys_resumed=Some(6) dumpsys_root=Some(6))
live focus task=6 (stats reset)
FPS callback registered task=6 generation=1; waiting for first sample
live fps task=6 fps=32 samples=1 avg=32 min=32 max=32
live fps task=6 fps=31 samples=2 avg=31 min=31 max=32
live fps task=6 fps=31 samples=3 avg=31 min=31 max=32
live fps task=6 fps=31 samples=4 avg=31 min=31 max=32
live fps task=6 fps=31 samples=5 avg=31 min=31 max=32
live fps task=6 fps=30 samples=6 avg=31 min=30 max=32
FPS callback unregistered task=6 generation=1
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
$ adb push target/tmpuf286chp/variant /data/local/tmp/m5d.6sYqr5Hu/fps-overlay
target/tmpuf286chp/variant: 1 file pushed, 0 skipped. 164.8 MB/s (1064360 bytes in 0.006s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.6sYqr5Hu/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.6sYqr5Hu/fps-overlay'
6bea1c3b5147fac98b5c9b9f4aa240d9b8d57983b9f512c9d2c022d1059badc6  /data/local/tmp/m5d.6sYqr5Hu/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.6sYqr5Hu/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.6sYqr5Hu/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=4863 log=/data/local/tmp/m5d.6sYqr5Hu/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --status'
running pid=4863 log=/data/local/tmp/m5d.6sYqr5Hu/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: entry: incompatible v4 table
live fps task=6 fps=31 samples=1 avg=31 min=31 max=31
exit=0
$ adb shell 'cat /proc/4863/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#1997, id=1997, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=4863, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --log'
probe backend=full pid=4864 parentPoolStarts=0
probe backend=draw pid=4866 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: entry: incompatible v4 table
fps-overlay 0.1.0 shimVersion=4 pid=4863 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=6 (children=Some([6]) dumpsys_resumed=Some(6) dumpsys_root=Some(6))
live focus task=6 (stats reset)
FPS callback registered task=6 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=6 fps=31 samples=1 avg=31 min=31 max=31
loop done presented=2 skipped=0 wakeups=6
FPS callback unregistered task=6 generation=1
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
$ adb push target/tmpuf286chp/crash /data/local/tmp/m5d.6sYqr5Hu/fps-overlay
target/tmpuf286chp/crash: 1 file pushed, 0 skipped. 143.9 MB/s (1113512 bytes in 0.007s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.6sYqr5Hu/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.6sYqr5Hu/fps-overlay'
748e88ee000c94670ebf06b89560f5c86ae371df5d6d9ed450235abbd8e39ff5  /data/local/tmp/m5d.6sYqr5Hu/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.6sYqr5Hu/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.6sYqr5Hu/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=5145 log=/data/local/tmp/m5d.6sYqr5Hu/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --status'
running pid=5145 log=/data/local/tmp/m5d.6sYqr5Hu/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: signal 5
live fps task=6 fps=22 samples=2 avg=23 min=22 max=23
exit=0
$ adb shell 'cat /proc/5145/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#2000, id=2000, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=5145, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --log'
probe backend=full pid=5146 parentPoolStarts=0
probe backend=draw pid=5158 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: signal 5
fps-overlay 0.1.0 shimVersion=4 pid=5145 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=6 (children=Some([6]) dumpsys_resumed=Some(6) dumpsys_root=Some(6))
live focus task=6 (stats reset)
FPS callback registered task=6 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=6 fps=23 samples=1 avg=23 min=23 max=23
live fps task=6 fps=22 samples=2 avg=23 min=22 max=23
live fps task=6 fps=23 samples=3 avg=23 min=22 max=23
loop done presented=4 skipped=0 wakeups=5
FPS callback unregistered task=6 generation=1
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
$ adb push target/tmpuf286chp/timeout /data/local/tmp/m5d.6sYqr5Hu/fps-overlay
target/tmpuf286chp/timeout: 1 file pushed, 0 skipped. 95.8 MB/s (1113512 bytes in 0.011s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.6sYqr5Hu/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.6sYqr5Hu/fps-overlay'
a6c57a7c8760078f68dbf849c4727cb2cc52db2428c0a1f81177d29a3ec6860b  /data/local/tmp/m5d.6sYqr5Hu/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.6sYqr5Hu/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.6sYqr5Hu/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --hold-secs 20 --verbose --state /data/local/tmp/m5d.6sYqr5Hu/state'
started pid=5548 log=/data/local/tmp/m5d.6sYqr5Hu/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --status'
running pid=5548 log=/data/local/tmp/m5d.6sYqr5Hu/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --log'
probe backend=full pid=5549 parentPoolStarts=0
exit=0
$ adb shell 'ls -l /proc/5549/fd | grep fps_overlay.lock'
exit=1
$ adb shell 'dumpsys input | grep fps_probe_'
      0: name=fps_probe_5549, id=2033, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[-31,-31][-23,-23], ownerPid=5549, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000078a8182f50, touchOcclusionMode=BLOCK_UNTRUSTED
    1051: channelName='fps_probe_5549', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell '/data/local/tmp/m5d.6sYqr5Hu/fps-overlay --terminal --hold-secs 1'
fps-overlay already running (lock held); exiting
exit=1
$ adb shell 'test ! -e /data/local/tmp/m5d.6sYqr5Hu/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --status'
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
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=5676 log=/data/local/tmp/m5d.6sYqr5Hu/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --status'
running pid=5676 log=/data/local/tmp/m5d.6sYqr5Hu/fps_overlay.log
backend=draw abi=4
WARN draw-only: full probe: timeout
live fps task=6 fps=31 samples=4 avg=31 min=30 max=31
exit=0
$ adb shell 'cat /proc/5676/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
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
      0: name=fps_overlay#2056, id=2056, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=5676, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --log'
probe backend=full pid=5685 parentPoolStarts=0
probe backend=draw pid=5739 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: full probe: timeout
fps-overlay 0.1.0 shimVersion=4 pid=5676 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stack listener registered epoch=1
live seed task=6 (children=Some([6]) dumpsys_resumed=Some(6) dumpsys_root=Some(6))
live focus task=6 (stats reset)
FPS callback registered task=6 generation=1; waiting for first sample
event loop hold=20s input=false
live fps task=6 fps=31 samples=1 avg=31 min=31 max=31
live fps task=6 fps=30 samples=3 avg=31 min=30 max=31
live fps task=6 fps=31 samples=4 avg=31 min=30 max=31
loop done presented=4 skipped=0 wakeups=9
FPS callback unregistered task=6 generation=1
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
$ adb push target/tmpuf286chp/present /data/local/tmp/m5d.6sYqr5Hu/fps-overlay
target/tmpuf286chp/present: 1 file pushed, 0 skipped. 138.3 MB/s (1113512 bytes in 0.008s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5d.6sYqr5Hu/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5d.6sYqr5Hu/fps-overlay'
b20e005961255557e697ea785c90c64a18e10c8aec1db7bdd147d0e372004558  /data/local/tmp/m5d.6sYqr5Hu/fps-overlay
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=1 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=false
exit=0
$ adb shell '/data/local/tmp/m5d.6sYqr5Hu/fps-overlay --help'
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=0
$ adb shell '/data/local/tmp/m5d.6sYqr5Hu/fps-overlay --bogus'
fps-overlay: unknown option: --bogus
usage: fps-overlay [--compat | --terminal | --experimental] [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --stress-runs N --verbose]
exit=2
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --hold-secs 20 --verbose --stats'
started pid=5963 log=/data/local/tmp/m5d.6sYqr5Hu/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --status'
running pid=5963 log=/data/local/tmp/m5d.6sYqr5Hu/fps_overlay.log
backend=full abi=4
WARN terminal: first present: rc=-12
fps-overlay terminal pid=5963 binderPoolStarts=1
live fps task=6 fps=31 samples=4 avg=30 min=30 max=31
exit=0
$ adb shell 'cat /proc/5963/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_probe_|fps_overlay"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh --log'
probe backend=full pid=5964 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=5963 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
event loop hold=20s input=false
loop done presented=0 skipped=0 wakeups=0
WARN terminal: first present: rc=-12
fps-overlay terminal pid=5963 binderPoolStarts=1
stack listener registered epoch=1
live seed task=6 (children=Some([6]) dumpsys_resumed=Some(6) dumpsys_root=Some(6))
live focus task=6 (stats reset)
FPS callback registered task=6 generation=1; waiting for first sample
live fps task=6 fps=30 samples=1 avg=30 min=30 max=30
live fps task=6 fps=30 samples=2 avg=30 min=30 max=30
live fps task=6 fps=30 samples=3 avg=30 min=30 max=30
live fps task=6 fps=31 samples=4 avg=30 min=30 max=31
live fps task=6 fps=31 samples=5 avg=30 min=30 max=31
FPS callback unregistered task=6 generation=1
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
$ adb shell 'rm -f /data/local/tmp/m5d.6sYqr5Hu/fps-overlay /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.sh /data/local/tmp/m5d.6sYqr5Hu/fps_overlay.log /data/local/tmp/m5d.6sYqr5Hu/state /data/local/tmp/m5d.6sYqr5Hu/compat'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5d.6sYqr5Hu'
exit=0
exit=0
```

</details>

### Final device state and rollback identity

```text
$ PYTHONPATH=tests python3 -B -c 'from m5d_device import cleanup, shell
for cmd in ("id", "getenforce", "getprop ro.build.fingerprint", "getprop ro.build.version.sdk_full", "getconf PAGE_SIZE", "getconf CLK_TCK", "wm size", "wm density", "cmd window user-rotation", "dumpsys power | grep mWakefulness=", "settings get system screen_off_timeout"):
    shell(cmd)
cleanup()'
$ adb shell id
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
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
$ adb shell 'getconf PAGE_SIZE'
4096
exit=0
$ adb shell 'getconf CLK_TCK'
100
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
$ adb shell 'dumpsys power | grep mWakefulness='
  mWakefulness=Awake
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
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

```text
$ sha256sum target/aarch64-linux-android/release/fps-overlay target/m5f-v4
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  target/aarch64-linux-android/release/fps-overlay
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  target/m5f-v4
exit=0
```
