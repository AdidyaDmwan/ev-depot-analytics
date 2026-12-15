# SQL analysis

SQLite queries over the cleaned UKPN Optimise Prime depot load data.
Each `.sql` file starts with a header comment that states its question,
the tables it uses and the shape of its output.

## Run

```bash
export UKPN_DATA_DIR=/path/to/ukpn_data
.venv/bin/python scripts/build_sqlite.py   # -> data/processed/ukpn.sqlite (git-ignored)
.venv/bin/python scripts/run_sql.py        # -> results/sql/*.csv
```

## Tables

| Table | Source | Notes |
|---|---|---|
| `depot_load_raw` | `depot_load.csv` | As published, plus `file_row` |
| `depot_load` | `depot_load.csv` | Cleaned (`src/load_data.py`); adds `date_utc`, `date_local`, `hour_local`, `is_weekend_local` |
| `depots` | `depots_202106.csv`, `depots_202207.csv` | Kafka events, JSON fields flattened |
| `evehicles` | `evehicles_202207.csv` | Kafka events |
| `evtypes` | `evtypes_202110.csv` | Kafka events |

SQLite has no time-zone support. UK local time columns (Europe/London)
are therefore computed in Python when the database is built.

## Queries

| File | Question | Techniques |
|---|---|---|
| `01_coverage_per_depot.sql` | Records, days and time span per depot | aggregation |
| `02_raw_quality_summary.sql` | Blank timestamps and duplicates per depot | CTE, LEFT JOIN |
| `03_daily_peak_per_depot.sql` | Typical and highest daily peak per depot | CTE, `RANK()` |
| `04_hourly_profile_depot6.sql` | Depot 6 load by local hour, weekday vs weekend | 15-min binning, conditional aggregation |
| `05_top_peak_days_depot6.sql` | Top 10 peak days at Depot 6 | `ROW_NUMBER()` |
| `06_capacity_regime_depot6.sql` | Load under the 250 kVA vs profiled capacity regimes | `CASE WHEN`, window median |
| `07_depot6_vehicle_specs.sql` | Depot 6 vehicles with EV type specs | JOINs, latest-event pattern |
| `08_rolling_weekly_peak_depot6.sql` | 7-day rolling daily peak at Depot 6 | named `WINDOW`, `ROWS BETWEEN` |
