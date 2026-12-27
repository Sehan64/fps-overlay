# First native overlay and device probes

[Test index](../testing.md) · [How to run the checks](../qualification.md)

The [sanitized transcripts](../testing.md#find-a-run) use labels for the phone
serial and incidental apps. Screenshot paths refer to the private archive.

These runs explain the choice of `setBuffer` over BLAST and the changes needed for OPPO. The early layout guesses and callback IDs apply only to the probes.

[Binder](#m1a-finding-the-fps-and-focus-methods) · [Surfaces](#m1b-why-the-first-native-surface-failed-2026-12-20) · [Input](#m1c-input-2026-12-21-pass-attach--ack--drag) · [Rendering](#m2-prep--step-1-2026-12-21-panicabort-gitignore-static-shapes-pass) ·
[Review fixes](#post-review-fix-round-2026-12-21-full-tree-review--on-device-confirmation--fixes) · [Live FPS](#m3-live-fps--task-integration-2026-12-21-pass-after-seed-parse-fixes) · [Packaging](#m4-parity-polish-scripts-readme-verification-2026-12-22) · [OPPO crash](#cross-oem-native-compatibility-2026-12-22-infinix-x6873--oppo-a6x-cph2819) ·
[Regressions](#review-fixes-and-device-regressions-2026-12-23)

## Pre-existing: platform libc++ ABI probe (2026-12-20)

Context: Infinix X6873, Android 16 SDK 36, `BP2A.250605.031.A3`, Termux clang
21.1.8; probe ran via `adb shell` as uid 2000. See the
[platform libc++ notes](../research/graphics.md#platform-libc).

```
$ for f in /system/lib64/libgui.so /system/lib64/libutils.so /system/lib64/libinput.so /system/lib64/libc++.so $PREFIX/lib/libc++_shared.so; do echo "== $f"; nm -D "$f" 2>/dev/null | awk '/__ndk1/{a++} /_ZNSt3__1/{b++} END{printf "  __ndk1=%d  std__1=%d\n", a+0, b+0}'; done
== /system/lib64/libgui.so
  __ndk1=0  std__1=59
== /system/lib64/libutils.so
  __ndk1=0  std__1=4
== /system/lib64/libinput.so
  __ndk1=0  std__1=63
== /system/lib64/libc++.so
  __ndk1=0  std__1=1052
== /data/data/com.termux/files/usr/lib/libc++_shared.so
  __ndk1=1909  std__1=0
```

```
$ adb push probe /data/local/tmp/abi_probe_platform_cxx
$ adb shell 'chmod 755 /data/local/tmp/abi_probe_platform_cxx; /data/local/tmp/abi_probe_platform_cxx; echo exit=$?; ls -l /data/local/tmp/abi_probe_platform_cxx'
len=11 str=hello world t=42
exit=0
-rwxr-xr-x 1 shell shell 47640 2026-12-20 21:16 /data/local/tmp/abi_probe_platform_cxx
```

Probe binary was removed afterward (`rm -f /data/local/tmp/abi_probe_platform_cxx`).

## M1a: finding the FPS and focus methods

Resolver source: `/data/data/com.termux/files/home/CodeFetcher/src/codefetcher.c`
(adapted in place, stripped to only the needed transaction code(s), scanning only
`/system/framework/framework.jar`, run once per overlay process start; no persistent
cache).

Preliminary offline check (2026-12-20, Termux uid, existing `codefetcher64` binary,
not yet the adapted resolver; wrapper prints `-> <stdout> (exit=<rc>)`, codefetcher
stdout is just the number):

```
$ cd /data/data/com.termux/files/home/CodeFetcher && while IFS=' ' read -r d m; do printf '%s %s -> ' "$d" "$m"; out=$(./build/codefetcher64 -j /system/framework/framework.jar -d "$d" "$m" 2>&1); rc=$?; printf '%s (exit=%d)\n' "$out" "$rc"; done <<'EOF'
android.view.IWindowManager registerTaskFpsCallback
android.view.IWindowManager unregisterTaskFpsCallback
android.app.IActivityTaskManager registerTaskStackListener
android.app.IActivityTaskManager unregisterTaskStackListener
EOF
android.view.IWindowManager registerTaskFpsCallback -> 138 (exit=0)
android.view.IWindowManager unregisterTaskFpsCallback -> 139 (exit=0)
android.app.IActivityTaskManager registerTaskStackListener -> 46 (exit=0)
android.app.IActivityTaskManager unregisterTaskStackListener -> 47 (exit=0)
```

Callback constants also resolved from the same single jar:

```
$ cd /data/data/com.termux/files/home/CodeFetcher && while IFS=' ' read -r d m; do printf '%s %s -> ' "$d" "$m"; out=$(./build/codefetcher64 -j /system/framework/framework.jar -d "$d" "$m" 2>&1); rc=$?; printf '%s (exit=%d)\n' "$out" "$rc"; done <<'EOF'
android.window.ITaskFpsCallback onFpsReported
android.app.ITaskStackListener onTaskFocusChanged
android.app.ITaskStackListener onTaskMovedToFront
EOF
android.window.ITaskFpsCallback onFpsReported -> 1 (exit=0)
android.app.ITaskStackListener onTaskFocusChanged -> 23 (exit=0)
android.app.ITaskStackListener onTaskMovedToFront -> 11 (exit=0)
```

These differ from the research snapshots (136/137 or 134/135, 45/46, 21), confirming
startup resolution is needed and only `framework.jar` is sufficient for this set.

Focus-seed method scan (2026-12-20, same existing `codefetcher64` binary; raw
wrapper output, exit codes included):

```
$ cd /data/data/com.termux/files/home/CodeFetcher && for m in getFocusedRootTaskInfo getTasks getFocusedRootTaskId; do printf 'android.app.IActivityTaskManager %s -> ' "$m"; out=$(./build/codefetcher64 -j /system/framework/framework.jar -d android.app.IActivityTaskManager "$m" 2>&1); rc=$?; printf '%s (exit=%d)\n' "$out" "$rc"; done
android.app.IActivityTaskManager getFocusedRootTaskInfo -> 31 (exit=0)
android.app.IActivityTaskManager getTasks -> 24 (exit=0)
android.app.IActivityTaskManager getFocusedRootTaskId -> codefetcher: android.app.IActivityTaskManager exists (/system/framework/framework.jar) but has no constant TRANSACTION_getFocusedRootTaskId (typo or minified/stripped constant) (exit=6)
```

Companion DEX string check for an int-only focused-task getter:

```
$ unzip -p /system/framework/framework.jar 'classes*.dex' 2>/dev/null | strings | grep -E '^TRANSACTION_(getFocused|getTop|.*Focused.*|.*TaskId.*)$' | sort -u
TRANSACTION_getTaskId
TRANSACTION_getTaskIdByPkgName
TRANSACTION_isFocused
TRANSACTION_onUpdateFocusedApp
TRANSACTION_setFocusedRootTask
TRANSACTION_setFocusedTask
TRANSACTION_setTaskId
```

Result: no `TRANSACTION_getFocusedRootTaskId`; `getFocusedRootTaskInfo` resolves
to code 31 (not 30) and returns a `RootTaskInfo` parcelable, so a raw-binder reply
parse must extract `taskId`. This initial scan checked only the method code.
The Java overlay could read `topActivity` directly. The native client needed a
parcel reader. The probe below records the raw reply.

### M1a step 1 (2026-12-20): stripped resolver built + device-verified

Source: `resolver/fps_resolve.c` (DEX parser + ZIP reader taken verbatim from
`CodeFetcher/src/codefetcher.c`; binder client, CLI, multi-path/BEx scan removed).
Scans only the given jar (default `/system/framework/framework.jar`), resolves
the 8 needed codes in one pass, prints `key=value` lines; unresolved entries
print `-1` (never uninitialized). Exit: 0 all resolved, 1 usage, 5 stub missing,
6 constant missing, 7 inconclusive/no-searchable-DEX. Intended use: run once per
overlay process start, populate in-memory constants table, never cache across
starts.

Device: Infinix X6873, Android 16 SDK 36, `BP2A.250605.031.A3`; commands run via
`adb shell` uid 2000 (`id` showed `uid=2000(shell)`, no `su`).

Build (host Termux, NDK r30 clang; only system NEEDED libs):

```
$ aarch64-linux-android24-clang -Wall -Wextra -Werror -O2 -o probes/fps_resolve resolver/fps_resolve.c -ldl -lz
build-exit=0
$ file probes/fps_resolve
probes/fps_resolve: ELF 64-bit LSB pie executable, ARM aarch64, dynamically linked, interpreter /system/bin/linker64, for Android 24, built by NDK r30
$ readelf -d probes/fps_resolve | grep -E 'NEEDED|RUNPATH|RPATH'
  NEEDED libdl.so / libz.so / libc.so   (no RUNPATH/RPATH)
```

Push + run as shell (default jar; stderr diag line, stdout table):

```
$ adb push probes/fps_resolve /data/local/tmp/fps_resolve   (exit=0)
$ adb shell 'chmod 755 /data/local/tmp/fps_resolve; id; /data/local/tmp/fps_resolve; echo exit=$?'
uid=2000(shell) ... context=u:r:shell:s0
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
```

Timing (identity + wall clock, still uid 2000):

```
$ adb shell 'time /data/local/tmp/fps_resolve /system/framework/framework.jar; echo exit=$?'
(same 8 codes) fps_resolve: rc=0 dex=6 stored=6 ... exit=0
    0m00.01s real     0m00.00s user     0m00.00s system
```

Negative path (missing jar; all codes `-1`, rc 7):

```
$ adb shell '/data/local/tmp/fps_resolve /nonexistent.jar; echo exit=$?'
win_register_fps=-1 ... cb_moved_to_front=-1
fps_resolve: rc=7 dex=0 stored=0 inflated=0 skipped_deflate=0 baddex=0 unreadable=1
exit=7
$ adb shell 'rm -f /data/local/tmp/fps_resolve; ls /data/local/tmp/fps_resolve'
ls: /data/local/tmp/fps_resolve: No such file or directory
```

Note: `--` stderr/stdout interleaving in the first shell invocation reflects
terminal buffering only. Verdict: framework.jar-only resolution confirmed on this
build; values match the earlier per-method `codefetcher64` probe. Live
register/callback + `getFocusedRootTaskInfo` parcel parse remain M1a step 2
(not done here).

### M1a step 2 (2026-12-20): live binder probe (raw output)

Probe: `probes/binder_probe.c` (links resolver object + platform
`/system/lib64/libbinder_ndk.so` copied to `build/full-lib/`; NDK stub lacks
`AServiceManager_getService`/`ABinderProcess_startThreadPool` symbols, declared
locally). Build: `aarch64-linux-android36-clang ... -lbinder_ndk -ldl -lz`,
exit=0, NEEDED only `libbinder_ndk/libdl/libz/libc`. Run as `adb shell` uid 2000.

Key measured facts (all runs):
- `AIBinder_prepareTransaction` on remote service binders fails `st=-38`
  (STATUS_INVALID_OPERATION) until `AIBinder_associateClass` with a class
  carrying the *service* descriptor (`android.app.IActivityTaskManager` /
  `android.view.IWindowManager`) — then `prepare` succeeds and writes the
  correct interface token. This matches the `android-binder` crate approach.
- `getFocusedRootTaskInfo` (code 31): statusHeader=0 ex=0; reply 4032 bytes.
  Ints start `[0]=1 [1]=1 [2]=0 [3]=0 [4]=1224 [5]=2176 [6]=1 [7]=14965 ...`
  and again `[42]=14965 [43]=10316`. Seed extraction used in probe: first
  value >1 occurring >=2x in first 48 ints → `14965`, matching
  `topDisplayFocusedRootTask=Task{a586af2 #14965 ... com.termux}`. The
  [current parser](../research/fps.md#finding-the-foreground-task) reads
  structured fields instead of looking for repeated integers.
- `registerTaskStackListener` (46) and `registerTaskFpsCallback` (138):
  `status=0 ex=0` (OK) with seed 14965. Invalid task 2147483647:
  `ex=-3 msg=no task with taskId: 2147483647` (IllegalArgument) — confirms
  code 138 hits the intended method.
- `onFpsReported`: cadence ~510 ms (min ~500, max ~530 in run 3); values vary
  by foreground task (Termux ~25-36, Settings ~59-66, launcher ~90.0).
  Initial reports can be `0.000`.
- `onTaskFocusChanged` (code 23): fired on switches, e.g.
  `task=14965 focused=0` then `task=15023 focused=1` (Settings), then
  `task=2 focused=1` (launcher/home); probe re-registered FPS on each switch
  (`unregister`+`register` both ex=0). Other stack codes (1,4,5,9,12,13,16,
  19,20,22,24) and `onTaskMovedToFront` (11) were consumed/ignored safely.
- Unregisters (139/47): `ex=0`. Process exit=0. Probe unregisters before exit;
  no manual cleanup needed on device beyond removing the binary.

Full raw run 3 (25 s observe window with Settings launch + HOME switch;
timestamps are CLOCK_MONOTONIC ms) is appended verbatim below.

<details>
<summary>Transcript 1 · 234 lines</summary>

~~~text
[probe] codes winReg=138 winUnreg=139 atmReg=46 atmUnreg=47 atmFoc=31 cbFps=1 cbFocus=23 cbFront=11
[probe] binder thread pool started
[probe] atm=0xb4000078b1f0fe50 win=0xb4000078b1f0f400
[probe] associate atm=1 win=1
[probe] getFocused statusHeader=0 ex=0 msg=
[probe] getFocused reply pos=4 size=4032 avail=4028
[probe] getFocused ints: [0]=1 [1]=1 [2]=0 [3]=0 [4]=1224 [5]=2176 [6]=1 [7]=14965 [8]=1 [9]=40 [10]=7274595 [11]=3014765 [12]=6619252 [13]=7143538 [14]=7864437 [15]=6488111 [16]=7143535 [17]=7602222 [18]=7471205 [19]=7667821 [20]=3014776 [21]=7340129 [22]=3014768 [23]=6619220 [24]=7143538 [25]=7864437 [26]=6488129 [27]=6881396 [28]=6881398 [29]=7929972 [30]=0 [31]=1 [32]=1 [33]=0 [34]=0 [35]=1224 [36]=2176 [37]=1 [38]=0 [39]=1 [40]=23 [41]=0 [42]=14965 [43]=10316 [44]=0 [45]=1 [46]=1 [47]=26 [48]=1919184481 [49]=778332527 [50]=1702129257 [51]=1630434414 [52]=1869182051 [53]=1095577198 [54]=20041 [55]=0 [56]=-1 [57]=-1 [58]=271581184 [59]=0 [60]=10 [61]=778923875 [62]=1836213620 [63]=30837
[probe] getFocused rc=0 seedCandidate=14965
[probe] cb fps=0xb400007971f11e20 stack=0xb400007971f12570
[probe] registerTaskStackListener status=0 ex=0 msg=
[probe] registerTaskStackListener ex=0 ok=1
[probe] registerStack rc=0
[probe] registerTaskFpsCallback(seed) status=0 ex=0 msg=
[probe] registerTaskFpsCallback(seed) ex=0 ok=1
[probe] registerFps rc=0
[cb] onFpsReported fps=31.391 read=0 t=51520117
[cb] onFpsReported fps=31.296 read=0 t=51520630
[cb] onFpsReported fps=30.443 read=0 t=51521138
[cb] onFpsReported fps=27.337 read=0 t=51521639
[cb] onFpsReported fps=25.455 read=0 t=51522148
[cb] onFpsReported fps=26.157 read=0 t=51522684
[cb] onFpsReported fps=26.405 read=0 t=51523207
[cb] onFpsReported fps=26.584 read=0 t=51523727
[cb] onFpsReported fps=26.332 read=0 t=51524237
[cb] onFpsReported fps=25.845 read=0 t=51524745
[cb] onFpsReported fps=25.260 read=0 t=51525245
[cb] onFpsReported fps=25.030 read=0 t=51525759
[cb] onFpsReported fps=25.908 read=0 t=51526265
[cb] onFpsReported fps=31.014 read=0 t=51526778
[cb] onFpsReported fps=36.620 read=0 t=51527299
[cb] onFpsReported fps=42.577 read=0 t=51527809
[cb] stackCb code=9 (ignored)
[cb] stackCb code=19 (ignored)
[cb] stackCb code=9 (ignored)
[cb] stackCb code=12 (ignored)
[cb] stackCb code=12 (ignored)
[cb] onTaskMovedToFront (payload not parsed) t=51528194
[cb] stackCb code=20 (ignored)
[cb] stackCb code=22 (ignored)
[cb] stackCb code=20 (ignored)
[cb] stackCb code=5 (ignored)
[cb] stackCb code=24 (ignored)
[cb] onTaskFocusChanged task=14965 focused=0 read=0/0 t=51528211
[cb] onTaskFocusChanged task=15023 focused=1 read=0/0 t=51528211
[cb] stackCb code=12 (ignored)
[cb] stackCb code=13 (ignored)
[cb] stackCb code=1 (ignored)
[cb] onFpsReported fps=44.642 read=0 t=51528319
[probe] focus switch 14965 -> 15023; re-register fps
[probe] unregisterTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] unregisterTaskFpsCallback(switch) ex=0 ok=1
[probe] registerTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] registerTaskFpsCallback(switch) ex=0 ok=1
[cb] onFpsReported fps=66.463 read=0 t=51528827
[cb] onFpsReported fps=59.090 read=0 t=51529338
[cb] onTaskMovedToFront (payload not parsed) t=51529438
[cb] stackCb code=20 (ignored)
[cb] onTaskFocusChanged task=15023 focused=0 read=0/0 t=51529454
[cb] onTaskFocusChanged task=2 focused=1 read=0/0 t=51529455
[cb] stackCb code=4 (ignored)
[cb] stackCb code=16 (ignored)
[cb] stackCb code=1 (ignored)
[probe] focus switch 15023 -> 2; re-register fps
[probe] unregisterTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] unregisterTaskFpsCallback(switch) ex=0 ok=1
[probe] registerTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] registerTaskFpsCallback(switch) ex=0 ok=1
[cb] onFpsReported fps=60.028 read=0 t=51529838
[cb] stackCb code=16 (ignored)
[cb] onFpsReported fps=90.044 read=0 t=51530385
[cb] onFpsReported fps=90.042 read=0 t=51530920
[cb] onFpsReported fps=90.075 read=0 t=51531430
[cb] onTaskMovedToFront (payload not parsed) t=51531804
[cb] stackCb code=20 (ignored)
[cb] stackCb code=4 (ignored)
[cb] onTaskFocusChanged task=2 focused=0 read=0/0 t=51531849
[cb] onTaskFocusChanged task=14985 focused=1 read=0/0 t=51531850
[cb] stackCb code=1 (ignored)
[cb] onFpsReported fps=72.076 read=0 t=51531938
[probe] focus switch 2 -> 14985; re-register fps
[probe] unregisterTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] unregisterTaskFpsCallback(switch) ex=0 ok=1
[probe] registerTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] registerTaskFpsCallback(switch) ex=0 ok=1
[cb] stackCb code=12 (ignored)
[cb] stackCb code=12 (ignored)
[cb] stackCb code=12 (ignored)
[cb] stackCb code=12 (ignored)
[cb] onFpsReported fps=16.991 read=0 t=51532449
[cb] stackCb code=12 (ignored)
[cb] stackCb code=12 (ignored)
[cb] onTaskMovedToFront (payload not parsed) t=51532855
[cb] stackCb code=20 (ignored)
[cb] onFpsReported fps=53.056 read=0 t=51532952
[cb] onTaskFocusChanged task=14985 focused=0 read=0/0 t=51532996
[cb] onTaskFocusChanged task=2 focused=1 read=0/0 t=51532997
[cb] stackCb code=16 (ignored)
[cb] stackCb code=16 (ignored)
[cb] stackCb code=16 (ignored)
[cb] stackCb code=16 (ignored)
[cb] stackCb code=16 (ignored)
[cb] stackCb code=16 (ignored)
[cb] stackCb code=16 (ignored)
[cb] stackCb code=16 (ignored)
[probe] focus switch 14985 -> 2; re-register fps
[probe] unregisterTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] unregisterTaskFpsCallback(switch) ex=0 ok=1
[probe] registerTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] registerTaskFpsCallback(switch) ex=0 ok=1
[cb] onFpsReported fps=98.764 read=0 t=51533455
[cb] stackCb code=16 (ignored)
[cb] stackCb code=1 (ignored)
[cb] onTaskMovedToFront (payload not parsed) t=51533808
[cb] stackCb code=20 (ignored)
[cb] stackCb code=4 (ignored)
[cb] onTaskFocusChanged task=2 focused=0 read=0/0 t=51533828
[cb] onTaskFocusChanged task=14985 focused=1 read=0/0 t=51533829
[cb] stackCb code=12 (ignored)
[cb] stackCb code=12 (ignored)
[cb] stackCb code=12 (ignored)
[cb] stackCb code=12 (ignored)
[cb] stackCb code=1 (ignored)
[cb] onFpsReported fps=76.659 read=0 t=51533964
[probe] focus switch 2 -> 14985; re-register fps
[probe] unregisterTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] unregisterTaskFpsCallback(switch) ex=0 ok=1
[probe] registerTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] registerTaskFpsCallback(switch) ex=0 ok=1
[cb] stackCb code=12 (ignored)
[cb] stackCb code=12 (ignored)
[cb] onFpsReported fps=95.476 read=0 t=51534477
[cb] onTaskMovedToFront (payload not parsed) t=51534657
[cb] stackCb code=20 (ignored)
[cb] onTaskFocusChanged task=14985 focused=0 read=0/0 t=51534818
[cb] onTaskFocusChanged task=2 focused=1 read=0/0 t=51534819
[cb] stackCb code=16 (ignored)
[cb] stackCb code=16 (ignored)
[cb] stackCb code=16 (ignored)
[cb] onFpsReported fps=80.053 read=0 t=51534978
[probe] focus switch 14985 -> 2; re-register fps
[probe] unregisterTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] unregisterTaskFpsCallback(switch) ex=0 ok=1
[probe] registerTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] registerTaskFpsCallback(switch) ex=0 ok=1
[cb] onFpsReported fps=73.712 read=0 t=51535491
[cb] stackCb code=1 (ignored)
[cb] stackCb code=12 (ignored)
[cb] stackCb code=12 (ignored)
[cb] onFpsReported fps=86.645 read=0 t=51536001
[cb] onTaskMovedToFront (payload not parsed) t=51536377
[cb] stackCb code=20 (ignored)
[cb] stackCb code=4 (ignored)
[cb] onTaskFocusChanged task=2 focused=0 read=0/0 t=51536387
[cb] onTaskFocusChanged task=14985 focused=1 read=0/0 t=51536387
[probe] focus switch 2 -> 14985; re-register fps
[probe] unregisterTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] unregisterTaskFpsCallback(switch) ex=0 ok=1
[probe] registerTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] registerTaskFpsCallback(switch) ex=0 ok=1
[cb] stackCb code=12 (ignored)
[cb] stackCb code=12 (ignored)
[cb] stackCb code=1 (ignored)
[cb] onFpsReported fps=71.503 read=0 t=51536502
[cb] stackCb code=12 (ignored)
[cb] stackCb code=12 (ignored)
[cb] onFpsReported fps=97.203 read=0 t=51537036
[cb] onFpsReported fps=75.516 read=0 t=51537550
[cb] onFpsReported fps=68.097 read=0 t=51538062
[cb] stackCb code=12 (ignored)
[cb] onFpsReported fps=69.366 read=0 t=51538576
[cb] onFpsReported fps=60.050 read=0 t=51539078
[cb] onFpsReported fps=60.047 read=0 t=51539580
[cb] onTaskMovedToFront (payload not parsed) t=51539777
[cb] stackCb code=20 (ignored)
[cb] onTaskFocusChanged task=14985 focused=0 read=0/0 t=51539899
[cb] onTaskFocusChanged task=2 focused=1 read=0/0 t=51539899
[probe] focus switch 14985 -> 2; re-register fps
[probe] unregisterTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] unregisterTaskFpsCallback(switch) ex=0 ok=1
[probe] registerTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] registerTaskFpsCallback(switch) ex=0 ok=1
[cb] onFpsReported fps=90.053 read=0 t=51540086
[cb] stackCb code=16 (ignored)
[cb] onFpsReported fps=54.027 read=0 t=51540605
[cb] stackCb code=1 (ignored)
[cb] onFpsReported fps=59.345 read=0 t=51541107
[cb] onFpsReported fps=46.472 read=0 t=51541630
[cb] onFpsReported fps=15.007 read=0 t=51542151
[cb] onFpsReported fps=90.032 read=0 t=51542691
[cb] onTaskMovedToFront (payload not parsed) t=51542782
[cb] stackCb code=20 (ignored)
[cb] stackCb code=4 (ignored)
[cb] onTaskFocusChanged task=2 focused=0 read=0/0 t=51542799
[cb] onTaskFocusChanged task=14985 focused=1 read=0/0 t=51542800
[probe] focus switch 2 -> 14985; re-register fps
[probe] unregisterTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] unregisterTaskFpsCallback(switch) ex=0 ok=1
[probe] registerTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] registerTaskFpsCallback(switch) ex=0 ok=1
[cb] onTaskMovedToFront (payload not parsed) t=51542931
[cb] stackCb code=20 (ignored)
[cb] stackCb code=1 (ignored)
[cb] onTaskFocusChanged task=14985 focused=0 read=0/0 t=51543020
[cb] onTaskFocusChanged task=2 focused=1 read=0/0 t=51543022
[probe] focus switch 14985 -> 2; re-register fps
[probe] unregisterTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] unregisterTaskFpsCallback(switch) ex=0 ok=1
[probe] registerTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] registerTaskFpsCallback(switch) ex=0 ok=1
[cb] onFpsReported fps=87.890 read=0 t=51543195
[cb] onFpsReported fps=90.038 read=0 t=51543706
[cb] onFpsReported fps=90.044 read=0 t=51544217
[cb] stackCb code=16 (ignored)
[cb] onFpsReported fps=54.024 read=0 t=51544724
[cb] stackCb code=1 (ignored)
[cb] stackCb code=20 (ignored)
[cb] onTaskFocusChanged task=2 focused=0 read=0/0 t=51545167
[cb] onTaskFocusChanged task=14965 focused=1 read=0/0 t=51545167
[cb] onFpsReported fps=51.103 read=0 t=51545225
[probe] focus switch 2 -> 14965; re-register fps
[probe] unregisterTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] unregisterTaskFpsCallback(switch) ex=0 ok=1
[probe] registerTaskFpsCallback(switch) status=0 ex=0 msg=
[probe] registerTaskFpsCallback(switch) ex=0 ok=1
[probe] observe done fpsCount=50 last=51.102886 focusCount=22 unk=72 front=10
[probe] unregisterTaskFpsCallback status=0 ex=0 msg=
[probe] unregisterTaskFpsCallback ex=0 ok=1
[probe] unregisterTaskStackListener status=0 ex=0 msg=
[probe] unregisterTaskStackListener ex=0 ok=1
[probe] registerTaskFpsCallback(invalid) status=0 ex=-3 msg=no task with taskId: 2147483647
[probe] registerTaskFpsCallback(invalid) ex=-3 ok=0
[probe] invalidTask rc=-3 (expect ex=-3 IllegalArgument)
[probe] DONE sec=25
exit=0
~~~

</details>

## M1b: why the first native surface failed (2026-12-20)

The client linked and created a surface, but none of the three attempts drew
pixels. The next experiment used Android headers to match the device layout.

### Setup (measured)

- Device: Infinix X6873, Android 16 SDK 36, `BP2A.250605.031.A3`, 1224x2720,
  density override 356. Run as `adb shell` uid 2000, no `su`.
- Local AOSP headers fetched (googlesource `android16-release`): gui/ui/binder
  headers in `cache/aosp/` + `third_party/aosp-headers/` copy. `aidl` exists on
  host (`$PREFIX/bin/aidl`); no on-device `/system/bin/aidl`.
- libc++: Termux `__config_site` copied to
  `third_party/libcxx-aosp/override/` with `_LIBCPP_ABI_NAMESPACE __1`
  (namespace override only).
- Pulled system libs to `build/full-lib/`: `libgui, libc++, libutils, libui,
  libbinder, libnativewindow, libbinder_ndk`.
- Build: Termux `clang++ 21.1.8 -std=c++17 -nostdlib++`, link via direct
  `ld.lld` with driver-equivalent args (removes Termux RUNPATH).
  `readelf -d`: NEEDED only system libs, **no RUNPATH/RPATH**, no `__ndk1`
  undefined symbols. Header closure via `clang++ -M` recorded.
- On-device sizes: `sizeof(std::string)=24`, `sizeof(std::vector<int>)=24`,
  `sizeof(sp<Surface>)=8`, `sizeof(String8)=16` (real `{char*;size_t}`),
  `sizeof(gui::LayerMetadata)=48` (vptr+40B map; 40B crashed). String/vector
  smoke test passed on device (`len=32`, vec sum ok).

### Approach 1: minimal hand-written declarations (FAILED)

`probes/minimal_surface.cpp`: minimal `sp<T>`/`String8`/`LayerMetadata`/
`SurfaceComposerClient`/`Surface`/`SurfaceControl`/`BLASTBufferQueue` decls
verified against libgui demangled signatures; opaque oversized buffers.
Progression of measured failures (each fixed, then next):
1. `sp<ProcessState>` temporary decStrong-abort → static hold. Binder pool +
   `getDefault()` client then succeeded.
2. `createSurface` pointer-tag abort → `String8` uninitialized opaque →
   real 16B layout zero-init. Then `LayerMetadata` 40B→48B (Parcelable vptr).
   Parent container created (`layerId=1`).
3. Child creation `sp<IBinder>` temp dtor SIGSEGV (tombstone_21,
   `decStrong` null+0xc) → heap-leaked handle sp. Child created
   (`layerId=418xx`).
4. `BLASTBufferQueue` ctor + sp wrap SIGBUS (heap overflow: opaque too small
   for real object) → oversized 64KiB + raw-pointer use (no sp wrap).
   `update()` succeeded; `getSurface(true)` then **hung >10s** despite
   started pool and early show-transaction. BLAST abandoned for spike.
5. Non-BLAST fallback: `SurfaceControl::createSurface()` + transaction
   `apply st=0` succeeded, but `Surface::lock` returned `-22` (EINVAL,
   0x0 buffer) even after `updateDefaultBufferSize(500,125)`; then
   `ANativeWindow_setBuffersGeometry` SIGSEGV in libgui
   (`hook_queueBuffer_DEPRECATED`, tombstone_28) — my minimal `Surface`
   vtable ordering does not match ANativeWindow prefix, and object sizes
   are guessed. Process exited; layers destroyed by SF on handle drop.

Screenshot `probes/ms_final.png` shows no red rect (drawing never succeeded);
`dumpsys SurfaceFlinger` showed no `fps_overlay` layer after exit (expected:
handles dropped). Device binary/log removed after capture.

### What changed after the failed run

The linker selected platform libc++ (`__1`) with no RUNPATH. The next build
replaced the guessed layouts with AOSP headers and generated AIDL bindings.
The device measured 24 bytes each for `std::string` and `std::vector<int>`.

### M1b Stage A (2026-12-21): effect layer + setColor — PASS (core path)

Stage A used `setColor` on an effect layer, without a buffer, BLAST or a
`Surface`. Stage B added drawing to a real `Surface*`.

Headers (all `android16-release`, vendored in `third_party/aosp-headers/` +
generated in `third_party/aidl-gen/`): frameworks/native gui/binder/ui/ftl/
math/nativewindow/nativebase, system/core libutils/libcutils/libbase,
system/logging liblog, hardware/libhardware, hardware/interfaces graphics
common/bufferqueue AIDL, bionic fdsan. `aidl` present on host
(`$PREFIX/bin/aidl`; cpp backend for gui, ndk backend for HAL parcelables,
`--structured --stability=vintf` for vintf types). Closure compiles clean
with NDK36 clang++ (`-std=c++20`, syntax exit 0). Remaining stubs flagged:
`com_android_graphics_libgui_flags.h` (all-zero), HIDL bufferqueue interfaces,
`IWindowInfos*`, `BorderSettings`, `DropInputMode`, `FocusRequest`,
`TrustedOverlay`, `TouchOcclusionMode`, `StalledTransactionInfo`,
`InputApplicationInfo` — none exercised by Stage A.
Libc++: Termux `__config_site` with `_LIBCPP_ABI_NAMESPACE __1` override
(`third_party/libcxx-aosp/override/`); measured `string=24, vector=24,
String8=8, LayerMetadata=48` with `static_assert`s on string/vector passing.

Build: `aarch64-linux-android36-clang++ -std=c++20 ... -c`, link
`-Lbuild/full-lib -lgui -lbinder -lutils -lui -lnativewindow -lc++`
(NDK36 sysroot libc/libm/libdl). `readelf -d`: system NEEDED only, no
RUNPATH, 0 `__ndk1` undefined symbols.

Run (uid 2000, no su; binder pool started first):
```
[stageA] sizeof(string)=24 sizeof(vector<int>)=24 sizeof(String8)=8 sizeof(gui::LayerMetadata)=48
[stageA] pid=4033 uid=2000
[stageA] binder thread pool started
[stageA] client=0xb400007ce8ed7490
[stageA] layer=0xb400007c18ed63d0 id=47819
[stageA] apply st=0
[stageA] PASS visible red rect; holding 25s
```
Without crop the effect layer filled the screen (screenshot
`probes/stageA_nocrop.png`, dumpsys `bounds={-50000..50000}`). With
`setCrop(0,0,500,125)`: screenshot `probes/stageA.png` pixels (1224x2720):
inside (42,302),(200,360),(538,360),(200,423) all `(255,0,0)`; outside
(545,360),(200,428),(35,360),(200,295) dark. Dumpsys:
```
Layer [47819] fps_overlay_stageA#47819
  visible reason= color{< 1, 0, 0, 1 >}
  bounds={40,300,425,540} toDisplayTransform={ tx=40.0000 ty=300.0000 }
```
Note bounds height/width swapped-looking (425x540 vs crop 500x125) is SF
internal active-buffer accounting for effect layers; on-screen rect is
exactly 500x125 at (40,300) per pixels. Process exited cleanly; device
binary/logs removed; layer gone from dumpsys after exit.
Verdict: core SurfaceComposerClient/SurfaceControl/Transaction path with
real headers worked as shell. This test used no application buffer.

### M1b Stage B (2026-12-21): BLAST buffered drawing — INTERMITTENT, not strictly passing

The headers used 10 libgui flags.
Device `aconfig_flags.pb` (parsed protobuf) lists all 11 shipped
libgui flags `is_enabled=0` at runtime, but compile-time C++ values are baked
into `libgui.so`: binary exports `ConsumerBase::getSurface/setMaxBufferCount`,
`detachBuffer(GraphicBuffer)`, `BLASTBufferQueue::setFrameRate`,
`onSlotCountChanged`, `BnProducerListener::needsAttachNotify` ->
`WB_CONSUMER_BASE_OWNS_BQ=1, WB_PLATFORM_API_IMPROVEMENTS=1, BQ_SETFRAMERATE=1`
proven. `BUFFER_RELEASE_CHANNEL`: symbols present in libgui + BBQ size
3888->3936 when on -> set 1. `WB_UNLIMITED_SLOTS`: Surface 8248->1104 when on
(vector slots) — symbol `onSlotCountChanged` exists but size/crash evidence
contradicts; left 0. `BQ_CONSUMER_ATTACH_CALLBACK=1, BQ_EXTENDEDALLOCATE=1`
set from symbols (no size change).

Runs (`probes/stageB_blast.cpp`, parent+child BLAST, `sp::make`, update,
getSurface(false), 60 frames C++ lock/unlock, RGBA byte order):
- Run A (flags WB_*+BRC=1, unlimited=0, no BQ attach/ext): 60/60 frames OK,
  move apply OK, clean exit. Screenshots: mid-hold reddish (234,51,35)
  = red phase color-managed (wrong byte label at capture time); moved-hold
  pixels at new position were wallpaper/transition (screenshot raced exit).
- Intermittent crashes in other runs (same source, flag variants):
  tombstone_31 `decStrong` null in ConsumerBase::onFrameAvailable (queue path);
  tombstone_01 `incWeakRequireWeak` abort in acquireNextBufferLocked;
  tombstone_02/03/04 SIGSEGV `decStrong` null in
  `makeReleaseBufferCallbackThunk` via TransactionCompletedListener on a
  binder thread. `debuggerd` needs root (shell got `root is required`).
- NDK `ANativeWindow_lock` returns -38 (ENOSYS) on BLAST Surface; C++ lock works.
  First-lock -38 also seen intermittently on C++ path (retries added).
- Byte order: buffer is RGBA_8888 (`fmt=1, stride=512`); LE words
  0xFF0000FF=red, 0xFFFF0000=blue (initial probe labels were swapped).

Verdict: BLAST path draws frames but is NOT strict-pass (intermittent
release-callback crashes; strict last-frame/moved screenshots not obtained
in-hold). The third approach used a
self-allocated `GraphicBuffer`/`AHardwareBuffer` + `Transaction::setBuffer`
(bypasses BLASTBufferQueue/Surface/BufferQueue producer entirely).
Device binaries and logs were removed after capture;
screenshots kept in `probes/stageB_*.png`.

### M1b Stage B classification (2026-12-21): mid-loop crashes 15/20

Probe gained SIGSEGV/SIGABRT handler (`_Unwind_Backtrace`+`dladdr`, stderr)
and phase markers (1=loop, 2=hold, 3=move, 4=teardown). 20 runs, 12s timeout:
- **15 crashed, all phase=1 (during draw loop)**: 9x SIGSEGV + 6x SIGABRT.
  5 clean (grep counted 7x "60 frames" incl. partial logs; headers show 15).
- Crash sites: `RefBase::decStrong` null via `ConsumerBase::onFrameAvailable`
  <- `queueBuffer` <- `Surface::unlockAndPost` (main thread), and via
  `TransactionCompletedListener` on binder thread. No phase 2/3/4 crashes.
- Flag variants (5 runs each): `BUFFER_RELEASE_CHANNEL=0` -> 1 clean/4 crash;
  `WB_UNLIMITED_SLOTS=1` -> 0 clean/5 crash+. Neither fixes; current flags
  restored. The crashes happened before teardown. Possible causes included
  layout or flag differences and BLAST object lifetime.
- Approach 3 signature verified in vendored headers + device libgui:
  `Transaction::setBuffer(sp<SurfaceControl>, sp<GraphicBuffer>,
  optional<sp<Fence>>, optional<uint64_t>, producerId,
  function<void(ReleaseCallbackId, sp<Fence>, optional<uint32_t>)>, nsecs_t)`
  — no ExternalTexture/renderengine types needed. `GraphicBuffer(w,h,fmt,
  USAGE_SW_WRITE_OFTEN|HW_COMPOSER...)` + `lock/unlock` exist in libui.
  Release callback: plain `std::function` setting `atomic<bool>` free flag,
  rotating three buffers. The next test used 60 frames, a layer move and
  screenshots.
- `debuggerd` requires root on this device; in-probe handler used instead.
  Device binary/logs removed after runs.

### M1b Approach 3 (2026-12-21): setBuffer — STRICT PASS

Headers in use: NDK r30 libc++ headers
(`sysroot/usr/include/c++/v1`, clang 21.0.0) with
`third_party/libcxx-aosp/ndk-override/__config_site`
(`_LIBCPP_ABI_NAMESPACE __1`, version 1, hardening 2 — identical to Termux
override except provenance) + vendored AOSP gui/ui closure. Measured:
`function=48, optional<int>=8, string=24, vector=24, unordered_map=40`
(`static_assert`s pass). Link: system NEEDED only, no RUNPATH, 0 `__ndk1`.

Design: single `eFXSurfaceBufferState` layer (no parent/child),
`setPosition` directly; 3x `GraphicBuffer(500x125, RGBA_8888,
SW_WRITE_OFTEN|HW_COMPOSER|HW_TEXTURE)` each `initCheck=0`, `stride=512`
(used, not width); write only when atomic free flag set, else skip frame;
release callback is minimal `std::function` capturing only buffer index
(no sp/wp). NDK drawing not needed (GraphicBuffer::lock/unlock CPU path).

Results:
- 20 runs x 60 frames: **20/20 loop-done, 0 crashes** (timeout 124 during
  hold sleeps expected; no `[crash]` lines). Skipped=0 every run.
- Full run: blue hold `(0,0,255)` inside rect at (40,300), dark outside;
  after parent-equivalent single-layer move to (400,600): blue at new rect,
  old position dark. Dumpsys in-hold:
  `visible reason=buffer... frame=60`, `bounds={40,300,425,540}` (SF active
  accounting; on-screen rect exact 500x125), `tx=40 ty=300`, uid 2000.
  Screenshots: `probes/a3_blue.png`, `probes/a3_moved.png`.
- Clean exit; layer removed after exit (dumpsys count 0). Device cleaned.

Direct buffer submission passed both the repeated drawing and movement
checks. The shim could position a single layer without a BLAST queue.

The early focus probe ignored `focused=0` to avoid a flicker. The
[current implementation](../research/fps.md#finding-the-foreground-task)
clears the reading on focus loss. The first FPS report can be `0.000`;
the statistics exclude it.

### M1e Rotation (2026-12-21): PASS with no fix (single layer)

Blue Approach-3 layer at logical (40,300), 500x125. `cmd window user-rotation lock 1`
(orientation 0->1, screenshot 2720x1224): blue rect still at screenshot
(42,302)-(539,424) = logical (40,300) in landscape; dumpsys SF
`bounds={40,300,425,540} tx=40 ty=300` unchanged; input transform becomes
`ROT_270` and touchableRegion remaps by SF. No layer transform needed:
SurfaceFlinger applies display rotation to the layer automatically.
Screenshot: `probes/m1e_land.png`. Restore to portrait via `free`+`lock 0`
did not take effect in-session (device left landscape-locked; sensor/free
timing, unrelated to layer). Verdict: **v1 ships with rotation for free**
for single-layer setBuffer path; drag coordinates in M1c must use SF logical
coords (input transform handles mapping).

### M1f SIGKILL (2026-12-21): layer+input vanish, no stale entries

Fresh probe pid 26255 held blue layer (input entry
`name=fps_overlay_a3#50966 ownerPid=26255 ownerUid=2000`). `kill -9 26255`
(exit 0): within 2s `dumpsys SurfaceFlinger | grep -c fps_overlay_a3` = 0 and
`dumpsys input | grep -c fps_overlay_a3` = 0; screenshot shows no blue rect.
Binder death cleans up both. No stale layer/input persists. (This probe has
NO_INPUT_CHANNEL; with real input channel in M1c, re-verify input entry
cleanup similarly.) Screenshot: `probes/m1f_postkill.png`.

### M1c Input (2026-12-21): PASS (attach + ack + drag)

Stubs replaced with REAL generated headers first: fetched AIDL sources from
`libs/gui/android/gui/` (TouchOcclusionMode, InputApplicationInfo,
DropInputMode, BorderSettings, FocusRequest, TrustedOverlay,
StalledTransactionInfo, IWindowInfos*, DisplayInfo, WindowInfo,
WindowInfosUpdate) and generated with host `aidl` (cpp backend) into
`third_party/aidl-gen/android/gui/`, replacing hand stubs.
`TouchOcclusionMode`: BLOCK_UNTRUSTED=0, USE_OPACITY=1, ALLOW=2.
`InputApplicationInfo` real layout (48B): token@8, name@16, int64
dispatchingTimeoutMillis@40 (matches libgui disasm).

LAYOUT SKEW FOUND+FIXED: first attach showed dumpsys input
`ownerPid=2000, ownerUid=-1, touchOcclusionMode=<pid>` — device libgui
`WindowInfo::writeToParcel` reads an extra bool at offset 288 before
touchOcclusionMode@292 (vendor field; AOSP header has it @288). Added
`bool vendorExtra288` pad in vendored WindowInfo.h (sizeof stays 432;
touchOccl 292, ownerPid 296, ownerUid 300, packageName 304 — all verified
vs libgui load offsets). After fix dumpsys input:
`name=fps_overlay ownerPid=<pid> ownerUid=2000 touchOcclusionMode=BLOCK_UNTRUSTED
touchableRegion=[40,300][540,425] inputConfig=NOT_FOCUSABLE alpha=1 globalScale=1`.

Channel: generated BpInputFlinger (cpp) + InputChannelCore; compiled with
`-fno-rtti` (platform libbinder has no typeinfo). `createInputChannel("fps_overlay")`
ok, fd=23, token set. Attach via `Transaction::setInputWindowInfo`.

Wire parser (measured on Infinix): one pointer gives a 328-byte MOTION packet.
The 8-byte header and 176-byte fixed body put the pointer at byte 184.
Within the pointer, properties start at +0, the MSB-first axis mask at +8
and packed values at +16. Axis `a` uses bit `63-a`.
X=axis0,Y=axis1 from values[0..1] (200,360 start verified). Ack FINISHED
24B every seq promptly; no ANR/timeout over multiple drags.

Drag evidence: bot swipe (200,360)->(600,650): DOWN/MOVE x60 correct coords,
UP final pos=(440.0,590.0) = start(40,300)+(400,290) exact; dumpsys SF
tx=440 ty=590; screenshot blue at new rect, dark at old/outside
(`probes/m1c_after.png`). Also 5 manual user drags all moved=1.
Clean SIGTERM exit (removeInputChannel called); post-exit dumpsys input/SF
counts 0. Device binary/log removed.
The input probe passed.

### Fixtures (2026-12-21): golden MOTION packets saved

`tests/fixtures/motion_down.bin` (DOWN 200,360), `motion_move_mid.bin`
(MOVE 393.6,500.36), `motion_up.bin` (UP 600,650) — 328B raw fd captures from
M1c probe during bot swipe, pulled verbatim. Manifest + measured layout
(176B fixed part, MSB-first axis bits) in [the fixture notes](../../tests/fixtures/README.md).
See the [Android 16 comparison](../research/input.md#android-16). Python re-parse of all three files
matches manifest exactly (pressure 1.0 DOWN/MOVE, 0.0 UP).

### M1e follow-up + M1f-with-input (2026-12-21)

**Display-size query (shim)**: `SurfaceComposerClient::getPhysicalDisplayIds ->
getPhysicalDisplayToken -> getDisplayState` gives logical size + orientation.
Probe refreshes at startup and on every touch DOWN; clamp uses queried size
(startup landscape: `2720x1224 orientation=1`).

**Landscape drag**: packet coords are PHYSICAL panel space. Swipe logical
(200,360) arrived as (864,200) = (PW-360, 200) with PW=1224. Conversion
physical->logical by orientation (0:(x,y) 1:(y,PW-x) 2:(PW-x,PH-y) 3:(PH-y,x))
implemented in probe; after fix DOWN logical (200,360), UP final
(439.2,589.4) ~= expected (440,590); screenshot blue at new rect, dark at
old/outside (`probes/m1e_land_drag.png`). Production must convert + re-query
size on DOWN/focus changes (position clamped in logical space).

**M1f with input attached**: pre-kill SF layer + 1 input entry present;
`kill -9` -> within 2s SF count 0 AND input count 0, no blue in screenshot
(`probes/m1f_input_postkill.png`). Binder death cleans input channel too.

**Restore**: `cmd window user-rotation free` + `accelerometer_rotation=1`
(auto-rotate on). Orientation follows sensor (device currently sideways ->
landscape); `lock 0` verified portrait available. Left on free/auto.

### M0 integration (2026-12-21): PASS

The first build used `Cargo.toml` without external crates,
`src/main.rs` (version/uid/display via shim), `shim/fps_shim.{h,cpp}` +
`shim/preinclude.h` (C ABI: version, ensure-pool-once, pool-starts counter,
display_size via getDisplayState), `build.rs` (compiles shim with NDK36
clang++ -fno-rtti -nostdinc++ + NDK libc++ headers with __1 override
(`third_party/libcxx-aosp/ndk-override/`), archives libfps_shim.a, links
platform libs from `build/full-lib/`), `.cargo/config.toml` (linker =
`build/cc-ndk` wrapper created by `scripts/build.sh`: NDK clang++
-nostdlib++ -Lbuild/full-lib FIRST so -lc++ = platform copy; no Termux
RUNPATH injection), `scripts/{build,run_adb,device_run}.sh`.

Build gate (scripts/build.sh, exit 0):
```
== readelf -d target/aarch64-linux-android/release/fps-overlay
  NEEDED libgui.so / libbinder.so / libutils.so / libc++.so / libdl.so / libc.so
readelf gate PASS   (platform libc++.so present; no libc++_shared.so; no RUNPATH/RPATH)
```
Notes: linker drops unused libinput/libui/libnativewindow/libm (--as-needed);
shim compile needs `<ui/DisplayState.h>` + `-fno-rtti` for generated Bp code
typeinfo (platform libbinder is no-RTTI).

Device run (`adb shell` uid 2000, exit 0):
```
fps-overlay M0 shimVersion=1 pid=11025 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
running: M0 skeleton ok
```
Pool started exactly once despite double-call (std::once_flag in shim;
shim ProcessState == libbinder_ndk singleton — Rust binder FFI must reuse
fpsi_ensure_binder_pool, never start a second pool).
`cargo test` 1 passed (shim_version_positive). Device binary removed after.
Verdict: M0 PASS. Next: M1d render probe, then M2 (screen off/on + soak in M2).

### Rotation transform + fixtures + fonts (2026-12-21)

- Landscape fixtures saved (`tests/fixtures/landscape_*.bin`, 328B each).
  Python verification: packet raw transform (0,1,-1,0,0,1224) applied to
  physical coords reproduces logical swipe coords exactly for DOWN/MOVE/UP.
- Probe conversion switched from orientation table to packet raw transform
  (body+136). Landscape drag exact again (UP (439.2,589.4)); portrait
  identity-transform regression ok. Display query retained for clamping.
- Shim: `setThreadPoolMaxThreadCount(2)` before startThreadPool (M0 rebuild
  + device run still starts=1, gate PASS). POLLHUP clean-exit added to probe
  poll loop (code path; live HUP not triggered — server-side close untestable
  from shell without killing inputflinger).
- Fonts DECIDED: fontdue 0.9.5 vendored (`cargo vendor`, 8 crates/4.4MB,
  `.cargo/config.toml` source replacement); `cargo build --offline` + gate +
  device run PASS. tiny-skia out.
- Device restored: user-rotation free + accelerometer_rotation=1 (auto;
  orientation follows sensor — currently sideways=landscape; lock 0 verified).

### Reverse-landscape + fingerprint degrade (2026-12-21)

- Orientation 3 (`lock 3`): fixtures `reverse_*.bin` captured; raw transform
  (0,-1,1,0,2720,0) reproduces logical coords exactly (python-verified);
  drag UP (439.2,589.4), blue verified (`probes/reverse_land.png`). No code
  change vs orientation 1 — packet-transform path handles 0/1/3 measured.
- Fingerprint degrade in probe: `FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1`
  -> WARN log, draw-only hold (blue at 40,300, frame=111), dumpsys input
  count 0, SF layer NO_INPUT_CHANNEL (`probes/fp_degrade.png`). Matched
  fingerprint path unchanged. This test forced the prototype's draw-only
  path. See [current selection rules](../research/compatibility.md#runtime-selection).
- Device restored free/auto (orientation follows sensor).

## M2 prep + step 1 (2026-12-21): panic=abort, gitignore, static shapes PASS

Build settings:

- `Cargo.toml [profile.release] panic = "abort"` — no unwinding through C
  frames from binder-thread callbacks into Rust; logger records, process
  exits, SF cleans layer (M1f-verified). Rebuild + device run PASS.
- `.gitignore`: `/build/full-lib/`, `/cache/`, `/target/`, `/build/cc-ndk`
  (device libs never committed; vendored crates + AOSP headers stay committable).
  `scripts/build.sh` pulls libs at build time and FAILS LOUDLY (missing list +
  attach-device hint) if absent — no silent stale copies.

M2 step 1 (static pill/circle from Rust):
- Shim C ABI extended: `fpsi_layer_create/present/move/destroy` (single
  BUFFER_STATE layer, 3 GraphicBuffers, atomic free flags, setBuffer tx).
  Rust `src/render.rs`: hand analytic-AA SDF circle/pill, premultiplied
  output. Unit tests 4/4 PASS (corners transparent, centers exact BG).
- Circle (125x125 @40,300): screenshot center (102,362)=(45,45,45) exact;
  buffer corners show background (187,188,190) — no dark fringe
  (`probes/m2_circle.png`).
- Pill (500x125): center/edges (45,45,45); TL corner background-clean;
  outside pixels bg (`probes/m2_pill.png`). On-screen extents exactly
  500x125 (right-mid x538 in, x545 out; bottom y423 in, y430 out).
- Both: presented=1, clean exit, readelf gate PASS, device binary removed.
Verdict: M2 step 1 PASS (shapes). Text/glyphs (fontdue) still to do in M1d/M2;
drag/clamp/state next (step 2), then CLI/signals/tests (3), screen-off/soak/
composition/game (4). M3 FPS/focus reuses pool-once guard.

### M1d text completion (2026-12-21): PASS

- fontdue text (Roboto-Regular.ttf, Java search order; weight matches since
  Java loads the same Regular file for num). Sizes from density 2.225:
  numPx=38, labelPx=18, cell=125. Glyph heights logged: h0=29, hH=13.
- Baselines (Java formulas): label ink rows identical ours vs Java (94-106
  in 125px cell); digit ink height identical (y50-76, h27 both, ours="60",
  Java=live digits). Whole-crop pixel-diff (scripts/pixel_diff.py) is
  dominated by differing digit content/background between captures
  (mean 11.1, 10.4% >16) — structural ink metrics are the valid comparison.
- Half-up formatter `fmt_fps`: decimal (v*10).round()/10 (ties away from
  zero = Java HALF_UP), integer f32::round (= Math.round for positives).
  Unit tests PASS incl. 59.25->"59.3" (Rust {:.1} would give 59.2).
- Fallback: no font -> WARN + shapes only (code path; device font present).
- Screenshots: probes/m1d_circle_text.png, m1d_java.png, m1d_ours60.png,
  m1d_pill_text.png. Device cleaned.
The font and text checks passed.

### Density + centering + retry + model (2026-12-21)

- Density: production source is now `wm density` at startup (prefer
  "Override density" 356 -> 2.225, logged `source=wm-override`); fallback
  2.225 only on parse failure. Parser unit-tested (override/physical/garbage).
  Sizes computed from density (cell=round(56d), num=round(17d), label=round(8d),
  slop=round(8d)) — no hardcoded 2.225 in size math.
- Horizontal centering (Java advance-width centering): ink centers in 125px
  cell — JAVA "47" x43-82 c62.5; OURS "47" x42-82 c62.0 (dy50-76 both, n333 vs
  n325); OURS "119" c62.0, "N/A" c63.0, "--" c62.5, "60" c62.5. All within
  0.5px of cell center 62.5. (Java "119"/"N/A" not directly capturable — Java
  shows live appm values only; same-string "47" + advance theory covers it.)
  Java digits OCR'd from capture via PIL Roboto templates ("47", IoU .63/.79).
- Skip-retry: shim release callback writes wake pipe; Rust hold loop polls
  wake fd and retries pending frames immediately (deadline-based hold;
  iteration-counted hold spun out in <3s once wake bytes flowed — fixed).
  Stress burst `--stress-frames 60`: presented=60 skipped=56, clean exit.
  POLLHUP on input fd breaks loop cleanly (probe; live HUP untested).
- Pure model (`src/model.rs`): drag/slop/clamp/state with host unit tests
  (slop boundary 17.9/18.0 + diagonal, clamp edges, tap-no-save, atomic
  state roundtrip+overwrite, no temp linger). 12/12 tests pass.
- Pill cells 1-3 text drawn via same draw_cell (centers (i+0.5)*size);
  cell0 verified vs Java; cells 1-3 use identical code path.

### M2 step 2 drag/state (2026-12-21): PASS

Wiring: shim input open/attach (generated BpInputFlinger compiled into shim,
-fno-rtti); Rust input::parse_motion (packet raw transform, MSB-first axis bits);
model::Model pure logic; event loop polls input fd + wake eventfd, acks every
packet immediately (POLLOUT retry), coalesces MOVE to one pos tx per wake-up,
re-queries display size on DOWN, clamps logical, saves state on drag end only
with --state (atomic temp+rename). Fingerprint degrade in Rust main.
- Portrait swipe (200,360)->(600,650): exact final (440,590), state saved.
- Landscape swipe: exact (440.8,590.6) tx, blue verified. Portrait identity
  regression ok.
- Tap inside: state unchanged, 0 moves. Off-screen swipe: clamp exact
  (724,2595) for pill in 1224x2720, state saved.
- Restart with --state: restores (416,1833) exactly. Corrupt file: default
  (40,300) + log, no failure.
- Stress final-wins: 60 presented (32 skips), finalColor=blue, screenshot
  center (0,0,255) — last frame on screen, not stale.
- Idle: event-loop wakeups=0 over hold (poll timeout returns not counted);
  skip count logged as health metric (normal runs skipped=0; burst=32-56).
- Pill cells 1-3 vs Java --stats capture: AVG/MIN/MAX label ink x-ranges and
  y394-406 identical (centers within 0.5px); cell0 FPS ours x88-117 c102.5
  (Java cell0 contaminated by live digits in window). Screenshots:
  probes/m2_pill_stats.png, probes/java_stats.png.
- Wake design: eventfd (nonblocking, cannot fill; shim writes u64 ignore
  EAGAIN), poll -1 when idle/no pending in production path (hold-capped in
  tests), 50ms only while pending. POLLHUP clean-break wired (live HUP
  untested — server-side close not forceable from shell).
- Tests: 17/17 cargo test (parser golden portrait/landscape/reverse + ack,
  model slop/clamp/state, fmt half-up, wm density, render shapes).
Verdict: M2 step 2 PASS. Next: step 3 CLI/signals formalization, then step 4
(screen off/on, soak + VmRSS/PSS baseline, DEVICE composition, real game).

### M2 step 3 CLI/signals (2026-12-21): PASS

- Signals: handler only sets atomic STOP + writes wake eventfd (async-signal-
  safe, no shim calls). SIGPIPE ignored (process survives kill -PIPE verified),
  SIGHUP = SIGTERM path (verified clean exit, layer gone). Ordered teardown:
  input close (removeInputChannel) -> layer destroy -> state save on signal.
- Single instance: flock(NB) on /data/local/tmp/fps_overlay.lock held for
  lifetime (OS releases on SIGKILL). Second instance exits 1 with
  "already running (lock held)" (verified; first unaffected).
- CLI exit-2 parity (verified on device + unit tests): missing value,
  non-numeric, unknown option, missing-arg-at-EOL all exit 2 with usage;
  negative --x/--y accepted then clamped (pos=(0,0)); --help exits 0.
  Bad --state dir: WARN + continue (save failure logged, drag-end + exit).
- Log bounded: per-move prints removed; only start/state/errors/ summaries.
- POLLHUP host test: socketpair peer-close poll test passes (revents POLLHUP);
  live HUP path code-reviewed (loop breaks to ordered teardown).
- Resource baselines (10s idle, circle @40,300):
  Java: VmRSS 155100 kB, PSS 84319 kB, Threads 15, CPU 71 ticks (0.71s);
  Ours: VmRSS 29028 kB, PSS 20196 kB, Threads 3, CPU 10 ticks (0.10s).
  ~5.3x RSS / 4.2x PSS advantage, 3 vs 15 threads.
- Tests: 19/19 (CLI edges, POLLHUP socketpair, density, parser fixtures,
  model, fmt, render). Build gate PASS. Device cleaned, rotation free.
The CLI and signal checks passed.

### M2 step 4 (2026-12-21): lock ownership fix + realistic soak + game A/B + screen off/on: PASS (2 fixes)

Lock ownership (device-verified bug + fix): under `su` umask 022, the
`mode(0o666)` create-time mode is masked to 0644 root-owned, so a later
shell launch failed `Permission denied (os error 13)` (exit 1). Fix in
`src/main.rs`: explicit `fchmod(fd, 0o666)` after open (umask-independent;
a root launch self-heals a pre-existing 0644 root lock; best-effort for a
non-owner) plus a PermissionDenied-specific error naming the `su` remedy.
After fix: root launch turned `-rw-r--r-- root` (644) into `-rw-rw-rw-
root` (666) and the following shell launch succeeded; SIGKILL (kill -9)
relaunch also succeeded immediately (lock released by OS).

Soak (realistic, 2 Hz synthetic): `fps-overlay --mode pill --synthetic
--decimal --hold-secs 660` detached on device over Fall Buddies gameplay,
per-minute `/proc` sampling (`probes/step4_soak_main.log` full raw log).
Final overlay log: `loop done presented=1306 skipped=0 wakeups=136`
(660 s; ~1320 ticks expected), log size 391 bytes, SF/input counts 0
after exit. Steady-state S1->S8 (after the S0->S1 settle drop in RSS/PSS,
29.8 MB -> ~10.5 MB / 20.6 MB -> ~1.85 MB, no growth thereafter):
RSS 10876->10444 kB, PSS 2039->1814 kB, open_fds=24 constant, threads
3->4 (binder pool thread spawned on demand) then constant. CPU steady
~0.8-1.2% (utime+stime ticks). Voluntary context switches ~460-600/min
at 120 redraws/min — above redraw rate: root cause was the main-loop
poll timeout capped at 250 ms (4 spurious wakeups/s) plus `-1` winning
`min()` for `--hold-secs 0 --synthetic` (latent stall). Fixed with exact
`poll_timeout_ms(pending, ms_to_deadline, ms_to_tick)` + unit test
(20/20 tests); re-verified on device: `--hold-secs 0 --synthetic`
presented 44 frames in 22 s, voluntary switches ~119/20 s (~3/frame:
tick poll + release wakeup + synchronous apply, scaling with redraws).
Note: the in-log `wakeups=` counter only counts poll>0 returns and
undercounts synthetic timeout ticks; use `/proc` switches as the measure.

Game impact (Fall Buddies, `dumpsys gfxinfo` reports 0 frames for Unity;
measured via SurfaceFlinger BLAST layer frame counter, poll-and-sum over
20 iterations, tolerant of surface recreation): menu scene A/B —
overlay OFF: 1203 frames / 21.16 s, game composition DEVICE; overlay ON
(pill synthetic): 1206 frames / 21.23 s, overlay DEVICE + game DEVICE.
Delta within noise (±0.3%): overlay does not change game frame rate and
does not force CLIENT fallback when the game is DEVICE-capable. Caveat:
during an actual race both game and overlay showed CLIENT (earlier
sample); no clean race A/B was captured (race ended), so race-scene
CLIENT is attributed to the game layer's own requirements (scaled BLAST
buffer) following display policy, not proven overlay-caused.
Screenshots: `probes/step4_soak_drag.png` (pill over live race, drag
exact (439.2,599.4)), `probes/step4_screen_after_wake.png`.

Edges + screen: status-bar pull-down and left-edge swipes did not move
the overlay (tx stayed 40,300); mid-soak drag over the game exact.
Screen off/on (`cmd power sleep` -> `mWakefulness=Asleep`, wakeup ->
`Awake`, deviceLocked=0): overlay frame advanced 6 -> 29 across the
cycle, presented resumed, final `presented=33 skipped=0`, clean
SIGTERM exit; screenshot shows pill presenting over the game menu after
wake. No keyguard block (shell wakeup; credential unlock not exercised).

Verdict: M2 step 4 PASS with the two fixes above (lock fchmod, exact
poll timeout). Resource caveat from step 3 stands: these are synthetic-
2 Hz numbers. The later M3 runs measure resources with live FPS.

## Post-review fix round (2026-12-21): full-tree review + on-device confirmation + fixes

The review covered Rust, native interfaces and security. Each high or medium
priority finding was checked on the device before the fix. The reviewed
binary matched the device installation (SHA-256 `62a2bba0…9e8`). The
checks were repeated after the fixes.

### Correction to the wakeup results

The earlier soak and game tests passed on the 50 ms retry timer. Their
logs showed `wakeups=0` because `eventfd` rejected `2048|1048576` with
`EINVAL`. The second value set `__O_SYNC` instead of `EFD_CLOEXEC`. The
probe below confirmed the correct combination was `2048|524288`.

### Pre-fix on-device confirmation (exact commands + key output)

```
$ adb shell 'getprop ro.build.fingerprint; wm density; sha256sum /data/local/tmp/fps-overlay'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
Physical density: 480 / Override density: 356
62a2bba0755b1852100a2f857d29b71154ca07c3a115edacb14b202cdef8e9e8  /data/local/tmp/fps-overlay

$ eventfd_probe (NDK36-clang, run as shell on device)
O_NONBLOCK=2048 O_CLOEXEC=524288 EFD_NONBLOCK=2048 EFD_CLOEXEC=524288 EFD_SEMAPHORE=1
correct: 2048|524288                   flags=526336 fd=3 errno=0 (Success)
code: 2048|1048576                     flags=1050624 fd=-1 errno=22 (Invalid argument)

$ /data/local/tmp/fps-overlay --stats        -> "unknown option: --stats", rc=2
$ /data/local/tmp/fps-overlay --color        -> rc=2     (--no-label -> rc=2)
$ /data/local/tmp/fps-overlay --text -h      -> usage printed, rc=0  (value swallowed)
$ /data/local/tmp/fps-overlay --hold-secs 18446744073709551615
  thread 'main' panicked at src/main.rs:390:49: overflow when adding duration to instant
  rc=134 Aborted
$ /data/local/tmp/fps-overlay --x nan --y 10 --hold-secs 1
  mode=circle buffer=125x125 pos=(NaN,10) ... exiting cleanly pos=(NaN,10)  rc=0
$ (state file "nan 10") --state … --hold-secs 1
  state loaded (NaN,10) ... pos=(NaN,10) ... exiting cleanly pos=(NaN,10)  rc=0
  (state file afterwards still "nan 10": hold-expiry exit did not save)

$ fps_overlay.sh --x 222 --y 333 --state /data/local/tmp/fps_fwd.state   (launcher)
  mode=circle buffer=125x125 pos=(40,300)        <- args dropped, defaults used
  event loop hold=15s                              <- self-terminates ~15s
  loop done presented=1 skipped=0 wakeups=0
  ls fps_fwd.state -> No such file or directory

$ wm density 300; fps-overlay --hold-secs 1     (then restored: wm density 356)
  density=1.875 source=wm-override
  font=… numPx=32 labelPx=15                     <- text follows density
  mode=circle buffer=125x125                     <- buffer does NOT (105 expected)

$ python3 scripts/pixel_diff.py probes/m2_circle.png probes/m2_circle.png 0 0 125 125
  IndexError: tuple index out of range (pixel_diff.py:23)   exit 1

$ fps_resolve_test /system/framework/framework.jar   (fresh NDK build, on device)
  win_register_fps=138 … cb_moved_to_front=11   (all 8 codes, rc=0, dex=6 stored=6)
  (pulled framework.jar: 6 dex entries, all single v039, file_size==entry size
   -> resolver multi-dex base bug latent on this jar, not triggered)
```

Not reproduced pre-fix on device: shim UAF (15 present→SIGTERM cycles, all
rc=0 clean, no tombstone — race is code-evident, trigger needs >150ms release
latency); first-present give-up (screen-off `mWakefulness=Dozing` run:
`presented=1 skipped=0` — SF accepts buffers while dozing here); multi-touch
exact jump (root evdev injection produced two saves / `(259.25,415.25)` —
anomalous, but raw-axis scaling/interpolation muddies exact values).

### Fixes applied to the prototype

`src/main.rs` (spec CLI `--stats/--color/--no-label`, finite-number and
bounded-hold parsing, help as flag token, density-derived geometry,
correct eventfd + failure WARN, attach-failure draw-only, fatal-present →
teardown, first-present retry via `pending`, stress `STOP` check +
`presented=0` guard, redraw-suppression key, active-pointer touch handling,
drain-until-EAGAIN, `n<8` guard, single-send seqpacket ack with
EAGAIN/EINTR-only retry, logged move/poll errors, wake-fd clear+close,
save-on-every-teardown, `O_NOFOLLOW`+symlink-refusing lock);
`src/model.rs` (active pointer, non-finite clamp/state guards,
`create_new`+pid temp mode 0600); `src/input.rs` (multi-pointer resolve by
id/index, non-finite reject); `src/render.rs` (glyph cache);
`shim/fps_shim.cpp/.h` (`shared_ptr<FpsBufferState>` callback capture,
present `len_words` check (ABI v2), arg validation, `catch(...)` containment,
device-measured `static_assert`s, ownership/threading docs);
`resolver/fps_resolve.c` (dex-base/file_size bounds, ULEB overflow reject,
mutex-serialized entry); `build.rs` (full rerun tracking);
`scripts/build.sh` (always re-pull when attached, `__ndk1` gate),
`device_run.sh`/`run_adb.sh` (forward `"$@"`), `pixel_diff.py` (both box
forms, policy exit code); probes (artifacts removed + gitignored,
async-signal-safe crash handlers, bounds/atomics); `.gitignore`.

New unit tests (28 total, was 20): CLI spec flags/defaults, non-finite +
huge-hold rejection, help-as-value, wake-eventfd validity, model
multi-pointer + non-finite state/clamp, parser multi-pointer selection +
non-finite coords.

### Post-fix verification (exact commands + key output)

```
$ cargo test --offline
  running 28 tests … test result: ok. 28 passed; 0 failed   EXIT:0   (0 warnings)
$ sh scripts/build.sh
  == readelf -d … NEEDED libgui/libbinder/libinput/libutils/libui/libc++.so …
  readelf gate PASS                                          BUILD_EXIT:0
  (new binary sha256 4382623d…32a7 == device install after push)

$ fps-overlay --help -> usage: fps-overlay [--stats] [--decimal] [--color]
  [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: …]   rc=0
$ fps-overlay --x nan --hold-secs 1
  fps-overlay: non-finite numeric value for --x: nan                   rc=2
$ fps-overlay --hold-secs 18446744073709551615
  fps-overlay: --hold-secs too large (max 315360000): …               rc=2
$ fps-overlay --stats --hold-secs 1
  fps-overlay M2 shimVersion=2 … mode=pill buffer=500x125 … rc=0
$ fps-overlay --color --no-label --decimal --synthetic --hold-secs 2
  loop done presented=4 skipped=0 wakeups=3   <- wake fd fires (was 0)  rc=0
$ fps-overlay --text -h --hold-secs 1 -> runs normally                 rc=0

$ fps_overlay.sh --x 222 --y 333 --state /data/local/tmp/fps_fwd.state
  mode=circle buffer=125x125 pos=(222,333)
  event loop hold=0s input=true
  (16s later) STILL_RUNNING_AFTER_16S:no_self_exit
$ fps_overlay.sh --stop -> state saved on exit (222,333); file: "222 333"

$ wm density 300; fps-overlay --hold-secs 1   (then restored: wm density 356)
  density=1.875 … mode=circle buffer=105x105 pos=(40,300)
$ drag: input swipe 100 360 400 360 400; SIGTERM
  state saved (340.75,300) / state saved on exit (340.75,300)           rc=0

$ 10x (--synthetic --hold-secs 0, sleep 1, SIGTERM):
  cycle N rc=0 clean=1 loop done presented=2 skipped=0 wakeups=1       (x10)
  UAF_CYCLES_DONE fails=0

$ multi-touch evdev (su sendevent, rotation locked portrait):
  state saved (140,300)   <- exactly one save, at active-finger lift
  state after touch sequence: 140 300
  loop done presented=1 skipped=0 wakeups=6 … exiting cleanly pos=(140,300)

$ --stats screenshot (screencap -p while pill up at 40,300):
  pill-fill bbox x[40..539] w=500   (exact origin+width; y-extent polluted
  by other (45,45,45) UI pixels elsewhere in the frame)

$ fps_resolve_test /system/framework/framework.jar
  win_register_fps=138 … cb_moved_to_front=11, rc=0, dex=6 stored=6
$ python3 scripts/pixel_diff.py … 0 0 125 125  -> PASS, EXIT:0
  (comma form and no-box form also PASS exit 0; was IndexError exit 1)
$ probes syntax: BINDER_PROBE_SYNTAX_OK; m1c_input/stageB_* OK (NDK36 -fsyntax-only)
```

Device left clean after the battery: no overlay running, density override
356 restored, rotation free, test states/logs/probes removed from
`/data/local/tmp` (fixed binary + launcher remain installed).

Still unverified (code-fixed, not device-triggered): UAF manifestation
(fixed by construction — shared-state capture; cycles were clean before and
after); attach-failure handling (`attachRc=0` in every run here);
`presented=0` retry path (presents succeed incl. screen-off on this build);
short-packet ack guard and shim exception containment (no fault injection).
Next: M3 (live FPS + task integration) on this corrected base.

### Post-fix soak re-run (2026-12-21): 10 min synthetic, PASS

Binary: post-fix release (sha256 `4382623d…32a7`, device install == host
build), `--stats --synthetic --hold-secs 0` (2 Hz ticks), sampled every
60 s for 10 min, then SIGTERM:

```
sample start rss_kb=31412 threads=4 alive=yes
sample min1  rss_kb=31420 threads=4 alive=yes
sample min5  rss_kb=31408 threads=4 alive=yes
sample min10 rss_kb=31304 threads=4 alive=yes
screencap_rc:0
soak_rc:0
--- soak log ---
fps-overlay M2 shimVersion=2 pid=25073 uid=2000
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0
event loop hold=0s input=true
loop done presented=1204 skipped=0 wakeups=1203
exiting cleanly pos=(40,300)
```

Verdict: PASS. RSS flat (31412 -> 31304 kB over 10 min, no leak growth),
threads constant at 4, 1204 frames presented / 0 skipped at 2 Hz for
605 s, and `wakeups=1203` — one buffer-release wakeup per presented frame,
confirming the eventfd fix under sustained load (pre-fix binary logged
`wakeups=0` in every idle run). Clean SIGTERM exit rc=0. End-of-soak
screenshot: `probes/soak_postfix.png`. Caveat unchanged from step 4: these
are synthetic 2 Hz numbers; retake RSS/PSS/CPU after M3 live FPS.

## M3 live FPS + task integration (2026-12-21): PASS (after seed-parse fixes)

Implementation: `src/binder.rs` (libbinder_ndk FFI, callback hosts, codes via
`resolver/fps_resolve.c` linked by build.rs with `-DFPS_NO_MAIN`; new link
deps `libbinder_ndk` + vendored `liblog.so`), `src/dumpsys.rs` seed/fallback
parser, `src/model.rs` Stats/focus state, main-loop event drain + timers +
live render key, unregister-on-teardown. Host: `cargo test --offline`
36 passed (binder seed/outcome, dumpsys parser, model stats tests new).

Device sequence (`--stats --hold-secs 0`, then Settings, then HOME, then
SIGTERM) — final clean run:

```
stack listener registered
[binder] focused_task seed=Some(15213) ints=64 vals[0..16]=[1, 1, 0, 0, 1224, 2720, 1, 15213, 1, 43, …]
live seed task=15213 (binder=Some(15213) dumpsys=Some(15213))
live focus task=15213 (stats reset)
FPS callback registered task=15213
[binder] onTaskFocusChanged task=15213 focused=false code=23
[binder] onTaskFocusChanged task=15217 focused=true code=23
live focus task=15217 (stats reset)
FPS callback registered task=15217
[binder] focused_task seed=Some(15217) …
[binder] onTaskFocusChanged task=15217 focused=false code=23
[binder] onTaskFocusChanged task=2 focused=true code=23
live focus task=2 (stats reset)
FPS callback registered task=2
[binder] focused_task seed=Some(2) …
WARN seed mismatch binder=2 dumpsys=1; trusting binder
loop done presented=21 skipped=0 wakeups=48
FPS callback unregistered
stack listener unregistered
exiting cleanly pos=(40,300)        rc_sigterm=0
```

Findings during bring-up (all fixed + re-verified on device):
1. First run produced bogus focus tasks (7143535/7274595) interleaved with
   real ones. Callback parcels were clean; the seed int-scan heuristic was
   picking duplicated UTF-16 parcel debris. RootTaskInfo taskId sits at
   `ints[7]` in every observed sample — heuristic now prefers plausible
   `ints[7]`, then bounded duplicated-value, then first plausible.
2. Dumpsys `topDisplayFocusedRootTask` reports `#1` while the launcher task
   is 2 (binder + FocusChanged agree on 2): seed trust = binder primary,
   dumpsys fallback; mismatch logged.
3. MovedToFront reseeds moved to +300ms to let FocusChanged settle
   (immediate reseeds sampled transient state and churned registrations).

Screenshot evidence: `probes/m3_live_settings.png` (Settings foreground,
live pill): near-white text pixels in pill rect = 1490 vs 192 for the old
synthetic `--` pill capture (`probes/m2_pill_stats.png`) — live FPS/AVG/MIN/
MAX digits rendering. `probes/m3_live_initial.png` = first live run (which
exposed finding 1). Link notes: release link needed `-DFPS_NO_MAIN` for the
resolver and `libbinder_ndk`+`liblog` (vendored `liblog.so` added to
`build/full-lib/` + SHA256SUMS + pull list) — `scripts/build.sh` gate PASS.

### Git history purge + post-purge clone (2026-12-21)

Reviewer correction: the platform `.so` files committed in the vendoring
step are proprietary device binaries and are removed from history entirely
(the earlier "vendor libc" instruction was clarified to mean the Rust
`libc` crate — added and vendored, hand constants replaced; see commit
history). `git filter-repo --path-glob 'build/full-lib/*.so' --invert-paths`
rewrote all commits; verification:
`git rev-list --objects --all | grep -cE 'build/full-lib/.*\.so'` → 0.
`build/full-lib/*.so` is gitignored again (pulled by `scripts/build.sh`;
SHA256SUMS manifest remains tracked). Post-purge clone #3: with adb
stubbed out, build fails cleanly `FAIL: missing device libraries: …`;
with the device attached it pulls, builds, and passes the readelf gate
(clone status clean afterwards).

Verdict: M3 PASS on this device/build (Infinix X6873 A16, shell uid 2000):
live FPS samples drive renders, stats reset on focus change, callbacks
unregister cleanly on SIGTERM, no `appm_service` anywhere. Remaining M3
caveats: seed heuristic is layout-version-sensitive (dumpsys cross-check +
poller fallback cover parse failure); FPS values are integer/decimal
formatted per flags (smoothing/decay semantics as in Java parity).

### M3 fix round 1+2 (2026-12-21): unregister logging + structured seed parse

Reviewer follow-up found the first M3 pass could show stale FPS silently:
(1) unregisters on switch were not logged (and the one-binder re-register
rule means a missed unregister retargets nothing), (2) the seed parse was
guesswork heuristics. Fixed and re-verified on device:

- Every unregister now logs outcome+task (`FPS callback unregistered
  task=Some(N)` / WARN with TxOutcome), every focus change logs the
  previous task's sample summary, and live FPS samples log on value change
  (`live fps task=Some(N) fps=X samples=C`). Switch sequence Firefox(15213)
  -> launcher(2) -> Termux(15220) -> launcher(2): register/unregister
  counts 4/4 (stack 1/1) after final SIGTERM. Distinct per-task streams
  prove retargeting (Firefox max 90.04821 vs launcher max 120.10084 — a
  silently-ignored re-register would have kept reporting Firefox values
  under the launcher label). Screenshot `probes/m3_termux_pill.png` shows
  pill `90 FPS / 90 AVG / 60 MIN / 114 MAX` over Termux, matching the logged
  task-15220 stream (114/98/60/90). Termux idle is not a stable 30 FPS
  source (samples 60-114); a 30 Hz preferred-display-mode cap was attempted
  (`cmd display set-user-preferred-display-mode 1224 2720 30`): shell gets
  SecurityException and samples stayed ~120, mode restored to null after —
  so the exact 90->30 pair is demonstrated via YouTube/game in the M3
  evidence round below, not via refresh cap.
- Seed parse is now structured (`binder::parse_child_tasks`): presence
  flag, bounds flag [+4 Rect ints], child count, child ids — no fallback
  heuristics remain. Multi-child (split-screen) focused child is verified
  via dumpsys resumed `t<id>` (`choose_focused_child`: single child ->
  itself; several -> resumed id only if among children; else None).
  Launcher dump `[1,1,0,0,1224,2720,1,2,…]` parses to children `[2]`
  (dumpsys root `#1` is the parent root task, child 2 is the FPS target —
  explains the earlier "mismatch"). Unit tests: structured parse shapes,
  garbage rejection, focused-child selection (38 host tests pass).

### M3 evidence round (2026-12-22): fallback, kill -9, YouTube/game, switch demo, live soak

Context: Infinix X6873, Android 16 SDK 36, `BP2A.250605.031.A3`,
`Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys`,
density `480` physical / `356` override, `uid=2000(shell)` (no `su`).
Binary (host release == `/data/local/tmp/fps-overlay`):
sha256 `221f0fbd6280e1870f1850d85e8ca294481eb4b7991fec4f5cd4caa4cec3164f`.
Host tests: `cargo test --offline` -> `38 passed; 0 failed` (0.02s).

**1. Forced-seed failure fallback** (`FPS_OVERLAY_FORCE_SEED_FAIL=1`, commit
`e86664d`, mirrors `FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1`):

```
stack listener registered
[binder] focused_task forced failure (FPS_OVERLAY_FORCE_SEED_FAIL)
live seed task=15213 (binder=None dumpsys_resumed=Some(15213) dumpsys_root=Some(15213))
live focus task=15213 (stats reset)
FPS callback registered task=15213
live fps task=Some(15213) fps=89 samples=1
live fps task=Some(15213) fps=90 samples=2
live fps task=Some(15213) fps=89 samples=3
live fps task=Some(15213) fps=86 samples=5
live fps task=Some(15213) fps=90 samples=6
live fps task=Some(15213) fps=89 samples=7
live fps task=Some(15213) fps=87 samples=8
live fps task=Some(15213) fps=89 samples=9
live fps task=Some(15213) fps=90 samples=10
[binder] focused_task forced failure (FPS_OVERLAY_FORCE_SEED_FAIL)
FPS callback unregistered task=Some(15213)
task 15213 done: samples=10 last=Some(90.03759) avg=Some(88.63242) min=Some(85.884865) max=Some(90.06066)
live focus task=15217 (stats reset)
live fps task=Some(15217) fps=70 samples=1
live fps task=Some(15217) fps=63 samples=2
live fps task=Some(15217) fps=28 samples=3
live fps task=Some(15217) fps=16 samples=5
rc:0
loop done presented=15 skipped=0 wakeups=31
FPS callback unregistered task=Some(15217)
stack listener unregistered
exiting cleanly pos=(40,300)
none_running
```

**2. `kill -9` while registered + clean restart:**

```
--- before kill -9 ---
live fps task=Some(2) fps=113 samples=2
live fps task=Some(2) fps=67 samples=3
FPS callback unregistered task=Some(2)
FPS callback registered task=15217
rc_kill9:137
Killed
pidof:
none
--- dumpsys SurfaceFlinger fps_overlay entries ---
sf_grep_done
--- dumpsys input fps_overlay entries ---
input_grep_done
--- restart ---
stack listener registered
[binder] focused_task children=Some([15217]) seed=Some(15217) ints=64 vals[0..12]=[1, 1, 0, 0, 1224, 2720, 1, 15217, 1, 73, 7274595, 3014765]
live seed task=15217 (binder=Some(15217) dumpsys_resumed=Some(15217) dumpsys_root=Some(15217))
FPS callback registered task=15217
live fps task=Some(15217) fps=119 samples=1
live fps task=Some(15217) fps=120 samples=2
[binder] onTaskMovedToFront code=11 (re-seed)
FPS callback unregistered task=Some(15217)
rc_restart_term:0
loop done presented=4 skipped=0 wakeups=13
FPS callback unregistered task=Some(2)
stack listener unregistered
exiting cleanly pos=(40,300)
none_running
```

**3. YouTube & Java overlay comparison (non-comparable/racy caveat):**
- YouTube (`example.app1`, task `15224`): our overlay logged
  stable `fps=60` (`samples=1..12`, `fps=59` at sample 10), clean exit
  `presented=4 skipped=0 wakeups=19 rc_ours=0`. Screenshot
  `probes/m3_youtube_ours.png` shows `60 FPS / 60 AVG / 59 MIN / 60 MAX`.
- Java reference (`fps.jar`, `moe.xarena.fps.OverlayMain --stats`):
  screenshot `probes/m3_youtube_java.png` shows `115 FPS / 110 AVG / 98 MIN /
  115 MAX` after the feed auto-scrolled onto an ad — **not directly
  comparable** to the static 60 FPS playing preview. Launcher comparison
  (`probes/m3_home_java.png` showing `--`) was also racy because the device
  was actively in use (Firefox/Telegram interleaved foregrounds during the
  launcher/game Java runs; those two mis-targeted captures were left untracked
  and excluded from git).

**4. Real game verification (Fall Buddies / Stumble Guys, landscape):**

```
topResumedActivity=ActivityRecord{140551060 u0 example.app2/example.app2.MainActivity t15225}
[binder] focused_task children=Some([15225]) seed=Some(15225) ints=64 vals[0..12]=[1, 1, 0, 0, 2720, 1224, 1, 15225, 1, 65, 7274595, 3014765]
live seed task=15225 (binder=Some(15225) dumpsys_resumed=Some(15225) dumpsys_root=Some(15225))
live focus task=15225 (stats reset)
FPS callback registered task=15225
live fps task=Some(15225) fps=30 samples=1
live fps task=Some(15225) fps=29 samples=16
live fps task=Some(15225) fps=30 samples=17
rc:0
FPS callback unregistered task=Some(15225)
stack listener unregistered
exiting cleanly pos=(40,300)
```

Screenshot `probes/m3_game2.png` confirms landscape pill rendering `30 FPS /
30 AVG / 30 MIN / 30 MAX` over the Unity scene ("Update required!" dialog).

**5. Single-session switch sequence (`/data/local/tmp/fps_follow2.log`):**
HOME did not exit the game in `fps_follow.log` (`reg=1/unreg=1`, stayed on
task `15225`, `samples=31`), so an explicit Settings intent was used.
Verbatim key lines from `fps_follow2.log` (6 registrations == 6
unregistrations, stack listener 1/1):

```
FPS callback registered task=15225
FPS callback unregistered task=Some(15225)
task 15225 done: samples=9 last=Some(55.70951) avg=Some(32.85533) min=Some(29.935972) max=Some(55.70951)
FPS callback registered task=2
FPS callback unregistered task=Some(2)
task 2 done: samples=9 last=Some(81.54319) avg=Some(91.20896) min=Some(6.6716733) max=Some(120.1027)
FPS callback registered task=15228
FPS callback unregistered task=Some(15228)
task 15228 done: samples=2 last=Some(90.10344) avg=Some(50.05581) min=Some(10.008179) max=Some(90.10344)
FPS callback registered task=15225
FPS callback unregistered task=Some(15225)
task 15225 done: samples=4 last=Some(27.782887) avg=Some(32.74749) min=Some(18.818672) max=Some(55.17729)
FPS callback registered task=2
FPS callback unregistered task=Some(2)
task 2 done: samples=2 last=Some(72.40581) avg=Some(51.486115) min=Some(30.566418) max=Some(72.40581)
FPS callback registered task=15228
live fps task=Some(15228) fps=60 samples=12
loop done presented=37 skipped=0 wakeups=90
FPS callback unregistered task=Some(15228)
stack listener unregistered
exiting cleanly pos=(40,300)
```

**6. Bonus: reboot-interrupted live soak (`/data/local/tmp/fps_soak_live.log`, 10:52):**
An earlier live run ended cleanly when `system_server`/device rebooted:

```
POLLHUP on input/wake fd; clean exit
loop done presented=193 skipped=0 wakeups=434
WARN unregisterTaskFpsCallback outcome=Failed(-32) task=Some(2)
WARN unregisterTaskStackListener outcome=Failed(-32)
```

(`-32` = `STATUS_DEAD_OBJECT`; counts: `reg=6`, `unreg=5` + `1 Failed(-32)` = 6.)

**7. Live-FPS 10-minute soak + resource metrics (`/data/local/tmp/fps_soak_live2.log`, 11:23–11:33):**
`--stats --hold-secs 0` (live binder callbacks, no `--synthetic`), sampled
every 60s via `/proc/<pid>/{status,smaps_rollup,fd,stat}`, then SIGTERM:

```
sample=start alive=yes t=11:23:33 rss_kb=30272 pss_kb=18643 threads=4 fds=25 cpu_ticks=3+7 vcs=103 nvcs=118 | live fps task=Some(15276) fps=26 samples=4
sample=min1 alive=yes t=11:24:33 rss_kb=12804 pss_kb=1770 threads=4 fds=25 cpu_ticks=19+23 vcs=539 nvcs=368 | live fps task=Some(15276) fps=89 samples=64
sample=min2 alive=yes t=11:25:33 rss_kb=12488 pss_kb=1637 threads=4 fds=25 cpu_ticks=39+38 vcs=906 nvcs=632 | live fps task=Some(15276) fps=52 samples=180
sample=min3 alive=yes t=11:26:33 rss_kb=12452 pss_kb=1637 threads=4 fds=25 cpu_ticks=54+48 vcs=1205 nvcs=865 | live fps task=Some(15276) fps=90 samples=297
sample=min4 alive=yes t=11:27:33 rss_kb=12404 pss_kb=1632 threads=4 fds=25 cpu_ticks=71+61 vcs=1509 nvcs=1086 | live fps task=Some(15276) fps=90 samples=418
sample=min5 alive=yes t=11:28:33 rss_kb=12452 pss_kb=1683 threads=4 fds=25 cpu_ticks=90+66 vcs=1820 nvcs=1294 | live fps task=Some(15266) fps=86 samples=7
sample=min6 alive=yes t=11:29:34 rss_kb=12432 pss_kb=1687 threads=4 fds=25 cpu_ticks=107+86 vcs=2180 nvcs=1585 | live fps task=Some(15276) fps=90 samples=66
sample=min7 alive=yes t=11:30:34 rss_kb=12432 pss_kb=1687 threads=4 fds=25 cpu_ticks=120+97 vcs=2466 nvcs=1778 | live fps task=Some(15266) fps=65 samples=3
sample=min8 alive=yes t=11:31:34 rss_kb=12424 pss_kb=1682 threads=4 fds=25 cpu_ticks=144+112 vcs=2853 nvcs=2077 | live fps task=Some(15276) fps=89 samples=109
sample=min9 alive=yes t=11:32:34 rss_kb=12404 pss_kb=1682 threads=4 fds=25 cpu_ticks=159+126 vcs=3175 nvcs=2268 | live fps task=Some(15276) fps=90 samples=6
sample=min10 alive=yes t=11:33:34 rss_kb=12404 pss_kb=1682 threads=4 fds=25 cpu_ticks=172+136 vcs=3462 nvcs=2467 | live fps task=Some(15276) fps=90 samples=126
soak_rc=0
=== LOG COUNTS ===
reg=21
unreg=21
stack_reg=1
stack_unreg=1
live_fps_lines=665
warns=0
log_bytes=37627
=== LOG TAIL ===
loop done presented=718 skipped=0 wakeups=1949
FPS callback unregistered task=Some(15276)
stack listener unregistered
exiting cleanly pos=(40,300)
=== POST-EXIT CHECK ===
none_running
sf_entries=0
input_entries=0
```

Verdict: **M3 PASS (with documented caveats).** Steady-state live-FPS
footprint is flat over 10 min (`RSS 12.4 MB`, `PSS 1.68 MB`, `4` threads,
`25` FDs, `266` CPU ticks over `min1->min10` ≈ `0.49%` of one core),
`reg=21 == unreg=21`, `stack 1/1`, `warns=0`, `skipped=0`, clean teardown.
Follow-ups for M4: (a) gate per-value `live fps` stdout logging behind a
debug/verbose flag (`log_bytes=37627` / ~3.7 kB/min in the 10-min live soak),
(b) optional controlled back-to-back Java reference capture on a static scene
when the device is idle.

## M4 parity polish, scripts, README, verification (2026-12-22)

Fixes applied:
- **`--color` RGBA byte-order bug fixed** (`src/main.rs`): `fps_color` packed
  `#4CAF50`/`#FFC107`/`#F44336` as `0xAARRGGBB` instead of RGBA_8888 LE
  (`0xAABBGGRR`), swapping red and blue (amber rendered cyan, red rendered
  blue). Fixed to `0xFF50AF4C`, `0xFF07C1FF`, `0xFF3643F4` + unit test
  `fps_color_rgba_byte_order`.
- **Per-value `live fps` logging gated behind `--verbose`** (`src/main.rs`):
  prevents ~3.7 kB/min steady-state log growth while keeping focus changes,
  task-done summaries, registrations/unregistrations, and warnings logged.
  Startup banner updated from `M2` to `env!("CARGO_PKG_VERSION")` (`0.1.0`).
- **Compiler warnings cleared**: removed unused `mut` (`src/binder.rs:92`) and
  unused `run_dumpsys_focus` (`src/dumpsys.rs`).
- **Scripts polished**: `scripts/device_run.sh` (`--help`, `--stop`,
  `--status`, `--log`, duplicate-start guard) and `scripts/run_adb.sh`
  (`--help`, `--push`, `--bg`, `--stop`, `--status`, `--log`, safe quoting).
- **`README.md` added**: usage, architecture, build/test gates, permissions &
  untrusted-app non-support, recovery, soak footprint, known limitations.

Host tests + release build (0 warnings on both):

```
$ sh -n scripts/device_run.sh scripts/run_adb.sh scripts/build.sh
SH_SYNTAX_OK
$ cargo test --offline
test result: ok. 40 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.07s
$ ./scripts/run_adb.sh --push
== readelf -d target/aarch64-linux-android/release/fps-overlay
  NEEDED: libgui.so libbinder.so libinput.so libutils.so libui.so libc++.so libbinder_ndk.so libdl.so libc.so
readelf gate PASS
```

On-device verification (`sha256 f970972cdfaf83d309afde2e2d1bfb9452502a3ffb3d12ba22d854063d6fab5e`,
host == device):

```
$ sh /data/local/tmp/fps_overlay.sh --status   -> not running (status_rc=1)
$ sh /data/local/tmp/fps_overlay.sh --stats --color --decimal
started pid=7421 log=/data/local/tmp/fps_overlay.log
running pid=7421 log=/data/local/tmp/fps_overlay.log   (status_rc=0)
fps-overlay 0.1.0 shimVersion=2 pid=7421 uid=2000
...
live_fps_count=0
$ sh /data/local/tmp/fps_overlay.sh --stop     -> stopped, not running (status_rc=1)
loop done presented=7 skipped=0 wakeups=12
FPS callback unregistered task=Some(15266)
stack listener unregistered
exiting cleanly pos=(40,300)

$ /data/local/tmp/fps-overlay --stats --verbose --hold-secs 3
verb_rc=0
verb_live_fps_count=4
live fps task=Some(15266) fps=39 samples=1
live fps task=Some(15266) fps=63 samples=3
live fps task=Some(15266) fps=19 samples=4

$ /data/local/tmp/fps-overlay --color --synthetic --hold-secs 3 (screencap inside circle r<=45 around (102,362))
m4_c1.png: inside_circle_sat=488 top5=[(255, 193, 7), ...]   (#FFC107 amber exact)
m4_c2.png: inside_circle_sat=433 top5=[(76, 175, 80), ...]   (#4CAF50 green exact)

post-check: none_running, sf_entries=0, input_entries=0
```

Verdict: **M4 PASS.** All v1 milestones (M0–M4) complete. Optional follow-up
(not blocking v1): controlled back-to-back Java reference capture on a static
scene when the device is idle.

### Cross-OEM native compatibility (2026-12-22): Infinix X6873 + OPPO A6x CPH2819

Second device: **OPPO A6x `CPH2819`** (`OP62A3L1`, `SM6225`, ColorOS 16.0.5,
Android 16 SDK 36, `720x1570`, density `2.0`), fingerprint
`OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys`.

**Original crash (pre-fix, `exit=139`, `tombstone_16`/`tombstone_17`):**
SIGSEGV at `android::layer_state_t::~layer_state_t()+20` from
`TransactionState::~TransactionState()+180` ← `Transaction::~Transaction()` ←
`fpsi_layer_create+1064`. Root cause via `libgui.so` disassembly:

1. **`layer_state_t` / `Transaction`:** ColorOS prepends
   `android::oplus_layer_state_t` (`0x138` = 312 B) inside `layer_state_t`
   (`what`: `+0x148` vs `+0x10`, `z`: `+0x158` vs `+0x20`;
   `sizeof(ComposerState)`: `0x520` vs `0x3f8`; `sizeof(Transaction)`: `0x180`
   vs `0x160`).
2. **`WindowInfoHandle` / `WindowInfo`:** ColorOS puts `mInfo` at **`+0x38`**
   (extra `ui::Transform` at `+0x10`) and omits Infinix's `vendorExtra288`
   bool (`occl@0x120, pid@0x124, uid@0x128` vs `+0x124/+0x128/+0x12c`).
   Calling `addTouchableRegion` with `info_off=0x10` tripped `libui.so` UBSAN
   (`Region::orSelf` empty storage, `tombstone_19`).
3. **`InputMessage` wire layout:** OPPO single-pointer MOTION packet is
   `312 B` (`Pointer[0]` at **`168`**) vs Infinix's `328 B` (`Pointer[0]` at
   **`184`**, 16 B Transsion extra before `Pointer[0]`). `type@0`, `seq@4`,
   `action@68`, `rawTransform@144`, `POINTER_STRIDE=144` match identically.
4. **Binder transaction codes:** `fps_resolve` auto-resolved OPPO's shifted
   codes (`win_register_fps=137`, `win_unregister_fps=138` vs Infinix
   `138/139`).

**Fixes (shim ABI v3, single binary for both OEMs):**
- `OpaqueTx` (`shim/fps_shim.cpp`): `1024 B` aligned storage constructed via
  exported `Transaction::Transaction()` and cleared via
  `TransactionState::clear()` — zero inline `~Transaction()` /
  `~TransactionState()` / `~layer_state_t()` symbols (`nm --demangle` clean).
- `WindowInfoProfile` table (`src/main.rs`) + `fpsi_layer_attach_input(...,
  window_info_layout)` (`shim/fps_shim.{h,cpp}`): `ColorOs16` (`layout=0`,
  `info_off=0x38`, no bool at `0x120`) and `Transsion16` (`layout=1`,
  `info_off=0x10`, `vendorExtra288` at `0x120`); unknown builds still degrade
  to draw-only.
- `input::pointer_base_for_layout` (`src/input.rs`): `168` (`ColorOs16`) vs
  `184` (`Transsion16`).

**Verification (exact same single binary, `sha256
8776ed650de8bbecc54628a7ae194d8292acfcf0ae379d570503ee25d882b4c2`,
951080 B, built against Infinix libs, run as `uid=2000` on both phones):**

```
$ cargo test --offline
test result: ok. 42 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.03s
$ ./scripts/build.sh
readelf gate PASS

--- OPPO A6x (OPPO_USB, swipe 200,356 -> 400,556) ---
input attached fd=15 attachRc=0 profile=ColorOs16
live seed task=5 (binder=Some(5) dumpsys_resumed=Some(5) dumpsys_root=Some(1))
state saved (240,500)
loop done presented=2 skipped=0 wakeups=65
FPS callback unregistered task=Some(5)
stack listener unregistered
state saved on exit (240,500)
exiting cleanly pos=(240,500)   oppo_rc=0   sf_after=0   input_after=0
(dumpsys input earlier verified: touchableRegion=[40,300][488,412], ownerPid=24739,
 ownerUid=2000, touchOcclusionMode=BLOCK_UNTRUSTED, responsive=true)

--- OPPO live FPS + task switch (earlier OpaqueTx run, uid=2000) ---
8506 -> 5 (fps 22,11) -> 8510 (fps 83,8,22) -> 5 (fps 34)
loop done presented=9 skipped=0 wakeups=26   reg=4 unreg=4   stack 1/1   exit_rc=0

--- Infinix X6873 (emulator-5554, swipe 200,360 -> 400,560) ---
input attached fd=20 attachRc=0 profile=Transsion16
live seed task=15266 (binder=Some(15266) dumpsys_resumed=Some(15266) dumpsys_root=Some(15266))
state saved (239.59961,499.5996)
loop done presented=3 skipped=0 wakeups=67
FPS callback unregistered task=Some(15266)
stack listener unregistered
state saved on exit (239.59961,499.5996)
exiting cleanly pos=(239.59961,499.5996)   inf_rc=0   sf_after=0   input_after=0
```

Verdict: **PASS on both Infinix X6873 and OPPO A6x ColorOS 16.0.5** from a
single native binary (draw, live FPS, focus switching, input attach, exact
drag + state save, clean teardown as `uid=2000`).

### `AHardwareBuffer` migration (2026-12-22): `libui.so` dropped from `DT_NEEDED`

Replaced `GraphicBuffer` allocation, `initCheck`, `getStride`, `lock`, and
`unlock` in `shim/fps_shim.cpp` with stable NDK `AHardwareBuffer_*` APIs
(`libnativewindow.so`), wrapping handles zero-copy via
`android::AHardwareBuffer_to_GraphicBuffer` for `Transaction::setBuffer`.
`~fpsi_layer()` releases `sp<GraphicBuffer>` wrappers before
`AHardwareBuffer_release()`.

```
$ cargo test --offline
test result: ok. 42 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.02s
$ ./scripts/build.sh
== readelf -d target/aarch64-linux-android/release/fps-overlay
  NEEDED: libgui.so libbinder.so libutils.so libnativewindow.so libc++.so libbinder_ndk.so libdl.so libc.so
  (libui.so eliminated from DT_NEEDED)
readelf gate PASS

dyn syms (GraphicBuffer|AHardwareBuffer):
  AHardwareBuffer_{allocate,describe,lock,release,unlock}@LIBNATIVEWINDOW
  _ZN7android32AHardwareBuffer_to_GraphicBufferEP15AHardwareBuffer@LIBNATIVEWINDOW_PLATFORM
  _ZN7android21SurfaceComposerClient11Transaction9setBuffer...

--- Infinix X6873 (sha256 f33c2430...d17, uid=2000) ---
stress presented=60 skipped=56 finalColor=blue   loop done presented=62 skipped=56 wakeups=5   stress_rc=0
live+drag (swipe 200,360 -> 400,560): state=240 500, live fps 11->14->12,
  loop done presented=7 skipped=0 wakeups=62, live_rc=0, sf_after=0, input_after=0
```

OPPO A6x (`OPPO_USB`) was not attached for this run (prior symbol dump of
OPPO `libui.so` confirmed matching `fromAHardwareBuffer`; `libnativewindow.so`
exports `AHardwareBuffer_*` as stable NDK ABI).

### Research-driven shim hardening (2026-12-22): `Transaction::clear` + `releaseFence` + atomic `wakeFd`

From the [graphics review](../research/graphics.md#transactions):
1. **`Transaction::clear(storage)`** replaces `TransactionState::clear(storage + 8)`
   (eliminates the A16 QPR2+/A17 `mState=+0x18` offset bug; verified exported
   on both Infinix `0xb7810` and OPPO `0xdcdd0` `libgui.so`).
2. **Per-slot `releaseFence` check** (`shim/fps_shim.cpp`): `ReleaseBufferCallback`
   stores `sp<Fence>` under `FpsBufferState::mu` without blocking; `present()`
   checks signaled status via inline `Fence::get()` + non-blocking libc `poll(0)`
   (keeps `libui.so` out of `DT_NEEDED`).
3. **`std::atomic<int> wakeFd`** (was plain `int`, written main thread / read
   binder thread); flag comment corrected `eFXSurfaceFpsBufferState` ->
   `eFXSurfaceBufferState`; `probes/compat_probe.c` now checks
   `Transaction::clear` export as well.

```
$ cargo test --offline -> test result: ok. 42 passed; 0 failed
$ ./scripts/build.sh   -> readelf gate PASS (no libui.so, no inline Transaction dtors)
  CLEAR SYM CHECK: U _ZN7android21SurfaceComposerClient11Transaction5clearEv
$ ./scripts/build_compat_probe.sh -> probes/fps-overlay-compat (30048 B, libdl/libz/libc only)

--- Infinix X6873 (sha256 26502930...0a50, uid=2000) ---
compat: sizeof_Transaction=352 (0x160), Transaction_mState_off=8 (0x8), missing_gui_syms=none
stress 60: presented=60 skipped=58 finalColor=blue, loop done presented=62 skipped=58 wakeups=5, stress_rc=0
live+drag: state=240 500, live fps 59->76->87->90, presented=8 skipped=0 wakeups=64, live_rc=0, sf_after=0, input_after=0
```

OPPO A6x (`OPPO_USB`) was not attached for this run.


## Review fixes and device regressions (2026-12-23)

Six review findings addressed: monotonic timestamp compile error; stale attach-mode
tests; FPS callback task/generation attribution; idle/draw-only rotation recovery;
strict InputMessage pointer-count/length validation; and persistent FINISHED
acknowledgement retries through main-loop POLLOUT. README/PLAN/fixture contracts
now describe ABI v4 and automatic input discovery.

Local verification (Termux, before device deployment):
- cargo test --offline: exit 0, 51 passed, 0 failed, 0 warnings.
- ./scripts/build.sh: exit 0, release build and readelf/__ndk1 gates PASS.
- sh -n scripts/build.sh scripts/run_adb.sh scripts/device_run.sh scripts/build_compat_probe.sh: exit 0.
- git diff --check: exit 0.
- Release SHA-256: 9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d.

New regressions cover delayed samples across tasks and across repeat registrations
of the same task, actual local Binder userdata destruction, off-screen overlay
recovery without touch, every truncation of the golden DOWN packet, inconsistent
pointer counts, duplicate IDs, invalid indices, repeated EAGAIN/EINTR, short sends,
a real full SOCK_SEQPACKET send buffer, ordered retry, and peer-close errors.

Device: Infinix X6873, Android 16 SDK 36, density override 356, shell uid 2000,
fingerprint Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys.
User authorized stopping the old overlay and testing the new binary. The old
binary was replaced; the fixed --stats overlay was left running afterward.
Original display settings restored: user-rotation lock 0, fixed-to-user-rotation
default, accelerometer_rotation=0, user_rotation=0.

Verdict: PASS for this Infinix. Drag from (200,360) to (400,560) saves (240,500).
Explicit app-away-and-back sequence registers/unregisters 4/4 callbacks. Both
profile and forced draw-only overlays starting at y=2500 recover to y=1099 after
actual landscape rotation; screenshots are 2720x1224 and the pill background at
(300,1103) reads (45,45,45). Forced ELF and Parcel tiers both attach, auto-detect
pointerBase=184 from a real 328-byte packet, and drag/save correctly. Teardown
leaves zero fps_overlay SurfaceFlinger/input entries before the final restart.

Two initial test attempts are retained below: attempt 1 expected three task
registrations but HOME did not change focus (actual balanced 2/2); attempt 2
passed explicit switches (4/4) but the foreground app kept the display portrait.
Neither attempt established the rotation fix. The separate rotation probe
explicitly enabled fixed-to-user-rotation temporarily, confirmed landscape with
screenshot dimensions/pixels and overlay logs, and restored the original policy.

Limits: no new OPPO run, no hardware-triggered socket backpressure injection,
and no fresh 10-minute resource soak. Backpressure is exercised with a real local
socket pair; the previous long-soak footprint remains historical.

### Initial live probe (script exit 1: HOME did not produce the expected focus switch)

<details>
<summary>Transcript 2 · 135 lines</summary>

```text
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'settings get system accelerometer_rotation'
0
exit=0
$ adb shell 'settings get system user_rotation'
0
exit=0
$ adb shell 'dumpsys activity activities | /system/bin/grep -E '"'"'topResumedActivity|topDisplayFocusedRootTask'"'"''
    topResumedActivity=ActivityRecord{235658764 u0 example.app3/.MainActivity t15354}
    topResumedActivity=ActivityRecord{180808095 u0 com.termux/.app.TermuxActivity t15352}
  topDisplayFocusedRootTask=Task{854f65b #15354 type=standard A=10307:example.app3}
exit=0
$ adb push /data/data/com.termux/files/home/fps-overlay/target/aarch64-linux-android/release/fps-overlay /data/local/tmp/fps-overlay.review
/data/data/com.termux/files/home/fps-overlay/target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 126.1 MB/s (969792 bytes in 0.007s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/fps-overlay.review; pkill -TERM -x fps-overlay || true'
exit=0
$ adb shell 'if pidof fps-overlay >/dev/null; then exit 1; fi; mv /data/local/tmp/fps-overlay.review /data/local/tmp/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/fps-overlay; /data/local/tmp/fps-overlay --help'
9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d  /data/local/tmp/fps-overlay
usage: fps-overlay [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --verbose]
exit=0
$ adb shell 'nohup /data/local/tmp/fps-overlay --stats --verbose --hold-secs 45 --state /data/local/tmp/fps_review.state >/data/local/tmp/fps_review.log 2>&1 </dev/null & echo $!'
21602
exit=0
$ adb shell 'input swipe 200 360 400 560 300'
exit=0
$ adb shell 'cat /data/local/tmp/fps_review.state; dumpsys input | /system/bin/grep fps_overlay'
240 500
      0: name=fps_overlay, id=60422, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[240,500][740,625], ownerPid=21602, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000075a2f8b9d0, touchOcclusionMode=BLOCK_UNTRUSTED
    884: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'am start -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
exit=0
$ adb shell 'input keyevent KEYCODE_HOME'
exit=0
$ adb shell 'am start -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, intent has been delivered to currently running top-most instance.
exit=0
$ adb shell 'kill -TERM 21602'
exit=0
$ adb shell 'kill -0 21602 2>/dev/null'
exit=0
$ adb shell 'kill -0 21602 2>/dev/null'
exit=1
$ adb shell 'cat /data/local/tmp/fps_review.log'
fps-overlay 0.1.0 shimVersion=4 pid=21602 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stack listener registered
[binder] focused_task children=Some([15354]) seed=Some(15354) ints=64 vals[0..12]=[1, 1, 0, 0, 1224, 2720, 1, 15354, 1, 50, 7274595, 3014765]
live seed task=15354 (binder=Some(15354) dumpsys_resumed=Some(15354) dumpsys_root=Some(15354))
live focus task=15354 (stats reset)
FPS callback registered task=15354
event loop hold=45s input=true
live fps task=Some(15354) fps=60 samples=1
live fps task=Some(15354) fps=63 samples=7
state saved (240,500)
live fps task=Some(15354) fps=84 samples=8
live fps task=Some(15354) fps=90 samples=9
[binder] onTaskMovedToFront code=11 (re-seed)
[binder] onTaskFocusChanged task=15354 focused=false code=23
[binder] onTaskFocusChanged task=15374 focused=true code=23
FPS callback unregistered task=Some(15354)
task 15354 done: samples=9 last=Some(90.018936) avg=Some(66.32917) min=Some(60.03517) max=Some(90.018936)
live focus task=15374 (stats reset)
FPS callback registered task=15374
[binder] focused_task children=Some([15374]) seed=Some(15374) ints=64 vals[0..12]=[1, 1, 0, 0, 1224, 2720, 1, 15374, 1, 73, 7274595, 3014765]
live fps task=Some(15374) fps=107 samples=1
live fps task=Some(15374) fps=120 samples=2
live fps task=Some(15374) fps=45 samples=4
live fps task=Some(15374) fps=41 samples=5
live fps task=Some(15374) fps=40 samples=6
loop done presented=12 skipped=0 wakeups=71
FPS callback unregistered task=Some(15374)
stack listener unregistered
state saved on exit (240,500)
exiting cleanly pos=(240,500)
exit=0
live_registers=2 live_unregisters=2
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb shell 'settings put system accelerometer_rotation 0'
exit=0
$ adb shell 'settings put system user_rotation 0'
exit=0
$ adb shell 'am start --activity-reorder-to-front -n example.app3/.MainActivity'
Starting: Intent { flg=0x20000 cmp=example.app3/.MainActivity }
Warning: Activity not started, its current task has been brought to the front
exit=0
$ adb shell 'dumpsys SurfaceFlinger | /system/bin/grep fps_overlay'
exit=1
$ adb shell 'dumpsys input | /system/bin/grep fps_overlay'
exit=1
$ adb shell 'cmd window user-rotation; settings get system accelerometer_rotation; settings get system user_rotation'
lock 0
0
0
exit=0
$ adb shell 'rm -f /data/local/tmp/fps_review.state'
exit=0
$ adb shell 'nohup /data/local/tmp/fps-overlay --stats >/data/local/tmp/fps_overlay.log 2>&1 </dev/null & echo $!'
21962
exit=0
$ adb shell 'pidof fps-overlay; cat /data/local/tmp/fps_overlay.log'
21962
fps-overlay 0.1.0 shimVersion=4 pid=21962 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stack listener registered
[binder] focused_task children=Some([15354]) seed=Some(15354) ints=64 vals[0..12]=[1, 1, 0, 0, 1224, 2720, 1, 15354, 1, 50, 7274595, 3014765]
live seed task=15354 (binder=Some(15354) dumpsys_resumed=Some(15354) dumpsys_root=Some(15354))
live focus task=15354 (stats reset)
FPS callback registered task=15354
event loop hold=0s input=true
exit=0
Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/cache/review_device.py", line 70, in <module>
    assert registrations >= 3 and registrations == unregistrations
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
```

</details>

### Explicit task switching (4/4 PASS); rotation unexercised under app policy (script exit 1)

<details>
<summary>Transcript 3 · 187 lines</summary>

```text
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'settings get system accelerometer_rotation'
0
exit=0
$ adb shell 'settings get system user_rotation'
0
exit=0
$ adb shell 'dumpsys activity activities | /system/bin/grep -E '"'"'topResumedActivity|topDisplayFocusedRootTask'"'"''
    topResumedActivity=ActivityRecord{235658764 u0 example.app3/.MainActivity t15354}
    topResumedActivity=ActivityRecord{180808095 u0 com.termux/.app.TermuxActivity t15352}
  topDisplayFocusedRootTask=Task{854f65b #15354 type=standard A=10307:example.app3}
exit=0
$ adb push /data/data/com.termux/files/home/fps-overlay/target/aarch64-linux-android/release/fps-overlay /data/local/tmp/fps-overlay.review
/data/data/com.termux/files/home/fps-overlay/target/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 96.5 MB/s (969792 bytes in 0.010s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/fps-overlay.review; pkill -TERM -x fps-overlay || true'
exit=0
$ adb shell 'if pidof fps-overlay >/dev/null; then exit 1; fi; mv /data/local/tmp/fps-overlay.review /data/local/tmp/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/fps-overlay; /data/local/tmp/fps-overlay --help'
9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d  /data/local/tmp/fps-overlay
usage: fps-overlay [--stats] [--decimal] [--color] [--no-label] [--x N] [--y N] [--state FILE] [-h|--help] [debug: --mode circle|pill --pill --text STR --synthetic --hold-secs N --stress-frames N --verbose]
exit=0
$ adb shell 'nohup /data/local/tmp/fps-overlay --stats --verbose --hold-secs 45 --state /data/local/tmp/fps_review.state >/data/local/tmp/fps_review.log 2>&1 </dev/null & echo $!'
22227
exit=0
$ adb shell 'input swipe 200 360 400 560 300'
exit=0
$ adb shell 'cat /data/local/tmp/fps_review.state; dumpsys input | /system/bin/grep fps_overlay'
240 500
      0: name=fps_overlay, id=60529, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[241,501][741,626], ownerPid=22227, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000075a2f29090, touchOcclusionMode=BLOCK_UNTRUSTED
    884: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'am start -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
exit=0
$ adb shell 'am start --activity-reorder-to-front -n example.app3/.MainActivity'
Starting: Intent { flg=0x20000 cmp=example.app3/.MainActivity }
Warning: Activity not started, its current task has been brought to the front
exit=0
$ adb shell 'am start -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
exit=0
$ adb shell 'kill -TERM 22227'
exit=0
$ adb shell 'kill -0 22227 2>/dev/null'
exit=1
$ adb shell 'cat /data/local/tmp/fps_review.log'
fps-overlay 0.1.0 shimVersion=4 pid=22227 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stack listener registered
[binder] focused_task children=Some([15354]) seed=Some(15354) ints=64 vals[0..12]=[1, 1, 0, 0, 1224, 2720, 1, 15354, 1, 50, 7274595, 3014765]
live seed task=15354 (binder=Some(15354) dumpsys_resumed=Some(15354) dumpsys_root=Some(15354))
live focus task=15354 (stats reset)
FPS callback registered task=15354
event loop hold=45s input=true
live fps task=Some(15354) fps=90 samples=1
live fps task=Some(15354) fps=71 samples=2
live fps task=Some(15354) fps=59 samples=3
live fps task=Some(15354) fps=60 samples=4
live fps task=Some(15354) fps=61 samples=7
state saved (240.66699,500.667)
live fps task=Some(15354) fps=81 samples=8
live fps task=Some(15354) fps=90 samples=9
[binder] onTaskMovedToFront code=11 (re-seed)
[binder] onTaskFocusChanged task=15354 focused=false code=23
[binder] onTaskFocusChanged task=15374 focused=true code=23
FPS callback unregistered task=Some(15354)
task 15354 done: samples=9 last=Some(90.04709) avg=Some(70.31611) min=Some(59.086586) max=Some(90.04714)
live focus task=15374 (stats reset)
FPS callback registered task=15374
live fps task=Some(15374) fps=90 samples=1
[binder] focused_task children=Some([15374]) seed=Some(15374) ints=64 vals[0..12]=[1, 1, 0, 0, 1224, 2720, 1, 15374, 1, 73, 7274595, 3014765]
live fps task=Some(15374) fps=99 samples=2
[binder] onTaskMovedToFront code=11 (re-seed)
[binder] onTaskFocusChanged task=15374 focused=false code=23
[binder] onTaskFocusChanged task=15354 focused=true code=23
FPS callback unregistered task=Some(15374)
task 15374 done: samples=2 last=Some(99.35752) avg=Some(94.88185) min=Some(90.40617) max=Some(99.35752)
live focus task=15354 (stats reset)
FPS callback registered task=15354
[binder] focused_task children=Some([15354]) seed=Some(15354) ints=64 vals[0..12]=[1, 1, 0, 0, 1224, 2720, 1, 15354, 1, 50, 7274595, 3014765]
live fps task=Some(15354) fps=120 samples=1
live fps task=Some(15354) fps=84 samples=2
live fps task=Some(15354) fps=62 samples=3
live fps task=Some(15354) fps=48 samples=4
[binder] onTaskMovedToFront code=11 (re-seed)
[binder] onTaskFocusChanged task=15354 focused=false code=23
[binder] onTaskFocusChanged task=15374 focused=true code=23
FPS callback unregistered task=Some(15354)
task 15354 done: samples=4 last=Some(47.729687) avg=Some(78.37387) min=Some(47.729687) max=Some(120.07032)
live focus task=15374 (stats reset)
FPS callback registered task=15374
live fps task=Some(15374) fps=47 samples=1
[binder] focused_task children=Some([15374]) seed=Some(15374) ints=64 vals[0..12]=[1, 1, 0, 0, 1224, 2720, 1, 15374, 1, 73, 7274595, 3014765]
live fps task=Some(15374) fps=60 samples=2
loop done presented=22 skipped=0 wakeups=86
FPS callback unregistered task=Some(15374)
stack listener unregistered
state saved on exit (240.66699,500.667)
exiting cleanly pos=(240.66699,500.667)
exit=0
live_registers=4 live_unregisters=4
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb shell 'nohup /data/local/tmp/fps-overlay --stats --synthetic --hold-secs 15 --x 40 --y 2500 --state /data/local/tmp/fps_review.state >/data/local/tmp/fps_review.log 2>&1 </dev/null & echo $!'
22349
exit=0
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'dumpsys input | /system/bin/grep fps_overlay'
      0: name=fps_overlay, id=60562, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,2500][540,2625], ownerPid=22349, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000075a2f2d350, touchOcclusionMode=BLOCK_UNTRUSTED
    884: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'kill -TERM 22349'
exit=0
$ adb shell 'kill -0 22349 2>/dev/null'
exit=1
$ adb shell 'cat /data/local/tmp/fps_review.log'
fps-overlay 0.1.0 shimVersion=4 pid=22349 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2500)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
event loop hold=15s input=true
loop done presented=9 skipped=0 wakeups=7
state saved on exit (40,2500)
exiting cleanly pos=(40,2500)
exit=0
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb shell 'settings put system accelerometer_rotation 0'
exit=0
$ adb shell 'settings put system user_rotation 0'
exit=0
$ adb shell 'am start --activity-reorder-to-front -n example.app3/.MainActivity'
Starting: Intent { flg=0x20000 cmp=example.app3/.MainActivity }
Warning: Activity not started, its current task has been brought to the front
exit=0
$ adb shell 'dumpsys SurfaceFlinger | /system/bin/grep fps_overlay'
exit=1
$ adb shell 'dumpsys input | /system/bin/grep fps_overlay'
exit=1
$ adb shell 'cmd window user-rotation; settings get system accelerometer_rotation; settings get system user_rotation'
lock 0
0
0
exit=0
$ adb shell 'rm -f /data/local/tmp/fps_review.state'
exit=0
$ adb shell 'nohup /data/local/tmp/fps-overlay --stats >/data/local/tmp/fps_overlay.log 2>&1 </dev/null & echo $!'
22464
exit=0
$ adb shell 'pidof fps-overlay; cat /data/local/tmp/fps_overlay.log'
22464
fps-overlay 0.1.0 shimVersion=4 pid=22464 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stack listener registered
[binder] focused_task children=Some([15354]) seed=Some(15354) ints=64 vals[0..12]=[1, 1, 0, 0, 1224, 2720, 1, 15354, 1, 50, 7274595, 3014765]
live seed task=15354 (binder=Some(15354) dumpsys_resumed=Some(15354) dumpsys_root=Some(15354))
live focus task=15354 (stats reset)
FPS callback registered task=15354
event loop hold=0s input=true
exit=0
Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/cache/review_device.py", line 84, in <module>
    assert 'display changed=2720x1224 orientation=1 pos=(40,1099)' in log
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
```

</details>

### Actual rotation: profile and draw-only PASS (script exit 0)

<details>
<summary>Transcript 4 · 117 lines</summary>

```text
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
$ adb shell 'pkill -TERM -x fps-overlay || true'
exit=0
$ adb shell 'cmd window fixed-to-user-rotation enabled; cmd window user-rotation lock 0'
exit=0
$ adb shell 'nohup /data/local/tmp/fps-overlay --stats --synthetic --hold-secs 15 --x 40 --y 2500 --state /data/local/tmp/fps_rotation.state >/data/local/tmp/fps_rotation.log 2>&1 </dev/null & echo $!'
22702
exit=0
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'cmd window user-rotation; dumpsys input | /system/bin/grep fps_overlay'
lock 1
      0: name=fps_overlay, id=60600, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[1224,0][1224,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[0,40][125,540], ownerPid=22702, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb4000075a2f2fed0, touchOcclusionMode=BLOCK_UNTRUSTED
    884: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
screenshot mode=profile size=(2720, 1224)
pill_background_pixel(300,1103)=(45, 45, 45)
$ adb shell 'kill -TERM 22702'
exit=0
$ adb shell 'cat /data/local/tmp/fps_rotation.log; cat /data/local/tmp/fps_rotation.state'
fps-overlay 0.1.0 shimVersion=4 pid=22702 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2500)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
event loop hold=15s input=true
display changed=2720x1224 orientation=1 pos=(40,1099)
loop done presented=13 skipped=0 wakeups=12
state saved on exit (40,1099)
exiting cleanly pos=(40,1099)
40 1099
exit=0
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb shell 'nohup env FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 /data/local/tmp/fps-overlay --stats --synthetic --hold-secs 15 --x 40 --y 2500 --state /data/local/tmp/fps_rotation.state >/data/local/tmp/fps_rotation.log 2>&1 </dev/null & echo $!'
22954
exit=0
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'cmd window user-rotation; dumpsys input | /system/bin/grep fps_overlay'
lock 1
      0: name=fps_overlay#60631, id=60631, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[1224,0][1224,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=22954, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
screenshot mode=draw_only size=(2720, 1224)
pill_background_pixel(300,1103)=(45, 45, 45)
$ adb shell 'kill -TERM 22954'
exit=0
$ adb shell 'cat /data/local/tmp/fps_rotation.log; cat /data/local/tmp/fps_rotation.state'
fps-overlay 0.1.0 shimVersion=4 pid=22954 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (40,1099)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2500)
WARN fingerprint mismatch (Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys): drawing overlay only, SKIPPING input attach
event loop hold=15s input=false
display changed=2720x1224 orientation=1 pos=(40,1099)
loop done presented=12 skipped=0 wakeups=11
state saved on exit (40,1099)
exiting cleanly pos=(40,1099)
40 1099
exit=0
$ adb shell 'cmd window user-rotation lock 0'
exit=0
ROTATION_PROFILE_AND_DRAW_ONLY_PASS
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb shell 'cmd window fixed-to-user-rotation default'
exit=0
$ adb shell 'settings put system accelerometer_rotation 0; settings put system user_rotation 0'
exit=0
$ adb shell 'cmd window user-rotation; cmd window fixed-to-user-rotation; settings get system accelerometer_rotation; settings get system user_rotation'
lock 0
default
0
0
exit=0
$ adb shell 'dumpsys SurfaceFlinger | /system/bin/grep fps_overlay'
exit=1
$ adb shell 'dumpsys input | /system/bin/grep fps_overlay'
exit=1
$ adb shell 'rm -f /data/local/tmp/fps_rotation.state'
exit=0
$ adb shell 'nohup /data/local/tmp/fps-overlay --stats >/data/local/tmp/fps_overlay.log 2>&1 </dev/null & echo $!'
23097
exit=0
$ adb shell 'pidof fps-overlay; cat /data/local/tmp/fps_overlay.log'
23097
fps-overlay 0.1.0 shimVersion=4 pid=23097 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stack listener registered
[binder] focused_task children=Some([15354]) seed=Some(15354) ints=64 vals[0..12]=[1, 1, 0, 0, 1224, 2720, 1, 15354, 1, 50, 7274595, 3014765]
live seed task=15354 (binder=Some(15354) dumpsys_resumed=Some(15354) dumpsys_root=Some(15354))
live focus task=15354 (stats reset)
FPS callback registered task=15354
event loop hold=0s input=true
exit=0
```

</details>

### Forced ELF/Parcel attach, packet discovery, and drag PASS (script exit 0)

<details>
<summary>Transcript 5 · 80 lines</summary>

```text
$ adb shell 'pkill -TERM -x fps-overlay || true'
exit=0
$ adb shell 'rm -f /data/local/tmp/fps_tier.state'
exit=0
$ adb shell 'nohup env FPS_OVERLAY_FORCE_WI_TIER=elf /data/local/tmp/fps-overlay --stats --synthetic --hold-secs 10 --state /data/local/tmp/fps_tier.state >/data/local/tmp/fps_tier.log 2>&1 </dev/null & echo $!'
23505
exit=0
$ adb shell 'input swipe 200 360 400 560 300'
exit=0
$ adb shell 'cat /data/local/tmp/fps_tier.state'
240 500
exit=0
$ adb shell 'kill -TERM 23505'
exit=0
$ adb shell 'cat /data/local/tmp/fps_tier.log'
fps-overlay 0.1.0 shimVersion=4 pid=23505 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0 tier=Elf layout=Transsion16 pointerBase=None
event loop hold=10s input=true
input pointer_base auto-detected=184 pkt_len=328
state saved (240.66699,500.667)
loop done presented=6 skipped=0 wakeups=43
state saved on exit (240.66699,500.667)
exiting cleanly pos=(240.66699,500.667)
exit=0
$ adb shell 'rm -f /data/local/tmp/fps_tier.state'
exit=0
$ adb shell 'nohup env FPS_OVERLAY_FORCE_WI_TIER=parcel /data/local/tmp/fps-overlay --stats --synthetic --hold-secs 10 --state /data/local/tmp/fps_tier.state >/data/local/tmp/fps_tier.log 2>&1 </dev/null & echo $!'
23552
exit=0
$ adb shell 'input swipe 200 360 400 560 300'
exit=0
$ adb shell 'cat /data/local/tmp/fps_tier.state'
240 500
exit=0
$ adb shell 'kill -TERM 23552'
exit=0
$ adb shell 'cat /data/local/tmp/fps_tier.log'
fps-overlay 0.1.0 shimVersion=4 pid=23552 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0 tier=Parcel layout=Transsion16 pointerBase=None
event loop hold=10s input=true
input pointer_base auto-detected=184 pkt_len=328
state saved (240,500)
loop done presented=6 skipped=0 wakeups=43
state saved on exit (240,500)
exiting cleanly pos=(240,500)
exit=0
ELF_AND_PARCEL_LIVE_PACKET_PASS
$ adb shell 'rm -f /data/local/tmp/fps_tier.state'
exit=0
$ adb shell 'nohup /data/local/tmp/fps-overlay --stats >/data/local/tmp/fps_overlay.log 2>&1 </dev/null & echo $!'
23592
exit=0
$ adb shell 'pidof fps-overlay; cat /data/local/tmp/fps_overlay.log'
23592
fps-overlay 0.1.0 shimVersion=4 pid=23592 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=20 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184)
stack listener registered
[binder] focused_task children=Some([15354]) seed=Some(15354) ints=64 vals[0..12]=[1, 1, 0, 0, 1224, 2720, 1, 15354, 1, 50, 7274595, 3014765]
live seed task=15354 (binder=Some(15354) dumpsys_resumed=Some(15354) dumpsys_root=Some(15354))
live focus task=15354 (stats reset)
FPS callback registered task=15354
event loop hold=0s input=true
exit=0
```

</details>


## Native portability baseline (2026-12-23)

This comparison counts distinct dynamic import names
(including weak imports, ignoring symbol versions) against selected NDK r30 C
stubs. It does not test linker resolution, count ABI failures, or qualify a new
build. The platform C++ runtime is deliberately outside this comparison.
The phone checks read ELF tables only. No process or display changes.

```text
$ python3 - <<'PY'
from pathlib import Path
from subprocess import check_output
ndk=Path.home()/'android-sdk/ndk/android-ndk-r30/toolchains/llvm/prebuilt/linux-aarch64/sysroot/usr/lib/aarch64-linux-android'
exe='target/aarch64-linux-android/release/fps-overlay'
def syms(path,undef=False):
    rows=[line.split() for line in check_output(['llvm-readelf','--dyn-syms','-W',path],text=True).splitlines()]
    return {r[7].split('@')[0] for r in rows if len(r)>=8 and r[4] in ('GLOBAL','WEAK') and (r[6]=='UND')==undef}
print(check_output(['sha256sum',exe],text=True).strip())
imports=syms(exe,True)
for api in ['33','36']:
    public=set().union(*(syms(ndk/api/('lib'+lib+'.so')) for lib in ['c','m','dl','log','binder_ndk','nativewindow','android','z']))
    missing=imports-public
    print(api,len(imports),'imports,',len(missing),'absent,',sum(x.startswith('_Z') for x in missing),'C++ names')
    print(sorted(x for x in missing if not x.startswith('_Z')))
    print('AHB bridge absent:',any('AHardwareBuffer_to_GraphicBuffer' in x for x in missing))
PY
9d532a92ba95a0b476c98b693052df25ff90c9863b731a08df7ea8b2547f429d  target/aarch64-linux-android/release/fps-overlay
33 268 imports, 146 absent, 136 C++ names
['AServiceManager_getService', '__cxa_allocate_exception', '__cxa_begin_catch', '__cxa_end_catch', '__cxa_free_exception', '__cxa_pure_virtual', '__cxa_rethrow', '__cxa_throw', '__gxx_personality_v0', 'strzcmp16']
AHB bridge absent: True
36 268 imports, 146 absent, 136 C++ names
['AServiceManager_getService', '__cxa_allocate_exception', '__cxa_begin_catch', '__cxa_end_catch', '__cxa_free_exception', '__cxa_pure_virtual', '__cxa_rethrow', '__cxa_throw', '__gxx_personality_v0', 'strzcmp16']
AHB bridge absent: True
exit=0
$ adb shell getprop ro.build.fingerprint
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell "readelf --dyn-syms -W /system/lib64/libbinder_ndk.so | grep -E 'AServiceManager_getService|ABinderProcess_startThreadPool|ABinderProcess_setThreadPoolMaxThreadCount'"
   335: 0000000000022700   152 FUNC    GLOBAL DEFAULT   16 ABinderProcess_startThreadPool
   376: 00000000000227a0   128 FUNC    GLOBAL DEFAULT   16 ABinderProcess_setThreadPoolMaxThreadCount
   443: 0000000000017450   284 FUNC    GLOBAL DEFAULT   16 AServiceManager_getService
exit=0
$ adb shell "readelf -d /system/lib64/libandroid.so | grep libandroid_runtime"
 0x0000000000000001 (NEEDED)             Shared library: [libandroid_runtime.so]
exit=0
```
