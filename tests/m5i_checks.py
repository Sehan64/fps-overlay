#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Offline regressions for device staging, selection and partial framework reports."""
import json
import unittest
from unittest.mock import patch

from m5c_device import staging
from m5h_device import ROOT, check_fps_methods
from m5i_device import require_target


class StagingChecks(unittest.TestCase):
    @patch('m5c_device.shell', return_value='unexpected adb output')
    def test_failure_during_setup_cleans_only_the_created_directory(self, shell):
        with self.assertRaisesRegex(OSError, 'install failed'):
            with staging('m5i', ('fps-overlay', 'compat')) as directory:
                self.assertRegex(directory, r'^/data/local/tmp/m5i\.[a-z0-9]{8}$')
                raise OSError('install failed')
        self.assertEqual([call.args[0] for call in shell.call_args_list], [
            f'mkdir -m 700 {directory}', f'rm -f {directory}/fps-overlay {directory}/compat',
            f'rmdir {directory}',
        ])

    @patch('m5c_device.shell', side_effect=FileExistsError)
    def test_never_remove_invalid_or_preexisting_targets(self, shell):
        for prefix, name in [('m5i/..', 'state'), ('m5i', '../state')]:
            with self.assertRaises(ValueError), staging(prefix, (name,)):
                self.fail('invalid path accepted')
        shell.assert_not_called()
        with self.assertRaises(FileExistsError), staging('m5f', ('state',)):
            self.fail('existing directory reused')
        shell.assert_called_once()
        self.assertTrue(shell.call_args.args[0].startswith('mkdir '))


class TargetChecks(unittest.TestCase):
    def test_combined_and_separate_targets(self):
        for mode in ('inspect-36.1', 'qpr2', 'loader-16k'):
            require_target(mode, 36, '36.1', 16384)
        require_target('qpr2', 36, '36.1', 4096)
        require_target('loader-16k', 36, '36.0', 16384)
        require_target('loader-16k', 35, '', 16384)

    def test_wrong_family_or_page(self):
        for args in [('qpr2', 36, '36.0', 16384), ('qpr2', 36, '36.10', 4096),
                     ('qpr2', 35, '36.1', 4096), ('qpr2', 36, '36.1', 8192),
                     ('rehearse', 36, '36.1', 4096), ('loader-16k', 36, '36.1', 4096),
                     ('loader-16k', 32, '', 16384)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                require_target(*args)

    def test_optional_focus_and_required_fps(self):
        report = json.loads((ROOT / 'docs/m5a-infinix.json').read_text())
        check_fps_methods(report)
        methods = report['methods']
        for code, value in [(5, 'absent'), (6, 'unknown')]:
            report['resolver_rc'] = code
            methods['atm_get_focused'] = value
            check_fps_methods(report, require_all_methods=False)
            with self.assertRaises(AssertionError):
                check_fps_methods(report)
        for key, value in [('win_register_fps', 'unknown'), ('cb_fps_reported', 'absent'),
                           ('win_unregister_fps', methods['win_register_fps']),
                           ('cb_fps_reported', 0x1000000)]:
            altered = dict(report, methods={**methods, key: value})
            with self.subTest(key=key, value=value), self.assertRaises(AssertionError):
                check_fps_methods(altered, require_all_methods=False)
        with self.assertRaises(AssertionError):
            check_fps_methods(dict(report, resolver_rc=7), require_all_methods=False)


if __name__ == '__main__':
    unittest.main()
