# Hiring Signals metric definitions

*Owner: Dana Whitfield (Product). Last edited 2026-10-26.*

Everything on this page is decided except the one item under **Open question**.

## AI share of hiring

For a company and a calendar quarter:

> **AI share of hiring** = AI job openings ÷ all job openings

### Job openings

- The unit is a **job opening**: one requisition to hire, however many positions it is for.
  Headcount (`HEADCOUNT` / `headcount`) is not used.
- An opening counts **once**, however many records we see for it: a posting and its duplicates on
  other job boards, an Wexmoor order and the Wexmoor-branded posting that advertises it, a company's own
  posting and the Wexmoor order it placed for the same job, or the same requisition posted again after
  it expired.
- We count the openings we can observe:
  - **Beacon postings** (US) whose employer we can identify. Postings Beacon has withdrawn
    (`deletes.parquet`) don't count.
  - **Wexmoor job orders** (US and EU), including orders that were later cancelled: the client
    meant to hire.
- Postings advertised by other staffing agencies don't count, for the agency or for its client,
  because we can't tell who the client is. Wexmoor orders are how we see staffing demand.
- **Quarter**: the earliest date we see the opening: the posting date, or the date the Wexmoor order
  was created, whichever is first.

### Company

- **Company** means the corporate family: the top entity and everything it owns.
- Ownership is **effective-dated**. An acquired company joins its acquirer's family on the
  acquisition's effective date (Ledger corporate events). Its openings before that date count for
  the acquired company on its own; openings on or after it count for the acquirer.

### AI role

A role whose core work is **building, training, deploying or operating AI/ML systems**.
"Operating" means owning a production ML system: deploying it, monitoring it and retraining it.
We decide from the work the posting or order describes, not from the title alone.

| Counts | Doesn't count |
|---|---|
| ML engineers and applied scientists who build and ship models | Analysts or developers who use AI assistants or Copilot |
| Data scientists whose models are deployed | Data scientists who only do reporting and BI |
| MLOps / ML platform engineers | Writing prompts for a vendor's chatbot |
| Computer-vision engineers who train vision models | Machine-vision setup with rule-based tools and no trained models |
| A data engineer who owns an ML scoring job that runs in production | A data engineer who maintains feature tables but doesn't own models |
| An embedded engineer who owns on-device ML models | Selling, configuring or demoing AI-powered products |
| Building ML document classifiers or bots | Rule-based robotic process automation ("intelligent automation" with no ML) |

## Peer comparison

- **Peer group**: the 12 companies in `config/peers.yaml` (industrial automation and controls),
  including the customer. Product maintains the list.
- **Peer median**: the median AI share across the peer group for the period.
- **Rank**: position within the peer group by AI share; 1 = highest.
- **n_peers**: the number of peer companies with a share for the period, normally 12.
- If one peer acquires another, the acquired company stays in the peer group for the quarter in
  which the acquisition takes effect (with its openings before the effective date) and leaves it
  from the next quarter.

## Refresh

Reports go out on the 3rd of each month for the last complete quarter. When a published quarter
changes, the customer gets the new number with a note saying what changed.

## Open question

- **Do US temporary staffing orders count as hiring?** Wexmoor US orders with
  `ORDER_TYPE = Temp` are short-term placements. Temp-to-perm and perm orders count, and EU orders
  count whatever their contract type (decided when Wexmoor EU orders were added in June). Product
  hasn't decided about US temp orders.
