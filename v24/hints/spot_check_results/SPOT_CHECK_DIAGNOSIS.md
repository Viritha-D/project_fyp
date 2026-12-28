# Spot-check diagnosis (v24 Step 4, reviewer DR)

This note contains facts from a read-only diagnosis only. It changes no C or T decision in `spot_check_DR.md`; those stay the reviewer's. No module code, `hints.json` or earlier note was changed.

## Source and method

**Source data.** The rows come from the local Git LFS object of `master_dataset_clean.csv`, the same object the builder reads. Its SHA-256 (`4119193c55d1c533a156fd67b84a92a7d97d4fc304c09cf63561ffcd733f8a63`) and size (8,002,073 bytes) were verified first. Papers are identified by `paper_key` from `paper_to_entity_map_v2.csv`.

**Independent recompute.** The script does not import `build_hints.py`; it has its own parser and its own quantile code. From `hints.json` it reads only the row IDs that support each statistic, never the statistics themselves.

## 1. How the module computes a family statistic

**It uses neither one value per paper nor all rows.** It works on the set of distinct values per paper, with each paper's weight split equally over its values. The deciding lines are in `v24/hints/build_hints.py`:

```
171:            per_paper[r['_paper_key']].update(vals)      # a paper's distinct parsed values over its rows in the family
135:    for vals in paper_values.values():
137:            pts[v] += Fraction(1, len(vals))             # each of a paper's k distinct values gets weight 1/k
141:    def q(p):
145:            if cum >= p * n:                             # smallest reported value with cumulative weight >= q x N
```

**What follows from this:**

- **Duplicate rows collapse.** Several rows with the same value count once for their paper.
- **Each paper totals weight 1,** however many rows or values it has.
- **Quantiles never interpolate.** The median and quartiles are always values that some paper reported.
- **The README says the same:** "Within a paper, its values share one paper's weight" (`v24/hints/README.md`, line 54).
- **The pack quotes distinct values per paper,** not every row (`make_spot_check.py` joins the sorted set of raw values).

## 2. The seven undecided items, computed three ways

**The three methods:**

- **builder rule:** the module's rule (section 1), recomputed independently.
- **all rows flattened:** one value per supporting row, equally weighted. The median is the usual middle value (the mean of the two middle values when the count is even), and the quartiles use `statistics.quantiles(method="inclusive")`.
- **quoted values flattened:** each paper's distinct values as quoted in the pack, pooled without weights. This is the reviewer's recount.

| # | item | displayed | builder rule (recomputed) | all rows flattened | quoted values flattened | per-paper values used by the builder |
|---|---|---|---|---|---|---|
| 1 | leukemia (F00017): max_evaluations_or_generations | median 100, IQR 50 to 10000, range 50 to 400000; N 5 | median 100, IQR 50 to 10000, range 50 to 400000; N 5: **same as displayed** | median 100, IQR 50 to 10000, range 50 to 400000 (13 row values) | median 5050, IQR 62.5 to 10000, range 50 to 400000 (6 values) | 2019 CEC "highdimensionalfeatureselectionmethodofd…": [50, 10000]; 2020 GECCO "multilayerheterogeneousensemblewithclass…": [100]; 2021 GECCO "cooperativecoevolutionarymultiobjectiveg…": [400000]; 2021 GECCO "geneticprogrammingforborderlineinstanced…": [50]; 2024 GECCO "archivebasedmultiplefeatureconstructionm…": [10000] |
| 4 | CEC 2020 suite (F00043): max_evaluations_or_generations | median 10000, IQR 10000 to 10000, range 500 to 10000000; N 5 | median 10000, IQR 10000 to 10000, range 500 to 10000000; N 5: **same as displayed** | median 10000, IQR 500 to 10000, range 500 to 10000000 (22 row values) | median 30000, IQR 10000 to 1500000, range 500 to 10000000 (8 values) | 2020 CEC "colshadeforrealworldsingleobjectiveconst…": [10000]; 2020 CEC "improvingcuckoosearchincorporatingchange…": [50000, 1000000, 3000000, 10000000]; 2021 CEC "noveltysearchinparticleswarmoptimization…": [10000]; 2022 CEC "stepsizeindividualizationacasestudyforth…": [10000]; 2024 CEC "bkaoptimizationalgorithmbasedonsinecosin…": [500] |
| 15 | Traveling Salesman Problem (F00160): max_evaluations_or_generations | median 10000, IQR 10000 to 10000, range 80 to 5000000; N 5 | median 10000, IQR 10000 to 10000, range 80 to 5000000; N 5: **same as displayed** | median 10000, IQR 10000 to 100000, range 80 to 5000000 (14 row values) | median 10000, IQR 10000 to 300000, range 80 to 5000000 (7 values) | 2021 CEC "anadaptiveandnearparameterfreebrkgausing…": [10000]; 2021 FOGA "onthepotentialofnormalizedtspfeaturesfor…": [10000]; 2024 GECCO "evolutionaryalgorithmwithcrossgeneration…": [10000]; 2024 GECCO "greedystrategiestoimprovephasedgeneticpr…": [100000, 500000, 5000000]; 2018 PPSN "acomparativestudyoflargescalevariantsofc…": [80] |
| 16 | CEC 2015 suite (F00244): dimensionality | median 30, IQR 10 to 50, range 10 to 100; N 5 | median 30, IQR 10 to 50, range 10 to 100; N 5: **same as displayed** | median 50, IQR 30 to 100, range 10 to 100 (28 row values) | median 50, IQR 30 to 75, range 10 to 100 (11 values) | 2022 CEC "adaptivemultisubpopulationbaseddifferent…": [30, 50, 100]; 2023 CEC "differentialevolutionwithclusteringbased…": [30, 50, 100]; 2023 CEC "differentialevolutionwithfitnessbasednic…": [30, 50, 100]; 2024 CEC "generalizationabilityoffeaturebasedperfo…": [10]; 2022 GECCO "selectorselectingarepresentativebenchmar…": [10] |
| 23 | TSPLIB (F00499): max_evaluations_or_generations | median 10000, IQR 10000 to 10000, range 1000 to 500000; N 9 | median 10000, IQR 10000 to 10000, range 1000 to 500000; N 9: **same as displayed** | median 10000, IQR 10000 to 10000, range 1000 to 500000 (57 row values) | median 10000, IQR 4250 to 10000, range 1000 to 500000 (12 values) | 2021 FOGA "computingdiversesetsofhighqualitytsptour…": [500000]; 2020 GECCO "evolvingdiversesetsoftoursforthetravelli…": [10000]; 2020 GECCO "whymanytravellingsalesmanprobleminstance…": [10000]; 2021 GECCO "anefficientimplementationofiterativepart…": [10000]; 2021 GECCO "partialacoasagamutationoperatorappliedto…": [100000]; 2022 GECCO "anewantcolonyoptimizationmetaheuristicba…": [1000, 1500, 10000]; 2022 GECCO "nichingbasedevolutionarydiversityoptimiz…": [10000]; 2023 GECCO "diversityoptimizationforthedetectionandc…": [10000]; 2026 GECCO "vehicleroutingproblemwithresourceconstra…": [2000, 5000] |
| 24 | TSPLIB (F00499): population_size | median 100, IQR 50 to 200, range 5 to 16384; N 9 | median 100, IQR 50 to 200, range 5 to 16384; N 9: **same as displayed** | median 100, IQR 100 to 128, range 5 to 16384 (57 row values) | median 114, IQR 62.5 to 406.5, range 5 to 16384 (14 values) | 2021 FOGA "computingdiversesetsofhighqualitytsptour…": [50]; 2020 GECCO "evolvingdiversesetsoftoursforthetravelli…": [100]; 2020 GECCO "whymanytravellingsalesmanprobleminstance…": [300, 16384]; 2021 GECCO "anefficientimplementationofiterativepart…": [100]; 2021 GECCO "partialacoasagamutationoperatorappliedto…": [128]; 2022 GECCO "anewantcolonyoptimizationmetaheuristicba…": [10, 25, 200, 442]; 2022 GECCO "nichingbasedevolutionarydiversityoptimiz…": [100]; 2023 GECCO "diversityoptimizationforthedetectionandc…": [5]; 2026 GECCO "vehicleroutingproblemwithresourceconstra…": [512, 10000] |
| 25 | schwefel (F00660): population_size | median 50, IQR 50 to 100, range 4 to 100; N 6 | median 50, IQR 50 to 100, range 4 to 100; N 6: **same as displayed** | median 100, IQR 50 to 100, range 4 to 100 (17 row values) | median 75, IQR 50 to 100, range 4 to 100 (6 values) | 2020 GECCO "distributedrandomwalksforfitnesslandscap…": [100]; 2020 GECCO "modellingparameterconfigurationspaceswit…": [4]; 2021 GECCO "ondetectingthenoveltiesinmetaphorbasedal…": [50]; 2025 GECCO "usingvariableinteractiongraphstoimprovep…": [50]; 2026 GECCO "doesdimensionalityreductionviarandomproj…": [100]; 2018 PPSN "acomparativestudyoflargescalevariantsofc…": [100] |

The per-paper column shows the year, the venue and the start of the normalised title key.

## 3. The 13 items compared only with `hints.json`, now recomputed from the dataset

**Method.** The builder rule was applied with the independent code to the dataset rows named in `hints.json`, and the result compared with the values displayed in the pack.

| # | item | recomputed min, Q1, median, Q3, max | distinct papers | vs displayed pack values |
|---|---|---|---|---|
| 2 | ZDT (F00032): max_evaluations_or_generations | 100, 600, 6500, 10000, 80000 | 20 | match |
| 3 | ZDT (F00032): population_size | 5, 80, 100, 100, 120 | 20 | match |
| 5 | rosenbrock (F00053): dimensionality | 2, 3, 20, 80, 1000 | 19 | match |
| 6 | rosenbrock (F00053): max_evaluations_or_generations | 50, 1000, 10000, 10000, 10000000 | 21 | match |
| 7 | rastrigin (F00054): max_evaluations_or_generations | 8, 1000, 10000, 10000, 3000000 | 27 | match |
| 8 | CEC 2017 suite (F00090): max_evaluations_or_generations | 100, 10000, 10000, 50000, 500000 | 44 | match |
| 9 | CEC 2017 suite (F00090): population_size | 5, 50, 100, 100, 1000 | 44 | match |
| 10 | WFG (F00093): max_evaluations_or_generations | 150, 500, 10000, 10000, 1000000 | 15 | match |
| 13 | CEC 2013 suite (F00135): dimensionality | 1, 30, 50, 1000, 100000 | 16 | match |
| 14 | CEC 2013 suite (F00135): population_size | 10, 100, 100, 100, 1000 | 22 | match |
| 19 | NK landscape (F00299): population_size | 1, 100, 100, 100, 400 | 14 | match |
| 20 | BBOB (COCO) (F00434): dimensionality | 2, 3, 5, 10, 320 | 29 | match |
| 21 | OneMax (F00445): population_size | 1, 1, 2, 100, 40000 | 32 | match |

**All 27 family-statistic items in the pack:** 27 of 27 match the independent recompute under the builder rule. Items 28 to 30 are algorithm-view counts and were not part of this recompute.

## 4. Classification of the seven items

| # | item | classification |
|---|---|---|
| 1 | leukemia (F00017): max_evaluations_or_generations | **row-level / paper-level counting difference, not a module error.** The builder rule reproduces every displayed number. Cause: one paper reports two values (50 and 10000) and gets half weight on each; pooling the quoted values without weights moves the median to 5050. |
| 4 | CEC 2020 suite (F00043): max_evaluations_or_generations | **row-level / paper-level counting difference, not a module error.** The builder rule reproduces every displayed number. Cause: one paper reports four values (50000 to 10000000), each at weight 1/4; unweighted pooling lets that paper supply half of the eight quoted values. |
| 15 | Traveling Salesman Problem (F00160): max_evaluations_or_generations | **row-level / paper-level counting difference, not a module error.** The builder rule reproduces every displayed number. Cause: one paper reports three values (100000, 500000, 5000000), each at weight 1/3; unweighted pooling widens the IQR. |
| 16 | CEC 2015 suite (F00244): dimensionality | **row-level / paper-level counting difference, not a module error.** The builder rule reproduces every displayed number. Cause: three papers each report 30, 50 and 100 (weight 1/3 each) and two report 10; unweighted pooling and row-level counting give median 50. |
| 23 | TSPLIB (F00499): max_evaluations_or_generations | **row-level / paper-level counting difference, not a module error.** The builder rule reproduces every displayed number. Cause: two papers report several values each; under weights the IQR stays 10000 to 10000, while unweighted pooling of the quoted values widens it. |
| 24 | TSPLIB (F00499): population_size | **row-level / paper-level counting difference, not a module error.** The builder rule reproduces every displayed number. Cause: two papers report several values (four and two), each down-weighted; the row-level median is 100 like the displayed value, the unweighted quoted-value median is 114. |
| 25 | schwefel (F00660): population_size | **row-level / paper-level counting difference, not a module error.** The builder rule reproduces every displayed number. Cause: six papers, one value each; the quoted-value median 75 is the mean of the two middle values (50 and 100), whereas the builder returns a reported value (the smallest whose cumulative weight reaches half: 50). |

**Summary.** None of the seven is a module error. Each displayed statistic equals the module's pre-registered rule (STEP4_CRITERIA.md section 4) applied to the listed rows. The recounts differ because they weight values or rows differently, or take the median of an even count as the mean of the two middle values.

## 5. What this diagnosis does not establish

- **Which counting method is preferable.** That is a design question; the module follows the pre-registered rule.
- **What the original papers say.** The checks run against the extracted dataset, not the original papers.
- **The algorithm-view items (28 to 30).** They were not recomputed here; the automated traceability check of Step 4 covers them.
