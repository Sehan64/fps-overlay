# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Synthetic M5u staging transcripts, without invoking adb or reading build artifacts."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

from m5c_device import install, staging
from m5u_artifacts import ROOT, paths
from m5w_transfers import _batches, check_transfers


def transfers(stage, sdk, hashes):
    """Use the live install and cleanup code, with synthetic pushes and hash replies."""
    pushed = {}

    def adb(args, **kwargs):
        reply = ''
        if args[1] == 'push':
            pushed[args[3]] = hashes[args[2]]
            reply = f'{args[2]}: 1 file pushed, 0 skipped.\n'
        elif args[-1].startswith('sha256sum '):
            remote = args[-1].split()[1]
            reply = f'{pushed[remote]}  {remote}\n'
        return subprocess.CompletedProcess(args, 0, reply)

    log = StringIO()
    with redirect_stdout(log), patch('m5c_device.subprocess') as child, \
            patch('m5c_device.secrets.token_hex', return_value='1234abcd'), \
            patch.object(Path, 'read_bytes', return_value=b'fixture'), \
            patch('m5c_device.sha256') as digest:
        child.run.side_effect = adb
        for prefix, files in _batches(stage, sdk):
            names = list(dict.fromkeys(name for _, name in files))
            if stage == 'terminal':
                names.append('fps_overlay.log')
            with staging(prefix, names) as folder:
                for path, name in files:
                    digest.return_value.hexdigest.return_value = hashes[path.relative_to(ROOT).as_posix()]
                    install(path, folder + '/' + name)
    return log.getvalue()


class Transfers(unittest.TestCase):
    def setUp(self):
        self.hashes = {p.relative_to(ROOT).as_posix(): sha256(str(p).encode()).hexdigest()
                       for sdk in ('33', '34', '35') for group in paths(sdk).values() for p in group}

    def test_staging(self):
        for sdk in ('33', '34', '35'):
            for stage, count in [('terminal', 5), ('move', 7), ('stress', 7), ('rotation', 8)]:
                text = transfers(stage, sdk, self.hashes)
                self.assertEqual(text.count('$ adb push '), count)
                check_transfers(stage, sdk, self.hashes, text.splitlines())
        text = transfers('switches', '33', self.hashes)
        self.assertEqual(text.count('$ adb push '), 1)
        check_transfers('switches', '33', self.hashes, text.splitlines())

    def test_damaged_transfers(self):
        text = transfers('terminal', '35', self.hashes)
        for old, new in [('target/m5j/package', 'target/m5j/full'),
                         (self.hashes['target/m5j/draw'], self.hashes['target/m5j/full']),
                         ('/compat', '/incorrect'), ('/m5j.1234abcd', '/m5j.ffffffff'),
                         ('exit=0', 'exit=1'), ('sha256sum', 'missing'),
                         ('fps_overlay.log', 'wrong.log'), ('rmdir', 'missing')]:
            with self.subTest(old=old), self.assertRaises(ValueError):
                check_transfers('terminal', '35', self.hashes, text.replace(old, new, 1).splitlines())
        for copy in (text + text, text[:-4], text + '$ adb push extra extra\nexit=0\n'):
            with self.assertRaises(ValueError):
                check_transfers('terminal', '35', self.hashes, copy.splitlines())


if __name__ == '__main__':
    unittest.main()
