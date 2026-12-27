#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""M5f touch evidence on the unlocked portrait Infinix; run after scripts/build.sh.

Second native test window catches outside touches. Faults use a temporary DSO
that substitutes only the event fd borrowed by the production receiver; the
actual dispatcher registration, transactions and cleanup remain live.
"""
from contextlib import contextmanager
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import time

from device_profile import INFINIX
from m5c_device import staging
from m5d_device import (BACKENDS, LAUNCHER, OUTPUT, ROOT, VARIANTS, check_maps,
                        cleanup, compile_backend, install, pack, shell, wait_static)


def package(work, label, launcher, full=None):
    libs = {i: (BACKENDS / name).read_bytes() for i, name in VARIANTS.items()}
    assert pack(LAUNCHER.read_bytes(), libs, abi=4) == OUTPUT.read_bytes()
    if full is not None:
        libs[1] = full
    path = work / label
    path.write_bytes(pack(launcher, libs, abi=4))
    return path


def receiver(work, directory):
    # Same native executable, but separate private lock and identifiable layer.
    old = b'/data/local/tmp/fps_overlay.lock'
    lock = (directory + '/').encode().ljust(len(old), b'l')
    raw = LAUNCHER.read_bytes()
    assert old in raw and len(lock) == len(old)
    raw = raw.replace(old, lock).replace(b'fps_overlay', b'fps_underly')
    return package(work, 'receiver', raw), lock.decode()


def faults(work):
    source = (ROOT / 'shim/fps_shim.cpp').read_text()

    def inject(marker, replacement):
        nonlocal source
        assert source.count(marker) == 1
        source = source.replace(marker, replacement)

    inject('struct fpsi_input {', '''struct fpsi_input {
    int fake[2]{-1,-1};
    ~fpsi_input() { for (auto fd : fake) if (fd >= 0) close(fd); }''')
    marker = 'if (out_fd) *out_fd = in->core.fd.get();'
    inject(marker, marker + '''
        const char* test = getenv("M5F_CASE");
        if (test && in->name == "fps_overlay" && strcmp(test, "region")) {
            if (socketpair(AF_UNIX, SOCK_SEQPACKET | SOCK_NONBLOCK | SOCK_CLOEXEC, 0, in->fake)) abort();
            *out_fd = in->fake[0];
            uint32_t msg[]{1, 123, 0, 1}; // motion header only
            if (!strcmp(test, "disconnect")) {
                shutdown(in->fake[1], SHUT_RDWR);
            } else {
                if (!strcmp(test, "stall")) {
                    msg[0] = 3; // focus: requires FINISHED
                    while (send(*out_fd, msg, sizeof(msg), MSG_NOSIGNAL) >= 0) {}
                    if (errno != EAGAIN) abort();
                }
                if (send(in->fake[1], msg, sizeof(msg), MSG_NOSIGNAL) != sizeof(msg)) abort();
            }
        }''')
    # Move the test window within the same area after the Parcel check, so
    # dispatcher verification sees a different position from the requested one.
    marker = 'in->submittedOffset = wi.info_off;'
    inject(marker, marker + '''
    if (L->w > 8 && getenv("M5F_CASE") && !strcmp(getenv("M5F_CASE"), "region")) L->x += 10;\n''')
    marker = 'static int destroyChecked(fpsi_layer* L) { return destroyLayer(L, true); }'
    inject(marker, '''static int destroyChecked(fpsi_layer* L) {
        bool fail = L && L->w > 8 && getenv("M5F_CASE") && !strcmp(getenv("M5F_CASE"), "cleanup");
        int rc = destroyLayer(L, true);
        return fail ? -ETIMEDOUT : rc;
    }''')
    src = work / 'fixture.cpp'
    src.write_text(source)
    full = compile_backend(work, 1, source=src).read_bytes()
    return package(work, 'faults', LAUNCHER.read_bytes(), full)


@contextmanager
def running(directory, x, profile, env='', seconds=25):
    ctl = 'sh ' + directory + '/fps_overlay.sh'
    args = f' --hold-secs {seconds} --stats --stress-frames 1 --verbose --x {x} --y 300 --state {directory}/state'
    shell('rm -f ' + directory + '/state')
    response = shell(env + ctl + args)
    pid = int(re.search(r'started pid=(\d+)', response)[1])
    try:
        log = wait_static(ctl, pid, downgrade='M5F_CASE=' in env)
        assert 'backend=full abi=4' in log and f'display={profile.width}x{profile.height} orientation=0' in log
        assert f'buffer={profile.pill}x{profile.cell}' in log
        yield pid, log
    finally:
        assert shell(ctl + ' --stop') in ('stopped', 'not running')
        assert shell(ctl + ' --status', expect=1) == 'not running'


def target(name, x, profile, y=300):
    dump = shell('dumpsys input | grep ' + name)
    assert f'touchableRegion=[{x},{y}][{x+profile.pill},{y+profile.cell}]' in dump
    assert f"channelName='{name}', status=NORMAL, monitor=false, responsive=true" in dump


def state(directory, x, y):
    time.sleep(0.25)
    saved = shell('cat ' + directory + '/state')
    sx, sy = map(float, saved.split())
    assert abs(sx - x) < 3 and abs(sy - y) < 3, saved


def routing(directory, under, profile):
    lower = min(300, profile.width - profile.pill - 180)
    outside = 40 + profile.pill + 5
    assert 40 < lower < outside < lower + profile.pill
    overlap = profile.pill
    with running(under, lower, profile) as (_, log):
        assert 'dispatcher=verified' in log
        with running(directory, 40, profile) as (pid, log):
            assert profile.attachment in log and 'dispatcher=verified' in log
            check_maps(pid, 'full')
            target('fps_overlay', 40, profile)
            target('fps_underly', lower, profile)
            # A tap 5 px beyond the right edge, still over the receiver.
            shell(f'input motionevent DOWN {outside} 360')
            try:
                active = shell('dumpsys input | grep -E "fps_underly|fps_overlay"')
            finally:
                shell(f'input motionevent UP {outside} 360')
            # ColorOS can print the same dispatcher snapshot twice.
            receiving = {l.strip() for l in active.splitlines() if 'touchingPointers=[Pointer(' in l}
            assert len(receiving) == 1 and "name='fps_underly', targetFlags=FOREGROUND" in next(iter(receiving))
            shell(f'input swipe {outside} 360 {outside+100} 360 300')
            state(under, lower+100, 300)
            shell('test ! -e ' + directory + '/state')
            target('fps_overlay', 40, profile)
            shell('input motionevent DOWN 200 360')
            try:
                shell('input motionevent MOVE 300 360')
            finally:
                shell('input motionevent CANCEL 300 360')
            state(directory, 140, 300)
            target('fps_overlay', 140, profile)
            shell(f'kill -KILL {pid}')
            time.sleep(0.4)
            for source in ('dumpsys SurfaceFlinger --list', 'dumpsys input'):
                assert not shell(source + ' | grep fps_overlay', expect=1)
            # Inside both prior regions. Only the lower window remains.
            shell(f'input swipe {overlap} 360 {overlap+80} 360 250')
            state(under, lower+180, 300)
    cleanup()
    print('PASS outside tap and drag, cancellation, SIGKILL and underlying drag', flush=True)
    for tier in ('elf', 'parcel'):
        with running(directory, 40, profile, 'FPS_OVERLAY_FORCE_WI_TIER=' + tier + ' ') as (_, log):
            assert 'tier=' + tier.title() in log and 'dispatcher=verified' in log
            target('fps_overlay', 40, profile)
            shell('input swipe 240 360 340 460 300')
            state(directory, 140, 400)
        cleanup()
        print('PASS forced', tier, flush=True)


def downgrade(directory, under, profile):
    lower = min(300, profile.width - profile.pill - 180)
    cases = {'malformed': 'invalid motion packet', 'disconnect': 'input channel disconnected',
             'stall': 'input acknowledgement stalled', 'region': 'dispatcher did not confirm bounded input'}
    for case, reason in cases.items():
        with running(under, lower, profile) as (_, log):
            assert 'dispatcher=verified' in log
            with running(directory, 40, profile, 'M5F_CASE=' + case + ' ') as (pid, log):
                assert 'WARN draw-only: ' + reason in log and 'old target removed' in log
                assert ('dispatcher=verified' in log) == (case != 'region')
                check_maps(pid, 'full')
                info = shell('dumpsys input | grep fps_overlay')
                assert 'touchableRegion=<empty>' in info and 'channelName=' not in info
                assert 'inputConfig=NO_INPUT_CHANNEL' in info
                assert len(shell('dumpsys SurfaceFlinger --list | grep fps_overlay').splitlines()) == 1
                target('fps_underly', lower, profile)
                shell('input swipe 400 360 480 360 250')
                state(under, lower+80, 300)
                shell('test ! -e ' + directory + '/state')
        cleanup()
        print('PASS downgrade', case, flush=True)
    log = shell('M5F_CASE=cleanup ' + directory + '/fps-overlay --stress-frames 1 --hold-secs 2', expect=1)
    assert 'input cleanup unconfirmed' in log and 'WARN draw-only:' not in log
    cleanup()
    print('PASS no replacement on unconfirmed cleanup', flush=True)


def run(mode, profile=INFINIX):
    assert mode in ('routing', 'downgrade')
    profile.preflight()
    cleanup()

    def verify_cleanup():
        cleanup()
        assert not shell('dumpsys input | grep fps_underly', expect=1)
        assert not shell('dumpsys SurfaceFlinger --list | grep fps_underly', expect=1)

    files = ('fps-overlay', 'fps_overlay.sh', 'fps_overlay.log', 'state')
    with staging('m5f', files, after=verify_cleanup) as directory, staging('m5f', files) as under:
        for folder in (directory, under):
            install(ROOT / 'scripts/device_run.sh', folder + '/fps_overlay.sh')
        with TemporaryDirectory(dir=ROOT / 'target') as tmp:
            work = Path(tmp)
            binary, lock = receiver(work, directory)
            install(binary, under + '/fps-overlay')
            prod = OUTPUT if mode == 'routing' else faults(work)
            install(prod, directory + '/fps-overlay')
        try:
            if mode == 'routing':
                routing(directory, under, profile)
            else:
                downgrade(directory, under, profile)
        finally:
            shell('rm -f ' + lock)


if __name__ == '__main__':
    run(*sys.argv[1:])
