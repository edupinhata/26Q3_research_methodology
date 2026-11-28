"""Iterative FO with a single intervention and a restricted action selection interface."""
import math
import random
import time

from heuristics import fixed_values, objective


def _validate_block(block):
    if type(block) is not int or block < 1:
        raise ValueError('block must be a positive integer')


def _period_action(model, periods):
    free = sorted(j for j in model.binary if model.keys[j][-1] in periods)
    return {'id': f'periods_{periods[0]}_{periods[-1]}', 'axis': 'periods',
            'entities': periods, 'free': free}


def _card_actions(model, block):
    cards = model.instance['sets']['C']
    for start in range(0, len(cards), block):
        window = cards[start:start + block]
        free = sorted(j for j in model.binary if model.keys[j][0] == 'l' or
                        (model.keys[j][0] == 'y' and model.keys[j][1] in window))
        yield {'id': f'cards_{start + 1}_{start + len(window)}', 'axis': 'cards',
               'entities': window, 'free': free}


def action_catalog(model, block=2):
    _validate_block(block)
    periods = model.instance['sets']['T']
    sizes = {min(block, len(periods)), min(block + 1, len(periods))}
    actions = [_period_action(model, periods[start:start + size])
             for size in sorted(sizes)
             for start in range(len(periods) - size + 1)]
    return actions + list(_card_actions(model, block))


def base_actions(model, block):
    _validate_block(block)
    periods = model.instance['sets']['T']
    return [_period_action(model, periods[start:start + block])
            for start in range(0, len(periods), block)]


def attempt(model, incumbent, action, seconds, gap):
    before = objective(model, incumbent)
    fixed = fixed_values(incumbent, model.binary - set(action['free']))
    result = model.solve(seconds, fixed=fixed, gap=gap)
    candidate = result.pop('x')
    valid = candidate is not None and model.check(candidate)['valid']
    accepted = bool(valid and objective(model, candidate) > before + 1e-6)
    best = candidate.copy() if accepted else incumbent
    after = objective(model, best)
    return best, {'action_id': action['id'], 'axis': action['axis'],
                  'entities': action['entities'], 'objective_before': before,
                  'objective_after': after, 'gain': after - before,
                  'candidate_valid': bool(valid), 'accepted': accepted, **result}


def build_request(model, checkpoint, actions):
    return {'schema_version': '2.0', 'task': 'Choose exactly one action to try to resume improvement.',
            'response_schema': {'action_id': 'exact identifier from the catalog'},
            'objective': 'maximize revenue minus costs and delay losses',
            'current_objective': checkpoint['validation']['objective'],
            'trigger': checkpoint['trigger'], 'history': checkpoint['history'],
            'actions': [{k: v for k, v in a.items() if k != 'free'} |
                        {'free_binary_count': len(a['free'])} for a in actions]}


def _validate_times(seconds, per_solve):
    if any(not math.isfinite(value) or value <= 0 for value in (seconds, per_solve)):
        raise ValueError('Invalid time budget')


def _run_round(model, best, actions, start, seconds, per_solve, gap, **context):
    records = []
    for action in actions:
        remaining = seconds - (time.monotonic() - start)
        if remaining <= 0:
            break
        best, record = attempt(model, best, action, min(per_solve, remaining), gap)
        records.append({**context, **record})
    return best, records


def _stagnation_trigger(before, after, cycle, start, abs_tol, rel_tol):
    gain = after - before
    threshold = max(abs_tol, rel_tol * max(1, abs(before)))
    if gain <= threshold:
        return {'round': cycle, 'round_gain': gain, 'threshold': threshold,
                'criterion': 'one_complete_round_without_significant_improvement',
                'elapsed_seconds': time.monotonic() - start}
    return None


def _search_for_stagnation(model, best, groups, start, seconds, per_solve, max_rounds, abs_tol, rel_tol, gap):
    history = []
    trigger = None
    stop = 'max_rounds'
    for cycle in range(1, max_rounds + 1):
        before = objective(model, best)
        best, records = _run_round(
            model, best, groups, start, seconds, per_solve, gap, round=cycle)
        history.extend(records)
        if len(records) < len(groups):
            stop = 'time_limit'
            break
        trigger = _stagnation_trigger(before, objective(model, best), cycle, start, abs_tol, rel_tol)
        if trigger:
            stop = 'stagnation'
            break
    return best, history, trigger, stop


def detect(model, initial, seconds=15, per_solve=1, max_rounds=8,
             block=2, abs_tol=1e-6, rel_tol=1e-8, gap=0.001):
    _validate_times(seconds, per_solve)
    if max_rounds < 1 or abs_tol < 0 or rel_tol < 0:
        raise ValueError('Invalid criterion')
    if not model.check(initial)['valid']:
        raise ValueError('Infeasible initial solution')
    start = time.monotonic()
    best = initial.copy()
    groups = base_actions(model, block)
    best, history, trigger, stop = _search_for_stagnation(
        model, best, groups, start, seconds, per_solve, max_rounds, abs_tol, rel_tol, gap)
    return {'method': 'iterative_fo', 'x': best, 'status': stop, 'history': history,
            'trigger': trigger, 'seconds': time.monotonic() - start, 'validation': model.check(best),
            'configuration': dict(seconds=seconds, per_solve=per_solve, max_rounds=max_rounds,
                                  block=block, abs_tol=abs_tol, rel_tol=rel_tol, gap=gap)}


def choose(policy, request, seed=42):
    actions = request['actions']
    if policy == 'random':
        return {'action_id': random.Random(seed).choice(actions)['id']}
    if policy != 'adaptive':
        raise ValueError('Unknown policy')
    stats = {}
    seen = set()
    for record in request['history']:
        seen.add(record['action_id'])
        gain, seconds = stats.get(record['axis'], (0, 0))
        stats[record['axis']] = (gain + record['gain'], seconds + record['seconds'])

    def priority(action):
        gain, seconds = stats.get(action['axis'], (0, 0))
        return (gain / max(seconds, 1e-9), action['id'] not in seen,
                len(action['entities']), action['id'])

    return {'action_id': max(actions, key=priority)['id']}


def _select_intervention(selector, request, actions, seed):
    try:
        if selector == 'no_intervention':
            return None, None, None
        response = selector(request) if callable(selector) else choose(selector, request, seed)
        if not isinstance(response, dict) or set(response) != {'action_id'}:
            raise ValueError('Response must contain only action_id')
        chosen = next((a for a in actions if a['id'] == response['action_id']), None)
        if chosen is None:
            raise ValueError('Action is outside the catalog')
        return chosen, response, None
    except Exception as exc:
        return None, None, str(exc)


def _continue_search(model, best, groups, start, seconds, per_solve, gap):
    history = []
    cycle = 1
    while seconds - (time.monotonic() - start) > 0:
        best, records = _run_round(
            model, best, groups, start, seconds, per_solve, gap, phase='continuation', round=cycle)
        history.extend(records)
        cycle += 1
    return best, history


def recover(model, checkpoint, selector, seconds=5, per_solve=1, seed=42):
    """Selection counts toward the budget. The callback controls its transport timeout."""
    if not checkpoint['trigger']:
        raise ValueError('No stagnation was observed')
    _validate_times(seconds, per_solve)
    best = checkpoint['x'].copy()
    if not model.check(best)['valid']:
        raise ValueError('Infeasible checkpoint')
    start = time.monotonic()
    cfg = checkpoint['configuration']
    actions = action_catalog(model, cfg['block'])
    request = build_request(model, checkpoint, actions)
    selection_start = time.monotonic()
    chosen, response, error = _select_intervention(selector, request, actions, seed)
    selection_seconds = time.monotonic() - selection_start
    best, intervention = _run_round(
        model, best, [chosen] if chosen is not None else [], start, seconds, per_solve,
        cfg['gap'], phase='intervention')
    best, continuation = _continue_search(
        model, best, base_actions(model, cfg['block']), start, seconds, per_solve, cfg['gap'])
    gain = objective(model, best) - checkpoint['validation']['objective']
    return {'method': 'single_recovery', 'x': best, 'selection': response, 'selection_error': error,
            'selection_seconds': selection_seconds, 'seconds': time.monotonic() - start,
            'intervention_gain': intervention[0]['gain'] if intervention else 0.0,
            'total_gain': gain, 'recovered': bool(gain > checkpoint['trigger']['threshold']),
            'history': intervention + continuation, 'validation': model.check(best), 'request': request}
