# Experiment-setup hints and the algorithm view (v2.4 Step 4)

The criteria are pre-registered in `STEP4_CRITERIA.md`. **This is a read-only display aid.**

- It never changes ranking.
- `app.py` and the recommender do not import it.
- Nothing is shown unless a caller explicitly asks.
- It makes no LLM or network call and uses the standard library only.

## What it shows

| function | answers |
|---|---|
| `get_family_hints(family)` | For a benchmark family, the dimensionality, max evaluations or generations, and population size that published papers **reported**: median, interquartile range, range, and the number of papers |
| `get_algorithm_view(algorithm)` | For an algorithm family, the benchmark families it is most often tested on, with paper counts |

**What each call returns.** A dict with structured fields, plus a `text` block in plain English.

**How counts read.** Counts are distinct papers (`paper_key`), never rows, and always read "reported in N papers".

**Hiding rule.** A statistic supported by fewer than 5 papers reads "too few papers", with no number.

## Files

| file | role |
|---|---|
| `build_hints.py` | deterministic build. Reads `master_dataset_clean.csv` (read only; an LFS pointer is resolved to the verified local LFS object) and the recommender's existing mapping `paper_to_entity_map_v2.csv` → `entity_to_family_v5.csv`. Writes `hints.json` and `hints_manifest.json`. `--check` runs the traceability check. |
| `hints.py` | the two lookups |
| `hints.json` | every displayed number, with the row IDs (`Paper_ID`) that support it |
| `hints_manifest.json` | SHA-256 of the input and of `hints.json`; row, paper and family counts; parse rates; exclusions by reason; coverage |
| `make_spot_check.py`, `spot_check_pack.md` | 30 displayed statistics (seed 42) with their source rows, **pending human check** |

**Rebuilding:**

```
python v24/hints/build_hints.py --check
python v24/hints/make_spot_check.py
```

## Limits (read before using a number)

- **Settings are self-reported** and vary in what they mean. "Dimensionality" may be decision variables in one paper
  and something else in another.
- **Papers often do not state a setting.** Those papers are not counted. A median describes only the papers that
  stated a value.
- **`Max_Evaluations_or_Generations` is one combined column.** The source does not say whether a value counts fitness
  evaluations or generations, so no unit is given and the two are not separated.
- **Population size and max evaluations or generations are never marked missing in the source** (0% "Not Reported";
  10000 and 100 dominate). Some values may be fill-ins from data extraction rather than stated settings. This cannot be
  verified from the repository. Each statistic therefore shows the share of its papers that report the dataset-wide
  most common value.
- **Dimensionality is parsed strictly.** Ranges (`10D to 100D`), other quantities (cities, features, objectives,
  pixels) and free text are excluded and counted, not converted. Lists such as `2D, 5D, 10D` count every listed value.
  Within a paper, its values share one paper's weight.
- **Coverage is low by design.** Most benchmark families appear in fewer than 5 papers, so most show "too few papers".
  See `hints_manifest.json` for the numbers.
- **Algorithm names are grouped conservatively.** The key is lowercase and trimmed, and uses unambiguous Step 1c
  glossary abbreviations (DE, GA, PSO, …). Spelling variants such as "optimisation" and "optimization", and versions
  such as "NSGA-II" and "Non-dominated Sorting Genetic Algorithm II", may stay separate.
- **A count of papers says how often a pairing was reported,** not that it is a good choice.

## Step 5B: benchmark family → algorithms (`STEP5B_CRITERIA.md`)

This step adds new files only; `hints.json`, `build_hints.py` and `hints.py` are unchanged.

- **Builder:** `build_family_algorithms.py` writes `algorithms_by_family.json` and its manifest. `--check` recomputes
  every count from its listed rows, checks completeness and the under-5 rule, confirms `hints.json` is unchanged, and
  confirms a rebuild is byte-identical.
- **What it lists:** for each family with rows from at least 5 papers, at most 5 algorithms, each "reported in N papers"
  and each with N ≥ 5.
- **Lookup:** `family_algorithms.get_family_algorithms(family_id_or_name)`.
- **Winners are not built.** `Winning_Strategy` equals `Algorithm_Name` in every row, so the source does not say which
  algorithm won.
- **Coverage is low**, because algorithm names are fragmented: most families have many algorithms with fewer than 5
  papers each (the counts are in the manifest).
- **Spot-check:** `spot_check_pack_algorithms.md` is pending human check.
