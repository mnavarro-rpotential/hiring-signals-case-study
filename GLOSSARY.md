# Glossary

**Posting**: a public job advertisement. One opening can produce several postings (job board,
company site, aggregator). Beacon deduplicates these into one posting record, though not
perfectly.

**Job order / requisition**: a staffing firm's record that a client asked it to fill one or more
positions. Some job orders are also advertised publicly under the staffing firm's brand.

**SOC**: the US Standard Occupational Classification. The 2010 and 2018 editions differ: some
2010 codes split, merge or move in 2018. Beacon reports SOC 2018 codes in the structure used for
occupational employment statistics, which includes a few aggregate codes.

**ISCO-08**: the International Standard Classification of Occupations, used in Europe. It is
hierarchical: a 2-digit sub-major group, a 3-digit minor group and a 4-digit unit group.

**Crosswalk**: a table that maps codes in one classification to another. Crosswalks are often
many-to-many, so a code can map to several codes. The files in `reference/` are **abridged
excerpts prepared for this exercise** from the public SOC 2010→2018 and ISCO-08→SOC 2010
crosswalks. They cover the occupations that appear in this data and are not the official files.

**Corporate family**: a company and everything it owns. The registry gives each entity a
`parent_registry_id` and an `ultimate_parent_registry_id`. Hierarchies change with acquisitions;
see the Ledger corporate-events file.

**Effective date**: the date an acquisition takes legal effect, as opposed to the date it was
announced.

**Taxonomy release**: vendors version their classifications (skills, occupations, employers).
When a release changes, the same posting can come back with different codes.

**Restatement**: the same period reported again with different numbers, because data arrived
late, was corrected or was reclassified.
