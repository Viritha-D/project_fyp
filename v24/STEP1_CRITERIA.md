# v2.4 Step 1: pre-registered criteria for query normalisation

This was written and committed on 2026-12-21, **before the module was built and before any evaluation ran**, on
branch `v2.4-dev`, which starts from `539bd3f`. v2.3 and every frozen file stay untouched. The ranker is called
through `recommend_v23.rank_batch_v23` (blend, the product: primary) and `recommend_v21.rank_batch` (stacked,
secondary), and those are not edited. The metrics are the existing `evaluate.per_query` (hit@1, hit@5 and MRR).

## Hypotheses

- **H1:** normalisation does not harm hit@5 on the 55 development queries.
- **H2:** normalisation recovers hit@5 lost to typos.

## What the ranker sees

- **Baseline:** the query text as written.
- **Normalised:** `normalise(query).augmented`. This is the original text with confident typo fixes applied and
  technical terms appended. No user word is deleted, apart from a confidently fixed typo, which is replaced.

## Test 1: harm check (clean development queries, n = 55)

- **Comparison:** baseline vs normalised on hit@1, hit@5 and MRR, for the blend (primary) and the stacked ranker.
- **Intervals:** 95% paired bootstrap over queries, 10,000 resamples, seed 42.
- **Listed:** every development query whose gold family enters or leaves the top 5.

## Test 2: typo robustness (SYNTHETIC; labelled so everywhere)

- **Typos.** In each development query, inject 1 to 3 random character-level typos. The number per query is drawn
  uniformly from {1, 2, 3}. Each typo goes into a distinct word of at least 6 letters (fewer if the query has fewer such
  words). Each typo is one substitution, deletion, insertion or adjacent transposition, chosen uniformly, using
  lowercase letters. Run with seed 42, then repeat with seed 43.
- **Compare hit@5 (blend primary; stacked reported)** for:
  - the clean text;
  - the typo text;
  - the typo text after normalisation.
- **Recovery:**
  - drop = hit@5(clean) − hit@5(typo);
  - recovered = hit@5(typo + normalisation) − hit@5(typo), with a 95% paired-bootstrap interval (10,000 resamples,
    seed 42);
  - also reported as recovered / drop, with a bootstrap interval, when the drop is above 0.

## Test 3: false corrections

**List every token the module changes on the clean development queries:**

- every typo replacement;
- every appended expansion, with its rule and its trigger word;
- every word logged as uncertain.

**Each one must be reviewed by a human.** The assistant's own assessment is shown, but it does not decide.

## Decision rule

**Adopt only if all three hold:**

1. **No harm:** on the clean development queries, the blend's hit@5 difference (normalised − baseline) is ≥ 0 as a
   point estimate.
2. **No wrong change:** Test 3 shows no technical term wrongly changed, **as judged by a human reviewer**.
3. **Real recovery:** in Test 2, recovered is above 0 and its 95% interval excludes zero, **on both seeds** (blend).

Otherwise the report says: no adoption.

## Two phases

- **Phase 1, exploratory:** all glossary entries, including `draft`. Every number is marked **"exploratory, not
  quotable"**, and the decision rule is not applied to Phase 1.
- **Phase 2, decisive:** only entries with status `verified`. **If none are verified yet,** the evaluation stops after
  Phase 1 and says so. Phase 2 is rerun with `python v24/run_step1_eval.py --verified-only` after human review of
  `v24/normalise/glossary_review.md`.
- **Glossary hash:** the glossary is committed, and its SHA-256 recorded, before any evaluation.

## Honest limits

- **The 55 development queries are the selection set,** and they are small. λ and the trigger threshold were chosen on
  them, and their effect sizes come with wide intervals.
- **Test 2 is synthetic.** Random character edits are not real user typos.
- **The glossary drafter is not blind to the development set.** It is drafted from repository vocabulary and general
  domain knowledge, without opening `queries_v2.csv`. But the drafter has already seen some development queries in
  earlier work (the six gallery queries and fragments in result tables). That is why every entry starts as `draft`.
- **The 60 independent-test queries are never read or scored.**
