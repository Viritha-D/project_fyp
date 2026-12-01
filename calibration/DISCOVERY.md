# Discovery: calibration experiment (read-only findings)

This was written on branch `exp/calibration`, created from `539bd3f` (claude/magical-pascal-uxsxvk), on 2026-12-01.
Nothing in this file is a calibration result. The only numbers below are reproduced from files already in the
repository.

## a) How the stacked ranker scores families, and where p1 and the trigger are computed

**Candidates** (`retrieval_v2/v21.py`, `candidate_features`). For each query, the candidates are the union of two
lists:

- the full v2 shortlist (BM25 and dense search, reciprocal-rank fusion, cross-encoder);
- the paper-kNN vote list (K = 100 nearest papers, 20 candidates).

Each candidate gets 8 features (`v21.FEATURES`):

- `ce_best`, `bm25_best_rel`, `dense_best`, `knn_vote`, `log_n_papers`;
- 3 family-kind flags: `kind_suite_or_series`, `kind_stem_group` and `kind_template_grid`.

On the automatic evaluation, a query has between 20 and 30 candidates (median 26).

**Score.** The score is a logistic regression with standardised features (`v21.Stacker`: a scikit-learn
`StandardScaler` followed by `LogisticRegression(C = 1.0)`). It is exported to `retrieval_v2/v21_model.json` and
applied by `v21.proba_from_export`.

- Each candidate's score is an **independent** probability that the family is one the paper used. It is not a softmax
  over the candidates, so the scores of one query do not sum to 1.
- `recommend_v21.rank_batch` sorts the candidates by probability, breaking ties by family id, and pads the list with
  hygiene popularity.
- `top1_prob` is the highest candidate probability. The tier comes from the frozen cut-offs `tier_cuts = [0.0723,
  0.1372]`.

**Product v2.3** (`retrieval_v2/recommend_v23.py`). It is the weighted reciprocal-rank blend, at λ = 0.5, of the full
v2 family ranking and the stacked ranking. Each listed family carries `probability`:

- the stacked probability, if the family is a stacked candidate;
- `None` otherwise, for example a family that only full v2 or the popularity padding put there.

**The existing trigger** (`selflearn/trigger.py`, with the threshold in `selflearn/threshold.json`):

- `p1 = probability of the blend 0.5 rank-1 family`, read as 0.0 when that family has no stacked probability. **It is
  not the stacked ranker's top-1 probability.** The two coincide only when the blend's rank 1 equals the stacked rank 1.
- `triggered = (p1 < 0.0134) OR feature_conflict`. `feature_conflict` fires when the features extracted from the query
  conflict with every one of the v2.3 top five families (`selflearn.matcher.conflicts_with_all`).
- **How the threshold was chosen** (`selflearn/tools/choose_threshold.py`):
  - on the 55 development queries (`queries_v2`) only, and those queries were also used to select λ;
  - by maximising Youden's J for predicting a **top-5 miss of the blend**, not a top-1 error;
  - result: J = 0.197.

**This differs from the task's description in three ways:**

1. what p1 is (the blend's rank-1 family, not the stacked top 1);
2. the trigger's target (a top-5 miss, not a top-1 error);
3. an extra OR branch (the feature conflict).

## b) Out-of-fold predictions that already exist

**Automatic evaluation**, seeds 42 and 43 (`retrieval_v2/evaluation/evaluate_v21.py`). Five folds by paper; the seed-42
folds are `folds.csv` and the seed-43 folds are `folds_seed43.csv`.

| seed | scored papers (queries with seen gold) | candidate rows |
|---|---|---|
| 42 | 558 | 14,611 |
| 43 | 548 | 14,123 |

- **Per-candidate probabilities:** `candidates_v21_seed{42,43}.csv` holds every candidate's 8 features, its label and
  `prob`.
- **Per-system top 5:** `results_v21_seed{42,43}.csv` holds the top 5 of popularity, bm25_only, dense_only, full_v2,
  paper_knn, stacked (with `top1_prob` and tier) and two_slate.
- **Blend rankings:** `retrieval_v2/v22/results_v22_seed{42,43}.csv` holds the blend at λ = 0, 0.25, 0.5, 0.75 and 1.
- **Checked:** for every paper, the stacked `top1_prob` equals the highest candidate `prob`, and the blend rows cover
  the same papers.
- **Reproduced:** stacked hit@1 / hit@5 .172 / .376 (seed 42) and .166 / .352 (seed 43). Blend 0.5 hit@1 / hit@5 .116 /
  .190 (seed 42) and .111 / .212 (seed 43).

**Is this truly out-of-fold? Yes, with one caveat.**

- **Out-of-fold:** each held-out paper's query is answered by an index built from the training papers only, and K is
  chosen by inner cross-validation on those training papers. `prob` comes from a stacker fitted on the candidate rows
  of the other four folds ("cross-fitted").
- **The caveat: cross-fitting, not strict nesting.** Those other folds' candidate features were themselves computed
  with indexes that contain the held-out fold's papers. The report says so: "Trained by cross-fitting (stacking, not
  strict nesting)."
- **A second-order effect for calibration.** If a calibrator is fitted on the OOF probabilities of folds ≠ f, the
  stackers that produced those probabilities were trained on rows that include fold f's labels. This can be removed by
  refitting the stacker in a nested way from the candidate CSVs, using frozen `v21.Stacker` and editing nothing (see
  `CRITERIA.md`).

**The 55 development queries** (`queries_v2`, labelled with gold families).

- **Existing files:**
  - `results_queries_v2.csv`: per-system top 5, plus stacked `top1_prob` and tier;
  - `retrieval_v2/v22/results_v22_queries_v2.csv`: blend top 5.
- **Not saved:** per-candidate probabilities (needed for p2, the entropy and the candidate-set size). They can be
  regenerated deterministically with the frozen `recommend_v21.rank_batch` and `recommend_v23.rank_batch_v23`, with no
  file edited.
- **Out-of-sample for the model:** the deployment stacker was fitted on the seed-42 automatic candidates, and the index
  is the published one. The development queries were never training rows.
- **Not clean for selection:** λ (v2.2) and the trigger threshold 0.0134 were both **chosen on these 55 queries**. So
  any evaluation of the current trigger (candidate E) on them is in-sample for E.

**The 60 independent-test queries** (t1, t3_resolved, t4) are not read.

## c) Ingredients for the confidence signals

| signal | automatic evaluation (OOF) | development queries |
|---|---|---|
| p1, p2, top-k probabilities | candidate CSV | regenerated with `rank_batch` |
| margin, entropy of the top-5 probabilities | derived from the above | derived from the above |
| candidate-set size | rows per paper in the candidate CSV | regenerated |
| top 1 of popularity, BM25, dense (mpnet), full v2 and paper-kNN | `results_v21_seed*.csv` | `results_queries_v2.csv` |
| blend 0.5 top 1 and the blend rank-1 probability | `results_v22_seed*.csv` plus the candidate CSV | regenerated with `rank_batch_v23` |
| query length (tokens) | `queries_auto.csv` (masked paper fields) | `queries_v2.csv` |
| group | Category (Pure Math / Applied): paper metadata, **not known at inference** | writer's group label: **not known at inference** |

Groups are therefore reported descriptively and are not used as features. The tier is a function of p1, so it adds
nothing as a feature.

**A distribution difference:** automatic queries are masked paper fields (long), while development queries are short
human questions.
