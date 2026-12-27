# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Exercise M5u scheduling and failure handling with no ADB or native builds."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import m5u_device as runner
from m5u_artifacts import paths


class Workflow(unittest.TestCase):
    def setUp(self):
        self.enterContext(redirect_stdout(StringIO()))
        self.enterContext(redirect_stderr(StringIO()))
        self.work = Path(self.enterContext(TemporaryDirectory(dir=runner.ROOT)))
        self.enterContext(patch.object(runner, 'PREPARED', self.work))
        self.enterContext(patch.object(runner, 'mkdtemp', self.output))
        self.enterContext(patch.object(runner, 'paths', self.files))
        self.enterContext(patch.object(runner, 'CALLBACKS', self.work / 'callbacks'))
        self.identity = ('firmware', 4096, '')
        self.enterContext(patch.object(runner, 'baseline', return_value=self.identity))
        self.target = self.enterContext(patch.object(runner, 'target', return_value=self.identity))
        self.check = self.enterContext(patch('m5u_reports.check'))
        self.enterContext(patch.object(runner, 'execute', self.execute))
        self.stages = {}
        self.failures = {}

    def files(self, sdk):
        return {name: (self.work / name,) for name in paths(sdk)}

    def output(self, *, dir, prefix):
        self.out = self.work / prefix
        self.out.mkdir()
        return self.out

    def execute(self, folder, command, identity):
        name = folder.name
        (folder / 'command.log').write_text(' '.join(command))
        if identity is None:
            (self.work / name).write_text('prepared ' + name)
        else:
            self.assertEqual(identity, self.identity)
            self.assertEqual(command[-4:], ['--sdk', self.sdk, '--serial', 'unit'])
            self.stages[name] = command
        result = self.failures.get(name, 0)
        if isinstance(result, BaseException):
            raise result
        return result

    def prepare(self, sdk='33', rc=0):
        self.sdk = sdk
        self.assertEqual(runner.workflow('prepare', sdk), rc)
        self.assertEqual(self.read()['status'], 'passed' if not rc else 'failed')

    def read(self):
        return json.loads((self.out / 'result.json').read_text())

    def qualify(self, expected):
        self.assertEqual(runner.workflow('run', self.sdk, 'unit', 'physical'), expected)
        result = self.read()
        self.assertEqual(result['kind'], 'physical')
        self.assertNotIn(result['status'], ('incomplete', 'running'))
        return {k: v['status'] for k, v in result['stages'].items()}

    def test_full_33(self):
        self.prepare()
        states = self.qualify(0)
        self.assertEqual(set(states.values()), {'passed'})
        self.assertEqual(list(self.stages), ['terminal', 'control', 'switches', 'recovery',
                                             'move', 'stress', 'rotation'])
        self.assertIn('--prepared', self.stages['control'])
        self.assertIn('--stress', self.stages['stress'])
        self.assertIn('--rotation', self.stages['rotation'])
        self.assertEqual(self.check.call_count, 7)
        receipt = json.loads((self.out / 'preparation.json').read_text())
        build_log = runner.ROOT / receipt['stages']['terminal']['log']
        run_log = runner.ROOT / self.read()['stages']['terminal']['log']
        self.assertIn('prepare', build_log.read_text())
        self.assertIn('live', run_log.read_text())

    def test_adapter_failure_does_not_hide_fps(self):
        self.failures['adapter'] = 1
        self.prepare(rc=1)
        states = self.qualify(1)
        self.assertEqual(list(self.stages), ['terminal', 'control', 'switches', 'recovery'])
        self.assertEqual(states['move'], 'blocked')

    def test_stale_factory(self):
        self.prepare('35')
        (self.work / 'factory').write_text('replaced')
        states = self.qualify(1)
        self.assertEqual(states['terminal'], 'passed')
        self.assertEqual(list(self.stages), ['terminal'])

    def test_target_changed_after_terminal(self):
        self.prepare('34')
        self.target.side_effect = [self.identity, ('changed', 4096, '')]
        states = self.qualify(1)
        self.assertEqual(states, dict(terminal='failed', move='blocked', stress='blocked', rotation='blocked'))
        self.assertIn('target changed', self.read()['error'])

    def test_incomplete_reports_despite_clean_exit(self):
        self.prepare('35')
        self.check.side_effect = [None, ValueError('missing final drain')]
        states = self.qualify(1)
        self.assertEqual(states, dict(terminal='passed', move='failed', stress='blocked', rotation='blocked'))
        self.assertEqual(self.read()['stages']['move']['exit'], 0)

    def test_inconclusive_callbacks(self):
        self.prepare()
        self.failures['recovery'] = 3
        states = self.qualify(3)
        self.assertEqual(states['recovery'], 'inconclusive')
        self.assertEqual(states['rotation'], 'passed')

    def test_interrupted_trial(self):
        self.prepare('34')
        self.failures['stress'] = KeyboardInterrupt()
        states = self.qualify(130)
        self.assertEqual(states['stress'], 'interrupted')
        self.assertEqual(states['rotation'], 'blocked')
        self.assertEqual(states['move'], 'passed')
        self.assertNotIn('rotation', self.stages)

    def test_rebuild_invalidates_previous_receipt(self):
        self.sdk = '35'
        receipt = self.work / '35.json'
        receipt.write_text('old')
        self.failures['adapter'] = KeyboardInterrupt()
        self.assertEqual(runner.workflow('prepare', self.sdk), 130)
        self.assertFalse(receipt.exists())
        self.qualify(1)
        self.assertFalse(self.stages)

    def test_partial_preparation_rejected(self):
        self.prepare('35')
        record = self.read()
        record['stages']['adapter']['status'] = 'running'
        runner.save(self.work / '35.json', record)
        self.qualify(1)
        self.assertFalse(self.stages)


if __name__ == '__main__':
    unittest.main()
