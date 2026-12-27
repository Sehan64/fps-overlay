# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""M6j on the two SDK 36.0 profiles. The caller owns the verified private stage.

Reserve fps_overlay.sh, fps_overlay.log and fps-callbacks alongside fps-overlay.
Use a stable active task for control; start outside Settings for switches.
"""
from hashlib import sha256
import os
import re
from statistics import mean
import time

from device_profile import Profile
from m5c_device import ROOT, check_log, evidence_dir, install, shell
from m5d_device import background, check_maps, cleanup, focus, is_home, wait_live
from m5e_device import stress as graphics_stress
from m5g_device import verify_live
import m5n_device as witness
from m5n_trace import parse


METRIC = 'measurement source=window_manager metric=task_fps state='
IDLE = 'idle; waiting for a fresh FPS sample'
LOST = 'focus lost; waiting for next task'
SAMPLE = re.compile(r'live fps task=(\d+) fps=(\d+\.\d) samples=(\d+) '
                    r'avg=(\d+\.\d) min=(\d+\.\d) max=(\d+\.\d)')
CALLBACK_HASH = '340f8e8d2b79f5118393894cdb16b8a9b0b0cce7180b0338501c9f9dd0a8330e'


def _require_target():
    if not __debug__ or not os.environ.get('ANDROID_SERIAL'):
        raise RuntimeError('M6k requires assertions and one explicit ANDROID_SERIAL')


def _controller(directory):
    _require_target()
    install(ROOT / 'scripts/device_run.sh', directory + '/fps_overlay.sh')
    return 'sh ' + directory + '/fps_overlay.sh'


def verify(log, profile, expected, mode='full'):
    """Pair each sample with an active stream and a separately observed task."""
    lines = log.splitlines()
    # M5g did not report temporary loss of focus or an idle app. Both are
    # allowed while switching, but never admit values until active again.
    transient = {'live unavailable: ' + reason for reason in (IDLE, LOST)}
    legacy = '\n'.join(line for line in lines if line not in transient)
    if mode == 'full':
        assert [s for s in lines if s.startswith('presentation ')] == ['presentation mode=full downgrade=none']
        assert sum(s.startswith('attestation backend=full abi=arm64-v8a ids=pinned ') for s in lines) == 1
        assert verify_live(legacy, profile) == expected
    else:
        from m6k_interaction import DRAW_REASON, selection
        assert check_log(legacy) == expected
        warnings = [line for line in lines if line.startswith('WARN ')]
        if mode == 'draw':
            selection(log, profile, draw=True)
            assert warnings == ['WARN draw-only: ' + DRAW_REASON]
            assert int(re.search(r'loop done presented=(\d+)', log)[1]) >= 2
        else:
            assert mode == 'terminal' and not warnings
            assert [s for s in lines if s.startswith('presentation ')] == ['presentation mode=terminal downgrade=none']
            assert not re.search(r'^(probe |attestation |backend=|input attached |event loop )', log, re.M)
            assert lines[-1] == 'terminal exiting cleanly'
    assert re.findall(r'^live focus task=(\d+) \(stats reset\)$', log, re.M) == expected
    state, task, generation, count = None, None, 0, 0
    last = None
    for line in lines:
        if line.startswith('measurement '):
            assert line.startswith(METRIC), line
            state = line[len(METRIC):]
            assert state in ('active', 'waiting reason=focus', 'waiting reason=first sample',
                             'unavailable reason=' + IDLE, 'unavailable reason=' + LOST), line
        elif line.startswith('FPS callback registered '):
            assert not task and state == 'waiting reason=first sample', line
            task, count = expected[generation], 0
            generation += 1
            assert line == (f'FPS callback registered task={task} generation={generation}; '
                            'waiting for first sample'), line
        elif line.startswith('FPS callback unregistered '):
            assert task and count and line == f'FPS callback unregistered task={task} generation={generation}', line
            task = None
        elif line.startswith('live fps '):
            sample = SAMPLE.fullmatch(line)
            assert sample and task == sample[1] and state == 'active', line
            assert int(sample[3]) > count and float(sample[2]) > 0, line
            low, high = float(sample[5]), float(sample[6])
            assert low <= float(sample[2]) <= high and low <= float(sample[4]) <= high, line
            if not count:
                assert sample[3] == '1' and sample[2] == sample[4] == sample[5] == sample[6], line
            else:
                assert low <= float(last[5]) and high >= float(last[6]), line
            count = int(sample[3])
            last = sample
    assert not task and generation == len(expected) and last
    return last


def switches(directory, profile: Profile):
    ctl = _controller(directory)
    original, settings = focus()
    assert not settings, 'start outside Settings'
    back = 'KEYCODE_HOME' if is_home(original) else 'KEYCODE_BACK'
    expected = [original]
    with background(ctl, '--stats --decimal --verbose', delay=1, seconds=180) as pid:
        wait_live(ctl, pid, original)
        check_maps(pid, 'full')
        for _ in range(5):
            assert focus() == (original, False)
            try:
                shell('am start -W -a android.settings.SETTINGS')
                time.sleep(1.3)
                task, inside = focus()
                assert inside and task != original
                expected.append(task)
                wait_live(ctl, pid, task)
            finally:
                if focus()[1]:
                    shell('input keyevent ' + back)
            time.sleep(1.5)
            assert focus() == (original, False)
            expected.append(original)
            wait_live(ctl, pid, original)
        assert 'responsive=true' in shell('dumpsys input | grep fps_overlay')
    log = shell(ctl + ' --log')
    cleanup()
    verify(log, profile, expected)
    assert focus() == (original, False)
    print('PASS ten task switches, original restored, eleven fresh sample sets and balanced callbacks', flush=True)


def modes(directory, profile: Profile):
    """Smoke-test real task FPS without an input channel in either mode."""
    from m6k_interaction import DRAW, dispatcher
    ctl = _controller(directory)
    task, settings = focus()
    for mode, env, flags in [('draw', DRAW, '--x 40 --y 300'), ('terminal', '', '--terminal')]:
        with background(env + ctl, '--stats --decimal --verbose ' + flags, seconds=24) as pid:
            wait_live(ctl, pid, task)
            check_maps(pid, mode)
            if mode == 'draw':
                dispatcher(pid, profile, True, 40, 300)
            else:
                for service in ('SurfaceFlinger --list', 'input'):
                    assert not shell('dumpsys ' + service + ' | grep fps_overlay', expect=1)
            time.sleep(2)
            assert focus() == (task, settings)
        log = shell(ctl + ' --log')
        verify(log, profile, [task], mode)
        cleanup()
        print('PASS live task FPS without touch:', mode, flush=True)


def stress(directory, profile: Profile, mode='full'):
    _require_target()
    assert mode in ('full', 'draw')
    # This runs the staged program directly, without replacing it with M5g.
    # Each drained=true follows destroy_checked, including the final release
    # callbacks and fence polls. It is not a per-fence latency measurement.
    graphics_stress(directory + '/fps-overlay', mode, 'm6k-' + profile.name)
    cleanup()


def compare(last, trace, task):
    """Only compare rates on a sustained workload, never on a lone callback."""
    observations, _ = parse(trace, [int(task), int(task)])
    reference = []
    for reg in observations:
        active = [(ms, fps) for ms, fps in reg.samples if ms < reg.removed and fps > 0]
        assert len(active) >= 3 and active[-1][0] - active[0][0] >= 1000, 'inconclusive: sparse control'
        reference.append(mean(fps for _, fps in active))
    # The candidate suppresses repeated display values. Its logged cumulative
    # mean includes duplicates, unlike the mean of the displayed changes.
    assert int(last[3]) >= 3 and float(last[4]) > 0, 'inconclusive: sparse candidate'
    rate = float(last[4])
    # Adjacent, not simultaneous, observations. Use these as consistency
    # bounds for a stable workload, not a physical frame accuracy claim.
    tolerance = max(2.0, .1 * mean(reference))
    before, after = reference
    print(f'task={task} WMS before={before:.2f} candidate={rate:.1f} after={after:.2f} '
          f'tolerance={tolerance:.2f} fps', flush=True)
    assert abs(before - after) <= 2 * tolerance, 'inconclusive: control rate changed'
    assert min(reference) - tolerance <= rate <= max(reference) + tolerance, 'inconclusive: rates diverged'


def control(directory, profile: Profile):
    """Bracket the candidate with two independent native service observations.

    AOSP 36.0 FpsReporter::dispatchLayerFps uses one listener per seen task.
    Simultaneous registrations can starve either client. Verify removal and
    callback destruction separately using the M5n trace protocol.
    """
    ctl = _controller(directory)
    program = directory + '/fps-callbacks'
    assert sha256(witness.PROBE.read_bytes()).hexdigest() == CALLBACK_HASH
    install(witness.PROBE, program)
    assert shell('sha256sum ' + program).split()[0] == CALLBACK_HASH
    out = evidence_dir('m6k-' + profile.name + '-callbacks-')
    print('Evidence:', out.relative_to(ROOT), flush=True)
    with witness.session(program, out / 'control.trace') as observer:
        task, settings = focus()
        print('M6k control start task=' + task, flush=True)
        witness.cycle(observer, task)
        with background(ctl, '--stats --decimal --verbose', delay=1, seconds=24) as pid:
            check_maps(pid, 'full')
            wait_live(ctl, pid, task)
            # Full mode prints only changed values. Give a stable high-refresh
            # display enough time to report a change with a cumulative count.
            time.sleep(10)
            assert focus() == (task, settings)
        log = shell(ctl + ' --log')
        (out / 'candidate.log').write_text(log + '\n')
        assert focus() == (task, settings)
        witness.cycle(observer, task)
        result = observer.finish()
    cleanup()
    assert result == 'clean', 'control callbacks: ' + result
    last = verify(log, profile, [task])
    compare(last, observer.trace(), task)
    print('PASS native WMS control, removal, re-registration, destruction and adjacent rate check', flush=True)
