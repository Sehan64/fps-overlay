#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Exercise disposable listener workers with M6d local fixtures, never real services."""
import os
from pathlib import Path
import signal
import subprocess
from tempfile import TemporaryDirectory

from m6d_listener import OUTPUT, ROOT, SDKS, snapshot


def run(sdk, directory):
    snapshot(sdk, directory)
    test = 'binder::surface_flinger::tests::supervised_fixture'
    command = ['cargo', 'test', '--offline', '--locked', '--no-default-features',
               '--target-dir', 'target/m6/worker', '--target', 'aarch64-linux-android',
               test, '--', '--ignored', '--exact', '--nocapture']
    env = dict(os.environ, FPS_M6D_API=str(sdk), FPS_M6D_DIR=str(directory), CARGO_TERM_COLOR='never')
    for key in ('FPS_M6J_LISTENER_CASE', 'CARGO_TARGET_AARCH64_LINUX_ANDROID_RUNNER'):
        env.pop(key, None)
    with subprocess.Popen(command, cwd=ROOT, env=env, start_new_session=True,
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True) as child:
        try:
            output, _ = child.communicate(timeout=50)
        except BaseException:
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            child.wait(timeout=5)
            raise
        print(output, end='', flush=True)
        if (child.returncode or output.count(f'M6j supervised fixture API {sdk}: PASS') != 1
                or output.count('test result: ok. 1 passed; 0 failed;') != 1):
            raise ValueError(f'failed supervised fixture for API {sdk}')


if __name__ == '__main__':
    with TemporaryDirectory(dir=OUTPUT, prefix='supervised-') as work:
        for sdk in SDKS:
            directory = Path(work) / str(sdk)
            directory.mkdir()
            run(sdk, directory)
