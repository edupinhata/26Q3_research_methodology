# Heuristics

| Directory | Contents |
|---|---|
| `src/` | Integrated model, heuristics, stagnation recovery, and pilot entry points |
| `tests/` | Model, heuristic, export, and pilot regression tests |
| `docs/` | Model assumptions and recovery protocol |
| `results/` | Historical instances and campaign outputs |

## Run

Python 3.9+, NumPy, and SciPy are required. From this directory:

```sh
python3 -m pip install -r src/requirements.txt
PYTHONPATH=src:tests python3 -B -m unittest discover -s tests -v
python3 src/solve.py ../instance-generator/instances/pequena_seed42_r2.json --output result.json --rf-time 10 --fo-time 10 --direct-time 20 --axis periods --rf-block 3 --fo-block 2
python3 src/stagnation_pilot.py --output new_stagnation_run
python3 src/conversation_pilot.py prepare new_conversation_run
# Record an external decision in new_conversation_run/decision.json before running:
python3 src/conversation_pilot.py run new_conversation_run
python3 src/larger_instances_experiment.py --generator ../instance-generator --output new_scaling_run
```

The CLI refuses to overwrite existing output files or campaign directories. The conversation decision must contain `action_id` and `recorded_unix`; choose an identifier from `request.json` and record the actual Unix timestamp. There is no automatic LLM API call.

## Read

- [Model and heuristics](docs/model-and-heuristics.md)
- [Stagnation and intervention](docs/stagnation.md)
- [English interface migration](docs/english-interface.md)
- [Historical consolidated report](../reports/relatorio-experimentos.md)
- [Historical progress PDF](../reports/progress-update/main.pdf)

## Historical campaigns

- `results/small/`: initial RF–FO campaign.
- `results/large/`: scaling and calibration.
- `results/stagnation/`: conventional policies at shared checkpoints.
- `results/conversation-pilot-20261126/`: first conversation-mediated decision.
- `results/conversation-pilot-seeds46-48/`: three subsequent decisions.

Historical JSON and report files are preserved. Their absolute paths reflect the environment at execution time. Batch scripts in the final campaign have English names (`prepare_batch.py`, `run_batch.py`, `report.py`) and now take an explicit folder argument. They record a fixed historical protocol and fixed decisions, rather than providing a new selection policy. To use them, include `src` and `../instance-generator` in `PYTHONPATH`. They must operate on a new output directory when rerunning experiments.

No evidence of an LLM advantage has been established; this is exploratory research material.
