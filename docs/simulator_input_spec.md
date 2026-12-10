# Simulator Input Specification

## 1. Purpose

This document defines the initial inputs for a single-depot
electric logistics van charging simulator.

The simulator will support comparisons between rule-based
charging policies, PPO without action masking, and DepotMask
(PPO with action masking). A perfect-information MILP may be
used as a reference if the formulation and scenario size permit.

The UK Power Networks (UKPN) Optimise Prime dataset provides
empirical context. Parameters that cannot be verified from
the available data are explicitly treated as scenario assumptions.

## 2. Simulation Design

| Parameter | Initial specification | Evidence status |
|---|---|---|
| Simulation horizon | 24 hours | Experiment design |
| Time step | 15 minutes | Experiment design |
| Steps per episode | 96 | Derived from horizon and time step |
| Number of vans | 20 | Scenario assumption |
| Number of chargers | 6 | Scenario assumption; not verified for Depot 6 |
| Depot reference | Depot 6 | Empirical reference |
| Charging control | Sequential vehicle-level decisions | Proposed design |
| Main method | PPO with action masking (DepotMask) | Proposed method |

## 3. Empirical Data

### 3.1 Depot load

Source: UKPN Optimise Prime, Table 27, `depot_load.csv`.

Recorded columns:
- `depot_id`
- `ev_load`
- `ev_load_timestamp`
- `capacity_kva`
- `final_headroom`

Previously inspected data contains records for Depot 6.
The metadata records a connection capacity of 250 kVA.
Historical capacity profiles include values of 100–130 kVA
during some periods.

Important limitations:
- The dataset is a measured EV-load time series, not an
  individual vehicle charging schedule.
- The active-capacity profile selection rule must be documented.
- kVA must not be treated as kW without a justified conversion.
- The meaning of `final_headroom` must not be assumed to be
  spare EV charging power without further evidence.
- Historical EV load must not be added to simulated EV load
  as a background load unless its role is clearly defined.

### 3.2 Vehicle specifications

Sources: `evtypes_202110.csv` and `evehicles_202207.csv`.

A recorded vehicle type (type 6) has:
- Battery capacity: 50 kWh
- Maximum charging rate: 7.3 kW
- Minimum charging rate: 0.7 kW

Two vehicle records associated with Depot 6 were found.
These records do not establish the complete Depot 6 fleet.
The values are therefore partial empirical evidence, not
verified specifications for every simulated van.

### 3.3 Vehicle schedules

Candidate sources include:
- `bg_trips_202204.csv`
- `aggregated_shift_telematics_centrica.csv`

The shift dataset contains EV-labelled records, but its
relationship to Depot 6 has not been established. These
datasets must not be represented as Depot 6 schedules without
evidence of a valid site/vehicle link.

Until suitable schedules are verified, arrival times,
departure deadlines, initial state of charge (SoC), and
departure energy requirements will be generated from explicit
scenario assumptions.

### 3.4 Chargepoint inventory

The documentation describes `cp_counts.csv` as the number of
chargepoints at each depot. The available copy is a 208-byte
file containing null bytes rather than readable CSV records.
It cannot currently verify the number of Depot 6 chargers.

The six-charger configuration remains a scenario assumption.

### 3.5 Electricity tariff

`load_profiles_dataset.csv` covers nine Royal Mail depots and
includes hourly `tariff_norm` values. The documentation states
that each tariff is divided by the minimum tariff across the
trial dataset.

Therefore, `tariff_norm` is a relative tariff signal, not an
actual electricity price. The dataset's depot coverage has
not been linked to Depot 6.

The initial simulator will use an explicitly defined tariff
scenario. Results must not be described as actual Depot 6
electricity costs unless valid price data become available.

## 4. Initial Scenario Assumptions

The following are design assumptions, not direct observations:

- 20 simulated vans.
- 6 available chargers.
- A 24-hour episode with 15-minute time steps.
- Explicit distributions or profiles for vehicle arrival,
  departure, initial SoC, and required departure energy.
- An explicitly specified tariff profile.
- Charging power constrained by both vehicle capability and
  charger capability.
- A documented depot power constraint expressed in compatible
  units.

The initial charging action set is not yet fixed. In particular,
a 22 kW action must not be assumed feasible for a vehicle whose
recorded maximum charging rate is 7.3 kW.

## 5. Power Constraint

### Empirical evidence

Depot 6 metadata records a connection capacity of 250 kVA.
Historical capacity profiles include values of 100–130 kVA.
The `depot_load.csv` file records EV load in kW.

These observations do not, by themselves, establish the
additional EV charging power available at every time step.
The available data do not yet establish a validated conversion
from the recorded connection capacity to an EV-only charging
limit in kW.

### Initial simulator decision

For the first simulator version, define an explicit scenario
parameter `ev_charging_power_limit_kw`. Treat it as an assumed
limit on the aggregate power of the simulated chargers, not
as a verified physical limit for Depot 6.

At every time step:

- Total simulated charging power must not exceed
  `ev_charging_power_limit_kw`.
- Each vehicle's charging power must not exceed its recorded
  or assumed vehicle charging capability.
- Each vehicle's charging power must not exceed the power
  available from its assigned charger.
- A vehicle must not charge when absent, fully charged, or
  disconnected from a charger.

The initial value of `ev_charging_power_limit_kw` must be
selected and documented before experiments. Its sensitivity
should be tested.

Do not calculate the limit as `capacity_kva - ev_load` unless
the units, power factor, background load, and meanings of the
source fields justify that calculation.

Do not add measured historical EV load to simulated charging
load unless the model explicitly represents separate loads
and avoids double-counting.

## 6. Reward and Evaluation

### Reward components

The proposed reward may include:
- Electricity cost.
- Penalty for unmet departure energy requirements.
- Penalty for violating the depot power constraint.

Penalty weights and cost units must be specified before
training. If the tariff is only relative, results must be
reported as relative-cost comparisons rather than monetary
costs.

### Evaluation metrics

- Total energy cost or relative-cost score.
- Percentage of vans meeting departure energy requirements.
- Peak simulated charging power.
- Charger utilization.
- Number and magnitude of power-limit violations.

All methods must be evaluated on comparable scenarios and
vehicle schedules.

## 7. Evidence and Assumption Rules

Every input must be labelled as one of:
- Empirical: directly recorded in a source dataset.
- Derived: calculated from documented empirical inputs.
- Assumed: selected for the experimental scenario.
- Unresolved: insufficient evidence to define it responsibly.

Do not present assumptions as measured UKPN values.
Report data limitations and use sensitivity analysis to test
important assumptions.

## 8. Open Decisions Before Full Implementation

1. Define a consistent depot power constraint in kW.
2. Choose and document arrival/departure and SoC distributions.
3. Define the departure energy requirement.
4. Specify charger power and vehicle compatibility.
5. Define the tariff scenario and reward weights.
6. Finalize feasible charging actions.
7. Define episode initialization and evaluation procedures.

## 9. Immediate Next Step

Implement a small, deterministic simulator first. Validate
vehicle presence, energy updates, charger occupancy, departure
deadlines, and power constraints before training PPO.
