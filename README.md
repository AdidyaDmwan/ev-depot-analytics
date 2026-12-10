# Scheduling Deadline-Aware Van Charging via Action-Masked PPO

## Research Overview

This thesis investigates deadline-aware charging scheduling for
electric logistics vans at a single depot.

The proposed method uses Proximal Policy Optimization (PPO) with
action masking. The method will be evaluated against rule-based
baselines and a mixed-integer linear programming (MILP) reference.

The UK Power Networks (UKPN) Optimise Prime dataset will provide
empirical information for developing and informing the simulator.
Observed data will be distinguished from explicit simulation
assumptions.

## Project Structure

- `src/`: Simulator and scheduling implementation.
- `data/`: Data audit outputs and processed data references.
- `experiments/`: Experiment configurations and results.
- `literature/`: Research notes and literature records.
- `paper/`: Thesis writing materials.
- `references/`: Research proposal and reference materials.
- `to_human/`: Documents prepared for review or discussion.

## Initial Research Plan

1. Audit the available UKPN dataset.
2. Identify observed variables and missing parameters.
3. Develop and validate a small depot charging simulator.
4. Implement rule-based baselines and an MILP reference.
5. Implement PPO with action masking.
6. Evaluate performance and conduct sensitivity analysis.

## Current Status

- Repository structure exists.
- Python 3.12.3 is available in the WSL environment.
- Dataset exploration has started.
- Final dataset audit table is not yet available.
- Simulator implementation has not yet been established.

## Research Integrity

Dataset observations and simulation assumptions must be documented
separately. UKPN data describe UK operations and must not be treated
as direct evidence of Indonesian depot conditions or electricity tariffs.
