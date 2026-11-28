"""Regression tests for exports and experimental pilot contracts."""
import contextlib
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

import conversation_pilot
import stagnation_pilot
from model import Model
from solve import run, export, restore_solution
from test_solver import tiny


class ExportTests(unittest.TestCase):
    def test_sparse_solution_round_trip(self):
        model = Model(tiny())
        result = model.solve(5)
        saved = export(model, result)
        restored = restore_solution(model, saved['solution'])
        np.testing.assert_array_equal(restored, result['x'])
        self.assertNotIn('x', saved)
        self.assertTrue(model.check(restored)['valid'])
        self.assertEqual(export(model, {'x': None})['solution'], None)

    def test_execution_includes_valid_heuristics_and_direct_solution(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'instance.json'
            path.write_text(json.dumps(tiny()))
            report = run(path, rf_seconds=2, fo_seconds=2, direct_seconds=2)
        for method in ('relax_and_fix', 'fix_and_optimize', 'direct'):
            self.assertTrue(report[method]['validation']['valid'])
            self.assertAlmostEqual(report[method]['validation']['objective'], 70)
        self.assertEqual(report['configuration']['direct_seconds'], 2)

    def test_infeasible_initial_skips_optimization(self):
        instance = tiny()
        instance['parameters']['capacity'][0]['Cap'] = 1
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'instance.json'
            path.write_text(json.dumps(instance))
            report = run(path, rf_seconds=2)
        self.assertEqual(report['fix_and_optimize']['status'], 'skipped_no_feasible_initial_solution')
        self.assertNotIn('direct', report)


class ConversationPilotTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.folder = Path(self.temporary.name)
        self.model = Model(tiny())
        self.solution = self.model.solve(5)['x']
        self.checkpoint = {
            'x': self.solution, 'configuration': {'block': 2, 'gap': 0.001},
            'trigger': {'threshold': 0}, 'history': [],
            'validation': self.model.check(self.solution),
        }
        self._write('instance.json', tiny())
        self._write('request.json', {'actions': []})
        self._write('checkpoint.json', export(self.model, self.checkpoint))
        self._write('protocol.json', {
            'request_ready_unix': 100,
            'instance_sha256': self._digest('instance.json'),
            'request_sha256': self._digest('request.json'),
        })
        self._write('decision.json', {'action_id': 'periods_1_2', 'recorded_unix': 105})

    def _write(self, name, data):
        (self.folder / name).write_text(json.dumps(data))

    def _digest(self, name):
        return hashlib.sha256((self.folder / name).read_bytes()).hexdigest()

    def _recovery_result(self):
        return {
            'x': self.solution, 'selection': None, 'total_gain': 0,
            'intervention_gain': 0, 'validation': self.model.check(self.solution),
            'recovered': False, 'seconds': 2,
        }

    def test_branches_share_checkpoint_and_only_conversation_counts_external_time(self):
        checkpoints = []
        selections = []

        def recover(model, checkpoint, selector, **options):
            checkpoints.append(checkpoint)
            selections.append(selector({}) if callable(selector) else selector)
            self.assertEqual(options, {'seconds': 3, 'per_solve': 1, 'seed': 42})
            return self._recovery_result()

        with patch.object(conversation_pilot, 'recover', side_effect=recover):
            with contextlib.redirect_stdout(io.StringIO()):
                conversation_pilot.execute(self.folder)
        self.assertEqual(selections, [
            {'action_id': 'periods_1_2'}, 'no_intervention', 'random', 'adaptive'])
        self.assertTrue(all(checkpoint is checkpoints[0] for checkpoint in checkpoints))
        np.testing.assert_array_equal(checkpoints[0]['x'], self.solution)
        summaries = json.loads((self.folder / 'summary.json').read_text())
        self.assertEqual([row['external_selection_seconds'] for row in summaries], [5, 0, 0, 0])
        self.assertEqual([row['total_seconds'] for row in summaries], [7, 2, 2, 2])

    def test_changed_input_is_rejected_before_running_comparators(self):
        for name in ('instance.json', 'request.json'):
            path = self.folder / name
            original = path.read_bytes()
            with self.subTest(name=name), patch.object(conversation_pilot, 'recover') as recover:
                path.write_bytes(original + b' ')
                with self.assertRaisesRegex(ValueError, 'File has changed'):
                    conversation_pilot.execute(self.folder)
                recover.assert_not_called()
                path.write_bytes(original)

    def test_invalid_decision_is_rejected_before_running_comparators(self):
        for decision, message in [
            ({'action_id': 'nonexistent', 'recorded_unix': 105}, 'Action is outside'),
            ({'action_id': 'periods_1_2', 'recorded_unix': 99}, 'chronology'),
        ]:
            with self.subTest(decision=decision), patch.object(conversation_pilot, 'recover') as recover:
                self._write('decision.json', decision)
                with self.assertRaisesRegex(ValueError, message):
                    conversation_pilot.execute(self.folder)
                recover.assert_not_called()

    def test_output_is_never_overwritten(self):
        path = self.folder / 'decision.json'
        original = path.read_bytes()
        with self.assertRaises(FileExistsError):
            conversation_pilot.write(path, {})
        self.assertEqual(path.read_bytes(), original)

    def test_explicit_direct_fallback_is_saved(self):
        with patch.object(conversation_pilot, 'relax_and_fix', return_value={'x': None}):
            initial, source = conversation_pilot._prepare_initial(self.model, self.folder)
        self.assertEqual(source, 'explicit_direct_fallback')
        self.assertTrue(self.model.check(initial['x'])['valid'])
        self.assertTrue((self.folder / 'initial_rf.json').exists())
        self.assertTrue((self.folder / 'initial_direct.json').exists())

    def test_stagnation_pilot_requires_matching_initial_instance(self):
        self._write('initial.json', {
            'sha256': 'incorrect', 'relax_and_fix': export(self.model, {'x': self.solution})})
        with self.assertRaisesRegex(ValueError, 'Instance hash'):
            stagnation_pilot._load_initial(self.folder / 'instance.json', self.folder / 'initial.json')

    def test_no_trigger_skips_paired_comparisons(self):
        self._write('initial.json', {
            'sha256': self._digest('instance.json'),
            'relax_and_fix': export(self.model, {'x': self.solution}),
        })
        checkpoint = {**self.checkpoint, 'trigger': None, 'status': 'time_limit'}
        with patch.object(stagnation_pilot, 'detect', return_value=checkpoint):
            with patch.object(stagnation_pilot, 'recover') as recover:
                report, summary = stagnation_pilot._run_case(
                    'tiny', self.folder / 'instance.json', self.folder / 'initial.json')
        recover.assert_not_called()
        self.assertEqual(report['policies'], {})
        self.assertEqual(summary, [{'case': 'tiny', 'status': 'time_limit', 'trigger': None}])
