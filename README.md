# EV Depot Charging: Data Analysis and Policy Simulation

Analysis of real electric-van charging load at UK delivery depots (UKPN
Optimise Prime), and a small simulator that compares charging policies on
deadline-constrained scenarios. This is the data and baseline groundwork
for a thesis on deadline-aware van charging with action-masked PPO
(DepotMask). The thesis context is in [docs/thesis_overview.md](docs/thesis_overview.md).

Every result below is labelled by where it comes from:

- **Empirical:** read directly from UKPN data.
- **Derived:** computed from UKPN data with a stated rule.
- **Simulated:** produced by the simulator under stated assumptions.

## Questions answered

1. Is the depot load data fit for use, and what has to be cleaned?
   ([notebook 01](notebooks/01_data_quality.ipynb))
2. When and how hard does the reference depot (Depot 6) charge, and is it
   typical of the trial depots? ([notebook 02](notebooks/02_exploratory_analysis.ipynb), [sql/](sql/))
3. Under identical simulated scenarios, does an earliest-deadline-first rule
   beat fixed-order charging, and when does it matter?
   ([simulation report](reports/simulation_results.md))

## Data provenance

- **Source:** UK Power Networks, *Optimise Prime* trial data, London Datastore:
  <https://data.london.gov.uk/dataset/optimise-prime-e16lp>.
- **Licence:** the London Datastore page lists the dataset under
  "Creative Commons Attribution", linking to
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (checked 2026-12-17).
- **Attribution:** Contains data from UK Power Networks Optimise Prime,
  licensed under CC BY 4.0.
- **Tables used** (numbering follows the UKPN Data Sets Guidance):

  | Table | File(s) | Used for |
  |---|---|---|
  | 27 | `depot_load.csv` | EV load (kW), capacity (kVA), headroom (kVA) per depot |
  | 10 | `depots_202106.csv`, `depots_202207.csv` | Depot connection capacity, buffer, profiled-connection flag |
  | 23 | `profiled_connections_202205/06/07.csv` | Depot 6 profiled capacity events (audit only) |
  | 13 | `evtypes_202110.csv` | EV type 6: 50 kWh, 0.7–7.3 kW |
  | 14 | `evehicles_202207.csv` | Vehicles 701 and 703 mapped to Depot 6 |

- **No raw data in this repository.** Files are read from a local folder set by
  `UKPN_DATA_DIR`. The audit trail is in
  [data/dataset_audit.md](data/dataset_audit.md) and
  [data/analysis_scope.md](data/analysis_scope.md).

## Repository structure

```
configs/     scenario.yaml (simulator inputs), paths.example.yaml (data location template)
data/        dataset audit, analysis scope; processed/ (SQLite, git-ignored)
docs/        simulator input specification, thesis overview
notebooks/   01 data quality, 02 exploratory analysis (executed, outputs kept)
reports/     simulation_results.md, figures/
results/     baseline_comparison.csv, policy_grid_*.csv, sql/*.csv
scripts/     build_sqlite.py, run_sql.py, compare_baselines.py, compare_policies_grid.py
sql/         eight commented SQLite queries (see sql/README.md)
src/         simulator.py, load_data.py (cleaning), policy_grid.py, paths.py
tests/       unit tests (pytest or unittest)
references/  thesis proposal (kept locally, not included in this repository)
```

## Setup

Tested with Python 3.12.3 on Ubuntu (WSL).

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
export UKPN_DATA_DIR=/path/to/ukpn_data    # folder holding the CSVs listed above
```

Instead of the environment variable, you can copy
`configs/paths.example.yaml` to `configs/paths.yaml` (git-ignored) and set
`ukpn_data_dir` there.

## How to run

Run all commands from the repository root. The simulator, baselines,
policy grid and tests need no UKPN data. The notebooks and SQL steps do.

```bash
# Tests (no data needed)
.venv/bin/python -m pytest tests -q

# Baselines on the default config -> results/baseline_comparison.csv
.venv/bin/python scripts/compare_baselines.py

# Seeded policy grid -> results/policy_grid_*.csv, reports/figures/fig7_policy_comparison.png
.venv/bin/python scripts/compare_policies_grid.py

# Notebooks (need UKPN_DATA_DIR) -> outputs in place, figures in reports/figures/
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/01_data_quality.ipynb
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/02_exploratory_analysis.ipynb

# SQL (needs UKPN_DATA_DIR) -> data/processed/ukpn.sqlite, results/sql/*.csv
.venv/bin/python scripts/build_sqlite.py
.venv/bin/python scripts/run_sql.py
```

## Key findings

### Data quality (Empirical, notebook 01)

- `depot_load.csv` has 1,112,710 rows over 11 depots, from 2021-03-25 to
  2022-07-26 (UTC). 12,180 rows have no timestamp, and all of those have
  zero load.
- 535 depot/timestamp keys are duplicated (15,624 surplus rows). Copies
  never disagree on `ev_load`. After cleaning, 1,084,906 rows remain.
- Sampling is irregular, with a median step of about 4 minutes. It is not
  a fixed 15- or 30-minute grid.

### Depot 6 load (Empirical / Derived, notebook 02 and SQL)

- **Empirical.** 118,157 clean records over 421 days. The highest load is
  113.4 kW (2021-12-04) and the median daily peak is 56.0 kW. 51.5% of
  records show zero load.
- **Derived (15-min bins, UK local time).** Charging is an afternoon
  activity: 87.7% of average daily energy falls between 12:00 and 20:59.
  The weekday profile peaks at 44.2 kW at 14:30.
- **Derived.** Peaks are rare: the 15-min mean exceeds 50 kW in only 2.6%
  of hours. All ten highest daily peaks occur between 14:19 and 16:19
  local time.
- **Derived.** Under profiled capacity limits (median 106 kVA), the
  afternoon peak is lower (33.0 vs 42.2 kW mean at the peak hour) and
  charging runs later into the evening. This is observational: profiled
  periods fall mostly in Jan–Jun 2022.
- **Empirical.** Among Depots 1–9, Depot 6 ranks 2nd by 95th-percentile
  load (41.8 kW) and 3rd by maximum. It is a large site but not an outlier.
- The SQL queries reproduce these figures exactly (record and day counts,
  maximum peak, peak hour, regime means): see `results/sql/`.

![Depot 6 daily load profile](reports/figures/fig2_depot6_daily_profile.png)
![Depot 6 daily load and capacity regimes](reports/figures/fig1_depot6_daily_load.png)
![Depot 6 load by hour under each capacity regime](reports/figures/fig6_depot6_regime_profile.png)

### Policy comparison (Simulated, `reports/simulation_results.md`)

- 36 scenarios × 20 seeds, plus the default config: 1,442 runs. Each
  sampled scenario is fed identically to both policies. There were 0
  constraint violations, checked step by step.
- **Shortfall:** across 720 seed-matched pairs, earliest-deadline-first
  (EDF) had lower shortfall than vehicle-ID order in 210 pairs, higher in
  0, and tied in 510.
- **Overall:** EDF readiness was 0.926 vs 0.890, and mean shortfall was
  4.09 vs 7.05 kWh.
- **When the policy matters:** the gap is largest with tight evening
  deadlines and moderate capacity. With ample capacity the two policies
  give identical results.
- **Trade-off:** in the most overloaded case (6 vans, 7.3 kW, evening
  departures), EDF has lower shortfall but fewer vans fully ready (0.308
  vs 0.392). Readiness and shortfall can disagree.

![Policy comparison](reports/figures/fig7_policy_comparison.png)

## Assumptions and limitations

- **Units:** `ev_load` is in kW; `capacity_kva` and `final_headroom` are in
  kVA. No power factor is given, so the two are never converted.
- **Headroom:** the exact `final_headroom` formula is unknown. It never
  equals capacity minus load for Depot 6.
- **Tariff:** `tariff_norm` (load profiles table) is a relative signal, not
  a price. No monetary costs are reported.
- **Fleet:** the Depot 6 fleet size and mix are unknown. Only 2 vehicles
  are mapped in the inspected export.
- **Simulator inputs:** the 7.3 kW aggregate limit, fleet sizes, charger
  counts, schedules and SoC ranges are **scenario assumptions**, not
  verified Depot 6 values. The arrival window is informed by the EDA but
  remains an assumption.
- **Simulated ≠ real world:** policy results come from a simplified,
  deterministic simulator. They are not evidence of performance at a real
  depot.
- **Scope:** UKPN data describe UK depots and must not be read as evidence
  about Indonesian depots or tariffs.

## Next steps

- MILP reference for an optimal benchmark per scenario.
- PPO with action masking (DepotMask), the thesis method, evaluated against
  these baselines on both readiness and shortfall.
- Tariff scenario and sensitivity analysis on the assumed power limit.
- Reconstruct the effective Depot 6 capacity profile from Table 23 events.
