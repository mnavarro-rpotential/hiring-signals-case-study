# LLM title labels

Output of `notebooks/label_titles.py`, one folder per run. Each run labels the normalized titles
(`title_norm`) that were new since the last run. The 2026-10-28 run relabeled every title.

| column | notes |
|---|---|
| `run_id` | |
| `title_norm` | Beacon normalized title |
| `model`, `prompt_version` | |
| `raw_output` | raw model output |
| `input_hash` | hash of the title as sent |
| `generated_at` | |
