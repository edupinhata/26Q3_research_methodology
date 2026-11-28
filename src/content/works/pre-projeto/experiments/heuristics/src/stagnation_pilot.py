"""Paired pilot with shared checkpoints; no LLM calls at this stage."""
import argparse
import hashlib
import json
from pathlib import Path

from model import Model
from solve import export, restore_solution
from stagnation import detect, recover


def _load_initial(instance_file, initial_file):
    raw = instance_file.read_bytes()
    model = Model(json.loads(raw))
    saved = json.loads(initial_file.read_text())
    digest = hashlib.sha256(raw).hexdigest()
    if digest != saved['sha256']:
        raise ValueError('Instance hash does not match the initial solution')
    initial = restore_solution(model, saved['relax_and_fix']['solution'])
    return model, initial, digest


def _compare_policies(name, model, checkpoint):
    policies, summary = {}, []
    for policy in ('no_intervention', 'random', 'adaptive'):
        outcome = recover(model, checkpoint, policy, seconds=2, per_solve=1, seed=42)
        policies[policy] = export(model, outcome)
        summary.append({
            'case': name, 'trigger_round': checkpoint['trigger']['round'],
            'checkpoint_objective': checkpoint['validation']['objective'],
            'policy': policy, 'action': outcome['selection'],
            'intervention_gain': outcome['intervention_gain'],
            'total_gain': outcome['total_gain'], 'recovered': outcome['recovered'],
            'valid': outcome['validation']['valid'], 'seconds': outcome['seconds'],
        })
    return policies, summary


def _run_case(name, instance_file, initial_file):
    model, initial, digest = _load_initial(instance_file, initial_file)
    checkpoint = detect(model, initial, seconds=12, per_solve=1, max_rounds=8, block=2)
    report = {
        'instance': str(instance_file), 'instance_sha256': digest,
        'initial_source': str(initial_file), 'initial_objective': model.check(initial)['objective'],
        'checkpoint': export(model, checkpoint), 'policies': {},
        'protocol': {'recovery_seconds': 2, 'per_solve_seconds': 1, 'seed': 42,
                     'selection_count': 1, 'llm_calls': 0},
    }
    if checkpoint['trigger']:
        report['policies'], summary = _compare_policies(name, model, checkpoint)
    else:
        summary = [{'case': name, 'status': checkpoint['status'], 'trigger': None}]
    return report, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Output folder already exists')
    args.output.mkdir(parents=True)
    cases = [
        ('small44', args.base.parent / 'instance-generator/instances/pequena_seed44_r2.json',
         args.base / 'results/small/pequena_seed44_r2.json'),
        ('larger6_42', args.base / 'results/large/g4_m6_c6_o3_t10_r2_seed42.json',
         args.base / 'results/large/calibracao_seed42_bloco5_60_30.json'),
    ]
    summary = []
    for name, instance_file, initial_file in cases:
        report, rows = _run_case(name, instance_file, initial_file)
        summary.extend(rows)
        (args.output / (name + '.json')).write_text(
            json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
        print(name, report['checkpoint']['status'], flush=True)
    (args.output / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
