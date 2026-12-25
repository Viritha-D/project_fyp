# v2.4 Step 4: experiment-setup hints and the algorithm view (pre-registered)

| | |
|---|---|
| date | 2026-12-25 |
| committed | before any code of this step; no LLM or network call is part of this step |
| status | exploratory display feature. **It never affects ranking.** Nothing is shown unless the module is called explicitly, and `app.py` does not import it. |

## 1. Purpose

Two read-only views, both built from what published papers report:

- **Benchmark family → typical settings.** Shows the experiment settings that papers report when they use the family:
  dimensionality, maximum evaluations or generations, and population size.
- **Algorithm family → benchmark families.** Shows which benchmark families an algorithm is most often tested on.

**Wording is always "reported in N papers".** It is never "recommended", "best", "should" or "typical value to use".

## 2. Source, inspected before writing these criteria

The source is `master_dataset_clean.csv`, **read only**.

**Where the content comes from.** In this checkout the file is a Git LFS pointer (oid
`4119193c55d1c533a156fd67b84a92a7d97d4fc304c09cf63561ffcd733f8a63`, 8,002,073 bytes). The builder reads the content
from the local LFS object whose SHA-256 equals that oid, and verifies the hash. It never writes to the file or to the
LFS store. The content is byte-identical to the original upload (commit `049a369`) and to the frozen copy
`papers_master_v2.csv`.

**Measured on 2026-12-25:**

| item | value |
|---|---|
| rows | 11,342 |
| columns | 29: `Conference, Paper_ID, Original_Paper_ID, Category, Evaluation_Dataset, Environment, Target_Landscape, Winning_Strategy, Paper_Title, Authors, Year, Source_File, GECCO_Track, Industry, Problem_Context, Dataset_Name, Source_Platform, Benchmark_Name, Dimensionality, Modality, Separability, Landscape_Characteristics, Algorithm_Name, Population_Size, Max_Evaluations_or_Generations, Mutation_Rate, Crossover_Rate, Performance_Metric, Is_Optimal_Found` |
| distinct `Paper_ID` | 11,342: unique per row, so this is the **row ID** used for traceability |
| distinct `Original_Paper_ID` | 5,903 |
| distinct `Paper_ID` roots (`P<year>_<conference>_<number>`, the `_Ext_NN` suffix removed) | 1,494 |
| distinct project papers (`paper_key` = `Conference\|Year\|normalised title`, frozen in `paper_to_entity_map_v2.csv`) | 1,488 |

### Why the project uses about 1,488 papers, not 5,903 (nothing is changed by this step)

**No row and no paper is excluded.** All 11,342 rows carry a `paper_key` and an entity, and every entity has a family.
The gap comes from what is being counted:

| step | count | reason |
|---|---|---|
| distinct `Original_Paper_ID` | 5,903 | **Not a paper ID.** Every value has the form `Paper_NNN_Ext_MM`, an extraction-row label numbered within each source file. The same label recurs across conferences and years: 2,013 labels belong to 2 to 13 different papers. Each label holds exactly one row per paper. |
| distinct `Paper_ID` roots | 1,494 | One root per extracted paper; its rows are `_Ext_01`, `_Ext_02`, … |
| distinct `paper_key` | 1,488 | The frozen paper key (`scripts/data/v2_step1_validate.py`) merges **6 pairs** of roots that carry the same Conference, Year and normalised title (PReMI papers recorded under two IDs). |

**Papers are counted by `paper_key`,** the identity the recommender and every evaluation use.

### Field facts that limit what can be shown

| field | what the data shows | consequence |
|---|---|---|
| `Dimensionality` | 2,118 rows "Not Reported" and 1,380 "Variable"; otherwise mostly `ND`, lists such as `2D, 5D, 10D`, ranges, or other quantities such as `N cities` or `N features` | strict parsing (section 4) |
| `Max_Evaluations_or_Generations` | **one combined column.** It is a plain integer in 100% of rows, never "Not Reported"; 10000 appears in 4,300 rows | the source does not say whether a value counts evaluations or generations. It is shown under the combined name, **with no unit invented**. |
| `Population_Size` | a plain integer in 100% of rows, never "Not Reported"; 100 appears in 6,899 rows | see the caveat below |

**Caveat, shown with every value of these two fields.** The source never marks these fields missing. The repository
does not document why (`docs/audit_report.md` lists 0% missing for both). Values may therefore include fill-ins from
extraction rather than settings stated in the paper. This cannot be verified from the repository. The share of
supporting papers whose value equals the field's most common value overall (10000 and 100) is shown next to each
statistic, as information.

## 3. Mapping rows to benchmark families

**The existing mapping is used, and no new mapping is created:**

- the row's `Paper_ID` gives its `entity_id` in `paper_to_entity_map_v2.csv` (the same order is asserted, as in
  `evaluate.load()`);
- the `entity_id` gives its `family_id` in the frozen `entity_to_family_v5.csv`;
- family names come from `families_v5.json`.

**Unmapped rows.** A row is listed as **unmapped** (by `Benchmark_Name`, with counts, and never guessed) if:

- its entity has no family; or
- its `resolution_method` is `no_benchmark_name`.

Measured: 1 row (`Benchmark_Name` "Not Reported"). Unmapped rows feed no statistic.

## 4. Settings per benchmark family

**Counting.** Papers are counted, never rows. A paper is one `paper_key`.

**Strict parsers.** A raw value yields a set of positive integers, or it is excluded with a reason:

| raw form | result |
|---|---|
| empty, `Not Reported`, `NR`, `N/A`, `unknown` | excluded: *not reported* |
| starts with `Variable` | excluded: *variable* |
| an integer, optionally with thousands commas (`100,000`) | that integer |
| an integer in scientific notation (`1e5`, `3E6`) | that integer, if it is a whole number |
| dimensionality only: the integer followed by `D`, or by `variables`, `decision variables` or `dimensions` (`30D`, `30 D`, `3 variables`) | that integer |
| a list of the above joined by `,`, `;`, `/`, `and` or `&` (`2D, 5D, 10D`; `30 and 50`) | every listed value |
| a range (`10D to 100D`, `10-100`, `10–100`) | excluded: *range* (the values in between are not reported) |
| anything else, including other quantities (`cities`, `features`, `objectives`, `pixels`, `bits`, `nodes`, …), decimals, zero, negatives and extra text | excluded: *unparseable* |

**Per-paper values.** A paper's values for a field are the set of distinct parsed values over its rows in that family.

**Statistics per family and field:**

- **Weights.** Each paper has total weight 1, split equally over its distinct values, so no paper dominates.
- **Median and interquartile range.** Weighted quantiles that always return a reported value: the smallest value whose
  cumulative weight is at least q × total, for q = 0.25, 0.5 and 0.75.
- **Spread and support.** The minimum to maximum, and N, the number of supporting papers.
- **Nothing synthetic.** No average of strings, no interpolation and no invented unit.

**Parse rates.** Reported per field, over all mapped rows and over papers: the share of rows parsed, and the share of
papers with at least one parsed value. Exclusions are counted by reason.

**Hiding rule.** A statistic is hidden when fewer than **5 distinct papers** support it. The display then reads "too
few papers" and shows no number.

## 5. Algorithm view

**The grouping key** (used for grouping only; raw names are kept and shown):

1. lowercase, trim and collapse whitespace;
2. if the whole name is an abbreviation in the Step 1c glossary, it is replaced by the expansion;
3. if the name has the form `X (Y)`, where Y is a glossary abbreviation whose expansion equals normalised X, the key is
   the expansion;
4. otherwise the key is the normalised name.

**Abbreviations that are not expanded:**

- abbreviations listed as ambiguous in `ambiguous.json` (GP, ES, EDA, HV, COCO, SAT);
- names "Not Reported", empty, or "unknown", which are excluded.

**Which families are shown.** Only algorithm families with **at least 5 papers**. For each, the top 5 benchmark families
by distinct paper count; ties are broken by family ID.

**The hiding rule still applies.** A benchmark family reported in fewer than 5 of the algorithm family's papers is not
shown with a number. The display says how many such families were omitted.

## 6. Traceability

**Every displayed number carries its supporting row IDs** (`Paper_ID`) in `hints.json`.

**An automated check recomputes every displayed number from those rows alone, straight from the source CSV:**

- each family statistic (median, quartiles, minimum, maximum, N and the most-common-value share);
- each algorithm-view paper count.

**A mismatch fails the check.**

## 7. Acceptance rule (fixed now)

| rule | requirement |
|---|---|
| (a) | 100% of displayed numbers are traceable to source rows, by the automated check |
| (b) | no statistic is displayed with fewer than 5 papers |
| (c) | the module tests pass, and the existing suite still passes |
| (d) | a human spot-check pack exists: `spot_check_pack.md`, 30 displayed statistics drawn with `random.Random(42)`, source rows quoted, marked pending. The assistant does not judge it. |

**Information only, not pass/fail:**

- **coverage:** the share of benchmark families with at least one displayed statistic;
- the parse rates;
- the share of algorithm families shown.

## 8. Not in scope

- ranking changes;
- app integration (the app is unchanged, and `app.py` does not import the module);
- any LLM or network call;
- the 55 development queries and the 60 test queries;
- Step 3.
