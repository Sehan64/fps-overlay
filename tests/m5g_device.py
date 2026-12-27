#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""M5g release checks, adb shell on an awake portrait Infinix X6873."""
from contextlib import contextmanager
from hashlib import sha256
import math
from pathlib import Path
import re
import statistics
import subprocess
import sys
import time

from m5c_device import staging
from m5d_device import (OUTPUT, ROOT, check_log, check_maps, cleanup, focus, install,
                        is_home, shell, wait_live)
from device_profile import INFINIX


@contextmanager
def stage():
    page = INFINIX.preflight()
    assert page == 4096
    cleanup()
    files = ('fps-overlay', 'measure.sh', 'session.log', 'fps_overlay.sh', 'fps_overlay.log', 'state')
    with staging('m5g', files, after=cleanup) as d:
        install(OUTPUT, d + '/fps-overlay')
        passive = shell(d + '/fps-overlay --compat')
        assert 'qualified=true' in passive and 'binderPoolStarts=0' in passive
        yield d


def verify_live(log, profile=INFINIX):
    tasks = check_log(log)
    assert not re.search(r'^(WARN|FAIL) ', log, re.M)
    for marker in ('parentPoolStarts=0', 'probe backend=full', 'backend=full abi=4',
                   'dispatcher=verified', ' input=true', 'binderPoolStarts=1'):
        assert log.count(marker) == 1, marker
    assert profile.attachment + ' dispatcher=verified' in log
    assert f'display={profile.width}x{profile.height} orientation=0' in log
    assert int(re.search(r'loop done presented=(\d+)', log)[1]) >= 2
    return tasks


def distribution(label, times):
    values = sorted(times)
    def percentile(q):
        return values[math.ceil(q * len(values)) - 1]
    print(f'{label} ms n={len(values)} min={values[0]} median={statistics.median(values):g} '
          f'p90={percentile(.9)} p95={percentile(.95)} max={values[-1]}')


def verify_sample(block):
    # ColorOS repeats Input Dispatcher State in the same dump. Count a
    # repeated connection once, but reject distinct IDs or conflicting state.
    lines = block.splitlines()
    channels = {s.strip() for s in lines if "channelName=" in s}
    assert len(channels) == 1 and re.fullmatch(
        r"\d+: channelName='fps_overlay', status=NORMAL, monitor=false, responsive=true",
        next(iter(channels))), channels
    assert sum(s.strip() == 'mWakefulness=Awake' for s in lines) == 1
    for lib in ('libbinder_ndk.so', 'libgui.so'):
        assert sum(s.endswith('/' + lib) for s in lines) == 1, lib


def analyze(log, mode, ticks, verify=verify_live):
    runs = 20 if mode == 'cold' else 1
    cold, sample = [], []
    blocks = re.split(r'^launch ', log, flags=re.M)[1:]
    assert len(blocks) == runs
    for i, block in enumerate(blocks, 1):
        m = re.match(r'(\d+) pid=(\d+) start=([\d.]+) ready=([\d.]+) first=([\d.]+)', block)
        assert int(m[1]) == i and f'pid={m[2]} uid=2000' in block
        assert f'stopped {i} exit=0' in block
        tasks = verify(block)
        start, ready, first = map(float, m.groups()[2:])
        assert start <= ready <= first
        cold.append(round(1000 * (ready - start)))
        sample.append(round(1000 * (first - start)))
    distribution('ready', cold)
    distribution('first observed live FPS', sample)
    if mode == 'soak':
        samples = re.split(r'^sample (?=\d)', log, flags=re.M)[1:]
        rows = [sample.splitlines()[0].split() for sample in samples]
        assert len(rows) == 11 and all(len(r) == 10 for r in rows)
        for sample_block in samples:
            verify_sample(sample_block)
        assert not re.search(r'lib(artd?|android_runtime)[.]so', log)
        uptime = [float(r[0]) for r in rows]
        pss, anon, file, swap, dirty, fds, threads, user, system = zip(*[list(map(int,r[1:])) for r in rows])
        elapsed = uptime[-1] - uptime[0]
        assert elapsed >= 600 and all(60 <= round(b-a,2) < 70 for a,b in zip(uptime,uptime[1:]))
        delta = user[-1] + system[-1] - user[0] - system[0]
        print(f'soak duration={elapsed:.2f}s CPU ticks={delta} hz={ticks} one-core={100*delta/ticks/elapsed:.3f}% '
              f'balanced registrations={len(tasks)}')
        for name, series in [('PSS KiB', pss), ('Anon KiB', anon), ('File KiB', file), ('Swap KiB', swap),
                             ('Private dirty KiB', dirty), ('FDs', fds), ('Threads', threads)]:
            print(f'{name}: start={series[0]} end={series[-1]} min={min(series)} max={max(series)}')
        assert max(fds[1:]) - min(fds[1:]) <= 3 and max(threads[1:]) - min(threads[1:]) <= 1
        assert pss[-1] <= pss[1] + 2048 and anon[-1] <= anon[1] + 1024
    print(f'PASS {mode}, full live with touch, verified callbacks and SIGTERM', flush=True)


def measure(d, mode, verify=verify_live):
    ticks = int(shell('getconf CLK_TCK'))
    timeout = shell('settings get system screen_off_timeout')
    install(ROOT / 'tests/m5g_measure.sh', d + '/measure.sh')
    command = ['adb', 'shell', 'sh', d + '/measure.sh', mode]
    print('$', *command, flush=True)
    lines = []
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) as proc:
        for line in proc.stdout:
            print(line, end='', flush=True)
            lines.append(line)
        rc = proc.wait()
        print('exit=' + str(rc), flush=True)
        assert rc == 0
    assert shell('settings get system screen_off_timeout') == timeout
    analyze(''.join(lines), mode, ticks, verify)


def capture(label, x, y, cells, *, color=False, caption=True, profile=INFINIX, prefix='m5g'):
    """Verify only opaque overlay pixels, and discard the rest of the screen."""
    width, height = cells * profile.cell, profile.cell
    region = f'[{x},{y}][{x+width},{y+height}]'
    info = shell('dumpsys input | grep fps_overlay')
    assert 'touchableRegion=' + region in info and 'responsive=true' in info
    assert len(shell('dumpsys SurfaceFlinger --list | grep fps_overlay').splitlines()) == 1
    crop = profile.crop(x, y, cells)
    palette = {(76,175,80), (255,193,7), (244,67,54)}

    def band(n, half, top, bottom):
        cx = n * height + height // 2
        dx = round(height * half)
        return crop.crop((cx-dx, round(height*top), cx+dx, round(height*bottom))).getcolors(65536)

    for n in range(cells):
        numbers = band(n, .44, .35, .64)
        labels = band(n, .24, .73, .90)
        digits = sum(count for count,rgb in numbers if (rgb in palette if color and n==0 else min(rgb)>200))
        letters = sum(count for count,rgb in labels if min(rgb) > 85)
        print(f'{label} cell={n} number_px={digits} label_px={letters}', flush=True)
        assert digits > 30 and (letters > 30 if caption else letters == 0)
    assert sum(cnt for cnt,rgb in crop.getcolors(width*height) if rgb == (45,45,45)) > .57*width*height
    out = ROOT / 'cache' / (prefix + '-' + label + '.png')
    out.parent.mkdir(exist_ok=True)
    crop.save(out)
    print('adb exec-out screencap -p exit=0', out.relative_to(ROOT), 'masked RGB sha256=' +
          sha256(crop.tobytes()).hexdigest(), flush=True)


def visuals(d, profile=INFINIX, prefix='m5g'):
    from m5d_device import background
    install(ROOT / 'scripts/device_run.sh', d + '/fps_overlay.sh')
    ctl = 'sh ' + d + '/fps_overlay.sh'
    # Force death during a live registration, then require the next launch
    # below to reacquire the lock, reconnect and render normally.
    reply = shell(ctl + ' --stats --verbose --hold-secs 20')
    pid = int(re.search(r'started pid=(\d+)', reply)[1])
    try:
        time.sleep(2)
        wait_live(ctl, pid)
        live = shell(ctl + ' --log')
        assert 'dispatcher=verified' in live and 'live fps task=' in live
        assert shell(f'readlink /proc/{pid}/exe') == d + '/fps-overlay'
        shell(f'kill -KILL {pid}')
        time.sleep(0.5)
        cleanup()
    finally:
        shell(ctl + ' --stop')
    print('PASS live SIGKILL and dispatcher cleanup')
    for name, args, x, y, cells in [('circle', '', 40, 300, 1),
                                    ('no-label', '--decimal --no-label --color --x 180 --y 480', 180, 480, 1),
                                    ('stats', '--decimal --stats --color', 40, 300, 4)]:
        with background(ctl, '--verbose ' + args, delay=2.2) as pid:
            wait_live(ctl, pid)
            check_maps(pid, 'full')
            capture(name, x, y, cells, color=bool(args), caption=name != 'no-label',
                    profile=profile, prefix=prefix)
        log = shell(ctl + ' --log')
        verify_live(log, profile)
        if args:
            assert re.search(r'live fps task=\d+ fps=\d+\.\d ', log)
        cleanup()
    bad = shell(d + '/fps-overlay --state ' + d + '/missing/pos --verbose --hold-secs 8')
    check_log(bad)
    assert 'WARN state save failed:' in bad
    cleanup()
    print('PASS live circle, stats, labels, decimal, color, position, state error and teardown')


def switches(d, profile=INFINIX):
    from m5d_device import background
    install(ROOT / 'scripts/device_run.sh', d + '/fps_overlay.sh')
    ctl = 'sh ' + d + '/fps_overlay.sh'
    original, settings = focus()
    assert not settings, 'start in an activity other than Settings'
    # Settings may restore a nested page (e.g. Wireless debugging). Back
    # would pop that page instead of returning to the original home task.
    return_key = 'KEYCODE_HOME' if is_home(original) else 'KEYCODE_BACK'
    expected = [original]
    with background(ctl, '--stats --decimal --verbose', delay=2.0, seconds=150) as pid:
        check_maps(pid, 'full')
        wait_live(ctl, pid, original)
        for _ in range(5):
            assert focus() == (original, False)
            shell('am start -W -a android.settings.SETTINGS')
            try:
                time.sleep(1.3)
                task, inside = focus()
                assert inside and task != original
                expected.append(task)
                wait_live(ctl, pid, task)
            finally:
                # Avoid sending a key to an unrelated foreground window.
                if focus()[1]:
                    shell('input keyevent ' + return_key)
            time.sleep(1.5)
            assert focus() == (original, False)
            expected.append(original)
            wait_live(ctl, pid, original)
        assert 'responsive=true' in shell('dumpsys input | grep fps_overlay')
    log = shell(ctl + ' --log')
    tasks = verify_live(log, profile)
    assert tasks == expected, (tasks, expected)
    assert re.findall(r'live focus task=(\d+) \(stats reset\)', log) == tasks
    for task, session in zip(tasks, log.split('FPS callback registered task=')[1:]):
        first = re.search(r'live fps task=(\d+) fps=([\d.]+) samples=(\d+) avg=([\d.]+) min=([\d.]+) max=([\d.]+)', session)
        assert first and first[1] == task and first[3] == '1' and first[2] == first[4] == first[5] == first[6]
    print('PASS ten task switches, original restored, eleven fresh sample sets and balanced callbacks')


def ota(d, profile=INFINIX):
    """Change one test provider, keeping the package, SDK and firmware fixed."""
    from tempfile import TemporaryDirectory
    from m5d_device import LAUNCHER, background, compile_backend
    from m5f_device import package
    from loader_bundle import compile_elf, readelf

    # Exercise the real selector with a fixture full backend. Its extra
    # provider is in our private directory, never a system library replacement.
    provider = d + '/libfixture.so'
    ctl = 'sh ' + d + '/fps_overlay.sh'
    install(ROOT / 'scripts/device_run.sh', d + '/fps_overlay.sh')
    marker = 'extern "C" fpsi_input* fpsi_input_open(const char* name, int* out_fd) {'
    shim = (ROOT / 'shim/fps_shim.cpp').read_text()
    assert shim.count(marker) == 1
    injected = '''
        void* provider = dlopen("%s", RTLD_LOCAL | RTLD_NOW);
        if (!provider) return nullptr;
        auto* revision = static_cast<const int*>(dlsym(provider, "fixture_touch_abi"));
        if (!revision || *revision != 1) return nullptr;
    ''' % provider
    with TemporaryDirectory(dir=ROOT / 'target') as tmp:
        work = Path(tmp)
        src = work / 'fixture.cpp'
        src.write_text('#include <dlfcn.h>\n' + shim.replace(marker, marker + injected))
        full = compile_backend(work, 1, source=src).read_bytes()
        binary = package(work, 'ota', LAUNCHER.read_bytes(), full)
        program = d + '/fps-overlay'
        install(binary, program)
        digest = sha256(binary.read_bytes()).hexdigest()
        before = shell(program + ' --compat')
        builds = {}
        for abi in (1, 2):
            c = work / 'provider.c'
            c.write_text(f'__attribute__((visibility("default"))) const int fixture_touch_abi = {abi};\n')
            lib = work / f'provider{abi}.so'
            compile_elf(lib, '-shared', '-fPIC', '-Wl,--build-id=sha1,-soname,libfixture.so', c)
            build_id = re.search(r'Build ID: ([0-9a-f]+)', readelf(lib, '-n'))[1]
            builds[abi] = (lib, build_id)
        assert builds[1][1] != builds[2][1]
        try:
            for abi in (1, 2, 1):
                lib, build_id = builds[abi]
                print(f'fixture ABI={abi} build_id={build_id}', flush=True)
                install(lib, provider)
                assert shell('sha256sum ' + program).split()[0] == digest
                assert shell(program + ' --compat') == before
                with background(ctl, '--stats --verbose', seconds=25) as pid:
                    wait_live(ctl, pid)
                    time.sleep(0.5)
                log = shell(ctl + ' --log')
                if abi == 1:
                    verify_live(log, profile)
                else:
                    check_log(log)
                    assert 'WARN draw-only: full probe: input: channel unavailable' in log
                    assert 'backend=draw abi=4' in log and ' input=false' in log
                    assert log.count('probe backend=full') == log.count('probe backend=draw') == 1
                cleanup()
        finally:
            shell('rm -f ' + provider)
    print('PASS same SDK, fingerprint and bundle; changed provider then rollback: full -> draw -> full')


if __name__ == '__main__':
    actions = {'visuals': visuals, 'switches': switches, 'ota': ota}
    assert len(sys.argv) == 2 and sys.argv[1] in (*actions, 'cold', 'soak')
    mode = sys.argv[1]
    with stage() as directory:
        if mode in actions:
            actions[mode](directory)
        else:
            measure(directory, mode)
