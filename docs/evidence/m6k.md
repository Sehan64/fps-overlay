# Android 16 release tests on both phones

[Test index](../testing.md) · [How to run the checks](../qualification.md)

The [sanitized transcripts](../testing.md#find-a-run) replace wireless ADB
addresses and incidental app identifiers. Verify original receipts privately.

The [results table](../m6k-runtime.md) summarizes the successful runs. The transcripts also include abandoned runs, repeated checks and the repair of a raw launcher installation.

[Identity](#identity-kit-and-live-smoke) · [Startup](#m6k-restart-and-cold-launches) · [FPS comparison](#m6k-adjacent-wms-comparisons) · [App switches](#m6k-foreground-switches) ·
[Stress](#m6k-full-and-draw-stress) · [Pixels](#m6k-masked-visuals) · [Touch](#m6k-touch-delivery-and-pass-through) · [Rotation](#m6k-rotation-and-restoration) ·
[Infinix soak](#m6k-infinix-soak-and-interrupted-oppo-workload) · [OPPO soak](#m6k-oppo-soak-repeat) · [Other modes](#m6k-live-draw-only-and-terminal) · [Cleanup](#m6k-final-device-state) ·
[Install repair](#m6k-installed-package-repair)

## M6k SDK 36.0 runtime qualification (2026-12-27)

See [M6k](../m6k-runtime.md) for the results, workload and scope. The binary is the
unmodified M6j FPSPACK2 file. Both devices are physical ARM64 phones; the
Infinix's local ADB transport happens to be named `emulator-5554`. OPPO used
wireless ADB. Each section below includes the outer command and exit code.
A nested exit of 1 for a missing PID, channel or layer can be the expected
absence check. Output from separate devices is grouped by check.

### Identity, kit and live smoke

The first OPPO run was inconclusive in stationary Settings (exit 3). The
Settings → Home transition produced positive task FPS. After a user reboot,
the wireless port changed; repeat the identity, smoke and offline review at
the new address. The raw kit replies come from each saved result.json.

<details>
<summary>Transcript 1 · 936 lines</summary>

```text
$ python3 -B -S - <<'PY'
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import subprocess, sys
base = Path('target/m6/kits')
zipfile = base / 'fps-sdk36.0.zip'
assert sha256(zipfile.read_bytes()).hexdigest() == '68c4feb31036ef9c4d4bc0d271a8e1ddfae271352a8e78c38729339da7a7594c'
root = Path('target/m6/m6k/sdk36.0')
root.mkdir(parents=True)
with ZipFile(zipfile) as z:
    z.extractall(root)
assert (root/'preparation.json').read_bytes() == (base/'36.0.json').read_bytes()
assert (root/'fps-overlay').read_bytes() == Path('target/m6/candidate/fps-overlay').read_bytes()
subprocess.run([sys.executable,'-B','-S', 'run.py','check'], cwd=root, check=True)
PY
M6j SDK 36.0 package 9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324 verified; qualification pending
exit=0
$ adb -s emulator-5554 shell 'id; getprop ro.product.model; getprop ro.build.fingerprint; getprop ro.build.version.sdk_full; getconf PAGE_SIZE; getenforce; pidof fps-overlay; dumpsys battery | grep -E "level|powered|temperature"; dumpsys power | grep mWakefulness=; dumpsys window | grep -E "mCurrentFocus|mShowingLockscreen|mDreamingLockscreen"'
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
Infinix X6873
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
36.0
4096
Enforcing
  AC powered: true
  USB powered: false
  Wireless powered: false
  Dock powered: false
  level: 29
  temperature: 384
  Capacity level: 3
  mWakefulness=Awake
  mCurrentFocus=Window{83182a2 u0 example.app5/example.app5.MainActivity}
    mShowingDream=false mDreamingLockscreen=false
exit=0
$ python3 -B -S target/m6/m6k/sdk36.0/run.py run --serial emulator-5554 --kind physical --live
M6j SDK 36.0 package 9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324 verified; qualification pending
Evidence: /data/data/com.termux/files/home/fps-overlay/target/m6/m6k/evidence/m6j-36.0-8ckhmg2g
{
  "live": {
    "downgrade": "none",
    "metric": "task_fps",
    "mode": "full",
    "provider": "window_manager",
    "samples": 8,
    "state": "active"
  },
  "passive": {
    "eligible": [
      "full",
      "draw"
    ],
    "profile": true
  },
  "status": "passed",
  "target": {
    "abi": "arm64-v8a",
    "fingerprint": "Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys",
    "page": 4096,
    "sdk": "36",
    "sdk_full": "36.0",
    "selinux": "Enforcing",
    "uid": 2000
  }
}
exit=0
$ python3 -B -S - <<'PY'
import json, shlex
from pathlib import Path
rows = json.loads(Path('/data/data/com.termux/files/home/fps-overlay/target/m6/m6k/evidence/m6j-36.0-8ckhmg2g/result.json').read_text())['commands']
for r in rows:
    print('$', shlex.join(r['argv']))
    print(r['stdout'],r['stderr'],sep='',end='')
    print('exit=' + str(r['exit']))
PY
$ adb -s emulator-5554 get-serialno
emulator-5554
exit=0
$ adb -s emulator-5554 shell getprop ro.build.version.sdk
36
exit=0
$ adb -s emulator-5554 shell getprop ro.build.version.sdk_full
36.0
exit=0
$ adb -s emulator-5554 shell getprop ro.product.cpu.abi
arm64-v8a
exit=0
$ adb -s emulator-5554 shell getconf PAGE_SIZE
4096
exit=0
$ adb -s emulator-5554 shell id -u
2000
exit=0
$ adb -s emulator-5554 shell getenforce
Enforcing
exit=0
$ adb -s emulator-5554 shell getprop ro.build.fingerprint
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb -s emulator-5554 shell pidof fps-overlay
exit=1
$ adb -s emulator-5554 shell mktemp -d /data/local/tmp/fps-m6j.XXXXXXXX
/data/local/tmp/fps-m6j.qduMnWBv
exit=0
$ adb -s emulator-5554 push fps-overlay /data/local/tmp/fps-m6j.qduMnWBv/fps-overlay
fps-overlay: 1 file pushed, 0 skipped. 127.9 MB/s (1892376 bytes in 0.014s)
exit=0
$ adb -s emulator-5554 shell chmod 700 /data/local/tmp/fps-m6j.qduMnWBv/fps-overlay
exit=0
$ adb -s emulator-5554 shell sha256sum /data/local/tmp/fps-m6j.qduMnWBv/fps-overlay
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/fps-m6j.qduMnWBv/fps-overlay
exit=0
$ adb -s emulator-5554 shell /data/local/tmp/fps-m6j.qduMnWBv/fps-overlay --compat
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
$ adb -s emulator-5554 get-serialno
emulator-5554
exit=0
$ adb -s emulator-5554 shell getprop ro.build.version.sdk
36
exit=0
$ adb -s emulator-5554 shell getprop ro.build.version.sdk_full
36.0
exit=0
$ adb -s emulator-5554 shell getprop ro.product.cpu.abi
arm64-v8a
exit=0
$ adb -s emulator-5554 shell getconf PAGE_SIZE
4096
exit=0
$ adb -s emulator-5554 shell id -u
2000
exit=0
$ adb -s emulator-5554 shell getenforce
Enforcing
exit=0
$ adb -s emulator-5554 shell getprop ro.build.fingerprint
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb -s emulator-5554 shell /data/local/tmp/fps-m6j.qduMnWBv/fps-overlay --verbose --hold-secs 4
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=17763 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=17760 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=2 (children=Some([2]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=2 fps=106 samples=1 avg=106 min=106 max=106
live fps task=2 fps=120 samples=2 avg=113 min=106 max=120
live fps task=2 fps=100 samples=3 avg=109 min=100 max=120
live fps task=2 fps=60 samples=4 avg=97 min=60 max=120
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=2 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=270 (stats reset)
FPS callback registered task=270 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=270 fps=20 samples=1 avg=20 min=20 max=20
live fps task=270 fps=92 samples=2 avg=56 min=20 max=92
live fps task=270 fps=90 samples=3 avg=67 min=20 max=92
live fps task=270 fps=63 samples=4 avg=66 min=20 max=92
loop done presented=10 skipped=0 wakeups=20
FPS callback unregistered task=270 generation=2
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb -s emulator-5554 shell rm -f /data/local/tmp/fps-m6j.qduMnWBv/fps-overlay
exit=0
$ adb -s emulator-5554 shell rmdir /data/local/tmp/fps-m6j.qduMnWBv
exit=0
$ adb -s emulator-5554 get-serialno
emulator-5554
exit=0
$ adb -s emulator-5554 shell getprop ro.build.version.sdk
36
exit=0
$ adb -s emulator-5554 shell getprop ro.build.version.sdk_full
36.0
exit=0
$ adb -s emulator-5554 shell getprop ro.product.cpu.abi
arm64-v8a
exit=0
$ adb -s emulator-5554 shell getconf PAGE_SIZE
4096
exit=0
$ adb -s emulator-5554 shell id -u
2000
exit=0
$ adb -s emulator-5554 shell getenforce
Enforcing
exit=0
$ adb -s emulator-5554 shell getprop ro.build.fingerprint
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb -s emulator-5554 shell pidof fps-overlay
exit=1
exit=0
$ python3 -B -S scripts/m6j_kit.py review target/m6/m6k/evidence/m6j-36.0-8ckhmg2g --sdk 36.0 --serial emulator-5554 --kind physical --prepared target/m6/kits/36.0.json
M6j 36.0 physical emulator-5554 smoke only; qualification pending
{
  "live": {
    "downgrade": "none",
    "metric": "task_fps",
    "mode": "full",
    "provider": "window_manager",
    "samples": 8,
    "state": "active"
  },
  "passive": {
    "eligible": [
      "full",
      "draw"
    ],
    "profile": true
  },
  "status": "passed",
  "target": {
    "abi": "arm64-v8a",
    "fingerprint": "Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys",
    "page": 4096,
    "sdk": "36",
    "sdk_full": "36.0",
    "selinux": "Enforcing",
    "uid": 2000
  }
}
exit=0
$ timeout 12 adb connect OPPO_WIFI_2
connected to OPPO_WIFI_2
exit=0
$ adb devices -l
List of devices attached
OPPO_WIFI_2   device product:CPH2819 model:CPH2819 device:OP62A3L1 transport_id:2
emulator-5554          device product:X6873-OP model:Infinix_X6873 device:Infinix-X6873 transport_id:1

exit=0
$ adb -s OPPO_WIFI_2 shell 'id; getprop ro.product.model; getprop ro.build.fingerprint; getprop ro.build.version.sdk_full; getconf PAGE_SIZE; getenforce; pidof fps-overlay; dumpsys battery | grep -E "level|powered|temperature"; dumpsys power | grep mWakefulness=; dumpsys window | grep -E "mCurrentFocus|mShowingLockscreen|mDreamingLockscreen"'
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
CPH2819
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
36.0
4096
Enforcing
  AC powered: false
  USB powered: false
  Wireless powered: false
  Dock powered: false
  level: 40
  temperature: 315
  Capacity level: 3
  mWakefulness=Awake
  mCurrentFocus=Window{192d316 u0 com.android.settings/com.android.settings.SubSettings}
    mShowingDream=false mDreamingLockscreen=false
exit=0
$ python3 -B -S target/m6/m6k/sdk36.0/run.py run --serial OPPO_WIFI_2 --kind physical --live
M6j SDK 36.0 package 9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324 verified; qualification pending
Evidence: /data/data/com.termux/files/home/fps-overlay/target/m6/m6k/evidence/m6j-36.0-01xjsb4j
{
  "live": {
    "downgrade": "none",
    "metric": "task_fps",
    "mode": "full",
    "provider": "window_manager",
    "samples": 0,
    "state": "waiting reason=first sample"
  },
  "passive": {
    "eligible": [
      "full",
      "draw"
    ],
    "profile": true
  },
  "status": "inconclusive",
  "target": {
    "abi": "arm64-v8a",
    "fingerprint": "OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys",
    "page": 4096,
    "sdk": "36",
    "sdk_full": "36.0",
    "selinux": "Enforcing",
    "uid": 2000
  }
}
exit=3
$ python3 -B -S - <<'PY'
import json, shlex
from pathlib import Path
rows = json.loads(Path('/data/data/com.termux/files/home/fps-overlay/target/m6/m6k/evidence/m6j-36.0-01xjsb4j/result.json').read_text())['commands']
for r in rows:
    print('$', shlex.join(r['argv']))
    print(r['stdout'],r['stderr'],sep='',end='')
    print('exit=' + str(r['exit']))
PY
$ adb -s OPPO_WIFI_2 get-serialno
OPPO_WIFI_2
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.build.version.sdk
36
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.build.version.sdk_full
36.0
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.product.cpu.abi
arm64-v8a
exit=0
$ adb -s OPPO_WIFI_2 shell getconf PAGE_SIZE
4096
exit=0
$ adb -s OPPO_WIFI_2 shell id -u
2000
exit=0
$ adb -s OPPO_WIFI_2 shell getenforce
Enforcing
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.build.fingerprint
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb -s OPPO_WIFI_2 shell pidof fps-overlay
exit=1
$ adb -s OPPO_WIFI_2 shell mktemp -d /data/local/tmp/fps-m6j.XXXXXXXX
/data/local/tmp/fps-m6j.MTiW62gt
exit=0
$ adb -s OPPO_WIFI_2 push fps-overlay /data/local/tmp/fps-m6j.MTiW62gt/fps-overlay
fps-overlay: 1 file pushed, 0 skipped. 18.4 MB/s (1892376 bytes in 0.098s)
exit=0
$ adb -s OPPO_WIFI_2 shell chmod 700 /data/local/tmp/fps-m6j.MTiW62gt/fps-overlay
exit=0
$ adb -s OPPO_WIFI_2 shell sha256sum /data/local/tmp/fps-m6j.MTiW62gt/fps-overlay
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/fps-m6j.MTiW62gt/fps-overlay
exit=0
$ adb -s OPPO_WIFI_2 shell /data/local/tmp/fps-m6j.MTiW62gt/fps-overlay --compat
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb -s OPPO_WIFI_2 get-serialno
OPPO_WIFI_2
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.build.version.sdk
36
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.build.version.sdk_full
36.0
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.product.cpu.abi
arm64-v8a
exit=0
$ adb -s OPPO_WIFI_2 shell getconf PAGE_SIZE
4096
exit=0
$ adb -s OPPO_WIFI_2 shell id -u
2000
exit=0
$ adb -s OPPO_WIFI_2 shell getenforce
Enforcing
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.build.fingerprint
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb -s OPPO_WIFI_2 shell /data/local/tmp/fps-m6j.MTiW62gt/fps-overlay --verbose --hold-secs 4
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=3985 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=3982 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=circle buffer=112x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8882 (children=Some([8882]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8882 (stats reset)
FPS callback registered task=8882 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=1 skipped=0 wakeups=0
FPS callback unregistered task=8882 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb -s OPPO_WIFI_2 shell rm -f /data/local/tmp/fps-m6j.MTiW62gt/fps-overlay
exit=0
$ adb -s OPPO_WIFI_2 shell rmdir /data/local/tmp/fps-m6j.MTiW62gt
exit=0
$ adb -s OPPO_WIFI_2 get-serialno
OPPO_WIFI_2
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.build.version.sdk
36
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.build.version.sdk_full
36.0
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.product.cpu.abi
arm64-v8a
exit=0
$ adb -s OPPO_WIFI_2 shell getconf PAGE_SIZE
4096
exit=0
$ adb -s OPPO_WIFI_2 shell id -u
2000
exit=0
$ adb -s OPPO_WIFI_2 shell getenforce
Enforcing
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.build.fingerprint
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb -s OPPO_WIFI_2 shell pidof fps-overlay
exit=1
exit=0
$ python3 -B -S scripts/m6j_kit.py review target/m6/m6k/evidence/m6j-36.0-01xjsb4j --sdk 36.0 --serial OPPO_WIFI_2 --kind physical --prepared target/m6/kits/36.0.json
M6j 36.0 physical OPPO_WIFI_2 smoke only; qualification pending
{
  "live": {
    "downgrade": "none",
    "metric": "task_fps",
    "mode": "full",
    "provider": "window_manager",
    "samples": 0,
    "state": "waiting reason=first sample"
  },
  "passive": {
    "eligible": [
      "full",
      "draw"
    ],
    "profile": true
  },
  "status": "inconclusive",
  "target": {
    "abi": "arm64-v8a",
    "fingerprint": "OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys",
    "page": 4096,
    "sdk": "36",
    "sdk_full": "36.0",
    "selinux": "Enforcing",
    "uid": 2000
  }
}
exit=3
$ python3 -B -S - <<'PY'
import subprocess, sys, time
cmd = ['adb','-s','OPPO_WIFI_2','shell']
with subprocess.Popen([sys.executable,'-B','-S','target/m6/m6k/sdk36.0/run.py','run','--serial',cmd[2],'--kind','physical','--live']) as job:
    end = time.monotonic() + 10
    while job.poll() is None and time.monotonic() < end:
        if subprocess.run(cmd+['pidof','fps-overlay'],timeout=4).returncode == 0:
            time.sleep(1)
            print('OPPO: transition Settings -> Home', flush=True)
            subprocess.run(cmd+['input','keyevent','KEYCODE_HOME'],check=True,timeout=4)
            break
        time.sleep(.15)
    sys.exit(job.wait(timeout=50))
PY
M6j SDK 36.0 package 9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324 verified; qualification pending
Evidence: /data/data/com.termux/files/home/fps-overlay/target/m6/m6k/evidence/m6j-36.0-dodhbxgs
4537
OPPO: transition Settings -> Home
{
  "live": {
    "downgrade": "none",
    "metric": "task_fps",
    "mode": "full",
    "provider": "window_manager",
    "samples": 2,
    "state": "active"
  },
  "passive": {
    "eligible": [
      "full",
      "draw"
    ],
    "profile": true
  },
  "status": "passed",
  "target": {
    "abi": "arm64-v8a",
    "fingerprint": "OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys",
    "page": 4096,
    "sdk": "36",
    "sdk_full": "36.0",
    "selinux": "Enforcing",
    "uid": 2000
  }
}
exit=0
$ python3 -B -S - <<'PY'
import json, shlex
from pathlib import Path
rows = json.loads(Path('/data/data/com.termux/files/home/fps-overlay/target/m6/m6k/evidence/m6j-36.0-dodhbxgs/result.json').read_text())['commands']
for r in rows:
    print('$', shlex.join(r['argv']))
    print(r['stdout'],r['stderr'],sep='',end='')
    print('exit=' + str(r['exit']))
PY
$ adb -s OPPO_WIFI_2 get-serialno
OPPO_WIFI_2
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.build.version.sdk
36
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.build.version.sdk_full
36.0
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.product.cpu.abi
arm64-v8a
exit=0
$ adb -s OPPO_WIFI_2 shell getconf PAGE_SIZE
4096
exit=0
$ adb -s OPPO_WIFI_2 shell id -u
2000
exit=0
$ adb -s OPPO_WIFI_2 shell getenforce
Enforcing
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.build.fingerprint
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb -s OPPO_WIFI_2 shell pidof fps-overlay
exit=1
$ adb -s OPPO_WIFI_2 shell mktemp -d /data/local/tmp/fps-m6j.XXXXXXXX
/data/local/tmp/fps-m6j.fkzsmNQ4
exit=0
$ adb -s OPPO_WIFI_2 push fps-overlay /data/local/tmp/fps-m6j.fkzsmNQ4/fps-overlay
fps-overlay: 1 file pushed, 0 skipped. 223.3 MB/s (1892376 bytes in 0.008s)
exit=0
$ adb -s OPPO_WIFI_2 shell chmod 700 /data/local/tmp/fps-m6j.fkzsmNQ4/fps-overlay
exit=0
$ adb -s OPPO_WIFI_2 shell sha256sum /data/local/tmp/fps-m6j.fkzsmNQ4/fps-overlay
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/fps-m6j.fkzsmNQ4/fps-overlay
exit=0
$ adb -s OPPO_WIFI_2 shell /data/local/tmp/fps-m6j.fkzsmNQ4/fps-overlay --compat
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb -s OPPO_WIFI_2 get-serialno
OPPO_WIFI_2
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.build.version.sdk
36
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.build.version.sdk_full
36.0
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.product.cpu.abi
arm64-v8a
exit=0
$ adb -s OPPO_WIFI_2 shell getconf PAGE_SIZE
4096
exit=0
$ adb -s OPPO_WIFI_2 shell id -u
2000
exit=0
$ adb -s OPPO_WIFI_2 shell getenforce
Enforcing
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.build.fingerprint
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb -s OPPO_WIFI_2 shell /data/local/tmp/fps-m6j.fkzsmNQ4/fps-overlay --verbose --hold-secs 4
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=4541 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=4537 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=circle buffer=112x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8882 (children=Some([8882]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8882 (stats reset)
FPS callback registered task=8882 generation=1; waiting for first sample
input attached fd=16 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=8882 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8827 (stats reset)
FPS callback registered task=8827 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=8827 fps=24 samples=1 avg=24 min=24 max=24
live fps task=8827 fps=13 samples=2 avg=18 min=13 max=24
loop done presented=3 skipped=0 wakeups=7
FPS callback unregistered task=8827 generation=2
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb -s OPPO_WIFI_2 shell rm -f /data/local/tmp/fps-m6j.fkzsmNQ4/fps-overlay
exit=0
$ adb -s OPPO_WIFI_2 shell rmdir /data/local/tmp/fps-m6j.fkzsmNQ4
exit=0
$ adb -s OPPO_WIFI_2 get-serialno
OPPO_WIFI_2
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.build.version.sdk
36
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.build.version.sdk_full
36.0
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.product.cpu.abi
arm64-v8a
exit=0
$ adb -s OPPO_WIFI_2 shell getconf PAGE_SIZE
4096
exit=0
$ adb -s OPPO_WIFI_2 shell id -u
2000
exit=0
$ adb -s OPPO_WIFI_2 shell getenforce
Enforcing
exit=0
$ adb -s OPPO_WIFI_2 shell getprop ro.build.fingerprint
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb -s OPPO_WIFI_2 shell pidof fps-overlay
exit=1
exit=0
$ python3 -B -S scripts/m6j_kit.py review target/m6/m6k/evidence/m6j-36.0-dodhbxgs --sdk 36.0 --serial OPPO_WIFI_2 --kind physical --prepared target/m6/kits/36.0.json
M6j 36.0 physical OPPO_WIFI_2 smoke only; qualification pending
{
  "live": {
    "downgrade": "none",
    "metric": "task_fps",
    "mode": "full",
    "provider": "window_manager",
    "samples": 2,
    "state": "active"
  },
  "passive": {
    "eligible": [
      "full",
      "draw"
    ],
    "profile": true
  },
  "status": "passed",
  "target": {
    "abi": "arm64-v8a",
    "fingerprint": "OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys",
    "page": 4096,
    "sdk": "36",
    "sdk_full": "36.0",
    "selinux": "Enforcing",
    "uid": 2000
  }
}
exit=0
$ timeout 9 adb connect OPPO_WIFI_3
connected to OPPO_WIFI_3
exit=0
$ adb devices -l
List of devices attached
OPPO_WIFI_3   device product:CPH2819 model:CPH2819 device:OP62A3L1 transport_id:3
emulator-5554          device product:X6873-OP model:Infinix_X6873 device:Infinix-X6873 transport_id:1

exit=0
$ adb -s OPPO_WIFI_3 shell 'id; getprop ro.product.model; getprop ro.build.fingerprint; getprop ro.build.version.sdk_full; getconf PAGE_SIZE; getenforce; pidof fps-overlay; dumpsys battery | grep -E "level|powered|temperature"; dumpsys power | grep mWakefulness=; dumpsys window | grep -E "mCurrentFocus|mShowingLockscreen|mDreamingLockscreen"'
uid=2000(shell) gid=2000(shell) groups=2000(shell),1004(input),1007(log),1011(adb),1015(sdcard_rw),1028(sdcard_r),1078(ext_data_rw),1079(ext_obb_rw),3001(net_bt_admin),3002(net_bt),3003(inet),3006(net_bw_stats),3009(readproc),3011(uhid),3012(readtracefs) context=u:r:shell:s0
CPH2819
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
36.0
4096
Enforcing
  AC powered: false
  USB powered: false
  Wireless powered: false
  Dock powered: false
  level: 37
  temperature: 380
  Capacity level: 3
  mWakefulness=Awake
  mCurrentFocus=Window{b2b3fd7 u0 com.android.settings/com.android.settings.SubSettings}
    mShowingDream=false mDreamingLockscreen=false
exit=0
$ adb -s OPPO_WIFI_3 shell 'wm size; wm density; cmd window user-rotation; cmd window fixed-to-user-rotation; settings get system accelerometer_rotation; settings get system user_rotation; settings get system screen_off_timeout; dumpsys window policy | grep -e showing= -e inputRestricted= -e mShowingLockscreen -e isStatusBarKeyguard | head -8; dumpsys activity activities | grep topResumedActivity | head -1'
Physical size: 720x1570
Physical density: 320
lock 0
default
0
0
1800000
      showing=false
      inputRestricted=false
    topResumedActivity=ActivityRecord{49598052 u0 com.android.settings/.SubSettings t8897}
exit=0
$ python3 -B -S - <<'PY'
import subprocess, sys, time
cmd = ['adb','-s','OPPO_WIFI_3','shell']
with subprocess.Popen([sys.executable,'-B','-S','target/m6/m6k/sdk36.0/run.py','run','--serial',cmd[2],'--kind','physical','--live']) as job:
    end = time.monotonic() + 10
    while job.poll() is None and time.monotonic() < end:
        if subprocess.run(cmd+['pidof','fps-overlay'],timeout=4).returncode == 0:
            time.sleep(1)
            print('OPPO: transition Settings -> Home', flush=True)
            subprocess.run(cmd+['input','keyevent','KEYCODE_HOME'],check=True,timeout=4)
            break
        time.sleep(.15)
    sys.exit(job.wait(timeout=50))
PY
M6j SDK 36.0 package 9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324 verified; qualification pending
Evidence: /data/data/com.termux/files/home/fps-overlay/target/m6/m6k/evidence/m6j-36.0-p346pixj
15211
OPPO: transition Settings -> Home
{
  "live": {
    "downgrade": "none",
    "metric": "task_fps",
    "mode": "full",
    "provider": "window_manager",
    "samples": 2,
    "state": "active"
  },
  "passive": {
    "eligible": [
      "full",
      "draw"
    ],
    "profile": true
  },
  "status": "passed",
  "target": {
    "abi": "arm64-v8a",
    "fingerprint": "OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys",
    "page": 4096,
    "sdk": "36",
    "sdk_full": "36.0",
    "selinux": "Enforcing",
    "uid": 2000
  }
}
exit=0
$ python3 -B -S - <<'PY'
import json, shlex
from pathlib import Path
rows = json.loads(Path('/data/data/com.termux/files/home/fps-overlay/target/m6/m6k/evidence/m6j-36.0-p346pixj/result.json').read_text())['commands']
for r in rows:
    print('$', shlex.join(r['argv']))
    print(r['stdout'],r['stderr'],sep='',end='')
    print('exit=' + str(r['exit']))
PY
$ adb -s OPPO_WIFI_3 get-serialno
OPPO_WIFI_3
exit=0
$ adb -s OPPO_WIFI_3 shell getprop ro.build.version.sdk
36
exit=0
$ adb -s OPPO_WIFI_3 shell getprop ro.build.version.sdk_full
36.0
exit=0
$ adb -s OPPO_WIFI_3 shell getprop ro.product.cpu.abi
arm64-v8a
exit=0
$ adb -s OPPO_WIFI_3 shell getconf PAGE_SIZE
4096
exit=0
$ adb -s OPPO_WIFI_3 shell id -u
2000
exit=0
$ adb -s OPPO_WIFI_3 shell getenforce
Enforcing
exit=0
$ adb -s OPPO_WIFI_3 shell getprop ro.build.fingerprint
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb -s OPPO_WIFI_3 shell pidof fps-overlay
exit=1
$ adb -s OPPO_WIFI_3 shell mktemp -d /data/local/tmp/fps-m6j.XXXXXXXX
/data/local/tmp/fps-m6j.DpHnEXk9
exit=0
$ adb -s OPPO_WIFI_3 push fps-overlay /data/local/tmp/fps-m6j.DpHnEXk9/fps-overlay
fps-overlay: 1 file pushed, 0 skipped. 77.0 MB/s (1892376 bytes in 0.023s)
exit=0
$ adb -s OPPO_WIFI_3 shell chmod 700 /data/local/tmp/fps-m6j.DpHnEXk9/fps-overlay
exit=0
$ adb -s OPPO_WIFI_3 shell sha256sum /data/local/tmp/fps-m6j.DpHnEXk9/fps-overlay
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/fps-m6j.DpHnEXk9/fps-overlay
exit=0
$ adb -s OPPO_WIFI_3 shell /data/local/tmp/fps-m6j.DpHnEXk9/fps-overlay --compat
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb -s OPPO_WIFI_3 get-serialno
OPPO_WIFI_3
exit=0
$ adb -s OPPO_WIFI_3 shell getprop ro.build.version.sdk
36
exit=0
$ adb -s OPPO_WIFI_3 shell getprop ro.build.version.sdk_full
36.0
exit=0
$ adb -s OPPO_WIFI_3 shell getprop ro.product.cpu.abi
arm64-v8a
exit=0
$ adb -s OPPO_WIFI_3 shell getconf PAGE_SIZE
4096
exit=0
$ adb -s OPPO_WIFI_3 shell id -u
2000
exit=0
$ adb -s OPPO_WIFI_3 shell getenforce
Enforcing
exit=0
$ adb -s OPPO_WIFI_3 shell getprop ro.build.fingerprint
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb -s OPPO_WIFI_3 shell /data/local/tmp/fps-m6j.DpHnEXk9/fps-overlay --verbose --hold-secs 4
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=15269 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=15265 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=circle buffer=112x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=5 (children=Some([5]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=5 (stats reset)
FPS callback registered task=5 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=6 samples=1 avg=6 min=6 max=6
live fps task=5 fps=5 samples=3 avg=6 min=5 max=6
loop done presented=4 skipped=0 wakeups=7
FPS callback unregistered task=5 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb -s OPPO_WIFI_3 shell rm -f /data/local/tmp/fps-m6j.DpHnEXk9/fps-overlay
exit=0
$ adb -s OPPO_WIFI_3 shell rmdir /data/local/tmp/fps-m6j.DpHnEXk9
exit=0
$ adb -s OPPO_WIFI_3 get-serialno
OPPO_WIFI_3
exit=0
$ adb -s OPPO_WIFI_3 shell getprop ro.build.version.sdk
36
exit=0
$ adb -s OPPO_WIFI_3 shell getprop ro.build.version.sdk_full
36.0
exit=0
$ adb -s OPPO_WIFI_3 shell getprop ro.product.cpu.abi
arm64-v8a
exit=0
$ adb -s OPPO_WIFI_3 shell getconf PAGE_SIZE
4096
exit=0
$ adb -s OPPO_WIFI_3 shell id -u
2000
exit=0
$ adb -s OPPO_WIFI_3 shell getenforce
Enforcing
exit=0
$ adb -s OPPO_WIFI_3 shell getprop ro.build.fingerprint
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb -s OPPO_WIFI_3 shell pidof fps-overlay
exit=1
exit=0
$ python3 -B -S scripts/m6j_kit.py review target/m6/m6k/evidence/m6j-36.0-p346pixj --sdk 36.0 --serial OPPO_WIFI_3 --kind physical --prepared target/m6/kits/36.0.json
M6j 36.0 physical OPPO_WIFI_3 smoke only; qualification pending
{
  "live": {
    "downgrade": "none",
    "metric": "task_fps",
    "mode": "full",
    "provider": "window_manager",
    "samples": 2,
    "state": "active"
  },
  "passive": {
    "eligible": [
      "full",
      "draw"
    ],
    "profile": true
  },
  "status": "passed",
  "target": {
    "abi": "arm64-v8a",
    "fingerprint": "OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys",
    "page": 4096,
    "sdk": "36",
    "sdk_full": "36.0",
    "selinux": "Enforcing",
    "uid": 2000
  }
}
exit=0
```

</details>

### M6k setup and interrupted runs

The first Infinix scroll guard failed; the OPPO had a temporary 303 density
override and stopped before staging. After reboot its density was 320. The
updated guard tracks the Settings component rather than a window token. A
subsequent Infinix cold series lost the controlled workload. Neither its
measurements nor the failed restart attempt count toward qualification.

<details>
<summary>Transcript 2 · 1,202 lines</summary>

```text
$ python3 -B -u tests/m6k_device.py restart --profile infinix --serial emulator-5554 --scroll
ANDROID_SERIAL=emulator-5554 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep -m1 "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.00cf7d82'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.00cf7d82/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 155.2 MB/s (1892376 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.00cf7d82/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.00cf7d82/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.00cf7d82/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.00cf7d82/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.00cf7d82/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.00cf7d82/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
$ adb shell 'am start -W -a android.settings.MANAGE_APPLICATIONS_SETTINGS'
Starting: Intent { act=android.settings.MANAGE_APPLICATIONS_SETTINGS }
Status: ok
LaunchState: WARM
Activity: com.android.settings/.Settings$ManageApplicationsActivity
TotalTime: 646
WaitTime: 674
Complete
exit=0
$ adb shell 'dumpsys window | grep -m1 mCurrentFocus='
  mCurrentFocus=Window{8dabc3b u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
Failed to write while dumping service window: Broken pipe
exit=0
$$  adb shell 'dumpsys window | grep -m1 mCurrentFocus= | grep -Fq '"'"'mCurrentFocus=Window{8dabc3b u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
Failed to write while dumping service window: Broken pipe'"'"' && input swipe 612 2040 612 906 640'adb get-serialno

emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.00cf7d82/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.00cf7d82/fps-overlay
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb push tests/m5g_measure.sh /data/local/tmp/m6k.00cf7d82/measure.sh
tests/m5g_measure.sh: 1 file pushed, 0 skipped. 8.7 MB/s (3315 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.00cf7d82/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.00cf7d82/measure.sh'
0ea1856bd8e1208506b2a60a560020759a69f4edf5e048519c9cf9848b2e753e  /data/local/tmp/m6k.00cf7d82/measure.sh
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
M6k measurement: /data/data/com.termux/files/home/fps-overlay/target/m6/m6k/measure/infinix-restart-1798379455724712581
$ adb shell 'nohup /data/local/tmp/m6k.00cf7d82/fps-overlay --stats --verbose --hold-secs 20 >/data/local/tmp/m6k.00cf7d82/session.log 2>&1 </dev/null & echo $!'
Failed to write while dumping service window: Broken pipe
26005
exit=0exit=0

$ adb shell 'for i in $(seq 1 60); do grep -q "^live fps task=" /data/local/tmp/m6k.00cf7d82/session.log && exit 0; sleep .1; done; exit 1'
$ adb shell 'dumpsys window | grep -m1 mCurrentFocus= | grep -Fq '"'"'mCurrentFocus=Window{8dabc3b u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
Failed to write while dumping service window: Broken pipe'"'"' && input swipe 612 906 612 2040 640'
exit=0
$ adb shell 'cat /proc/26005/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'cat /data/local/tmp/m6k.00cf7d82/session.log'
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=26010 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=26005 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=357 (children=Some([357]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=357 (stats reset)
FPS callback registered task=357 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=20s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=357 fps=144 samples=1 avg=144 min=144 max=144
exit=0
$ adb shell 'test "$(readlink /proc/26005/exe)" = /data/local/tmp/m6k.00cf7d82/fps-overlay && kill -KILL 26005'
exit=0
Failed to write while dumping service window: Broken pipe
exit=0
$ adb shell 'dumpsys window | grep -m1 mCurrentFocus= | grep -Fq '"'"'mCurrentFocus=Window{8dabc3b u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
Failed to write while dumping service window: Broken pipe'"'"' && input swipe 612 2040 612 906 640'
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS exact staged process killed; dispatcher, layer and probe absent
$ adb shell 'cd /data/local/tmp/m6k.00cf7d82 || exit 1; rm -f measure.log measure.rc || exit 1; nohup sh -c '"'"'sh measure.sh smoke >measure.log 2>&1; echo $? >measure.rc'"'"' </dev/null >/dev/null 2>&1 & echo $!'
Failed to write while dumping service window: Broken pipe
26138
exit=0
$ adb shell 'cd /data/local/tmp/m6k.00cf7d82 || exit 1; if test -s measure.rc; then cat measure.rc; else echo running; fi; cat measure.log' (poll until exit)
exit=0
$ adb shell 'dumpsys window | grep -m1 mCurrentFocus= | grep -Fq '"'"'mCurrentFocus=Window{8dabc3b u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
Failed to write while dumping service window: Broken pipe'"'"' && input swipe 612 906 612 2040 640'
Failed to write while dumping service window: Broken pipe
exit=0
$ adb shell 'dumpsys window | grep -m1 mCurrentFocus= | grep -Fq '"'"'mCurrentFocus=Window{8dabc3b u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
Failed to write while dumping service window: Broken pipe'"'"' && input swipe 612 2040 612 906 640'
Failed to write while dumping service window: Broken pipe
exit=0
launch 1 pid=26141 start=43777.34 ready=43778.03 first=43778.06
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=26144 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=26141 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=357 (children=Some([357]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=357 (stats reset)
FPS callback registered task=357 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=357 fps=111 samples=1 avg=111 min=111 max=111
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=357 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=357 fps=99 samples=3 avg=114 min=99 max=134
fps_changes=3
stopped 1 exit=0
measure.sh exit=0
$ adb get-serialno
$ adb shell 'dumpsys window | grep -m1 mCurrentFocus= | grep -Fq '"'"'mCurrentFocus=Window{8dabc3b u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
Failed to write while dumping service window: Broken pipe'"'"' && input swipe 612 906 612 2040 640'
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.00cf7d82/fps-overlay'
Failed to write while dumping service window: Broken pipe
exit=1
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.00cf7d82/fps-overlay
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
ready ms n=1 min=690 median=690 p90=690 p95=690 max=690
first observed live FPS ms n=1 min=720 median=720 p90=720 p95=720 max=720
PASS restart, full live with touch, verified callbacks and SIGTERM
$ adb shell 'dumpsys window | grep -m1 mCurrentFocus='
  mCurrentFocus=Window{f307391 u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
Failed to write while dumping service window: Broken pipe
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.00cf7d82/fps-overlay /data/local/tmp/m6k.00cf7d82/measure.sh /data/local/tmp/m6k.00cf7d82/measure.rc /data/local/tmp/m6k.00cf7d82/measure.log /data/local/tmp/m6k.00cf7d82/session.log /data/local/tmp/m6k.00cf7d82/fps_overlay.sh /data/local/tmp/m6k.00cf7d82/fps_overlay.log /data/local/tmp/m6k.00cf7d82/state /data/local/tmp/m6k.00cf7d82/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.00cf7d82'
exit=0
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep -m1 "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 76, in scroll
    shell(cmd)
    ~~~~~^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5c_device.py", line 45, in shell
    return adb('shell', command, **kw)
  File "/data/data/com.termux/files/home/fps-overlay/tests/m5c_device.py", line 40, in adb
    assert result.returncode == expect, result.stdout
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Failed to write while dumping service window: Broken pipe


The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 138, in <module>
    main()
    ~~~~^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 130, in main
    with motion(profile, args.action) if args.scroll else nullcontext():
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/usr/lib/python3.14/contextlib.py", line 148, in __exit__
    next(self.gen)
    ~~~~^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 93, in motion
    raise RuntimeError('controlled scrolling interrupted') from failures[0]
RuntimeError: controlled scrolling interrupted
exit=1
$ python3 -B -u tests/m6k_device.py restart --profile oppo --serial OPPO_WIFI_2 --scroll
ANDROID_SERIAL=OPPO_WIFI_2 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
$ adb get-serialno
OPPO_WIFI_2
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
Override density: 303
exit=0
Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 138, in <module>
    main()
    ~~~~^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 127, in main
    before = preflight(args.serial, profile)
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 29, in preflight
    assert profile.preflight() == 4096
           ~~~~~~~~~~~~~~~~~^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/device_profile.py", line 64, in preflight
    assert values.get('Override', values.get('Physical')) == expected, values
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: {'Physical': '320', 'Override': '303'}
exit=1
$ python3 -B -u tests/m6k_device.py cold --profile infinix --serial emulator-5554 --scroll
ANDROID_SERIAL=emulator-5554 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.551a8042'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.551a8042/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 150.9 MB/s (1892376 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.551a8042/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.551a8042/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.551a8042/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.551a8042/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.551a8042/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.551a8042/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
$ adb shell 'am start -W -a android.settings.MANAGE_APPLICATIONS_SETTINGS'
Starting: Intent { act=android.settings.MANAGE_APPLICATIONS_SETTINGS }
Warning: Activity not started, intent has been delivered to currently running top-most instance.
Status: ok
LaunchState: UNKNOWN (0)
Activity: com.android.settings/.Settings$ManageApplicationsActivity
TotalTime: 0
WaitTime: 104
Complete
exit=0
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{e329fee u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
exit=0
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.551a8042/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.551a8042/fps-overlay
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb push tests/m5g_measure.sh /data/local/tmp/m6k.551a8042/measure.sh
tests/m5g_measure.sh: 1 file pushed, 0 skipped. 1.8 MB/s (3315 bytes in 0.002s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.551a8042/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.551a8042/measure.sh'
0ea1856bd8e1208506b2a60a560020759a69f4edf5e048519c9cf9848b2e753e  /data/local/tmp/m6k.551a8042/measure.sh
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
M6k measurement: /data/data/com.termux/files/home/fps-overlay/target/m6/m6k/measure/infinix-cold-1798380040491279308
$ adb shell 'cd /data/local/tmp/m6k.551a8042 || exit 1; rm -f measure.log measure.rc || exit 1; nohup sh -c '"'"'sh measure.sh cold >measure.log 2>&1; echo $? >measure.rc'"'"' </dev/null >/dev/null 2>&1 & echo $!'
32316
exit=0
$ adb shell 'cd /data/local/tmp/m6k.551a8042 || exit 1; if test -s measure.rc; then cat measure.rc; else echo running; fi; cat measure.log' (poll until exit)
launch 1 pid=32327 start=44360.33 ready=44361.19 first=44361.21
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=32332 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=32327 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=358 (children=Some([358]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=358 (stats reset)
FPS callback registered task=358 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=358 fps=144 samples=1 avg=144 min=144 max=144
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=358 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 1 exit=0
launch 2 pid=32404 start=44362.29 ready=44362.87 first=44362.89
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=32412 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=32404 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=358 (children=Some([358]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=358 (stats reset)
FPS callback registered task=358 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=358 fps=144 samples=1 avg=144 min=144 max=144
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=358 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 2 exit=0
launch 3 pid=32468 start=44363.95 ready=44364.63 first=44364.64
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=32471 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=32468 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=358 (children=Some([358]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=358 (stats reset)
FPS callback registered task=358 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=358 fps=144 samples=1 avg=144 min=144 max=144
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=358 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 3 exit=0
launch 4 pid=32542 start=44365.70 ready=44366.37 first=44366.39
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=32545 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=32542 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=358 (children=Some([358]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=358 (stats reset)
FPS callback registered task=358 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=358 fps=144 samples=1 avg=144 min=144 max=144
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=358 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=270 (stats reset)
FPS callback registered task=270 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
loop done presented=4 skipped=0 wakeups=8
FPS callback unregistered task=270 generation=2
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=270 fps=71 samples=1 avg=71 min=71 max=71
fps_changes=2
stopped 4 exit=0
launch 5 pid=32637 start=44367.52 ready=44368.61 first=44368.64
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=32645 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=32637 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=270 (children=Some([270]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=270 (stats reset)
FPS callback registered task=270 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=270 fps=87 samples=1 avg=87 min=87 max=87
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=270 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=270 fps=90 samples=3 avg=89 min=87 max=90
fps_changes=3
stopped 5 exit=0
launch 6 pid=32705 start=44369.76 ready=44370.38 first=44370.40
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=32708 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=32705 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=270 (children=Some([270]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=270 (stats reset)
FPS callback registered task=270 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=270 fps=90 samples=1 avg=90 min=90 max=90
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=270 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=270 fps=90 samples=3 avg=90 min=89 max=90
fps_changes=3
stopped 6 exit=0
launch 7 pid=32756 start=44371.46 ready=44372.15 first=44372.16
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=32759 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=32756 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=270 (children=Some([270]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=270 (stats reset)
FPS callback registered task=270 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=270 fps=86 samples=1 avg=86 min=86 max=86
loop done presented=3 skipped=0 wakeups=5
FPS callback unregistered task=270 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=270 fps=85 samples=3 avg=85 min=85 max=86
fps_changes=2
stopped 7 exit=0
launch 8 pid=427 start=44373.23 ready=44373.93 first=44373.95
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=430 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=427 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=270 (children=Some([270]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=270 (stats reset)
FPS callback registered task=270 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=270 fps=89 samples=1 avg=89 min=89 max=89
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=270 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=270 fps=86 samples=3 avg=87 min=86 max=89
fps_changes=3
stopped 8 exit=0
launch 9 pid=504 start=44375.01 ready=44375.76 first=44375.78
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=512 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=504 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=270 (children=Some([270]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=270 (stats reset)
FPS callback registered task=270 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=270 fps=87 samples=1 avg=87 min=87 max=87
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=270 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=270 fps=84 samples=3 avg=87 min=84 max=89
fps_changes=3
stopped 9 exit=0
launch 10 pid=833 start=44376.85 ready=44377.53 first=44377.55
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=836 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=833 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=270 (children=Some([270]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=270 (stats reset)
FPS callback registered task=270 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=270 fps=90 samples=1 avg=90 min=90 max=90
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=270 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=270 fps=87 samples=3 avg=89 min=87 max=90
fps_changes=3
stopped 10 exit=0
launch 11 pid=1013 start=44378.62 ready=44379.34 first=44379.37
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=1023 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=1013 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=270 (children=Some([270]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=270 (stats reset)
FPS callback registered task=270 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=270 fps=89 samples=1 avg=89 min=89 max=89
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=270 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=270 fps=90 samples=2 avg=89 min=89 max=90
fps_changes=2
stopped 11 exit=0
launch 12 pid=1350 start=44380.46 ready=44381.07 first=44381.09
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=1353 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=1350 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=270 (children=Some([270]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=270 (stats reset)
FPS callback registered task=270 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=270 fps=90 samples=1 avg=90 min=90 max=90
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=270 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=270 fps=83 samples=3 avg=78 min=61 max=90
fps_changes=3
stopped 12 exit=0
launch 13 pid=1578 start=44382.15 ready=44382.76 first=44382.77
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=1599 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=1578 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=270 (children=Some([270]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=270 (stats reset)
FPS callback registered task=270 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=270 fps=90 samples=1 avg=90 min=90 max=90
loop done presented=3 skipped=0 wakeups=5
FPS callback unregistered task=270 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=270 fps=65 samples=3 avg=82 min=65 max=90
fps_changes=2
stopped 13 exit=0
launch 14 pid=1708 start=44383.83 ready=44384.42 first=44384.44
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=1711 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=1708 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=270 (children=Some([270]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=270 (stats reset)
FPS callback registered task=270 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=270 fps=69 samples=1 avg=69 min=69 max=69
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=270 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=270 fps=86 samples=3 avg=78 min=69 max=86
fps_changes=3
stopped 14 exit=0
launch 15 pid=1760 start=44385.51 ready=44386.19 first=44386.21
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=1770 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=1760 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=270 (children=Some([270]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=270 (stats reset)
FPS callback registered task=270 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=270 fps=83 samples=1 avg=83 min=83 max=83
loop done presented=3 skipped=0 wakeups=5
FPS callback unregistered task=270 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=270 fps=90 samples=3 avg=86 min=83 max=90
fps_changes=2
stopped 15 exit=0
launch 16 pid=2039 start=44387.31 ready=44388.07 first=44388.09
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=2042 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=2039 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=270 (children=Some([270]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=270 (stats reset)
FPS callback registered task=270 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=270 fps=73 samples=1 avg=73 min=73 max=73
loop done presented=4 skipped=0 wakeups=7
FPS callback unregistered task=270 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=270 fps=90 samples=3 avg=83 min=73 max=90
fps_changes=3
stopped 16 exit=0
launch 17 pid=2417 start=44389.35 ready=44391.23 first=44391.25
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=2422 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=2417 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=2 (children=Some([2]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=2 fps=120 samples=1 avg=120 min=120 max=120
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=2 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=2 fps=120 samples=3 avg=116 min=109 max=120
fps_changes=3
stopped 17 exit=0
launch 18 pid=2729 start=44392.35 ready=44393.09 first=44393.10
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=2740 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=2729 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=2 (children=Some([2]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=2 fps=118 samples=1 avg=118 min=118 max=118
loop done presented=3 skipped=0 wakeups=5
FPS callback unregistered task=2 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=2 fps=120 samples=2 avg=119 min=118 max=120
fps_changes=2
stopped 18 exit=0
launch 19 pid=2977 start=44394.18 ready=44394.82 first=44394.84
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=2989 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=2977 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=2 (children=Some([2]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=2 fps=120 samples=1 avg=120 min=120 max=120
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=2 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 19 exit=0
launch 20 pid=3091 start=44395.90 ready=44397.14 first=44397.16
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=3095 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=3091 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=2 (children=Some([2]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=2 fps=120 samples=1 avg=120 min=120 max=120
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=2 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=359 (stats reset)
FPS callback registered task=359 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
loop done presented=4 skipped=0 wakeups=8
FPS callback unregistered task=359 generation=2
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=359 fps=83 samples=1 avg=83 min=83 max=83
fps_changes=2
stopped 20 exit=0
measure.sh exit=0
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.551a8042/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.551a8042/fps-overlay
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
ready ms n=20 min=580 median=685 p90=1090 p95=1240 max=1880
first observed live FPS ms n=20 min=600 median=700 p90=1120 p95=1260 max=1900
PASS cold, full live with touch, verified callbacks and SIGTERM
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{50016f2 u0 com.android.settings/com.transsion.settings.homepage.SettingsHomeActivity}
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.551a8042/fps-overlay /data/local/tmp/m6k.551a8042/measure.sh /data/local/tmp/m6k.551a8042/measure.rc /data/local/tmp/m6k.551a8042/measure.log /data/local/tmp/m6k.551a8042/session.log /data/local/tmp/m6k.551a8042/fps_overlay.sh /data/local/tmp/m6k.551a8042/fps_overlay.log /data/local/tmp/m6k.551a8042/state /data/local/tmp/m6k.551a8042/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.551a8042'
exit=0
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 79, in scroll
    subprocess.run(['adb', 'shell', cmd], check=True, timeout=10)
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/usr/lib/python3.14/subprocess.py", line 578, in run
    raise CalledProcessError(retcode, process.args,
                             output=stdout, stderr=stderr)
subprocess.CalledProcessError: Command '['adb', 'shell', "dumpsys window | grep mCurrentFocus= | grep -F ' u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}' >/dev/null && input swipe 612 2040 612 906 640"]' returned non-zero exit status 1.

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 146, in <module>
    main()
    ~~~~^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 138, in main
    with motion(profile, args.action) if args.scroll else nullcontext():
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/usr/lib/python3.14/contextlib.py", line 148, in __exit__
    next(self.gen)
    ~~~~^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 96, in motion
    raise RuntimeError('controlled scrolling interrupted') from failures[0]
RuntimeError: controlled scrolling interrupted
exit=1
```

</details>

### M6k restart and cold launches

These are separate launches, with the device page cache left warm. The two
forced-death checks stop the staged process while a positive stream is active.
Infinix cold launches used a foreground app; OPPO used guarded Settings scroll.

<details>
<summary>Transcript 3 · 2,120 lines</summary>

```text
$ python3 -B -u tests/m6k_device.py restart --profile infinix --serial emulator-5554 --scroll
ANDROID_SERIAL=emulator-5554 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.ac7d8eeb'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.ac7d8eeb/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 135.6 MB/s (1892376 bytes in 0.013s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.ac7d8eeb/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.ac7d8eeb/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.ac7d8eeb/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.ac7d8eeb/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.ac7d8eeb/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.ac7d8eeb/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
$ adb shell 'am start -W -a android.settings.MANAGE_APPLICATIONS_SETTINGS'
Starting: Intent { act=android.settings.MANAGE_APPLICATIONS_SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.Settings$ManageApplicationsActivity
TotalTime: 304
WaitTime: 317
Complete
exit=0
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{f307391 u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
exit=0
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.ac7d8eeb/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.ac7d8eeb/fps-overlay
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb push tests/m5g_measure.sh /data/local/tmp/m6k.ac7d8eeb/measure.sh
tests/m5g_measure.sh: 1 file pushed, 0 skipped. 7.6 MB/s (3315 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.ac7d8eeb/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.ac7d8eeb/measure.sh'
0ea1856bd8e1208506b2a60a560020759a69f4edf5e048519c9cf9848b2e753e  /data/local/tmp/m6k.ac7d8eeb/measure.sh
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
M6k measurement: /data/data/com.termux/files/home/fps-overlay/target/m6/m6k/measure/infinix-restart-1798379981935316535
$ adb shell 'nohup /data/local/tmp/m6k.ac7d8eeb/fps-overlay --stats --verbose --hold-secs 20 >/data/local/tmp/m6k.ac7d8eeb/session.log 2>&1 </dev/null & echo $!'
30437
exit=0
$ adb shell 'for i in $(seq 1 60); do grep -q "^live fps task=" /data/local/tmp/m6k.ac7d8eeb/session.log && exit 0; sleep .1; done; exit 1'
exit=0
$ adb shell 'cat /proc/30437/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'cat /data/local/tmp/m6k.ac7d8eeb/session.log'
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=30443 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=30437 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=357 (children=Some([357]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=357 (stats reset)
FPS callback registered task=357 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=20s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=357 fps=144 samples=1 avg=144 min=144 max=144
exit=0
$ adb shell 'test "$(readlink /proc/30437/exe)" = /data/local/tmp/m6k.ac7d8eeb/fps-overlay && kill -KILL 30437'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS exact staged process killed; dispatcher, layer and probe absent
$ adb shell 'cd /data/local/tmp/m6k.ac7d8eeb || exit 1; rm -f measure.log measure.rc || exit 1; nohup sh -c '"'"'sh measure.sh smoke >measure.log 2>&1; echo $? >measure.rc'"'"' </dev/null >/dev/null 2>&1 & echo $!'
30552
exit=0
$ adb shell 'cd /data/local/tmp/m6k.ac7d8eeb || exit 1; if test -s measure.rc; then cat measure.rc; else echo running; fi; cat measure.log' (poll until exit)
launch 1 pid=30555 start=44303.51 ready=44304.06 first=44304.08
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=30558 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=30555 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=357 (children=Some([357]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=357 (stats reset)
FPS callback registered task=357 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=357 fps=144 samples=1 avg=144 min=144 max=144
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=357 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 1 exit=0
measure.sh exit=0
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.ac7d8eeb/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.ac7d8eeb/fps-overlay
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
ready ms n=1 min=550 median=550 p90=550 p95=550 max=550
first observed live FPS ms n=1 min=570 median=570 p90=570 p95=570 max=570
PASS restart, full live with touch, verified callbacks and SIGTERM
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{f307391 u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
exit=0
$ adb shell 'input keyevent KEYCODE_BACK'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.ac7d8eeb/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.ac7d8eeb/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.ac7d8eeb/fps-overlay /data/local/tmp/m6k.ac7d8eeb/measure.sh /data/local/tmp/m6k.ac7d8eeb/measure.rc /data/local/tmp/m6k.ac7d8eeb/measure.log /data/local/tmp/m6k.ac7d8eeb/session.log /data/local/tmp/m6k.ac7d8eeb/fps_overlay.sh /data/local/tmp/m6k.ac7d8eeb/fps_overlay.log /data/local/tmp/m6k.ac7d8eeb/state /data/local/tmp/m6k.ac7d8eeb/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.ac7d8eeb'
exit=0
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
PASS M6k infinix restart cleanup and display settings verified
exit=0
$ python3 -B -u tests/m6k_device.py restart --profile oppo --serial OPPO_WIFI_3 --scroll
ANDROID_SERIAL=OPPO_WIFI_3 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.5a24d99b'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.5a24d99b/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 124.9 MB/s (1892376 bytes in 0.014s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.5a24d99b/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.5a24d99b/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.5a24d99b/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.5a24d99b/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.5a24d99b/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.5a24d99b/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb shell 'am start -W -a android.settings.MANAGE_APPLICATIONS_SETTINGS'
Starting: Intent { act=android.settings.MANAGE_APPLICATIONS_SETTINGS }
Status: ok
LaunchState: WARM
Activity: com.android.settings/.Settings$ManageApplicationsActivity
TotalTime: 1258
WaitTime: 1380
Complete
exit=0
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{6820608 u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
exit=0
$ adb get-serialno
OPPO_WIFI_3
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.5a24d99b/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.5a24d99b/fps-overlay
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb push tests/m5g_measure.sh /data/local/tmp/m6k.5a24d99b/measure.sh
tests/m5g_measure.sh: 1 file pushed, 0 skipped. 2.2 MB/s (3315 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.5a24d99b/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.5a24d99b/measure.sh'
0ea1856bd8e1208506b2a60a560020759a69f4edf5e048519c9cf9848b2e753e  /data/local/tmp/m6k.5a24d99b/measure.sh
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
M6k measurement: /data/data/com.termux/files/home/fps-overlay/target/m6/m6k/measure/oppo-restart-1798380073992292925
$ adb shell 'nohup /data/local/tmp/m6k.5a24d99b/fps-overlay --stats --verbose --hold-secs 20 >/data/local/tmp/m6k.5a24d99b/session.log 2>&1 </dev/null & echo $!'
18597
exit=0
$ adb shell 'for i in $(seq 1 60); do grep -q "^live fps task=" /data/local/tmp/m6k.5a24d99b/session.log && exit 0; sleep .1; done; exit 1'
exit=0
$ adb shell 'cat /proc/18597/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'cat /data/local/tmp/m6k.5a24d99b/session.log'
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=18608 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=18597 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8898 (children=Some([8898]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8898 (stats reset)
FPS callback registered task=8898 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=20s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8898 fps=60 samples=1 avg=60 min=60 max=60
exit=0
$ adb shell 'test "$(readlink /proc/18597/exe)" = /data/local/tmp/m6k.5a24d99b/fps-overlay && kill -KILL 18597'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
PASS exact staged process killed; dispatcher, layer and probe absent
$ adb shell 'cd /data/local/tmp/m6k.5a24d99b || exit 1; rm -f measure.log measure.rc || exit 1; nohup sh -c '"'"'sh measure.sh smoke >measure.log 2>&1; echo $? >measure.rc'"'"' </dev/null >/dev/null 2>&1 & echo $!'
18962
exit=0
$ adb shell 'cd /data/local/tmp/m6k.5a24d99b || exit 1; if test -s measure.rc; then cat measure.rc; else echo running; fi; cat measure.log' (poll until exit)
launch 1 pid=18972 start=248.19 ready=249.45 first=249.50
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=18979 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=18972 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8898 (children=Some([8898]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8898 (stats reset)
FPS callback registered task=8898 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8898 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=3 skipped=0 wakeups=5
FPS callback unregistered task=8898 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=8898 fps=59 samples=3 avg=60 min=59 max=60
fps_changes=2
stopped 1 exit=0
measure.sh exit=0
$ adb get-serialno
OPPO_WIFI_3
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.5a24d99b/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.5a24d99b/fps-overlay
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
ready ms n=1 min=1260 median=1260 p90=1260 p95=1260 max=1260
first observed live FPS ms n=1 min=1310 median=1310 p90=1310 p95=1310 max=1310
PASS restart, full live with touch, verified callbacks and SIGTERM
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{6820608 u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
exit=0
$ adb shell 'input keyevent KEYCODE_BACK'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.5a24d99b/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.5a24d99b/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.5a24d99b/fps-overlay /data/local/tmp/m6k.5a24d99b/measure.sh /data/local/tmp/m6k.5a24d99b/measure.rc /data/local/tmp/m6k.5a24d99b/measure.log /data/local/tmp/m6k.5a24d99b/session.log /data/local/tmp/m6k.5a24d99b/fps_overlay.sh /data/local/tmp/m6k.5a24d99b/fps_overlay.log /data/local/tmp/m6k.5a24d99b/state /data/local/tmp/m6k.5a24d99b/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.5a24d99b'
exit=0
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
PASS M6k oppo restart cleanup and display settings verified
exit=0
$ python3 -B -u tests/m6k_device.py cold --profile infinix --serial emulator-5554
ANDROID_SERIAL=emulator-5554 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.50c1c7b7'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.50c1c7b7/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 174.6 MB/s (1892376 bytes in 0.010s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.50c1c7b7/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.50c1c7b7/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.50c1c7b7/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.50c1c7b7/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.50c1c7b7/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.50c1c7b7/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.50c1c7b7/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.50c1c7b7/fps-overlay
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb push tests/m5g_measure.sh /data/local/tmp/m6k.50c1c7b7/measure.sh
tests/m5g_measure.sh: 1 file pushed, 0 skipped. 2.7 MB/s (3315 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.50c1c7b7/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.50c1c7b7/measure.sh'
0ea1856bd8e1208506b2a60a560020759a69f4edf5e048519c9cf9848b2e753e  /data/local/tmp/m6k.50c1c7b7/measure.sh
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
M6k measurement: /data/data/com.termux/files/home/fps-overlay/target/m6/m6k/measure/infinix-cold-1798380880182625512
$ adb shell 'cd /data/local/tmp/m6k.50c1c7b7 || exit 1; rm -f measure.log measure.rc || exit 1; nohup sh -c '"'"'sh measure.sh cold >measure.log 2>&1; echo $? >measure.rc'"'"' </dev/null >/dev/null 2>&1 & echo $!'
14582
exit=0
$ adb shell 'cd /data/local/tmp/m6k.50c1c7b7 || exit 1; if test -s measure.rc; then cat measure.rc; else echo running; fi; cat measure.log' (poll until exit)
launch 1 pid=14585 start=45200.01 ready=45200.79 first=45200.80
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=14589 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=14585 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=317 (children=Some([317]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=317 (stats reset)
FPS callback registered task=317 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=317 fps=56 samples=1 avg=56 min=56 max=56
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=317 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=2; waiting for first sample
loop done presented=5 skipped=0 wakeups=10
FPS callback unregistered task=2 generation=2
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=317 fps=94 samples=3 avg=80 min=56 max=94
fps_changes=3
stopped 1 exit=0
launch 2 pid=14650 start=45201.94 ready=45203.20 first=45203.21
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=14654 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=14650 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=317 (children=Some([317]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=317 (stats reset)
FPS callback registered task=317 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=317 fps=106 samples=1 avg=106 min=106 max=106
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=317 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
loop done presented=5 skipped=0 wakeups=10
FPS callback unregistered task=2 generation=2
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=2 fps=120 samples=2 avg=109 min=98 max=120
fps_changes=3
stopped 2 exit=0
launch 3 pid=14725 start=45204.27 ready=45204.96 first=45204.98
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=14729 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=14725 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=317 (children=Some([317]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=317 (stats reset)
FPS callback registered task=317 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=317 fps=72 samples=1 avg=72 min=72 max=72
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=317 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=317 fps=90 samples=3 avg=73 min=57 max=90
fps_changes=3
stopped 3 exit=0
launch 4 pid=14792 start=45206.04 ready=45206.73 first=45206.76
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=14795 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=14792 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=317 (children=Some([317]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=317 (stats reset)
FPS callback registered task=317 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=317 fps=90 samples=1 avg=90 min=90 max=90
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=317 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 4 exit=0
launch 5 pid=14884 start=45207.83 ready=45208.48 first=45208.51
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=14887 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=14884 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=317 (children=Some([317]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=317 (stats reset)
FPS callback registered task=317 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=317 fps=90 samples=1 avg=90 min=90 max=90
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=317 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 5 exit=0
launch 6 pid=14950 start=45209.60 ready=45210.27 first=45210.29
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=14954 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=14950 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=317 (children=Some([317]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=317 (stats reset)
FPS callback registered task=317 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=317 fps=89 samples=1 avg=89 min=89 max=89
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=317 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=317 fps=90 samples=2 avg=89 min=89 max=90
fps_changes=2
stopped 6 exit=0
launch 7 pid=15006 start=45211.37 ready=45212.04 first=45212.11
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=15010 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=15006 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=317 (children=Some([317]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=317 (stats reset)
FPS callback registered task=317 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=317 fps=90 samples=1 avg=90 min=90 max=90
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=317 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=317 fps=120 samples=3 avg=90 min=59 max=120
fps_changes=3
stopped 7 exit=0
launch 8 pid=15166 start=45213.25 ready=45214.67 first=45214.77
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=15172 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=15166 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=362 (children=Some([362]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=362 (stats reset)
FPS callback registered task=362 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=362 fps=144 samples=1 avg=144 min=144 max=144
loop done presented=2 skipped=0 wakeups=2
FPS callback unregistered task=362 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 8 exit=0
launch 9 pid=15419 start=45215.85 ready=45216.45 first=45216.46
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=15422 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=15419 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=362 (children=Some([362]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=362 (stats reset)
FPS callback registered task=362 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=362 fps=31 samples=1 avg=31 min=31 max=31
loop done presented=3 skipped=0 wakeups=4
FPS callback unregistered task=362 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=362 fps=129 samples=2 avg=80 min=31 max=129
fps_changes=2
stopped 9 exit=0
launch 10 pid=15479 start=45217.54 ready=45218.27 first=45218.28
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=15482 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=15479 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=362 (children=Some([362]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=362 (stats reset)
FPS callback registered task=362 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=362 fps=42 samples=1 avg=42 min=42 max=42
loop done presented=3 skipped=0 wakeups=4
FPS callback unregistered task=362 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=362 fps=15 samples=2 avg=29 min=15 max=42
fps_changes=2
stopped 10 exit=0
launch 11 pid=15613 start=45219.35 ready=45220.12 first=45220.14
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=15617 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=15613 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=362 (children=Some([362]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=362 (stats reset)
FPS callback registered task=362 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=362 fps=120 samples=1 avg=120 min=120 max=120
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=362 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=362 fps=117 samples=3 avg=94 min=44 max=120
fps_changes=3
stopped 11 exit=0
launch 12 pid=15827 start=45221.20 ready=45221.84 first=45221.85
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=15831 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=15827 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=362 (children=Some([362]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=362 (stats reset)
FPS callback registered task=362 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=362 fps=105 samples=1 avg=105 min=105 max=105
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=362 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=362 fps=112 samples=3 avg=81 min=26 max=112
fps_changes=3
stopped 12 exit=0
launch 13 pid=15986 start=45222.92 ready=45224.10 first=45224.12
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=15993 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=15986 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=362 (children=Some([362]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=362 (stats reset)
FPS callback registered task=362 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=362 fps=106 samples=1 avg=106 min=106 max=106
loop done presented=4 skipped=0 wakeups=6
FPS callback unregistered task=362 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=362 fps=142 samples=3 avg=129 min=106 max=142
fps_changes=3
stopped 13 exit=0
launch 14 pid=16080 start=45225.20 ready=45226.21 first=45226.23
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=16086 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=16080 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=362 (children=Some([362]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=362 (stats reset)
FPS callback registered task=362 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=362 fps=144 samples=1 avg=144 min=144 max=144
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=362 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 14 exit=0
launch 15 pid=16165 start=45227.35 ready=45228.29 first=45228.31
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=16170 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=16165 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=362 (children=Some([362]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=362 (stats reset)
FPS callback registered task=362 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=362 fps=144 samples=1 avg=144 min=144 max=144
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=362 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 15 exit=0
launch 16 pid=16233 start=45229.41 ready=45230.42 first=45230.44
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=16237 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=16233 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=362 (children=Some([362]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=362 (stats reset)
FPS callback registered task=362 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=362 fps=144 samples=1 avg=144 min=144 max=144
loop done presented=3 skipped=0 wakeups=5
FPS callback unregistered task=362 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=362 fps=142 samples=3 avg=144 min=142 max=144
fps_changes=2
stopped 16 exit=0
launch 17 pid=16318 start=45231.56 ready=45232.55 first=45232.56
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=16327 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=16318 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=362 (children=Some([362]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=362 (stats reset)
FPS callback registered task=362 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=362 fps=138 samples=1 avg=138 min=138 max=138
loop done presented=3 skipped=0 wakeups=5
FPS callback unregistered task=362 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=362 fps=142 samples=3 avg=139 min=138 max=142
fps_changes=2
stopped 17 exit=0
launch 18 pid=16458 start=45233.67 ready=45234.58 first=45234.60
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=16463 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=16458 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=362 (children=Some([362]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=362 (stats reset)
FPS callback registered task=362 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=362 fps=144 samples=1 avg=144 min=144 max=144
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=362 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 18 exit=0
launch 19 pid=16544 start=45235.70 ready=45236.89 first=45236.91
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=16554 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=16544 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=362 (children=Some([362]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=362 (stats reset)
FPS callback registered task=362 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=362 fps=140 samples=1 avg=140 min=140 max=140
loop done presented=3 skipped=0 wakeups=4
FPS callback unregistered task=362 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=362 fps=142 samples=3 avg=140 min=140 max=142
fps_changes=2
stopped 19 exit=0
launch 20 pid=16653 start=45237.98 ready=45239.03 first=45239.06
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=16657 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=16653 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=362 (children=Some([362]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=362 (stats reset)
FPS callback registered task=362 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=362 fps=144 samples=1 avg=144 min=144 max=144
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=362 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 20 exit=0
measure.sh exit=0
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.50c1c7b7/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.50c1c7b7/fps-overlay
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
ready ms n=20 min=600 median=845 p90=1190 p95=1260 max=1420
first observed live FPS ms n=20 min=610 median=860 p90=1210 p95=1270 max=1520
PASS cold, full live with touch, verified callbacks and SIGTERM
$ adb shell 'sha256sum /data/local/tmp/m6k.50c1c7b7/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.50c1c7b7/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.50c1c7b7/fps-overlay /data/local/tmp/m6k.50c1c7b7/measure.sh /data/local/tmp/m6k.50c1c7b7/measure.rc /data/local/tmp/m6k.50c1c7b7/measure.log /data/local/tmp/m6k.50c1c7b7/session.log /data/local/tmp/m6k.50c1c7b7/fps_overlay.sh /data/local/tmp/m6k.50c1c7b7/fps_overlay.log /data/local/tmp/m6k.50c1c7b7/state /data/local/tmp/m6k.50c1c7b7/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.50c1c7b7'
exit=0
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
PASS M6k infinix cold cleanup and display settings verified
exit=0
$ python3 -B -u tests/m6k_device.py cold --profile oppo --serial OPPO_WIFI_3 --scroll
ANDROID_SERIAL=OPPO_WIFI_3 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.03e2792d'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.03e2792d/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 116.8 MB/s (1892376 bytes in 0.015s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.03e2792d/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.03e2792d/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.03e2792d/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.03e2792d/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.03e2792d/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.03e2792d/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb shell 'am start -W -a android.settings.MANAGE_APPLICATIONS_SETTINGS'
Starting: Intent { act=android.settings.MANAGE_APPLICATIONS_SETTINGS }
Status: ok
LaunchState: WARM
Activity: com.android.settings/.Settings$ManageApplicationsActivity
TotalTime: 389
WaitTime: 431
Complete
exit=0
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{334e44c u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
exit=0
$ adb get-serialno
OPPO_WIFI_3
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.03e2792d/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.03e2792d/fps-overlay
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb push tests/m5g_measure.sh /data/local/tmp/m6k.03e2792d/measure.sh
tests/m5g_measure.sh: 1 file pushed, 0 skipped. 1.9 MB/s (3315 bytes in 0.002s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.03e2792d/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.03e2792d/measure.sh'
0ea1856bd8e1208506b2a60a560020759a69f4edf5e048519c9cf9848b2e753e  /data/local/tmp/m6k.03e2792d/measure.sh
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
M6k measurement: /data/data/com.termux/files/home/fps-overlay/target/m6/m6k/measure/oppo-cold-1798380132870954775
$ adb shell 'cd /data/local/tmp/m6k.03e2792d || exit 1; rm -f measure.log measure.rc || exit 1; nohup sh -c '"'"'sh measure.sh cold >measure.log 2>&1; echo $? >measure.rc'"'"' </dev/null >/dev/null 2>&1 & echo $!'
21286
exit=0
$ adb shell 'cd /data/local/tmp/m6k.03e2792d || exit 1; if test -s measure.rc; then cat measure.rc; else echo running; fi; cat measure.log' (poll until exit)
launch 1 pid=21289 start=302.33 ready=303.39 first=303.43
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=21293 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=21289 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=3 skipped=0 wakeups=5
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=8900 fps=59 samples=2 avg=60 min=59 max=60
fps_changes=2
stopped 1 exit=0
launch 2 pid=21379 start=304.54 ready=305.56 first=305.59
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=21382 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=21379 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 2 exit=0
launch 3 pid=21465 start=306.69 ready=307.63 first=307.66
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=21469 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=21465 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 3 exit=0
launch 4 pid=21554 start=308.77 ready=309.76 first=309.79
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=21559 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=21554 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 4 exit=0
launch 5 pid=21639 start=310.87 ready=311.81 first=311.84
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=21647 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=21639 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 5 exit=0
launch 6 pid=21716 start=312.95 ready=313.90 first=313.93
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=21725 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=21716 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 6 exit=0
launch 7 pid=21799 start=315.04 ready=315.98 first=316.01
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=21806 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=21799 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 7 exit=0
launch 8 pid=21887 start=317.10 ready=318.08 first=318.11
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=21890 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=21887 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 8 exit=0
launch 9 pid=21975 start=319.21 ready=320.14 first=320.17
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=21978 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=21975 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 9 exit=0
launch 10 pid=22056 start=321.26 ready=322.16 first=322.18
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=22065 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=22056 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 10 exit=0
launch 11 pid=22139 start=323.30 ready=324.27 first=324.31
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=22142 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=22139 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=3 skipped=0 wakeups=5
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=8900 fps=59 samples=2 avg=60 min=59 max=60
fps_changes=2
stopped 11 exit=0
launch 12 pid=22285 start=325.41 ready=326.56 first=326.59
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=22292 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=22285 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 12 exit=0
launch 13 pid=22511 start=327.69 ready=328.79 first=328.82
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=22523 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=22511 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 13 exit=0
launch 14 pid=22670 start=329.93 ready=330.91 first=330.93
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=22673 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=22670 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=59 samples=1 avg=59 min=59 max=59
loop done presented=3 skipped=0 wakeups=5
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=8900 fps=60 samples=2 avg=60 min=59 max=60
fps_changes=2
stopped 14 exit=0
launch 15 pid=22763 start=332.05 ready=333.02 first=333.05
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=22766 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=22763 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 15 exit=0
launch 16 pid=22862 start=334.16 ready=335.09 first=335.12
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=22865 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=22862 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 16 exit=0
launch 17 pid=22946 start=336.19 ready=337.15 first=337.17
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=22956 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=22946 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 17 exit=0
launch 18 pid=23029 start=338.27 ready=339.21 first=339.25
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=23037 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=23029 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 18 exit=0
launch 19 pid=23113 start=340.37 ready=341.33 first=341.35
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=23121 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=23113 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 19 exit=0
launch 20 pid=23202 start=342.47 ready=343.46 first=343.49
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=23207 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=23202 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8900 (children=Some([8900]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8900 (stats reset)
FPS callback registered task=8900 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=12s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8900 fps=60 samples=1 avg=60 min=60 max=60
loop done presented=2 skipped=0 wakeups=4
FPS callback unregistered task=8900 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
fps_changes=1
stopped 20 exit=0
measure.sh exit=0
$ adb get-serialno
OPPO_WIFI_3
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.03e2792d/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.03e2792d/fps-overlay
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
ready ms n=20 min=900 median=965 p90=1060 p95=1100 max=1150
first observed live FPS ms n=20 min=920 median=990 p90=1100 p95=1130 max=1180
PASS cold, full live with touch, verified callbacks and SIGTERM
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{334e44c u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
exit=0
$ adb shell 'input keyevent KEYCODE_BACK'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.03e2792d/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.03e2792d/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.03e2792d/fps-overlay /data/local/tmp/m6k.03e2792d/measure.sh /data/local/tmp/m6k.03e2792d/measure.rc /data/local/tmp/m6k.03e2792d/measure.log /data/local/tmp/m6k.03e2792d/session.log /data/local/tmp/m6k.03e2792d/fps_overlay.sh /data/local/tmp/m6k.03e2792d/fps_overlay.log /data/local/tmp/m6k.03e2792d/state /data/local/tmp/m6k.03e2792d/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.03e2792d'
exit=0
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
PASS M6k oppo cold cleanup and display settings verified
exit=0
```

</details>

### M6k adjacent WMS comparisons

Two Infinix attempts were inconclusive: no observed reference destruction
within the first observation window, then too few callbacks in an idle task.
The passing Infinix comparison observed the full overlay for ten seconds
instead of four to capture changes on a stable high-refresh display. OPPO
used four seconds. The same positive count and lifetime checks apply to both.

<details>
<summary>Transcript 4 · 1,200 lines</summary>

```text
$ python3 -B -u tests/m6k_device.py control --profile infinix --serial emulator-5554 --scroll
ANDROID_SERIAL=emulator-5554 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.e0589f88'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.e0589f88/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 166.4 MB/s (1892376 bytes in 0.011s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.e0589f88/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.e0589f88/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.e0589f88/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.e0589f88/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.e0589f88/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.e0589f88/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
$ adb shell 'am start -W -a android.settings.MANAGE_APPLICATIONS_SETTINGS'
Starting: Intent { act=android.settings.MANAGE_APPLICATIONS_SETTINGS }
Status: ok
LaunchState: WARM
Activity: com.android.settings/.Settings$ManageApplicationsActivity
TotalTime: 266
WaitTime: 278
Complete
exit=0
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{3bc3c53 u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m6k.e0589f88/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 2.5 MB/s (3453 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.e0589f88/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.e0589f88/fps_overlay.sh'
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/m6k.e0589f88/fps_overlay.sh
exit=0
$ adb push target/m5n/fps-callbacks /data/local/tmp/m6k.e0589f88/fps-callbacks
target/m5n/fps-callbacks: 1 file pushed, 0 skipped. 89.5 MB/s (23032 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.e0589f88/fps-callbacks'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.e0589f88/fps-callbacks'
340f8e8d2b79f5118393894cdb16b8a9b0b0cce7180b0338501c9f9dd0a8330e  /data/local/tmp/m6k.e0589f88/fps-callbacks
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.e0589f88/fps-callbacks'
340f8e8d2b79f5118393894cdb16b8a9b0b0cce7180b0338501c9f9dd0a8330e  /data/local/tmp/m6k.e0589f88/fps-callbacks
exit=0
Evidence: cache/m6k-infinix-callbacks-f7a4yd5i
$ adb shell 'readlink /proc/31055/exe'
/data/local/tmp/m6k.e0589f88/fps-callbacks
exit=0
$ adb shell 'cat /proc/31055/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
358 settings
exit=0
M6k control start task=358
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
358 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.e0589f88/fps_overlay.sh --hold-secs 24 --stats --decimal --verbose'
started pid=31164 log=/data/local/tmp/m6k.e0589f88/fps_overlay.log
exit=0
$ adb shell 'cat /proc/31164/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'sh /data/local/tmp/m6k.e0589f88/fps_overlay.sh --status'
running pid=31164 log=/data/local/tmp/m6k.e0589f88/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=358 fps=144.3 samples=1 avg=144.3 min=144.3 max=144.3
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
358 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.e0589f88/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.e0589f88/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.e0589f88/fps_overlay.sh --log'
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=31165 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=31164 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=358 (children=Some([358]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=358 (stats reset)
FPS callback registered task=358 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=24s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=358 fps=144.3 samples=1 avg=144.3 min=144.3 max=144.3
loop done presented=2 skipped=0 wakeups=11
FPS callback unregistered task=358 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
358 settings
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
358 settings
exit=0
$ adb shell 'if test -e /proc/31055/exe; then readlink /proc/31055/exe; fi'
exit=0
ready 31055
register 1 358 43986230
sample 1 358 43986235 144.330032
sample 1 358 43986741 144.332687
sample 1 358 43987247 144.326843
sample 1 358 43987753 144.329788
sample 1 358 43988258 144.329849
sample 1 358 43988764 144.329849
sample 1 358 43989271 144.332657
sample 1 358 43989778 144.327499
sample 1 358 43990281 144.353119
remove 1 358 43990383
register 2 358 43996390
sample 2 358 43996435 144.316483
sample 2 358 43996941 144.328476
sample 2 358 43997447 144.326767
sample 2 358 43997952 144.309967
sample 2 358 43998458 144.304214
sample 2 358 43998964 144.329895
sample 2 358 43999470 144.330948
sample 2 358 43999976 144.326645
sample 2 358 44000481 144.324997
remove 2 358 44000551
finish 44025716
generation=1 task=358 active=9 positive=9 drain=0 late=0 released=0
generation=2 task=358 active=9 positive=9 drain=0 late=0 released=0 fresh=9 spaced=1 tail_ms=25165
control result=inconclusive
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{3bc3c53 u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
exit=0
$ adb shell 'input keyevent KEYCODE_BACK'
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.e0589f88/fps-overlay /data/local/tmp/m6k.e0589f88/measure.sh /data/local/tmp/m6k.e0589f88/measure.rc /data/local/tmp/m6k.e0589f88/measure.log /data/local/tmp/m6k.e0589f88/session.log /data/local/tmp/m6k.e0589f88/fps_overlay.sh /data/local/tmp/m6k.e0589f88/fps_overlay.log /data/local/tmp/m6k.e0589f88/state /data/local/tmp/m6k.e0589f88/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.e0589f88'
exit=0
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 146, in <module>
    main()
    ~~~~^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 139, in main
    gate(args.action, directory, profile)
    ~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 105, in gate
    m6k_live.control(directory, profile)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_live.py", line 174, in control
    assert result == 'clean', 'control callbacks: ' + result
           ^^^^^^^^^^^^^^^^^
AssertionError: control callbacks: inconclusive
exit=1
$ python3 -B -u tests/m6k_device.py control --profile infinix --serial emulator-5554
ANDROID_SERIAL=emulator-5554 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.a9a99bba'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.a9a99bba/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 134.6 MB/s (1892376 bytes in 0.013s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.a9a99bba/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.a9a99bba/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.a9a99bba/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.a9a99bba/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.a9a99bba/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.a9a99bba/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m6k.a9a99bba/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 2.2 MB/s (3453 bytes in 0.002s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.a9a99bba/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.a9a99bba/fps_overlay.sh'
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/m6k.a9a99bba/fps_overlay.sh
exit=0
$ adb push target/m5n/fps-callbacks /data/local/tmp/m6k.a9a99bba/fps-callbacks
target/m5n/fps-callbacks: 1 file pushed, 0 skipped. 53.9 MB/s (23032 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.a9a99bba/fps-callbacks'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.a9a99bba/fps-callbacks'
340f8e8d2b79f5118393894cdb16b8a9b0b0cce7180b0338501c9f9dd0a8330e  /data/local/tmp/m6k.a9a99bba/fps-callbacks
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.a9a99bba/fps-callbacks'
340f8e8d2b79f5118393894cdb16b8a9b0b0cce7180b0338501c9f9dd0a8330e  /data/local/tmp/m6k.a9a99bba/fps-callbacks
exit=0
Evidence: cache/m6k-infinix-callbacks-3k6eh8xm
$ adb shell 'readlink /proc/18356/exe'
/data/local/tmp/m6k.a9a99bba/fps-callbacks
exit=0
$ adb shell 'cat /proc/18356/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
361 other
exit=0
M6k control start task=361
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
361 other
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a9a99bba/fps_overlay.sh --hold-secs 24 --stats --decimal --verbose'
started pid=18425 log=/data/local/tmp/m6k.a9a99bba/fps_overlay.log
exit=0
$ adb shell 'cat /proc/18425/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a9a99bba/fps_overlay.sh --status'
running pid=18425 log=/data/local/tmp/m6k.a9a99bba/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=361 fps=2.1 samples=1 avg=2.1 min=2.1 max=2.1
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
361 other
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a9a99bba/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a9a99bba/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.a9a99bba/fps_overlay.sh --log'
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=18427 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=18425 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=361 (children=Some([361]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=361 (stats reset)
FPS callback registered task=361 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=24s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=361 fps=2.1 samples=1 avg=2.1 min=2.1 max=2.1
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
live fps task=361 fps=2.0 samples=2 avg=2.1 min=2.0 max=2.1
loop done presented=4 skipped=0 wakeups=5
FPS callback unregistered task=361 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
361 other
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
361 other
exit=0
$ adb shell 'if test -e /proc/18356/exe; then readlink /proc/18356/exe; fi'
exit=0
ready 18356
register 1 361 45011183
sample 1 361 45013167 3.67763662
sample 1 361 45014789 3.50733376
remove 1 361 45015370
register 2 361 45021579
remove 2 361 45029900
released 2 361 45040037
released 1 361 45040042
finish 45040279
generation=1 task=361 active=2 positive=2 drain=0 late=0 released=1
generation=2 task=361 active=0 positive=0 drain=0 late=0 released=1 fresh=0 spaced=0 tail_ms=10379
control result=inconclusive
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'rm -f /data/local/tmp/m6k.a9a99bba/fps-overlay /data/local/tmp/m6k.a9a99bba/measure.sh /data/local/tmp/m6k.a9a99bba/measure.rc /data/local/tmp/m6k.a9a99bba/measure.log /data/local/tmp/m6k.a9a99bba/session.log /data/local/tmp/m6k.a9a99bba/fps_overlay.sh /data/local/tmp/m6k.a9a99bba/fps_overlay.log /data/local/tmp/m6k.a9a99bba/state /data/local/tmp/m6k.a9a99bba/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.a9a99bba'
exit=0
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 140, in <module>
    main()
    ~~~~^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 133, in main
    gate(args.action, directory, profile)
    ~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 104, in gate
    m6k_live.control(directory, profile)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_live.py", line 174, in control
    assert result == 'clean', 'control callbacks: ' + result
           ^^^^^^^^^^^^^^^^^
AssertionError: control callbacks: inconclusive
exit=1
$ python3 -B -u tests/m6k_device.py control --profile infinix --serial emulator-5554 --scroll
ANDROID_SERIAL=emulator-5554 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.9ba29b55'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.9ba29b55/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 56.8 MB/s (1892376 bytes in 0.032s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.9ba29b55/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.9ba29b55/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.9ba29b55/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.9ba29b55/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.9ba29b55/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.9ba29b55/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
$ adb shell 'am start -W -a android.settings.MANAGE_APPLICATIONS_SETTINGS'
Starting: Intent { act=android.settings.MANAGE_APPLICATIONS_SETTINGS }
Status: ok
LaunchState: WARM
Activity: com.android.settings/.Settings$ManageApplicationsActivity
TotalTime: 560
WaitTime: 574
Complete
exit=0
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{ad877d u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m6k.9ba29b55/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 7.8 MB/s (3453 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.9ba29b55/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.9ba29b55/fps_overlay.sh'
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/m6k.9ba29b55/fps_overlay.sh
exit=0
$ adb push target/m5n/fps-callbacks /data/local/tmp/m6k.9ba29b55/fps-callbacks
target/m5n/fps-callbacks: 1 file pushed, 0 skipped. 39.5 MB/s (23032 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.9ba29b55/fps-callbacks'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.9ba29b55/fps-callbacks'
340f8e8d2b79f5118393894cdb16b8a9b0b0cce7180b0338501c9f9dd0a8330e  /data/local/tmp/m6k.9ba29b55/fps-callbacks
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.9ba29b55/fps-callbacks'
340f8e8d2b79f5118393894cdb16b8a9b0b0cce7180b0338501c9f9dd0a8330e  /data/local/tmp/m6k.9ba29b55/fps-callbacks
exit=0
Evidence: cache/m6k-infinix-callbacks-agan45cb
$ adb shell 'readlink /proc/19922/exe'
/data/local/tmp/m6k.9ba29b55/fps-callbacks
exit=0
$ adb shell 'cat /proc/19922/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
367 settings
exit=0
M6k control start task=367
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
367 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.9ba29b55/fps_overlay.sh --hold-secs 24 --stats --decimal --verbose'
started pid=20028 log=/data/local/tmp/m6k.9ba29b55/fps_overlay.log
exit=0
$ adb shell 'cat /proc/20028/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'sh /data/local/tmp/m6k.9ba29b55/fps_overlay.sh --status'
running pid=20028 log=/data/local/tmp/m6k.9ba29b55/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=367 fps=144.3 samples=1 avg=144.3 min=144.3 max=144.3
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
367 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.9ba29b55/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.9ba29b55/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.9ba29b55/fps_overlay.sh --log'
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=20030 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=20028 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=367 (children=Some([367]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=367 (stats reset)
FPS callback registered task=367 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=24s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=367 fps=144.3 samples=1 avg=144.3 min=144.3 max=144.3
live fps task=367 fps=142.0 samples=17 avg=144.2 min=142.0 max=144.3
live fps task=367 fps=144.3 samples=18 avg=144.2 min=142.0 max=144.3
loop done presented=4 skipped=0 wakeups=25
FPS callback unregistered task=367 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
367 settings
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
367 settings
exit=0
$ adb shell 'if test -e /proc/19922/exe; then readlink /proc/19922/exe; fi'
exit=0
ready 19922
register 1 367 45138652
sample 1 367 45138671 144.322128
sample 1 367 45139180 144.309219
sample 1 367 45139683 144.306702
sample 1 367 45140190 144.325516
sample 1 367 45140695 144.314728
sample 1 367 45141201 144.326141
sample 1 367 45141711 144.332108
sample 1 367 45142212 144.33371
sample 1 367 45142719 144.313431
remove 1 367 45142824
released 1 367 45144337
register 2 367 45155310
sample 2 367 45155315 144.33905
sample 2 367 45155820 144.328003
sample 2 367 45156326 144.329575
sample 2 367 45156834 144.317078
sample 2 367 45157338 144.327011
sample 2 367 45157843 144.326355
sample 2 367 45158351 144.332367
sample 2 367 45158855 144.302505
sample 2 367 45159361 144.326141
remove 2 367 45159513
released 2 367 45163431
finish 45163568
generation=1 task=367 active=9 positive=9 drain=0 late=0 released=1
generation=2 task=367 active=9 positive=9 drain=0 late=0 released=1 fresh=9 spaced=1 tail_ms=4055
control result=clean
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
task=367 WMS before=144.32 candidate=144.2 after=144.33 tolerance=14.43 fps
PASS native WMS control, removal, re-registration, destruction and adjacent rate check
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{ad877d u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
exit=0
$ adb shell 'input keyevent KEYCODE_BACK'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.9ba29b55/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.9ba29b55/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.9ba29b55/fps-overlay /data/local/tmp/m6k.9ba29b55/measure.sh /data/local/tmp/m6k.9ba29b55/measure.rc /data/local/tmp/m6k.9ba29b55/measure.log /data/local/tmp/m6k.9ba29b55/session.log /data/local/tmp/m6k.9ba29b55/fps_overlay.sh /data/local/tmp/m6k.9ba29b55/fps_overlay.log /data/local/tmp/m6k.9ba29b55/state /data/local/tmp/m6k.9ba29b55/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.9ba29b55'
exit=0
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
PASS M6k infinix control cleanup and display settings verified
exit=0
$ python3 -B -u tests/m6k_device.py control --profile oppo --serial OPPO_WIFI_3 --scroll
ANDROID_SERIAL=OPPO_WIFI_3 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.a1d5ccf1'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.a1d5ccf1/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 140.1 MB/s (1892376 bytes in 0.013s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.a1d5ccf1/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.a1d5ccf1/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.a1d5ccf1/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.a1d5ccf1/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.a1d5ccf1/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.a1d5ccf1/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb shell 'am start -W -a android.settings.MANAGE_APPLICATIONS_SETTINGS'
Starting: Intent { act=android.settings.MANAGE_APPLICATIONS_SETTINGS }
Status: ok
LaunchState: WARM
Activity: com.android.settings/.Settings$ManageApplicationsActivity
TotalTime: 787
WaitTime: 825
Complete
exit=0
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{432f1d5 u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m6k.a1d5ccf1/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 2.3 MB/s (3453 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.a1d5ccf1/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.a1d5ccf1/fps_overlay.sh'
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/m6k.a1d5ccf1/fps_overlay.sh
exit=0
$ adb push target/m5n/fps-callbacks /data/local/tmp/m6k.a1d5ccf1/fps-callbacks
target/m5n/fps-callbacks: 1 file pushed, 0 skipped. 65.4 MB/s (23032 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.a1d5ccf1/fps-callbacks'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.a1d5ccf1/fps-callbacks'
340f8e8d2b79f5118393894cdb16b8a9b0b0cce7180b0338501c9f9dd0a8330e  /data/local/tmp/m6k.a1d5ccf1/fps-callbacks
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.a1d5ccf1/fps-callbacks'
340f8e8d2b79f5118393894cdb16b8a9b0b0cce7180b0338501c9f9dd0a8330e  /data/local/tmp/m6k.a1d5ccf1/fps-callbacks
exit=0
Evidence: cache/m6k-oppo-callbacks-d1awemvc
$ adb shell 'readlink /proc/20036/exe'
/data/local/tmp/m6k.a1d5ccf1/fps-callbacks
exit=0
$ adb shell 'cat /proc/20036/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8899 settings
exit=0
M6k control start task=8899
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8899 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a1d5ccf1/fps_overlay.sh --hold-secs 24 --stats --decimal --verbose'
started pid=20299 log=/data/local/tmp/m6k.a1d5ccf1/fps_overlay.log
exit=0
$ adb shell 'cat /proc/20299/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a1d5ccf1/fps_overlay.sh --status'
running pid=20299 log=/data/local/tmp/m6k.a1d5ccf1/fps_overlay.log
backend=full abi=4
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a1d5ccf1/fps_overlay.sh --status'
running pid=20299 log=/data/local/tmp/m6k.a1d5ccf1/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=8899 fps=59.3 samples=1 avg=59.3 min=59.3 max=59.3
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8899 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a1d5ccf1/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a1d5ccf1/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.a1d5ccf1/fps_overlay.sh --log'
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=20309 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=20299 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8899 (children=Some([8899]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8899 (stats reset)
FPS callback registered task=8899 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=24s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8899 fps=59.3 samples=1 avg=59.3 min=59.3 max=59.3
live fps task=8899 fps=60.2 samples=3 avg=59.6 min=59.3 max=60.2
live fps task=8899 fps=59.3 samples=9 avg=59.9 min=59.3 max=60.2
live fps task=8899 fps=60.2 samples=10 avg=60.0 min=59.3 max=60.2
loop done presented=8 skipped=0 wakeups=17
FPS callback unregistered task=8899 generation=1
stack listener unregistered
exiting cleanly pos=(40,300)
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8899 settings
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8899 settings
exit=0
$ adb shell 'if test -e /proc/20036/exe; then readlink /proc/20036/exe; fi'
exit=0
ready 20036
register 1 8899 266059
sample 1 8899 266075 59.2918472
sample 1 8899 266583 59.2926178
sample 1 8899 267099 59.2930145
sample 1 8899 267611 60.2484474
sample 1 8899 268128 60.2492485
sample 1 8899 268641 60.248333
sample 1 8899 269155 60.2484283
sample 1 8899 269673 60.2489243
sample 1 8899 270184 59.2906723
remove 1 8899 270460
released 1 8899 271249
register 2 8899 278438
sample 2 8899 278451 60.2476807
sample 2 8899 278964 60.2486382
sample 2 8899 279479 60.2482796
sample 2 8899 279994 60.2499123
sample 2 8899 280507 60.2491837
sample 2 8899 281023 60.247654
sample 2 8899 281538 60.2495232
sample 2 8899 282053 60.2485924
sample 2 8899 282567 60.2467384
remove 2 8899 282871
released 2 8899 290169
finish 290197
generation=1 task=8899 active=9 positive=9 drain=0 late=0 released=1
generation=2 task=8899 active=9 positive=9 drain=0 late=0 released=1 fresh=9 spaced=1 tail_ms=7326
control result=clean
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
task=8899 WMS before=59.82 candidate=60.0 after=60.25 tolerance=6.00 fps
PASS native WMS control, removal, re-registration, destruction and adjacent rate check
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{432f1d5 u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
exit=0
$ adb shell 'input keyevent KEYCODE_BACK'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.a1d5ccf1/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.a1d5ccf1/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.a1d5ccf1/fps-overlay /data/local/tmp/m6k.a1d5ccf1/measure.sh /data/local/tmp/m6k.a1d5ccf1/measure.rc /data/local/tmp/m6k.a1d5ccf1/measure.log /data/local/tmp/m6k.a1d5ccf1/session.log /data/local/tmp/m6k.a1d5ccf1/fps_overlay.sh /data/local/tmp/m6k.a1d5ccf1/fps_overlay.log /data/local/tmp/m6k.a1d5ccf1/state /data/local/tmp/m6k.a1d5ccf1/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.a1d5ccf1'
exit=0
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
PASS M6k oppo control cleanup and display settings verified
exit=0
```

</details>

### M6k foreground switches

Infinix passed. The OPPO initial launcher value displayed as 0.0, which
does not establish a positive rate. The later run starts from animated Home.

<details>
<summary>Transcript 5 · 1,124 lines</summary>

```text
$ python3 -B -u tests/m6k_device.py switches --profile infinix --serial emulator-5554
ANDROID_SERIAL=emulator-5554 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.c0dd7c48'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.c0dd7c48/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 153.0 MB/s (1892376 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.c0dd7c48/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.c0dd7c48/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.c0dd7c48/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.c0dd7c48/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.c0dd7c48/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.c0dd7c48/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 5.6 MB/s (3453 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh'
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
361 other
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/ #361 type=home / {found=1} END {print found+0}'"'"''
0
exit=0
$ adb shell 'sh /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh --hold-secs 180 --stats --decimal --verbose'
started pid=17300 log=/data/local/tmp/m6k.c0dd7c48/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh --status'
running pid=17300 log=/data/local/tmp/m6k.c0dd7c48/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=361 fps=88.6 samples=2 avg=89.3 min=88.6 max=90.0
exit=0
$ adb shell 'cat /proc/17300/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
361 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/com.transsion.settings.homepage.SettingsHomeActivity
TotalTime: 253
WaitTime: 257
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
362 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh --status'
running pid=17300 log=/data/local/tmp/m6k.c0dd7c48/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=362 fps=108.7 samples=1 avg=108.7 min=108.7 max=108.7
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
362 settings
exit=0
$ adb shell 'input keyevent KEYCODE_BACK'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
361 other
exit=0
$ adb shell 'sh /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh --status'
running pid=17300 log=/data/local/tmp/m6k.c0dd7c48/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=361 fps=90.0 samples=3 avg=102.5 min=90.0 max=120.1
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
361 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Status: ok
LaunchState: WARM
Activity: com.android.settings/com.transsion.settings.homepage.SettingsHomeActivity
TotalTime: 246
WaitTime: 260
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
363 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh --status'
running pid=17300 log=/data/local/tmp/m6k.c0dd7c48/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=363 fps=120.1 samples=1 avg=120.1 min=120.1 max=120.1
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
363 settings
exit=0
$ adb shell 'input keyevent KEYCODE_BACK'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
361 other
exit=0
$ adb shell 'sh /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh --status'
running pid=17300 log=/data/local/tmp/m6k.c0dd7c48/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=361 fps=60.0 samples=3 avg=86.0 min=60.0 max=117.8
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
361 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Status: ok
LaunchState: WARM
Activity: com.android.settings/com.transsion.settings.homepage.SettingsHomeActivity
TotalTime: 202
WaitTime: 213
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
364 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh --status'
running pid=17300 log=/data/local/tmp/m6k.c0dd7c48/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=364 fps=120.9 samples=1 avg=120.9 min=120.9 max=120.9
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
364 settings
exit=0
$ adb shell 'input keyevent KEYCODE_BACK'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
361 other
exit=0
$ adb shell 'sh /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh --status'
running pid=17300 log=/data/local/tmp/m6k.c0dd7c48/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=361 fps=60.1 samples=3 avg=85.7 min=60.1 max=117.8
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
361 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Status: ok
LaunchState: WARM
Activity: com.android.settings/com.transsion.settings.homepage.SettingsHomeActivity
TotalTime: 209
WaitTime: 216
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
365 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh --status'
running pid=17300 log=/data/local/tmp/m6k.c0dd7c48/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=365 fps=120.1 samples=1 avg=120.1 min=120.1 max=120.1
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
365 settings
exit=0
$ adb shell 'input keyevent KEYCODE_BACK'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
361 other
exit=0
$ adb shell 'sh /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh --status'
running pid=17300 log=/data/local/tmp/m6k.c0dd7c48/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=361 fps=90.0 samples=3 avg=100.6 min=90.0 max=117.1
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
361 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Status: ok
LaunchState: WARM
Activity: com.android.settings/com.transsion.settings.homepage.SettingsHomeActivity
TotalTime: 166
WaitTime: 184
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
366 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh --status'
running pid=17300 log=/data/local/tmp/m6k.c0dd7c48/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=366 fps=113.8 samples=1 avg=113.8 min=113.8 max=113.8
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
366 settings
exit=0
$ adb shell 'input keyevent KEYCODE_BACK'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
361 other
exit=0
$ adb shell 'sh /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh --status'
running pid=17300 log=/data/local/tmp/m6k.c0dd7c48/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=361 fps=64.9 samples=3 avg=90.1 min=64.9 max=117.7
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=29642, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=17300, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007c7bf76390, touchOcclusionMode=BLOCK_UNTRUSTED
    790: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'sh /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh --log'
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=17301 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=17300 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=361 (children=Some([361]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=361 (stats reset)
FPS callback registered task=361 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=180s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=361 fps=90.0 samples=1 avg=90.0 min=90.0 max=90.0
live fps task=361 fps=88.6 samples=2 avg=89.3 min=88.6 max=90.0
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=361 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=362 (stats reset)
FPS callback registered task=362 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=362 fps=108.7 samples=1 avg=108.7 min=108.7 max=108.7
live fps task=362 fps=141.5 samples=3 avg=119.6 min=108.7 max=141.5
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=362 generation=2
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=361 (stats reset)
FPS callback registered task=361 generation=3; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=361 fps=120.1 samples=1 avg=120.1 min=120.1 max=120.1
live fps task=361 fps=97.5 samples=2 avg=108.8 min=97.5 max=120.1
live fps task=361 fps=90.0 samples=3 avg=102.5 min=90.0 max=120.1
live fps task=361 fps=90.1 samples=4 avg=99.4 min=90.0 max=120.1
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=361 generation=3
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=363 (stats reset)
FPS callback registered task=363 generation=4; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=363 fps=120.1 samples=1 avg=120.1 min=120.1 max=120.1
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=363 generation=4
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=361 (stats reset)
FPS callback registered task=361 generation=5; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=361 fps=117.8 samples=1 avg=117.8 min=117.8 max=117.8
live fps task=361 fps=80.1 samples=2 avg=98.9 min=80.1 max=117.8
live fps task=361 fps=60.0 samples=3 avg=86.0 min=60.0 max=117.8
live fps task=361 fps=58.2 samples=4 avg=79.0 min=58.2 max=117.8
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=361 generation=5
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=364 (stats reset)
FPS callback registered task=364 generation=6; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=364 fps=120.9 samples=1 avg=120.9 min=120.9 max=120.9
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=364 generation=6
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=361 (stats reset)
FPS callback registered task=361 generation=7; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=361 fps=117.8 samples=1 avg=117.8 min=117.8 max=117.8
live fps task=361 fps=79.2 samples=2 avg=98.5 min=79.2 max=117.8
live fps task=361 fps=60.1 samples=3 avg=85.7 min=60.1 max=117.8
live fps task=361 fps=60.0 samples=4 avg=79.3 min=60.0 max=117.8
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=361 generation=7
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=365 (stats reset)
FPS callback registered task=365 generation=8; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=365 fps=120.1 samples=1 avg=120.1 min=120.1 max=120.1
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=365 generation=8
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=361 (stats reset)
FPS callback registered task=361 generation=9; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=361 fps=117.1 samples=1 avg=117.1 min=117.1 max=117.1
live fps task=361 fps=94.6 samples=2 avg=105.8 min=94.6 max=117.1
live fps task=361 fps=90.0 samples=3 avg=100.6 min=90.0 max=117.1
live fps task=361 fps=90.1 samples=4 avg=98.0 min=90.0 max=117.1
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=361 generation=9
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=366 (stats reset)
FPS callback registered task=366 generation=10; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=366 fps=113.8 samples=1 avg=113.8 min=113.8 max=113.8
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=366 generation=10
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=361 (stats reset)
FPS callback registered task=361 generation=11; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=361 fps=117.7 samples=1 avg=117.7 min=117.7 max=117.7
live fps task=361 fps=87.6 samples=2 avg=102.6 min=87.6 max=117.7
live fps task=361 fps=64.9 samples=3 avg=90.1 min=64.9 max=117.7
live fps task=361 fps=60.1 samples=4 avg=82.6 min=60.1 max=117.7
loop done presented=39 skipped=0 wakeups=96
FPS callback unregistered task=361 generation=11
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
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
361 other
exit=0
PASS ten task switches, original restored, eleven fresh sample sets and balanced callbacks
$ adb shell 'sha256sum /data/local/tmp/m6k.c0dd7c48/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.c0dd7c48/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.c0dd7c48/fps-overlay /data/local/tmp/m6k.c0dd7c48/measure.sh /data/local/tmp/m6k.c0dd7c48/measure.rc /data/local/tmp/m6k.c0dd7c48/measure.log /data/local/tmp/m6k.c0dd7c48/session.log /data/local/tmp/m6k.c0dd7c48/fps_overlay.sh /data/local/tmp/m6k.c0dd7c48/fps_overlay.log /data/local/tmp/m6k.c0dd7c48/state /data/local/tmp/m6k.c0dd7c48/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.c0dd7c48'
exit=0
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
PASS M6k infinix switches cleanup and display settings verified
exit=0
$ python3 -B -u tests/m6k_device.py switches --profile oppo --serial OPPO_WIFI_3
ANDROID_SERIAL=OPPO_WIFI_3 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.de154bfa'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.de154bfa/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 34.8 MB/s (1892376 bytes in 0.052s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.de154bfa/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.de154bfa/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.de154bfa/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.de154bfa/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.de154bfa/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.de154bfa/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m6k.de154bfa/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 3.2 MB/s (3453 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.de154bfa/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.de154bfa/fps_overlay.sh'
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/m6k.de154bfa/fps_overlay.sh
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/ #5 type=home / {found=1} END {print found+0}'"'"''
1
exit=0
$ adb shell 'sh /data/local/tmp/m6k.de154bfa/fps_overlay.sh --hold-secs 180 --stats --decimal --verbose'
started pid=28414 log=/data/local/tmp/m6k.de154bfa/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.de154bfa/fps_overlay.sh --status'
running pid=28414 log=/data/local/tmp/m6k.de154bfa/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=0.0 samples=1 avg=0.0 min=0.0 max=0.0
exit=0
$ adb shell 'cat /proc/28414/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.SubSettings
TotalTime: 400
WaitTime: 415
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.de154bfa/fps_overlay.sh --status'
running pid=28414 log=/data/local/tmp/m6k.de154bfa/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=55.6 samples=2 avg=55.5 min=55.4 max=55.6
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'input keyevent KEYCODE_HOME'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'sh /data/local/tmp/m6k.de154bfa/fps_overlay.sh --status'
running pid=28414 log=/data/local/tmp/m6k.de154bfa/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=45.2 samples=1 avg=45.2 min=45.2 max=45.2
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.SubSettings
TotalTime: 114
WaitTime: 125
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.de154bfa/fps_overlay.sh --status'
running pid=28414 log=/data/local/tmp/m6k.de154bfa/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=waiting reason=first sample
FPS callback registered task=8897 generation=4; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m6k.de154bfa/fps_overlay.sh --status'
running pid=28414 log=/data/local/tmp/m6k.de154bfa/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=60.3 samples=1 avg=60.3 min=60.3 max=60.3
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'input keyevent KEYCODE_HOME'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'sh /data/local/tmp/m6k.de154bfa/fps_overlay.sh --status'
running pid=28414 log=/data/local/tmp/m6k.de154bfa/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=1.0 samples=1 avg=1.0 min=1.0 max=1.0
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.SubSettings
TotalTime: 126
WaitTime: 135
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.de154bfa/fps_overlay.sh --status'
running pid=28414 log=/data/local/tmp/m6k.de154bfa/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=60.2 samples=1 avg=60.2 min=60.2 max=60.2
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'input keyevent KEYCODE_HOME'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'sh /data/local/tmp/m6k.de154bfa/fps_overlay.sh --status'
running pid=28414 log=/data/local/tmp/m6k.de154bfa/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=11.7 samples=2 avg=10.6 min=9.5 max=11.7
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.SubSettings
TotalTime: 102
WaitTime: 113
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.de154bfa/fps_overlay.sh --status'
running pid=28414 log=/data/local/tmp/m6k.de154bfa/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=3.9 samples=1 avg=3.9 min=3.9 max=3.9
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'input keyevent KEYCODE_HOME'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'sh /data/local/tmp/m6k.de154bfa/fps_overlay.sh --status'
running pid=28414 log=/data/local/tmp/m6k.de154bfa/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=11.7 samples=2 avg=6.6 min=1.6 max=11.7
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.SubSettings
TotalTime: 102
WaitTime: 112
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.de154bfa/fps_overlay.sh --status'
running pid=28414 log=/data/local/tmp/m6k.de154bfa/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=waiting reason=first sample
FPS callback registered task=8897 generation=10; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m6k.de154bfa/fps_overlay.sh --status'
running pid=28414 log=/data/local/tmp/m6k.de154bfa/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=waiting reason=first sample
FPS callback registered task=8897 generation=10; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m6k.de154bfa/fps_overlay.sh --status'
running pid=28414 log=/data/local/tmp/m6k.de154bfa/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=6.6 samples=1 avg=6.6 min=6.6 max=6.6
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'input keyevent KEYCODE_HOME'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'sh /data/local/tmp/m6k.de154bfa/fps_overlay.sh --status'
running pid=28414 log=/data/local/tmp/m6k.de154bfa/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=12.1 samples=1 avg=12.1 min=12.1 max=12.1
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=403, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=28414, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006d9a7ca220, touchOcclusionMode=BLOCK_UNTRUSTED
    786: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=403, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=28414, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006d9a7ca220, touchOcclusionMode=BLOCK_UNTRUSTED
    786: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'sh /data/local/tmp/m6k.de154bfa/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.de154bfa/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.de154bfa/fps_overlay.sh --log'
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=28415 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=28414 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=5 (children=Some([5]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=5 (stats reset)
FPS callback registered task=5 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=180s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=0.0 samples=1 avg=0.0 min=0.0 max=0.0
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=5 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8897 (stats reset)
FPS callback registered task=8897 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=55.4 samples=1 avg=55.4 min=55.4 max=55.4
live fps task=8897 fps=55.6 samples=2 avg=55.5 min=55.4 max=55.6
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=55.6 samples=3 avg=55.6 min=55.4 max=55.6
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=8897 generation=2
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=5 (stats reset)
FPS callback registered task=5 generation=3; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=45.2 samples=1 avg=45.2 min=45.2 max=45.2
live fps task=5 fps=11.5 samples=2 avg=28.3 min=11.5 max=45.2
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=5 generation=3
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8897 (stats reset)
FPS callback registered task=8897 generation=4; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=60.3 samples=1 avg=60.3 min=60.3 max=60.3
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=8897 generation=4
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=5 (stats reset)
FPS callback registered task=5 generation=5; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=1.0 samples=1 avg=1.0 min=1.0 max=1.0
live fps task=5 fps=14.2 samples=2 avg=7.6 min=1.0 max=14.2
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=5 generation=5
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8897 (stats reset)
FPS callback registered task=8897 generation=6; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=60.2 samples=1 avg=60.2 min=60.2 max=60.2
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=8897 generation=6
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=5 (stats reset)
FPS callback registered task=5 generation=7; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=9.5 samples=1 avg=9.5 min=9.5 max=9.5
live fps task=5 fps=11.7 samples=2 avg=10.6 min=9.5 max=11.7
live fps task=5 fps=6.5 samples=3 avg=9.2 min=6.5 max=11.7
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=5 generation=7
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8897 (stats reset)
FPS callback registered task=8897 generation=8; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=3.9 samples=1 avg=3.9 min=3.9 max=3.9
live fps task=8897 fps=60.2 samples=2 avg=32.1 min=3.9 max=60.2
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=8897 generation=8
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=5 (stats reset)
FPS callback registered task=5 generation=9; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=1.6 samples=1 avg=1.6 min=1.6 max=1.6
live fps task=5 fps=11.7 samples=2 avg=6.6 min=1.6 max=11.7
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=5 generation=9
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8897 (stats reset)
FPS callback registered task=8897 generation=10; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=6.6 samples=1 avg=6.6 min=6.6 max=6.6
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=8897 generation=10
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=5 (stats reset)
FPS callback registered task=5 generation=11; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=12.1 samples=1 avg=12.1 min=12.1 max=12.1
loop done presented=32 skipped=0 wakeups=80
FPS callback unregistered task=5 generation=11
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
$ adb shell 'rm -f /data/local/tmp/m6k.de154bfa/fps-overlay /data/local/tmp/m6k.de154bfa/measure.sh /data/local/tmp/m6k.de154bfa/measure.rc /data/local/tmp/m6k.de154bfa/measure.log /data/local/tmp/m6k.de154bfa/session.log /data/local/tmp/m6k.de154bfa/fps_overlay.sh /data/local/tmp/m6k.de154bfa/fps_overlay.log /data/local/tmp/m6k.de154bfa/state /data/local/tmp/m6k.de154bfa/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.de154bfa'
exit=0
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 140, in <module>
    main()
    ~~~~^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 133, in main
    gate(args.action, directory, profile)
    ~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 106, in gate
    m6k_live.switches(directory, profile)
    ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_live.py", line 108, in switches
    verify(log, profile, expected)
    ~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_live.py", line 71, in verify
    assert int(sample[3]) > count and float(sample[2]) > 0, line
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: live fps task=5 fps=0.0 samples=1 avg=0.0 min=0.0 max=0.0
exit=1
```

</details>

Launcher warm-up before counting the ten transitions:

```text
$ adb -s OPPO_WIFI_3 shell am start -W -a android.settings.SETTINGS
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.SubSettings
TotalTime: 194
WaitTime: 202
Complete
exit=0
$ adb -s OPPO_WIFI_3 shell input keyevent KEYCODE_HOME
exit=0
```

### M6k OPPO switch retry

All eleven generations must show a positive first value and reset stats.

<details>
<summary>Transcript 6 · 583 lines</summary>

```text
$ python3 -B -u tests/m6k_device.py switches --profile oppo --serial OPPO_WIFI_3
ANDROID_SERIAL=OPPO_WIFI_3 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.bc512e99'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.bc512e99/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 128.3 MB/s (1892376 bytes in 0.014s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.bc512e99/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.bc512e99/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.bc512e99/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.bc512e99/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.bc512e99/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.bc512e99/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 5.2 MB/s (3453 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.bc512e99/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.bc512e99/fps_overlay.sh'
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/m6k.bc512e99/fps_overlay.sh
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/ #5 type=home / {found=1} END {print found+0}'"'"''
1
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --hold-secs 180 --stats --decimal --verbose'
started pid=31194 log=/data/local/tmp/m6k.bc512e99/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --status'
running pid=31194 log=/data/local/tmp/m6k.bc512e99/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=13.4 samples=1 avg=13.4 min=13.4 max=13.4
exit=0
$ adb shell 'cat /proc/31194/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.SubSettings
TotalTime: 136
WaitTime: 149
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --status'
running pid=31194 log=/data/local/tmp/m6k.bc512e99/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=waiting reason=first sample
FPS callback registered task=8897 generation=2; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --status'
running pid=31194 log=/data/local/tmp/m6k.bc512e99/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=waiting reason=first sample
FPS callback registered task=8897 generation=2; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --status'
running pid=31194 log=/data/local/tmp/m6k.bc512e99/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=60.2 samples=1 avg=60.2 min=60.2 max=60.2
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'input keyevent KEYCODE_HOME'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --status'
running pid=31194 log=/data/local/tmp/m6k.bc512e99/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=11.0 samples=1 avg=11.0 min=11.0 max=11.0
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.SubSettings
TotalTime: 191
WaitTime: 203
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --status'
running pid=31194 log=/data/local/tmp/m6k.bc512e99/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=7.2 samples=1 avg=7.2 min=7.2 max=7.2
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'input keyevent KEYCODE_HOME'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --status'
running pid=31194 log=/data/local/tmp/m6k.bc512e99/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=13.1 samples=1 avg=13.1 min=13.1 max=13.1
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.SubSettings
TotalTime: 159
WaitTime: 169
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --status'
running pid=31194 log=/data/local/tmp/m6k.bc512e99/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=waiting reason=first sample
FPS callback registered task=8897 generation=6; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --status'
running pid=31194 log=/data/local/tmp/m6k.bc512e99/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=waiting reason=first sample
FPS callback registered task=8897 generation=6; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --status'
running pid=31194 log=/data/local/tmp/m6k.bc512e99/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=waiting reason=first sample
FPS callback registered task=8897 generation=6; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --status'
running pid=31194 log=/data/local/tmp/m6k.bc512e99/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=waiting reason=first sample
FPS callback registered task=8897 generation=6; waiting for first sample
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --status'
running pid=31194 log=/data/local/tmp/m6k.bc512e99/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=60.2 samples=1 avg=60.2 min=60.2 max=60.2
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'input keyevent KEYCODE_HOME'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --status'
running pid=31194 log=/data/local/tmp/m6k.bc512e99/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=13.6 samples=2 avg=12.5 min=11.5 max=13.6
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.SubSettings
TotalTime: 122
WaitTime: 131
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --status'
running pid=31194 log=/data/local/tmp/m6k.bc512e99/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=7.9 samples=1 avg=7.9 min=7.9 max=7.9
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'input keyevent KEYCODE_HOME'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --status'
running pid=31194 log=/data/local/tmp/m6k.bc512e99/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=12.7 samples=1 avg=12.7 min=12.7 max=12.7
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'am start -W -a android.settings.SETTINGS'
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: HOT
Activity: com.android.settings/.SubSettings
TotalTime: 98
WaitTime: 107
Complete
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --status'
running pid=31194 log=/data/local/tmp/m6k.bc512e99/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=7.3 samples=1 avg=7.3 min=7.3 max=7.3
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8897 settings
exit=0
$ adb shell 'input keyevent KEYCODE_HOME'
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --status'
running pid=31194 log=/data/local/tmp/m6k.bc512e99/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=13.2 samples=2 avg=7.3 min=1.3 max=13.2
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=527, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=31194, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006d8b4510d0, touchOcclusionMode=BLOCK_UNTRUSTED
    876: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=527, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=31194, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006d8b4510d0, touchOcclusionMode=BLOCK_UNTRUSTED
    876: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.bc512e99/fps_overlay.sh --log'
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=31195 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=31194 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=5 (children=Some([5]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=5 (stats reset)
FPS callback registered task=5 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=180s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=13.4 samples=1 avg=13.4 min=13.4 max=13.4
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=5 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8897 (stats reset)
FPS callback registered task=8897 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=60.2 samples=1 avg=60.2 min=60.2 max=60.2
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=8897 generation=2
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=5 (stats reset)
FPS callback registered task=5 generation=3; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=11.0 samples=1 avg=11.0 min=11.0 max=11.0
live fps task=5 fps=13.2 samples=2 avg=12.1 min=11.0 max=13.2
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=5 generation=3
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8897 (stats reset)
FPS callback registered task=8897 generation=4; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=7.2 samples=1 avg=7.2 min=7.2 max=7.2
live fps task=8897 fps=60.2 samples=2 avg=33.7 min=7.2 max=60.2
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=8897 generation=4
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=5 (stats reset)
FPS callback registered task=5 generation=5; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=13.1 samples=1 avg=13.1 min=13.1 max=13.1
live fps task=5 fps=14.6 samples=2 avg=13.9 min=13.1 max=14.6
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=5 generation=5
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8897 (stats reset)
FPS callback registered task=8897 generation=6; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=60.2 samples=1 avg=60.2 min=60.2 max=60.2
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=8897 generation=6
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=5 (stats reset)
FPS callback registered task=5 generation=7; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=11.5 samples=1 avg=11.5 min=11.5 max=11.5
live fps task=5 fps=13.6 samples=2 avg=12.5 min=11.5 max=13.6
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=5 generation=7
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8897 (stats reset)
FPS callback registered task=8897 generation=8; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=7.9 samples=1 avg=7.9 min=7.9 max=7.9
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=8897 generation=8
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=5 (stats reset)
FPS callback registered task=5 generation=9; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=12.7 samples=1 avg=12.7 min=12.7 max=12.7
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=5 generation=9
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8897 (stats reset)
FPS callback registered task=8897 generation=10; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=7.3 samples=1 avg=7.3 min=7.3 max=7.3
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=8897 generation=10
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=5 (stats reset)
FPS callback registered task=5 generation=11; waiting for first sample
measurement source=window_manager metric=task_fps state=active
live fps task=5 fps=1.3 samples=1 avg=1.3 min=1.3 max=1.3
live fps task=5 fps=13.2 samples=2 avg=7.3 min=1.3 max=13.2
loop done presented=31 skipped=0 wakeups=82
FPS callback unregistered task=5 generation=11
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
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
5 other
exit=0
PASS ten task switches, original restored, eleven fresh sample sets and balanced callbacks
$ adb shell 'sha256sum /data/local/tmp/m6k.bc512e99/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.bc512e99/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.bc512e99/fps-overlay /data/local/tmp/m6k.bc512e99/measure.sh /data/local/tmp/m6k.bc512e99/measure.rc /data/local/tmp/m6k.bc512e99/measure.log /data/local/tmp/m6k.bc512e99/session.log /data/local/tmp/m6k.bc512e99/fps_overlay.sh /data/local/tmp/m6k.bc512e99/fps_overlay.log /data/local/tmp/m6k.bc512e99/state /data/local/tmp/m6k.bc512e99/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.bc512e99'
exit=0
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
PASS M6k oppo switches cleanup and display settings verified
exit=0
```

</details>

### M6k full and draw stress

Each mode performs 20 × 60 successful frame submissions per phone.

<details>
<summary>Transcript 7 · 1,850 lines</summary>

```text
$ python3 -B -u tests/m6k_device.py stress --profile infinix --serial emulator-5554
ANDROID_SERIAL=emulator-5554 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.028f54ac'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.028f54ac/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 188.9 MB/s (1892376 bytes in 0.010s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.028f54ac/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.028f54ac/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.028f54ac/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.028f54ac/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.028f54ac/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.028f54ac/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
$ adb shell 'timeout 130 /data/local/tmp/m6k.028f54ac/fps-overlay --stats --stress-frames 60 --stress-runs 20 --hold-secs 4 --verbose'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=27621 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
adb exec-out screencap -p exit=0 (1224, 2720) cache/m6k-infinix-full1.png (0, 0, 255) 57564
$ adb shell 'ls /proc/27620/fd | wc -l'
27
exit=0
$ adb shell 'dumpsys meminfo -s 27620 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    20973            TOTAL RSS:    29028      TOTAL SWAP (KB):       36
exit=0
$ adb shell 'cat /proc/27620/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=1/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=2/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=3/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=4/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
$ adb shell 'ls /proc/27620/fd | wc -l'
27
exit=0
$ adb shell 'dumpsys meminfo -s 27620 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    21105            TOTAL RSS:    29152      TOTAL SWAP (KB):       36
exit=0
$ adb shell 'cat /proc/27620/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=5/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=6/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=59 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=59 wakeups=1
exiting cleanly pos=(40,300)
stress run=7/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=8/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=9/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
$ adb shell 'ls /proc/27620/fd | wc -l'
27
exit=0
$ adb shell 'dumpsys meminfo -s 27620 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    21102            TOTAL RSS:    29136      TOTAL SWAP (KB):       36
exit=0
$ adb shell 'cat /proc/27620/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=10/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=11/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=12/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=13/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=14/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
$ adb shell 'ls /proc/27620/fd | wc -l'
27
exit=0
$ adb shell 'dumpsys meminfo -s 27620 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    21093            TOTAL RSS:    29120      TOTAL SWAP (KB):       36
exit=0
$ adb shell 'cat /proc/27620/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=15/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=16/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=17/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=18/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=19/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=27620 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
adb exec-out screencap -p exit=0 (1224, 2720) cache/m6k-infinix-full20.png (0, 0, 255) 57564
$ adb shell 'ls /proc/27620/fd | wc -l'
27
exit=0
$ adb shell 'dumpsys meminfo -s 27620 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    21086            TOTAL RSS:    29100      TOTAL SWAP (KB):       60
exit=0
$ adb shell 'cat /proc/27620/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=20/20 detached=true drained=true
exit=0
PASS full pid=27620 20x60 drained, retries=1156, (FD, PSS KiB)=[(27, 20973), (27, 21105), (27, 21102), (27, 21093), (27, 21086)]
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sha256sum /data/local/tmp/m6k.028f54ac/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.028f54ac/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.028f54ac/fps-overlay /data/local/tmp/m6k.028f54ac/measure.sh /data/local/tmp/m6k.028f54ac/measure.rc /data/local/tmp/m6k.028f54ac/measure.log /data/local/tmp/m6k.028f54ac/session.log /data/local/tmp/m6k.028f54ac/fps_overlay.sh /data/local/tmp/m6k.028f54ac/fps_overlay.log /data/local/tmp/m6k.028f54ac/state /data/local/tmp/m6k.028f54ac/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.028f54ac'
exit=0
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
PASS M6k infinix stress cleanup and display settings verified
exit=0
$ python3 -B -u tests/m6k_device.py stress-draw --profile infinix --serial emulator-5554
ANDROID_SERIAL=emulator-5554 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.a7beea7b'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.a7beea7b/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 122.6 MB/s (1892376 bytes in 0.015s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.a7beea7b/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.a7beea7b/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.a7beea7b/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.a7beea7b/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.a7beea7b/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.a7beea7b/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
$ adb shell 'timeout 130 env FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 /data/local/tmp/m6k.a7beea7b/fps-overlay --stats --stress-frames 60 --stress-runs 20 --hold-secs 4 --verbose'
measurement source=none metric=none state=stress
attestation backend=draw abi=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=draw pid=28802 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=59 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
adb exec-out screencap -p exit=0 (1224, 2720) cache/m6k-infinix-draw1.png (0, 0, 255) 57564
$ adb shell 'ls /proc/28801/fd | wc -l'
26
exit=0
$ adb shell 'dumpsys meminfo -s 28801 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    20483            TOTAL RSS:    28864      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/28801/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=59 wakeups=1
exiting cleanly pos=(40,300)
stress run=1/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=2/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=59 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=59 wakeups=1
exiting cleanly pos=(40,300)
stress run=3/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=4/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=59 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
$ adb shell 'ls /proc/28801/fd | wc -l'
26
exit=0
$ adb shell 'dumpsys meminfo -s 28801 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    20447            TOTAL RSS:    28796      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/28801/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=59 wakeups=1
exiting cleanly pos=(40,300)
stress run=5/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=6/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=60 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=60 wakeups=1
exiting cleanly pos=(40,300)
stress run=7/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=8/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=9/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
$ adb shell 'ls /proc/28801/fd | wc -l'
26
exit=0
$ adb shell 'dumpsys meminfo -s 28801 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    20415            TOTAL RSS:    28740      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/28801/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=10/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=56 wakeups=1
exiting cleanly pos=(40,300)
stress run=11/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=12/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=13/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=14/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
$ adb shell 'ls /proc/28801/fd | wc -l'
26
exit=0
$ adb shell 'dumpsys meminfo -s 28801 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    20320            TOTAL RSS:    28528      TOTAL SWAP (KB):       32
exit=0
$ adb shell 'cat /proc/28801/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=15/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=59 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=59 wakeups=1
exiting cleanly pos=(40,300)
stress run=16/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=17/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=18/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=19/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=28801 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
adb exec-out screencap -p exit=0 (1224, 2720) cache/m6k-infinix-draw20.png (0, 0, 255) 57564
$ adb shell 'ls /proc/28801/fd | wc -l'
26
exit=0
$ adb shell 'dumpsys meminfo -s 28801 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    20163            TOTAL RSS:    28360      TOTAL SWAP (KB):       28
exit=0
$ adb shell 'cat /proc/28801/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=20/20 detached=true drained=true
exit=0
PASS draw pid=28801 20x60 drained, retries=1160, (FD, PSS KiB)=[(26, 20483), (26, 20447), (26, 20415), (26, 20320), (26, 20163)]
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sha256sum /data/local/tmp/m6k.a7beea7b/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.a7beea7b/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.a7beea7b/fps-overlay /data/local/tmp/m6k.a7beea7b/measure.sh /data/local/tmp/m6k.a7beea7b/measure.rc /data/local/tmp/m6k.a7beea7b/measure.log /data/local/tmp/m6k.a7beea7b/session.log /data/local/tmp/m6k.a7beea7b/fps_overlay.sh /data/local/tmp/m6k.a7beea7b/fps_overlay.log /data/local/tmp/m6k.a7beea7b/state /data/local/tmp/m6k.a7beea7b/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.a7beea7b'
exit=0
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
PASS M6k infinix stress-draw cleanup and display settings verified
exit=0
$ python3 -B -u tests/m6k_device.py stress --profile oppo --serial OPPO_WIFI_3
ANDROID_SERIAL=OPPO_WIFI_3 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.de1323cf'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.de1323cf/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 81.3 MB/s (1892376 bytes in 0.022s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.de1323cf/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.de1323cf/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.de1323cf/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.de1323cf/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.de1323cf/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.de1323cf/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb shell 'timeout 130 /data/local/tmp/m6k.de1323cf/fps-overlay --stats --stress-frames 60 --stress-runs 20 --hold-secs 4 --verbose'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=23723 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
adb exec-out screencap -p exit=0 (720, 1570) cache/m6k-oppo-full1.png (0, 0, 255) 45760
$ adb shell 'ls /proc/23722/fd | wc -l'
19
exit=0
$ adb shell 'dumpsys meminfo -s 23722 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    16081            TOTAL RSS:    27124      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/23722/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=1/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=2/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=3/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=56 wakeups=1
exiting cleanly pos=(40,300)
stress run=4/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
$ adb shell 'ls /proc/23722/fd | wc -l'
18
exit=0
$ adb shell 'dumpsys meminfo -s 23722 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    16134            TOTAL RSS:    27180      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/23722/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=5/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=6/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
input attached fd=25 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=56 wakeups=1
exiting cleanly pos=(40,300)
stress run=7/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=8/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=9/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
$ adb shell 'ls /proc/23722/fd | wc -l'
19
exit=0
$ adb shell 'dumpsys meminfo -s 23722 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    16149            TOTAL RSS:    27240      TOTAL SWAP (KB):        4
exit=0
$ adb shell 'cat /proc/23722/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=10/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=11/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=12/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=24 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=13/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=14/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
$ adb shell 'ls /proc/23722/fd | wc -l'
19
exit=0
$ adb shell 'dumpsys meminfo -s 23722 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    16213            TOTAL RSS:    27304      TOTAL SWAP (KB):        4
exit=0
$ adb shell 'cat /proc/23722/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=15/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=16/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=17/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=18/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=19/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=23722 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
input attached fd=10 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=4s input=true
adb exec-out screencap -p exit=0 (720, 1570) cache/m6k-oppo-full20.png (0, 0, 255) 45760
$ adb shell 'ls /proc/23722/fd | wc -l'
18
exit=0
$ adb shell 'dumpsys meminfo -s 23722 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    16289            TOTAL RSS:    27380      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/23722/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=20/20 detached=true drained=true
exit=0
PASS full pid=23722 20x60 drained, retries=1146, (FD, PSS KiB)=[(19, 16081), (18, 16134), (19, 16149), (19, 16213), (18, 16289)]
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sha256sum /data/local/tmp/m6k.de1323cf/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.de1323cf/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.de1323cf/fps-overlay /data/local/tmp/m6k.de1323cf/measure.sh /data/local/tmp/m6k.de1323cf/measure.rc /data/local/tmp/m6k.de1323cf/measure.log /data/local/tmp/m6k.de1323cf/session.log /data/local/tmp/m6k.de1323cf/fps_overlay.sh /data/local/tmp/m6k.de1323cf/fps_overlay.log /data/local/tmp/m6k.de1323cf/state /data/local/tmp/m6k.de1323cf/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.de1323cf'
exit=0
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
PASS M6k oppo stress cleanup and display settings verified
exit=0
$ python3 -B -u tests/m6k_device.py stress-draw --profile oppo --serial OPPO_WIFI_3
ANDROID_SERIAL=OPPO_WIFI_3 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.62957d24'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.62957d24/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 117.6 MB/s (1892376 bytes in 0.015s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.62957d24/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.62957d24/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.62957d24/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.62957d24/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.62957d24/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.62957d24/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb shell 'timeout 130 env FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 /data/local/tmp/m6k.62957d24/fps-overlay --stats --stress-frames 60 --stress-runs 20 --hold-secs 4 --verbose'
measurement source=none metric=none state=stress
attestation backend=draw abi=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=draw pid=24631 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
adb exec-out screencap -p exit=0 (720, 1570) cache/m6k-oppo-draw1.png (0, 0, 255) 45760
$ adb shell 'ls /proc/24630/fd | wc -l'
18
exit=0
$ adb shell 'dumpsys meminfo -s 24630 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    15987            TOTAL RSS:    26944      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/24630/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=1/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=56 wakeups=2
exiting cleanly pos=(40,300)
stress run=2/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=56 wakeups=2
exiting cleanly pos=(40,300)
stress run=3/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=4/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
$ adb shell 'ls /proc/24630/fd | wc -l'
18
exit=0
$ adb shell 'dumpsys meminfo -s 24630 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    16051            TOTAL RSS:    27008      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/24630/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=5/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=6/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=7/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=56 wakeups=2
exiting cleanly pos=(40,300)
stress run=8/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=9/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
$ adb shell 'ls /proc/24630/fd | wc -l'
18
exit=0
$ adb shell 'dumpsys meminfo -s 24630 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    16115            TOTAL RSS:    27072      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/24630/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=10/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=57 wakeups=2
exiting cleanly pos=(40,300)
stress run=11/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=12/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=13/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=57 wakeups=2
exiting cleanly pos=(40,300)
stress run=14/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=58 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
$ adb shell 'ls /proc/24630/fd | wc -l'
18
exit=0
$ adb shell 'dumpsys meminfo -s 24630 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    16179            TOTAL RSS:    27136      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/24630/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=58 wakeups=1
exiting cleanly pos=(40,300)
stress run=15/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=56 wakeups=2
exiting cleanly pos=(40,300)
stress run=16/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=56 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=56 wakeups=2
exiting cleanly pos=(40,300)
stress run=17/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=57 wakeups=2
exiting cleanly pos=(40,300)
stress run=18/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
loop done presented=60 skipped=57 wakeups=2
exiting cleanly pos=(40,300)
stress run=19/20 detached=true drained=true
fps-overlay 0.1.0 shimVersion=4 pid=24630 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=60 skipped=57 finalColor=blue
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=4s input=false
adb exec-out screencap -p exit=0 (720, 1570) cache/m6k-oppo-draw20.png (0, 0, 255) 45760
$ adb shell 'ls /proc/24630/fd | wc -l'
18
exit=0
$ adb shell 'dumpsys meminfo -s 24630 | sed -n "/TOTAL PSS:/p"'
           TOTAL PSS:    16247            TOTAL RSS:    27204      TOTAL SWAP (KB):        0
exit=0
$ adb shell 'cat /proc/24630/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
loop done presented=60 skipped=57 wakeups=1
exiting cleanly pos=(40,300)
stress run=20/20 detached=true drained=true
exit=0
PASS draw pid=24630 20x60 drained, retries=1142, (FD, PSS KiB)=[(18, 15987), (18, 16051), (18, 16115), (18, 16179), (18, 16247)]
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sha256sum /data/local/tmp/m6k.62957d24/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.62957d24/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.62957d24/fps-overlay /data/local/tmp/m6k.62957d24/measure.sh /data/local/tmp/m6k.62957d24/measure.rc /data/local/tmp/m6k.62957d24/measure.log /data/local/tmp/m6k.62957d24/session.log /data/local/tmp/m6k.62957d24/fps_overlay.sh /data/local/tmp/m6k.62957d24/fps_overlay.log /data/local/tmp/m6k.62957d24/state /data/local/tmp/m6k.62957d24/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.62957d24'
exit=0
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
PASS M6k oppo stress-draw cleanup and display settings verified
exit=0
```

</details>

### M6k masked visuals

The circle, hidden label, color and stats checks use synthetic rendering.

<details>
<summary>Transcript 8 · 813 lines</summary>

```text
$ python3 -B -u tests/m6k_device.py visuals --profile infinix --serial emulator-5554
ANDROID_SERIAL=emulator-5554 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.47fceb1f'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.47fceb1f/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 176.6 MB/s (1892376 bytes in 0.010s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.47fceb1f/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.47fceb1f/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.47fceb1f/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.47fceb1f/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.47fceb1f/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.47fceb1f/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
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
$ adb shell 'sha256sum /data/local/tmp/m6k.47fceb1f/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.47fceb1f/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.47fceb1f/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb push scripts/device_run.sh /data/local/tmp/m6k.47fceb1f/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 1.3 MB/s (3453 bytes in 0.002s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.47fceb1f/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.47fceb1f/fps_overlay.sh'
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/m6k.47fceb1f/fps_overlay.sh
exit=0
$ adb shell 'sh /data/local/tmp/m6k.47fceb1f/fps_overlay.sh --hold-secs 40 --synthetic --verbose '
started pid=29626 log=/data/local/tmp/m6k.47fceb1f/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.47fceb1f/fps_overlay.sh --log'
measurement source=none metric=none state=synthetic
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=29627 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=29626 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'cat /proc/29626/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28389, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][165,425], ownerPid=29626, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007c7bfdeb90, touchOcclusionMode=BLOCK_UNTRUSTED
    1379: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#28389 z=2000000}
exit=0
circle cell=0 number_px=342 label_px=108
adb exec-out screencap -p exit=0 cache/m6k-infinix-circle.png masked RGB sha256=e410d68980e6770279e43027cb84911e05dd8e8474a04c0148d3a3c5ea057cb7
$ adb shell 'sh /data/local/tmp/m6k.47fceb1f/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.47fceb1f/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.47fceb1f/fps_overlay.sh --log'
measurement source=none metric=none state=synthetic
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=29627 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=29626 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
loop done presented=6 skipped=0 wakeups=5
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
$ adb shell 'sh /data/local/tmp/m6k.47fceb1f/fps_overlay.sh --hold-secs 40 --synthetic --verbose --decimal --color --no-label --x 180 --y 480'
started pid=29747 log=/data/local/tmp/m6k.47fceb1f/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.47fceb1f/fps_overlay.sh --log'
measurement source=none metric=none state=synthetic
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=29748 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=29747 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(180,480)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'cat /proc/29747/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28391, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[180,480][305,605], ownerPid=29747, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007c7bfac710, touchOcclusionMode=BLOCK_UNTRUSTED
    1769: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#28391 z=2000000}
exit=0
no-label cell=0 number_px=405 label_px=0
adb exec-out screencap -p exit=0 cache/m6k-infinix-no-label.png masked RGB sha256=5e4ff791e64560d9254a8fa5318ef307b07905a3554b08c8ce4d8d1bd8957a20
$ adb shell 'sh /data/local/tmp/m6k.47fceb1f/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.47fceb1f/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.47fceb1f/fps_overlay.sh --log'
measurement source=none metric=none state=synthetic
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=29748 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=29747 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(180,480)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
loop done presented=6 skipped=0 wakeups=4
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
$ adb shell 'sh /data/local/tmp/m6k.47fceb1f/fps_overlay.sh --hold-secs 40 --synthetic --verbose --stats --decimal'
started pid=29872 log=/data/local/tmp/m6k.47fceb1f/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.47fceb1f/fps_overlay.sh --log'
measurement source=none metric=none state=synthetic
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=29873 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=29872 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'cat /proc/29872/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28395, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=29872, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007c7bf8b8d0, touchOcclusionMode=BLOCK_UNTRUSTED
    1379: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
adb exec-out screencap -p exit=0 (500, 125) cache/m6k-infinix-stats.png masked RGB sha256=fea13454c6eea06890a8b799d55124e22a6e13ce5d507dcef7c5808c43b73a0b
stats cell=0 value_px=523 label_px=108
stats cell=1 value_px=48 label_px=129
stats cell=2 value_px=48 label_px=121
stats cell=3 value_px=48 label_px=149
$ adb shell 'sh /data/local/tmp/m6k.47fceb1f/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.47fceb1f/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.47fceb1f/fps_overlay.sh --log'
measurement source=none metric=none state=synthetic
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=29873 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=29872 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
loop done presented=6 skipped=0 wakeups=4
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
PASS synthetic circle, pill, color, labels and position
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sha256sum /data/local/tmp/m6k.47fceb1f/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.47fceb1f/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.47fceb1f/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.47fceb1f/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.47fceb1f/fps-overlay /data/local/tmp/m6k.47fceb1f/measure.sh /data/local/tmp/m6k.47fceb1f/measure.rc /data/local/tmp/m6k.47fceb1f/measure.log /data/local/tmp/m6k.47fceb1f/session.log /data/local/tmp/m6k.47fceb1f/fps_overlay.sh /data/local/tmp/m6k.47fceb1f/fps_overlay.log /data/local/tmp/m6k.47fceb1f/state /data/local/tmp/m6k.47fceb1f/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.47fceb1f'
exit=0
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
PASS M6k infinix visuals cleanup and display settings verified
exit=0
$ python3 -B -u tests/m6k_device.py visuals --profile oppo --serial OPPO_WIFI_3
ANDROID_SERIAL=OPPO_WIFI_3 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.02717a11'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.02717a11/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 104.7 MB/s (1892376 bytes in 0.017s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.02717a11/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.02717a11/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.02717a11/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.02717a11/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.02717a11/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.02717a11/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'sha256sum /data/local/tmp/m6k.02717a11/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.02717a11/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.02717a11/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb push scripts/device_run.sh /data/local/tmp/m6k.02717a11/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 1.1 MB/s (3453 bytes in 0.003s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.02717a11/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.02717a11/fps_overlay.sh'
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/m6k.02717a11/fps_overlay.sh
exit=0
$ adb shell 'sh /data/local/tmp/m6k.02717a11/fps_overlay.sh --hold-secs 40 --synthetic --verbose '
started pid=25145 log=/data/local/tmp/m6k.02717a11/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.02717a11/fps_overlay.sh --log'
measurement source=none metric=none state=synthetic
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=25146 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=25145 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=circle buffer=112x112 pos=(40,300)
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'cat /proc/25145/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=351, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][152,412], ownerPid=25145, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006d9a7c9380, touchOcclusionMode=BLOCK_UNTRUSTED
    887: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=351, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][152,412], ownerPid=25145, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006d9a7c9380, touchOcclusionMode=BLOCK_UNTRUSTED
    887: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#351 z=2000000}
exit=0
circle cell=0 number_px=274 label_px=101
adb exec-out screencap -p exit=0 cache/m6k-oppo-circle.png masked RGB sha256=fa0eba4f25380b75a5989dc38668950bd583f69f5ad40c3776e3f224aa665d9b
$ adb shell 'sh /data/local/tmp/m6k.02717a11/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.02717a11/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.02717a11/fps_overlay.sh --log'
measurement source=none metric=none state=synthetic
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=25146 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=25145 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=circle buffer=112x112 pos=(40,300)
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
loop done presented=8 skipped=0 wakeups=7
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
$ adb shell 'sh /data/local/tmp/m6k.02717a11/fps_overlay.sh --hold-secs 40 --synthetic --verbose --decimal --color --no-label --x 180 --y 480'
started pid=25233 log=/data/local/tmp/m6k.02717a11/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.02717a11/fps_overlay.sh --log'
measurement source=none metric=none state=synthetic
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=25234 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=25233 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=circle buffer=112x112 pos=(180,480)
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'cat /proc/25233/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=353, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[180,480][292,592], ownerPid=25233, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006e861cf7b0, touchOcclusionMode=BLOCK_UNTRUSTED
    815: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=353, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[180,480][292,592], ownerPid=25233, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006e861cf7b0, touchOcclusionMode=BLOCK_UNTRUSTED
    815: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#353 z=2000000}
exit=0
no-label cell=0 number_px=337 label_px=0
adb exec-out screencap -p exit=0 cache/m6k-oppo-no-label.png masked RGB sha256=d43461847629e9e39870965098abf1a65fcca46f15e5eb397d74ce4cd1d632c4
$ adb shell 'sh /data/local/tmp/m6k.02717a11/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.02717a11/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.02717a11/fps_overlay.sh --log'
measurement source=none metric=none state=synthetic
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=25234 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=25233 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=circle buffer=112x112 pos=(180,480)
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
loop done presented=7 skipped=0 wakeups=6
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
$ adb shell 'sh /data/local/tmp/m6k.02717a11/fps_overlay.sh --hold-secs 40 --synthetic --verbose --stats --decimal'
started pid=25319 log=/data/local/tmp/m6k.02717a11/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.02717a11/fps_overlay.sh --log'
measurement source=none metric=none state=synthetic
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=25320 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=25319 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'cat /proc/25319/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=355, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=25319, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006e34884230, touchOcclusionMode=BLOCK_UNTRUSTED
    815: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=355, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=25319, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006e34884230, touchOcclusionMode=BLOCK_UNTRUSTED
    815: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
adb exec-out screencap -p exit=0 (448, 112) cache/m6k-oppo-stats.png masked RGB sha256=7ac62e9770d2afe0b0638859381fad177bd013f2bf2fa4325eb6a2fe514c8172
stats cell=0 value_px=408 label_px=101
stats cell=1 value_px=28 label_px=95
stats cell=2 value_px=28 label_px=130
stats cell=3 value_px=28 label_px=137
$ adb shell 'sh /data/local/tmp/m6k.02717a11/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.02717a11/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.02717a11/fps_overlay.sh --log'
measurement source=none metric=none state=synthetic
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=25320 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=25319 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
loop done presented=7 skipped=0 wakeups=6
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
PASS synthetic circle, pill, color, labels and position
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sha256sum /data/local/tmp/m6k.02717a11/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.02717a11/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.02717a11/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.02717a11/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.02717a11/fps-overlay /data/local/tmp/m6k.02717a11/measure.sh /data/local/tmp/m6k.02717a11/measure.rc /data/local/tmp/m6k.02717a11/measure.log /data/local/tmp/m6k.02717a11/session.log /data/local/tmp/m6k.02717a11/fps_overlay.sh /data/local/tmp/m6k.02717a11/fps_overlay.log /data/local/tmp/m6k.02717a11/state /data/local/tmp/m6k.02717a11/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.02717a11'
exit=0
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
PASS M6k oppo visuals cleanup and display settings verified
exit=0
```

</details>

### M6k touch delivery and pass-through

Includes forced ELF and Parcel trials, cancellation, forced death and a
forced profile mismatch at startup for draw-only input pass-through.

<details>
<summary>Transcript 9 · 1,237 lines</summary>

```text
$ python3 -B -u tests/m6k_device.py routing --profile infinix --serial emulator-5554
ANDROID_SERIAL=emulator-5554 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.928307f2'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.928307f2/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 151.2 MB/s (1892376 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.928307f2/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.928307f2/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.928307f2/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.928307f2/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.928307f2/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.928307f2/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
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
$ adb shell 'sha256sum /data/local/tmp/m6k.928307f2/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.928307f2/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.928307f2/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb push scripts/device_run.sh /data/local/tmp/m6k.928307f2/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 5.3 MB/s (3453 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.928307f2/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.928307f2/fps_overlay.sh'
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/m6k.928307f2/fps_overlay.sh
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m5f.5a4946f7'
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5f.5a4946f7/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 10.9 MB/s (3453 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.5a4946f7/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.5a4946f7/fps_overlay.sh'
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/m5f.5a4946f7/fps_overlay.sh
exit=0
$ adb push target/tmpka0q0_au/receiver /data/local/tmp/m5f.5a4946f7/fps-overlay
target/tmpka0q0_au/receiver: 1 file pushed, 0 skipped. 133.4 MB/s (1199496 bytes in 0.009s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.5a4946f7/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.5a4946f7/fps-overlay'
e6c51c6f0ffb3ab54bfb7398ede9bc7fe0ef01cd8491ea5391007ed76296d4e2  /data/local/tmp/m5f.5a4946f7/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.5a4946f7/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.5a4946f7/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 300 --y 300 --state /data/local/tmp/m5f.5a4946f7/state'
started pid=5401 log=/data/local/tmp/m5f.5a4946f7/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.5a4946f7/fps_overlay.sh --log'
probe backend=full pid=5405 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m5f.5a4946f7/fps_overlay.sh --log'
probe backend=full pid=5405 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=5401 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(300,300)
stress presented=1 skipped=0 finalColor=initial
exit=0
$ adb shell 'sh /data/local/tmp/m5f.5a4946f7/fps_overlay.sh --log'
probe backend=full pid=5405 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=5401 uid=2000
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
$ adb shell 'rm -f /data/local/tmp/m6k.928307f2/state'
exit=0
$ adb shell 'sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m6k.928307f2/state'
started pid=5495 log=/data/local/tmp/m6k.928307f2/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=5498 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=5498 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=5495 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
exit=0
$ adb shell 'sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=5498 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=5495 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=25s input=true
exit=0
$ adb shell 'cat /proc/5495/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28654, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=5495, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007c7bf2e7d0, touchOcclusionMode=BLOCK_UNTRUSTED
    944: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'dumpsys input | grep fps_underly'
      1: name=fps_underly, id=28638, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[300,300][800,425], ownerPid=5401, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007c7bf10f10, touchOcclusionMode=BLOCK_UNTRUSTED
    1217: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input motionevent DOWN 545 360'
exit=0
$ adb shell 'dumpsys input | grep -E "fps_underly|fps_overlay"'
        4 : name='fps_underly', targetFlags=FOREGROUND | SPLIT, forwardingWindowToken=0x0, mDeviceStates=-1:[touchingPointers=[Pointer(id=0, FINGER)], downTimeInTarget=44131325000000, hoveringPointers=[], pilferingPointerIds=<none>]
      0: name=fps_overlay, id=28654, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=5495, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007c7bf2e7d0, touchOcclusionMode=BLOCK_UNTRUSTED
      1: name=fps_underly, id=28638, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[300,300][800,425], ownerPid=5401, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007c7bf10f10, touchOcclusionMode=BLOCK_UNTRUSTED
    944: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1217: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input motionevent UP 545 360'
exit=0
$ adb shell 'input swipe 545 360 645 360 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.5a4946f7/state'
400 300
exit=0
$ adb shell 'test ! -e /data/local/tmp/m6k.928307f2/state'
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28654, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=5495, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007c7bf2e7d0, touchOcclusionMode=BLOCK_UNTRUSTED
    944: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input motionevent DOWN 200 360'
exit=0
$ adb shell 'input motionevent MOVE 300 360'
exit=0
$ adb shell 'input motionevent CANCEL 300 360'
exit=0
$ adb shell 'cat /data/local/tmp/m6k.928307f2/state'
140 300
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28654, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[140,300][640,425], ownerPid=5495, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007c7bf2e7d0, touchOcclusionMode=BLOCK_UNTRUSTED
    944: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'kill -KILL 5495'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
exit=1
$ adb shell 'dumpsys input | grep fps_overlay'
exit=1
$ adb shell 'input swipe 500 360 580 360 250'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.5a4946f7/state'
480 300
exit=0
$ adb shell 'sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --stop'
not running
exit=0
$ adb shell 'sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5f.5a4946f7/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.5a4946f7/fps_overlay.sh --status'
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
$ adb shell 'rm -f /data/local/tmp/m6k.928307f2/state'
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_WI_TIER=elf sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m6k.928307f2/state'
started pid=5803 log=/data/local/tmp/m6k.928307f2/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=5805 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=5805 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=5803 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
exit=0
$ adb shell 'sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=5805 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=5803 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Elf layout=Transsion16 pointerBase=None dispatcher=verified
presentation mode=full downgrade=none
event loop hold=25s input=true
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28667, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=5803, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007c7bfa3e10, touchOcclusionMode=BLOCK_UNTRUSTED
    875: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 240 360 340 460 300'
exit=0
$ adb shell 'cat /data/local/tmp/m6k.928307f2/state'
140 400
exit=0
$ adb shell 'sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --status'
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
$ adb shell 'rm -f /data/local/tmp/m6k.928307f2/state'
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_WI_TIER=parcel sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m6k.928307f2/state'
started pid=5943 log=/data/local/tmp/m6k.928307f2/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=5948 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=5948 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=5943 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
exit=0
$ adb shell 'sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=5948 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=5943 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Parcel layout=Transsion16 pointerBase=None dispatcher=verified
presentation mode=full downgrade=none
event loop hold=25s input=true
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28669, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=5943, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007c7bffe7d0, touchOcclusionMode=BLOCK_UNTRUSTED
    825: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 240 360 340 460 300'
exit=0
$ adb shell 'cat /data/local/tmp/m6k.928307f2/state'
140 400
exit=0
$ adb shell 'sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --status'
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
$ adb shell 'rm -f /data/local/tmp/m5f.5a4946f7/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.5a4946f7/fps_overlay.sh --hold-secs 40 --stats --stress-frames 1 --verbose --x 300 --y 300 --state /data/local/tmp/m5f.5a4946f7/state'
started pid=6073 log=/data/local/tmp/m5f.5a4946f7/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.5a4946f7/fps_overlay.sh --log'
probe backend=full pid=6077 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m5f.5a4946f7/fps_overlay.sh --log'
probe backend=full pid=6077 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=6073 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(300,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
event loop hold=40s input=true
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --hold-secs 30 --stats --stress-frames 1 --verbose --x 40 --y 300'
started pid=6118 log=/data/local/tmp/m6k.928307f2/fps_overlay.log
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=draw abi=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=draw pid=6119 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=6118 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=30s input=false
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=draw abi=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=draw pid=6119 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=6118 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=30s input=false
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#28673, id=28673, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=6118, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'dumpsys input | grep fps_underly'
      1: name=fps_underly, id=28671, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[300,300][800,425], ownerPid=6073, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007c7be92090, touchOcclusionMode=BLOCK_UNTRUSTED
    825: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 400 360 480 360 250'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.5a4946f7/state'
380 300
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.928307f2/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5f.5a4946f7/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.5a4946f7/fps_overlay.sh --status'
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
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_underly'
exit=1
$ adb shell 'dumpsys input | grep fps_underly'
exit=1
$ adb shell 'rm -f /data/local/tmp/m5f.5a4946f7/fps-overlay /data/local/tmp/m5f.5a4946f7/fps_overlay.sh /data/local/tmp/m5f.5a4946f7/fps_overlay.log /data/local/tmp/m5f.5a4946f7/state /data/local/tmp/m5f.5a4946f7/lll'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5f.5a4946f7'
exit=0
PASS draw-only pass-through and receiver cleanup
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sha256sum /data/local/tmp/m6k.928307f2/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.928307f2/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.928307f2/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.928307f2/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.928307f2/fps-overlay /data/local/tmp/m6k.928307f2/measure.sh /data/local/tmp/m6k.928307f2/measure.rc /data/local/tmp/m6k.928307f2/measure.log /data/local/tmp/m6k.928307f2/session.log /data/local/tmp/m6k.928307f2/fps_overlay.sh /data/local/tmp/m6k.928307f2/fps_overlay.log /data/local/tmp/m6k.928307f2/state /data/local/tmp/m6k.928307f2/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.928307f2'
exit=0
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
PASS M6k infinix routing cleanup and display settings verified
exit=0
$ python3 -B -u tests/m6k_device.py routing --profile oppo --serial OPPO_WIFI_3
ANDROID_SERIAL=OPPO_WIFI_3 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.13ed778f'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.13ed778f/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 107.8 MB/s (1892376 bytes in 0.017s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.13ed778f/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.13ed778f/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.13ed778f/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.13ed778f/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.13ed778f/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.13ed778f/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'sha256sum /data/local/tmp/m6k.13ed778f/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.13ed778f/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.13ed778f/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb push scripts/device_run.sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 3.2 MB/s (3453 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.13ed778f/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.13ed778f/fps_overlay.sh'
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/m6k.13ed778f/fps_overlay.sh
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m5f.c36e19a6'
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m5f.c36e19a6/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 5.6 MB/s (3453 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.c36e19a6/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.c36e19a6/fps_overlay.sh'
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/m5f.c36e19a6/fps_overlay.sh
exit=0
$ adb push target/tmpdlbywx9d/receiver /data/local/tmp/m5f.c36e19a6/fps-overlay
target/tmpdlbywx9d/receiver: 1 file pushed, 0 skipped. 124.9 MB/s (1199496 bytes in 0.009s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5f.c36e19a6/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5f.c36e19a6/fps-overlay'
0bfb73c27f8c02d6631871b843d2b571fc352a192542fc197a9ae4a90d844f45  /data/local/tmp/m5f.c36e19a6/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m5f.c36e19a6/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.c36e19a6/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 92 --y 300 --state /data/local/tmp/m5f.c36e19a6/state'
started pid=25848 log=/data/local/tmp/m5f.c36e19a6/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.c36e19a6/fps_overlay.sh --log'
probe backend=full pid=25849 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m5f.c36e19a6/fps_overlay.sh --log'
probe backend=full pid=25849 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=25848 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
exit=0
$ adb shell 'sh /data/local/tmp/m5f.c36e19a6/fps_overlay.sh --log'
probe backend=full pid=25849 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=25848 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(92,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=25s input=true
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.13ed778f/state'
exit=0
$ adb shell 'sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m6k.13ed778f/state'
started pid=25889 log=/data/local/tmp/m6k.13ed778f/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=25890 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=25890 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=25889 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
exit=0
$ adb shell 'sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=25890 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=25889 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=25s input=true
exit=0
$ adb shell 'cat /proc/25889/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=359, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=25889, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006eecf11da0, touchOcclusionMode=BLOCK_UNTRUSTED
    887: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=359, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=25889, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006eecf11da0, touchOcclusionMode=BLOCK_UNTRUSTED
    887: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'dumpsys input | grep fps_underly'
      1: name=fps_underly, id=357, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[92,300][540,412], ownerPid=25848, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006eece81cf0, touchOcclusionMode=BLOCK_UNTRUSTED
    876: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
      1: name=fps_underly, id=357, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[92,300][540,412], ownerPid=25848, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006eece81cf0, touchOcclusionMode=BLOCK_UNTRUSTED
    876: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input motionevent DOWN 493 360'
exit=0
$ adb shell 'dumpsys input | grep -E "fps_underly|fps_overlay"'
        0 : name='fps_underly', targetFlags=FOREGROUND | SPLIT, forwardingWindowToken=0x0, mDeviceStates=-1:[touchingPointers=[Pointer(id=0, FINGER)], downTimeInTarget=616487000000, hoveringPointers=[], pilferingPointerIds=<none>]
      0: name=fps_overlay, id=359, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=25889, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006eecf11da0, touchOcclusionMode=BLOCK_UNTRUSTED
      1: name=fps_underly, id=357, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[92,300][540,412], ownerPid=25848, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006eece81cf0, touchOcclusionMode=BLOCK_UNTRUSTED
    887: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    876: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
        0 : name='fps_underly', targetFlags=FOREGROUND | SPLIT, forwardingWindowToken=0x0, mDeviceStates=-1:[touchingPointers=[Pointer(id=0, FINGER)], downTimeInTarget=616487000000, hoveringPointers=[], pilferingPointerIds=<none>]
      0: name=fps_overlay, id=359, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=25889, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006eecf11da0, touchOcclusionMode=BLOCK_UNTRUSTED
      1: name=fps_underly, id=357, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[92,300][540,412], ownerPid=25848, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006eece81cf0, touchOcclusionMode=BLOCK_UNTRUSTED
    887: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    876: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input motionevent UP 493 360'
exit=0
$ adb shell 'input swipe 493 360 593 360 300'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.c36e19a6/state'
192 300
exit=0
$ adb shell 'test ! -e /data/local/tmp/m6k.13ed778f/state'
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=359, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=25889, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006eecf11da0, touchOcclusionMode=BLOCK_UNTRUSTED
    887: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=359, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=25889, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006eecf11da0, touchOcclusionMode=BLOCK_UNTRUSTED
    887: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input motionevent DOWN 200 360'
exit=0
$ adb shell 'input motionevent MOVE 300 360'
exit=0
$ adb shell 'input motionevent CANCEL 300 360'
exit=0
$ adb shell 'cat /data/local/tmp/m6k.13ed778f/state'
140 300
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=359, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[140,300][588,412], ownerPid=25889, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006eecf11da0, touchOcclusionMode=BLOCK_UNTRUSTED
    887: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=359, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[140,300][588,412], ownerPid=25889, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006eecf11da0, touchOcclusionMode=BLOCK_UNTRUSTED
    887: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'kill -KILL 25889'
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
exit=1
$ adb shell 'dumpsys input | grep fps_overlay'
exit=1
$ adb shell 'input swipe 448 360 528 360 250'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.c36e19a6/state'
272 300
exit=0
$ adb shell 'sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --stop'
not running
exit=0
$ adb shell 'sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5f.c36e19a6/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.c36e19a6/fps_overlay.sh --status'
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
$ adb shell 'rm -f /data/local/tmp/m6k.13ed778f/state'
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_WI_TIER=elf sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m6k.13ed778f/state'
started pid=26083 log=/data/local/tmp/m6k.13ed778f/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=26086 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=26086 parentPoolStarts=0
backend=full abi=4
exit=0
$ adb shell 'sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=26086 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=26083 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Elf layout=Aosp16/ColorOs16 pointerBase=None dispatcher=verified
presentation mode=full downgrade=none
event loop hold=25s input=true
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=361, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=26083, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006e34912170, touchOcclusionMode=BLOCK_UNTRUSTED
    876: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=361, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=26083, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006e34912170, touchOcclusionMode=BLOCK_UNTRUSTED
    876: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 240 360 340 460 300'
exit=0
$ adb shell 'cat /data/local/tmp/m6k.13ed778f/state'
140 400
exit=0
$ adb shell 'sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --status'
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
$ adb shell 'rm -f /data/local/tmp/m6k.13ed778f/state'
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_WI_TIER=parcel sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --hold-secs 25 --stats --stress-frames 1 --verbose --x 40 --y 300 --state /data/local/tmp/m6k.13ed778f/state'
started pid=26177 log=/data/local/tmp/m6k.13ed778f/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=26180 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=26180 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=26177 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
exit=0
$ adb shell 'sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=26180 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=26177 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Parcel layout=Aosp16/ColorOs16 pointerBase=None dispatcher=verified
presentation mode=full downgrade=none
event loop hold=25s input=true
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=363, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=26177, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006e34913010, touchOcclusionMode=BLOCK_UNTRUSTED
    876: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=363, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=26177, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006e34913010, touchOcclusionMode=BLOCK_UNTRUSTED
    876: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 240 360 340 460 300'
exit=0
$ adb shell 'cat /data/local/tmp/m6k.13ed778f/state'
140 400
exit=0
$ adb shell 'sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --status'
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
$ adb shell 'rm -f /data/local/tmp/m5f.c36e19a6/state'
exit=0
$ adb shell 'sh /data/local/tmp/m5f.c36e19a6/fps_overlay.sh --hold-secs 40 --stats --stress-frames 1 --verbose --x 92 --y 300 --state /data/local/tmp/m5f.c36e19a6/state'
started pid=26270 log=/data/local/tmp/m5f.c36e19a6/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m5f.c36e19a6/fps_overlay.sh --log'
probe backend=full pid=26271 parentPoolStarts=0
exit=0
$ adb shell 'sh /data/local/tmp/m5f.c36e19a6/fps_overlay.sh --log'
probe backend=full pid=26271 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=26270 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(92,300)
stress presented=1 skipped=0 finalColor=initial
exit=0
$ adb shell 'sh /data/local/tmp/m5f.c36e19a6/fps_overlay.sh --log'
probe backend=full pid=26271 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=26270 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(92,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
event loop hold=40s input=true
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --hold-secs 30 --stats --stress-frames 1 --verbose --x 40 --y 300'
started pid=26310 log=/data/local/tmp/m6k.13ed778f/fps_overlay.log
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=draw abi=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=draw pid=26311 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=26310 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=30s input=false
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=draw abi=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=draw pid=26311 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=26310 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=30s input=false
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#367, id=367, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=26310, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
      0: name=fps_overlay#367, id=367, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=26310, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'dumpsys input | grep fps_underly'
      1: name=fps_underly, id=365, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[92,300][540,412], ownerPid=26270, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006e349134f0, touchOcclusionMode=BLOCK_UNTRUSTED
    876: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
      1: name=fps_underly, id=365, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[92,300][540,412], ownerPid=26270, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006e349134f0, touchOcclusionMode=BLOCK_UNTRUSTED
    876: channelName='fps_underly', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 400 360 480 360 250'
exit=0
$ adb shell 'cat /data/local/tmp/m5f.c36e19a6/state'
172 300
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.13ed778f/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m5f.c36e19a6/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m5f.c36e19a6/fps_overlay.sh --status'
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
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_underly'
exit=1
$ adb shell 'dumpsys input | grep fps_underly'
exit=1
$ adb shell 'rm -f /data/local/tmp/m5f.c36e19a6/fps-overlay /data/local/tmp/m5f.c36e19a6/fps_overlay.sh /data/local/tmp/m5f.c36e19a6/fps_overlay.log /data/local/tmp/m5f.c36e19a6/state /data/local/tmp/m5f.c36e19a6/lll'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5f.c36e19a6'
exit=0
PASS draw-only pass-through and receiver cleanup
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sha256sum /data/local/tmp/m6k.13ed778f/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.13ed778f/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.13ed778f/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.13ed778f/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.13ed778f/fps-overlay /data/local/tmp/m6k.13ed778f/measure.sh /data/local/tmp/m6k.13ed778f/measure.rc /data/local/tmp/m6k.13ed778f/measure.log /data/local/tmp/m6k.13ed778f/session.log /data/local/tmp/m6k.13ed778f/fps_overlay.sh /data/local/tmp/m6k.13ed778f/fps_overlay.log /data/local/tmp/m6k.13ed778f/state /data/local/tmp/m6k.13ed778f/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.13ed778f'
exit=0
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
PASS M6k oppo routing cleanup and display settings verified
exit=0
```

</details>

### M6k rotation and restoration

Full and draw-only checks compare masked pixels across orientations.

<details>
<summary>Transcript 10 · 1,609 lines</summary>

```text
$ python3 -B -u tests/m6k_device.py rotation --profile infinix --serial emulator-5554
ANDROID_SERIAL=emulator-5554 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.609e06ea'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.609e06ea/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 160.0 MB/s (1892376 bytes in 0.011s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.609e06ea/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.609e06ea/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.609e06ea/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.609e06ea/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.609e06ea/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.609e06ea/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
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
$ adb shell 'sha256sum /data/local/tmp/m6k.609e06ea/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.609e06ea/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.609e06ea/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb push scripts/device_run.sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 7.9 MB/s (3453 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.609e06ea/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.609e06ea/fps_overlay.sh'
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/m6k.609e06ea/fps_overlay.sh
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.609e06ea/state'
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m5t.90ce9b93'
exit=0
$ adb push tests/m5t_guard.sh /data/local/tmp/m5t.90ce9b93/guard.sh
tests/m5t_guard.sh: 1 file pushed, 0 skipped. 1.9 MB/s (1226 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5t.90ce9b93/guard.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5t.90ce9b93/guard.sh'
8523917e9ad5f48808892c659854bb8c232440ac725730fd7973f78f69ca447d  /data/local/tmp/m5t.90ce9b93/guard.sh
exit=0
$ adb push target/tmpcqw0n1le/watch /data/local/tmp/m5t.90ce9b93/watch
target/tmpcqw0n1le/watch: 1 file pushed, 0 skipped. 0.4 MB/s (74 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5t.90ce9b93/watch'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5t.90ce9b93/watch'
79d3b2f1953a457bc6048cde11d9de813e2762224dc792fcbd1cc7859cde0c76  /data/local/tmp/m5t.90ce9b93/watch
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
$ adb shell -T 'exec sh /data/local/tmp/m5t.90ce9b93/guard.sh '"'"'lock 0'"'"' default 0 0'
$ adb shell 'cmd window fixed-to-user-rotation enabled'
exit=0
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --hold-secs 40 --stress-frames 1 --stats --text 59 --verbose --state /data/local/tmp/m6k.609e06ea/state'
started pid=7294 log=/data/local/tmp/m6k.609e06ea/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=7295 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=7294 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=7295 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=7294 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'cat /proc/7294/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28675, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][540,425], ownerPid=7294, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007c7bf95510, touchOcclusionMode=BLOCK_UNTRUSTED
    1028: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
adb exec-out screencap -p exit=0 (500, 125) cache/m6k-infinix-portrait.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'input swipe 200 360 400 560 300'
exit=0
$ adb shell 'cat /data/local/tmp/m6k.609e06ea/state'
240 500
exit=0
$ adb shell 'cat /data/local/tmp/m6k.609e06ea/state'
240 500
exit=0
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=7295 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=7294 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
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
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --hold-secs 40 --stress-frames 1 --stats --text 59 --verbose --state /data/local/tmp/m6k.609e06ea/state'
started pid=7474 log=/data/local/tmp/m6k.609e06ea/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=7475 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=7474 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(240,500)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=7475 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=7474 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(240,500)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'cat /proc/7474/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=7475 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=7474 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(240,500)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
loop done presented=1 skipped=0 wakeups=0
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
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --hold-secs 40 --stress-frames 1 --stats --text 59 --verbose --state /data/local/tmp/m6k.609e06ea/state --x 40 --y 2470'
started pid=7597 log=/data/local/tmp/m6k.609e06ea/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=7599 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=7597 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2470)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=7599 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=7597 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2470)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'cat /proc/7597/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28679, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,2470][540,2595], ownerPid=7597, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007c7bec05d0, touchOcclusionMode=BLOCK_UNTRUSTED
    1028: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
adb exec-out screencap -p exit=0 (500, 125) cache/m6k-infinix-full-portrait.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'cat /data/local/tmp/m6k.609e06ea/fps_overlay.log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=7599 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=7597 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2470)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'cat /data/local/tmp/m6k.609e06ea/fps_overlay.log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=7599 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=7597 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2470)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'cat /data/local/tmp/m6k.609e06ea/fps_overlay.log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=7599 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=7597 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2470)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
display changed=2720x1224 orientation=1 pos=(40,1099)
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28679, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[1224,0][1224,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[0,40][125,540], ownerPid=7597, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007c7bec05d0, touchOcclusionMode=BLOCK_UNTRUSTED
    1028: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
adb exec-out screencap -p exit=0 (500, 125) cache/m6k-infinix-full-landscape.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=7599 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=7597 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2470)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
display changed=2720x1224 orientation=1 pos=(40,1099)
loop done presented=1 skipped=0 wakeups=0
state saved on exit (40,1099)
exiting cleanly pos=(40,1099)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cat /data/local/tmp/m6k.609e06ea/state'
40 1099
exit=0
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --hold-secs 40 --stress-frames 1 --stats --text 59 --verbose --state /data/local/tmp/m6k.609e06ea/state --x 2000 --y 300'
started pid=7997 log=/data/local/tmp/m6k.609e06ea/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=7999 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=7997 uid=2000
binderPoolStarts=1
display=2720x1224 orientation=1
density=2.225 source=wm-override
state loaded (40,1099)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(2000,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=7999 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=7997 uid=2000
binderPoolStarts=1
display=2720x1224 orientation=1
density=2.225 source=wm-override
state loaded (40,1099)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(2000,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'cat /proc/7997/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=28702, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[1224,0][1224,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[799,2000][924,2500], ownerPid=7997, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007c7be84410, touchOcclusionMode=BLOCK_UNTRUSTED
    1028: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 2160 360 2260 460 300'
exit=0
$ adb shell 'cat /data/local/tmp/m6k.609e06ea/state'
2100 400
exit=0
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=7999 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=7997 uid=2000
binderPoolStarts=1
display=2720x1224 orientation=1
density=2.225 source=wm-override
state loaded (40,1099)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(2000,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
state saved (2100,400)
loop done presented=1 skipped=0 wakeups=38
state saved on exit (2100,400)
exiting cleanly pos=(2100,400)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --hold-secs 40 --stress-frames 1 --stats --text 59 --verbose --state /data/local/tmp/m6k.609e06ea/state --x 40 --y 2470'
started pid=8271 log=/data/local/tmp/m6k.609e06ea/fps_overlay.log
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=draw abi=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=draw pid=8275 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=8271 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (2100,400)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2470)
stress presented=1 skipped=0 finalColor=initial
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=40s input=false
exit=0
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=draw abi=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=draw pid=8275 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=8271 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (2100,400)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2470)
stress presented=1 skipped=0 finalColor=initial
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=40s input=false
exit=0
$ adb shell 'cat /proc/8271/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#28727, id=28727, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=8271, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
adb exec-out screencap -p exit=0 (500, 125) cache/m6k-infinix-draw-portrait.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'cat /data/local/tmp/m6k.609e06ea/fps_overlay.log'
measurement source=none metric=none state=stress
attestation backend=draw abi=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=draw pid=8275 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=8271 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (2100,400)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2470)
stress presented=1 skipped=0 finalColor=initial
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=40s input=false
exit=0
$ adb shell 'cat /data/local/tmp/m6k.609e06ea/fps_overlay.log'
measurement source=none metric=none state=stress
attestation backend=draw abi=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=draw pid=8275 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=8271 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (2100,400)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2470)
stress presented=1 skipped=0 finalColor=initial
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=40s input=false
display changed=2720x1224 orientation=1 pos=(40,1099)
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#28727, id=28727, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[1224,0][1224,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=8271, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
adb exec-out screencap -p exit=0 (500, 125) cache/m6k-infinix-draw-landscape.png masked RGB sha256=dfab83f19d2bda763d44bb189e9fa24f3dc47aa32148a34d96fa8856db7a14d8
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.609e06ea/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=draw abi=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=draw pid=8275 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=8271 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
state loaded (2100,400)
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,2470)
stress presented=1 skipped=0 finalColor=initial
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=40s input=false
display changed=2720x1224 orientation=1 pos=(40,1099)
loop done presented=1 skipped=0 wakeups=0
state saved on exit (40,1099)
exiting cleanly pos=(40,1099)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cat /data/local/tmp/m6k.609e06ea/state'
40 1099
exit=0
$ adb shell 'cmd window user-rotation lock 0'
exit=0
armed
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
$ adb shell 'rm -f /data/local/tmp/m5t.90ce9b93/guard.sh /data/local/tmp/m5t.90ce9b93/watch'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5t.90ce9b93'
exit=0
PASS saved position, full and draw-only rotation, clamp, masked pixels and landscape drag
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sha256sum /data/local/tmp/m6k.609e06ea/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.609e06ea/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.609e06ea/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.609e06ea/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.609e06ea/fps-overlay /data/local/tmp/m6k.609e06ea/measure.sh /data/local/tmp/m6k.609e06ea/measure.rc /data/local/tmp/m6k.609e06ea/measure.log /data/local/tmp/m6k.609e06ea/session.log /data/local/tmp/m6k.609e06ea/fps_overlay.sh /data/local/tmp/m6k.609e06ea/fps_overlay.log /data/local/tmp/m6k.609e06ea/state /data/local/tmp/m6k.609e06ea/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.609e06ea'
exit=0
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
PASS M6k infinix rotation cleanup and display settings verified
exit=0
$ python3 -B -u tests/m6k_device.py rotation --profile oppo --serial OPPO_WIFI_3
ANDROID_SERIAL=OPPO_WIFI_3 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.a77499dd'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.a77499dd/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 149.2 MB/s (1892376 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.a77499dd/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.a77499dd/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.a77499dd/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.a77499dd/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.a77499dd/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.a77499dd/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'sha256sum /data/local/tmp/m6k.a77499dd/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.a77499dd/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.a77499dd/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb push scripts/device_run.sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 2.0 MB/s (3453 bytes in 0.002s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.a77499dd/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.a77499dd/fps_overlay.sh'
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/m6k.a77499dd/fps_overlay.sh
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.a77499dd/state'
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m5t.6064c8a4'
exit=0
$ adb push tests/m5t_guard.sh /data/local/tmp/m5t.6064c8a4/guard.sh
tests/m5t_guard.sh: 1 file pushed, 0 skipped. 0.5 MB/s (1226 bytes in 0.002s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5t.6064c8a4/guard.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5t.6064c8a4/guard.sh'
8523917e9ad5f48808892c659854bb8c232440ac725730fd7973f78f69ca447d  /data/local/tmp/m5t.6064c8a4/guard.sh
exit=0
$ adb push target/tmpchthrukw/watch /data/local/tmp/m5t.6064c8a4/watch
target/tmpchthrukw/watch: 1 file pushed, 0 skipped. 0.1 MB/s (74 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m5t.6064c8a4/watch'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m5t.6064c8a4/watch'
79d3b2f1953a457bc6048cde11d9de813e2762224dc792fcbd1cc7859cde0c76  /data/local/tmp/m5t.6064c8a4/watch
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
$ adb shell -T 'exec sh /data/local/tmp/m5t.6064c8a4/guard.sh '"'"'lock 0'"'"' default 0 0'
$ adb shell 'cmd window fixed-to-user-rotation enabled'
exit=0
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --hold-secs 40 --stress-frames 1 --stats --text 59 --verbose --state /data/local/tmp/m6k.a77499dd/state'
started pid=26787 log=/data/local/tmp/m6k.a77499dd/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=26788 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=26787 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=26788 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=26787 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'cat /proc/26787/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=369, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=26787, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006e96cdc530, touchOcclusionMode=BLOCK_UNTRUSTED
    786: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=369, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][488,412], ownerPid=26787, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006e96cdc530, touchOcclusionMode=BLOCK_UNTRUSTED
    786: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
adb exec-out screencap -p exit=0 (448, 112) cache/m6k-oppo-portrait.png masked RGB sha256=50398d79329e4f8de9754f74e9789d9245397bad159dab8a832cc8c96214035b
$ adb shell 'input swipe 200 360 400 560 300'
exit=0
$ adb shell 'cat /data/local/tmp/m6k.a77499dd/state'
240 500
exit=0
$ adb shell 'cat /data/local/tmp/m6k.a77499dd/state'
240 500
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=26788 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=26787 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state missing/corrupt; using default (40,300)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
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
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --hold-secs 40 --stress-frames 1 --stats --text 59 --verbose --state /data/local/tmp/m6k.a77499dd/state'
started pid=26892 log=/data/local/tmp/m6k.a77499dd/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=26893 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=26892 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(240,500)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=26893 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=26892 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(240,500)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'cat /proc/26892/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=26893 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=26892 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(240,500)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
loop done presented=1 skipped=0 wakeups=0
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
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --hold-secs 40 --stress-frames 1 --stats --text 59 --verbose --state /data/local/tmp/m6k.a77499dd/state --x 40 --y 1346'
started pid=26972 log=/data/local/tmp/m6k.a77499dd/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=26973 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=26972 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,1346)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=26973 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=26972 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,1346)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'cat /proc/26972/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=373, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,1346][488,1458], ownerPid=26972, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006d9a7c8300, touchOcclusionMode=BLOCK_UNTRUSTED
    1001: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=373, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,1346][488,1458], ownerPid=26972, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006d9a7c8300, touchOcclusionMode=BLOCK_UNTRUSTED
    1001: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
adb exec-out screencap -p exit=0 (448, 112) cache/m6k-oppo-full-portrait.png masked RGB sha256=50398d79329e4f8de9754f74e9789d9245397bad159dab8a832cc8c96214035b
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'cat /data/local/tmp/m6k.a77499dd/fps_overlay.log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=26973 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=26972 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,1346)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'cat /data/local/tmp/m6k.a77499dd/fps_overlay.log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=26973 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=26972 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,1346)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'cat /data/local/tmp/m6k.a77499dd/fps_overlay.log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=26973 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=26972 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,1346)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
display changed=1570x720 orientation=1 pos=(40,608)
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=373, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[720,0][720,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[0,40][112,488], ownerPid=26972, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006d9a7c8300, touchOcclusionMode=BLOCK_UNTRUSTED
    1001: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=373, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[720,0][720,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[0,40][112,488], ownerPid=26972, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006d9a7c8300, touchOcclusionMode=BLOCK_UNTRUSTED
    1001: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
adb exec-out screencap -p exit=0 (448, 112) cache/m6k-oppo-full-landscape.png masked RGB sha256=50398d79329e4f8de9754f74e9789d9245397bad159dab8a832cc8c96214035b
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=26973 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=26972 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (240,500)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,1346)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
display changed=1570x720 orientation=1 pos=(40,608)
loop done presented=1 skipped=0 wakeups=0
state saved on exit (40,608)
exiting cleanly pos=(40,608)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cat /data/local/tmp/m6k.a77499dd/state'
40 608
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --hold-secs 40 --stress-frames 1 --stats --text 59 --verbose --state /data/local/tmp/m6k.a77499dd/state --x 902 --y 300'
started pid=27215 log=/data/local/tmp/m6k.a77499dd/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=27216 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=27215 uid=2000
binderPoolStarts=1
display=1570x720 orientation=1
density=2 source=wm-physical
state loaded (40,608)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(902,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=27216 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=27215 uid=2000
binderPoolStarts=1
display=1570x720 orientation=1
density=2 source=wm-physical
state loaded (40,608)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(902,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
exit=0
$ adb shell 'cat /proc/27215/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=381, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[720,0][720,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[308,902][420,1350], ownerPid=27215, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006eece827a0, touchOcclusionMode=BLOCK_UNTRUSTED
    930: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
      0: name=fps_overlay, id=381, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[720,0][720,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[308,902][420,1350], ownerPid=27215, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400006eece827a0, touchOcclusionMode=BLOCK_UNTRUSTED
    930: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'input swipe 1062 360 1162 460 300'
exit=0
$ adb shell 'cat /data/local/tmp/m6k.a77499dd/state'
1002 400
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=27216 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=27215 uid=2000
binderPoolStarts=1
display=1570x720 orientation=1
density=2 source=wm-physical
state loaded (40,608)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(902,300)
stress presented=1 skipped=0 finalColor=initial
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=40s input=true
state saved (1002,400)
loop done presented=1 skipped=0 wakeups=38
state saved on exit (1002,400)
exiting cleanly pos=(1002,400)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window user-rotation lock 0'
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --hold-secs 40 --stress-frames 1 --stats --text 59 --verbose --state /data/local/tmp/m6k.a77499dd/state --x 40 --y 1346'
started pid=27334 log=/data/local/tmp/m6k.a77499dd/fps_overlay.log
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=draw abi=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=draw pid=27335 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=27334 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (1002,400)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,1346)
stress presented=1 skipped=0 finalColor=initial
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=40s input=false
exit=0
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=draw abi=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=draw pid=27335 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=27334 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (1002,400)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,1346)
stress presented=1 skipped=0 finalColor=initial
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=40s input=false
exit=0
$ adb shell 'cat /proc/27334/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#389, id=389, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=27334, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
      0: name=fps_overlay#389, id=389, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=27334, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
adb exec-out screencap -p exit=0 (448, 112) cache/m6k-oppo-draw-portrait.png masked RGB sha256=50398d79329e4f8de9754f74e9789d9245397bad159dab8a832cc8c96214035b
$ adb shell 'cmd window user-rotation lock 1'
exit=0
$ adb shell 'cat /data/local/tmp/m6k.a77499dd/fps_overlay.log'
measurement source=none metric=none state=stress
attestation backend=draw abi=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=draw pid=27335 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=27334 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (1002,400)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,1346)
stress presented=1 skipped=0 finalColor=initial
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=40s input=false
exit=0
$ adb shell 'cat /data/local/tmp/m6k.a77499dd/fps_overlay.log'
measurement source=none metric=none state=stress
attestation backend=draw abi=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=draw pid=27335 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=27334 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (1002,400)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,1346)
stress presented=1 skipped=0 finalColor=initial
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=40s input=false
display changed=1570x720 orientation=1 pos=(40,608)
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#389, id=389, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[720,0][720,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=27334, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
      0: name=fps_overlay#389, id=389, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[720,0][720,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=27334, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
adb exec-out screencap -p exit=0 (448, 112) cache/m6k-oppo-draw-landscape.png masked RGB sha256=50398d79329e4f8de9754f74e9789d9245397bad159dab8a832cc8c96214035b
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.a77499dd/fps_overlay.sh --log'
measurement source=none metric=none state=stress
attestation backend=draw abi=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=draw pid=27335 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=27334 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
state loaded (1002,400)
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,1346)
stress presented=1 skipped=0 finalColor=initial
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=40s input=false
display changed=1570x720 orientation=1 pos=(40,608)
loop done presented=1 skipped=0 wakeups=0
state saved on exit (40,608)
exiting cleanly pos=(40,608)
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cat /data/local/tmp/m6k.a77499dd/state'
40 608
exit=0
$ adb shell 'cmd window user-rotation lock 0'
exit=0
armed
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
$ adb shell 'rm -f /data/local/tmp/m5t.6064c8a4/guard.sh /data/local/tmp/m5t.6064c8a4/watch'
exit=0
$ adb shell 'rmdir /data/local/tmp/m5t.6064c8a4'
exit=0
PASS saved position, full and draw-only rotation, clamp, masked pixels and landscape drag
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'sha256sum /data/local/tmp/m6k.a77499dd/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.a77499dd/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.a77499dd/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.a77499dd/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.a77499dd/fps-overlay /data/local/tmp/m6k.a77499dd/measure.sh /data/local/tmp/m6k.a77499dd/measure.rc /data/local/tmp/m6k.a77499dd/measure.log /data/local/tmp/m6k.a77499dd/session.log /data/local/tmp/m6k.a77499dd/fps_overlay.sh /data/local/tmp/m6k.a77499dd/fps_overlay.log /data/local/tmp/m6k.a77499dd/state /data/local/tmp/m6k.a77499dd/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.a77499dd'
exit=0
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
PASS M6k oppo rotation cleanup and display settings verified
exit=0
```

</details>

### M6k live trace replay

Recheck both successful pairs from saved host logs with the stronger cumulative
min/max checks. The expected task order comes from the ActivityManager replies.
Verify the candidate and rollback bytes separately.

```text
$ PYTHONPATH=tests python3 -B - <<'PY'
from pathlib import Path
import re
from device_profile import INFINIX, OPPO
from m6k_live import verify, compare
from m5n_trace import analyze
from m6k_measure import M6J
base = Path('target/m6/m6k')
for profile, switches, control in [(INFINIX, 'ki3switch', 'ki4control'), (OPPO, 'ko4switch', 'ko-control')]:
    for action, name in [('switches', switches), ('control', control)]:
        raw = (base / (name + '.log')).read_text()
        assert 'sha256=' + M6J in raw and profile.fingerprint in raw
        assert raw.rstrip().endswith('PASS M6k ' + profile.name + ' ' + action + ' cleanup and display settings verified')
        log, = re.findall(r"fps_overlay.sh --log'\n(.*?)\nexit=0\n", raw, re.S)
        if action == 'switches':
            observed = re.findall(r'^(\d+) (settings|other)$', raw, re.M)
            unique = [pair for i, pair in enumerate(observed) if not i or pair != observed[i-1]]
            assert [kind for _,kind in unique] == ['other'] + 5*['settings','other']
            tasks = [task for task, _ in unique]
            assert len(set(tasks[::2])) == 1
        else:
            tasks = [re.search(r'M6k control start task=(\d+)', raw)[1]]
            trace, = re.findall(r'^(ready \d+\n.*?^finish \d+\n)', raw, re.S | re.M)
            assert analyze(trace, [int(tasks[0])] * 2)[0] == 'clean'
        last = verify(log, profile, tasks)
        if action == 'control': compare(last, trace, tasks[0])
        print(profile.name, action, 'verified', len(tasks), 'generations, last sample count', last[3])
PY
infinix switches verified 11 generations, last sample count 4
task=367 WMS before=144.32 candidate=144.2 after=144.33 tolerance=14.43 fps
infinix control verified 1 generations, last sample count 18
oppo switches verified 11 generations, last sample count 2
task=8899 WMS before=59.82 candidate=60.0 after=60.25 tolerance=6.00 fps
oppo control verified 1 generations, last sample count 10
exit=0
$ sha256sum target/m6/candidate/fps-overlay target/m6/candidate/inventory.json target/m6/aarch64-linux-android/release/fps-overlay target/m5g-qualified/aarch64-linux-android/release/fps-overlay target/m5n/fps-callbacks
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  target/m6/candidate/fps-overlay
9e3f20310ddb9c0536b5fb0ccef4187ee71f0ea4dd5c825f8a3ff7f532a3a4cf  target/m6/candidate/inventory.json
726a17639f889441214ed1f78ec4346b2a6b73535b9668b499d8bddc54f7428a  target/m6/aarch64-linux-android/release/fps-overlay
155392873c9f9a8f3baa7f8e04ce4a8e70cb04223229cce01949988333b8e3d0  target/m5g-qualified/aarch64-linux-android/release/fps-overlay
340f8e8d2b79f5118393894cdb16b8a9b0b0cce7180b0338501c9f9dd0a8330e  target/m5n/fps-callbacks
exit=0
```

### M6k Infinix soak and interrupted OPPO workload

Infinix completed the mixed-use run and restored its 600000 ms timeout. The
OPPO measurement ran to completion, but the outer controlled-scroll check
failed after Settings lost focus. Only the later OPPO run counts. Traceback
line excerpts here reflect edits made while the earlier host process ran.

<details>
<summary>Transcript 11 · 1,144 lines</summary>

```text
$ python3 -B -u tests/m6k_device.py soak --profile infinix --serial emulator-5554
ANDROID_SERIAL=emulator-5554 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.641dcdd1'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.641dcdd1/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 153.1 MB/s (1892376 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.641dcdd1/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.641dcdd1/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.641dcdd1/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.641dcdd1/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.641dcdd1/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.641dcdd1/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.641dcdd1/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.641dcdd1/fps-overlay
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb push tests/m5g_measure.sh /data/local/tmp/m6k.641dcdd1/measure.sh
tests/m5g_measure.sh: 1 file pushed, 0 skipped. 7.8 MB/s (3315 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.641dcdd1/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.641dcdd1/measure.sh'
0ea1856bd8e1208506b2a60a560020759a69f4edf5e048519c9cf9848b2e753e  /data/local/tmp/m6k.641dcdd1/measure.sh
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
M6k measurement: /data/data/com.termux/files/home/fps-overlay/target/m6/m6k/measure/infinix-soak-1798381190013995146
$ adb shell 'cd /data/local/tmp/m6k.641dcdd1 || exit 1; rm -f measure.log measure.rc || exit 1; nohup sh -c '"'"'sh measure.sh soak >measure.log 2>&1; echo $? >measure.rc'"'"' </dev/null >/dev/null 2>&1 & echo $!'
20893
exit=0
$ adb shell 'cd /data/local/tmp/m6k.641dcdd1 || exit 1; if test -s measure.rc; then cat measure.rc; else echo running; fi; cat measure.log' (poll until exit)
temporary screen_off_timeout 600000 -> 1800000
launch 1 pid=20907 start=45509.89 ready=45510.67 first=45510.69
sample uptime_s Pss_kB Anon_kB File_kB SwapPss_kB PrivateDirty_kB FDs threads user_ticks system_ticks
sample 45510.69 20551 16676 3854 0 17412 26 4 14 7
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    790: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=348 fps=15 samples=1 avg=15 min=15 max=15
sample 45570.95 1703 1140 560 15564 1136 26 4 42 34
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    790: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=348 fps=34 samples=114 avg=64 min=10 max=90
sample 45631.34 1628 1084 540 15620 1084 26 4 73 61
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    790: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=348 fps=60 samples=231 avg=60 min=10 max=90
sample 45691.68 1692 1100 589 15620 1096 26 4 100 83
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    790: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=361 fps=90 samples=4 avg=77 min=58 max=90
sample 45751.99 1639 1108 527 15616 1104 26 4 129 114
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    790: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=317 fps=28 samples=15 avg=73 min=28 max=90
sample 45812.29 1716 1144 569 15580 1132 27 4 171 150
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    790: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=361 fps=93 samples=1 avg=93 min=93 max=93
sample 45872.67 1673 1140 530 15596 1128 27 4 205 185
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    790: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=317 fps=38 samples=13 avg=46 min=35 max=117
sample 45932.96 1681 1152 526 15584 1140 27 4 253 224
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    790: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=317 fps=90 samples=118 avg=41 min=9 max=117
sample 45993.23 1673 1152 518 15584 1140 27 4 282 251
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    790: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=317 fps=90 samples=222 avg=54 min=7 max=117
sample 46053.42 1610 1128 479 15608 1120 27 4 318 281
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    790: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=317 fps=56 samples=334 avg=56 min=7 max=117
sample 46113.65 1652 1144 505 15592 1124 27 4 352 310
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    790: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=361 fps=60 samples=14 avg=80 min=46 max=116
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=full pid=20911 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=20907 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=348 (children=Some([348]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=348 (stats reset)
FPS callback registered task=348 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=700s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=348 fps=15 samples=1 avg=15 min=15 max=15
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=348 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=2 generation=2
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=317 (stats reset)
FPS callback registered task=317 generation=3; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=317 generation=3
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=4; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=2 generation=4
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=361 (stats reset)
FPS callback registered task=361 generation=5; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=361 generation=5
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=6; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=2 generation=6
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=317 (stats reset)
FPS callback registered task=317 generation=7; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=317 generation=7
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=8; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=2 generation=8
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=361 (stats reset)
FPS callback registered task=361 generation=9; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=361 generation=9
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=10; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=2 generation=10
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=317 (stats reset)
FPS callback registered task=317 generation=11; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=317 generation=11
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=12; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=2 generation=12
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=315 (stats reset)
FPS callback registered task=315 generation=13; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=315 generation=13
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=14; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=2 generation=14
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=317 (stats reset)
FPS callback registered task=317 generation=15; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=317 generation=15
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=16; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=2 generation=16
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=317 (stats reset)
FPS callback registered task=317 generation=17; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=317 generation=17
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=18; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=2 generation=18
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=317 (stats reset)
FPS callback registered task=317 generation=19; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=317 generation=19
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
FPS callback registered task=2 generation=20; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=2 generation=20
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=361 (stats reset)
FPS callback registered task=361 generation=21; waiting for first sample
measurement source=window_manager metric=task_fps state=active
loop done presented=935 skipped=0 wakeups=2052
FPS callback unregistered task=361 generation=21
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=361 fps=60 samples=14 avg=80 min=46 max=116
fps_changes=824
stopped 1 exit=0
measure.sh exit=0
$ adb get-serialno
emulator-5554
exit=0
$ adb shell 'getprop ro.build.fingerprint'
Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.641dcdd1/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.641dcdd1/fps-overlay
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
ready ms n=1 min=780 median=780 p90=780 p95=780 max=780
first observed live FPS ms n=1 min=800 median=800 p90=800 p95=800 max=800
soak duration=602.96s CPU ticks=641 hz=100 one-core=1.063% balanced registrations=21
PSS KiB: start=20551 end=1652 min=1610 max=20551
Anon KiB: start=16676 end=1144 min=1084 max=16676
File KiB: start=3854 end=505 min=479 max=3854
Swap KiB: start=0 end=15592 min=0 max=15620
Private dirty KiB: start=17412 end=1124 min=1084 max=17412
FDs: start=26 end=27 min=26 max=27
Threads: start=4 end=4 min=4 max=4
PASS soak, full live with touch, verified callbacks and SIGTERM
$ adb shell 'sha256sum /data/local/tmp/m6k.641dcdd1/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.641dcdd1/fps-overlay
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.641dcdd1/fps-overlay /data/local/tmp/m6k.641dcdd1/measure.sh /data/local/tmp/m6k.641dcdd1/measure.rc /data/local/tmp/m6k.641dcdd1/measure.log /data/local/tmp/m6k.641dcdd1/session.log /data/local/tmp/m6k.641dcdd1/fps_overlay.sh /data/local/tmp/m6k.641dcdd1/fps_overlay.log /data/local/tmp/m6k.641dcdd1/state /data/local/tmp/m6k.641dcdd1/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.641dcdd1'
exit=0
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
PASS M6k infinix soak cleanup and display settings verified
exit=0
$ python3 -B -u tests/m6k_device.py soak --profile oppo --serial OPPO_WIFI_3 --scroll
ANDROID_SERIAL=OPPO_WIFI_3 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.32bc613d'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.32bc613d/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 140.2 MB/s (1892376 bytes in 0.013s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.32bc613d/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.32bc613d/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.32bc613d/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.32bc613d/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.32bc613d/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.32bc613d/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb shell 'am start -W -a android.settings.MANAGE_APPLICATIONS_SETTINGS'
Starting: Intent { act=android.settings.MANAGE_APPLICATIONS_SETTINGS }
Status: ok
LaunchState: WARM
Activity: com.android.settings/.Settings$ManageApplicationsActivity
TotalTime: 452
WaitTime: 492
Complete
exit=0
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{2f62e13 u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
exit=0
$ adb get-serialno
OPPO_WIFI_3
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.32bc613d/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.32bc613d/fps-overlay
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb push tests/m5g_measure.sh /data/local/tmp/m6k.32bc613d/measure.sh
tests/m5g_measure.sh: 1 file pushed, 0 skipped. 5.3 MB/s (3315 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.32bc613d/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.32bc613d/measure.sh'
0ea1856bd8e1208506b2a60a560020759a69f4edf5e048519c9cf9848b2e753e  /data/local/tmp/m6k.32bc613d/measure.sh
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
M6k measurement: /data/data/com.termux/files/home/fps-overlay/target/m6/m6k/measure/oppo-soak-1798381066036137523
$ adb shell 'cd /data/local/tmp/m6k.32bc613d || exit 1; rm -f measure.log measure.rc || exit 1; nohup sh -c '"'"'sh measure.sh soak >measure.log 2>&1; echo $? >measure.rc'"'"' </dev/null >/dev/null 2>&1 & echo $!'
1462
exit=0
$ adb shell 'cd /data/local/tmp/m6k.32bc613d || exit 1; if test -s measure.rc; then cat measure.rc; else echo running; fi; cat measure.log' (poll until exit)
launch 1 pid=1530 start=1235.70 ready=1237.10 first=1237.13
sample uptime_s Pss_kB Anon_kB File_kB SwapPss_kB PrivateDirty_kB FDs threads user_ticks system_ticks
sample 1237.13 15541 13232 2289 0 13240 18 4 19 7
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=8902 fps=60 samples=2 avg=60 min=59 max=60
sample 1297.61 15504 13256 2230 0 13256 19 4 39 29
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=8902 fps=22 samples=40 avg=30 min=6 max=60
sample 1358.04 1531 892 626 12372 760 19 4 53 49
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=8902 fps=115 samples=122 avg=49 min=1 max=121
sample 1418.99 1590 900 676 12380 768 19 4 72 70
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=8902 fps=15 samples=203 avg=65 min=1 max=121
sample 1479.31 1530 924 592 12364 776 19 4 86 92
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=5 fps=1 samples=28 avg=2 min=1 max=9
sample 1539.66 1604 932 656 12364 784 19 4 99 118
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=5 fps=60 samples=58 avg=20 min=0 max=60
sample 1599.96 1486 912 560 12388 768 19 4 108 133
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=5 fps=0 samples=72 avg=22 min=0 max=60
sample 1660.27 1530 920 595 12388 776 19 4 124 154
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=5 fps=120 samples=99 avg=46 min=0 max=120
sample 1720.56 1572 928 628 12388 784 19 4 140 174
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=5 fps=120 samples=129 avg=63 min=0 max=120
sample 1780.88 1474 908 553 12412 772 19 4 154 193
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=5 fps=0 samples=160 avg=63 min=0 max=120
sample 1841.20 1484 916 553 12412 780 19 4 170 211
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    1318: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=5 fps=0 samples=189 avg=53 min=0 max=120
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=1569 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=1530 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8902 (children=Some([8902]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8902 (stats reset)
FPS callback registered task=8902 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=700s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8902 fps=59 samples=1 avg=59 min=59 max=59
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=8902 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=5 (stats reset)
FPS callback registered task=5 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
loop done presented=392 skipped=0 wakeups=732
FPS callback unregistered task=5 generation=2
stack listener unregistered
exiting cleanly pos=(40,300)
live fps task=5 fps=0 samples=189 avg=53 min=0 max=120
fps_changes=210
stopped 1 exit=0
measure.sh exit=0
$ adb get-serialno
OPPO_WIFI_3
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.32bc613d/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.32bc613d/fps-overlay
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
ready ms n=1 min=1400 median=1400 p90=1400 p95=1400 max=1400
first observed live FPS ms n=1 min=1430 median=1430 p90=1430 p95=1430 max=1430
soak duration=604.07s CPU ticks=355 hz=100 one-core=0.588% balanced registrations=2
PSS KiB: start=15541 end=1484 min=1474 max=15541
Anon KiB: start=13232 end=916 min=892 max=13256
File KiB: start=2289 end=553 min=553 max=2289
Swap KiB: start=0 end=12412 min=0 max=12412
Private dirty KiB: start=13240 end=780 min=760 max=13256
FDs: start=18 end=19 min=18 max=19
Threads: start=4 end=4 min=4 max=4
PASS soak, full live with touch, verified callbacks and SIGTERM
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{97b2596 u0 com.android.launcher/com.android.launcher.Launcher}
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.32bc613d/fps-overlay /data/local/tmp/m6k.32bc613d/measure.sh /data/local/tmp/m6k.32bc613d/measure.rc /data/local/tmp/m6k.32bc613d/measure.log /data/local/tmp/m6k.32bc613d/session.log /data/local/tmp/m6k.32bc613d/fps_overlay.sh /data/local/tmp/m6k.32bc613d/fps_overlay.log /data/local/tmp/m6k.32bc613d/state /data/local/tmp/m6k.32bc613d/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.32bc613d'
exit=0
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 78, in scroll
    failures = []
                ^
  File "/data/data/com.termux/files/usr/lib/python3.14/subprocess.py", line 578, in run
    raise CalledProcessError(retcode, process.args,
                             output=stdout, stderr=stderr)
subprocess.CalledProcessError: Command '['adb', 'shell', "dumpsys window | grep mCurrentFocus= | grep -F ' u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}' >/dev/null && input swipe 360 1177 360 523 640"]' returned non-zero exit status 1.

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 140, in <module>
    with motion(profile, args.action) if args.scroll else nullcontext():

  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 132, in main
    parser.error('--scroll requires a live measurement')
             ~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/data/data/com.termux/files/usr/lib/python3.14/contextlib.py", line 148, in __exit__
    next(self.gen)
    ~~~~^^^^^^^^^^
  File "/data/data/com.termux/files/home/fps-overlay/tests/m6k_device.py", line 95, in motion
    try:

RuntimeError: controlled scrolling interrupted
exit=1
```

</details>

### M6k worker interruption and OPPO soak setup

Test the detached launcher's normal and interrupted paths with short shell
fixtures, then start the OPPO repeat from Settings and return to Home once
the staged process starts. There is no scrolling helper in this repeat.

<details>
<summary>Transcript 12 · 288 lines</summary>

```text
$ PYTHONPATH=tests ANDROID_SERIAL=OPPO_WIFI_3 python3 -B - <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
import time
from unittest.mock import patch
from m6k_device import OPPO, ROOT, install, preflight, shell, stage
from m6k_measure import collect
serial = 'OPPO_WIFI_3'
before = preflight(serial, OPPO)
with stage(OPPO) as directory, TemporaryDirectory(dir=ROOT/'target') as local:
    script = Path(local)/'measure.sh'
    script.write_text('echo start\ntrap "echo restored; exit 19" TERM\nfor i in $(seq 1 14); do sleep 1; done\necho complete\n')
    install(script, directory + '/measure.sh')
    def interrupt(*_):
        time.sleep(1)
        assert shell('cat ' + directory + '/measure.log') == 'start'
        raise KeyboardInterrupt
    try:
        with patch('m6k_measure.poll_measurement', interrupt):
            collect(directory, 'soak', Path(local)/'unused')
    except KeyboardInterrupt:
        assert shell('cat ' + directory + '/measure.rc') == '19'
        assert shell('cat ' + directory + '/measure.log') == 'start\nrestored'
    else:
        raise AssertionError('interrupt swallowed')
with stage(OPPO) as directory, TemporaryDirectory(dir=ROOT/'target') as local:
    script = Path(local)/'measure.sh'
    script.write_text('echo start\nsleep 3\necho complete\n')
    install(script, directory + '/measure.sh')
    assert collect(directory, 'restart', Path(local)/'ok.log') == 'start\ncomplete\n'
assert preflight(serial, OPPO) == before
print('PASS interrupted and successful measurement worker, restoration trap, RC and cleanup')
PY
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.5fd23e99'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.5fd23e99/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 85.9 MB/s (1892376 bytes in 0.021s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.5fd23e99/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.5fd23e99/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.5fd23e99/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.5fd23e99/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.5fd23e99/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.5fd23e99/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb push target/tmpuogvw83f/measure.sh /data/local/tmp/m6k.5fd23e99/measure.sh
target/tmpuogvw83f/measure.sh: 1 file pushed, 0 skipped. 0.1 MB/s (99 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.5fd23e99/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.5fd23e99/measure.sh'
8c6154e2a162db013dac64a0a60dfc55f4f6dc612987756e041ce42f022df0f7  /data/local/tmp/m6k.5fd23e99/measure.sh
exit=0
$ adb shell 'cd /data/local/tmp/m6k.5fd23e99 || exit 1; nohup sh -c '"'"'sh measure.sh soak >measure.log 2>&1 & worker=$!; echo "$worker" >measure.pid; wait "$worker"; echo $? >measure.rc'"'"' </dev/null >/dev/null 2>&1 & echo $!'
8827
exit=0
$ adb shell 'cat /data/local/tmp/m6k.5fd23e99/measure.log'
start
exit=0
$ adb shell 'cd /data/local/tmp/m6k.5fd23e99 || exit 1; test -s measure.rc && exit 0; read -r worker <measure.pid || exit 1; case "$worker" in ""|*[!0-9]*) exit 1;; esac; test "$worker" -gt 1 && test "$(readlink /proc/$worker/cwd)" = "$PWD" && test "$(tr "\000" " " </proc/$worker/cmdline)" = "sh measure.sh soak " && kill -TERM "$worker"'
exit=0
$ adb shell 'cd /data/local/tmp/m6k.5fd23e99 && (test -s measure.rc || sleep 5); if test -s measure.rc; then echo finished; fi'
finished
exit=0
$ adb shell 'cat /data/local/tmp/m6k.5fd23e99/measure.rc'
19
exit=0
$ adb shell 'cat /data/local/tmp/m6k.5fd23e99/measure.log'
start
restored
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.5fd23e99/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.5fd23e99/fps-overlay
exit=0
$ adb shell 'test ! -e /data/local/tmp/m6k.5fd23e99/measure.pid || test -s /data/local/tmp/m6k.5fd23e99/measure.rc'
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.5fd23e99/fps-overlay /data/local/tmp/m6k.5fd23e99/measure.sh /data/local/tmp/m6k.5fd23e99/measure.pid /data/local/tmp/m6k.5fd23e99/measure.rc /data/local/tmp/m6k.5fd23e99/measure.log /data/local/tmp/m6k.5fd23e99/session.log /data/local/tmp/m6k.5fd23e99/fps_overlay.sh /data/local/tmp/m6k.5fd23e99/fps_overlay.log /data/local/tmp/m6k.5fd23e99/state /data/local/tmp/m6k.5fd23e99/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.5fd23e99'
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.de730297'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.de730297/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 150.1 MB/s (1892376 bytes in 0.012s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.de730297/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.de730297/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.de730297/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.de730297/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.de730297/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.de730297/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb push target/tmpfougpjh_/measure.sh /data/local/tmp/m6k.de730297/measure.sh
target/tmpfougpjh_/measure.sh: 1 file pushed, 0 skipped. 0.1 MB/s (33 bytes in 0.000s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.de730297/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.de730297/measure.sh'
6784feeaea6539fe697a841dd823ad8a427dd53c73fd3661676e870990277634  /data/local/tmp/m6k.de730297/measure.sh
exit=0
$ adb shell 'cd /data/local/tmp/m6k.de730297 || exit 1; nohup sh -c '"'"'sh measure.sh smoke >measure.log 2>&1 & worker=$!; echo "$worker" >measure.pid; wait "$worker"; echo $? >measure.rc'"'"' </dev/null >/dev/null 2>&1 & echo $!'
8876
exit=0
$ adb shell 'cd /data/local/tmp/m6k.de730297 || exit 1; if test -s measure.rc; then cat measure.rc; else echo running; fi; cat measure.log' (poll until exit)
start
complete
measure.sh exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.de730297/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.de730297/fps-overlay
exit=0
$ adb shell 'test ! -e /data/local/tmp/m6k.de730297/measure.pid || test -s /data/local/tmp/m6k.de730297/measure.rc'
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.de730297/fps-overlay /data/local/tmp/m6k.de730297/measure.sh /data/local/tmp/m6k.de730297/measure.pid /data/local/tmp/m6k.de730297/measure.rc /data/local/tmp/m6k.de730297/measure.log /data/local/tmp/m6k.de730297/session.log /data/local/tmp/m6k.de730297/fps_overlay.sh /data/local/tmp/m6k.de730297/fps_overlay.log /data/local/tmp/m6k.de730297/state /data/local/tmp/m6k.de730297/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.de730297'
exit=0
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
PASS interrupted and successful measurement worker, restoration trap, RC and cleanup
exit=0
$ adb -s OPPO_WIFI_3 shell am start -W -a android.settings.SETTINGS
Starting: Intent { act=android.settings.SETTINGS }
Warning: Activity not started, its current task has been brought to the front
Status: ok
LaunchState: RELAUNCH
Activity: com.android.settings/.SubSettings
TotalTime: 783
WaitTime: 815
Complete
exit=0
$ python3 -B - <<'PY'
import subprocess, time
cmd = ['adb','-s','OPPO_WIFI_3','shell']
for _ in range(55):
    if subprocess.run(cmd+['pidof','fps-overlay']).returncode == 0:
        time.sleep(1.2)
        subprocess.run(cmd+['dumpsys window | grep mCurrentFocus= | grep com.android.settings'],check=True)
        subprocess.run(cmd+['input','keyevent','KEYCODE_HOME'],check=True)
        print('Settings -> Home')
        break
    time.sleep(.2)
else:
    raise AssertionError('not started')
PY
9204
  mCurrentFocus=Window{29e9642 u0 com.android.settings/com.android.settings.SubSettings}
Settings -> Home
exit=0
```

</details>

### M6k negative replays

Mutate copies of the saved traces only. Require rejection even if the original
process and teardown otherwise succeeded.

```text
$ PYTHONPATH=tests python3 -B - <<'PY'
from pathlib import Path
import re
from device_profile import INFINIX
from m6k_live import verify
from m6k_measure import checked
base = Path('target/m6/m6k')
raw = (base/'ki4control.log').read_text()
log, = re.findall(r"fps_overlay.sh --log'\n(.*?)\nexit=0\n", raw, re.S)
task, = re.findall(r'M6k control start task=(\d+)', raw)
first, second, *_ = re.findall(r'^live fps .*$', log, re.M)
def reject(reason, check, original, mutated):
    assert original != mutated
    try:
        check(mutated)
    except AssertionError:
        print('rejected:', reason)
        return
    raise RuntimeError(reason)
validate = lambda data: verify(data, INFINIX, [task])
validate(log)
reject('wrong task', validate, log, log.replace(first, first.replace('task='+task, 'task=99')))
reject('stale count', validate, log, log.replace(second, first))
reject('impossible average', validate, log, log.replace(second, re.sub(r'avg=\S+', 'avg=999', second)))
reject('inactive stream', validate, log, log.replace('state=active','state=waiting reason=first sample'))
reject('missing unregister', validate, log, log.replace('FPS callback unregistered', 'missing'))
path, = (base/'measure').glob('infinix-soak-*/measure.log')
block = path.read_text().split('launch ',1)[1]
validate = lambda data: checked(data, INFINIX)
validate(block)
reject('no live value between register and unregister', validate, block,
       re.sub(r'^live fps .*$', '', block, flags=re.M))
reject('missing attestation', validate, block, block.replace('ids=pinned', 'ids=unexpected'))
reject('measurement fallback', validate, block, block.replace('metric=task_fps','metric=layer_fps'))
PY
rejected: wrong task
rejected: stale count
rejected: impossible average
rejected: inactive stream
rejected: missing unregister
rejected: no live value between register and unregister
rejected: missing attestation
rejected: measurement fallback
exit=0
```

### M6k OPPO soak repeat

Ten-minute run without automated scrolling; the Settings → Home command is above.

<details>
<summary>Transcript 13 · 667 lines</summary>

```text
$ python3 -B -u tests/m6k_device.py soak --profile oppo --serial OPPO_WIFI_3
ANDROID_SERIAL=OPPO_WIFI_3 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.1b1f57ab'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.1b1f57ab/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 201.7 MB/s (1892376 bytes in 0.009s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.1b1f57ab/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.1b1f57ab/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.1b1f57ab/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.1b1f57ab/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.1b1f57ab/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.1b1f57ab/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb get-serialno
OPPO_WIFI_3
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.1b1f57ab/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.1b1f57ab/fps-overlay
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb push tests/m5g_measure.sh /data/local/tmp/m6k.1b1f57ab/measure.sh
tests/m5g_measure.sh: 1 file pushed, 0 skipped. 3.1 MB/s (3315 bytes in 0.001s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.1b1f57ab/measure.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.1b1f57ab/measure.sh'
0ea1856bd8e1208506b2a60a560020759a69f4edf5e048519c9cf9848b2e753e  /data/local/tmp/m6k.1b1f57ab/measure.sh
exit=0
$ adb shell 'getconf CLK_TCK'
100
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
M6k measurement: /data/data/com.termux/files/home/fps-overlay/target/m6/m6k/measure/oppo-soak-1798381803348186875
$ adb shell 'cd /data/local/tmp/m6k.1b1f57ab || exit 1; nohup sh -c '"'"'sh measure.sh soak >measure.log 2>&1 & worker=$!; echo "$worker" >measure.pid; wait "$worker"; echo $? >measure.rc'"'"' </dev/null >/dev/null 2>&1 & echo $!'
9195
exit=0
$ adb shell 'cd /data/local/tmp/m6k.1b1f57ab || exit 1; if test -s measure.rc; then cat measure.rc; else echo running; fi; cat measure.log' (poll until exit)
launch 1 pid=9204 start=1972.79 ready=1973.80 first=1973.82
sample uptime_s Pss_kB Anon_kB File_kB SwapPss_kB PrivateDirty_kB FDs threads user_ticks system_ticks
sample 1973.82 16682 13224 3436 0 13944 18 4 19 9
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=8897 fps=62 samples=1 avg=62 min=62 max=62
sample 2034.13 16617 13244 3352 0 13244 19 4 38 30
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=5 fps=0 samples=28 avg=22 min=0 max=60
sample 2094.44 16620 13256 3342 0 13256 19 4 58 50
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=5 fps=1 samples=66 avg=55 min=0 max=121
sample 2154.75 16628 13264 3343 0 13264 19 4 73 69
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=5 fps=0 samples=96 avg=46 min=0 max=121
sample 2215.05 5685 2744 2924 10528 2744 19 4 86 86
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=5 fps=117 samples=132 avg=45 min=0 max=121
sample 2275.37 5395 2740 2637 10536 2736 19 4 97 106
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=8896 fps=1 samples=35 avg=40 min=1 max=120
sample 2335.69 3379 908 2456 12376 904 19 4 107 123
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=8896 fps=43 samples=63 avg=39 min=1 max=120
sample 2396.03 3590 916 2659 12376 904 19 4 117 141
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=5 fps=120 samples=21 avg=100 min=40 max=121
sample 2456.31 3596 924 2658 12376 912 19 4 133 161
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=5 fps=0 samples=51 avg=105 min=0 max=121
sample 2516.63 3503 1132 2356 12384 1120 19 4 191 258
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=5 fps=5 samples=84 avg=94 min=0 max=121
sample 2576.94 3523 1152 2356 12372 1136 19 4 205 281
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
    494: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
  mWakefulness=Awake
live fps task=5 fps=60 samples=115 avg=71 min=0 max=121
attestation backend=full abi=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=full pid=9207 parentPoolStarts=0
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=9204 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8897 (children=Some([8897]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8897 (stats reset)
FPS callback registered task=8897 generation=1; waiting for first sample
input attached fd=17 attachRc=0 tier=Profile layout=Aosp16/ColorOs16 pointerBase=Some(168) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=700s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=8897 fps=62 samples=1 avg=62 min=62 max=62
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=8897 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=5 (stats reset)
FPS callback registered task=5 generation=2; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=5 generation=2
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8896 (stats reset)
FPS callback registered task=8896 generation=3; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=8896 generation=3
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=5 (stats reset)
FPS callback registered task=5 generation=4; waiting for first sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
live unavailable: idle; waiting for a fresh FPS sample
measurement source=window_manager metric=task_fps state=active
loop done presented=378 skipped=0 wakeups=2659
FPS callback unregistered task=5 generation=4
stack listener unregistered
exiting cleanly pos=(0,694.6875)
live fps task=5 fps=60 samples=115 avg=71 min=0 max=121
fps_changes=223
stopped 1 exit=0
measure.sh exit=0
$ adb get-serialno
OPPO_WIFI_3
exit=0
$ adb shell 'getprop ro.build.fingerprint'
OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.1b1f57ab/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.1b1f57ab/fps-overlay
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
ready ms n=1 min=1010 median=1010 p90=1010 p95=1010 max=1010
first observed live FPS ms n=1 min=1030 median=1030 p90=1030 p95=1030 max=1030
soak duration=603.12s CPU ticks=458 hz=100 one-core=0.759% balanced registrations=4
PSS KiB: start=16682 end=3523 min=3379 max=16682
Anon KiB: start=13224 end=1152 min=908 max=13264
File KiB: start=3436 end=2356 min=2356 max=3436
Swap KiB: start=0 end=12372 min=0 max=12384
Private dirty KiB: start=13944 end=1136 min=904 max=13944
FDs: start=18 end=19 min=18 max=19
Threads: start=4 end=4 min=4 max=4
PASS soak, full live with touch, verified callbacks and SIGTERM
$ adb shell 'sha256sum /data/local/tmp/m6k.1b1f57ab/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.1b1f57ab/fps-overlay
exit=0
$ adb shell 'test ! -e /data/local/tmp/m6k.1b1f57ab/measure.pid || test -s /data/local/tmp/m6k.1b1f57ab/measure.rc'
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.1b1f57ab/fps-overlay /data/local/tmp/m6k.1b1f57ab/measure.sh /data/local/tmp/m6k.1b1f57ab/measure.pid /data/local/tmp/m6k.1b1f57ab/measure.rc /data/local/tmp/m6k.1b1f57ab/measure.log /data/local/tmp/m6k.1b1f57ab/session.log /data/local/tmp/m6k.1b1f57ab/fps_overlay.sh /data/local/tmp/m6k.1b1f57ab/fps_overlay.log /data/local/tmp/m6k.1b1f57ab/state /data/local/tmp/m6k.1b1f57ab/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.1b1f57ab'
exit=0
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
PASS M6k oppo soak cleanup and display settings verified
exit=0
```

</details>

### M6k live draw-only and terminal

Same staged bytes, first with forced fingerprint mismatch and then explicit
terminal mode. Both must report a positive value on the observed task.

<details>
<summary>Transcript 14 · 630 lines</summary>

```text
$ python3 -B -u tests/m6k_device.py modes --profile infinix --serial emulator-5554 --scroll
ANDROID_SERIAL=emulator-5554 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.3b204961'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.3b204961/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 161.4 MB/s (1892376 bytes in 0.011s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.3b204961/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.3b204961/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.3b204961/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.3b204961/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.3b204961/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.3b204961/fps-overlay --compat'
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
exit=0
$ adb shell 'am start -W -a android.settings.MANAGE_APPLICATIONS_SETTINGS'
Starting: Intent { act=android.settings.MANAGE_APPLICATIONS_SETTINGS }
Status: ok
LaunchState: WARM
Activity: com.android.settings/.Settings$ManageApplicationsActivity
TotalTime: 369
WaitTime: 393
Complete
exit=0
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{fe0f048 u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m6k.3b204961/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 1.6 MB/s (3453 bytes in 0.002s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.3b204961/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.3b204961/fps_overlay.sh'
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/m6k.3b204961/fps_overlay.sh
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
368 settings
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.3b204961/fps_overlay.sh --hold-secs 24 --stats --decimal --verbose --x 40 --y 300'
started pid=27241 log=/data/local/tmp/m6k.3b204961/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.3b204961/fps_overlay.sh --status'
running pid=27241 log=/data/local/tmp/m6k.3b204961/fps_overlay.log
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
measurement source=window_manager metric=task_fps state=active
live fps task=368 fps=144.3 samples=1 avg=144.3 min=144.3 max=144.3
exit=0
$ adb shell 'cat /proc/27241/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#30423, id=30423, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=27241, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
368 settings
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.3b204961/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.3b204961/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.3b204961/fps_overlay.sh --log'
attestation backend=draw abi=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
probe backend=draw pid=27251 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=27241 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=pill buffer=500x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=368 (children=Some([368]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=368 (stats reset)
FPS callback registered task=368 generation=1; waiting for first sample
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=24s input=false
measurement source=window_manager metric=task_fps state=active
live fps task=368 fps=144.3 samples=1 avg=144.3 min=144.3 max=144.3
loop done presented=2 skipped=0 wakeups=8
FPS callback unregistered task=368 generation=1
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
PASS live task FPS without touch: draw
$ adb shell 'sh /data/local/tmp/m6k.3b204961/fps_overlay.sh --hold-secs 24 --stats --decimal --verbose --terminal'
started pid=27431 log=/data/local/tmp/m6k.3b204961/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.3b204961/fps_overlay.sh --status'
running pid=27431 log=/data/local/tmp/m6k.3b204961/fps_overlay.log
fps-overlay terminal pid=27431 binderPoolStarts=1
presentation mode=terminal downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=368 fps=144.3 samples=3 avg=144.3 min=144.3 max=144.3
exit=0
$ adb shell 'cat /proc/27431/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
exit=1
$ adb shell 'dumpsys input | grep fps_overlay'
exit=1
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
368 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.3b204961/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.3b204961/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.3b204961/fps_overlay.sh --log'
presentation mode=terminal downgrade=none
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=368 (children=Some([368]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=368 (stats reset)
FPS callback registered task=368 generation=1; waiting for first sample
fps-overlay terminal pid=27431 binderPoolStarts=1
measurement source=window_manager metric=task_fps state=active
live fps task=368 fps=144.3 samples=1 avg=144.3 min=144.3 max=144.3
live fps task=368 fps=144.3 samples=2 avg=144.3 min=144.3 max=144.3
live fps task=368 fps=144.3 samples=3 avg=144.3 min=144.3 max=144.3
live fps task=368 fps=144.3 samples=4 avg=144.3 min=144.3 max=144.3
live fps task=368 fps=144.3 samples=5 avg=144.3 min=144.3 max=144.3
live fps task=368 fps=144.3 samples=6 avg=144.3 min=144.3 max=144.3
live fps task=368 fps=144.3 samples=7 avg=144.3 min=144.3 max=144.3
live fps task=368 fps=144.3 samples=8 avg=144.3 min=144.3 max=144.3
FPS callback unregistered task=368 generation=1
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
PASS live task FPS without touch: terminal
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{91dd251 u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
exit=0
$ adb shell 'input keyevent KEYCODE_BACK'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.3b204961/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.3b204961/fps-overlay
exit=0
$ adb shell 'test ! -e /data/local/tmp/m6k.3b204961/measure.pid || test -s /data/local/tmp/m6k.3b204961/measure.rc'
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.3b204961/fps-overlay /data/local/tmp/m6k.3b204961/measure.sh /data/local/tmp/m6k.3b204961/measure.pid /data/local/tmp/m6k.3b204961/measure.rc /data/local/tmp/m6k.3b204961/measure.log /data/local/tmp/m6k.3b204961/session.log /data/local/tmp/m6k.3b204961/fps_overlay.sh /data/local/tmp/m6k.3b204961/fps_overlay.log /data/local/tmp/m6k.3b204961/state /data/local/tmp/m6k.3b204961/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.3b204961'
exit=0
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
600000
exit=0
PASS M6k infinix modes cleanup and display settings verified
exit=0
$ python3 -B -u tests/m6k_device.py modes --profile oppo --serial OPPO_WIFI_3 --scroll
ANDROID_SERIAL=OPPO_WIFI_3 kind=physical sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
$ adb shell 'mkdir -m 700 /data/local/tmp/m6k.8658099c'
exit=0
$ adb push target/m6/candidate/fps-overlay /data/local/tmp/m6k.8658099c/fps-overlay
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 108.1 MB/s (1892376 bytes in 0.017s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.8658099c/fps-overlay'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.8658099c/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.8658099c/fps-overlay
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.8658099c/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.8658099c/fps-overlay
exit=0
$ adb shell '/data/local/tmp/m6k.8658099c/fps-overlay --compat'
mode=passive sdk=36 fingerprint=OPPO/CPH2819/OP62A3L1:16/BP2A.250605.015/V.R4T2.1f37925_6009cc_5e0dd2:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libbinder.so=19f9b525e2efaba1d4aff0199349d39a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
exit=0
$ adb shell 'am start -W -a android.settings.MANAGE_APPLICATIONS_SETTINGS'
Starting: Intent { act=android.settings.MANAGE_APPLICATIONS_SETTINGS }
Status: ok
LaunchState: WARM
Activity: com.android.settings/.Settings$ManageApplicationsActivity
TotalTime: 645
WaitTime: 695
Complete
exit=0
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{cc3f1a5 u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
exit=0
$ adb push scripts/device_run.sh /data/local/tmp/m6k.8658099c/fps_overlay.sh
scripts/device_run.sh: 1 file pushed, 0 skipped. 0.8 MB/s (3453 bytes in 0.004s)
exit=0
$ adb shell 'chmod 755 /data/local/tmp/m6k.8658099c/fps_overlay.sh'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.8658099c/fps_overlay.sh'
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/m6k.8658099c/fps_overlay.sh
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8903 settings
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.8658099c/fps_overlay.sh --hold-secs 24 --stats --decimal --verbose --x 40 --y 300'
started pid=17611 log=/data/local/tmp/m6k.8658099c/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.8658099c/fps_overlay.sh --status'
running pid=17611 log=/data/local/tmp/m6k.8658099c/fps_overlay.log
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
measurement source=window_manager metric=task_fps state=active
live fps task=8903 fps=120.5 samples=2 avg=119.5 min=118.6 max=120.5
exit=0
$ adb shell 'cat /proc/17611/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
system/lib64/libgui.so
exit=0
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay#743, id=743, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=17611, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
      0: name=fps_overlay#743, id=743, displayId=0, inputConfig=NO_INPUT_CHANNEL, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=<empty>, ownerPid=17611, ownerUid=2000, dispatchingTimeout=5000ms, token=0x0, touchOcclusionMode=BLOCK_UNTRUSTED
exit=0
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8903 settings
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.8658099c/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 sh /data/local/tmp/m6k.8658099c/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.8658099c/fps_overlay.sh --log'
attestation backend=draw abi=arm64-v8a ids=pinned exports=69 libgui.so=cab2b4078e2f4e0db0f587aebbaf239a libutils.so=cd6fe1a2f106f83ac0868f825dfc8390 libnativewindow.so=6760cfc370e3c9b0a83267824c78daf9 libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=43fbeee54f5d910fe337ef16874d60b6 libc.so=03b0f49ee59d29e101fda306419c8be7
probe backend=draw pid=17612 parentPoolStarts=0
backend=draw abi=4
WARN draw-only: fingerprint mismatch: SKIPPING input attach
fps-overlay 0.1.0 shimVersion=4 pid=17611 uid=2000
binderPoolStarts=1
display=720x1570 orientation=0
density=2 source=wm-physical
font=/system/fonts/Roboto-Regular.ttf numPx=34 labelPx=16 h0=26 hH=12
mode=pill buffer=448x112 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8903 (children=Some([8903]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8903 (stats reset)
FPS callback registered task=8903 generation=1; waiting for first sample
presentation mode=draw-only downgrade=fingerprint mismatch: SKIPPING input attach
event loop hold=24s input=false
measurement source=window_manager metric=task_fps state=active
live fps task=8903 fps=118.6 samples=1 avg=118.6 min=118.6 max=118.6
live fps task=8903 fps=120.5 samples=2 avg=119.5 min=118.6 max=120.5
live fps task=8903 fps=118.6 samples=4 avg=119.5 min=118.6 max=120.5
live fps task=8903 fps=120.5 samples=5 avg=119.7 min=118.6 max=120.5
live fps task=8903 fps=118.6 samples=7 avg=119.7 min=118.6 max=120.5
loop done presented=8 skipped=0 wakeups=14
FPS callback unregistered task=8903 generation=1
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
PASS live task FPS without touch: draw
$ adb shell 'sh /data/local/tmp/m6k.8658099c/fps_overlay.sh --hold-secs 24 --stats --decimal --verbose --terminal'
started pid=17755 log=/data/local/tmp/m6k.8658099c/fps_overlay.log
exit=0
$ adb shell 'sh /data/local/tmp/m6k.8658099c/fps_overlay.sh --status'
running pid=17755 log=/data/local/tmp/m6k.8658099c/fps_overlay.log
fps-overlay terminal pid=17755 binderPoolStarts=1
presentation mode=terminal downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=8903 fps=120.5 samples=4 avg=118.3 min=111.5 max=120.5
exit=0
$ adb shell 'cat /proc/17755/maps | grep -E "lib(artd?|android_runtime|gui|binder_ndk)[.]so" | cut -d/ -f2- | sort -u'
system/lib64/libbinder_ndk.so
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
exit=1
$ adb shell 'dumpsys input | grep fps_overlay'
exit=1
$ adb shell 'dumpsys activity activities | awk '"'"'/topResumedActivity=/ && / u0 / && !seen++ {
        if (match($0, / t[0-9]+/)) print substr($0,RSTART+2,RLENGTH-2), ($0 ~ / u0 com.android.settings\// ? "settings" : "other")
    }'"'"''
8903 settings
exit=0
$ adb shell 'sh /data/local/tmp/m6k.8658099c/fps_overlay.sh --stop'
stopped
exit=0
$ adb shell 'sh /data/local/tmp/m6k.8658099c/fps_overlay.sh --status'
not running
exit=1
$ adb shell 'sh /data/local/tmp/m6k.8658099c/fps_overlay.sh --log'
presentation mode=terminal downgrade=none
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=8903 (children=Some([8903]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=8903 (stats reset)
FPS callback registered task=8903 generation=1; waiting for first sample
fps-overlay terminal pid=17755 binderPoolStarts=1
measurement source=window_manager metric=task_fps state=active
live fps task=8903 fps=111.5 samples=1 avg=111.5 min=111.5 max=111.5
live fps task=8903 fps=120.5 samples=2 avg=116.0 min=111.5 max=120.5
live fps task=8903 fps=120.5 samples=3 avg=117.5 min=111.5 max=120.5
live fps task=8903 fps=120.5 samples=4 avg=118.3 min=111.5 max=120.5
live fps task=8903 fps=120.5 samples=5 avg=118.7 min=111.5 max=120.5
live fps task=8903 fps=120.5 samples=6 avg=119.0 min=111.5 max=120.5
live fps task=8903 fps=120.5 samples=7 avg=119.2 min=111.5 max=120.5
live fps task=8903 fps=116.7 samples=8 avg=118.9 min=111.5 max=120.5
live fps task=8903 fps=120.5 samples=9 avg=119.1 min=111.5 max=120.5
FPS callback unregistered task=8903 generation=1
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
PASS live task FPS without touch: terminal
$ adb shell 'dumpsys window | grep mCurrentFocus='
  mCurrentFocus=Window{cc3f1a5 u0 com.android.settings/com.android.settings.Settings$ManageApplicationsActivity}
exit=0
$ adb shell 'input keyevent KEYCODE_BACK'
exit=0
$ adb shell 'sha256sum /data/local/tmp/m6k.8658099c/fps-overlay'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/m6k.8658099c/fps-overlay
exit=0
$ adb shell 'test ! -e /data/local/tmp/m6k.8658099c/measure.pid || test -s /data/local/tmp/m6k.8658099c/measure.rc'
exit=0
$ adb shell 'rm -f /data/local/tmp/m6k.8658099c/fps-overlay /data/local/tmp/m6k.8658099c/measure.sh /data/local/tmp/m6k.8658099c/measure.pid /data/local/tmp/m6k.8658099c/measure.rc /data/local/tmp/m6k.8658099c/measure.log /data/local/tmp/m6k.8658099c/session.log /data/local/tmp/m6k.8658099c/fps_overlay.sh /data/local/tmp/m6k.8658099c/fps_overlay.log /data/local/tmp/m6k.8658099c/state /data/local/tmp/m6k.8658099c/fps-callbacks'
exit=0
$ adb shell 'rmdir /data/local/tmp/m6k.8658099c'
exit=0
$ adb get-serialno
OPPO_WIFI_3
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
$ adb shell 'getprop ro.build.version.sdk_full'
36.0
exit=0
$ adb shell 'dumpsys window policy | grep "^ *inputRestricted="'
      inputRestricted=false
exit=0
$ adb shell 'cmd window user-rotation'
lock 0
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'dumpsys input | grep -E "fps_overlay|fps_probe_"'
exit=1
$ adb shell 'pgrep -f "^fps-probe-v4 "'
exit=1
$ adb shell 'pidof fps-overlay'
exit=1
$ adb shell 'set -o pipefail; dumpsys SurfaceFlinger --list | awk '"'"'NF {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'set -o pipefail; dumpsys input | awk '"'"'/^  RecentQueue:/ {seen=1} /fps_overlay|fps_probe_|fps_underly/ {found=1} END {print seen+0, found+0}'"'"''
1 0
exit=0
$ adb shell 'cmd window fixed-to-user-rotation'
default
exit=0
$ adb shell 'settings get system screen_off_timeout'
1800000
exit=0
PASS M6k oppo modes cleanup and display settings verified
exit=0
```

</details>

### M6k final device state

The per-action checks above verify dispatcher, layer and probe cleanup. Check
the original display settings and absence of workers and stages separately.

```text
$ adb -s emulator-5554 shell 'set -e
getprop ro.product.model
cmd window user-rotation
cmd window fixed-to-user-rotation
settings get system accelerometer_rotation
settings get system user_rotation
settings get system screen_off_timeout
wm density
if pidof fps-overlay fps-callbacks; then exit 1; fi
for dir in /data/local/tmp/m6k.* /data/local/tmp/fps-m6j.*; do
    if test -d "$dir"; then echo "remaining stage: $dir"; exit 1; fi
done
echo "no overlay, callback worker, or M6j/M6k stage"'
Infinix X6873
lock 0
default
0
0
600000
Physical density: 480
Override density: 356
no overlay, callback worker, or M6j/M6k stage
exit=0
$ adb -s OPPO_WIFI_3 shell 'set -e
getprop ro.product.model
cmd window user-rotation
cmd window fixed-to-user-rotation
settings get system accelerometer_rotation
settings get system user_rotation
settings get system screen_off_timeout
wm density
if pidof fps-overlay fps-callbacks; then exit 1; fi
for dir in /data/local/tmp/m6k.* /data/local/tmp/fps-m6j.*; do
    if test -d "$dir"; then echo "remaining stage: $dir"; exit 1; fi
done
echo "no overlay, callback worker, or M6j/M6k stage"'
CPH2819
lock 0
default
0
0
1800000
Physical density: 320
no overlay, callback worker, or M6j/M6k stage
exit=0
```

### M6k installed package repair

On 2026-12-27 the Infinix installation matched the raw Termux Cargo launcher
byte for byte. It could stream terminal FPS but failed passive inspection.
The new --push-m6k command checked the exact M6k hash, staged the package,
verified the copy and ran --compat before replacement. The previous instance
was already gone. Default startup produced one visible circle, a bounded
responsive touch target and active WindowManager FPS. The negative test used
a temporary host tree with the bare launcher in place of each package. Both
paths failed before replacing either installed file. The final idle state
means the current foreground has stopped producing fresh samples; presentation
remains full.

<details>
<summary>Transcript 15 · 146 lines</summary>

```text
$ sha256sum target/release/fps-overlay /data/local/tmp/fps-overlay
f259d29d89678cc2ba42294308985215b73b1e6c5bd1f61c6190aee0f93dc49c  target/release/fps-overlay
f259d29d89678cc2ba42294308985215b73b1e6c5bd1f61c6190aee0f93dc49c  /data/local/tmp/fps-overlay
exit=0
$ adb -s emulator-5554 shell /data/local/tmp/fps-overlay --compat
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
compat: package: invalid footer
exit=1
$ python3 -B - <<'PY'
from pathlib import Path
from tempfile import mkdtemp
import subprocess
p=Path(mkdtemp(prefix='before-install-',dir='target/m6/m6k'))
print('backup',p,flush=True)
for f in ('fps-overlay','fps_overlay.sh','fps_overlay.log'):
    subprocess.run(['adb','-s','emulator-5554','pull','/data/local/tmp/'+f,str(p/f)],check=True)
assert (p/'fps-overlay').read_bytes()==Path('target/release/fps-overlay').read_bytes()
print('confirmed installed file exactly matches the unpackaged Cargo output')
PY
backup /data/data/com.termux/files/home/fps-overlay/target/m6/m6k/before-install-amnfcm_h
/data/local/tmp/fps-overlay: 1 file pulled, 0 skipped. 33.6 MB/s (1095712 bytes in 0.031s)
/data/local/tmp/fps_overlay.sh: 1 file pulled, 0 skipped. 0.0 MB/s (1333 bytes in 0.059s)
/data/local/tmp/fps_overlay.log: 1 file pulled, 0 skipped. 3.2 MB/s (189366 bytes in 0.057s)
confirmed installed file exactly matches the unpackaged Cargo output
exit=0
$ sh -n scripts/run_adb.sh
exit=0
$ ANDROID_SERIAL=emulator-5554 scripts/run_adb.sh --push-m6k
target/m6/candidate/fps-overlay: 1 file pushed, 0 skipped. 194.4 MB/s (1892376 bytes in 0.009s)
scripts/device_run.sh: 1 file pushed, 0 skipped. 2.0 MB/s (3453 bytes in 0.002s)
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
package=2 abi=4 full=true draw=true binderPoolStarts=0 activeChecks=none qpr2=true
inventory=13 eligibleMask=7 offlineMask=8184
registry=1 provider=window_manager metric=task_fps cpu=arm64-v8a
candidate=full attestation=ok elf=arm64-v8a ids=pinned exports=188 libgui.so=fef25475422c7dc24210d3a914952695 libbinder.so=6a03516b948813fde4a2a39c4356ab48 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
candidate=draw attestation=ok elf=arm64-v8a ids=pinned exports=69 libgui.so=fef25475422c7dc24210d3a914952695 libutils.so=7aa2d71e030a290c8dd28236ba0a838f libnativewindow.so=505e0494f38e062230e45c626aa2314c libc++.so=ada37e5198285720b02f7d77fd27626c7782fe29 libdl.so=75ace89fd123d9cadc8130779cd80a52 libc.so=689f70e47e9c62113347255e5a7d26d3
Installed /data/local/tmp/fps-overlay sha256=9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324
exit=0
$ adb -s emulator-5554 shell sh /data/local/tmp/fps_overlay.sh
started pid=11742 log=/data/local/tmp/fps_overlay.log
exit=0
$ adb -s emulator-5554 shell 'sha256sum /data/local/tmp/fps-overlay /proc/11742/exe /data/local/tmp/fps_overlay.sh'
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/fps-overlay
9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /proc/11742/exe
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/fps_overlay.sh
exit=0
$ adb -s emulator-5554 shell head -23 /data/local/tmp/fps_overlay.log
backend=full abi=4
fps-overlay 0.1.0 shimVersion=4 pid=11742 uid=2000
binderPoolStarts=1
display=1224x2720 orientation=0
density=2.225 source=wm-override
font=/system/fonts/Roboto-Regular.ttf numPx=38 labelPx=18 h0=29 hH=13
mode=circle buffer=125x125 pos=(40,300)
measurement source=window_manager metric=task_fps state=waiting reason=focus
stack listener registered epoch=1
live seed task=332 (children=Some([332]) dumpsys_resumed=None dumpsys_root=None)
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=332 (stats reset)
FPS callback registered task=332 generation=1; waiting for first sample
input attached fd=25 attachRc=0 tier=Profile layout=Transsion16 pointerBase=Some(184) dispatcher=verified
presentation mode=full downgrade=none
event loop hold=0s input=true
measurement source=window_manager metric=task_fps state=active
live fps task=332 fps=30 samples=1 avg=30 min=30 max=30
measurement source=window_manager metric=task_fps state=unavailable reason=focus lost; waiting for next task
live unavailable: focus lost; waiting for next task
FPS callback unregistered task=332 generation=1
measurement source=window_manager metric=task_fps state=waiting reason=first sample
live focus task=2 (stats reset)
exit=0
$ ANDROID_SERIAL=emulator-5554 scripts/run_adb.sh --status
running pid=11742 log=/data/local/tmp/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=active
live fps task=2 fps=45 samples=10 avg=61 min=45 max=120
exit=0
$ adb -s emulator-5554 shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#32191 z=2000000}
exit=0
$ adb -s emulator-5554 shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=32191, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][165,425], ownerPid=11742, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007c7c00a910, touchOcclusionMode=BLOCK_UNTRUSTED
    839: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ ANDROID_SERIAL=emulator-5554 PYTHONPATH=tests python3 -B - <<'PY'
from m5g_device import capture
capture('circle',40,300,1,prefix='m6k-installed')
PY
$ adb shell 'dumpsys input | grep fps_overlay'
      0: name=fps_overlay, id=32191, displayId=0, inputConfig=NOT_FOCUSABLE, alpha=1, frame=[0,0][0,0], globalScale=1, applicationInfo.name=, applicationInfo.token=<null>, touchableRegion=[40,300][165,425], ownerPid=11742, ownerUid=2000, dispatchingTimeout=5000ms, token=0xb400007c7c00a910, touchOcclusionMode=BLOCK_UNTRUSTED
    839: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true
exit=0
$ adb shell 'dumpsys SurfaceFlinger --list | grep fps_overlay'
RequestedLayerState{fps_overlay#32191 z=2000000}
exit=0
circle cell=0 number_px=97 label_px=108
adb exec-out screencap -p exit=0 cache/m6k-installed-circle.png masked RGB sha256=7dd98b660718b40626b102a461caa003107e27920930ebc65d6bde6b48bfecf4
exit=0
$ ANDROID_SERIAL=emulator-5554 python3 -B - <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
with TemporaryDirectory(dir='target/m6') as tmp:
    root = Path(tmp)
    (root/'scripts').mkdir()
    (root/'scripts/run_adb.sh').write_bytes(Path('scripts/run_adb.sh').read_bytes())
    (root/'scripts/device_run.sh').write_bytes(Path('scripts/device_run.sh').read_bytes())
    bare = Path('target/release/fps-overlay').resolve()
    for path in ['target/m6/candidate/fps-overlay','target/m6/aarch64-linux-android/release/fps-overlay']:
        (root/path).parent.mkdir(parents=True)
        (root/path).symlink_to(bare)
    build = root/'scripts/build.sh'
    build.write_text('#!/system/bin/sh\nexit 0\n')
    build.chmod(0o700)
    for arg, reason in [('--push-m6k','M6k package hash mismatch'),('--push','invalid footer')]:
        result = subprocess.run(['sh','scripts/run_adb.sh',arg],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=15)
        print(arg, 'exit='+str(result.returncode),result.stdout,sep='\n')
        assert result.returncode!=0 and reason in result.stdout
    remote=subprocess.check_output(['adb','shell','sha256sum /data/local/tmp/fps-overlay /data/local/tmp/fps_overlay.sh'],text=True)
    print(remote,end='')
    assert remote.split()[::2] == ['9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324','2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1']
    subprocess.run(['adb','shell','for d in /data/local/tmp/fps-install.*; do if test -d "$d"; then exit 1; fi; done'],check=True)
    print('PASS rejected bare launches without overwriting either installed file or leaving staging directories')
PY
--push-m6k
exit=1
M6k package hash mismatch: target/m6/candidate/fps-overlay

--push
exit=1
target/m6/aarch64-linux-android/release/fps-overlay: 1 file pushed, 0 skipped. 96.8 MB/s (1095712 bytes in 0.011s)
scripts/device_run.sh: 1 file pushed, 0 skipped. 10.1 MB/s (3453 bytes in 0.000s)
mode=passive sdk=36 fingerprint=Infinix/X6873-OP/Infinix-X6873:16/BP2A.250605.031.A3/301500018:user/release-keys qualified=true page=4096 sdk_full=36.0
compat: package: invalid footer

9b48d4cde15ba4f750d77c1b54fd388d18160c8d8879daaac0c992f886934324  /data/local/tmp/fps-overlay
2da707160c607b743adfdb282ed63faa79398d9dca0e0b4a7572d257548025f1  /data/local/tmp/fps_overlay.sh
PASS rejected bare launches without overwriting either installed file or leaving staging directories
exit=0
$ ANDROID_SERIAL=emulator-5554 scripts/run_adb.sh --status
running pid=11742 log=/data/local/tmp/fps_overlay.log
backend=full abi=4
presentation mode=full downgrade=none
measurement source=window_manager metric=task_fps state=unavailable reason=idle; waiting for a fresh FPS sample
exit=0
```

</details>
