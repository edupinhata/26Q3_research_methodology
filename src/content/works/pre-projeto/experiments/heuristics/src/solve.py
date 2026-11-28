"""CLI for direct solving or RF followed by FO, with verifiable exports."""
import argparse
import hashlib
import json
import platform
import time
from pathlib import Path

import numpy as np
import scipy

from model import Model
from legacy import normalize_legacy
from heuristics import relax_and_fix, fix_and_optimize


def export(model, result):
    solution = result.get('x')
    output = {key: value for key, value in result.items() if key != 'x'}
    output['solution'] = None
    if solution is not None:
        output['solution'] = [
            {'key': list(key), 'value': float(value)}
            for key, value in zip(model.keys, solution) if abs(value) > 1e-9
        ]
    return output


def restore_solution(model, rows):
    """Restore the full vector from exported nonzero variables."""
    solution = np.zeros(len(model.keys))
    for row in normalize_legacy(rows):
        solution[model.index[tuple(row['key'])]] = row['value']
    return solution


def _run_heuristics(model, rf_seconds, fo_seconds, axis, rf_block, fo_block, passes):
    initial = relax_and_fix(model, rf_seconds, axis, rf_block)
    output = {'relax_and_fix': export(model, initial)}
    if initial['x'] is None:
        output['fix_and_optimize'] = {'status': 'skipped_no_feasible_initial_solution'}
    else:
        improved = fix_and_optimize(model, initial['x'], fo_seconds, axis, fo_block, passes)
        output['fix_and_optimize'] = export(model, improved)
    return output


def run(path, rf_seconds=10, fo_seconds=10, axis='periods', rf_block=3,
             fo_block=5, direct_seconds=0, passes=1):
    start = time.monotonic()
    raw = Path(path).read_bytes()
    instance = json.loads(raw)
    build_start = time.monotonic()
    model = Model(instance)
    output = {
        'instance': Path(path).name,
        'sha256': hashlib.sha256(raw).hexdigest(),
        'implementation': '0.2.0',
        'python': platform.python_version(),
        'scipy': scipy.__version__,
        'solver': 'HiGHS via scipy.optimize.milp',
        'configuration': dict(
            rf_seconds=rf_seconds, fo_seconds=fo_seconds, axis=axis,
            rf_block=rf_block, fo_block=fo_block, passes=passes,
            direct_seconds=direct_seconds, mip_rel_gap=0.001),
        'model': {
            'variables': len(model.keys), 'constraints': model.A.shape[0],
            'binary_variables': len(model.binary),
            'build_seconds': time.monotonic() - build_start,
        },
    }
    output.update(_run_heuristics(model, rf_seconds, fo_seconds, axis, rf_block, fo_block, passes))
    if direct_seconds > 0:
        result = model.solve(direct_seconds)
        result['validation'] = model.check(result['x'])
        output['direct'] = export(model, result)
    output['total_seconds'] = time.monotonic() - start
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('instance', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--rf-time', type=float, default=10)
    parser.add_argument('--fo-time', type=float, default=10)
    parser.add_argument('--direct-time', type=float, default=0)
    parser.add_argument('--axis', choices=['periods', 'cards', 'plants'], default='periods')
    parser.add_argument('--rf-block', type=int, default=3)
    parser.add_argument('--fo-block', type=int, default=5)
    parser.add_argument('--passes', type=int, default=1)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Output file already exists.')
    result = run(
        args.instance, rf_seconds=args.rf_time, fo_seconds=args.fo_time,
        axis=args.axis, rf_block=args.rf_block, fo_block=args.fo_block,
        direct_seconds=args.direct_time, passes=args.passes)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as output:
        json.dump(result, output, ensure_ascii=False, indent=2, allow_nan=False)
    for method in ('relax_and_fix', 'fix_and_optimize', 'direct'):
        if method in result:
            record = result[method]
            print(method, record['status'], record.get('validation', {}).get('objective'))


if __name__ == '__main__':
    main()
