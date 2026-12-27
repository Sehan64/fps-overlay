#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Replay M5n event streams without Binder, a device or a running probe."""
import unittest

from m5n_trace import analyze


CONTROL = '''ready 78
sample 1 10 1050 60.0
register 1 10 1000
remove 1 10 2000
released 1 10 3800
register 2 10 3000
sample 2 10 3650 59.97
sample 2 10 4050 0
released 2 10 4999
remove 2 10 5000
finish 7500
'''


def verdict(events='', trace=CONTROL, tasks=(10, 10)):
    return analyze(trace.replace('finish ', events + 'finish '), list(tasks))[0]


class CallbackTraceTests(unittest.TestCase):
    def test_clean_and_reordered_drain(self):
        self.assertEqual(verdict(), 'clean')
        events = 'sample 1 10 3500 0\nsample 1 10 1750 12\n'
        result, lines = analyze(CONTROL.replace('finish ', events + 'finish '), [10, 10])
        self.assertEqual(result, 'clean')
        self.assertIn('active=2 positive=2 drain=1 late=0 released=1', lines[0])
        self.assertIn('fresh=2 spaced=1 tail_ms=2500', lines[1])

    def test_retired_zero_fps_still_counts(self):
        held = CONTROL.replace('released 1 10 3800\n', '')
        events = 'sample 1 10 3600 0\nsample 1 10 4000 0\n'
        self.assertEqual(verdict(events, held), 'persistent')
        self.assertEqual(verdict(events.replace(' 0\n', ' -1\n'), held), 'persistent')
        self.assertEqual(verdict(events.replace('4000', '3999'), held), 'inconclusive')
        self.assertEqual(verdict(events, held.replace('59.97', '0')), 'inconclusive')
        self.assertEqual(verdict('sample 1 10 3501 0\n'), 'inconclusive')

    def test_missing_evidence(self):
        for part, replacement in [('released 1 10 3800\n', ''), ('7500', '7499'),
                                  ('60.0', '0'), ('sample 1 10 1050 60.0\n', ''),
                                  ('4050', '4049'), ('3650', '3500')]:
            with self.subTest(part=part):
                self.assertEqual(verdict(trace=CONTROL.replace(part, replacement)), 'inconclusive')

    def test_restart_single_registration(self):
        restart = CONTROL.split('register 2')[0] + 'finish 4500\n'
        self.assertEqual(verdict(trace=restart, tasks=[10]), 'clean')
        self.assertEqual(verdict(trace=restart.replace('60.0', '0'), tasks=[10]), 'inconclusive')

    def test_repeat_task_not_retired_task_or_generation_pool(self):
        tasks = [10, 20, 10, 21, 10]
        lines = ['ready 99']
        for gen, task in enumerate(tasks, 1):
            start = gen * 3000
            lines.extend([f'register {gen} {task} {start}',
                          f'sample {gen} {task} {start + 500} 29',
                          f'sample {gen} {task} {start + 1000} 60',
                          f'remove {gen} {task} {start + 2000}',
                          f'released {gen} {task} 17500'])
        trace = '\n'.join(lines) + '\nfinish 19500\n'
        self.assertEqual(verdict('', trace, tasks), 'clean')
        late = 'sample 1 10 15500 0\nsample 1 10 16000 0\n'
        self.assertEqual(verdict(late, trace, tasks), 'persistent')
        for wrong in [late.replace('1 10 16000', '3 10 16000'), late.replace('1 10', '2 20'),
                      late.replace('15500', '16001').replace('16000', '16501')]:
            with self.subTest(events=wrong):
                self.assertEqual(verdict(wrong, trace, tasks), 'inconclusive')

    def test_malformed_trace(self):
        for part, replacement in [('ready 78', ''), ('finish 7500', ''), ('60.0', 'nan'),
                                  ('60.0', '1e999'), ('60.0', '10 20'), ('1050', '999'),
                                  ('3800', '7501'), ('3800', '1049'), ('3000', '1999'),
                                  ('remove 1', 'remove 2'), ('sample 1 10', 'sample 1 20'),
                                  ('register 1', 'bogus 1'), ('remove 2 10 5000\n', '')]:
            with self.subTest(part=part, replacement=replacement), self.assertRaises(ValueError):
                verdict(trace=CONTROL.replace(part, replacement))
        with self.assertRaises(ValueError):
            verdict('released 2 10 5000\n')


if __name__ == '__main__':
    unittest.main()
