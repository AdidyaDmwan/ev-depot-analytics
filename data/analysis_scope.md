# Analysis Scope

This note fixes which part of the UKPN Optimise Prime data the portfolio
analysis uses and why. Checks behind these choices are in
`notebooks/01_data_quality.ipynb`.

## Data used

| File | Role | Status |
|---|---|---|
| `depot_load.csv` (Table 27) | Observed depot EV load (kW), recorded capacity (kVA), headroom (kVA) | Checked in notebook 01 |
| `depots_202106.csv`, `depots_202207.csv` (Table 10) | Depot 6 connection capacity, buffer, profiled-connection flag | Checked in notebook 01 |
| `profiled_connections_202205/06/07.csv` (Table 23) | Depot 6 profiled capacity events | Counts verified; profile reconstruction pending |
| `evtypes_202110.csv`, `evehicles_202207.csv` (Tables 13–14) | EV type 6 battery and charge-rate limits; Depot 6 vehicle IDs | Verified (see `data/dataset_audit.md`) |
| `building_load_measures_202207.csv` (Table 19) | Background load candidate | Not yet analysed |

Raw files stay outside the repository. Their folder is set through
`UKPN_DATA_DIR` or `configs/paths.yaml` (template:
`configs/paths.example.yaml`).

## Subset

- **Reference depot:** Depot 6. It has the most complete linked evidence:
  connection metadata, profiled-connection records, vehicle-to-type
  mapping, and a long load record.
- **Table-level quality checks:** all 11 depots, to show that the issues
  found (blank timestamps, duplicates, gaps) are not Depot 6-specific.
- **Time window for Depot 6:** 2021-05-27 to 2022-07-26 UTC (full
  coverage). Notebook 01 shows two capacity regimes:
  - mostly 250 kVA in 2021 (with profiled periods in Jul, Sep and
    Oct 2021);
  - mostly profiled values (44–250 kVA) from Feb to Jun 2022.

  The window for simulator calibration will be chosen in the exploratory
  notebook (02). Both regimes should be represented, or the choice of
  one justified.

## Cleaning rules adopted

1. Drop rows with a blank `ev_load_timestamp` (12,180 rows, all with zero
   load).
2. Deduplicate on (`depot_id`, timestamp), keeping the first row in file
   order (15,624 surplus rows; `ev_load` never conflicts).
3. Treat `capacity_kva` = 0 as invalid, not as a real limit.
4. Keep kW and kVA separate. No power-factor conversion unless justified
   and documented.
5. Resample to the 15-minute simulator step with a documented rule. Do not
   interpolate across gaps longer than 1 hour.

## Out of scope

- Depots 10 and 11: one week of data, all zero load.
- Monetary electricity costs. `tariff_norm` is a relative signal only.
- Any claim about Indonesian depot conditions.
