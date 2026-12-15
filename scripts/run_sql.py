"""Run every query in sql/ against the SQLite database and save CSV outputs.

Usage::

    python scripts/run_sql.py [--db data/processed/ukpn.sqlite] [--out results/sql]

Build the database first with scripts/build_sqlite.py.
"""

import argparse
import csv
import sqlite3
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = REPO_ROOT / "data" / "processed" / "ukpn.sqlite"
SQL_DIR = REPO_ROOT / "sql"
DEFAULT_OUT = REPO_ROOT / "results" / "sql"


def main():
    parser = argparse.ArgumentParser(description="Run sql/*.sql and save CSV results.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    if not args.db.exists():
        sys.exit(f"Database not found: {args.db.name}. Run scripts/build_sqlite.py first.")
    args.out.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(f"file:{args.db}?mode=ro", uri=True) as con:
        for sql_file in sorted(SQL_DIR.glob("*.sql")):
            cur = con.execute(sql_file.read_text(encoding="utf-8"))
            header = [d[0] for d in cur.description]
            rows = cur.fetchall()
            out = args.out / f"{sql_file.stem}.csv"
            with out.open("w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f, lineterminator="\n")
                writer.writerow(header)
                writer.writerows(rows)
            print(f"{sql_file.name:38} -> {out.relative_to(REPO_ROOT) if out.is_relative_to(REPO_ROOT) else out}"
                  f" ({len(rows)} rows)")


if __name__ == "__main__":
    main()
