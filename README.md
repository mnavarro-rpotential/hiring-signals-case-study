# hiring-signals

Monthly pipeline behind the Hiring Signals customer reports: AI share of hiring per company,
compared with a peer group.

```
make build     # load landing/ into warehouse.duckdb, build gold, write reports/
make test
```

Sources land under `landing/` (on the job cluster this is the shared volume; set `HS_LANDING`
to point somewhere else; the volume is /Volumes/main/hiring_signals/landing). Tasks run in order: load_reference, load_vendor, load_partner,
load_labels, build, publish. The Databricks job calls them one at a time (`jobs/`).

Config lives in `config/`: AI skill IDs and SOC codes, Wexmoor branch states, peer groups.
LLM title labels come from `notebooks/label_titles.py`, which I run by hand.

TODO
- derive the reporting period instead of `HS_PERIOD`
- better company matching (trying Splink)
