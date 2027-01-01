# v2.4 Step 5B: algorithm view, benchmark family → algorithms (pre-registered)

| | |
|---|---|
| date | 2027-01-01 |
| committed | before any code of this step. This step makes no LLM or network calls. |
| status | exploratory display feature. **Default OFF**; `app.py` does not import it. It never affects ranking. |

## 1. Purpose

For a benchmark family, show the algorithm families that papers most often report using on it. Step 4 already has the
reverse view (algorithm → benchmark families, in `hints.json`).

**The wording is always "reported in N papers".** It is never "recommended", "best" or "should".

## 2. Winners: not extractable (state check, 2027-01-01)

The check read `master_dataset_clean.csv` only, via the local LFS object whose SHA-256 equals the pointer's oid
`4119193c55d1c533a156fd67b84a92a7d97d4fc304c09cf63561ffcd733f8a63`. It covered 11,342 rows.

**`Winning_Strategy`:**
- 3,343 distinct values, 0 empty.
- It is **character-for-character identical to `Algorithm_Name` in all 11,342 rows**, with no normalisation needed.
- For every one of the 1,494 papers, the set of `Winning_Strategy` values equals the set of `Algorithm_Name` values. A
  paper with several compared algorithms therefore lists each of them as its "winner".
- So the column records the algorithm each row describes, not which algorithm won.

**`Is_Optimal_Found`:**
- Values: `Not Reported` 8,499, `True` 1,653, `False` 1,190; 0 empty.
- It says whether a row's algorithm reached the optimum. It does not compare algorithms.

**Therefore "which algorithm won" cannot be extracted with strict rules. No "reported as best" count is built.** Only
"algorithms used" is built, and `algorithms_by_family.json` records `winners_extractable: false` with this reason.

## 3. Build (fixed)

**Files:**
- A **new** builder, `v24/hints/build_family_algorithms.py`, writes a **new** file,
  `v24/hints/algorithms_by_family.json`, and a manifest.
- `hints.json`, `build_hints.py`, `hints.py` and every glossary file stay byte-identical.

**Inputs:**
- The builder imports `build_hints`'s source reader, row loader and `algorithm_key` unchanged.
- It uses the same family mapping: `paper_to_entity_map_v2.csv` → `entity_to_family_v5.csv` → `families_v5.json`.

**Rules:**
- The counting unit is the paper (`paper_key`). Rows without a family, and rows whose algorithm name is not reported,
  are not used.
- **Families shown:** a family is listed only if at least **5** distinct papers have rows for it.
- **Algorithms listed:** for a listed family, at most the top **5** algorithm keys, ranked by distinct papers on that
  family, ties broken by key.
  - An algorithm is listed only if **at least 5 papers** report it on that family; this is Step 4's hide-under-5 rule.
  - The number of algorithms with fewer than 5 papers is recorded as a count only.
  - A listed family with no algorithm at 5 or more papers shows "no algorithm is reported on it in at least 5 papers".
- **Wording:** "reported in N papers".

**Traceability (same rule as Step 4):**
- Every displayed count lists its source row IDs.
- A `--check` mode recomputes every count from those listed rows only, re-read from the source, and also checks:
  - completeness: the listed rows are exactly the supporting rows;
  - the under-5 rule;
  - that `hints.json` is unchanged.

## 4. Acceptance (fixed)

- **(a) Traceability:** `--check` reports 0 problems.
- **(b) Hide-under-5:** the smallest displayed N is at least 5.
- **(c) Tests:** the module tests and the existing suite pass.
- **(d) Spot-check pack:** a 30-item pack, `spot_check_pack_algorithms.md`, exists.
  - It is drawn with `random.Random(42)` from the sorted list of displayed (family, algorithm) entries.
  - It quotes the source rows.
  - It is marked pending human check and is not judged by the builder's author.

**Limits stated now:**
- Algorithm names are grouped only by normalisation and whole-name glossary abbreviations, as in Step 4. Variants such
  as "NSGA-II with X" stay separate.
- Counts show use in papers, not quality.
