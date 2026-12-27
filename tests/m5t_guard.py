# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Run the device rotation guard with a private, entirely fake command path."""
from pathlib import Path
import shutil
import signal
import subprocess
import time


def check_guard(work: Path, script: Path, *, android11=False):
    folder = work.resolve() / 'guard-fixture'
    folder.mkdir()
    guard = folder / 'guard.sh'
    shutil.copyfile(script, guard)
    shell = '/system/bin/sh' if Path('/system/bin/sh').exists() else shutil.which('sh')

    def mock(name, body):
        path = folder / name
        path.write_text(f'#!{shell}\n' + body)
        path.chmod(0o700)

    mock('watch', '''
[ "$1" = "$PATH/trial" ] || exit 91
echo watch >> calls
if [ "$CASE" = hup ]; then read -r ack; fi
if [ "$CASE" = child ]; then exit 17; fi
exit 0
''')
    # Never execute an argument supplied by the guard. The fake timeout
    # dispatches only to this fixture's cmd, even on a malformed invocation.
    mock('timeout', '''
[ "$1 $2 $3 $4" = '-s KILL 2 cmd' ] || exit 92
shift 4
export TIMED=yes
exec "${0%/*}/cmd" "$@"
''')
    mock('cmd', '''
echo "$TIMED $*" >> calls
if [ "$CASE" = restore ] && { [ "$2" = user-rotation ] || [ "$6" = user_rotation ]; }; then exit 7; fi
exit 0
''')
    calls = folder / 'calls'
    for case in ('success', 'child', 'restore', 'hup', 'retry'):
        calls.write_text('')
        state = ('free', 'disabled', '1', '3') if case in ('child', 'hup') else ('lock 0', 'default', '0', '0')
        args = [shell, guard, *(state[2:] if android11 else state)]
        if case == 'retry':
            args.append('restore')
        with subprocess.Popen(args, cwd=folder, env={'PATH': str(folder), 'CASE': case},
                              text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
            try:
                if case == 'hup':
                    # Deliver only to the guard, while its watch is waiting for stdin.
                    deadline = time.monotonic() + 3
                    while not calls.stat().st_size and proc.poll() is None and time.monotonic() < deadline:
                        time.sleep(.01)
                    assert calls.read_text() == 'watch\n' and proc.poll() is None
                    proc.send_signal(signal.SIGHUP)
                output = proc.communicate('done\n', timeout=4)
            finally:
                if proc.poll() is None:
                    proc.kill()
        expected = [] if case == 'retry' else ['watch']
        commands = [
            f'yes window user-rotation {state[0]}', f'yes window fixed-to-user-rotation {state[1]}',
            f'yes settings --user 0 put system accelerometer_rotation {state[2]}',
            f'yes settings --user 0 put system user_rotation {state[3]}',
        ]
        if android11:
            commands = commands[3:1:-1]  # Restore user_rotation before enabling auto-rotation.
        assert calls.read_text().splitlines() == expected + commands, (case, calls.read_text(), output)
        if case in ('success', 'child', 'retry'):
            assert proc.returncode == (17 if case == 'child' else 0), (case, proc.returncode, output)
        else:
            assert proc.returncode != 0, (case, output)
    print('PASS M5t guard: lock/free restoration, child failure, restore failure, SIGHUP and restore-only retry')
