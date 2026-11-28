"""Integrated operational model; source ambiguities are resolved in the README."""
from collections import defaultdict
from legacy import normalize_legacy
import time
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix


class Model:
    def __init__(self, instance):
        if 'parameters' not in instance:
            instance = normalize_legacy(instance)
        self.instance = instance
        p, sets = instance['parameters'], instance['sets']
        if p['initial_inventory'] != 0:
            raise ValueError('This version supports zero initial inventory only.')
        prod = {(d['c'], d['g']): d for d in p['production']}
        caps = {d['g']: d['Cap'] for d in p['capacity']}
        revenue = {(d['c'], d['s']): d['R'] for d in p['revenue']}
        flows = self._build_variables(p, sets, prod, caps, revenue)
        self._build_constraints(p, sets, prod, caps, flows)

    def _build_variables(self, p, sets, prod, caps, revenue):
        self.keys, self.index, self.binary = [], {}, set()
        costs, upper, integers = [], [], []

        def var(key, cost=0, ub=np.inf, integer=True, binary=False):
            j = len(self.keys)
            self.keys.append(key)
            self.index[key] = j
            costs.append(cost)
            upper.append(ub)
            integers.append(int(integer))
            if binary:
                self.binary.add(j)
            return j

        self._production_variables(var, sets, prod, caps)
        self._operator_variables(var, sets)
        flows = self._delivery_variables(var, p, sets, prod, revenue)
        self.c = np.array(costs)
        self.ub = np.array(upper)
        self.integrality = np.array(integers)
        return flows

    @staticmethod
    def _production_variables(var, sets, prod, caps):
        for (c, g), row in prod.items():
            for t in sets['T']:
                var(('x', c, g, t), row['P'], caps[g])
                var(('I', c, g, t), row['H'])
                var(('y', c, g, t), ub=1, binary=True)

    @staticmethod
    def _operator_variables(var, sets):
        for o in sets['O']:
            for m in sets['M']:
                for t in sets['T']:
                    var(('l', o, m, t), ub=1, binary=True)

    @staticmethod
    def _delivery_variables(var, p, sets, prod, revenue):
        deliveries, outgoing, carrier, punctual = [defaultdict(list) for _ in range(4)]
        for d in p['demand']:
            c, m, u = d['c'], d['m'], d['t']
            for s in sets['S']:
                var(('v', c, m, s, u), -revenue[c,s], d['D'])
            for arc in p['distribution']:
                g, o, s = arc['g'], arc['o'], arc['s']
                if arc['m'] != m or (c,g) not in prod:
                    continue
                for t in sets['T']:
                    if not u <= t <= u + p['r'][c]:
                        continue
                    key = ('a', c, g, m, o, s, t, u)
                    j = var(key, arc['W'] + (t-u)*revenue[c,s]*p['Z'], d['D'], integer=False)
                    deliveries[c,m,s,u].append(j)
                    outgoing[c,g,t].append(j)
                    carrier[o,m,t].append(j)
                    if t == u:
                        punctual[c,m,u].append(j)
        return deliveries, outgoing, carrier, punctual

    def _build_constraints(self, p, sets, prod, caps, flows):
        deliveries, outgoing, carrier, punctual = flows
        rr, cc, vv, lows, highs = [], [], [], [], []

        def constraint(terms, lo=-np.inf, hi=np.inf):
            row = len(lows)
            for j, value in terms:
                rr.append(row)
                cc.append(j)
                vv.append(value)
            lows.append(lo)
            highs.append(hi)

        self._capacity_constraints(constraint, sets, prod, caps)
        self._inventory_constraints(constraint, sets, prod, caps, outgoing)
        self._demand_constraints(constraint, p, sets, deliveries, punctual)
        self._operator_constraints(constraint, p, sets, carrier)
        self.A = coo_matrix((vv, (rr, cc)), shape=(len(lows), len(self.keys))).tocsc()
        self.lo, self.hi = np.array(lows), np.array(highs)

    def _capacity_constraints(self, constraint, sets, prod, caps):
        ix = self.index
        for g in sets['G']:
            for t in sets['T']:
                constraint([(ix['x',c,g,t],1) for c,gg in prod if gg == g], hi=caps[g])

    def _inventory_constraints(self, constraint, sets, prod, caps, outgoing):
        ix = self.index
        for (c,g), row in prod.items():
            for k,t in enumerate(sets['T']):
                x, y, inv = (ix[name,c,g,t] for name in ('x','y','I'))
                constraint([(x,1),(y,-caps[g])], hi=0)
                constraint([(x,1),(y,-row['E'])], lo=0)
                balance = [(inv,1),(x,-1)] + [(j,1) for j in outgoing[c,g,t]]
                if k:
                    balance.append((ix['I',c,g,sets['T'][k-1]],-1))
                constraint(balance, 0, 0)

    def _demand_constraints(self, constraint, p, sets, deliveries, punctual):
        ix = self.index
        for d in p['demand']:
            c,m,u = d['c'],d['m'],d['t']
            vs = [(ix['v',c,m,s,u],1) for s in sets['S']]
            constraint(vs, d['Q'], d['D'])
            for s in sets['S']:
                constraint([(j,1) for j in deliveries[c,m,s,u]] + [(ix['v',c,m,s,u],-1)],0,0)
            constraint([(j,1) for j in punctual[c,m,u]] + [(j,-p['K']) for j,_ in vs],lo=0)

    def _operator_constraints(self, constraint, p, sets, carrier):
        ix = self.index
        for m in sets['M']:
            for t in sets['T']:
                constraint([(ix['l',o,m,t],1) for o in sets['O']],lo=p['F'][m])
                # Upper bound for all demand cohorts eligible on this day.
                big = sum(d['D'] for d in p['demand'] if d['m']==m and d['t']<=t<=d['t']+p['r'][d['c']])
                for o in sets['O']:
                    flow = [(j,1) for j in carrier[o,m,t]]
                    lam = ix['l',o,m,t]
                    constraint(flow+[(lam,-p['VO'][m])],lo=0)
                    constraint(flow+[(lam,-big)],hi=0)

    def solve(self, seconds, fixed=None, relaxed=(), gap=0.001):
        start = time.monotonic()
        if seconds <= 0:
            return {'status': 'no_time', 'x': None, 'seconds': 0}
        lb, ub = np.zeros(len(self.keys)), self.ub.copy()
        for j,value in (fixed or {}).items():
            lb[j] = ub[j] = value
        integrality = self.integrality.copy()
        for j in relaxed:
            integrality[j] = 0
        result = milp(self.c, integrality=integrality, bounds=Bounds(lb,ub),
                      constraints=LinearConstraint(self.A,self.lo,self.hi),
                      options={'time_limit':float(seconds),'mip_rel_gap':gap})
        x = result.x
        # The candidate must satisfy this subproblem's bounds and relaxations.
        if x is not None and not self._valid_subproblem_candidate(x, lb, ub, integrality):
            x = None
        bound = getattr(result,'mip_dual_bound',None)
        return {'status': ['optimal_within_tolerance','limit','infeasible','unbounded','error'][result.status],
                'x':x,'objective':float(-self.c@x) if x is not None else None,
                'upper_bound_subproblem': -float(bound) if bound is not None and np.isfinite(bound) else None,
                'seconds':time.monotonic()-start, 'message':result.message}

    def _valid_subproblem_candidate(self, x, lower, upper, integrality):
        tolerance = 1e-5
        activity = self.A @ x
        integer_values = x[integrality == 1]
        finite = np.isfinite(x).all()
        within_bounds = np.all(x >= lower - tolerance) and np.all(x <= upper + tolerance)
        satisfies_constraints = (
            np.all(activity >= self.lo - tolerance) and np.all(activity <= self.hi + tolerance))
        integral = np.all(np.abs(integer_values - np.rint(integer_values)) <= tolerance)
        return finite and within_bounds and satisfies_constraints and integral

    def check(self, x):
        """Check domain rules independently of the solver matrix."""
        if x is None or len(x) != len(self.keys) or not np.isfinite(x).all():
            return {'valid': False, 'errors': ['missing, invalid, or non-finite vector']}
        values = dict(zip(self.keys, x))
        errors = []
        tolerance = 1e-5

        def require(condition, label):
            if not condition:
                errors.append(label)

        breakdown = dict(revenue=0.0, production=0.0, inventory=0.0, freight=0.0, delay=0.0)
        self._check_variable_domains(x, require, tolerance)
        shipped, ontime, outgoing, operator_flow = self._delivery_totals(
            values, breakdown, require)
        self._check_demand(values, shipped, ontime, breakdown, require, tolerance)
        self._check_production(values, outgoing, breakdown, require, tolerance)
        self._check_operators(values, operator_flow, require, tolerance)
        objective = breakdown['revenue'] - sum(
            value for name, value in breakdown.items() if name != 'revenue')
        require(abs(objective + self.c @ x) <= tolerance * max(1, abs(objective)), 'objective')
        return {'valid': not errors, 'errors': sorted(set(errors)),
                'objective': objective, 'breakdown': breakdown}

    def _check_variable_domains(self, x, require, tolerance):
        for index, key in enumerate(self.keys):
            value = x[index]
            require(value >= -tolerance, f'negative:{key}')
            if self.integrality[index]:
                require(abs(value - round(value)) <= tolerance, f'integrality:{key}')
            if index in self.binary:
                require(value <= 1 + tolerance, f'binary:{key}')

    def _delivery_totals(self, values, breakdown, require):
        p, sets = self.instance['parameters'], self.instance['sets']
        shipped, ontime, outgoing, operator_flow = [defaultdict(float) for _ in range(4)]
        freight = {(r['g'], r['m'], r['o'], r['s']): r['W'] for r in p['distribution']}
        revenue = {(r['c'], r['s']): r['R'] for r in p['revenue']}
        for key, value in values.items():
            if key[0] != 'a':
                continue
            _, card, plant, region, operator, service, day, due = key
            require(due <= day <= min(sets['T'][-1], due + p['r'][card]), 'window')
            shipped[card, region, service, due] += value
            outgoing[card, plant, day] += value
            operator_flow[operator, region, day] += value
            if day == due:
                ontime[card, region, due] += value
            breakdown['freight'] += value * freight[plant, region, operator, service]
            breakdown['delay'] += value * (day - due) * revenue[card, service] * p['Z']
        return shipped, ontime, outgoing, operator_flow

    def _check_demand(self, values, shipped, ontime, breakdown, require, tolerance):
        p, sets = self.instance['parameters'], self.instance['sets']
        revenue = {(r['c'], r['s']): r['R'] for r in p['revenue']}
        for demand in p['demand']:
            card, region, due = demand['c'], demand['m'], demand['t']
            accepted = 0
            for service in sets['S']:
                value = values['v', card, region, service, due]
                accepted += value
                delivered = shipped[card, region, service, due]
                require(abs(value - delivered) <= tolerance, 'delivery_by_service')
                breakdown['revenue'] += value * revenue[card, service]
            require(demand['Q'] - tolerance <= accepted <= demand['D'] + tolerance,
                    'demand_bounds')
            require(ontime[card, region, due] + tolerance >= p['K'] * accepted,
                    'service_level')

    def _check_production(self, values, outgoing, breakdown, require, tolerance):
        p, sets = self.instance['parameters'], self.instance['sets']
        capacity = {row['g']: row['Cap'] for row in p['capacity']}
        load = defaultdict(float)
        for row in p['production']:
            card, plant = row['c'], row['g']
            previous_inventory = 0
            for day in sets['T']:
                production, inventory, active = (
                    values[name, card, plant, day] for name in ('x', 'I', 'y'))
                load[plant, day] += production
                require(row['E'] * active - tolerance <= production
                        <= capacity[plant] * active + tolerance, 'lot_activation')
                balance = inventory - previous_inventory - production + outgoing[card, plant, day]
                require(abs(balance) <= tolerance, 'inventory')
                previous_inventory = inventory
                breakdown['production'] += production * row['P']
                breakdown['inventory'] += inventory * row['H']
        for (plant, day), quantity in load.items():
            require(quantity <= capacity[plant] + tolerance, 'capacity')

    def _check_operators(self, values, operator_flow, require, tolerance):
        p, sets = self.instance['parameters'], self.instance['sets']
        for region in sets['M']:
            for day in sets['T']:
                selected = 0
                for operator in sets['O']:
                    active = values['l', operator, region, day]
                    selected += active
                    flow = operator_flow[operator, region, day]
                    require(flow + tolerance >= p['VO'][region] * active, 'carrier_volume')
                    require(active > tolerance or flow <= tolerance, 'inactive_carrier')
                require(selected + tolerance >= p['F'][region], 'carrier_count')

    def partitions(self, axis, size):
        if size < 1:
            raise ValueError('block must be positive')
        dimension = {'periods': 'T', 'cards': 'C', 'plants': 'G'}[axis]
        entities = self.instance['sets'][dimension]
        groups = []
        for start in range(0, len(entities), size):
            block = set(entities[start:start + size])
            indices = set()
            for index in self.binary:
                key = self.keys[index]
                if axis == 'periods':
                    matches = key[-1] in block
                elif axis == 'cards':
                    matches = key[0] == 'y' and key[1] in block
                else:
                    matches = key[0] == 'y' and key[2] in block
                if matches:
                    indices.add(index)
            groups.append(indices)
        return groups
