"""Conversation-mediated pilot without automated API calls."""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

from model import Model
from legacy import input_path, read_artifact
from heuristics import relax_and_fix
from stagnation import detect, build_request, action_catalog, recover
from solve import export, restore_solution


def write(path, obj):
    with path.open('x') as output:
        json.dump(obj, output, ensure_ascii=False, indent=2, allow_nan=False)


def _prepare_initial(model, folder):
    initial = relax_and_fix(model, seconds=20, block=3)
    write(folder / 'initial_rf.json', export(model, initial))
    source = 'relax_and_fix'
    if initial['x'] is None:
        initial = model.solve(20)
        source = 'explicit_direct_fallback'
        write(folder / 'initial_direct.json', export(model, initial))
    if initial['x'] is None:
        raise ValueError('No initial solution')
    return initial, source


def _record_protocol(folder, source):
    protocol = {
        'initial_source': source, 'seed': 45, 'optimizer_seconds_per_branch': 3,
        'per_subproblem_seconds': 1, 'selection_seed': 42,
        'instance_sha256': hashlib.sha256((folder / 'instance.json').read_bytes()).hexdigest(),
        'request_sha256': hashlib.sha256((folder / 'request.json').read_bytes()).hexdigest(),
        'request_ready_unix': time.time(),
        'selection_mode': 'conversation_mediated_model',
        'model_snapshot': None, 'tokens': None, 'api_calls': 0,
        'warning': 'Same optimization budget after selection; total wall time is not equalized.',
    }
    write(folder / 'protocol.json', protocol)


def prepare(folder):
    generator = Path(__file__).resolve().parent.parent.parent / 'instance-generator'
    sys.path.insert(0, str(generator))
    from generate_instances import Config, generate

    folder.mkdir(parents=True, exist_ok=False)
    instance = generate(Config(plants=3, cards=4, regions=4, operators=3, periods=6, delay=2), 45)
    write(folder / 'instance.json', instance)
    model = Model(instance)
    initial, source = _prepare_initial(model, folder)
    checkpoint = detect(model, initial['x'], seconds=15, per_solve=1, max_rounds=8, block=2)
    write(folder / 'checkpoint.json', export(model, checkpoint))
    if not checkpoint['trigger']:
        raise ValueError('No stagnation observed')
    request = build_request(model, checkpoint, action_catalog(model, 2))
    write(folder / 'request.json', request)
    _record_protocol(folder, source)
    print(json.dumps(request, ensure_ascii=False), flush=True)


def _load_checkpoint(folder):
    protocol = read_artifact(folder, 'protocol.json')
    for name, key in [('instance.json', 'instance_sha256'), ('request.json', 'request_sha256')]:
        digest = hashlib.sha256(input_path(folder, name).read_bytes()).hexdigest()
        if digest != protocol[key]:
            raise ValueError('File has changed')
    model = Model(read_artifact(folder, 'instance.json'))
    checkpoint = read_artifact(folder, 'checkpoint.json')
    checkpoint['x'] = restore_solution(model, checkpoint.pop('solution'))
    return model, checkpoint, protocol


def _load_decision(folder, model, checkpoint, protocol):
    decision = read_artifact(folder, 'decision.json')
    action = decision['action_id']
    actions = action_catalog(model, checkpoint['configuration']['block'])
    if action not in [candidate['id'] for candidate in actions]:
        raise ValueError('Action is outside the catalog')
    selection_time = decision['recorded_unix'] - protocol['request_ready_unix']
    if selection_time < 0:
        raise ValueError('Invalid chronology')
    return action, selection_time


def _run_branch(folder, model, checkpoint, name, selector, external_seconds):
    result = recover(model, checkpoint, selector, seconds=3, per_solve=1, seed=42)
    result['external_selection_wall_seconds'] = external_seconds
    result['total_with_external_selection_seconds'] = result['seconds'] + external_seconds
    write(folder / (name + '.json'), export(model, result))
    return {
        'policy': name, 'action': result['selection'], 'gain': result['total_gain'],
        'intervention_gain': result['intervention_gain'], 'valid': result['validation']['valid'],
        'recovered': result['recovered'], 'external_selection_seconds': external_seconds,
        'optimizer_branch_seconds': result['seconds'],
        'total_seconds': result['seconds'] + external_seconds,
    }


def execute(folder):
    model, checkpoint, protocol = _load_checkpoint(folder)
    action, selection_time = _load_decision(folder, model, checkpoint, protocol)
    policies = [
        ('conversation_llm', lambda _: {'action_id': action}),
        ('no_intervention', 'no_intervention'),
        ('random', 'random'),
        ('adaptive', 'adaptive'),
    ]
    summaries = []
    for name, selector in policies:
        external_seconds = selection_time if name == 'conversation_llm' else 0
        summaries.append(_run_branch(folder, model, checkpoint, name, selector, external_seconds))
    write(folder / 'summary.json', summaries)
    print(json.dumps(summaries, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('phase', choices=['prepare', 'run'])
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    if args.phase == 'prepare':
        prepare(args.folder)
    else:
        execute(args.folder)


if __name__ == '__main__':
    main()
