# Pre-registered criteria: confidence calibration experiment

This was written and committed on 2026-12-01, **before any calibration result was computed**. The branch is
`exp/calibration`; the system and the app stay unchanged. The read-only findings this relies on are in
`calibration/DISCOVERY.md`. The decisions taken with the project owner after discovery are listed under "Scope".

## Scope

**Two systems, blend primary.**

| analysis | system | p1 | targets |
|---|---|---|---|
| primary | product v2.3, blend 0.5 | stacked probability of the **blend's rank-1 family**, 0.0 if that family is not a stacked candidate. This is exactly the signal `selflearn/trigger.py` reads. | blend hit@1, and blend hit@5 (secondary) |
| secondary (clean analysis) | stacked ranker v2.1/v2.2 | stacked top-1 probability | stacked hit@1 and hit@5 |

**The 60 independent-test queries are not used:** `queries_t1`, `queries_t3_resolved` and `queries_t4` are neither
read nor scored, for fitting or for evaluation. Existing test results are quoted only as existing results:

- the blend's 50.0% hit@5 on the test is a **selection number**;
- the stacked ranker's 43.3% hit@5 is the clean evidence.

**Calibration does not change any ranking, so it does not change hit@1 or hit@5.**

## Targets

- **Primary:** the top-1 family is correct (hit@1).
- **Secondary:** a gold family is in the top 5 (hit@5).

Both are reported for each system. "Trigger question" means flagging an answer whose top-1 is wrong (hit@1 = 0). For
hit@5, it means flagging a top-5 miss; that is reported as secondary.

## Data

**Paper-derived set (automatic evaluation, out-of-fold).**

- **Primary:** seed 42 (n = 558). **Replication:** seed 43 (n = 548).
- **Outer folds:** the existing five folds of each seed (`folds.csv`, `folds_seed43.csv`).

**Nested refit.** For outer fold f, the calibrators are trained on folds g ≠ f, using inner out-of-fold stacker
probabilities. For each g ≠ f, the frozen `v21.Stacker` class is fitted on the candidate rows of folds outside {f, g}
and predicts fold g. Fold f is scored with the existing OOF probability, which comes from a stacker fitted on folds ≠
f. Before use, I check that refitting on folds ≠ f reproduces the stored `prob`.

**Blend inputs on this set.**

- The blend's rank-1 family and its hit@1 / hit@5 are taken as recorded in `retrieval_v2/v22/results_v22_seed*.csv`.
- The per-query full v2 lists needed to recompute the blend are not saved. So, on inner training folds, p1 is the inner
  stacker's probability of the recorded rank-1 family.

**Distribution-shift set:** the 55 development queries (`queries_v2`, human-written).

- **Regenerated with frozen code**, unedited: `recommend_v21.rank_batch` gives the stacked candidates and
  `recommend_v23.rank_batch_v23` gives the blend ranking.
- **Consistency check:** the regenerated top 5s must equal `results_queries_v2.csv` (stacked) and
  `results_v22_queries_v2.csv` (blend 0.5).
- **Fit:** the calibrators are fitted on all seed-42 paper-derived OOF predictions.
- **E's threshold was chosen on these queries.** So the current trigger, E and E+, is evaluated in-sample there, and
  that is stated wherever it appears.

## Candidates

| | candidate | definition |
|---|---|---|
| A | raw p1 | p1 used as the probability of a correct top 1 |
| B | Platt scaling | logistic regression on logit(clip(p1, 1e-6, 1 − 1e-6)) |
| C | isotonic regression | isotonic regression on p1, clipped to [0, 1], out-of-range values clipped |
| D | small logistic regression | L2 (C = 1.0, fixed, not tuned), standardised features (see below) |
| E | current trigger | flags when p1 < 0.0134. As a score, E is p1 itself, so **E's AUC is p1's AUC**; E's Youden J is that of the fixed rule p1 < 0.0134. No fitting. |
| E+ | full current trigger | (p1 < 0.0134) OR feature conflict with all top 5. Development queries only (blend), labelled in-sample. |

**Features of D, fixed now** (no data-driven selection):

1. p1;
2. margin = p1 − p2, where p2 is the probability of the system's rank-2 family (0.0 if it has none), as in
   `selflearn/trigger.confidence`;
3. entropy of the 5 highest stacked candidate probabilities, normalised to sum to 1;
4. agreement count: how many of the 5 single signals (popularity, BM25, dense mpnet, full v2, paper-kNN) have the
   same top 1 as the system (0 to 5);
5. candidate-set size;
6. log(1 + query length in whitespace tokens);
7. **blend only:** the stacked top-1 probability. For the stacked system it would equal p1, so it is omitted there.

That is 7 features for the blend and 6 for the stacked ranker, at most 8 in both cases. No group or band feature is
used: the Category and the writer's group are not known when the app answers, and the band is a function of p1.

## Metrics (all on held-out predictions, pooled over the 5 outer folds; n given for every number)

**Calibration.**

- Brier score and log loss (with p clipped to [1e-6, 1 − 1e-6]).
- ECE with 10 equal-width bins (primary) and with 5 bins. ECE is the n-weighted mean of |mean predicted − observed|.
- Reliability tables: per bin, n, mean predicted and observed hit rate. Bins with fewer than 20 queries are marked.

**Trigger.**

- AUC of confidence for separating correct from wrong top 1s.
- Youden J with its threshold:
  - for A, B, C and D, the threshold is chosen on the training folds only (the one maximising J there) and applied
    to the held-out fold;
  - E uses its fixed rule.
  - Held-out J = sensitivity + specificity − 1 of the pooled held-out decisions, where a positive is a wrong top 1
    flagged.

**Intervals.** 95% paired bootstrap over queries, with 10,000 resamples and seed 42, for D − E (and B − E, C − E) in
AUC and in J, and for candidate − A in Brier and in ECE (10 bins).

## Decision rule (judged on held-out data only, seed 42 primary, blend primary)

A candidate is **adopted** only if both conditions hold:

1. **Calibration:** its Brier score **and** its ECE (10 bins) are lower than raw p1 (A).
2. **Trigger:** for flagging a wrong top 1, its AUC **and** its Youden J are higher than candidate E, and the 95%
   paired-bootstrap interval of each difference excludes zero.

How the outcome is reported:

- **If (2) fails for every candidate,** the report says plainly that the trigger did not improve, and recommends
  keeping the current trigger.
- **If only (1) holds,** the candidate is reported as calibrating better, but not as a trigger improvement.
- **Seed 43** is a replication. A result that does not hold on seed 43 in the same direction is reported as not
  replicated.
- **The 55 development queries** are a transfer check only and decide nothing. If calibration does not transfer there,
  the report says so.

## A fact stated before running

**B and C cannot improve the trigger.**

- They are monotone transforms of the single score p1, so they cannot change the AUC. Isotonic regression can create
  ties, which can only lower the AUC or leave it equal.
- They cannot change the best achievable Youden J either.
- So B and C can only improve calibration, not the trigger. Their held-out J can differ from A's only through where
  the training folds put the threshold.
- **Only D can change trigger separation.**

## Groups (descriptive)

Per group, the observed hit rate and the mean calibrated confidence, with n:

- paper-derived set: Category (Pure Math / Applied);
- development queries: the writer's groups.

The independent test's groups (Applied, Theory, Unusual) are not available here. Their existing result, 22.2% top-5
for Unusual queries, is quoted only as an existing result and is not recomputed.

## Determinism

Seed 42 everywhere. scikit-learn 1.9.1 and numpy 2.5.4, as in `app/requirements-live.txt`, run in the frozen
environment. The versions used are printed in the report.
