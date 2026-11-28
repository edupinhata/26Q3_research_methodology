"""Initial scaling experiment: four instances without feasibility-based selection."""
import argparse
import json
import sys
from pathlib import Path

from solve import run


def _summarize(name, result):
    row = {
        'instance': name, 'variables': result['model']['variables'],
        'constraints': result['model']['constraints'],
        'build_seconds': result['model']['build_seconds'],
    }
    for method in ('relax_and_fix', 'fix_and_optimize', 'direct'):
        outcome = result[method]
        validation = outcome.get('validation', {})
        row[method] = {
            'status': outcome['status'], 'valid': validation.get('valid', False),
            'objective': validation.get('objective'), 'seconds': outcome.get('seconds'),
            'global_upper_bound': (
                outcome.get('upper_bound_subproblem') if method == 'direct' else None),
        }
    return row


def _run_case(folder, name, instance):
    path = folder / (name + '.json')
    path.write_text(json.dumps(instance, ensure_ascii=False, indent=2))
    result = run(path, rf_seconds=10, fo_seconds=10, rf_block=3, fo_block=5, direct_seconds=20)
    (folder / (name + '_result.json')).write_text(
        json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    return _summarize(name, result)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--generator', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Destination already exists.')
    sys.path.insert(0, str(args.generator))
    from generate_instances import Config, generate

    args.output.mkdir(parents=True)
    summary = []
    for size in (6, 8):
        for seed in (42, 43):
            config = Config(plants=4, regions=size, cards=size, operators=3, periods=10, delay=2)
            instance = generate(config, seed)
            name = f'g4_m{size}_c{size}_o3_t10_r2_seed{seed}'
            row = _run_case(args.output, name, instance)
            summary.append(row)
            (args.output / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2))
            print(json.dumps(row, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
