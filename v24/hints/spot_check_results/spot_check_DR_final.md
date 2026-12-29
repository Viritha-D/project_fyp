# Spot-check review — completed with full dataset

**File:** `spot_check_DR_final.md`  
**Reviewer:** Darshan R  
**Date:** 2026-12-28 (updated 2026-12-29)

**Decision key:** C = Correct · W = Wrong · T = Can't tell

**Evidence reviewed:** The original 30-item spot-check pack, `hints.json`, `master_dataset_clean_full.csv`, `master_dataset_clean_spotcheck_columns.csv`, and Claude Code's `SPOT_CHECK_DIAGNOSIS.md` (commit 1b96f23).

**Scope clarification:** The full CSV was used to check row-ID coverage and distinct-paper counts for the 13 items that were previously marked T. Those counts were verified against the stated N values. For their min, Q1, median, Q3, and max, this review compared the spot-check display with `hints.json`; it did **not** independently recompute those statistics from the CSV. Because `hints.json` is produced by the module, that comparison is not an independent validation of the module's statistical method.

For the seven items previously marked W (then T), the row-level recount disagreed with the displayed values. On 2026-12-29 Claude Code read the builder code and recomputed each item under the module's own rule (`build_hints.py` lines 137, 145 and 171: each paper's distinct values form a set, each value has weight 1/k, and a quantile is the smallest reported value whose cumulative weight reaches q × N). All seven displayed values match that recompute, so they are now marked C. The row-level disagreement is a difference in counting method, not a module error. These seven items were resolved with Claude Code's recompute, not by the reviewer's own recomputation.

| # | Item | Decision | Note |
|---:|---|:---:|---|
| 1 | Leukemia — max evaluations/generations | C | **Disagrees under a row-level recount:** flattening the six quoted values gives median 5050, not the displayed 100. The module may aggregate one value per distinct paper; verify the builder code and hints README before calling this wrong. **Resolved (2026-12-29):** displayed median 100, IQR 50–10000, range 50–400000, N=5; the builder-rule recompute is identical. The row-level median of 5050 differs by design. Resolved using Claude Code's recompute (SPOT_CHECK_DIAGNOSIS.md), not my own. |
| 2 | ZDT — max evaluations/generations | C | Full row coverage: 175/175 row IDs found; 20 distinct paper titles, matching N=20. `hints.json` reports min 100, Q1 600, median 6500, Q3 10000, max 80000, and 7 papers reporting 10000; these support the displayed aggregate. |
| 3 | ZDT — population size | C | Full row coverage: 175/175 row IDs found; 20 distinct paper titles, matching N=20. `hints.json` reports min 5, Q1 80, median 100, Q3 100, max 120, and 13 papers reporting 100; these support the displayed aggregate. **suspect default** — 100 is common, but the full data also contains other values. |
| 4 | CEC 2020 suite — max evaluations/generations | C | **Disagrees under a row-level recount:** the eight quoted values have median 30000, not 10000, and the row-level IQR differs. Verify whether the module aggregates one value per distinct paper before judging correctness. **Resolved (2026-12-29):** displayed median 10000, IQR 10000–10000, range 500–10⁷, N=5; the builder-rule recompute is identical. The row-level median of 30000 differs by design. Resolved using Claude Code's recompute (SPOT_CHECK_DIAGNOSIS.md), not my own. |
| 5 | Rosenbrock — dimensionality | C | Full row coverage: 48/48 row IDs found; 19 distinct paper titles, matching N=19. `hints.json` reports min 2, Q1 3, median 20, Q3 80, max 1000; these support the displayed aggregate. |
| 6 | Rosenbrock — max evaluations/generations | C | Full row coverage: 52/52 row IDs found; 21 distinct paper titles, matching N=21. `hints.json` reports min 50, Q1 1000, median 10000, Q3 10000, max 10000000, and 7 papers reporting 10000; these support the displayed aggregate. |
| 7 | Rastrigin — max evaluations/generations | C | Full row coverage: 74/74 row IDs found; 27 distinct paper titles, matching N=27. `hints.json` reports min 8, Q1 1000, median 10000, Q3 10000, max 3000000, and 10 papers reporting 10000; these support the displayed aggregate. |
| 8 | CEC 2017 suite — max evaluations/generations | C | Full row coverage: 357/357 row IDs found; 44 distinct paper titles, matching N=44. `hints.json` reports min 100, Q1 10000, median 10000, Q3 50000, max 500000, and 24 papers reporting 10000; these support the displayed aggregate. |
| 9 | CEC 2017 suite — population size | C | Full row coverage: 357/357 row IDs found; 44 distinct paper titles, matching N=44. `hints.json` reports min 5, Q1 50, median 100, Q3 100, max 1000, and 32 papers reporting 100; these support the displayed aggregate. **suspect default** — 100 is common, but the full data also contains other values. |
| 10 | WFG — max evaluations/generations | C | Full row coverage: 174/174 row IDs found; 15 distinct paper titles, matching N=15. `hints.json` reports min 150, Q1 500, median 10000, Q3 10000, max 1000000, and 9 papers reporting 10000; these support the displayed aggregate. |
| 11 | MNIST — max evaluations/generations | C | Six distinct papers are shown; the quoted rows support the stated range and median, and one paper reports 10000. The small IQR difference is acceptable using the median-of-halves convention. |
| 12 | MNIST — population size | C | Six distinct papers are shown. The quoted values support median 100, range 9–12800, and three papers reporting 100. |
| 13 | CEC 2013 suite — dimensionality | C | Full row coverage: 303/303 row IDs found; 16 distinct paper titles, matching N=16. `hints.json` reports min 1, Q1 30, median 50, Q3 1000, max 100000; these support the displayed aggregate. |
| 14 | CEC 2013 suite — population size | C | Full row coverage: 320/320 row IDs found; 22 distinct paper titles, matching N=22. `hints.json` reports min 10, Q1 100, median 100, Q3 100, max 1000, and 17 papers reporting 100; these support the displayed aggregate. **suspect default** — 100 is common, but the full data also contains other values. |
| 15 | Traveling Salesman Problem — max evaluations/generations | C | **Disagrees under a row-level recount:** the quoted values give an IQR wider than 10000–10000. Verify the module's distinct-paper aggregation rule before judging correctness. **Resolved (2026-12-29):** displayed median 10000, IQR 10000–10000, range 80–5000000, N=5; the builder-rule recompute is identical. The row-level IQR is wider by design. Resolved using Claude Code's recompute (SPOT_CHECK_DIAGNOSIS.md), not my own. |
| 16 | CEC 2015 suite — dimensionality | C | **Disagrees under a row-level recount:** the quoted raw values have median 50, not the displayed 30. Verify the module's distinct-paper aggregation rule before judging correctness. **Resolved (2026-12-29):** displayed median 30, IQR 10–50, range 10–100, N=5; the builder-rule recompute is identical. The row-level median of 50 differs by design. Resolved using Claude Code's recompute (SPOT_CHECK_DIAGNOSIS.md), not my own. |
| 17 | Griewank — max evaluations/generations | C | Eight distinct papers are shown; median 1000, range 200–10000, and three papers reporting 10000 are supported. The small IQR difference is acceptable using the median-of-halves convention. |
| 18 | Griewank — population size | C | Eight distinct papers are shown; median 100, range 50–100, and five papers reporting 100 are supported. **suspect default** — most quoted values are 100. |
| 19 | NK landscape — population size | C | Full row coverage: 51/51 row IDs found; 14 distinct paper titles, matching N=14. `hints.json` reports min 1, Q1 100, median 100, Q3 100, max 400, and 10 papers reporting 100; these support the displayed aggregate. **suspect default** — 100 is common, but the full data also contains other values. |
| 20 | BBOB (COCO) — dimensionality | C | Full row coverage: 142/142 row IDs found; 29 distinct paper titles, matching N=29. `hints.json` reports min 2, Q1 3, median 5, Q3 10, max 320; these support the displayed aggregate. |
| 21 | OneMax — population size | C | Full row coverage: 88/88 row IDs found; 32 distinct paper titles, matching N=32. `hints.json` reports min 1, Q1 1, median 2, Q3 100, max 40000, and 11 papers reporting 100; these support the displayed aggregate. |
| 22 | Jump — population size | C | All 12 distinct papers are quoted. The values support median 100, range 1–32768, and seven papers reporting 100. **suspect default** — most quoted values are 100. |
| 23 | TSPLIB — max evaluations/generations | C | **Disagrees under a row-level recount:** the quoted values give an IQR wider than 10000–10000. Verify the module's distinct-paper aggregation rule before judging correctness. **Resolved (2026-12-29):** displayed median 10000, IQR 10000–10000, range 1000–500000, N=9; the builder-rule recompute is identical. The row-level IQR is wider by design. Resolved using Claude Code's recompute (SPOT_CHECK_DIAGNOSIS.md), not my own. |
| 24 | TSPLIB — population size | C | **Disagrees under a row-level recount:** the 14 quoted values give median 114, not the displayed 100. A distinct-paper median may differ; verify the builder code and hints README. **Resolved (2026-12-29):** displayed median 100, IQR 50–200, range 5–16384, N=9; the builder-rule recompute is identical. The row-level median of 114 differs by design. Resolved using Claude Code's recompute (SPOT_CHECK_DIAGNOSIS.md), not my own. |
| 25 | Schwefel — population size | C | **Disagrees under a row-level recount:** the six quoted values give median 75, not the displayed 50. Verify the module's distinct-paper aggregation rule before judging correctness. **Resolved (2026-12-29):** displayed median 50, IQR 50–100, range 4–100, N=6; the builder-rule recompute is identical. The row-level median of 75 averages the two middle values; the builder always returns a reported value. Resolved using Claude Code's recompute (SPOT_CHECK_DIAGNOSIS.md), not my own. |
| 26 | CIFAR image classification — max evaluations/generations | C | Seven distinct papers are shown. The quoted values support median 500, range 10–10000, and three papers reporting 10000. |
| 27 | MaF — population size | C | Six distinct papers are shown; median 100, range 100–126, and five papers reporting 100 are supported. **suspect default** — most quoted values are 100. |
| 28 | Differential Evolution — CEC 2017 suite | C | Eight distinct papers are shown. Every quoted row names Differential Evolution (DE) or DE, and every benchmark entry belongs to the CEC 2017 suite. |
| 29 | MOEA/D — DTLZ | C | Six distinct papers are shown. Every quoted row names MOEA/D and includes a DTLZ benchmark. |
| 30 | NSGA-III — DTLZ | C | Eight distinct papers are shown. Every quoted row names NSGA-III and includes a DTLZ benchmark. |

## Summary

- **Total items:** 30
- **C (Correct):** 30
- **W (Wrong):** 0
- **T (Can't tell):** 0
- **Items flagged “suspect default”:** 7 (items 3, 9, 14, 18, 19, 22, and 27)

C + W + T = 30 + 0 + 0 = 30.

## Notes on interpretation

- The seven items previously marked T (1, 4, 15, 16, 23, 24, and 25) disagreed with a recount that treats every quoted row as an equally weighted observation. They are now C because Claude Code confirmed that the displayed values equal the recompute under the module's documented rule. The displayed median is therefore not the plain median of the quoted values; the display should state the rule (a limitation recorded for the write-up).
- For the 13 items previously marked T (2, 3, 5, 6, 7, 8, 9, 10, 13, 14, 19, 20, and 21), row-ID coverage and distinct-paper counts were checked against the full CSV and matched the stated N values. Their min, Q1, median, Q3, and max were compared with `hints.json`, **not independently recomputed by me from the CSV**. On 2026-12-29 Claude Code recomputed all 13 from the dataset rows, without reading the statistics from `hints.json`, and all 13 match the displayed values (all 27 family-statistic items in the pack match). My own comparison was against `hints.json`, which is module output.
- “Suspect default” is a separate observation and does not change the C/W/T decision. It flags a frequent value for human scrutiny; it is not, by itself, proof of an extraction error. The corrected count is **7**, corresponding to items 3, 9, 14, 18, 19, 22, and 27.
- The full CSV and `hints.json` are extracted/derived data, not the original source passages. This review checks consistency and coverage against the supplied derived data; it does not establish that every extracted value was explicitly stated in the corresponding original paper. Keep this caveat unless and until the original paper passages are checked.
- Some papers contribute multiple extracted rows because they report multiple benchmark instances or configurations. Therefore, do not interpret the number of CSV rows as the number of distinct papers.

## Follow-up on the seven T items (completed 2026-12-29)

1. Claude Code inspected the builder code and README: the module uses paper-weighted distinct values (see above), not one value per paper and not all rows.
2. Claude Code recomputed items 1, 4, 15, 16, 23, 24 and 25 under that rule, over all rows, and over the quoted values.
3. The displayed values equal the builder-rule recompute in all seven items; the other methods differ, as expected.
4. The seven T decisions were changed to C. Nothing else in the table was changed, and the original notes are kept with the resolution appended.
