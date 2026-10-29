"""Hiring Signals monthly pipeline.

Usage:
    python -m pipeline.run                 # all tasks, in order
    python -m pipeline.run --task build    # one task (this is how the Databricks job calls it)

Loads Beacon postings, Wexmoor job orders, the Ledger registry and the LLM title labels into a
DuckDB warehouse, builds the AI-share-of-hiring table and writes customer report JSON.
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import os
import subprocess
import time
from pathlib import Path

import duckdb
import yaml

ROOT = Path(__file__).resolve().parents[1]
LANDING = Path(os.environ.get("HS_LANDING", ROOT / "landing"))
REFERENCE = Path(os.environ.get("HS_REFERENCE", ROOT / "reference"))
DB_PATH = Path(os.environ.get("HS_DB", ROOT / "warehouse.duckdb"))
REPORTS = Path(os.environ.get("HS_REPORTS", ROOT / "reports"))
RUN_LOG = Path(os.environ.get("HS_RUN_LOG", ROOT / "logs" / "pipeline_runs.jsonl"))
CONFIG = ROOT / "config"
PERIOD = os.environ.get("HS_PERIOD", "2026-Q3")   # TODO: derive "last complete quarter" from today

NORM_NAME_MACRO = r"""
    CREATE OR REPLACE MACRO norm_name(s) AS
        trim(regexp_replace(
            regexp_replace(lower(s), '[^a-z0-9 ]', ' ', 'g'),
            '\b(inc|llc|corp|corporation|co|ltd|gmbh|ag|sa|sas|pty|plc|holdings)\b|\s+', ' ', 'g'))
"""

# Raw labeler output -> boolean. v3 answered Yes/No; v4 returns JSON (see notebooks/label_titles.py).
TITLE_LABEL_CASE = """
    CASE WHEN lower(trim(raw)) IN ('yes', 'true') THEN true
         WHEN raw LIKE '{"label": "builds_ai"%' THEN true
         ELSE false END"""


def cfg(name):
    return yaml.safe_load((CONFIG / name).read_text())



def quarter_label(day: dt.date) -> str:
    return f"{day.year}-Q{(day.month - 1) // 3 + 1}"


def last_complete_quarter(today: dt.date) -> str:
    """The quarter before the one `today` falls in. Not wired up yet: see the PERIOD TODO."""
    first_of_quarter = dt.date(today.year, 3 * ((today.month - 1) // 3) + 1, 1)
    return quarter_label(first_of_quarter - dt.timedelta(days=1))


def connect():
    con = duckdb.connect(str(DB_PATH))
    for s in ["ref", "bronze", "silver", "gold"]:
        con.execute(f"CREATE SCHEMA IF NOT EXISTS {s}")
    con.execute(NORM_NAME_MACRO)
    return con


# --------------------------------------------------------------------------------- tasks
def load_reference(con):
    reg = sorted(glob.glob(str(LANDING / "ledger" / "registry_*.csv")))[-1]
    con.execute(f"""CREATE OR REPLACE TABLE ref.registry AS
        SELECT *, norm_name(legal_name) AS norm FROM read_csv('{reg}', all_varchar=true)""")
    con.execute(f"CREATE OR REPLACE TABLE ref.crm_accounts AS SELECT * FROM read_csv('{LANDING}/crm/accounts.csv')")
    con.execute(f"CREATE OR REPLACE TABLE ref.soc_2018 AS SELECT * FROM read_csv('{REFERENCE}/soc_2018.csv', all_varchar=true)")
    con.execute(f"CREATE OR REPLACE TABLE ref.soc_2010_to_2018 AS SELECT * FROM read_csv('{REFERENCE}/soc_2010_to_2018.csv', all_varchar=true)")
    con.execute(f"CREATE OR REPLACE TABLE ref.isco08 AS SELECT * FROM read_csv('{REFERENCE}/isco08.csv', all_varchar=true)")
    con.execute(f"CREATE OR REPLACE TABLE ref.isco08_to_soc2010 AS SELECT * FROM read_csv('{REFERENCE}/isco08_to_soc2010.csv', all_varchar=true)")
    branches = cfg("branches.yaml")
    con.execute("CREATE OR REPLACE TABLE ref.branches (branch_code VARCHAR, state VARCHAR)")
    con.executemany("INSERT INTO ref.branches VALUES (?, ?)", list(branches.items()))
    return con.execute("SELECT count(*) FROM ref.registry").fetchone()[0]


def load_vendor(con):
    con.execute("""CREATE TABLE IF NOT EXISTS bronze.loaded_deliveries (delivery_date DATE, loaded_at TIMESTAMP)""")
    done = {r[0].isoformat() for r in con.execute("SELECT delivery_date FROM bronze.loaded_deliveries").fetchall()}
    n = 0
    for d in sorted(glob.glob(str(LANDING / "beacon" / "delivery=*"))):
        ddate = d.split("delivery=")[1]
        if ddate in done:
            continue
        for part in sorted(glob.glob(f"{d}/postings/part-*.parquet")):
            exists = con.execute("SELECT count(*) FROM information_schema.tables WHERE table_schema='bronze' AND table_name='beacon_postings'").fetchone()[0]
            sel = f"SELECT *, DATE '{ddate}' AS _delivery_date, now() AS _ingested_at FROM read_parquet('{part}')"
            if not exists:
                con.execute(f"CREATE TABLE bronze.beacon_postings AS {sel}")
            else:
                con.execute(f"INSERT INTO bronze.beacon_postings {sel}")
            n += con.execute(f"SELECT count(*) FROM read_parquet('{part}')").fetchone()[0]
        con.execute("INSERT INTO bronze.loaded_deliveries VALUES (?, now())", [ddate])
    return n


def load_partner(con):
    """Wexmoor sends a full extract every month. We keep every extract and use the latest."""
    us = sorted(glob.glob(str(LANDING / "wexmoor" / "us" / "joborders_*.csv")))[-1]
    eu = sorted(glob.glob(str(LANDING / "wexmoor" / "eu" / "orders_eu_*.csv")))[-1]
    export_date = Path(us).stem.split("_")[-1]
    con.execute("""CREATE TABLE IF NOT EXISTS bronze.wexmoor_orders (
        order_id VARCHAR, region VARCHAR, branch_code VARCHAR, client_id VARCHAR, client_name VARCHAR,
        client_ledger_id VARCHAR, title VARCHAR, occupation VARCHAR, order_date_raw VARCHAR, headcount INTEGER,
        status VARCHAR, published VARCHAR, public_ref VARCHAR, contact_name VARCHAR, contact_email VARCHAR,
        _export_date DATE, _ingested_at TIMESTAMP)""")
    con.execute(f"""INSERT INTO bronze.wexmoor_orders
        SELECT ORDER_NO, 'US', BRANCH, ACCT_NO, ACCT_NAME, ACCT_TOP_LEDGER_ID, JOB_TITLE, SOC_CODE,
               ORDER_DATE, HEADCOUNT, ORDER_STATUS, PUBLIC_FLAG, PUBLIC_REF, CONTACT_NAME, CONTACT_EMAIL,
               DATE '{export_date}', now()
        FROM read_csv('{us}', all_varchar=true)""")
    con.execute(f"""INSERT INTO bronze.wexmoor_orders
        SELECT order_ref, 'EU', branch, client_ref, client_name, client_group_ledger_id, job_title,
               occupation_isco, created_on, headcount, status, published, ad_ref, contact_name,
               contact_email, DATE '{export_date}', now()
        FROM read_csv('{eu}', delim=';', all_varchar=true)""")
    return con.execute(f"SELECT count(*) FROM bronze.wexmoor_orders WHERE _export_date = DATE '{export_date}'").fetchone()[0]


def load_labels(con):
    con.execute(f"""CREATE OR REPLACE TABLE bronze.llm_title_labels AS
        SELECT * FROM read_parquet('{LANDING}/llm_title_labels/*/labels.parquet', hive_partitioning=true)""")
    return con.execute("SELECT count(*) FROM bronze.llm_title_labels").fetchone()[0]


def build(con):
    ai = cfg("ai_roles.yaml")
    skill_list = "[" + ",".join(f"'{s}'" for s in ai["ai_skill_ids"]) + "]"
    soc_list = ",".join(f"'{s}'" for s in ai["ai_soc_codes"])

    # latest version of each posting
    con.execute("""CREATE OR REPLACE TABLE silver.postings AS
        SELECT * EXCLUDE (rn) FROM (
            SELECT *, row_number() OVER (PARTITION BY posting_id ORDER BY updated_at DESC) AS rn
            FROM bronze.beacon_postings) WHERE rn = 1""")

    # LLM title labels: take the most recent answer per title
    con.execute(f"""CREATE OR REPLACE TABLE silver.title_labels AS
        WITH latest AS (SELECT title_norm, arg_max(raw_output, generated_at) AS raw FROM bronze.llm_title_labels GROUP BY 1)
        SELECT title_norm, {TITLE_LABEL_CASE} AS is_ai
        FROM latest""")

    con.execute(f"""CREATE OR REPLACE TABLE silver.postings_flagged AS
        SELECT p.posting_id, p.post_date, p.employer_id, p.employer_name, p.state, p.title_norm,
               coalesce(l.is_ai, false) OR list_has_any(p.skill_ids, {skill_list}::VARCHAR[]) AS is_ai
        FROM silver.postings p LEFT JOIN silver.title_labels l USING (title_norm)""")

    # Wexmoor orders from the latest extract
    con.execute("""CREATE OR REPLACE TABLE silver.wexmoor_orders AS
        SELECT o.*, b.state AS branch_state,
               try_strptime(order_date_raw, ['%m/%d/%Y', '%m.%d.%Y'])::DATE AS order_date
        FROM bronze.wexmoor_orders o LEFT JOIN ref.branches b USING (branch_code)
        WHERE _export_date = (SELECT max(_export_date) FROM bronze.wexmoor_orders)""")
    con.execute(f"""CREATE OR REPLACE TABLE silver.wexmoor_orders_flagged AS
        WITH us AS (
            SELECT o.order_id, o.order_date, o.client_name, o.branch_state, s.soc_2018
            FROM silver.wexmoor_orders o JOIN ref.soc_2018 s ON s.soc_2018 = o.occupation
            WHERE o.region = 'US'),
        eu AS (
            SELECT o.order_id, o.order_date, o.client_name, o.branch_state, y.soc_2018
            FROM silver.wexmoor_orders o
            JOIN ref.isco08 i ON i.label = o.occupation
            JOIN ref.isco08_to_soc2010 x ON x.isco_08 = i.isco_08
            JOIN ref.soc_2010_to_2018 y ON y.soc_2010 = x.soc_2010
            WHERE o.region = 'EU')
        SELECT *, soc_2018 IN ({soc_list}) AS is_ai FROM us
        UNION ALL
        SELECT *, soc_2018 IN ({soc_list}) AS is_ai FROM eu""")

    # company resolution: exact normalized name, then first word + state
    con.execute("""CREATE OR REPLACE TABLE silver.company_matches AS
        WITH names AS (
            SELECT DISTINCT employer_name AS name, state FROM silver.postings_flagged WHERE employer_id <> 'BE00000000'
            UNION
            SELECT DISTINCT client_name, branch_state FROM silver.wexmoor_orders_flagged),
        exact AS (
            SELECT n.name, n.state, r.registry_id, 'exact' AS method
            FROM names n JOIN ref.registry r ON norm_name(n.name) = r.norm),
        fallback AS (
            SELECT n.name, n.state, arg_max(r.registry_id, r.employee_count::INT) AS registry_id, 'first_word_state' AS method
            FROM names n JOIN ref.registry r
              ON split_part(norm_name(n.name), ' ', 1) = split_part(r.norm, ' ', 1) AND n.state = r.hq_state
            WHERE NOT EXISTS (SELECT 1 FROM exact e WHERE e.name = n.name AND e.state IS NOT DISTINCT FROM n.state)
            GROUP BY 1, 2)
        SELECT m.*, coalesce(r.ultimate_parent_registry_id, r.registry_id) AS family_id
        FROM (SELECT * FROM exact UNION ALL SELECT * FROM fallback) m
        JOIN ref.registry r USING (registry_id)""")

    con.execute("""CREATE OR REPLACE TABLE silver.hiring_signals AS
        SELECT m.family_id, p.post_date AS signal_date, p.is_ai, 'beacon' AS source
        FROM silver.postings_flagged p
        JOIN silver.company_matches m ON m.name = p.employer_name AND m.state IS NOT DISTINCT FROM p.state
        UNION ALL
        SELECT m.family_id, a.order_date, a.is_ai, 'wexmoor'
        FROM silver.wexmoor_orders_flagged a
        JOIN silver.company_matches m ON m.name = a.client_name AND m.state IS NOT DISTINCT FROM a.branch_state""")

    peers = cfg("peers.yaml")["industrial_automation"]
    con.execute("CREATE OR REPLACE TEMP TABLE peer_names (name VARCHAR)")
    con.executemany("INSERT INTO peer_names VALUES (?)", [[p] for p in peers])
    con.execute(f"""CREATE OR REPLACE TABLE gold.company_ai_hiring_share AS
        WITH q AS (
            SELECT family_id, year(signal_date) || '-Q' || quarter(signal_date) AS period,
                   count(*) FILTER (WHERE is_ai) AS ai_postings, count(*) AS total_postings
            FROM silver.hiring_signals GROUP BY 1, 2),
        peer_ids AS (
            SELECT DISTINCT coalesce(r.ultimate_parent_registry_id, r.registry_id) AS family_id
            FROM peer_names p JOIN ref.registry r ON norm_name(p.name) = r.norm),
        scored AS (
            SELECT q.*, ai_postings / total_postings AS ai_share FROM q JOIN peer_ids USING (family_id)
            WHERE period = '{PERIOD}')
        SELECT s.family_id AS company_id, r.legal_name AS company_name, s.period, s.ai_postings, s.total_postings,
               round(s.ai_share, 4) AS ai_share, 'industrial_automation' AS peer_group,
               round(median(s.ai_share) OVER (), 4) AS peer_median_share,
               round((s.ai_share - median(s.ai_share) OVER ()) * 100, 2) AS gap_pp,
               rank() OVER (ORDER BY s.ai_share DESC) AS rank, count(*) OVER () AS n_peers,
               now() AS built_at
        FROM scored s JOIN ref.registry r ON r.registry_id = s.family_id""")
    return con.execute("SELECT count(*) FROM gold.company_ai_hiring_share").fetchone()[0]


def publish(con):
    REPORTS.mkdir(parents=True, exist_ok=True)
    rows = con.execute("""
        SELECT a.account_name, g.* FROM ref.crm_accounts a
        JOIN ref.registry r ON norm_name(a.account_name) = r.norm
        JOIN gold.company_ai_hiring_share g ON g.company_id = coalesce(r.ultimate_parent_registry_id, r.registry_id)
    """).fetchdf()
    today = os.environ.get("HS_TODAY", dt.date.today().isoformat())
    for rec in rows.to_dict("records"):
        out = {"company": rec["company_name"], "period": rec["period"], "ai_share_of_hiring": rec["ai_share"],
               "ai_postings": int(rec["ai_postings"]), "total_postings": int(rec["total_postings"]),
               "peer_median": rec["peer_median_share"], "rank": int(rec["rank"]), "n_peers": int(rec["n_peers"]),
               "generated_at": today}
        slug = rec["account_name"].lower().replace(" ", "_")
        (REPORTS / f"{slug}_{today}.json").write_text(json.dumps(out, indent=2))
    return len(rows)


TASKS = {"load_reference": load_reference, "load_vendor": load_vendor, "load_partner": load_partner,
         "load_labels": load_labels, "build": build, "publish": publish}
RETRIES = {"load_partner": 2}   # mirrors jobs/hiring_signals.job.yml


def git_sha():
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        return "unknown"


def log(entry):
    RUN_LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(RUN_LOG, "a") as f:
        f.write(json.dumps(entry, default=str) + "\n")


def run_task(name, run_id):
    for attempt in range(1, RETRIES.get(name, 0) + 2):
        start = time.time()
        started_at = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        try:
            con = connect()
            rows = TASKS[name](con)
            con.close()
            log(dict(run_id=run_id, task=name, attempt=attempt, status="SUCCEEDED", rows=rows,
                     started_at=started_at,
                     duration_s=round(time.time() - start, 1), git_sha=git_sha()))
            return
        except Exception as e:  # noqa: BLE001
            log(dict(run_id=run_id, task=name, attempt=attempt, status="FAILED", error=f"{type(e).__name__}: {e}",
                     started_at=started_at,
                     duration_s=round(time.time() - start, 1), git_sha=git_sha()))
            if attempt > RETRIES.get(name, 0):
                raise


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", choices=list(TASKS))
    args = ap.parse_args()
    run_id = os.environ.get("HS_RUN_ID", dt.datetime.now().strftime("%Y%m%d%H%M%S"))
    for t in ([args.task] if args.task else list(TASKS)):
        run_task(t, run_id)


if __name__ == "__main__":
    main()
