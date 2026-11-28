"""English interfaces preserve numerical behavior and archived input integrity."""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from conversation_pilot import _load_checkpoint, _load_decision, prepare
from legacy import normalize_legacy, read_artifact
from model import Model
from solve import restore_solution
from stagnation import action_catalog, build_request
from test_solver import tiny

HEURISTICS = Path(__file__).resolve().parents[1]
EXPERIMENTS = HEURISTICS.parent
GENERATOR = EXPERIMENTS / 'instance-generator'
spec = importlib.util.spec_from_file_location('generate_instances', GENERATOR / 'generate_instances.py')
generator = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = generator
spec.loader.exec_module(generator)


class EnglishInterfaceTests(unittest.TestCase):
    def test_archived_instances_match_new_seeded_parameters(self):
        for path in sorted((GENERATOR / 'instances').glob('*.json')):
            with self.subTest(path=path.name):
                original = path.read_bytes()
                old = normalize_legacy(json.loads(original))
                new = generator.generate(generator.Config(**old['config']), old['seed'])
                self.assertEqual(new['parameters'], old['parameters'])
                self.assertEqual(new['sets'], old['sets'])
                self.assertEqual(new['synthetic_demand_profile'], old['synthetic_demand_profile'])
                self.assertEqual(new['schema_version'], '2.0')
                self.assertEqual(path.read_bytes(), original)

    def test_legacy_and_english_instances_build_identical_models(self):
        for path in sorted((GENERATOR / 'instances').glob('*.json')):
            with self.subTest(path=path.name):
                legacy = json.loads(path.read_text())
                old = Model(legacy)
                new = Model(normalize_legacy(legacy))
                self.assertEqual(old.keys, new.keys)
                self.assertEqual(old.binary, new.binary)
                for field in ('c', 'ub', 'integrality', 'lo', 'hi'):
                    np.testing.assert_array_equal(getattr(old, field), getattr(new, field))
                self.assertEqual((old.A != new.A).nnz, 0)

    def test_archived_conversation_checkpoints_and_decisions_are_readable(self):
        folders = [HEURISTICS / 'results/conversation-pilot-20261126']
        folders += sorted((HEURISTICS / 'results/conversation-pilot-seeds46-48').glob('seed*'))
        for folder in folders:
            with self.subTest(folder=folder.name):
                hashes = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.glob('*.json')}
                model, checkpoint, protocol = _load_checkpoint(folder)
                action, elapsed = _load_decision(folder, model, checkpoint, protocol)
                self.assertTrue(model.check(checkpoint['x'])['valid'])
                self.assertIn(action, [a['id'] for a in action_catalog(model, checkpoint['configuration']['block'])])
                self.assertGreaterEqual(elapsed, 0)
                for path, digest in hashes.items():
                    self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest)

    def test_conflicting_legacy_and_english_fields_are_rejected(self):
        from legacy import LEGACY_TERMS
        old_key = next(key for key, value in LEGACY_TERMS.items() if value == 'parameters')
        with self.assertRaisesRegex(ValueError, 'Duplicate field'):
            normalize_legacy({old_key: {}, 'parameters': {}})

    def test_selection_request_uses_english_schema_and_actions(self):
        model = Model(tiny())
        checkpoint = {'validation': {'objective': 70}, 'trigger': {'round': 1}, 'history': []}
        request = build_request(model, checkpoint, action_catalog(model))
        self.assertEqual(request['schema_version'], '2.0')
        self.assertEqual(request['task'], 'Choose exactly one action to try to resume improvement.')
        self.assertTrue(all(action['axis'] in ('periods', 'cards') for action in request['actions']))

    def test_prepare_writes_english_filenames_and_hashed_protocol(self):
        model = Model(tiny())
        initial = model.solve(5)
        checkpoint = {
            'x': initial['x'], 'configuration': {'block': 2, 'gap': 0.001},
            'trigger': {'threshold': 0}, 'history': [], 'validation': model.check(initial['x']),
        }
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory) / 'pilot'
            with patch('generate_instances.generate', return_value=tiny()):
                with patch('conversation_pilot.relax_and_fix', return_value=initial):
                    with patch('conversation_pilot.detect', return_value=checkpoint):
                        with contextlib.redirect_stdout(io.StringIO()):
                            prepare(folder)
            self.assertEqual({p.name for p in folder.iterdir()}, {
                'instance.json', 'initial_rf.json', 'checkpoint.json', 'request.json', 'protocol.json'})
            loaded_model, loaded, protocol = _load_checkpoint(folder)
            self.assertTrue(loaded_model.check(loaded['x'])['valid'])
            self.assertEqual(protocol['selection_mode'], 'conversation_mediated_model')

    def test_all_command_line_entry_points_support_english_help(self):
        scripts = [GENERATOR / 'generate_instances.py']
        scripts += [HEURISTICS / 'src' / name for name in (
            'solve.py', 'stagnation_pilot.py', 'conversation_pilot.py', 'larger_instances_experiment.py')]
        scripts += [HEURISTICS / 'results/conversation-pilot-seeds46-48' / name for name in (
            'prepare_batch.py', 'run_batch.py', 'report.py')]
        environment = {**os.environ, 'PYTHONPATH': os.pathsep.join((str(HEURISTICS / 'src'), str(GENERATOR))),
                       'PYTHONDONTWRITEBYTECODE': '1'}
        for script in scripts:
            with self.subTest(script=script.name):
                result = subprocess.run([sys.executable, '-B', str(script), '--help'],
                                        env=environment, capture_output=True, text=True, timeout=10)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('usage:', result.stdout)
                self.assertIn('show this help message and exit', result.stdout)

    def test_english_cli_generates_and_solves_without_overwriting(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            instance_path, output_path = folder / 'generated.json', folder / 'result.json'
            command = [sys.executable, '-B', str(GENERATOR / 'generate_instances.py'),
                       '--config', str(GENERATOR / 'configs/small.json'), '--seed', '42',
                       '--output', str(instance_path)]
            generated = subprocess.run(command, capture_output=True, text=True, timeout=10)
            self.assertEqual(generated.returncode, 0, generated.stderr)
            instance = json.loads(instance_path.read_text())
            self.assertEqual(instance['sets']['S'], ['STANDARD', 'EXPRESS', 'EMERGENCY'])
            original = instance_path.read_bytes()
            repeated = subprocess.run(command, capture_output=True, text=True, timeout=10)
            self.assertNotEqual(repeated.returncode, 0)
            self.assertIn('Error:', repeated.stderr)
            self.assertEqual(instance_path.read_bytes(), original)
            tiny_path = folder / 'tiny.json'
            tiny_path.write_text(json.dumps(tiny()))
            solved = subprocess.run([
                sys.executable, '-B', str(HEURISTICS / 'src/solve.py'), str(tiny_path),
                '--output', str(output_path), '--axis', 'periods', '--rf-time', '2', '--fo-time', '2',
                '--direct-time', '2', '--rf-block', '1', '--fo-block', '1', '--passes', '2',
            ], capture_output=True, text=True, timeout=10)
            self.assertEqual(solved.returncode, 0, solved.stderr)
            report = json.loads(output_path.read_text())
            self.assertEqual(report['relax_and_fix']['status'], 'feasible')
            self.assertEqual(report['direct']['status'], 'optimal_within_tolerance')
            self.assertEqual(report['configuration']['axis'], 'periods')
            solution = restore_solution(Model(tiny()), report['direct']['solution'])
            self.assertTrue(Model(tiny()).check(solution)['valid'])
