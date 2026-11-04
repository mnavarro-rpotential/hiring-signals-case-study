# Analyst labels

Two samples labeled by our analysts in late October. Both are **stratified samples**, not simple
random samples: some groups of records were sampled much more heavily than others, so weight
each stratum by its population when you estimate anything for the whole data.

Analysts make mistakes. A few labels here are wrong, and on the hard AI-role cases (below) the two
analysts often disagreed.

## `entity_labels.csv`: which company a record names

One row per labeled record:

| column | notes |
|---|---|
| `source_system` | `beacon_posting` or `wexmoor_order` |
| `source_record_id` | Beacon `posting_id`, or Wexmoor `ORDER_NO` / `order_ref` |
| `stratum` | the sampling stratum (below) |
| `registry_id` | the Ledger legal entity that advertised the job or placed the order (not its parent). **`NONE`** means the record resolves to no one: the employer isn't in the Ledger snapshot, or the record doesn't say who the employer is. |
| `labeled_by` | |

Records were drawn from the latest data: Beacon postings live after the 2026-11-01 delivery, and
orders in the 2026-11-02 Wexmoor exports. For a Beacon posting placed by a staffing agency, the
label is the agency, because that is who the record names.

| stratum | population | labeled | how records were chosen |
|---|---:|---:|---|
| `beacon_other` | 57,522 | 160 | random Beacon postings |
| `beacon_name_overlap` | 12,483 | 150 | Beacon postings whose employer name starts with the same word as a peer or customer company |
| `beacon_unidentified` | 1,234 | 30 | Beacon postings with `employer_id = BE00000000` |
| `wexmoor_other` | 3,048 | 100 | random Wexmoor orders |
| `wexmoor_name_overlap` | 2,034 | 80 | Wexmoor orders whose client name starts with the same word as a peer or customer company |

We hold back a second sample drawn the same way, and score your `silver.entity_xref` on it.

## `title_labels.csv`: is this an AI role?

Labeled 2026-10-27 to 2026-10-29, after the definition in `METRICS.md` was revised on 2026-10-26,
by reading the whole posting or order (title and description), not the title alone. `is_ai_role` is the label;
`source_record_id` points at the record that was read. The counts below are records: the file has
116 rows for its 100 records, because some records carry a label from each analyst.

| stratum | population | labeled | how records were chosen |
|---|---:|---:|---|
| `v4_builds_ai_titles` | 1,804 | 40 | Beacon postings whose title the 2026-10-28 LLM run called `builds_ai` |
| `ai_adjacent_titles` | 14,339 | 35 | other Beacon postings whose title mentions data, analytics, automation, vision, ML, AI, robotics or software |
| `other_titles` | 47,437 | 10 | all other Beacon postings |
| `wexmoor_orders_tech_titles` | 1,236 | 15 | Wexmoor orders with a technical title |

Beacon postings without an identified employer, and postings placed by agencies, were left out.
We hold back a larger sample drawn the same way, labeled by both analysts with every disagreement
settled by Dana using the rules below.

### How we decided the hard cases

The definition in `METRICS.md` leaves some roles open. These are the rules Dana used to settle
them:

1. **Owning a model in production counts; keeping a job running doesn't.** Owning means deploying
   new versions, watching the model's quality or deciding when to retrain it. Scheduling, reruns
   and on-call for a job that applies someone else's models don't count.
2. **Training a model on our data counts, even inside a vendor's tool.** Configuring a vendor's AI
   product doesn't: connectors, permissions, field mappings, prompts, or switching on a built-in
   feature.
3. **A production system built around someone else's model counts**, for example retrieval,
   evaluation and answer-quality monitoring for an assistant on a hosted LLM.
4. **A fitted model whose output is used on a schedule counts as deployed**, whatever the method,
   regression included. A one-off study or a spreadsheet forecast doesn't.
5. **Infrastructure that ML happens to run on doesn't count** (clusters, GPU capacity, CI) unless
   the role owns model serving or the training pipelines.
6. **Training models counts even when another team deploys them.** Packaging another team's
   model into a software release doesn't.
7. **When a posting doesn't describe the work, or describes it too vaguely to apply these
   rules**, the analysts asked the recruiting team what the job is. Those answers aren't in the
   data.
