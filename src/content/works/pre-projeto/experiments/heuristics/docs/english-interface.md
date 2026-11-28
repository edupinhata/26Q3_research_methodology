# English program interface

New instance and selection-request schemas use version `2.0`; the generator and solver implementation version is `0.2.0`. Mathematical symbols (`C`, `G`, `M`, `O`, `S`, `T`, `Q`, `D`, `K`, `VO`, etc.) retain their meaning.

## Python API

```python
from model import Model
from heuristics import relax_and_fix, fix_and_optimize
from stagnation import action_catalog, build_request, choose, detect, recover
from solve import run, export, restore_solution

model = Model(instance)
initial = relax_and_fix(model, seconds=10, axis='periods', block=3)
if initial['x'] is not None:
    checkpoint = detect(model, initial['x'], block=2)
    if checkpoint['trigger']:
        result = recover(model, checkpoint, 'adaptive', seconds=5)
```

The generator module is `generate_instances.py`, with `Config`, `generate`, and `diagnose`. Config fields include `plants`, `regions`, `cards`, `operators`, `periods`, `delay`, `minimum_fraction`, `service_level`, `capacity_ratio`, `production_density`, and `route_density`. See the dataclass for all options. The example configuration is `configs/small.json`.

## CLI and artifacts

Solver options are `--output`, `--rf-time`, `--fo-time`, `--direct-time`, `--axis`, `--rf-block`, `--fo-block`, and `--passes`. Axes are `periods`, `cards`, and `plants`. Policies are `no_intervention`, `random`, and `adaptive`; action identifiers use `periods_…` and `cards_…`.

New instance JSON uses `sets`, `parameters`, `diagnostics`, `conventions`, and `synthetic_demand_profile`. Parameter tables are `demand`, `production`, `distribution`, `revenue`, and `capacity`. Services are `STANDARD`, `EXPRESS`, and `EMERGENCY`. Statuses and validation errors are English, such as `feasible`, `infeasible`, `optimal_within_tolerance`, and `demand_bounds`.

Conversation files are `instance.json`, `initial_rf.json`, optional `initial_direct.json`, `checkpoint.json`, `request.json`, `protocol.json`, `decision.json`, and `summary.json`. Per-policy results use the English policy name, with `conversation_llm.json` for the external conversation decision.

## Historical compatibility

`legacy.py` normalizes known version 1 fields, services, statuses, and action IDs in memory. `Model` accepts historical instances; `restore_solution` accepts their sparse solutions. The conversation loader accepts historical filenames and validates hashes against the original bytes before normalizing. Duplicate fields that would collide during conversion are rejected.

Old Python symbol names and old CLI options are not aliases: update calling code to the interface above. The generator expects English configuration fields. Archived numerical data, recorded decisions, research reports, and manifests remain unchanged. The generator retains version 1 random-stream seed bytes so that the same numerical configuration and seed produce the same numerical instance after field/service translation. Legacy byte literals and field mappings are compatibility data, not current user-facing terminology.

Historical manifests remain records of their original snapshots. Entries for renamed or edited Python files and guides describe those earlier versions, not the current English source tree; they must not be used as current-source checksums. Numerical result and instance bytes are unchanged.
