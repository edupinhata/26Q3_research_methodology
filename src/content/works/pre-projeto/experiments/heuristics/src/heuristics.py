"""Relax-and-Fix and Fix-and-Optimize over binary variable partitions."""
import math
import time


def _budget(seconds):
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError('Budget must be positive and finite.')


def objective(model, solution):
    return float(-model.c @ solution)


def fixed_values(solution, indices):
    return {index: round(float(solution[index])) for index in indices}


def _best_feasible(model, incumbent, candidate, tolerance=0):
    if candidate is None or not model.check(candidate)['valid']:
        return incumbent
    if incumbent is None or objective(model, candidate) > objective(model, incumbent) + tolerance:
        return candidate.copy()
    return incumbent


def relax_and_fix(model, seconds=30, axis='periods', block=3, gap=0.001):
    _budget(seconds)
    start = time.monotonic()
    groups = model.partitions(axis, block)
    best, history = _solve_relaxed_partitions(model, groups, start, seconds, gap)
    return {'method': 'relax_and_fix', 'x': best, 'history': history,
            'status': 'feasible' if best is not None else 'no_feasible_solution',
            'seconds': time.monotonic() - start, 'validation': model.check(best)}


def _solve_relaxed_partitions(model, groups, start, seconds, gap):
    future = set().union(*groups)
    fixed = {}
    history = []
    best = None
    for partition, current in enumerate(groups, start=1):
        future -= current
        remaining = seconds - (time.monotonic() - start)
        if remaining <= 0:
            break
        result = model.solve(min(seconds / len(groups), remaining), fixed, future, gap)
        candidate = result.pop('x')
        history.append({'partition': partition, 'fixed_binary_count': len(fixed),
                        'relaxed_binary_count': len(future), **result})
        if candidate is None:
            break
        best = _best_feasible(model, best, candidate)
        fixed.update(fixed_values(candidate, current))
    return best, history


def _optimize_partition(model, incumbent, fixed_indices, seconds, gap):
    fixed = fixed_values(incumbent, fixed_indices)
    result = model.solve(seconds, fixed, gap=gap)
    best = _best_feasible(model, incumbent, result.pop('x'), tolerance=1e-6)
    return best, {'accepted': best is not incumbent,
                  'incumbent_objective': objective(model, best), **result}


def _optimization_pass(model, incumbent, groups, covered, start, seconds, passes, gap):
    records = []
    for partition, current in enumerate(groups, start=1):
        remaining = seconds - (time.monotonic() - start)
        if remaining <= 0:
            break
        budget = min(seconds / (len(groups) * passes), remaining)
        incumbent, record = _optimize_partition(model, incumbent, covered - current, budget, gap)
        records.append({'partition': partition, **record})
    return incumbent, records


def fix_and_optimize(model, initial, seconds=30, axis='periods', block=5,
                     passes=1, gap=0.001):
    _budget(seconds)
    if passes < 1:
        raise ValueError('passes must be positive')
    if not model.check(initial)['valid']:
        raise ValueError('Initial solution is infeasible.')
    start = time.monotonic()
    incumbent = initial.copy()
    groups = model.partitions(axis, block)
    covered = set().union(*groups)
    initial_objective = objective(model, incumbent)
    history = []
    for cycle in range(1, passes + 1):
        previous = incumbent
        incumbent, records = _optimization_pass(
            model, incumbent, groups, covered, start, seconds, passes, gap)
        history.extend({'pass': cycle, **record} for record in records)
        if incumbent is previous:
            break
    return {'method': 'fix_and_optimize', 'x': incumbent, 'status': 'feasible',
            'initial_objective': initial_objective, 'seconds': time.monotonic() - start,
            'history': history, 'validation': model.check(incumbent)}
