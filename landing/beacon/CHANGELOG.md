# Beacon delivery changelog

## Upcoming: employer field rename (delivery date to be confirmed)

Our new employer normalizer replaces `employer_name` with **`employer_label`**. For a transition
period the old value ships alongside it as **`employer_name_legacy`**; `employer_name` itself
will no longer be in `postings/` (`employers.parquet` keeps it). `employer_id` is unchanged. We
will re-emit all live postings in the delivery that makes the switch. Labels are shorter (no
legal suffixes) and may differ from the old names in capitalization and punctuation.

## 2026-11-01 delivery: reclassification release

Every live posting is re-emitted with skills release 2026.3 and occupation model BOT 7.3.

## 2026-10-20: skills release 2026.3

AI and Machine Learning becomes a top-level skill category with its own subcategories.
Machine Learning and Generative AI get new IDs: the old IDs are merged into them (see
`taxonomy/changes_2026.3.json`). New skill: Large Language Models. Machine Vision moves into AI
and Machine Learning.

## 2026-06-01: withdrawn postings

Withdrawn postings are listed in `deletes.parquet` in each delivery. They are not repeated.
