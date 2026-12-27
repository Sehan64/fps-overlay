# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""M6k: exercise the caller's staged SDK 36.0 candidate without replacing it.

Requires an unlocked target, ANDROID_SERIAL set and a private stage containing
fps-overlay. Include fps_overlay.sh, fps_overlay.log and state in its cleanup.
The local PNGs contain only the masked overlay interior, never the screen.
"""
from contextlib import contextmanager
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import time

from device_profile import INFINIX, OPPO
from m5c_device import ROOT, adb, install, shell, staging
from m5d_device import background, capture, check_maps, cleanup, wait_static
import m5f_device as touch
from m5g_device import capture as capture_cells
from m5r_session import session
from m5t_rotation import guard_command, snapshot, verify_restored
from m6k_measure import M6J


DRAW = 'FPS_OVERLAY_FORCE_FINGERPRINT_MISMATCH=1 '
DRAW_REASON = 'fingerprint mismatch: SKIPPING input attach'


@contextmanager
def guarded_rotation():
    # Keep the M5t recovery shell on the device until we finish. Its EXIT
    # trap restores all four fields even if ADB disappears in landscape.
    with staging('m5t', ('guard.sh', 'watch')) as remote, TemporaryDirectory(dir=ROOT / 'target') as tmp:
        work = Path(tmp)
        watch = work / 'watch'
        watch.write_text('#!/system/bin/sh\necho armed\nread -r -t 120 reply && [ "$reply" = finish ]\n')
        install(ROOT / 'tests/m5t_guard.sh', remote + '/guard.sh')
        install(watch, remote + '/watch')
        saved = snapshot()
        guard = guard_command(remote, saved)
        try:
            with session(['adb', 'shell', '-T', guard], work, cleanup_seconds=8) as (receive, send):
                receive(b'armed\n')
                shell('cmd window fixed-to-user-rotation enabled')
                shell('cmd window user-rotation lock 0')
                time.sleep(1)
                yield
                send(b'finish\n')
        finally:
            verify_restored(guard, saved)


def selection(log, profile, draw=False):
    backend = 'draw' if draw else 'full'
    mode = 'draw-only downgrade=' + DRAW_REASON if draw else 'full downgrade=none'
    assert re.findall(r'^backend=(.*)$', log, re.M) == [backend + ' abi=4']
    assert re.findall(r'^presentation mode=(.*)$', log, re.M) == [mode]
    assert re.findall(r'^probe backend=(\S+) pid=\d+ parentPoolStarts=0$', log, re.M) == [backend]
    assert f'attestation backend={backend} abi=arm64-v8a ids=pinned ' in log
    assert 'binderPoolStarts=1' in log and 'FAIL ' not in log
    assert (' input=true' in log) != draw
    assert ('dispatcher=verified' in log) != draw
    if draw:
        assert 'input attached' not in log and ' input=false' in log
    else:
        assert profile.attachment + ' dispatcher=verified' in log


@contextmanager
def overlay(directory, profile, args, *, draw=False, landscape=False, synthetic=False):
    ctl = ('sh ' + directory + '/fps_overlay.sh')
    mode = 'synthetic' if synthetic else 'stress'
    flags = '--synthetic' if synthetic else '--stress-frames 1 --stats --text 59'
    with background((DRAW if draw else '') + ctl, f'{flags} --verbose {args}', seconds=40) as pid:
        log = wait_static(ctl, pid)
        selection(log, profile, draw)
        assert f'measurement source=none metric=none state={mode}' in log
        w, h = (profile.height, profile.width) if landscape else (profile.width, profile.height)
        assert f'display={w}x{h} orientation={int(landscape)}' in log
        check_maps(pid, 'draw' if draw else 'full')
        yield pid, log
    log = shell(ctl + ' --log')
    selection(log, profile, draw)
    assert 'exiting cleanly pos=' in log and 'WARN state save failed' not in log
    presented = int(re.search(r'^loop done presented=(\d+)', log, re.M)[1])
    assert (presented >= 2 if synthetic else presented == 1)
    cleanup()


def visuals(directory, profile, prefix):
    # Isolate visual correctness from the foreground task's sample yield.
    # The live provider is tested independently in the measurement runs.
    for label, options, x, y in [('circle', '', 40, 300),
                                 ('no-label', '--decimal --color --no-label --x 180 --y 480', 180, 480)]:
        with overlay(directory, profile, options, synthetic=True):
            time.sleep(.6)  # A synthetic tick populates the initial text and color.
            capture_cells(label, x, y, 1, color=bool(options), caption=label != 'no-label',
                          profile=profile, prefix=prefix)
    # Synthetic stats contain dashes, not the numbers expected by M5g's
    # per-cell counter. The OPPO's two dashes occupy just 28 bright pixels.
    with overlay(directory, profile, '--stats --decimal', synthetic=True) as (pid, _):
        dispatcher(pid, profile, False, 40, 300)
        time.sleep(.6)
        capture('stats', profile, prefix)
        from PIL import Image
        with Image.open(ROOT / 'cache' / (prefix + '-stats.png')) as crop:
            h = profile.cell
            for cell in range(4):
                def count(top, bottom, threshold):
                    band = crop.crop((cell*h+h//5, round(h*top), cell*h+4*h//5, round(h*bottom)))
                    return sum(n for n, rgb in band.getcolors(h*h) if min(rgb) > threshold)
                value = count(.35, .64, 200)
                caption = count(.73, .90, 85)
                print(f'stats cell={cell} value_px={value} label_px={caption}', flush=True)
                assert value >= (h//5 if cell else 60) and caption > 30
    print('PASS synthetic circle, pill, color, labels and position', flush=True)


def dispatcher(pid, profile, draw, x, y, landscape=False):
    # ColorOS sometimes includes two identical snapshots. Keep distinct rows
    # to catch a second (stale) target, channel or conflicting owner.
    rows = {row.strip() for row in shell('dumpsys input | grep fps_overlay').splitlines()}
    windows = [row for row in rows if ': name=fps_overlay' in row]
    channels = [row for row in rows if ': channelName=' in row]
    assert len(windows) == 1 and f'ownerPid={pid}, ownerUid=2000,' in windows[0], rows
    assert 'displayId=0,' in windows[0]
    if draw:
        assert not channels and 'inputConfig=NO_INPUT_CHANNEL' in windows[0]
        assert 'touchableRegion=<empty>' in windows[0]
        return
    assert len(channels) == 1 and "channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true" in channels[0]
    assert 'inputConfig=NOT_FOCUSABLE,' in windows[0]
    w, h = profile.pill, profile.cell
    if landscape:
        x, y, w, h = profile.width - y - h, x, h, w
    assert f'touchableRegion=[{x},{y}][{x+w},{y+h}]' in windows[0]


def rotation(directory, profile, prefix):
    state = directory + '/state'
    shell('rm -f ' + state)
    args = '--state ' + state
    end_y = profile.width - profile.cell
    land_x = profile.height - profile.pill - 220
    with guarded_rotation():
        with overlay(directory, profile, args) as (pid, _):
            dispatcher(pid, profile, False, 40, 300)
            reference = capture('portrait', profile, prefix)
            shell('input swipe 200 360 400 560 300')
            touch.state(directory, 240, 500)
            saved = shell('cat ' + state)
        with overlay(directory, profile, args) as (_, log):
            assert 'state loaded (' + saved.replace(' ', ',') + ')' in log
            assert f'buffer={profile.pill}x{profile.cell} pos=({saved.replace(" ", ",")})' in log

        for draw in (False, True):
            y = profile.height - 2 * profile.cell
            mode = 'draw' if draw else 'full'
            with overlay(directory, profile, args + f' --x 40 --y {y}', draw=draw) as (pid, _):
                dispatcher(pid, profile, draw, 40, y)
                assert capture(mode + '-portrait', profile, prefix, y=y) == reference
                shell('cmd window user-rotation lock 1')
                expected = f'display changed={profile.height}x{profile.width} orientation=1 pos=(40,{end_y})'
                deadline = time.monotonic() + 8
                while expected not in shell('cat ' + directory + '/fps_overlay.log'):
                    if time.monotonic() >= deadline:
                        raise AssertionError('missing ' + expected)
                    time.sleep(.4)
                time.sleep(.5)
                dispatcher(pid, profile, draw, 40, end_y, True)
                assert capture(mode + '-landscape', profile, prefix, True) == reference
            assert shell('cat ' + state) == f'40 {end_y}'
            if not draw:
                with overlay(directory, profile, args + f' --x {land_x} --y 300', landscape=True) as (pid, _):
                    dispatcher(pid, profile, False, land_x, 300, True)
                    shell(f'input swipe {land_x+160} 360 {land_x+260} 460 300')
                    touch.state(directory, land_x + 100, 400)
            shell('cmd window user-rotation lock 0')
            time.sleep(1)
    print('PASS saved position, full and draw-only rotation, clamp, masked pixels and landscape drag', flush=True)


def routing(directory, profile):
    # Use M5f's separate native receiver only as the witness to outside taps.
    # The application under test is always the unmodified, verified M6j file.
    files = ('fps-overlay', 'fps_overlay.sh', 'fps_overlay.log', 'state', 'lll')
    with staging('m5f', files) as under:
        install(ROOT / 'scripts/device_run.sh', under + '/fps_overlay.sh')
        with TemporaryDirectory(dir=ROOT / 'target') as tmp:
            binary, lock = touch.receiver(Path(tmp), under)
            assert lock == under + '/lll'
            install(binary, under + '/fps-overlay')
        touch.routing(directory, under, profile)
        # A draw-only downgrade must also allow input through its visible pixels.
        lower = min(300, profile.width - profile.pill - 180)
        with touch.running(under, lower, profile, seconds=40) as (_, log):
            assert 'dispatcher=verified' in log
            ctl = DRAW + 'sh ' + directory + '/fps_overlay.sh'
            with background(ctl, '--stats --stress-frames 1 --verbose --x 40 --y 300', seconds=30) as pid:
                selection(shell(ctl + ' --log'), profile, draw=True)
                dispatcher(pid, profile, True, 40, 300)
                touch.target('fps_underly', lower, profile)
                shell('input swipe 400 360 480 360 250')
                touch.state(under, lower + 80, 300)
        cleanup()
        for source in ('dumpsys SurfaceFlinger --list', 'dumpsys input'):
            assert not shell(source + ' | grep fps_underly', expect=1)
    print('PASS draw-only pass-through and receiver cleanup', flush=True)


def interaction(directory, profile, action):
    if not __debug__ or profile not in (INFINIX, OPPO) or action not in ('visuals', 'rotation', 'routing', 'all'):
        raise ValueError('expected M6k interaction action on a recognized SDK 36.0 profile with assertions enabled')
    assert re.fullmatch(r'/data/local/tmp/(?:fps-)?m6k\.[a-zA-Z0-9]{8}', directory)
    assert os.environ.get('ANDROID_SERIAL') and adb('get-serialno') == os.environ['ANDROID_SERIAL']
    assert profile.preflight() == 4096
    exe = directory + '/fps-overlay'
    assert shell('sha256sum ' + exe).split() == [M6J, exe]
    passive = shell(exe + ' --compat')
    assert 'package=2 abi=4' in passive and 'inventory=13 eligibleMask=7 offlineMask=8184' in passive
    assert 'candidate=full attestation=ok' in passive and 'candidate=draw attestation=ok' in passive
    cleanup()
    install(ROOT / 'scripts/device_run.sh', directory + '/fps_overlay.sh')
    prefix = 'm6k-' + profile.name
    if action in ('all', 'visuals'):
        visuals(directory, profile, prefix)
    if action in ('all', 'rotation'):
        rotation(directory, profile, prefix)
    if action in ('all', 'routing'):
        routing(directory, profile)
    cleanup()
    assert shell('sha256sum ' + exe).split() == [M6J, exe]
