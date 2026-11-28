# Relax-and-Fix and Fix-and-Optimize for card production

Independent Python implementation based on Amaral chapters 3–4 and Pinto's integrated model. It uses SciPy/HiGHS rather than Amaral's Gurobi implementation. It is not a reproduction of the original code or published results. Iterative FO and catalog-based recovery are described in [stagnation.md](stagnation.md).

## Usage

From `heuristics/`, with Python 3.9+, NumPy, and SciPy:

```sh
PYTHONPATH=src:tests python3 -B -m unittest discover -s tests -v
python3 src/solve.py ../instance-generator/instances/pequena_seed42_r2.json --output result.json --rf-time 10 --fo-time 10 --direct-time 20 --rf-block 3 --fo-block 2
```

Exports contain sparse solutions (omitted variables are zero), financial breakdowns, constraint checks, subproblem histories, timing, instance hashes, and software versions. Existing output files are rejected. `--axis` accepts `periods`, `cards`, and `plants`; `--passes` controls FO cycles, stopping after a cycle without improvement. Default blocks are three for RF and five for FO. A block of five would release the entire horizon in the five-day examples.

## Operational model

The objective maximizes revenue minus production, inventory, freight, and delay losses. Production `x`, inventory `I`, and accepted demand `v` are integer. Setup `y` and carrier activation `l` are binary. Delivery flow `a` is continuous, following Amaral's domain (3.16).

Constraints cover daily capacity, activation and minimum lot sizes, inventory balance, Q/D demand bounds, delivery by service and demand cohort, delivery windows without early delivery, timely-service fraction K, minimum carrier count F, and minimum volume VO per active carrier. Missing routes and production pairs have no variables. Initial inventory is zero. The planning horizon truncates delivery windows without adding days.

Explicit interpretations that require validation before claiming replication:

1. Equation (3.13) links total flow to accepted demand across services. This implementation also links by service, preventing emergency revenue from being assigned to standard delivery. It strengthens the printed formulation.
2. Flow is bounded by M times carrier activation. The minimum-volume constraint alone does not prohibit inactive-carrier flow. M is calculated from eligible demand for the region/day.
3. Setup remains indexed by period; plant capacity bounds production when setup is active. Delivery windows and full cohort balance make redundant cumulative inequalities unnecessary.
4. RF relaxes and fixes binary variables. Production, inventory, and accepted demand remain integer, while flows can readjust. The source alternates references to all variables and binary variables, so identity with the original implementation is not guaranteed.
5. Card and plant partitions leave carrier activations integer and free because those variables lack the chosen index. Period partitions cover both setup and carrier activation.

## Heuristics and validation

RF visits disjoint blocks in order, relaxes future binary variables to [0, 1], restores integrality for the current block, and fixes current decisions after each solve. Only fully validated feasible candidates can be returned. A failed subproblem does not prove that the original model is infeasible.

FO requires a feasible initial solution. It fixes other blocks' binary variables and reoptimizes the current block while quantities remain free. It accepts only validated improvements and retains the incumbent when a subproblem has no candidate. SciPy does not receive a warm start; the Python layer preserves the incumbent. Both a uniform per-partition budget and remaining global time limit each solve. Validation and solver overhead may exceed nominal wall-clock limits.

`Model.check` independently reconstructs demand, flows, inventory, capacity, integrality, carrier activity, and the objective without using the constraint matrix. Tests include a known optimum, delay effects, infeasibility, tampered solutions, actual FO improvements, and all partition axes.

The original six small cases produced five feasible heuristic solutions; seed 44 with no delay was also infeasible in the direct solve. FO improved two cases. These historical runs used up to 3+3 seconds for RF+FO and six seconds for direct solving, with relative tolerance 0.001. `optimal_within_tolerance` does not imply a zero gap. Dual bounds for fixed subproblems are not global certificates; only the direct model's bound is global for this formulation.

## Sources

- [Amaral dissertation](https://doi.org/10.11606/D.55.2025.tde-29062026-134959)
- [Pinto dissertation](https://doi.org/10.11606/D.55.2022.tde-04042023-100559)
- [SciPy MILP documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html)
