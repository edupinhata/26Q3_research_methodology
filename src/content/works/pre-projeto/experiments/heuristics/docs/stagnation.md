# Stagnation detection and single intervention

## Protocol

Iterative FO visits disjoint period blocks. Stagnation is triggered only after a complete round whose improvement is at most `max(abs_tol, rel_tol * max(1, abs(round_initial_objective)))`. Defaults are 1e-6 absolute and 1e-8 relative. A time-interrupted round does not trigger stagnation. This is not a local optimality certificate: subproblems may end because of time limits or the solver's 0.001 relative gap.

The checkpoint freezes the solution and history. Each policy starts from that checkpoint, makes at most one recovery selection, and then continues the same base FO for the remaining budget. Every candidate passes independent constraint validation before replacing the incumbent. Selection errors and missing candidates preserve the feasible solution.

The catalog includes consecutive period windows of `block` and `block + 1`, including shifted windows, and groups of `block` cards. Card actions also release carrier variables, which lack a card index. Larger actions increase subproblem size and may not fit the time budget. The selector returns an identifier; it never generates executable code.

## Policies

- `no_intervention`: continue base FO with the same remaining budget, without selection.
- `random`: select a catalog action using a recorded seed.
- `adaptive`: prefer the axis with the largest historical gain per second, then unseen actions, larger blocks, and finally the action identifier. Unobserved axes have rate zero. This is an explicit exploratory rule, not a trained bandit or a literature-validated adaptive policy. The period-only initial history introduces a bias that requires evaluation.

`recover` also accepts a callback. It receives the dictionary from `build_request` and must return only `{"action_id": "periods_1_2"}` with an actual catalog identifier. The request contains the current objective, trigger, history, and action catalog, without internal variable indices. It does not yet include bottleneck or active-constraint analysis.

Request preparation and selection count toward the recovery budget. External callbacks must enforce transport timeouts; blocked calls are not forcibly cancelled. A late response starts no additional optimization. Exceptions and invalid responses are recorded, and conventional search continues if time remains. A future API integration should also record model version, prompt, raw response, token usage, latency, and cost. No automatic LLM provider integration is implemented.

## Run

From `heuristics/`:

```sh
PYTHONPATH=src:tests python3 -B -m unittest discover -s tests -p test_stagnation.py -v
python3 src/stagnation_pilot.py --output new_stagnation_run
```

```python
checkpoint = detect(model, initial_solution)
if checkpoint['trigger']:
    result = recover(model, checkpoint, external_selector, seconds=10)
```

## Historical paired pilot

The pilot reused the small seed-44 delay-2 instance and the six-card/region seed-42 instance with their previously recorded RF solutions. Instance hashes were verified. Checkpoint preparation allowed 12 seconds, eight rounds, two-period blocks, and one second per subproblem. Recovery allowed two seconds per branch, one second per subproblem, and seed 42. Branches ran sequentially from the same checkpoint. Model construction and historical RF solution acquisition were outside the recovery budget; the shared trigger phase was recorded separately.

`intervention_gain` is the immediate selected-action gain. `total_gain` includes subsequent FO. `recovered` means total gain exceeds the checkpoint threshold. Continuation gains must not automatically be attributed to intervention; the no-intervention branch is needed for comparison.

| Case | Policy | Trigger round | Action | Total gain (BRL) | Recovery seconds |
|---|---|---:|---|---:|---:|
| small44 | no_intervention | 2 | — | 0.0000 | 2.011 |
| small44 | random | 2 | periods_2_3 | 0.0648 | 2.002 |
| small44 | adaptive | 2 | periods_3_5 | 0.0648 | 2.001 |
| larger6_42 | no_intervention | 2 | — | 0.0000 | 2.173 |
| larger6_42 | random | 2 | periods_4_5 | 0.0000 | 2.141 |
| larger6_42 | adaptive | 2 | periods_8_10 | 0.8300 | 2.181 |

All six outputs passed validation. Gains were small; values near 1e-10 are numerical noise, not recovery. Two instances and one selection seed do not establish economic relevance, statistical superiority, or LLM benefit. Starting solutions were already near the best previously observed values. A validation collection with known room for improvement should precede policy comparison and held-out testing.
