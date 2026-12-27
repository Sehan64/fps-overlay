# How the overlay measures FPS

**Task FPS** tells you how often Android presented a frame from the
foreground task. A game can run at 60 FPS on a 120 Hz screen while the
counter updates just twice a second.

The [launcher](../../src/registry.rs) chooses a measurement source separately
from [graphics](graphics.md) and [touch](input.md). A terminal fallback can
keep reporting live FPS using the same subscription.

On [recognized Android 13–17 versions](compatibility.md#runtime-selection),
the launcher asks WindowManager for task FPS. [Android 12 and 12L](#android-12-and-12l)
have a separate listener used only in tests. [Android 11](#android-11-layer-estimate)
can estimate FPS for a single layer when you pass `--layer-fps`.

The [two-phone comparison](../m6k-runtime.md#what-was-measured) covers one
release on two Android 16 builds. While scrolling Settings on the OPPO, the
overlay averaged 60.0 FPS. Separate WindowManager measurements before and
after gave 59.82 and 60.25. This checks agreement with Android's own metric;
the test didn't independently measure display timing.

## What task FPS measures

WindowManager [registers a listener][bridge] with SurfaceFlinger, Android's
compositor. That work happens in the system service. The overlay talks to it
through Binder, Android's interprocess messaging system, without starting a
Java runtime.

[SurfaceFlinger][reporter] finds the task by its `METADATA_TASK_ID` tag and
collects the IDs of the layers beneath it. [FrameTimeline][timeline] counts a
display frame once if at least one matching surface was presented and the
frame has a positive presentation timestamp. Two matching surfaces in the
same display frame still count once.

For `N` matching display frames, Android divides `N − 1` by the elapsed
seconds between the first and last presentation. For example, 61 frames
spanning one second give 60 FPS. Fewer than two frames or a nonpositive
interval give zero. The [500 ms minimum between reports][cadence] controls
how often a callback can arrive. It neither fixes the time span of the frame
history nor guarantees an update while the screen is idle.

The [statistics](../../src/fps.rs) use the positive, finite FPS samples
accepted for the current registration. AVG is their arithmetic mean. In
particular, the initial zero seen in the [Infinix probe][probe] contributes
nothing to MIN or AVG.

| Overlay display | Meaning |
| --- | --- |
| `--`, empty stats | The overlay is waiting for initial focus or the first usable report. |
| `--`, previous stats | Three seconds have passed without a fresh report. The task stays registered. |
| `N/A`, empty stats | Focus or the measurement source is unavailable. Check the `measurement` log for the reason. |

## Finding the foreground task

[Live tracking](../../src/live.rs) subscribes to `activity_task` before it
queries the current task. That order covers app switches during startup.
A focus callback supplies the task ID and a 32-bit gain or loss flag. Losing
focus on the measured task clears the reading. A move-to-front notification
prompts a new query; the client skips the version-dependent `RunningTaskInfo`
payload after checking the object marker.

A root task groups one or more child tasks. On the Infinix home screen,
for example, the root ID was 1 but the launcher task ID was 2. The client
chooses the task to measure in three steps:

1. Read the [`RootTaskInfo` prefix][rootinfo] from `getFocusedRootTaskInfo`.
   The [reader](../../src/binder.rs) checks object and bounds markers, the
   rectangle if present, up to 64 unique positive child IDs and a matching
   name count. It stops before the names. One child gives an immediate answer.
2. For several children, the resumed task from `dumpsys activity activities`
   must be one of them. Array order doesn't indicate focus. If Binder supplies
   no usable IDs, a reliable resumed task from the dump can stand alone.
3. The [dump parser](../../src/dumpsys.rs) requires a single primary display.
   With several resumed tasks it needs a unique focused activity among them.
   Conflicts, a root ID alone or a superseded snapshot yield no new target.
   The Binder prefix and callback lack display identity, so multiple displays
   remain unsupported.

Without a stack listener the client checks focus every 500 ms. A background
worker handles at most one activity dump at a time, with an 8 MiB limit and
a 1.2 s deadline. Android 11 and 12 use `mResumedActivity:`; the pinned 12L
and later sources use `topResumedActivity=`. Android 11 also uses
`getFocusedStackInfo` with a different reply layout. Its layer estimate
relies entirely on activity snapshots for task selection.

## Binder calls

The same transaction number can mean the opposite thing on two phones.
On the [Infinix](../m5a-infinix.json), **138 registers** an FPS callback
and 139 removes it. On the [OPPO](../m5a-oppo.json), **138 removes** the
callback and 137 registers it. Both run Android 16. Numbers can also shift
between releases: Android 15 [inserted a snapshot callback][snapshot]
before the focus callback.

The [resolver](../../resolver/fps_resolve.c) reads the phone's
`/system/framework/framework.jar` once per process. It matches signatures
against `Stub.TRANSACTION_*` fields and rejects collisions within an interface.
An incomplete archive scan invalidates all results. Otherwise the focus
query, stack listener and FPS subscription can work independently. Each
subscription needs both register and unregister plus its main callback;
move-to-front is optional.

The [Binder client](../../src/binder.rs) shares one thread pool between
`activity_task` and `window`. It associates each remote Binder with the
service descriptor before preparing calls and checks the synchronous reply
status. It looks up `AParcel_getDataSize` at runtime because the [API 30
export map][map30] lacks it. Without a way to check payload length, the
client disables these Binder readers. Android 14 added the optional
`ABinderProcess_isThreadPoolStarted` query. Its absence doesn't prevent
starting the pool.

`registerTaskFpsCallback` takes the task ID and a fresh Binder;
`unregisterTaskFpsCallback` takes that same Binder alone. Explicit removal is
required even if the app's task disappears. A successful registration
confirms that WindowManager found a task. The task may already be hidden.
The one-way `onFpsReported` sends just one float. The receiving
thread timestamps the event and attaches the source, metric, task ID and
registration number stored with the callback.

That number matters when switching Home → Settings → Home. A delayed report
from the first visit has the right task ID but the wrong registration number.
The [stream](../../src/provider.rs) discards it, along with stale or
out-of-order readings. It retains the Binder for cleanup even after a malformed
registration reply, retries transient removal failures before registering again,
and handles service death separately from focus loss. The [replay tests](../../src/live/tests.rs)
exercise these races.

## Shell permissions

Run the device checks as `adb shell` (UID 2000) with SELinux enforcing.
The [Shell manifest][shell] lists requested permissions. Actual service calls
and positive samples establish what works on that firmware.

| Operation | Permission checked for shell in the pinned sources |
| --- | --- |
| [Query focus or listen for task changes][taskperm] | `MANAGE_ACTIVITY_STACKS` on Android 11. From 12, `MANAGE_ACTIVITY_TASKS` or the older permission. |
| [Register or remove a WindowManager FPS callback][wms] | `ACCESS_FPS_COUNTER` on Android 13 and later. An unknown task at registration triggers an illegal argument error. |
| [Call the direct SurfaceFlinger listener][sfperm] | `READ_FRAME_BUFFER`. This is a different service call from the WindowManager path. |

If stack registration is denied, polling can still work. If FPS access is
denied, the overlay can still track focus but displays `N/A`. Terminal mode
reports the reason and exits 1 when its provider is permanently unavailable.

## Android 13 callback removal

The [Android 13 controller][controller13] looks up registrations by Java
interface object. The [AIDL generator][aidlread] can [create a fresh proxy][proxy]
for each remote call, even when both calls carry the same Binder. A lookup
miss returns silently. [Android 14][controller14] switched to Binder identity.

This is a risk identified in source, not an observed failure on Android 13.
Balanced register and unregister logs alone can't settle it. The [callback
diagnostic](../qualification.md#check-callback-removal) records late deliveries
and callback destruction across repeated visits to a task. Run the diagnostic
and overlay separately: SurfaceFlinger can pick just one listener for a task,
so one quiet subscription doesn't prove removal. Android 13 still needs that
check on a matching device.

## Android 12 and 12L

The pinned WindowManager interfaces lack task FPS. The [native adapter](../../shim/fps_listener.cpp)
instead calls `SurfaceComposerClient` with a Binder whose identity survives
the conversion to a platform listener. The underlying call uses the legacy
composer service through [Android 13][legacy] and the [AIDL service][modern]
from 14. A prior service lookup can't rule out a later [blocking wait][wait].

The [local fixtures](../../tests/m6d_listener.py) and [supervised worker](../../tests/m6j_listener.py)
exercise delivery, death, timeouts and removal without contacting a live
compositor. Both API 31 and 32 still need real device checks of private
symbols, permissions, delivery, removal and restart. The launcher rejects
these listeners before service lookup.

## Android 11 layer estimate

Android 11 lacks both task FPS interfaces. With [`--layer-fps`](../qualification.md#measure-one-layer-on-android-11)
the client estimates how often **one visible app layer** receives new frames.
It never switches to that metric automatically.

The [worker](../../src/layer.rs) reads the SurfaceFlinger layer tree before
and after requesting `--latency` for the exact layer name. The [selector](../../src/layer/identity.rs)
requires the same focused app, task, ancestry and single visible buffer on
the primary display. Duplicate names, overlays or several plausible surfaces
invalidate the reading. The two trees (4 MiB each) and timing text (16 KiB)
share a 500 ms deadline.

The first line is the refresh period. Each of the 127 history rows then gives
desired presentation, actual presentation and frame-ready times. Android can
substitute a refresh timestamp for an actual presentation. A [pending value
that later becomes a timestamp][tracker] identifies a signaled fence. The
[estimator](../../src/layer/timing.rs) aligns overlapping histories and
requires two such transitions within a second. It divides the number of frame
intervals between them by the elapsed time. Every intermediate timestamp
must be complete and strictly later than the preceding one. If either
endpoint is missing, the estimator reports no new value. After three seconds
without a fresh reading, the overlay clears layer statistics too.

The snapshots can miss a switch away and back between polls. The [offline
checks](../../tests/m6e_sources.py) can't establish how often usable intervals
occur or how closely they track independent presentation timing on Android 11.

[All guides](README.md) · [Formatting a sample](rendering.md#text-and-color) · [Source revisions](compatibility.md#source-revisions)

[probe]: ../evidence/prototypes.md#m1a-step-2-2026-12-20-live-binder-probe-raw-output
[aidlread]: https://android.googlesource.com/platform/system/tools/aidl/+/46b3909a7703c8e4fffcf11ac478f0bce87c79e6/aidl_to_java.cpp#732
[proxy]: https://android.googlesource.com/platform/system/tools/aidl/+/46b3909a7703c8e4fffcf11ac478f0bce87c79e6/generate_java_binder.cpp#322
[bridge]: https://android.googlesource.com/platform/frameworks/base/+/99b01a65cc4c104933788b3143285ab6bae65827/services/core/jni/com_android_server_wm_TaskFpsCallbackController.cpp#75
[reporter]: https://android.googlesource.com/platform/frameworks/native/+/2827a4a16b0340ecd07c2d5a6c89991799b362bb/services/surfaceflinger/FpsReporter.cpp#34
[timeline]: https://android.googlesource.com/platform/frameworks/native/+/2827a4a16b0340ecd07c2d5a6c89991799b362bb/services/surfaceflinger/FrameTimeline/FrameTimeline.cpp#1408
[cadence]: https://android.googlesource.com/platform/frameworks/native/+/2827a4a16b0340ecd07c2d5a6c89991799b362bb/services/surfaceflinger/FpsReporter.h#62
[rootinfo]: https://android.googlesource.com/platform/frameworks/base/+/99b01a65cc4c104933788b3143285ab6bae65827/core/java/android/app/ActivityTaskManager.java#544
[snapshot]: https://android.googlesource.com/platform/frameworks/base/+/cc8bb19595c661f5cf42f330457000e643c67d1b/core/java/android/app/ITaskStackListener.aidl#150
[map30]: https://android.googlesource.com/platform/frameworks/native/+/b8293fd0e0fdf278b0adc7315bf04fafd48b9ca7/libs/binder/ndk/libbinder_ndk.map.txt#92
[shell]: https://android.googlesource.com/platform/frameworks/base/+/99b01a65cc4c104933788b3143285ab6bae65827/packages/Shell/AndroidManifest.xml#651
[taskperm]: https://android.googlesource.com/platform/frameworks/base/+/99b01a65cc4c104933788b3143285ab6bae65827/services/core/java/com/android/server/wm/ActivityTaskManagerService.java#3400
[wms]: https://android.googlesource.com/platform/frameworks/base/+/99b01a65cc4c104933788b3143285ab6bae65827/services/core/java/com/android/server/wm/WindowManagerService.java#10023
[sfperm]: https://android.googlesource.com/platform/frameworks/native/+/3e846409f064570d19769748a3050882c29fa999/services/surfaceflinger/SurfaceFlinger.cpp#5317
[controller13]: https://android.googlesource.com/platform/frameworks/base/+/d27f9960456403533af0a0d5d9f14cf71c9c8cf6/services/core/java/com/android/server/wm/TaskFpsCallbackController.java#29
[controller14]: https://android.googlesource.com/platform/frameworks/base/+/6e47c7075b91983ae501114425ea25e6df7690c8/services/core/java/com/android/server/wm/TaskFpsCallbackController.java#29
[legacy]: https://android.googlesource.com/platform/frameworks/native/+/2fe7eddf185ecb63223eeadc58804f9bf6cbd426/libs/gui/SurfaceComposerClient.cpp#2357
[modern]: https://android.googlesource.com/platform/frameworks/native/+/dac2b8cba53eee8eaafeef667130d82d9e9471fc/libs/gui/SurfaceComposerClient.cpp#2936
[wait]: https://android.googlesource.com/platform/frameworks/native/+/3e846409f064570d19769748a3050882c29fa999/libs/gui/SurfaceComposerClient.cpp#70
[tracker]: https://android.googlesource.com/platform/frameworks/native/+/b8293fd0e0fdf278b0adc7315bf04fafd48b9ca7/services/surfaceflinger/FrameTracker.cpp#151
