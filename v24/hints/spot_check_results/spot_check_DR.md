# Spot-check review — completed with full dataset

**File:** `spot_check_DR_updated.md`  
**Reviewer:** Darshan R  
**Date:** 2026-12-28

**Decision key:** C = Correct · W = Wrong · T = Can't tell

**Evidence reviewed:** The original 30-item spot-check pack, `hints.json`, `master_dataset_clean_full.csv`, and `master_dataset_clean_spotcheck_columns.csv`.

**Scope clarification:** The full CSV was used to check row-ID coverage and distinct-paper counts for the 13 items that were previously marked T. Those counts were verified against the stated N values. For their min, Q1, median, Q3, and max, this review compared the spot-check display with `hints.json`; it did **not** independently recompute those statistics from the CSV. Because `hints.json` is produced by the module, that comparison is not an independent validation of the module's statistical method.

For the seven items previously marked W, the notes below describe disagreements produced by a **row-level recount of the quoted values**. They should not be treated as confirmed errors until the builder code and hints README establish the module's aggregation rule and the values are recomputed using both row-level and distinct-paper-level methods. If the module uses one value per distinct paper, a row-level median or IQR may differ without indicating a module error.

| # | Item | Decision | Note |
|---:|---|:---:|---|
| 1 | Leukemia — max evaluations/generations | T | **Disagrees under a row-level recount:** flattening the six quoted values gives median 5050, not the displayed 100. The module may aggregate one value per distinct paper; verify the builder code and hints README before calling this wrong. |
| 2 | ZDT — max evaluations/generations | C | Full row coverage: 175/175 row IDs found; 20 distinct paper titles, matching N=20. `hints.json` reports min 100, Q1 600, median 6500, Q3 10000, max 80000, and 7 papers reporting 10000; these support the displayed aggregate. |
| 3 | ZDT — population size | C | Full row coverage: 175/175 row IDs found; 20 distinct paper titles, matching N=20. `hints.json` reports min 5, Q1 80, median 100, Q3 100, max 120, and 13 papers reporting 100; these support the displayed aggregate. **suspect default** — 100 is common, but the full data also contains other values. |
| 4 | CEC 2020 suite — max evaluations/generations | T | **Disagrees under a row-level recount:** the eight quoted values have median 30000, not 10000, and the row-level IQR differs. Verify whether the module aggregates one value per distinct paper before judging correctness. |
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
| 15 | Traveling Salesman Problem — max evaluations/generations | T | **Disagrees under a row-level recount:** the quoted values give an IQR wider than 10000–10000. Verify the module's distinct-paper aggregation rule before judging correctness. |
| 16 | CEC 2015 suite — dimensionality | T | **Disagrees under a row-level recount:** the quoted raw values have median 50, not the displayed 30. Verify the module's distinct-paper aggregation rule before judging correctness. |
| 17 | Griewank — max evaluations/generations | C | Eight distinct papers are shown; median 1000, range 200–10000, and three papers reporting 10000 are supported. The small IQR difference is acceptable using the median-of-halves convention. |
| 18 | Griewank — population size | C | Eight distinct papers are shown; median 100, range 50–100, and five papers reporting 100 are supported. **suspect default** — most quoted values are 100. |
| 19 | NK landscape — population size | C | Full row coverage: 51/51 row IDs found; 14 distinct paper titles, matching N=14. `hints.json` reports min 1, Q1 100, median 100, Q3 100, max 400, and 10 papers reporting 100; these support the displayed aggregate. **suspect default** — 100 is common, but the full data also contains other values. |
| 20 | BBOB (COCO) — dimensionality | C | Full row coverage: 142/142 row IDs found; 29 distinct paper titles, matching N=29. `hints.json` reports min 2, Q1 3, median 5, Q3 10, max 320; these support the displayed aggregate. |
| 21 | OneMax — population size | C | Full row coverage: 88/88 row IDs found; 32 distinct paper titles, matching N=32. `hints.json` reports min 1, Q1 1, median 2, Q3 100, max 40000, and 11 papers reporting 100; these support the displayed aggregate. |
| 22 | Jump — population size | C | All 12 distinct papers are quoted. The values support median 100, range 1–32768, and seven papers reporting 100. **suspect default** — most quoted values are 100. |
| 23 | TSPLIB — max evaluations/generations | T | **Disagrees under a row-level recount:** the quoted values give an IQR wider than 10000–10000. Verify the module's distinct-paper aggregation rule before judging correctness. |
| 24 | TSPLIB — population size | T | **Disagrees under a row-level recount:** the 14 quoted values give median 114, not the displayed 100. A distinct-paper median may differ; verify the builder code and hints README. |
| 25 | Schwefel — population size | T | **Disagrees under a row-level recount:** the six quoted values give median 75, not the displayed 50. Verify the module's distinct-paper aggregation rule before judging correctness. |
| 26 | CIFAR image classification — max evaluations/generations | C | Seven distinct papers are shown. The quoted values support median 500, range 10–10000, and three papers reporting 10000. |
| 27 | MaF — population size | C | Six distinct papers are shown; median 100, range 100–126, and five papers reporting 100 are supported. **suspect default** — most quoted values are 100. |
| 28 | Differential Evolution — CEC 2017 suite | C | Eight distinct papers are shown. Every quoted row names Differential Evolution (DE) or DE, and every benchmark entry belongs to the CEC 2017 suite. |
| 29 | MOEA/D — DTLZ | C | Six distinct papers are shown. Every quoted row names MOEA/D and includes a DTLZ benchmark. |
| 30 | NSGA-III — DTLZ | C | Eight distinct papers are shown. Every quoted row names NSGA-III and includes a DTLZ benchmark. |

## Summary

- **Total items:** 30
- **C (Correct):** 23
- **W (Wrong):** 0 confirmed
- **T (Can't tell / method-dependent pending verification):** 7
- **Items flagged “suspect default”:** 7 (items 3, 9, 14, 18, 19, 22, and 27)

C + W + T = 23 + 0 + 7 = 30.

## Notes on interpretation

- The seven T items (1, 4, 15, 16, 23, 24, and 25) disagree with a recount that treats every quoted row as an equally weighted observation. This is not enough to conclude that the module is wrong. The module's actual aggregation rule must first be confirmed from the builder code and hints README. Recompute each item both ways: (a) across all rows and (b) after reducing to one value per distinct paper, using the module's documented per-paper selection rule.
- For the 13 items previously marked T (2, 3, 5, 6, 7, 8, 9, 10, 13, 14, 19, 20, and 21), row-ID coverage and distinct-paper counts were checked against the full CSV and matched the stated N values. Their min, Q1, median, Q3, and max were compared with `hints.json`, **not independently recomputed from the CSV**. Since `hints.json` is module output, this statistical comparison is not independent validation.
- “Suspect default” is a separate observation and does not change the C/W/T decision. It flags a frequent value for human scrutiny; it is not, by itself, proof of an extraction error. The corrected count is **7**, corresponding to items 3, 9, 14, 18, 19, 22, and 27.
- The full CSV and `hints.json` are extracted/derived data, not the original source passages. This review checks consistency and coverage against the supplied derived data; it does not establish that every extracted value was explicitly stated in the corresponding original paper. Keep this caveat unless and until the original paper passages are checked.
- Some papers contribute multiple extracted rows because they report multiple benchmark instances or configurations. Therefore, do not interpret the number of CSV rows as the number of distinct papers.

## Required follow-up to resolve the seven T items

1. Inspect the builder code and hints README to identify the module's exact aggregation rule, including how it chooses or combines values when a paper contributes multiple rows.
2. For each of items 1, 4, 15, 16, 23, 24, and 25, recompute min, Q1, median, Q3, and max from all rows.
3. Recompute the same statistics after reducing to one value per distinct paper, following the documented selection rule.
4. Compare both results with the displayed spot-check values. Only then change a T to C or W.
