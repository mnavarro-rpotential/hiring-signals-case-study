# Hiring Signals metric definitions

*Owner: Dana Whitfield (Product). Last edited 2026-05-12.*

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

Any role that **involves AI**: building, deploying or operating AI/ML systems, or working with
AI as a core part of the job (AI tools, AI-powered products). We decide from the role, not
from the company.

## Peer comparison

- **Peer group**: 12 companies in industrial automation and controls, including the customer.
  Product maintains the list.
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
  count whatever their contract type. Product hasn't decided about US temp orders.
