"""Build a local SQLite database from the UKPN Optimise Prime files.

Tables
------
depot_load_raw  ``depot_load.csv`` as published, plus its file row number.
depot_load      Cleaned records (rules in ``data/analysis_scope.md``,
                via ``src/load_data.py``) with derived time columns.
depots          Depot metadata events (Table 10 Kafka exports).
evehicles       Vehicle events (Table 14 Kafka export).
evtypes         EV type events (Table 13 Kafka export).

SQLite has no time-zone support, so UK local time columns
(``*_local``, Europe/London) are computed here in Python.

Usage::

    UKPN_DATA_DIR=/path/to/ukpn_data python scripts/build_sqlite.py \\
        [--db data/processed/ukpn.sqlite]
"""

import argparse
import json
import sqlite3
import sys
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from src.load_data import clean, load_raw  # noqa: E402
from src.paths import ukpn_file  # noqa: E402

DEFAULT_DB = REPO_ROOT / "data" / "processed" / "ukpn.sqlite"
LOCAL_TZ = "Europe/London"


def read_kafka(name):
    """Parse a Kafka-style export (``offset;timestamp;key;message``)."""
    path = ukpn_file(name)
    k = pd.read_csv(path, sep=";")
    msgs = pd.json_normalize(k["message"].map(json.loads).tolist())
    msgs.insert(0, "kafka_offset", k["offset"].to_numpy())
    msgs.insert(1, "kafka_ts_utc", pd.to_datetime(k["timestamp"], unit="ms", utc=True)
                .dt.strftime("%Y-%m-%d %H:%M:%S.%f").str[:-3].to_numpy())
    msgs.insert(2, "source_file", name)
    for col in msgs.columns:
        if msgs[col].map(lambda v: isinstance(v, (list, dict))).any():
            msgs[col] = msgs[col].map(json.dumps)
    return msgs


def depot_load_tables():
    raw = load_raw()
    staged = raw.rename(columns={"ev_load": "ev_load_kw",
                                 "final_headroom": "final_headroom_kva"})
    staged.insert(0, "file_row", range(1, len(staged) + 1))

    df, report = clean(raw)
    local = df["ts"].dt.tz_convert(LOCAL_TZ)
    out = pd.DataFrame({
        "depot_id": df["depot_id"].astype(int),
        "ts_utc": df["ts"].dt.strftime("%Y-%m-%d %H:%M:%S.%f").str[:-3],
        "date_utc": df["ts"].dt.strftime("%Y-%m-%d"),
        "date_local": local.dt.strftime("%Y-%m-%d"),
        "hour_local": local.dt.hour,
        "is_weekend_local": (local.dt.day_of_week >= 5).astype(int),
        "ev_load_kw": df["ev_load"],
        "capacity_kva": df["capacity_kva"],
        "final_headroom_kva": df["final_headroom"],
    })
    return staged, out, report


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    args = parser.parse_args()
    args.db.parent.mkdir(parents=True, exist_ok=True)
    if args.db.exists():
        args.db.unlink()

    staged, clean_df, report = depot_load_tables()
    depots = pd.concat([read_kafka("depots_202106.csv"), read_kafka("depots_202207.csv")],
                       ignore_index=True)
    evehicles = read_kafka("evehicles_202207.csv")
    evtypes = read_kafka("evtypes_202110.csv")

    with sqlite3.connect(args.db) as con:
        staged.to_sql("depot_load_raw", con, index=False)
        clean_df.to_sql("depot_load", con, index=False)
        depots.to_sql("depots", con, index=False)
        evehicles.to_sql("evehicles", con, index=False)
        evtypes.to_sql("evtypes", con, index=False)
        con.executescript("""
            CREATE INDEX ix_load_depot_ts ON depot_load(depot_id, ts_utc);
            CREATE INDEX ix_load_depot_date ON depot_load(depot_id, date_utc);
            CREATE INDEX ix_raw_key ON depot_load_raw(depot_id, ev_load_timestamp);
        """)
        counts = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                  for t in ("depot_load_raw", "depot_load", "depots", "evehicles", "evtypes")}

    print("cleaning:", report)
    print("tables:", counts)
    print("database:", args.db.relative_to(REPO_ROOT) if args.db.is_relative_to(REPO_ROOT) else args.db.name)


if __name__ == "__main__":
    main()
