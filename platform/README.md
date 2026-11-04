# Workspace export: Hiring Signals

Exported on 2026-11-05 by Leo Marsh (data platform lead) from the Quillmark Labor Analytics
Databricks workspace `quillmark-analytics.workspace.example` (AWS, us-east-2, workspace ID
6051921418418893). It holds selected system tables, Unity Catalog `information_schema` views, and
the Jobs API settings of every job in the workspace. Activity covers 2026-09-01 00:00 to
2026-11-05 00:00 UTC; creation timestamps of older objects can be earlier.

All data, people, IDs, hostnames, IP addresses and prices are synthetic. The prices in
`list_prices` are made up for this exercise and are not Databricks list prices.

## Files

| Path | Source | Notes |
|---|---|---|
| `jobs/*.json` | Jobs API 2.2 `jobs/get`, one file per job | Retry settings (`max_retries`, `min_retry_interval_millis`) are not in any system table, so the settings JSON is included |
| `system_tables/lakeflow/jobs.csv`, `job_tasks.csv` | `system.lakeflow.jobs`, `.job_tasks` | One row per change; the latest `change_time` is the current definition |
| `system_tables/lakeflow/job_run_timeline.csv` | `system.lakeflow.job_run_timeline` | Runs longer than an hour are split into hourly rows; `result_state` is set only on a run's last row |
| `system_tables/lakeflow/job_task_run_timeline.csv` | `system.lakeflow.job_task_run_timeline` | One row per task attempt (each retry is a new task run), same hourly split |
| `system_tables/compute/clusters.csv` | `system.compute.clusters` | One row per change |
| `system_tables/compute/node_timeline.csv` | `system.compute.node_timeline` | Rolled up from per-minute to hourly averages; 2026-10-22 to 2026-11-04 only |
| `system_tables/billing/usage.csv` | `system.billing.usage` | Rolled up to one row per day, SKU, compute resource and tag set (`usage_quantity` summed) |
| `system_tables/billing/list_prices.csv` | `system.billing.list_prices` | Synthetic prices, USD per DBU |
| `system_tables/access/audit.csv` | `system.access.audit` | Workspace-level events; events emitted by scheduled job runs are left out (the timeline tables cover runs) |
| `system_tables/access/table_lineage.csv`, `column_lineage.csv` | `system.access.table_lineage`, `.column_lineage` | Rows whose source or target is in a `main.hs_*` schema |
| `information_schema/*.csv` | `system.information_schema` | `catalogs`, `schemata`, `tables`, `columns`, `catalog_privileges`, `schema_privileges`, `table_privileges`, `column_masks` |

CSV files have a header row. Timestamps are UTC. Struct, map and array columns are JSON strings
(in DuckDB: `json_extract_string(usage_metadata, '$.job_id')`). An empty field is NULL. Try
`duckdb -c "FROM 'system_tables/lakeflow/jobs.csv'"`, or pandas.

## Glossary

| Databricks term | Plain meaning | Snowflake | BigQuery |
|---|---|---|---|
| Job (Lakeflow Jobs) | A scheduled workflow of one or more tasks | Task graph | Scheduled query, Composer/Airflow DAG |
| Task | One step of a job (a script, notebook or query) | Task in a graph | DAG task |
| Run | One execution of a job; a task run is one attempt at a task, and a retry is a new task run | `TASK_HISTORY` row | Job or transfer run |
| All-purpose compute | A cluster people create and attach notebooks to; runs until stopped or auto-terminated; billed at a higher rate per DBU than jobs compute | A warehouse used interactively | A long-running Dataproc cluster |
| Jobs compute | A cluster created for one job run and deleted when it ends | Warehouse resumed for a task, then suspended | Ephemeral Dataproc cluster |
| Serverless | Compute Databricks runs for you, started on demand | Serverless tasks | On-demand slots |
| DBU | Databricks Unit, the billing unit of compute; price per DBU depends on the SKU | Credit | Slot-hour |
| Unity Catalog | The governance layer: object namespace, permissions, lineage, audit | Account object model and Horizon | IAM plus Dataplex |
| Catalog / schema / table | Three-level name `catalog.schema.table` | `database.schema.table` | `project.dataset.table` |
| Grants, `account users` | `GRANT privilege ON object TO principal`; `account users` is the built-in group of every user in the account | `GRANT ... TO ROLE PUBLIC` | IAM binding for all domain users |
| Column mask | A function that rewrites a column's values at query time depending on who reads it | Masking policy | Policy tags with data masking |
| System tables | Read-only tables Databricks maintains in the `system` catalog (billing, jobs, compute, audit, lineage) | `SNOWFLAKE.ACCOUNT_USAGE` | `INFORMATION_SCHEMA.JOBS`, billing export |
| Lineage | Reads and writes between tables, paths and columns, recorded with the job, notebook or query that made them | `ACCESS_HISTORY` | Dataplex lineage |
| Audit log | Record of user and API actions (`system.access.audit`) | `LOGIN_HISTORY`, `QUERY_HISTORY` | Cloud Audit Logs |
| Personal access token (PAT) | A long-lived API token tied to one user, acting with that user's permissions | Programmatic access token | A user's OAuth refresh token |
| Service principal | A non-human identity for automation | Service user (`TYPE = SERVICE`) | Service account |
| `run_as` | The identity whose permissions a job runs with | Task owner role | Service account a scheduled query runs as |
| Notebook | An interactive document of code cells, attached to compute | Snowflake Notebook | Colab Enterprise notebook |
