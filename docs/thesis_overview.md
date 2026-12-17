# Thesis Overview: Scheduling Deadline-Aware Van Charging via Action-Masked PPO

> This page keeps the original thesis README (moved here on 2026-12-15 when
> the top-level README became portfolio-facing). The research plan and the
> integrity rules are unchanged. The status section has been updated.

## Research Overview

This thesis investigates deadline-aware charging scheduling for
electric logistics vans at a single depot.

The proposed method uses Proximal Policy Optimization (PPO) with
action masking (DepotMask). The method will be evaluated against
rule-based baselines and a mixed-integer linear programming (MILP)
reference.

The UK Power Networks (UKPN) Optimise Prime dataset provides empirical
information for developing and informing the simulator. Observed data
are distinguished from explicit simulation assumptions.

## Project Structure (thesis folders)

- `src/`: Simulator and scheduling implementation.
- `data/`: Data audit outputs and processed data references.
- `experiments/`: Experiment configurations and results (empty so far).
- `literature/`: Research notes and literature records (empty so far).
- `paper/`: Thesis writing materials (empty so far).
- `references/`: Research proposal and reference materials (kept locally; not published in this repository).
- `to_human/`: Documents prepared for review or discussion (empty so far).

## Research Plan

1. Audit the available UKPN dataset.
2. Identify observed variables and missing parameters.
3. Develop and validate a small depot charging simulator.
4. Implement rule-based baselines and an MILP reference.
5. Implement PPO with action masking.
6. Evaluate performance and conduct sensitivity analysis.

## Current Status (2026-12-15)

- **Done:**
  - Dataset audit (`data/dataset_audit.md`), with its key figures re-verified
    against the source files.
  - Data-quality and exploratory notebooks (`notebooks/`).
  - SQL analysis (`sql/`).
- **Done:** deterministic simulator (`src/simulator.py`), with 9 unit tests.
- **Done:** rule-based baselines (vehicle-ID order and EDF), compared on a
  seeded scenario grid (`reports/simulation_results.md`).
- **Not started:** MILP reference, PPO / DepotMask, sensitivity analysis,
  tariff scenario.

## Research Integrity

Dataset observations and simulation assumptions must be documented
separately. UKPN data describe UK operations and must not be treated
as direct evidence of Indonesian depot conditions or electricity tariffs.
