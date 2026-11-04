# Beacon Labor Data: US job postings

Monthly delivery to `delivery=YYYY-MM-DD/`, usually on the 1st:

- `postings/part-*.parquet`: every posting **inserted or changed** since the previous delivery,
  as a full row. A posting appears again whenever any field changes (it expires, is reclassified,
  or Beacon corrects it). `updated_at` is when Beacon last changed it.
- `deletes.parquet`: `posting_id`s Beacon has withdrawn since the previous delivery (duplicates
  it found later, spam, employer requests), with `deleted_at`.
- `employers.parquet`: Beacon's employer dimension, one row per employer id per taxonomy version.
- `meta.json`: delivery metadata: row counts, taxonomy versions, whether it is a
  reclassification release.

Taxonomy files are in `taxonomy/`: `skills_<release>.csv` and `changes_<release>.json`. A
**reclassification release** re-emits every posting with the current classifiers; the
2026-11-01 delivery is one. Beacon's announcements are in `CHANGELOG.md`.

| field | notes |
|---|---|
| `posting_id` | Beacon posting id, stable across deliveries |
| `post_date`, `expire_date` | dates |
| `job_title`, `title_norm` | title as advertised, and Beacon's normalized title |
| `employer_id` | Beacon employer id; `BE00000000` = employer not identified |
| `employer_name` | Beacon's normalized employer name |
| `employer_name_raw` | employer name as scraped |
| `advertiser_is_agency` | Beacon thinks the advertiser is a staffing agency (NULL = unknown) |
| `occ_code`, `occ_code_title` | SOC 2018 occupation code in Beacon's OEWS-structured version; `99-9999` = unclassified |
| `beacon_occupation` | Beacon's own occupation label |
| `naics_code` | industry code, as Beacon infers it |
| `skill_ids` | skill ids in the skills release of that delivery (`meta.json`) |
| `city`, `state`, `work_mode`, `salary_annual` | |
| `description` | the posting text |
| `source_urls`, `source_types`, `ads_merged` | where Beacon saw the posting, and how many duplicate ads it folded into this one |
| `updated_at` | when Beacon last changed the row |
