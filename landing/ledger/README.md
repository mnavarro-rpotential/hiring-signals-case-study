# Ledger Business Registry

- `registry_YYYY-MM-DD.csv`: a snapshot of the company master, one row per legal entity.
  `parent_registry_id` / `ultimate_parent_registry_id` give the hierarchy as of the snapshot
  date. `status` is `active` or `inactive`. `trade_names` is pipe-delimited.
- `corporate_events_YYYY-MM-DD.csv`: acquisitions known at the snapshot date, with announced and
  effective dates. `status` is `announced` or `completed`; an announced deal has no effective date
  yet.

We license a quarterly snapshot. The October snapshot is here; the next is due in January.
Not every employer is in the registry.
