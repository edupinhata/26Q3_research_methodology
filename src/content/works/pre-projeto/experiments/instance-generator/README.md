# Synthetic card-production instance generator

Independent exploratory implementation based on Pinto's integrated problem and Amaral's continuation. It does not reproduce the authors' private instances or constitute a generator calibrated with financial-institution data. The generator has supplied RF–FO and stagnation campaigns; historical records cover 14 distinct cases, with two reused by conventional pilots.

## Run

Python 3.9+, standard library only. From this directory:

```sh
python3 generate_instances.py --seed 42 --output my_instance.json
python3 generate_instances.py --config configs/small.json --seed 43 --output another_instance.json
python3 -B -m unittest -v
```

Existing files are never overwritten. Identical configuration and seed produce identical content in the same Python environment. Record both generator and Python versions. Separate pseudo-random streams preserve demand when changing capacity, network, costs, service level, or delay. Changes to dimensions or demand profiles do not preserve pairing. The English interface retains the historical seed-stream bytes to preserve numerical reproducibility.

## Assumptions

| Element | Source or operational assumption |
|---|---|
| Demand | Pinto section 4.2.3: normal draws per card/region, negative values censored at zero, not resampled. |
| Mean and deviation | Private calibration data are unavailable. Means are sampled from U(10, 80), coefficients of variation from U(0.2, 0.8), and sigma = mean × CV. These are uncalibrated assumptions; sampled profiles are exported. |
| Integer maximum D | Round half up after censoring. |
| Minimum Q | Ceiling of minimum_fraction × D; default 0.8. |
| Revenue R | One base U(38.5, 55) per card, with multipliers 1, 1.07, 1.18 for STANDARD, EXPRESS, and EMERGENCY, rounded to cents. |
| Costs | Production U(3, 10), inventory U(0.2, 1), base freight U(3, 8), freight multipliers 1, 1.6, 2.5. Constant over the horizon; not calibrated Amaral values. |
| Capacity | Total maximum demand / days × capacity_ratio (default 1.25), allocated to plants with U(0.8, 1.2) weights and rounded up. |
| Minimum lot E | Ten percent of average daily card demand, at least one, constant per compatible plant. This resolves an ambiguity in Amaral section 5.3 and requires validation. |
| Network | Production density 0.8 and route density 0.7. Coverage repair ensures paths for every card/region through at least F operators. Each route supports all three services. Final densities may exceed requested densities. |
| F and VO | Minimum carriers per region/period and minimum volume per active carrier; both default to one. F is not the demand deflator. |
| K, r, Z | Timely-service fraction 0.9, maximum delay two days, proportional daily revenue loss 0.02. Z is scalar. |
| Horizon | No early delivery; delivery by min(T, demand_day + r). No extra days or explicit lead time; zero initial inventory. |

Amaral section 5.4.1 describes recalibration but does not provide a complete numerical generator specification in the consulted passage. There is no profile claiming to reproduce Amaral. Multipliers and daily loss are configurable for sensitivity studies without guaranteeing computational difficulty.

## Generated file

Schema `2.0`, generator `0.2.0`: metadata, effective configuration, `sets` C/G/M/O/S/T, `synthetic_demand_profile`, `parameters`, `conventions`, and `diagnostics`. Parameter tables are:

- `demand`: c, m, t, D, Q.
- `production`: c, g, P, H, E; absent pairs are forbidden.
- `distribution`: g, m, o, s, W; absent routes are forbidden.
- `revenue`: c, s, R.
- `capacity`: g, Cap.
- `r`, `F`, `VO`, `K`, `Z`, and `initial_inventory`.

Currency is BRL, quantities are cards, and periods are days. `flow_big_m` is total maximum demand, a conservative flow bound; it is not appropriate for every constraint. Plant capacity supplies a tighter production-activation bound. The optimization model constructs decision variables and delivery flows.

## Examples and checks

`configs/small.json` contains three plants, regions, cards, and operators, with five periods. It is not a transcription of a dissertation example. Historical files in `instances/` use seeds 42–44 and delays zero and two. Within each pair, numerical demand, network, costs, and capacities match. The original manifest records hashes and diagnostics and remains unchanged.

Tests cover determinism, distinct seeds, pairing, dimensions, nonnegative demand, Q ≤ D, zero-density coverage repair, invalid configurations, and zero-demand or insufficient-capacity warnings.

Diagnostics check necessary conditions: total capacity, cumulative capacity for timely minimum demand, eligible demand for F × VO, and minimum lots exceeding daily capacity. Absence of warnings does not imply feasibility. `feasibility` is always `not_certified`; no infeasible instance is silently discarded.

## Sources

- [Pinto dissertation](https://doi.org/10.11606/D.55.2022.tde-04042023-100559), chapter 4, especially section 4.2.3 and algorithms 1–3.
- [Amaral dissertation](https://doi.org/10.11606/D.55.2025.tde-29062026-134959), chapter 3 and sections 5.2, 5.3, and 5.4.1.
- [Historical consolidated experiment report](../reports/relatorio-experimentos.md).
