# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Screenshot barriers for isolated draw trials. A ready line is never a verdict."""
from contextlib import contextmanager
import re
import shlex
import subprocess
import time


@contextmanager
def session(command, out, *, cleanup_seconds=0):
    # Keep stderr separate and wait for actual exit. A blocking readline()
    # would let a partial line stall the host even after a transport failure.
    stdout, stderr = out / 'stdout', out / 'stderr'
    print('$', shlex.join(command), flush=True)
    with stdout.open('xb') as log, stderr.open('xb') as err, subprocess.Popen(
            command, stdin=subprocess.PIPE, stdout=log, stderr=err) as proc:
        offset = 0

        def receive(pattern, *, final=False):
            nonlocal offset
            deadline = time.monotonic() + 6
            while time.monotonic() < deadline:
                exited = proc.poll() is not None
                if exited and not final:
                    break
                with stdout.open('rb') as stream:
                    stream.seek(offset)
                    data = stream.read(257)
                if len(data) > 256 or stderr.stat().st_size:
                    break
                if b'\n' in data:
                    if match := re.fullmatch(pattern, data):
                        offset += len(data)
                        return match
                    break
                if exited:
                    break
                time.sleep(.03)
            raise ValueError('missing or malformed draw trial reply')

        def send(line):
            proc.stdin.write(line)
            proc.stdin.flush()

        try:
            try:
                yield receive, send
            except BrokenPipeError as error:
                raise ValueError('draw trial closed command pipe') from error
            try:
                proc.wait(timeout=6 + cleanup_seconds)
            except subprocess.TimeoutExpired as error:
                raise ValueError('draw trial did not exit') from error
            if proc.returncode or stderr.stat().st_size or stdout.stat().st_size != offset:
                raise ValueError('trailing output or failed draw trial')
        finally:
            # On a failed observation or interruption, make a waiting child
            # release its layer now. The device watchdog also covers lost ADB.
            try:
                if proc.poll() is None:
                    send(b'abort\n')
                proc.stdin.close()
            except BrokenPipeError:
                pass
            try:
                proc.wait(timeout=5 + cleanup_seconds)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=3)
            print(stdout.read_text(errors='replace'), end='')
            print(stderr.read_text(errors='replace'), end='')
            print('exit=' + str(proc.returncode), flush=True)


def exchange(command, sdk, variant, out, inspect):
    with session(command, out) as (receive, send):
        shown = receive(fr'shown pid=([1-9][0-9]*) sdk={sdk} variant={variant} display=([0-9]+)x([0-9]+)\n'.encode())
        pid, w, h = map(int, shown.groups())
        inspect('shown', pid, (w, h))
        send(b'move\n')
        receive(b'moved\n')
        inspect('moved', pid, (w, h))
        send(b'finish\n')
        receive(b'drained\n', final=True)
        return w, h
