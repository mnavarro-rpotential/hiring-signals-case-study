"""Hiring Signals monthly pipeline.

Usage:
    python -m pipeline.run                 # all tasks, in order
    python -m pipeline.run --task build    # one task

Loads Beacon postings and the Ledger registry into a
DuckDB warehouse, builds the AI-share-of-hiring table.
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import os
from pathlib import Path

import duckdb
import yaml

ROOT = Path(__file__).resolve().parents[1]
LANDING = Path(os.environ.get("HS_LANDING", ROOT / "landing"))
REFERENCE = Path(os.environ.get("HS_REFERENCE", ROOT / "reference"))
DB_PATH = Path(os.environ.get("HS_DB", ROOT / "warehouse.duckdb"))
CONFIG = ROOT / "config"
PERIOD = os.environ.get("HS_PERIOD", "2026-Q3")   # TODO: derive "last complete quarter" from today


def cfg(name):
    return yaml.safe_load((CONFIG / name).read_text())


def connect():
    con = duckdb.connect(str(DB_PATH))
    for s in ["ref", "bronze", "silver", "gold"]:
        con.execute(f"CREATE SCHEMA IF NOT EXISTS {s}")
    con.execute(r"""
        CREATE OR REPLACE MACRO norm_name(s) AS
            trim(regexp_replace(
                regexp_replace(lower(s), '[^a-z0-9 ]', ' ', 'g'),
                '\b(inc|llc|corp|corporation|co|ltd|gmbh|ag|sa|sas|pty|plc|holdings)\b|\s+', ' ', 'g'))
    """)
    return con


# --------------------------------------------------------------------------------- tasks
def load_reference(con):
    reg = sorted(glob.glob(str(LANDING / "ledger" / "registry_*.csv")))[-1]
    con.execute(f"""CREATE OR REPLACE TABLE ref.registry AS
        SELECT *, norm_name(legal_name) AS norm FROM read_csv('{reg}', all_varchar=true)""")
    con.execute(f"CREATE OR REPLACE TABLE ref.soc_2018 AS SELECT * FROM read_csv('{REFERENCE}/soc_2018.csv', all_varchar=true)")
    return con.execute("SELECT count(*) FROM ref.registry").fetchone()[0]


def load_vendor(con):
    con.execute(f"""CREATE OR REPLACE TABLE bronze.beacon_postings AS
        SELECT *, now() AS _ingested_at
        FROM read_parquet('{LANDING}/beacon/delivery=*/postings/*.parquet', hive_partitioning=true)""")
    return con.execute("SELECT count(*) FROM bronze.beacon_postings").fetchone()[0]


TASKS = {"load_reference": load_reference, "load_vendor": load_vendor}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", choices=list(TASKS))
    args = ap.parse_args()
    for t in ([args.task] if args.task else list(TASKS)):
        con = connect()
        print(t, TASKS[t](con))
        con.close()


if __name__ == "__main__":
    main()
