# Glossary review: plan for applying the decisions (pre-registered)

Date: 2026-12-29. I wrote and committed this plan before changing any glossary file.

## Inputs

- **Reviewer 1 (SNK):** `glossary_review_SNK.json`, with A 136, R 39, U 14.
- **Reviewer 2 (AK):** `glossary_review_AK.md`, with A 140, R 44, U 5.
- **No third reviewer took part.** The two reviews above are the only ones.

## Agreement between the two reviewers

Agreement is over all 189 rows (145 numbered rows, 38 UK→US pairs and 6 ambiguous abbreviations):

- **Raw agreement:** 177 of 189 rows (0.9365).
- **Cohen's kappa over A/R/U:** 0.8477. The agreement expected by chance is 0.5830.
- **Pairs of decisions (SNK, AK):**

  | SNK | AK | Rows |
  |---|---|---|
  | A | A | 134 |
  | R | R | 39 |
  | U | U | 4 |
  | U | A | 6 |
  | U | R | 4 |
  | A | R | 1 |
  | A | U | 1 |

## Rule

- **Both reviewers A:** status `verified`.
- **Both reviewers R:** status `rejected`.
- **Any other pair:** the status stays `draft`. This covers the 16 rows below (both U, or the reviewers differ).

| Row | From | Appended text | SNK | AK |
|---|---|---|---|---|
| 28 | MKP | multidimensional knapsack problem | A | R |
| 39 | TTP | travelling thief problem | A | U |
| 65 | trade-off | multi-objective | U | A |
| 66 | tradeoff | multi-objective | U | A |
| 67 | trade off | multi-objective | U | A |
| 70 | answer changes each run | noisy | U | U |
| 71 | results change each run | noisy | U | U |
| 72 | different every run | noisy | U | U |
| 73 | changes every time | noisy | U | U |
| 79 | slow to evaluate | expensive optimization surrogate | U | R |
| 80 | takes hours to evaluate | expensive optimization surrogate | U | R |
| 81 | costly to evaluate | expensive optimization surrogate | U | R |
| 99 | network architecture | neural architecture search | U | R |
| 104 | misleading | deceptive | U | A |
| 107 | no gradient | black-box derivative-free | U | A |
| 108 | no gradients | black-box derivative-free | U | A |

**What "draft" means:**

- **Verified-only mode (`verified_only=True`):** this is the mode of the re-run. Draft rows are never appended.
- **Default mode (`verified_only=False`):** every row that is not rejected is still used, as before. The module code is not changed.

**Expected counts over 189 rows:**

| Status | Total | `glossary.json` (145) | `variants.json` (38) | `ambiguous.json` (6) |
|---|---|---|---|---|
| `verified` | 134 | 90 | 38 | 6 |
| `rejected` | 39 | 39 | 0 | 0 |
| `draft` | 16 | 16 | 0 | 0 |

The 39 rejected rows include the 35 inert protect rows (111 to 145).

## What changes

- **Changed:** only the `status` value of each row, in `glossary.json`, `variants.json` and `ambiguous.json`.
- **Not changed:** any other field, any row's text, the row order, the module code, and earlier notes and results. No row is added or removed.

The new SHA-256 of each file was computed before the edit:

| File | Old SHA-256 | Expected new SHA-256 |
|---|---|---|
| `glossary.json` | `7d77273cea71d265a0a64f16a0e9c194577dab250e142b98c4b8fd45b8085f9a` | `50a20fd5f4f985c71cbb6780080aade80ccc75c15530f5b838746872e20ef6b2` |
| `variants.json` | `a664ac2454c963bfffccbc11a989d5307e8bba852133467993861b2403a0aa79` | `8f34affb45b741ecdac5e4011daabba16e14df60865f17b3d015f5266a6829a2` |
| `ambiguous.json` | `1868765048a9fd118b5bccbdcd54f1e83cda019cb9c2464445578ec1d843c063` | `fb769c254b9b3fe2a78e8c627d6adc195b1ced710dc3a1c8053f488690691dda` |

## Re-run: a check, not tuning

I will run these two commands:

- `python v24/run_step1c_eval.py --verified-only` (the paper-derived queries)
- `python v24/run_step1_eval.py --verified-only` (the development queries)

The re-run is a check, not tuning:

- **No re-decisions:** no glossary row will be edited, added or re-decided based on the result.
- **The 60 test queries:** the re-run must not read them (`queries_t1` to `queries_t4`, their resolved or scored copies, and the spreadsheets and documents they came from). A Python audit hook records every file each run opens. If a run opens any of those files, it stops and I report instead.
- **The hash check in `run_step1c_eval.py`:** the script asserts that the rule files match `RULE_SHA256_1c.txt`, which records the old hashes of the three JSON files. The status change is planned, so the assertion is expected to fail. Neither the script nor `RULE_SHA256_1c.txt` is edited. Instead, a wrapper outside the repository makes two checks, then calls the script's own `main()`:
  - `core.py` and `__init__.py` still match `RULE_SHA256_1c.txt`;
  - the three JSON files match the expected new hashes above.
- **Where the results go:** the scripts write to fixed names under `v24/`: `results_step1c_paper_verified.json` and `results_step1_phase2.json`. Neither file exists yet, so nothing earlier is overwritten. I will move both, unchanged, into `v24/normalise/review/`. Earlier results stay as they are.

## The module stays off

- **Default:** the module stays default OFF.
- **The app:** `app.py` does not import it, and that does not change.
