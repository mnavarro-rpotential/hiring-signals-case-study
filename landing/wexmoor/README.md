# Wexmoor Workforce Group: staffing job orders

Wexmoor sends a monthly extract over SFTP, around the 2nd of the month. Each file is a **full
snapshot** of every 2026 job order Wexmoor's branches have on record, not just the changes.

- `us/joborders_YYYY-MM-DD.csv`: US branches, exported from Wexmoor's applicant-tracking system.
  `SOC_CODE` is SOC **2010**. Dates are US format (`MM/DD/YYYY`). `ORDER_TYPE` is `Temp`,
  `Temp-to-Perm` or `Perm`.
- `eu/orders_eu_YYYY-MM-DD.csv`: Germany and France branches. Semicolon-delimited, decimal
  commas, local date format. `occupation_isco` is ISCO-08, typed by branch staff, so its format
  varies. `contract_type` is in the local language.

`ACCT_TOP_LEDGER_ID` / `ACCT_SITE_LEDGER_ID` (US) and `client_group_ledger_id` (EU) are Ledger
keys that Wexmoor's account team maintains for some clients.

`PUBLIC_FLAG` / `published`: Wexmoor also advertised the order publicly under its own brand.
`PUBLIC_REF` / `ad_ref` is the reference that appears in that ad, when there is one.
`JOB_SUMMARY` / `job_summary` is the order's description of the work.

**Data handling:** these files contain client contact names and emails (and phone numbers in the
US file). Our data-sharing agreement with Wexmoor says contact details are for account management
only and must not be copied into analytics tables.
