# v2.4 status (for the write-up)

Updated 2027-01-01 on `v2.4-dev`. Facts only; every number names the file it comes from. **None of these modules is
used by the app:** `app.py` and the Streamlit app import none of `v24/normalise/`, `v24/understand/`, `v24/hints/` or
`v24/human_questions/`, and v2.3 with every frozen file (`retrieval_v2/evaluation/FROZEN_HASHES.txt`,
`FROZEN_HASHES_v23.txt`) is unchanged.

## Step 1c: glossary normaliser (`v24/normalise/`)

| | |
|---|---|
| **What it does** | Appends expansions to the user's query from a reviewed glossary: abbreviations, phrases, UK→US spellings. It never rewrites the user's words and has no typo correction. Six ambiguous abbreviations (GP, ES, EDA, HV, COCO, SAT) are offered as suggestions only (`v24/STEP1C_NOTE.md`). |
| **Default state** | OFF. Not connected to `app.py`. |
| **Glossary statuses** | After the two reviews: 134 verified, 39 rejected, 16 draft. Of the 145 `glossary.json` rows, 90 verified, 39 rejected and 16 draft; all 38 UK→US pairs and all 6 ambiguous entries verified (`v24/normalise/review/APPLY_RESULT.md`). |
| **Applied changes, paper-derived queries, verified-only** | Seed 42: 248 changes in 185 of 558 queries. Seed 43: 253 changes in 189 of 548. Before the statuses were set: 249 and 254, the only difference being row 107, "no gradient", now draft (`v24/normalise/review/results_step1c_paper_verified.json`, `v24/results_step1c_paper.json`). |
| **Harm** (normalised minus baseline, 95% bootstrap interval, verified-only; `results_step1c_paper_verified.json`) | **Seed 42:** blend hit@1 −0.0018 [−0.0125, +0.0090], hit@5 −0.0018 [−0.0108, +0.0072], MRR −0.0024 [−0.0105, +0.0051]; stacked hit@1 +0.0018 [−0.0072, +0.0108], hit@5 +0.0018 [−0.0108, +0.0161], MRR +0.0008 [−0.0058, +0.0075]. **Seed 43:** blend hit@1 +0.0000 [−0.0109, +0.0109], hit@5 +0.0018 [−0.0073, +0.0109], MRR +0.0016 [−0.0060, +0.0092]; stacked hit@1 +0.0036 [−0.0055, +0.0128], hit@5 +0.0073 [−0.0073, +0.0219], MRR +0.0022 [−0.0043, +0.0085]. Every interval includes 0. All values are identical to the run before the statuses were set. |
| **Development queries, verified-only** | 29 changes in 23 of 55 queries, identical text to the run before the statuses were set. Blend hit@1 +0.073 [+0.018, +0.145], hit@5 +0.000 [−0.055, +0.055], MRR +0.052 [+0.010, +0.102]; stacked hit@1 +0.018 [−0.036, +0.091], hit@5 +0.073 [+0.018, +0.145], MRR +0.022 [−0.019, +0.074] (`v24/normalise/review/results_step1_phase2.json`). The 55 development queries were already used for normalisation decisions (`STEP1C_NOTE.md`). |
| **Verdict** | Not adopted. Of the two adoption conditions in `STEP1C_NOTE.md`, (a) human verification and a verified-only re-run has been done, with 16 rows still draft because the two reviewers did not agree on them; (b) fresh human-written questions for a new evaluation is not met, because the 100 collected questions are unlabelled. |
| **Limits** | No harm is shown, and no benefit is shown on the paper-derived queries: every interval includes 0. Since `5ce7dc8` the module uses verified rows only by default; draft rows are used only with `include_draft=True`, and rejected rows are never used (`v24/normalise/README.md`). The glossary fallback in `v24/understand/core.py` passes `verified_only=False` explicitly, so it still uses draft rows. The verified-only runs are exploratory: 16 rows are still draft. |
| **Main commits** | `35c4978` module; `29ee329` rule frozen; `b652f06` first harm check; `207c2e2` note; `0e375ad` statuses applied; `83099bd` verified-only re-run; `9ce04b3` status tests; `5ce7dc8` verified rows by default |

## Step 2: query understanding with show-back (`v24/understand/`)

| | |
|---|---|
| **What it does** | Sends the query to an LLM (Gemini), which returns structured fields from a closed vocabulary, each backed by a quote from the query. It shows these back to the user and appends them to the retrieval text. Falls back to the glossary-only path on failure (`v24/understand/README.md`). |
| **Default state** | OFF. Not connected to `app.py`. |
| **Evidence, pre-registered rule** (`v24/understand/STEP2_CLOSE.md`) | (a) typo recovery, the blend's hit@5 interval above 0 on both seeds: **missed**; seed 42 +0.030 [+0.000, +0.065], seed 43 +0.025 [−0.005, +0.055]. (b) no harm on clean queries: met. (c) 0 unsupported fields after validation: met on both seeds. (d) fallbacks: met; error rate 1.375% (11 of 800), every failure fell back. |
| **Evidence, human review** (`v24/understand/judging/REVIEW_JUDGING_NOTE.md`) | On 30 vague probes, a single human judge flagged 4 show-backs as stating something not in the query: **4 of 30 = 13.33%, 95% Wilson interval 5.31% to 29.68%**. All four had passed the automated validator. |
| **Verdict** | **Not an adopt-candidate** (`STEP2_CLOSE.md`). The 400 paper-derived evaluation queries are spent for this module. |
| **Limits** | The validator checks only that each value comes from the closed vocabulary and is backed by a quote that appears in the query. It does not check whether the value goes beyond the quote; that is the gap the human review measured. One judge only, so no agreement statistic. 30 probes give a wide interval. |
| **Main commits** | `06b4d12` module; `e12219d` cache key; `5415d78` close note; `e3a543a` judging note |

## Step 4: experiment-setup hints and algorithm view (`v24/hints/`)

| | |
|---|---|
| **What it does** | For a benchmark family, shows the dimensionality, max evaluations or generations, and population size that published papers reported. Each shows the median, quartiles, range and "reported in N papers". It also has an algorithm view. Counts always read "reported in N papers" (`v24/hints/README.md`); the criteria rule out "recommended" (`STEP4_CRITERIA.md`). |
| **Default state** | OFF. `hints.py` is not imported by `app.py`. |
| **Coverage** (`v24/hints/hints_manifest.json`) | 33 of 2,172 benchmark families with rows have at least one displayed statistic; 85 family statistics are displayed. The algorithm view shows 29 of 3,312 algorithm families. A statistic with fewer than 5 papers reads "too few papers". |
| **Acceptance rule (a) to (d)** (`STEP4_CRITERIA.md` section 7) | (a) traceability: 676 displayed numbers checked, 0 problems (`build_hints.py --check`, rerun 2027-01-01 on a scratch rebuild whose `hints.json` was byte-identical to the committed one). (b) the smallest N among the 85 displayed family statistics is 5 (read from `hints.json`). (c) module tests and the existing suite pass. (d) the 30-item spot-check pack exists (`spot_check_pack.md`). |
| **Human spot-check** (`v24/hints/spot_check_results/spot_check_DR_final.md`) | 30 C, 0 W, 0 T (one reviewer, DR). Seven items first disagreed with a recount of the quoted values. `SPOT_CHECK_DIAGNOSIS.md` recomputed them under the module's rule, which reproduced every displayed number, and the reviewer then marked them C on that basis. 7 items carry a "suspect default" flag. |
| **Display rule** | Paper-weighted distinct values: each paper's distinct reported values share one paper's weight, and a quantile is the smallest reported value whose cumulative weight reaches q × N. This is **not** the plain median of the quoted values (`README.md`; `SPOT_CHECK_DIAGNOSIS.md`). |
| **Verdict** | Meets its pre-registered acceptance rule (a) to (d). App integration was out of scope, and the module is not in the app. |
| **Limits** | Population size and max evaluations may contain default values that papers copied rather than chose; 100 and 10000 are the most common values. The values are self-reported, extracted data, not checked against the papers' text. Coverage is low by design. The reviewer recorded that the display should state this rule; it does not yet. The spot-check had one reviewer, and 13 of its family items were compared with `hints.json` (module output), not recomputed by the reviewer. `hints_manifest.json` records the pre-review SHA-256 of `glossary.json`: the builder reads only `from` and `to`, not `status`, and a rebuild gives byte-identical `hints.json`. |
| **Main commits** | `ce9601a` criteria; `678b408` builder; `13763d8` built hints; `9c61fac` lookups; `c253252` spot-check pack; `1b96f23` diagnosis; `73fd653` final spot-check |

## Glossary review (`v24/normalise/review/`)

| | |
|---|---|
| **What it is** | Two human reviewers decided accept, reject or unsure (A/R/U) on all 189 glossary rows: 145 numbered rows, 38 UK→US pairs and 6 ambiguous abbreviations. |
| **Evidence** (`APPLY_PLAN.md`, `APPLY_RESULT.md`) | Reviewer 1 (SNK): A 136, R 39, U 14. Reviewer 2 (AK): A 140, R 44, U 5. Agreement 177 of 189; Cohen's kappa 0.848. Rule, pre-registered in `APPLY_PLAN.md` before any change: both A gives verified (134), both R gives rejected (39), any other pair stays draft (16). |
| **Verdict** | Applied as pre-registered. The 16 rows without agreement stay draft: 28, 39, 65, 66, 67, 70, 71, 72, 73, 79, 80, 81, 99, 104, 107 and 108. |
| **Limits** | No third reviewer took part. Reviewer 1's JSON was transcribed from a PDF, and six appended texts were corrected as recorded in the file. |
| **Main commits** | `231feb1` Reviewer 1; `b1a9186` Reviewer 2; `2e9215c` plan; `0e375ad` applied |

## Human questions (`v24/human_questions/`)

| | |
|---|---|
| **What it is** | Questions written for the project through a form: 102 responses from 2026-12-25 to 2026-12-29. After dropping the test row and one exact duplicate, 100 questions remain (`COLLECTION_NOTE.md`). |
| **State** | `questions_v1.json`: 100 questions (question_id, question, kind), **locked**, SHA-256 `25b4aaa160d8989d460f4e15c5c658683b0ec373c226d848e8bc756824d5d4ff`. Made from a CSV with SHA-256 `aac1b85dd4f3714e0f586d731ff4fbea220181bbd27c8fa20b2e49a8046f5730` (`LOCK_NOTE.md`). `prepare_form_set.py` reproduces the cleaned set byte for byte. Kinds: Applied 57, Theory 31, Unusual 12. |
| **Verdict** | Unlabelled. Labelling is deferred; there is no development/sealed split, and no system output exists for these questions. |
| **Limits** | Authorship and AI assistance were not verified (the form did not ask about AI), nor was the contributors' non-team status. |
| **Main commits** | `38f693a` collection note; `0794185` preparation script; `527e0bb` questions; `1f597c3` lock |

## Step 5A: formula input with ELA (`v24/ela/`)

| | |
|---|---|
| **What it does** | The user types one continuous, single-objective formula in `x1..xd` or `x[1]..x[d]` (2 ≤ d ≤ 50) and a box. An AST-whitelist parser with its own float interpreter (no eval or exec) reads it. The module measures 9 landscape features from at most 1,201 evaluations with a fixed seed, and lists the 3 reference families with the nearest features. The reference set is 17 textbook families × d ∈ {2, 5, 10, 20}, 68 entries. Anything unsupported gets a fixed message and a reason (`v24/ela/STEP5_CRITERIA.md`, `v24/ela/README.md`, `v24/ela/reference_features.json`). |
| **Default state** | OFF. Not imported by `app.py`. |
| **Acceptance rule (a) to (c)** (`STEP5_CRITERIA.md` section 7) | (a) safety: 64 of 64 items in `v24/ela/adversarial_inputs.json` rejected, with no code execution (the marker file never appeared) and each in under 5 seconds. (b) determinism: identical output within one process and in fresh processes with different hash seeds, and `build_reference.py --check` rebuilds `reference_features.json` byte for byte. (c) the module tests pass (94 test cases in `v24/tests/test_ela.py`), and so does the existing suite. |
| **(d) Held-out set, run once** (`v24/ela/results_step5.json`; set in `v24/ela/heldout_v1.json`, committed before the feature code) | 34 items, 0 excluded, 0 rejected by the parser. **Top-3: 33 of 34 = 97.1%, 95% Wilson interval 85.1% to 99.5%. Top-1: 29 of 34 = 85.3%, 69.9% to 93.6%.** Reported as information, not pass or fail. The one top-3 miss is the shifted and scaled Alpine at d=30 (top 3: rastrigin, Styblinski-Tang, Levy). The true family came second in four cases: sphere d=3 (behind griewank), rastrigin d=15 (behind Alpine), griewank d=7 (behind sphere), Alpine d=7 (behind rastrigin). |
| **Verdict** | Meets acceptance rules (a) to (c); (d) is reported as information only. App integration was out of scope, and the module is not in the app. |
| **Limits** | The held-out formulas use the same textbook definitions as the reference set, changed only by dimension, shift and output scaling. So the result shows consistency under those changes, not recognition of new families or of formulas users write. Coverage is limited to the 17 reference families. Cigar and ellipsoid are the same function at d=2, and Griewank on [−600, 600] has features close to sphere's (`README.md`). The ELA plan PDF in the repository (`ELA Integration Plan Inputs, Reference Library and Mapping.pdf`) is a Git LFS pointer whose object is not available locally, so it was not used (`STEP5_CRITERIA.md` section 2). If every random-walk value is equal while the design sample is not, `walk_acf1` and `walk_turns` are set to 0. This rule is documented in `README.md` and is outside the pre-registration. |
| **Main commits** | `d3f7fb1` criteria and adversarial list; `172e90e` held-out set; `95e5a6e` parser; `80b368a` features and reference set; `cfce468` runner and tests; `354054a` held-out result |

## Step 5B: algorithm view, family to algorithms (`v24/hints/`)

| | |
|---|---|
| **What it does** | For a benchmark family with rows from at least 5 papers, lists at most 5 algorithms, each "reported in N papers" with N ≥ 5. The builder (`build_family_algorithms.py`) writes a new file, `algorithms_by_family.json`, and leaves `hints.json` byte-identical (`v24/hints/STEP5B_CRITERIA.md`). |
| **Default state** | OFF. `family_algorithms.py` is not imported by `app.py`. |
| **Coverage** (`v24/hints/algorithms_by_family_manifest.json`) | 33 families have rows from at least 5 papers, but only 3 show any algorithm. 5 entries are displayed: DTLZ (F00033) with NSGA-II (8 papers), NSGA-III (8) and MOEA/D (6); CEC 2017 suite (F00090) with DE (8); OneMax (F00445) with (1+1) EA (6). The smallest displayed N is 6. |
| **Cause of low coverage** (`algorithms_by_family.json`) | Algorithm names are fragmented. Across the 33 families, the median number of algorithms each reported in fewer than 5 papers is 25 per family. The 5-paper rule was not lowered. |
| **Winners** (`STEP5B_CRITERIA.md` section 2) | **Not extractable.** `Winning_Strategy` equals `Algorithm_Name` in all 11,342 rows. `Is_Optimal_Found` says only whether a row reached the optimum, not which algorithm won. No "reported as best" count is built, and the file records `winners_extractable: false`. |
| **Acceptance** | `build_family_algorithms.py --check`: every displayed count recomputed from its listed rows, 0 problems; a rebuild is byte-identical and `hints.json` is unchanged. The module tests pass (9 test cases in `v24/tests/test_family_algorithms.py`). |
| **Human spot-check** (`v24/hints/spot_check_pack_algorithms.md`) | 5 items, every displayed entry, because only 5 exist; the criteria asked for 30. **Pending human check.** |
| **Main commits** | `90d07c5` builder and built file; `13f45a2` lookup and tests; `4dfc8cd` spot-check pack; `10c343a` README section |

## Not verified

- Whether the extracted experiment settings in the dataset match the original papers' text.
- The Step 2 human review with more than one judge (no agreement statistic).
- The Step 4 spot-check by a second reviewer, or any of its statistics recomputed by the reviewer themselves.
- A third reviewer's decisions on the 16 draft glossary rows.
- Who wrote the 100 human questions, whether AI helped, and whether the contributors are outside the team.
- Any effect of the normaliser, the understanding module or the hints on real users' questions. No such evaluation has been run.
- Step 5A on formulas users actually write, or on families outside its 17-family reference set. The held-out set used the reference definitions.
- The content of the ELA plan PDF, because its LFS object is not available locally.
- The Step 5B spot-check pack (5 items), which no human has checked yet.
