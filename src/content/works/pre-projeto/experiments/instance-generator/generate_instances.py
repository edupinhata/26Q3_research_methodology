"""Exploratory synthetic generator; does not reproduce Pinto/Amaral private data."""
import argparse
import hashlib
import json
import math
import random
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class Config:
    plants: int = 3
    regions: int = 3
    cards: int = 3
    operators: int = 3
    periods: int = 5
    delay: int = 2
    minimum_fraction: float = 0.8
    service_level: float = 0.9
    daily_revenue_loss: float = 0.02
    capacity_ratio: float = 1.25
    production_density: float = 0.8
    route_density: float = 0.7
    minimum_carriers: int = 1
    minimum_carrier_volume: int = 1
    lot_fraction: float = 0.1
    demand_mean_min: float = 10.0
    demand_mean_max: float = 80.0
    demand_cv_min: float = 0.2
    demand_cv_max: float = 0.8
    revenue_multipliers: tuple = (1.0, 1.07, 1.18)
    freight_multipliers: tuple = (1.0, 1.6, 2.5)

    def validate(self):
        for key in ('plants', 'regions', 'cards', 'operators', 'periods'):
            value = getattr(self, key)
            if type(value) is not int or value < 1:
                raise ValueError(f'{key} must be a positive integer')
        if type(self.delay) is not int or self.delay < 0:
            raise ValueError('delay must be a nonnegative integer')
        for key in ('minimum_fraction', 'service_level', 'production_density',
                    'route_density', 'lot_fraction'):
            if not math.isfinite(getattr(self, key)) or not 0 <= getattr(self, key) <= 1:
                raise ValueError(f'{key} must be between 0 and 1')
        if type(self.minimum_carriers) is not int or not 1 <= self.minimum_carriers <= self.operators:
            raise ValueError('minimum_carriers must be between 1 and operators')
        if type(self.minimum_carrier_volume) is not int or self.minimum_carrier_volume < 0:
            raise ValueError('minimum_carrier_volume must be a nonnegative integer')
        for key in ('capacity_ratio', 'daily_revenue_loss', 'demand_mean_min',
                    'demand_mean_max', 'demand_cv_min', 'demand_cv_max'):
            if not math.isfinite(getattr(self, key)) or getattr(self, key) < 0:
                raise ValueError(f'{key} must be finite and nonnegative')
        if self.capacity_ratio == 0 or self.demand_mean_min > self.demand_mean_max or self.demand_cv_min > self.demand_cv_max:
            raise ValueError('invalid ranges or capacity')
        if self.daily_revenue_loss * self.delay > 1:
            raise ValueError('cumulative loss at the maximum delay cannot exceed 100%')
        for key in ('revenue_multipliers', 'freight_multipliers'):
            values = getattr(self, key)
            if len(values) != 3 or any(not math.isfinite(v) or v <= 0 for v in values):
                raise ValueError(f'{key}: provide three finite positive values')


# Version 1 stream identifiers are fixed bytes to preserve seeded experiments.
_STREAM_IDS = {
    'demand': b'demanda', 'network': b'rede', 'costs': b'custos',
    'revenues': b'receitas', 'capacities': b'capacidades',
}


def random_stream(seed, name):
    # Separate streams prevent parameter changes from resampling demand.
    stream_id = _STREAM_IDS[name]
    digest = hashlib.sha256(b'cartoes-v1:' + str(seed).encode() + b':' + stream_id).digest()
    return random.Random(int.from_bytes(digest, 'big'))


def generate(config=Config(), seed=42):
    config.validate()
    if type(seed) is not int:
        raise ValueError('seed must be an integer')
    ids = _generate_sets(config)
    demands, profiles = _generate_demand(config, seed, ids)
    eligible, routes = _generate_network(config, seed, ids)
    production, distribution = _generate_costs(config, seed, ids, demands, eligible, routes)
    revenues = _generate_revenues(config, seed, ids)
    capacities = _generate_capacities(config, seed, ids, demands)
    result = _assemble_instance(config, seed, ids, demands, profiles,
                              production, distribution, revenues, capacities)
    result['diagnostics'] = diagnose(result)
    return result


def _generate_sets(c):
    ids = {name: [f'{prefix}{i+1}' for i in range(n)] for name, prefix, n in (
        ('C', 'C', c.cards), ('G', 'G', c.plants), ('M', 'M', c.regions),
        ('O', 'O', c.operators))}
    ids['S'] = ['STANDARD', 'EXPRESS', 'EMERGENCY']
    ids['T'] = list(range(1, c.periods+1))
    return ids


def _generate_demand(c, seed, ids):
    demand_rng = random_stream(seed, 'demand')
    demands, profiles = [], []
    for card in ids['C']:
        for region in ids['M']:
            mu = demand_rng.uniform(c.demand_mean_min, c.demand_mean_max)
            sigma = mu * demand_rng.uniform(c.demand_cv_min, c.demand_cv_max)
            profiles.append({'c': card, 'm': region, 'mu': mu, 'sigma': sigma})
            for t in ids['T']:
                raw = max(0.0, demand_rng.gauss(mu, sigma))
                maximum = math.floor(raw + 0.5)
                demands.append({'c': card, 'm': region, 't': t,
                                'D': maximum, 'Q': math.ceil(c.minimum_fraction * maximum)})
    return demands, profiles


def _generate_network(c, seed, ids):
    """Sample the network and repair coverage without certifying feasibility."""
    rng = random_stream(seed, 'network')
    eligible = {(card, g) for card in ids['C'] for g in ids['G']
                if rng.random() < c.production_density}
    for card in ids['C']:
        if not any(cc == card for cc, _ in eligible):
            eligible.add((card, rng.choice(ids['G'])))
    routes = {(g, m, o) for g in ids['G'] for m in ids['M'] for o in ids['O']
              if rng.random() < c.route_density}
    # Explicit coverage repair, not a feasibility certificate.
    for m in ids['M']:
        required = rng.sample(ids['O'], c.minimum_carriers)
        for card in ids['C']:
            plants = sorted(g for cc, g in eligible if cc == card)
            for o in required:
                if not any((g, m, o) in routes for g in plants):
                    routes.add((rng.choice(plants), m, o))
    return eligible, routes


def _generate_costs(c, seed, ids, demands, eligible, routes):
    """Preserve the shared random stream sequence for production and freight."""
    rng = random_stream(seed, 'costs')
    production = []
    for card, g in sorted(eligible):
        mean_total = sum(d['D'] for d in demands if d['c'] == card) / c.periods
        production.append({'c': card, 'g': g, 'P': round(rng.uniform(3, 10), 2),
                           'H': round(rng.uniform(0.2, 1), 2),
                           'E': max(1, math.ceil(c.lot_fraction * mean_total))})
    distribution = []
    for g, m, o in sorted(routes):
        base = rng.uniform(3, 8)
        for s, factor in zip(ids['S'], c.freight_multipliers):
            distribution.append({'g': g, 'm': m, 'o': o, 's': s,
                                 'W': round(base * factor, 2)})
    return production, distribution


def _generate_revenues(c, seed, ids):
    rng = random_stream(seed, 'revenues')
    revenues = []
    for card in ids['C']:
        base = rng.uniform(38.5, 55)
        revenues.extend({'c': card, 's': s, 'R': round(base * factor, 2)}
                        for s, factor in zip(ids['S'], c.revenue_multipliers))
    return revenues


def _generate_capacities(c, seed, ids, demands):
    rng = random_stream(seed, 'capacities')
    weights = [rng.uniform(0.8, 1.2) for _ in ids['G']]
    target = sum(d['D'] for d in demands) / c.periods * c.capacity_ratio
    capacities = [{'g': g, 'Cap': max(1, math.ceil(target*w/sum(weights)))}
                  for g, w in zip(ids['G'], weights)]
    return capacities


def _assemble_instance(c, seed, ids, demands, profiles,
                     production, distribution, revenues, capacities):
    result = {'schema_version': '2.0', 'generator_version': '0.2.0', 'seed': seed,
              'nature': 'exploratory_synthetic_not_replication', 'config': asdict(c),
              'sets': ids, 'synthetic_demand_profile': profiles,
              'parameters': {'demand': demands, 'production': production,
                  'distribution': distribution, 'revenue': revenues,
                  'capacity': capacities, 'r': {card: c.delay for card in ids['C']},
                  'F': {m: c.minimum_carriers for m in ids['M']},
                  'VO': {m: c.minimum_carrier_volume for m in ids['M']},
                  'K': c.service_level, 'Z': c.daily_revenue_loss,
                  'initial_inventory': 0, 'flow_big_m': sum(d['D'] for d in demands)},
              'conventions': {'currency': 'BRL', 'period': 'day',
                  'delivery_window': 'demand_day <= delivery_day <= min(T, demand_day+r[c])',
                  'early_delivery': False, 'explicit_lead_time': False,
                  'missing_arc': 'forbidden', 'missing_production_pair': 'forbidden'}}
    return result


def diagnose(instance):
    """Necessary, partial checks; never certify full feasibility."""
    p = instance['parameters']
    warnings = []
    cap = sum(row['Cap'] for row in p['capacity'])
    prefix = 0
    for t in instance['sets']['T']:
        rows = [d for d in p['demand'] if d['t'] == t]
        prefix += sum(math.ceil(p['K']*d['Q']) for d in rows)
        if prefix > t*cap:
            warnings.append(f'By day {t}, cumulative capacity is insufficient for Q at service level K.')
        for m in instance['sets']['M']:
            available = sum(d['D'] for d in p['demand'] if d['m'] == m and
                            d['t'] <= t <= d['t']+p['r'][d['c']])
            if available < p['F'][m]*p['VO'][m]:
                warnings.append(f'{m}, day {t}: eligible demand is insufficient for F * VO.')
    if sum(d['Q'] for d in p['demand']) > cap*len(instance['sets']['T']):
        warnings.append('Total minimum demand exceeds capacity over the planning horizon.')
    for row in p['production']:
        capacity = next(x['Cap'] for x in p['capacity'] if x['g'] == row['g'])
        if row['E'] > capacity:
            warnings.append(f"Lot for {row['c']} at {row['g']} exceeds daily capacity.")
    return {'feasibility': 'not_certified', 'necessary_non_exhaustive_warnings': warnings,
            'total_demand': sum(d['D'] for d in p['demand']),
            'total_minimum_demand': sum(d['Q'] for d in p['demand']),
            'total_daily_capacity': cap}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, help='JSON with Config fields; omitted fields use defaults')
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        config = Config(**json.loads(args.config.read_text()) if args.config else {})
        result = generate(config, args.seed)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open('x', encoding='utf-8') as output:
            json.dump(result, output, ensure_ascii=False, indent=2, allow_nan=False)
            output.write('\n')
    except (ValueError, TypeError, OSError) as error:
        parser.exit(2, f'Error: {error}\n')
    print(json.dumps(result['diagnostics'], ensure_ascii=False))


if __name__ == '__main__':
    main()
