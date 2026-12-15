"""Load and clean UKPN Optimise Prime ``depot_load.csv``.

Implements the cleaning rules in ``data/analysis_scope.md``:

1. Drop rows with a blank ``ev_load_timestamp``.
2. Parse timestamps as UTC and deduplicate on (``depot_id``, ``ts``),
   keeping the first row in file order.
3. Treat ``capacity_kva == 0`` as invalid (set to missing).
4. Keep kW (``ev_load``) and kVA (``capacity_kva``, ``final_headroom``)
   separate; no unit conversion is done here.
"""

import pandas as pd

from src.paths import ukpn_file

KEY = ["depot_id", "ts"]


def load_raw():
    """Return ``depot_load.csv`` exactly as published (no cleaning)."""
    return pd.read_csv(ukpn_file("depot_load.csv"), dtype={"depot_id": "Int64"})


def clean(raw):
    """Apply cleaning rules 1-3 and return (clean_df, report_dict)."""
    report = {"raw_rows": len(raw)}
    has_ts = raw["ev_load_timestamp"].notna()
    report["dropped_blank_timestamp"] = int((~has_ts).sum())

    df = raw[has_ts].copy()
    df["ts"] = pd.to_datetime(
        df["ev_load_timestamp"], format="ISO8601", utc=True
    )
    before = len(df)
    df = df.drop_duplicates(KEY, keep="first")
    report["dropped_duplicates"] = before - len(df)

    zero_cap = df["capacity_kva"].eq(0)
    report["capacity_zero_set_missing"] = int(zero_cap.sum())
    df.loc[zero_cap, "capacity_kva"] = float("nan")

    df = (df.drop(columns="ev_load_timestamp")
            .sort_values(KEY)
            .reset_index(drop=True))
    report["clean_rows"] = len(df)
    return df, report


def load_clean():
    """Load ``depot_load.csv`` and apply the cleaning rules."""
    return clean(load_raw())


def to_regular_grid(df, depot_id, freq="15min"):
    """Mean of the irregular records in each ``freq`` bin for one depot.

    Bins with no records stay missing (no interpolation across gaps).
    ``capacity_kva`` is the minimum valid value in the bin.
    """
    d = df[df["depot_id"] == depot_id].set_index("ts")
    grid = d["ev_load"].resample(freq).mean().to_frame("ev_load_kw")
    grid["records"] = d["ev_load"].resample(freq).size()
    grid["capacity_kva"] = d["capacity_kva"].resample(freq).min()
    return grid
