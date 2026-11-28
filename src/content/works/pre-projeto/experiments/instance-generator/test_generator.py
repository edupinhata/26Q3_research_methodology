import unittest
from dataclasses import replace
from generate_instances import Config, generate


class GeneratorTests(unittest.TestCase):
    def test_reproducibility(self):
        self.assertEqual(generate(seed=42), generate(seed=42))
        self.assertNotEqual(generate(seed=42)['parameters']['demand'],
                            generate(seed=43)['parameters']['demand'])

    def test_paired_comparison(self):
        a = generate()
        b = generate(replace(Config(), delay=0, service_level=0.5,
                         capacity_ratio=0.7, freight_multipliers=(1, 2, 4)))
        for key in ('demand', 'production', 'revenue'):
            self.assertEqual(a['parameters'][key], b['parameters'][key])

    def test_dimensions_bounds_and_coverage(self):
        for seed in range(20):
            cfg = Config(production_density=0, route_density=0,
                         minimum_carriers=2)
            i = generate(cfg, seed)
            p, sets = i['parameters'], i['sets']
            self.assertEqual(len(p['demand']), cfg.cards*cfg.regions*cfg.periods)
            self.assertTrue(all(type(d['D']) is int and 0 <= d['Q'] <= d['D'] for d in p['demand']))
            for c in sets['C']:
                plants = {x['g'] for x in p['production'] if x['c'] == c}
                for m in sets['M']:
                    operators = {x['o'] for x in p['distribution'] if x['g'] in plants and x['m'] == m}
                    self.assertGreaterEqual(len(operators), cfg.minimum_carriers)
            self.assertEqual(i['diagnostics']['feasibility'], 'not_certified')

    def test_capacity_warning(self):
        i = generate(Config(capacity_ratio=0.01))
        self.assertIn('Total minimum demand exceeds capacity over the planning horizon.',
                      i['diagnostics']['necessary_non_exhaustive_warnings'])

    def test_zero_demand(self):
        i = generate(Config(demand_mean_min=0, demand_mean_max=0))
        self.assertEqual(i['diagnostics']['total_demand'], 0)
        self.assertTrue(i['diagnostics']['necessary_non_exhaustive_warnings'])

    def test_invalid_configs(self):
        for args in ({'plants': 0}, {'delay': -1}, {'minimum_fraction': 1.1},
                     {'capacity_ratio': 0}, {'service_level': float('nan')},
                     {'minimum_carriers': 4}, {'freight_multipliers': [1, 2]},
                     {'delay': 100, 'daily_revenue_loss': 0.1}):
            with self.assertRaises(ValueError):
                generate(Config(**args))


if __name__ == '__main__':
    unittest.main()
