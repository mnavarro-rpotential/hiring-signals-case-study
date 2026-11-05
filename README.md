# Hiring Signals: case study

Thanks for taking this on. Everything you need is in this repository. Every company, person,
vendor and record in it is fictional and generated; any resemblance to a real organization is
coincidental.

**This is a 4–6 hour case study.** You have 7 days from when you start. Use any AI tools you
normally use. The milestones are in priority order; we grade the choices you make and how well
you finish the work.

## The situation

Quillmark Labor Analytics sells labor-market intelligence to large employers. One module,
**Hiring Signals**, shows a customer how much of their recent hiring is for AI roles, compared
with a group of peer companies.

The number comes from a monthly pipeline that blends:

- **Beacon Labor Data**: a licensed feed of US job postings, delivered monthly.
- **Wexmoor Workforce Group**: a staffing partner that sends monthly extracts of the job orders its
  branches handle for client companies (US and EU).
- **Ledger Business Registry**: a company master with legal names, trade names and corporate
  hierarchy.
- **LLM title labels**: a table made by asking an LLM whether each normalized job title is an AI
  role.
- Occupation code lists and crosswalks (SOC, ISCO-08).

Sam Okafor, a founding engineer, built the pipeline in May and left the company on October 30.
Until late September Sam ran it by hand. The scheduled Databricks job (`jobs/`) has run twice,
on October 3 and November 3; its run log is in `logs/production/`. For this exercise the pipeline
runs locally on DuckDB. Sam intended `warehouse.duckdb` to be rebuildable from `landing/`.

A customer has escalated. Read **`ESCALATION.md`** first. For the story, today is
**Thursday, November 5, 2026**, and you have just joined as the data engineer who owns this
pipeline.

All companies, people, vendors and data in this repository are synthetic. We use your
submission only to evaluate it, and we won't use your code.

## What's here

| Path | What it is |
|---|---|
| `ESCALATION.md` | The customer's email and what the product manager needs |
| `METRICS.md` | The agreed definition of the metric (one question is still open) |
| `GLOSSARY.md` | Labor-market terms, if you need them |
| `pipeline/`, `config/`, `jobs/`, `tests/` | Sam's pipeline, its config, the Databricks job definition and Sam's tests |
| `notebooks/` | The notebook Sam used to make the LLM title labels (it needs an API key; you don't need to run it) |
| `landing/` | Raw source data as received. **Treat it as immutable.** Each source has a README. |
| `reference/` | Occupation code lists and crosswalks |
| `labels/` | Analyst-labeled samples: company matches and AI roles. Read `labels/README.md` before you use them. |
| `snapshots/warehouse_2026-11-03.duckdb` | A copy of the production warehouse right after the November run |
| `logs/production/pipeline_runs.jsonl` | The production job's run log |
| `reports/sent/` | The reports customers received in October and November |
| `platform/` | An export of the Databricks workspace the job runs in (system tables, job settings), with a glossary; it also holds the production job's run timeline |
| `docs/pipeline_notes.md` | Sam's own notes |
| `DECISIONS.md` | For you to fill in (see below) |

The git history is Sam's. Read it.

## Getting started

Work in a private copy, not a fork. Create a new, empty private repository on your own GitHub
account, then:

```bash
git clone <this repository> hiring-signals
cd hiring-signals
git remote set-url origin <your private repository>
git push -u origin main
```

This keeps Sam's full commit history, which is part of the material.

## Running locally

You need Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
make build        # runs every task; writes warehouse.duckdb and reports/
make test         # Sam's tests
```

No `make` (for example on Windows)? Use `uv run python -m pipeline.run` and `uv run pytest`.

Open `warehouse.duckdb` and the snapshot with the DuckDB 2.x CLI or from Python; a 1.x CLI can't
read these files. DuckDB 2.x and Splink 5 (the versions `uv.lock` installs) may be newer than your
AI assistant's training data, so check suggested code against the docs.

## The work

Six milestones, in four priority tiers. Work roughly in tier order; within a tier, use your
judgment. Write down what you didn't get to and what you would do next: that counts.

| Tier | Milestone | What you deliver | Where |
|---|---|---|---|
| P0 | **Plan** | What you found, what you will fix first and why, what you will leave alone. A few paragraphs. Commit it before your first change to `pipeline/`, `config/` or `jobs/` (exploration scripts are fine). | `PLAN.md` |
| P0 | **Explain** | A reply to Helen that Dana could send (≤200 words). An internal write-up: why the number moved between the October and November reports, whether either was right, and what you believe the right number is. Reproduce both reports. Quantify the biggest causes; for smaller ones, direction and rough size are enough. Anything Dana should decide or do beyond replying to Helen. | `INCIDENT.md` |
| P0 | **Correct** | Fix the problems you judge most material, so the build produces the two output tables below. Evaluate your company matching against `labels/entity_labels.csv`, with precision and recall and their uncertainty. Declare the choices that affect the number. List what you didn't fix, with your estimate of its effect. | pipeline code, `INCIDENT.md`, `release/manifest.json` |
| P1 | **Run like production**, part 1 | Loads that are safe to rerun and retry. As-of builds (`make build AS_OF=…`, see below). A quality gate that decides publish or block. A run manifest. Tests on the risky parts. | code, `release/decision.json`, `release/manifest.json`, `tests/` |
| P2 | **Design for scale** | Incremental, restartable loads that keep state per delivery and survive being killed mid-load. A one-page memo: incremental or full refresh at 100× today's volume, with a rough cost, and how you would model a quarter that gets restated. | code, `docs/SCALE.md` |
| P2 | **Run like production**, part 2 | A release bridge: when a published number moves, show by how much and why. Platform notes from what you find in `platform/`. A Databricks bundle for the job (`databricks bundle`). | `release/bridge.*`, `docs/PLATFORM.md`, `databricks.yml` |
| P3 | **Govern AI labels** | Measure the v3 and v4 labels against the definition in `METRICS.md`, using `labels/title_labels.csv`. Say how the labeler should be pinned, cached and checked, and how a change to it should ship. | `docs/AI_LABELS.md`, optionally `silver.ai_role_flags` |
| P3 | **Runbook** | What on-call does when the gate blocks, a load fails, or a customer questions a number. One page. | `RUNBOOK.md` |

`METRICS.md` is the agreed definition, with one open question. If you think something in it is
wrong, say so and argue for a change; don't change it quietly.

Also fill in:

- **`DECISIONS.md`**: the choices you made and why, including what you asked AI tools to do and
  at least one suggestion you rejected or changed, and why.
- **Notes**, at the bottom of this README.

## How we run your submission

After you submit, we run your pipeline unattended on **eight deliveries you haven't seen**:
December and January data, some with faults in them, one where a vendor changes a field (see
`landing/beacon/CHANGELOG.md`), and so on. Then we meet for a **60-minute technical review**:
you walk us through your incident write-up and your pipeline, make a live change to it (AI tools
allowed, screen shared), and we discuss the platform, the AI labels and the customer.

For each unseen delivery we:

1. clone your repository at the commit you submit, and run `uv sync` (with network);
2. run `make build` once with the default `AS_OF`, so `warehouse.duckdb` has state;
3. copy the new delivery's files into `landing/` (we only add files; nothing already there
   changes);
4. run `make build AS_OF=<date>` on a 4-core Linux machine, with no network and no API keys, and
   a 15-minute limit. State persists between steps 2 and 4 in `warehouse.duckdb`. In one run we
   kill the build partway through and run it again, then add the next day's files and build once
   more.
5. read `release/decision.json`, `release/manifest.json` and the two output tables.

`release/` is build output and stays gitignored: we regenerate it, so commit the code that writes it.

`make build` should exit 0 whether it publishes or blocks; a non-zero exit means the build
itself failed. When it blocks, leave the last published tables in place.

### `AS_OF`

`AS_OF` is **not implemented** in Sam's code: the Makefile passes it to the pipeline as
`HS_AS_OF`, and `pipeline/run.py` ignores it. Implementing it is part of the task. A build with
`AS_OF=D` uses only what existed on date D:

| Source | Rule |
|---|---|
| Beacon | delivery folders dated on or before D; taxonomy files for the releases those deliveries use |
| Wexmoor | the latest US and EU export dated on or before D (each export is a full snapshot) |
| Ledger | the latest registry snapshot and corporate-events file dated on or before D |
| LLM title labels | runs with `generated_at` before D, if your build uses them |
| CRM | the current file |

The reporting period is the last complete calendar quarter before D. The default is
`AS_OF=2026-11-03`, the date of the November report.

### Reproducing October

"Reproduce October" means: show, by any method you document, that Sam's logic on the inputs that
existed on 2026-10-03 gives Thornwick 37 AI openings out of 558. Your corrected build is not
expected to match it. If you add a `make reproduce-october` target that writes
`release/october_reproduction.json` as `{"ai_postings": 37, "total_postings": 558, "ai_share": 0.0663}`,
we check it automatically; otherwise we check your method by hand.

### `release/decision.json`

Every build writes it, whether it publishes or blocks.

```json
{
  "as_of": "2026-12-03",
  "period": "2026-Q3",
  "decision": "publish",
  "reasons": [],
  "checks": [{"name": "wexmoor_eu_file_complete", "status": "pass", "detail": "98 rows"}],
  "restatements": [{"company_id": "LG...", "period": "2026-Q3", "previous_ai_share": 0.0265,
                    "ai_share": 0.0271, "reason": "Beacon restated September"}]
}
```

`decision` is `publish` or `block`. When you block, `reasons` must name the check and the source
file or field that failed. `checks[].status` is `pass`, `warn` or `fail`. List `restatements`
when a number your pipeline published before moves, compared with the last value it published for
that company and period. Your first build has nothing to restate; the gap between your number and
the November report belongs in `INCIDENT.md`.

**A block is a scored outcome.** Blocking a delivery that is genuinely broken passes. Blocking a
clean delivery fails, and so does publishing a broken one.

### `release/manifest.json`

```json
{
  "as_of": "2026-12-03",
  "period": "2026-Q3",
  "run_id": "...",
  "code_version": "<git commit SHA>",
  "config_digest": "sha256:...",
  "inputs": [{"path": "landing/wexmoor/us/joborders_2026-12-02.csv", "sha256": "...", "rows": 6120}],
  "label_runs": ["lbl-20261028-01"],
  "taxonomy_versions": {"skills": "2026.3"},
  "declared_choices": {"us_temp_orders": "included"},
  "tables": {"gold.company_ai_hiring_share": {"rows": 24, "sha256": "..."}}
}
```

Required: `as_of`, `period`, `code_version`, `inputs` (with `path` and `sha256`) and
`declared_choices.us_temp_orders` (`included` or `excluded`; this is the open question in
`METRICS.md`). If you don't declare it, we score you as `included`. `taxonomy_versions` names
the Beacon skills release(s) of the deliveries the build read; if they differ, list each one or
at least the newest.

### Idempotency

Two builds from a clean checkout must give the same contents in the contract columns of both
tables, and the same input hashes in the manifest. Extra columns such as `built_at` may differ.
DuckDB files never match byte for byte, so we don't compare files.

### Output tables (in `warehouse.duckdb`)

Downstream consumers read these, and we use them to check your submission. You may add columns;
don't rename, retype or remove these.

`gold.company_ai_hiring_share`: one row per peer company and period, for the reporting period and
the quarter before it.

| column | type | meaning |
|---|---|---|
| `company_id` | VARCHAR | Ledger `registry_id` of the corporate family's top entity |
| `company_name` | VARCHAR | its legal name |
| `period` | VARCHAR | e.g. `2026-Q3` |
| `ai_postings` | BIGINT | AI job openings (the name is historical) |
| `total_postings` | BIGINT | all job openings |
| `ai_share` | DOUBLE | `ai_postings / total_postings` |
| `peer_group` | VARCHAR | `industrial_automation` |
| `peer_median_share` | DOUBLE | median `ai_share` across the peer group in that period |
| `gap_pp` | DOUBLE | `(ai_share − peer_median_share) × 100` |
| `rank` | BIGINT | 1 = highest share in the period |
| `n_peers` | BIGINT | companies in the peer group in that period |

`silver.entity_xref`: one row per source record you resolved, or tried to.

| column | type | meaning |
|---|---|---|
| `source_system` | VARCHAR | `beacon_posting` or `wexmoor_order` |
| `source_record_id` | VARCHAR | Beacon `posting_id` or Wexmoor order number (`ORDER_NO` / `order_ref`) |
| `registry_id` | VARCHAR | the legal entity that advertised the job or placed the order (not its parent); NULL if it resolves to no one or you couldn't resolve it |
| `method` | VARCHAR | how you matched it |
| `confidence` | DOUBLE | 0 to 1 |

Optional, for the AI-labels milestone, `silver.ai_role_flags`: `source_system`,
`source_record_id`, `is_ai_role` (BOOLEAN), one row per Beacon posting or Wexmoor order you
classified, including at least every record you counted. If it exists we score it against
held-out labels drawn the same way as `labels/title_labels.csv`.

**Personal data:** Wexmoor contact names, emails and phone numbers may appear only in `bronze.*`
tables. We scan every other schema by value.

We score your company matching on a held-out sample drawn the same way as
`labels/entity_labels.csv`, and your numbers against counts we know to be true, under the choice
you declared.

## Rules

- Don't modify anything under `landing/`.
- `make build` must work from a clean checkout with no network access and no API keys. If you use
  an LLM inside the pipeline (for example to judge uncertain matches), cache its outputs and
  commit them.
- Change tools if you like (Polars, Spark, dbt, …). `make build` still has to run everything,
  and the output tables still have to end up in `warehouse.duckdb`.
- Don't fork this repository and don't publish your solution; forks are public.

## Submitting

Push your work, with your history, to your private repository. Add the owner of this repository
as a collaborator (we only read it), and send us the repository's URL and the commit SHA you are
submitting. We clone that commit, read the commits, the write-ups and the code, run the unseen
deliveries, and then meet for the technical review.

---

## Notes from the candidate

<!-- Fill this in before you submit:
     1. What you found, what you fixed, what you left and why.
     2. Where you stopped, and what you would do next.
     3. How you used AI tools (details in DECISIONS.md). -->
