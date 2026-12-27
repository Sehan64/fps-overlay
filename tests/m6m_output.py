#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Exercise the real CLI write paths without starting Binder or touching device state."""
import argparse
from contextlib import contextmanager
import errno
import os
from pathlib import Path
import resource
import subprocess
import tempfile


@contextmanager
def pipe(closed):
    reader, writer = os.pipe2(os.O_NONBLOCK)
    try:
        if closed:
            os.close(reader)
        else:
            # Keep the reader alive and fill the nonblocking pipe to EAGAIN.
            try:
                while True:
                    os.write(writer, b'x' * 4096)
            except BlockingIOError:
                pass
        yield writer
    finally:
        os.close(writer)
        if not closed:
            os.close(reader)


def cap_file():
    # Set this only in the child. The default SIGXFSZ otherwise kills the
    # process before its log writer can handle EFBIG.
    resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0))


def check(path, options, sink, error, setup=None):
    def run(flag, status, out, err):
        proc = subprocess.run([path, flag], stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                              preexec_fn=setup, timeout=10)
        assert proc.returncode == status, proc
        return proc.stderr

    for flag in options:
        message = run(flag, 1, sink, subprocess.PIPE)
        assert message.startswith(b'fps-overlay: stdout: ') and len(message.splitlines()) == 1, message
        assert f'(os error {error})'.encode() in message, message
        print(path, flag, 'exit=1', message.decode().strip())
    run('--help', 1, sink, sink)
    run('--bad-option', 2, subprocess.PIPE, sink)
    print('PASS both streams failed: exit=1; argument error with failed stderr: exit=2')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('terminal', type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error('Python assertions required')
    for path, options in [(args.package, ('--help', '--compat')), (args.terminal, ('--help',))]:
        for closed, error in [(True, errno.EPIPE), (False, errno.EAGAIN)]:
            with pipe(closed) as sink:
                check(path, options, sink, error)
        with tempfile.TemporaryFile() as sink:
            check(path, options, sink, errno.EFBIG, cap_file)
            assert sink.tell() == 0


if __name__ == '__main__':
    main()
