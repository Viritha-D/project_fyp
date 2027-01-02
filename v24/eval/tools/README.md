# Evaluation tools (Step 1b)

These scripts carry out `v24/eval/EVAL_PLAN.md`. They were built and tested on FAKE data only
(`v24/tests/test_eval_tools.py`), and no real question, label or formula has been run through them. They use the
standard library only, and `run_configs.py` imports the ranking function and v24 modules only when it runs them.

All CSV files (raw Round 1 sheets, labelling sheets, Round 3 sheets, show-back sheets) stay **outside the repository**.
The tools refuse to write a CSV inside it. Every script has `--help`, fixed seeds and deterministic output.

## Order of use

| step | command | writes |
|---|---|---|
| 1 | `clean_round1.py --questions SN.csv AP.csv VD.csv AK.csv --formulas SN_F.csv ... --out-dir D` | `q_all.json`, `f_all.json`, `clean_report.json`, `clean_manifest.json` |
| 2 | `split_q.py --questions D/q_all.json --out D/split.json` | `split.json` (ids only) |
| 3 | `make_labelling_sheets.py questions --questions D/q_all.json --out-dir S` and `... formulas --formulas D/f_all.json --out-dir S` | one question sheet and one formula sheet per labeller |
| 4 | `make_labelling_sheets.py round3 --questions D/q_all.json --sheets S --families families_browse.csv --out-dir R` | one Round 3 sheet per author (only questions where the two labellers share no family) |
| 5 | `compute_gold.py --questions D/q_all.json --split D/split.json --sheets S --families families_browse.csv --round3 R --formulas D/f_all.json --formula-sheets S --out D/gold.json` | `gold.json` |
| 6 | `run_configs.py freeze --config C1 --out D/frozen_C1.json`, then `run_configs.py run ...` (development freely, sealed once) | prediction files, `v24/eval/sealed_runs.json` |
| 7 | `score_eval.py showback-sample ...`, then `score_eval.py score ... --out D/scores.json` | the show-back sheet, `scores.json` and the rule table |

Run step 6 with `HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1` through the audit wrapper
(`v24/normalise/review/run_offline_audited.py`).

## What each script does

- **`common.py`** holds everything the plan fixes, in one place: the authors, the labelling assignment, group targets,
  seeds, the paired bootstrap (the same method as `v24/run_step1_eval.py`) and the Wilson interval. It has nothing to
  run.
- **`clean_round1.py`** checks the Round 1 sheets and never drops or changes anything:
  - It checks the required columns, ids (SN/AP/VD/AK, 001 to 050 or F01 to F15), group, kind, `ai_used`, blank text,
    word count outside 5 to 40, exact and near duplicates within and across authors, and group counts against
    12/13/12/13.
  - For formulas it checks dimension, bounds and `intended`, and counts `intended` against 12 supported and 3
    unsupported.
  - It reports every issue for a person to decide on.
  - It writes a manifest of the SHA-256 of every input and output.
- **`split_q.py`** reads ids and groups only, never labels or text. It shuffles with seed 2027 within each
  (group, author) cell, puts round-half-up(0.4 × n) into development and the rest into sealed, and records hashes.
- **`make_labelling_sheets.py`**:
  - **Question sheets:** the two assigned authors' questions, mixed and shuffled with a fixed seed. There is no group
    column; `family_ids`, `confidence` and `note` are blank.
  - **Formula sheets:** the assigned author's formulas. There is no `intended` column, so the labeller doesn't see it.
  - **Round 3 sheets:** both labellers' families for each no-overlap question. The author writes the chosen labeller
    (code or name) or "cannot decide".
- **`compute_gold.py`** first validates every sheet:
  - family ids must be in the families list given on the command line;
  - 1 to 3 families per question, or up to 5 for group C;
  - "none" or "unsure" may not be mixed with families;
  - nothing may be blank, missing, repeated or unassigned.

  Any error, or any pending Round 3 case, means nothing is written. It then applies section 3:
  - union (primary) and intersection (strict);
  - a question is dropped if either labeller wrote none or unsure;
  - the Round 3 choice is the gold in both versions, and "cannot decide" drops the question.

  It reports drops by group, the share of questions sharing a family, the mean Jaccard, and a warning above 15% of
  sealed questions dropped.
- **`run_configs.py`** produces C0, C1 and C2 ranked lists and the formula run F. The ranker, normaliser, understander
  and formula function are plug-ins. The guards are in code:
  - **(a)** The development set runs freely.
  - **(b)** The sealed set and F need a frozen-config file. Its hash must match the current SHA-256 of the 20 v2.3
    frozen files, the module files and the settings. `sealed_runs.json` must not already list a completed run of that
    configuration; it is written after the run. A crash is logged and does not block a rerun with unchanged settings.
  - **(c)** An audit hook refuses any write inside the repository except the output path and `sealed_runs.json`. It
    also refuses to open the excluded evaluation files (test, development and Step 2 query files, and the locked
    questions).
  - **(d)** The LLM key is read only from `EVOLVE_LLM_KEY`, inside the client. It is never printed, logged or written,
    and the run refuses to write an output that contains it.
  - **(e)** A C2 failure (status not "understood", or any exception) records the fallback event and its reason, and the
    question is scored with the C0 result.
  - **Network:** C0, C1 and F refuse every connection. C2 may reach its LLM host only.
- **`score_eval.py`**:
  - Per question: hit@1, hit@5 and the reciprocal rank at the family level.
  - Paired bootstrap against C0 (10,000 resamples, seed 42, 95% percentile interval). It covers the targeted subset,
    the controls and all questions for hit@5, hit@1 and MRR, and each group for hit@5, in primary and strict versions.
  - Formula scoring; the 40-item show-back sample (seed 42).
  - A printed table with one PASS or FAIL line per rule (a) to (g), with the numbers used, stating that the decision is
    mechanical.

## Resolutions of points the plan leaves open (approved before implementation)

1. **Intended-unsupported formulas (rule e):** the Round 1 formula sheet has a required `intended` column (supported or
   unsupported), filled in by the writer.
2. **Drop or Round 3:** a question where either labeller wrote none or unsure is dropped, and does not go to Round 3.
3. **Error rate for (c):** fallbacks divided by all questions in the C2 sealed run.
4. **The 40-item sample for (d):** drawn from the sealed group A, B and C questions that have gold and where C2
   produced a show-back (no fallback). If fewer than 40 are eligible, all are used and the report says so.
5. **Denominator for (f):** every formula labelled with one of the 17 families, including any the parser rejected;
   those count as misses.
6. **MRR:** the rank within the 5 returned families; 0 when no gold family is in the top 5.
7. **Split rounding:** round-half-up(0.4 × n) per (group, author) cell goes to development.
8. **Invalid labelling sheets:** the problems are listed and no gold is written until they are corrected. The tool never
   fixes a label itself.
9. **Bootstrap:** the standard-library method of `v24/run_step1_eval.py` with `random.Random(42)`. Threshold comparisons
   allow a 1e-9 tolerance, so exactly +0.030 meets "at least +0.03".

## Implementation details (not plan rules)

- **Show-back judges:** each judge's sheet is named `judge_<CODE>_showback.csv`. An answer from a judge on a question
  they wrote is refused, because the plan says judges did not write those questions. With one judge, the rule table
  says so and keeps the 10% limit.
- **Rule (g):** it is checked on the formula module's output text. No output may say the function "is" one of the 17
  families. It is reported in the table but is not an adoption condition; adoption is (e) and (f).
- **Shared C0 result:** the C0 result used in comparisons comes from the C0 sealed run. The C0 list recorded inside
  C1 and C2 runs is compared with it, and any mismatch is reported.
