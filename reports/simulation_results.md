# Simulation Results: Rule-Based Charging Policies

> **Simulated results, not a real-world deployment.** All schedules, fleet
> sizes, charger counts and power limits below are scenario assumptions.
> UKPN data informed the arrival window and vehicle parameters only.

## 1. Question

Under identical simulated scenarios, does an earliest-deadline-first (EDF)
rule deliver more vans ready on time than charging in fixed vehicle-ID
order, and under which conditions does the choice matter?

## 2. Setup

- **Simulator:** `src/simulator.py` (deterministic, unchanged): 15-min steps,
  96 steps (24 h). Each step it picks up to `number_of_chargers` present
  vans that still need energy, then gives each van
  `min(vehicle max, charger power, remaining aggregate power)`.
- **Policies:**
  - `vehicle_id`: vans in ID order.
  - `edf`: earliest departure first, ties broken by ID.
- **Fair comparison:** each scenario × seed is sampled once
  (`src/policy_grid.py`, NumPy `default_rng(seed)`) and deep-copied to both
  policies. Tests check that both policies receive identical inputs, and
  that results are deterministic given the seed.
- **Grid:** 36 sampled scenarios, 20 seeds each, plus the unmodified
  `configs/scenario.yaml` case. That gives 1,442 runs:
  2 schedules × 3 fleet sizes × 2 charger levels × 3 power limits,
  × 20 seeds × 2 policies, plus 2 default runs.
- **Run:** `.venv/bin/python scripts/compare_policies_grid.py`. This
  writes `results/policy_grid_raw.csv`, `results/policy_grid_summary.csv`
  and `reports/figures/fig7_policy_comparison.png`.

### Parameters and their status

| Parameter | Value(s) | Status |
|---|---|---|
| Battery capacity | 50 kWh | Empirical (EV type 6, `evtypes_202110.csv`) |
| Vehicle max charge rate | 7.3 kW | Empirical (EV type 6) |
| Charger power | 7.3 kW | Assumed (`configs/scenario.yaml`) |
| Aggregate EV power limit | 7.3 kW (config), 14.6, 21.9 kW | **Assumed**; not a verified Depot 6 limit |
| Fleet size | 2, 4, 6 vans | Assumed |
| Chargers | `scarce` = max(1, n/2), `one_per_van` = n | Assumed |
| Episode start | 12:00 local | Assumed |
| Arrival | uniform, steps 0–12 (12:00–15:00) | Assumed, informed by EDA: Depot 6 load ramps up from about 13:00 local (notebook 02) |
| Departure, `evening_turnaround` | uniform, steps 24–48 (18:00–24:00) | Assumed (tight deadlines) |
| Departure, `overnight` | uniform, steps 64–80 (04:00–08:00 next day) | Assumed (loose deadlines) |
| Initial SoC | uniform 0.20–0.50 | Assumed |
| Target SoC at departure | 0.80 | Assumed |
| Charging efficiency | 1.0 | Assumed |

### Metrics

- **Readiness rate:** share of vans at or above target SoC at departure.
- **Shortfall:** kWh still missing at departure, summed over vans.
- **Energy delivered:** kWh.
- **Peak power:** highest per-step aggregate kW.
- **Constraint violations:** counted from the per-step history. A step
  counts as a violation if aggregate power is over the limit, more vans
  charge than there are chargers, a van charges while absent or charges
  above its vehicle/charger limit, or SoC leaves [0, 1].

## 3. Results

### Checks

- Constraint violations: **0** across all 1,442 runs.
- Default config (2 vans, 1 charger, 7.3 kW): both policies deliver
  40.0 kWh with 2/2 vans ready. This matches
  `results/baseline_comparison.csv`, which is still reproduced
  byte-identically by `scripts/compare_baselines.py`.
- Rerunning the grid gives byte-identical raw and summary CSVs.
- In every run, energy delivered + shortfall = required energy.

### Paired outcome (720 seed-matched pairs)

| | Runs |
|---|---|
| EDF lower shortfall | 210 |
| EDF higher shortfall | **0** |
| Tied | 510 |

### Means over sampled runs

| Group | Policy | Readiness | Shortfall (kWh) |
|---|---|---|---|
| All 720 runs | vehicle_id | 0.890 | 7.049 |
| | edf | 0.926 | 4.094 |
| evening_turnaround | vehicle_id | 0.796 | 13.173 |
| | edf | 0.860 | 7.922 |
| overnight | vehicle_id | 0.983 | 0.926 |
| | edf | 0.992 | 0.266 |
| Limit 7.3 kW | vehicle_id | 0.784 | 16.158 |
| | edf | 0.806 | 11.853 |
| Limit 14.6 kW | vehicle_id | 0.930 | 3.731 |
| | edf | 0.978 | 0.367 |
| Limit 21.9 kW | vehicle_id | 0.956 | 1.259 |
| | edf | 0.994 | 0.062 |

Mean peak power is 12.519 kW for both policies. Per scenario, peak power
equals the binding limit, `min(aggregate limit, chargers × 7.3 kW)`.

### Selected scenarios (mean of 20 seeds)

| Scenario | vehicle_id readiness | edf readiness | vehicle_id shortfall | edf shortfall |
|---|---|---|---|---|
| evening, 2 vans, 1 charger, 7.3 kW | 0.850 | 0.975 | 3.38 | 0.11 |
| evening, 6 vans, 3 chargers, 14.6 kW | 0.767 | 0.908 | 16.82 | 1.85 |
| evening, 6 vans, 3 chargers, 21.9 kW | 0.875 | 1.000 | 3.51 | 0.00 |
| evening, 6 vans, 3 chargers, 7.3 kW | **0.392** | **0.308** | 60.03 | 54.79 |
| overnight, 6 vans, 3 chargers, 7.3 kW | 0.850 | 0.925 | 8.33 | 2.39 |
| overnight, 2–4 vans, any | 1.000 | 1.000 | 0.00 | 0.00 |

Full per-scenario statistics (mean, std, min, max) are in
`results/policy_grid_summary.csv`; Figure 7 shows mean readiness for every
scenario.

## 4. Interpretation

- **EDF never did worse on shortfall.** In 210 of 720 paired runs it left
  less energy undelivered, and it tied in the rest. Its advantage is
  largest when deadlines are tight (evening turnaround) and capacity is
  moderate (14.6 kW). There, ordering decides which van gets the limited
  energy before it leaves.
- **When capacity is ample, the policy does not matter.** Overnight
  windows with 2–4 vans, or limits that exceed demand, give identical
  results for both rules.
- **Shortfall and readiness can disagree.** In the most overloaded case
  (6 vans, 7.3 kW, evening), EDF has lower shortfall but fewer vans fully
  ready (0.308 vs 0.392). EDF keeps serving the most urgent van even when
  that van cannot reach its target. Fixed-order charging happens to finish
  some vans completely. A deadline-aware learned policy (the thesis
  method) should be judged on both metrics, and possibly on a
  feasibility-aware objective.
- **The aggregate limit is the main driver.** Raising the limit from 7.3
  to 14.6 kW lifts EDF mean readiness from 0.806 to 0.978. Where only one
  charger is available, the limit above 7.3 kW has no effect because the
  charger is the bottleneck.

## 5. Limitations

- **Simulated, not a real-world deployment.** No result here describes
  actual Depot 6 operations.
- The power limits, schedules, SoC ranges and fleet sizes are assumptions.
  The 7.3 kW limit in particular is a config placeholder, not a
  UKPN-derived depot constraint (see `docs/simulator_input_spec.md` §5).
- The 24-hour episode starts at 12:00, so departures after 12:00 the next
  day cannot be represented. There is no carry-over between days.
- Both policies are greedy and myopic. Neither tariffs nor a feasibility
  check are modelled, and there is no optimal (MILP) reference yet, so
  "best possible" readiness per scenario is unknown.
- All vans share one vehicle type (50 kWh, 7.3 kW). The Depot 6 fleet
  composition is not established.
- 20 seeds per scenario: standard deviations are reported in the summary
  CSV, but no formal significance tests were run.
