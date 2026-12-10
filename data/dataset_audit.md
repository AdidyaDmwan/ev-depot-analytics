# UKPN Optimise Prime Dataset Audit

## Purpose

This audit identifies which UK Power Networks (UKPN) Optimise Prime
data can inform a data-grounded, single-depot electric van charging
simulator.

Evidence is classified as:
- **Verified:** supported by inspected source data or official documentation.
- **Partial:** some evidence is available, but linkage or interpretation remains incomplete.
- **Unconfirmed:** not established by the inspected sources.
- **Assumption:** a simulation input that is not claimed to be observed data.

## Audit Table

| Simulator requirement | Source | Verified findings | Status | Remaining action |
|---|---|---|---|---|
| Depot EV load | `depot_load.csv` | 1,112,710 rows, 5 columns, 11 depot IDs; `ev_load` is in kW; 12,180 timestamps are blank | Partial | Select usable periods and inspect timestamp quality and sampling intervals |
| Depot connection capacity | `depots_202207.csv` and `depots_202106.csv` | Depot 6 metadata reports 250 kVA connection capacity and a 25 kW buffer; the 2022 record reports profiled-connection optimisation enabled | Verified for metadata | Do not treat 250 kVA as the only operational limit |
| Time-varying capacity profile | `profiled_connections_202207.csv` | Depot 6 has 12,374 records with `profiled_connection` origin; observed capacities are 100, 110, 120, and 130 kVA; observed profile dates range from 4 to 29 July 2022 | Verified for observed records | Resolve overlapping records and reconstruct the effective profile before simulation |
| `capacity_kva` and `final_headroom` meaning | Official UKPN Data Sets Guidance Document, Tables 27 and 23 | `capacity_kva` is agreed depot supply capacity in kVA; `final_headroom` is remaining capacity in kVA after accounting for EV load. Profiled connections limit site capacity including EV and background load | Verified definitions | Exact calculation and row-level relationship between fields still need confirmation |
| Tariff or energy price | `load_profiles_dataset.csv` | Hourly Royal Mail depot profiles include `tariff_norm`; official local README says it is normalized against the minimum tariff in the dataset | Partial | Do not treat normalized values as actual monetary prices; verify relevance to the selected depot and period |
| Vehicle battery capacity | `evtypes_202110.csv` and `evehicles_202207.csv` | EV type 6 has a 50 kWh battery; Depot 6 vehicle IDs 701 and 703 are mapped to type 6 in the July 2022 event export | Partial | Confirm the type record's applicability to the selected simulation period and whether the vehicle export represents the complete fleet |
| Vehicle charging power | `evtypes_202110.csv` and `evehicles_202207.csv` | EV type 6 specifies a minimum charging rate of 0.7 kW and maximum of 7.3 kW; Depot 6 vehicle IDs 701 and 703 map to type 6 in the inspected export | Partial | Confirm applicability to the selected simulation period; do not assume these are the only Depot 6 vehicles |
| Charger count and availability | `chargepoints_202206.csv` and site metadata | File contains repeated event records; earlier count of 47 IDs is not reconciled with the latest record counts | Unconfirmed | Reconstruct unique charger entities and operational status for the selected depot |
| Vehicle arrival/return times | Trip records and charging telemetry | Relevant files have been identified, but linkage to the selected depot and vehicle population is not established | Unconfirmed | Verify keys, coverage, and linkage before using observed arrival times |
| Vehicle departure deadlines | Trip records | Complete departure deadlines for the selected depot scenario have not been established | Unconfirmed | Use observed deadlines only if validated; otherwise declare simulation assumptions |
| Initial state of charge (SoC) | Charging telemetry and vehicle records | Complete initial-SoC coverage for the selected scenario has not been established | Unconfirmed | Verify available fields or define explicit assumptions |
| Required departure energy | Derived from battery capacity, SoC, and operational requirements | No complete observed field has been established | Unconfirmed | Define the requirement transparently as an assumption if unavailable |
| Building/background load | `building_load_measures_202207.csv` | Earlier inspection found Depot 6 measurements; Unit23 had 2,895 reliable 15-minute means with a mean near 51.69 kW | Partial | Verify device identity, units, alignment, and suitability for the chosen period |
| Time resolution | Multiple UKPN files | Inspected sources include hourly and finer-grained measurements; profiled connections may vary at 30-minute granularity | Partial | Preserve source timestamps and document any resampling |

## Verified Depot 6 Vehicle Findings

- `evehicles_202207.csv` contains 5 event records for 5 unique vehicle IDs.
- Two records are associated with Depot 6: vehicle IDs 701 and 703.
- Both records have `ElectricVehicleTypeId` 6, `IsDeleted` false, and operation `Insert`, with timestamps on 7 July 2022.
- `evtypes_202110.csv` contains a record for EV type 6 dated 27 October 2021. It specifies a battery capacity of 50 kWh, a maximum charging rate of 7.3 kW, and a minimum charging rate of 0.7 kW.
- These findings establish a vehicle-to-type mapping for the two inspected records, but do not establish that the export contains the complete Depot 6 fleet or that these were the only vehicles active throughout the simulation period.

## Verified Depot 6 Capacity Findings

- Depot metadata reports a 250 kVA connection capacity and a 25 kW buffer.
- The July 2022 profiled-connection event export contains 12,374 records for Depot 6 with origin `profiled_connection`.
- The observed profile capacity values are 100, 110, 120, and 130 kVA.
- The observed profile date range is 4 July to 29 July 2022.
- These are event-record counts, not counts of unique time intervals. Overlapping records and configuration changes must be resolved before reconstructing an effective schedule.
- According to the official UKPN guidance, profiled connections constrain total site load, including EV and background load. They are not simply an EV-only charging limit.
- Do not assume `final_headroom = capacity_kva - ev_load`: the documented units differ (kVA and kW), and the exact calculation has not been established.

## Data Integrity Rules

1. Do not treat missing variables as observed data.
2. Separate observed data, derived variables, and simulation assumptions.
3. Do not equate kVA with kW without documenting the relevant electrical assumptions.
4. Do not treat normalized tariff values as actual monetary prices.
5. Do not assume all vehicles and chargers support the same charging power.
6. Do not assume UK depot data represent Indonesian operating conditions.
7. Record source filenames, units, missing values, time coverage, and vehicle/depot linkage.
8. Treat event exports as event histories; do not assume each row represents a unique active entity or interval.
9. Keep a record of the transformations used to produce simulator inputs.

## Next Audit Tasks

1. Reconstruct the effective Depot 6 capacity profile for the selected simulation period.
2. Confirm which depot load and background-load records can be aligned with that period.
3. Resolve the unique charger count and vehicle configuration for the chosen scenario.
4. Identify which operational variables must remain simulation assumptions.
5. Finalize empirical inputs before implementing the simulator.
