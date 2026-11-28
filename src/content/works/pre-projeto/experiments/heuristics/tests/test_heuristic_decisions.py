import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import numpy as np

from heuristics import fix_and_optimize, relax_and_fix
from model import Model
from stagnation import base_actions, action_catalog, detect, choose, recover
from test_solver import tiny


class PartitionTests(unittest.TestCase):
    def setUp(self):
        self.model = Mock()
        self.model.c = np.array([-1., -1., -1.])
        self.model.partitions.return_value = [{0}, {1}, {2}]
        self.model.check.side_effect = lambda x: {
            'valid': x is not None and np.all(x == np.rint(x))}

    def test_relaxation_fixes_current_and_preserves_best_feasible(self):
        attempts = []
        candidates = iter(([1, 0.5, 1], [1, 1, 1], [1, 1, 0]))

        def solve(seconds, fixed, future, gap):
            attempts.append((seconds, dict(fixed), set(future), gap))
            return {'x': np.array(next(candidates))}

        self.model.solve.side_effect = solve
        result = relax_and_fix(self.model, seconds=9, gap=0)
        self.assertEqual(attempts, [(3, {}, {1, 2}, 0), (3, {0: 1}, {2}, 0),
                                    (3, {0: 1, 1: 1}, set(), 0)])
        np.testing.assert_array_equal(result['x'], [1, 1, 1])

    def test_unproductive_pass_keeps_initial_and_stops(self):
        initial = np.array([1, 1, 0])
        self.model.solve.side_effect = [{'x': None}, {'x': np.array([1, 1, 0.5])},
                                       {'x': initial.copy()}]
        result = fix_and_optimize(self.model, initial, passes=3)
        self.assertEqual([h['accepted'] for h in result['history']], [False] * 3)
        self.assertEqual([h['pass'] for h in result['history']], [1] * 3)
        np.testing.assert_array_equal(result['x'], initial)
        self.assertFalse(np.shares_memory(result['x'], initial))

    def test_expired_budget_preserves_incumbent(self):
        initial = np.ones(3)
        for method, args in [(relax_and_fix, ()), (fix_and_optimize, (initial,))]:
            with self.subTest(method=method.__name__), patch('heuristics.time.monotonic', side_effect=[0, 2, 2]):
                result = method(self.model, *args, seconds=1)
                self.assertEqual(result['history'], [])
                self.assertEqual(result['validation']['valid'], method == fix_and_optimize)
                self.model.solve.assert_not_called()

    def test_invalid_budgets_and_pass_count(self):
        for seconds in (0, -1, float('inf'), float('nan')):
            with self.subTest(seconds=seconds), self.assertRaisesRegex(ValueError, 'Budget'):
                relax_and_fix(self.model, seconds)
        with self.assertRaisesRegex(ValueError, 'passes'):
            fix_and_optimize(self.model, np.ones(3), passes=0)


class StagnationDecisions(unittest.TestCase):
    def setUp(self):
        self.model = Model(tiny())
        self.initial = self.model.solve(5)['x']

    def test_invalid_detection_parameters(self):
        for kwargs, message in [({'seconds': 0}, 'time'), ({'per_solve': float('nan')}, 'time'),
                                ({'max_rounds': 0}, 'criterion'), ({'abs_tol': -1}, 'criterion'),
                                ({'rel_tol': -1}, 'criterion')]:
            with self.subTest(kwargs=kwargs), self.assertRaisesRegex(ValueError, message):
                detect(self.model, self.initial, **kwargs)
        with self.assertRaisesRegex(ValueError, 'Infeasible initial solution'):
            detect(self.model, None)

    def test_base_uses_disjoint_windows_and_catalog_has_overlaps(self):
        self.model.instance['sets']['T'] = [1, 2, 3]
        self.assertEqual([a['entities'] for a in base_actions(self.model, 2)], [[1, 2], [3]])
        windows = [a['entities'] for a in action_catalog(self.model, 2) if a['axis'] == 'periods']
        self.assertEqual(windows, [[1, 2], [2, 3], [1, 2, 3]])
        for size in (False, 0, 1.5):
            with self.subTest(size=size), self.assertRaisesRegex(ValueError, 'block'):
                action_catalog(self.model, size)

    def test_policy_uses_gain_per_second_before_novelty(self):
        actions = action_catalog(self.model, 1)
        records = [{'action_id': 'cards_1_1', 'axis': 'cards', 'gain': 3, 'seconds': 1}]
        request = {'actions': actions, 'history': records}
        self.assertEqual(choose('adaptive', request), {'action_id': 'cards_1_1'})
        with self.assertRaisesRegex(ValueError, 'policy'):
            choose('unknown', request)

    def test_recovery_requires_stagnation_and_valid_solution(self):
        with self.assertRaisesRegex(ValueError, 'stagnation'):
            recover(self.model, {'trigger': None}, 'random')
        with self.assertRaisesRegex(ValueError, 'checkpoint'):
            recover(self.model, {'trigger': {'round': 1}, 'x': np.array([np.nan])}, 'random')

    def test_improving_final_round_stops_without_stagnation(self):
        initial = self.initial.copy()
        for key in [('x', 'C1', 'G1', 1), ('I', 'C1', 'G1', 1), ('I', 'C1', 'G1', 2)]:
            initial[self.model.index[key]] += 1
        result = detect(self.model, initial, max_rounds=1)
        self.assertIsNone(result['trigger'])
        self.assertEqual(result['status'], 'max_rounds')
        self.assertGreater(result['history'][0]['gain'], 0)

    def test_intervention_gain_is_distinct_from_total_gain(self):
        initial = self.initial.copy()
        for key in [('x', 'C1', 'G1', 1), ('I', 'C1', 'G1', 1), ('I', 'C1', 'G1', 2)]:
            initial[self.model.index[key]] += 1
        checkpoint = {'trigger': {'threshold': 0}, 'x': initial, 'history': [],
                      'validation': self.model.check(initial), 'configuration': {'block': 2, 'gap': 0}}
        for policy, phase in [('adaptive', 'intervention'), ('no_intervention', 'continuation')]:
            clock = Mock()
            clock.monotonic.side_effect = range(20)
            with self.subTest(policy=policy), patch('stagnation.time', clock):
                result = recover(self.model, checkpoint, policy, seconds=8)
                self.assertEqual(result['history'][0]['phase'], phase)
                self.assertAlmostEqual(result['intervention_gain'], 4 if phase == 'intervention' else 0)
                self.assertAlmostEqual(result['total_gain'], 4)
                self.assertTrue(result['recovered'])
                np.testing.assert_array_equal(checkpoint['x'], initial)

    def test_selection_counts_against_budget_even_on_failure(self):
        checkpoint = detect(self.model, self.initial)
        for selector, error in [('no_intervention', None), (lambda _: {}, 'only action_id'),
                                ('adaptive', None), (Mock(side_effect=RuntimeError('failed')), 'failed')]:
            with self.subTest(selector=selector), patch('stagnation.time.monotonic',
                                                        side_effect=[0, 0, 2, 2, 2, 2]):
                result = recover(self.model, checkpoint, selector, seconds=1)
                self.assertEqual(result['selection_seconds'], 2)
                self.assertEqual(result['history'], [])
                self.assertEqual(result['total_gain'], 0)
                if error:
                    self.assertIn(error, result['selection_error'])
                else:
                    self.assertIsNone(result['selection_error'])


class ModelEdgeCases(unittest.TestCase):
    def test_nonzero_initial_inventory(self):
        instance = tiny()
        instance['parameters']['initial_inventory'] = 1
        with self.assertRaisesRegex(ValueError, 'initial inventory'):
            Model(instance)

    def test_route_without_production_is_skipped(self):
        instance = tiny()
        params = instance['parameters']
        instance['sets']['G'].append('G2')
        params['capacity'].append({'g': 'G2', 'Cap': 10})
        params['distribution'].append(dict(params['distribution'][0], g='G2'))
        model = Model(instance)
        self.assertFalse(any(k[0] == 'a' and k[2] == 'G2' for k in model.keys))
        self.assertEqual(model.solve(0), {'status': 'no_time', 'x': None, 'seconds': 0})

    def test_solver_discards_candidate_violating_fixed_bounds(self):
        model = Model(tiny())
        x = model.solve(5)['x']
        index = next(iter(model.binary))
        response = SimpleNamespace(x=x, status=1, message='limit', mip_dual_bound=np.inf)
        with patch('model.milp', return_value=response):
            result = model.solve(5, fixed={index: 1 - x[index]})
        self.assertIsNone(result['x'])
        self.assertIsNone(result['objective'])
        self.assertIsNone(result['upper_bound_subproblem'])
