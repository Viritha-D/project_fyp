# Confidence calibration experiment: report

| | |
|---|---|
| branch | `exp/calibration`, created from `539bd3f` (the claude/magical-pascal-uxsxvk head) |
| date | 2026-12-01 |
| criteria | `calibration/CRITERIA.md`, committed first, before any result (`773ec43`) |
| full generated tables | `calibration/results_tables.md`; numbers in `calibration/results.json` |
| status | experiment only: no change to the app, the fallback or any frozen file |

## Bottom line

- **The pre-registered decision rule was not met.** No candidate was adopted for the primary analysis (seed 42,
  product blend 0.5, top-1 correct) or for any other system or target.
- **The trigger did not improve.**
  - The small logistic model (D) did not separate wrong from correct top-1 answers better than the current signal.
    Its AUC gain was +0.015, with an interval from −0.042 to +0.072.
  - On the replication seed (43), D was worse: −0.066 [−0.111, −0.023].
  - **Recommendation: keep the current trigger.**
- **Calibration does not change hit@1 or hit@5.** It only re-scores the confidence of the same ranking, so every
  existing hit rate stays as it was. Those are existing results, not recomputed here:
  - the stacked ranker's 43.3% hit@5 on the independent test (n = 60) is the clean evidence;
  - the blend's 50.0% is a selection number;
  - Unusual queries reached 22.2% top-5 on the test.
- **Calibration does not transfer to human-written questions.** On the 55 development queries the blend's top 1 was
  right for 38.2%, while every calibrated confidence averaged 0.11 to 0.23. ECE stayed at 0.22 or more for every
  candidate.

## What was done

1. **Discovery** (`DISCOVERY.md`). The existing trigger differs from the task's description in three ways:
   - its p1 is the stacked probability of the **blend's** rank-1 family;
   - its threshold 0.0134 was chosen on the 55 development queries to predict a **top-5 miss**;
   - it has an OR feature-conflict branch.

   After asking, the scope was set as follows:
   - **systems:** the blend is primary, using the app's p1; the stacked ranker is the secondary, clean analysis;
   - **E:** the p1 < 0.0134 rule;
   - **E+:** the full trigger, on the development queries only;
   - **the stacker is refitted nested.**
2. **Data**, all out-of-fold. No independent-test query was read.

   | set | n | source |
   |---|---|---|
   | paper-derived, seed 42 (primary) | 558 | existing OOF files of the automatic evaluation |
   | paper-derived, seed 43 (replication) | 548 | the same |
   | development queries (shift check) | 55 | regenerated with frozen `rank_batch` / `rank_batch_v23`; the top 5s equal the saved results (0 mismatches) |

   **Nested refit:** inner stacker probabilities for the calibrators' training folds come from the frozen `v21.Stacker`
   class fitted without the outer fold. Refitting on folds ≠ f reproduces the stored OOF probabilities to within
   3×10⁻¹⁴.
3. **Candidates:**
   - **A:** raw p1;
   - **B:** Platt scaling;
   - **C:** isotonic regression;
   - **D:** L2 logistic regression (C = 1.0, fixed) on 7 signals for the blend and 6 for the stacked ranker;
   - **E:** p1 < 0.0134;
   - **E+:** E OR feature conflict, development queries only.

   Thresholds for A–D were chosen on the training folds only.
4. **Bootstrap:** paired over queries, 10,000 resamples, seed 42.

## Primary result: seed 42, blend 0.5, target = top 1 correct (held-out, nested 5-fold CV)

n = 558; observed top-1 rate 0.116.

| candidate | Brier | log loss | ECE (10 bins) | ECE (5 bins) | AUC | Youden J | sensitivity | specificity | flagged |
|---|---|---|---|---|---|---|---|---|---|
| A raw p1 | 0.097 | 0.334 | 0.032 | 0.021 | 0.719 | 0.276 | 0.507 | 0.769 | 265 |
| B Platt | 0.098 | 0.335 | 0.019 | 0.005 | 0.707 | 0.276 | 0.507 | 0.769 | 265 |
| C isotonic | 0.100 | 0.362 | 0.032 | 0.012 | 0.661 | 0.276 | 0.507 | 0.769 | 265 |
| D logistic | 0.098 | 0.329 | 0.019 | 0.017 | 0.734 | 0.353 | 0.615 | 0.738 | 320 |
| E p1 < 0.0134 | – | – | – | – | 0.719 (= A) | −0.003 | 0.012 | 0.985 | 7 |

**Thresholds chosen on the training folds** (folds 0–4):

| candidate | thresholds |
|---|---|
| A | 0.065, 0.050, 0.047, 0.076, 0.062 |
| B | 0.079, 0.077, 0.080, 0.102, 0.081 |
| C | 0.108, 0.117, 0.120, 0.097, 0.094 |
| D | 0.091, 0.103, 0.096, 0.124, 0.097 |

**Paired-bootstrap differences** (95% interval):

| comparison | difference |
|---|---|
| AUC D − E | +0.015 [−0.042, +0.072] |
| AUC B − E | −0.012 [−0.022, −0.003] |
| AUC C − E | −0.058 [−0.080, −0.035] |
| J D − E | +0.356 [+0.240, +0.468] |
| J A − E (no calibration, only a re-chosen threshold on p1) | +0.280 [+0.166, +0.387] |
| Brier B − A / C − A / D − A | +0.000 [−0.001, +0.002] / +0.003 [+0.000, +0.005] / +0.000 [−0.005, +0.006] |
| ECE10 B − A / C − A / D − A | −0.013 [−0.022, +0.018] / −0.000 [−0.025, +0.028] / −0.013 [−0.025, +0.020] |

**The decision rule.**

- **(1) Calibration fails for every candidate.** No candidate has a lower Brier score than raw p1. B and D lower the
  ECE, but not the Brier score.
- **(2) The trigger fails.**
  - D's AUC gain over E has an interval that includes zero.
  - D's J beats E's, but so does A's, with no calibration at all. The J gain therefore comes from the threshold, not
    from calibration or new signals.
  - E's fixed 0.0134 lies in the far tail of p1 on paper-derived queries: it flags 7 of 558. That threshold was chosen
    on human-written queries, for top-5 misses.
- **A re-tuned threshold is not supported either.** On the development queries (below), the paper-derived threshold
  for A has a lower J than E: −0.237 [−0.500, +0.033].

**Reliability, 10 equal-width bins** (n / mean predicted / observed; * = fewer than 20 queries):

| bin | A raw p1 | D logistic |
|---|---|---|
| 0.0–0.1 | 357 / 0.046 / 0.067 | 319 / 0.055 / 0.053 |
| 0.1–0.2 | 138 / 0.144 / 0.159 | 147 / 0.138 / 0.163 |
| 0.2–0.3 | 45 / 0.238 / 0.333 | 53 / 0.245 / 0.245 |
| 0.3–0.4 | 13* / 0.351 / 0.154 | 24 / 0.336 / 0.292 |
| 0.4–0.5 | 4* / 0.442 / 0.250 | 3* / 0.437 / 0.000 |
| 0.5–0.6 | 1* / 0.512 / 1.000 | 5* / 0.548 / 0.200 |
| 0.6–1.0 | – | 7* in total (4 / 2 / 1 across three bins) |

The full tables, including 5 bins and B and C, are in `results_tables.md`. Above 0.3, almost every bin has fewer than
20 queries. Isotonic regression (C) is fitted on so few high-p1 points that its AUC drops, because it creates ties
and fits each fold differently.

## Replication and secondary analyses

**Held-out paper-derived results, all systems and targets.** E's AUC equals A's.

| set / system / target | n | rate | Brier A / B / C / D | ECE10 A / B / C / D | AUC A=E / D (D − E [95%]) | J E / A / D | adopted |
|---|---|---|---|---|---|---|---|
| seed 42 blend hit@1 | 558 | .116 | .097 / .098 / .100 / .098 | .032 / .019 / .032 / .019 | .719 / .734 (+.015 [−.042, +.072]) | −.003 / .276 / .353 | none |
| seed 43 blend hit@1 | 548 | .111 | .090 / .090 / .091 / .094 | .017 / .012 / .023 / .021 | .770 / .705 (−.066 [−.111, −.023]) | .014 / .417 / .268 | none |
| seed 42 blend hit@5 | 558 | .190 | .152 / .144 / .146 / .142 | .093 / .012 / .032 / .030 | .685 / .699 (+.014 [−.033, +.060]) | .004 / .237 / .349 | none |
| seed 43 blend hit@5 | 548 | .212 | .166 / .150 / .151 / .153 | .116 / .039 / .034 / .026 | .736 / .696 (−.039 [−.073, −.006]) | .016 / .354 / .294 | none |
| seed 42 stacked hit@1 | 558 | .172 | .140 / .139 / .141 / .140 | .060 / .021 / .028 / .024 | .643 / .615 (−.028 [−.077, +.023]) | .000 / .111 / .136 | none |
| seed 43 stacked hit@1 | 548 | .166 | .133 / .132 / .134 / .132 | .042 / .033 / .044 / .030 | .677 / .672 (−.005 [−.056, +.045]) | .000 / .204 / .312 | none |
| seed 42 stacked hit@5 | 558 | .376 | .287 / .219 / .217 / .223 | .255 / .056 / .033 / .051 | .660 / .642 (−.017 [−.046, +.011]) | .000 / .231 / .174 | none |
| seed 43 stacked hit@5 | 548 | .352 | .264 / .206 / .203 / .206 | .228 / .064 / .032 / .063 | .702 / .708 (+.007 [−.022, +.034]) | .000 / .293 / .283 | none |

**What did improve: calibration alone.** Calibration condition (1) holds for:

- B and D on stacked hit@1, both seeds;
- B, C and D on hit@5, both systems and both seeds.

For hit@5 this is expected. Raw p1 is the probability that one family is gold, not that one of five is, so it
understates P(hit@5) badly: ECE 0.255 for the stacked ranker. Any recalibration fixes that (Brier B − A −0.069
[−0.090, −0.048], stacked hit@5, seed 42). **None of these passes the trigger condition (2).**

## Distribution shift: fit on paper-derived seed 42, evaluate on the 55 development queries

The current trigger's threshold was chosen on these queries, so **E and E+ are in-sample here**. Everything on this
set is descriptive and decides nothing.

| candidate (blend, hit@1; n = 55, observed .382) | Brier | log loss | ECE (10) | ECE (5) | AUC | Youden J | flagged |
|---|---|---|---|---|---|---|---|
| A raw p1 | 0.312 | 1.105 | 0.297 | 0.297 | 0.493 | −0.137 | 32 |
| B Platt | 0.303 | 0.999 | 0.272 | 0.260 | 0.493 | −0.137 | 32 |
| C isotonic | 0.296 | 1.012 | 0.262 | 0.262 | 0.494 | −0.137 | 32 |
| D logistic | 0.287 | 0.881 | 0.221 | 0.220 | 0.503 | 0.053 | 28 |
| E (in-sample) | – | – | – | – | 0.493 | 0.099 | 6 |
| E+ (in-sample) | – | – | – | – | – | 0.129 | 7 |

- **Calibration does not transfer.**
  - Development queries are right far more often (top 1: .382) than the paper-derived ones (.116). The calibrated
    confidences stay low: mean A .109, B .125, C .144, D .225.
  - B, C and D reduce the Brier score a little (for example C − A −0.015 [−0.030, −0.002]), but ECE stays at 0.22 or
    more.
- **p1 has no separation for the blend's top 1 on these questions:** AUC 0.493.
- **The current trigger reproduces.** I recomputed E for the target it was chosen for (blend top-5 miss) on the same
  55 queries: Youden J = **0.197**, with 6 flagged. That equals `selflearn/threshold.json`, which confirms the
  recomputation. For top-1 errors, E's J is 0.099, and E+'s J is 0.129 (top 1) and 0.242 (top 5).
- **A surprise that does not hold up.** On the stacked ranker's top 1 on development queries (n = 55), D separated
  better than p1: AUC 0.814 vs 0.661, +0.153 [+0.037, +0.291]; J +0.500 [+0.239, +0.703].
  - It is not seen on the paper-derived set: AUC D − E −0.028 (seed 42) and −0.005 (seed 43).
  - The set is small, and it is the selection set.
  - So it is treated as unreplicated.

**Reliability on the development queries** (blend hit@1, A raw p1): 40 queries fall in the 0.0–0.1 bin (mean 0.049),
and 40% of them were right. The other bins have fewer than 20 queries. The full table is in `results_tables.md`.

## Groups (descriptive)

**Paper-derived, seed 42, held-out, top-1 correct.**

| system | group | n | observed | mean A | mean B | mean C | mean D |
|---|---|---|---|---|---|---|---|
| blend | Applied | 158 | .114 | .056 | .077 | .068 | .121 |
| blend | Pure Math | 400 | .117 | .112 | .134 | .137 | .122 |
| stacked | Applied | 158 | .089 | .068 | .111 | .090 | .144 |
| stacked | Pure Math | 400 | .205 | .143 | .189 | .196 | .179 |

**Development queries, blend top-1 correct** (writer's groups; every group has fewer than 20 queries).

| group | n | observed | mean A | mean B | mean C | mean D |
|---|---|---|---|---|---|---|
| combinatorial | 10 | .700 | .063 | .083 | .092 | .283 |
| continuous single-objective | 15 | .267 | .191 | .201 | .258 | .268 |
| control / RL | 5 | .400 | .042 | .059 | .070 | .132 |
| machine learning | 10 | .400 | .067 | .086 | .084 | .158 |
| multi-objective | 10 | .300 | .131 | .149 | .162 | .256 |
| vague | 5 | .200 | .063 | .080 | .062 | .142 |

The independent test's groups (Applied, Theory, Unusual) are not available here. The existing 22.2% top-5 for Unusual
queries is quoted, not recomputed.

## Features of D and why

All features come from ranker outputs available when the app answers.

- **p1:** the signal being calibrated.
- **margin (p1 − p2):** separation from the runner-up.
- **entropy of the top-5 stacked probabilities:** how spread out the candidates are.
- **agreement count:** how many of popularity, BM25, dense, full v2 and paper-kNN share the system's top 1. This is one
  feature instead of 5 flags, to stay small.
- **candidate-set size.**
- **log query length.**
- **stacked top-1 probability:** blend only. It captures disagreement between the blend and the stacked ranker.

**Excluded:**

- the group, Category and band: not known at inference, or a function of p1;
- anything known only after the answer.

That makes 7 features for the blend and 6 for the stacked ranker, fixed before any result.

**D's final coefficients** (blend hit@1, fitted on all seed-42 data, standardised):

| feature | coefficient |
|---|---|
| p1 | +1.02 |
| margin | +0.31 |
| entropy5 | −0.17 |
| agree | +0.23 |
| n_cands | −0.45 |
| log_len | −0.16 |
| stacked_p1 | −1.01 |
| intercept | −2.35 |

Query length differs between the sets: paper-derived queries are masked paper fields (median log length 3.56), while
development queries are short questions (3.14). This is one reason D need not transfer.

## A correction to a pre-registered statement

`CRITERIA.md` says that B and C, as monotone transforms of p1, cannot change the AUC. **That is true for one fitted
transform.** Here, though, each held-out fold uses its own transform, and the held-out predictions of the five folds
are pooled. The pooled ranking can then change: B's AUC drops by −0.012 [−0.022, −0.003], and C's by −0.058, partly
through the ties isotonic regression creates. The test `test_single_monotone_transform_keeps_auc` checks the
single-transform case. Within each fold, A, B and C flag the same queries, so their J is identical. The conclusion is
unchanged: only D could change separation, and it did not reliably do so.

## Limitations of this experiment

- **Inner folds use the recorded blend rank 1.** On the paper-derived set, the blend's rank-1 family comes from the
  recorded v2.2 rankings, which were built with the stored OOF stacked order. The per-query full v2 lists needed to
  recompute the blend under the inner refits are not saved, so on inner training folds p1 is the inner stacker's
  probability of the recorded rank-1 family.
- **Nesting covers the stacker only.** The fold indexes used to compute candidate features (BM25, dense, kNN) are those
  of the existing evaluation, so the training folds' features were computed with indexes that contain the held-out
  fold's papers. The stacker's labels are nested; index construction is not.
- **The shift check uses the selection set.** The 55 development queries were used to choose λ and the trigger
  threshold.
- **E+ is evaluated on the development queries only.** The family profiles behind the feature-conflict branch include
  each paper's own records, so it would leak on the paper-derived set.
- **Small numbers.** n = 558 / 548 / 55. Above confidence 0.3, most reliability bins have fewer than 20 queries.

## Module (default-off)

| file | role |
|---|---|
| `signals.py` | confidence signals |
| `paper_data.py` | the OOF dataset and nested refit |
| `build_dev.py` | regenerates `dev_features.json` |
| `calibrate.py` | calibrators, metrics and `calibrated_confidence(signals, method, system, target)` |
| `evaluate.py` | writes `results.json` and `results_tables.md` |
| `fit.py` | writes `calibrator.json` (fitted on all seed-42 data, marked EXPERIMENTAL) |
| `shadow.py` | side-by-side decisions on the development queries |
| `tests/` | 9 unit tests |

**What stays untouched:**

- **Nothing reads these files:** neither the app, nor `selflearn/`, nor the frozen code imports anything from
  `calibration/`.
- **No edits:** `requirements.txt`, `app.py`, the fallback and every file the app reads are unchanged.
- **No extra packages:** scikit-learn, numpy and scipy are already pinned in `app/requirements-live.txt`, so there is
  no `calibration/requirements.txt`.

**Shadow mode** (`python calibration/shadow.py`):

- on the development queries the existing trigger flags 7 and the calibrated D rule flags 28;
- they make the same decision on 34 of 55;
- the D threshold was chosen on the paper-derived set, which is the threshold that did not transfer.

**Reproduce** (frozen environment, seed 42, deterministic: a rerun left every output byte-identical):

```
python calibration/build_dev.py      # needs the cached models
python calibration/evaluate.py
python calibration/fit.py
python calibration/shadow.py
python -m pytest calibration/tests -q
```

**Versions:** Python 3.13.18, numpy 2.5.4, scipy 1.18.1, scikit-learn 1.9.1, pandas 3.1.1. These are the versions in
`FROZEN_ENV.txt` and `app/requirements-live.txt`.

## Verification

- **Frozen hashes:** `preflight.txt`, `midflight.txt` and `postflight.txt` each show 20/20 OK and 19/19 OK.
- **Changed files:** `git diff --stat 539bd3f` shows only new files under `calibration/`.
- **Existing tests:** `pytest tests` gives 87 passed and 1 skipped, the same as on the base branch.
- **App:** it launches in gallery mode, with all 6 gallery examples loaded and no exceptions.
- **LFS:** `git check-attr filter` is `unspecified` (not lfs) for every new file.
