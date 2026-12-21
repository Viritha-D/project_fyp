# v2.4 Step 1b: pre-registered criteria (typo-handling redesign)

This was written and committed on 2026-12-21, **before any Step 1b code or result**, on branch `v2.4-dev` (head
before this commit: `872d379`).

- **Why Step 1b:** Step 1 recommended not adopting the normaliser. Step 1b tries to fix its two failures: correct words
  were rewritten, and typo recovery was not significant.
- **What stays untouched:** v2.3 and every frozen file.
- **No new packages and no vendored word list.**

## Design changes

**a) Two lists.** `normalise()` returns:

- `changes`: applied;
- `suggestions`: NOT applied, kept for a later "did you mean" show-back.

The `augmented` text never contains a suggestion.

**b) When a suspected typo is applied.** Only when ALL of these hold:

1. **The token is unknown.** It is absent from the whole knowledge-base vocabulary, and so is every simple
   de-inflected form of it. The vocabulary is every word of the repository vocabulary sources, at any frequency, plus
   the common-English list already in `build_vocab.py`. The de-inflected forms strip:
   - -s, -es, -ed, -ing, -ly;
   - -ies/-ied → -y;
   - a doubled final consonant before -ed/-ing;
   - -ed/-ing with a silent e restored.
2. **The best match is a protected domain term.** A domain term is a word of at least 5 letters, not in the
   common-English list, that occurs in one of these sources:
   - Benchmark_Name, Dataset_Name, Algorithm_Name, Landscape_Characteristics, Modality or Separability (knowledge
     base);
   - family names, or entity canonical names and aliases;
   - the glossary (protected names, and the targets of expansions).
3. **The edit distance is 1**, or 2 only for tokens of 9 or more letters. The distance is the optimal string
   alignment distance.
4. **The match is unique.** Exactly one word of the whole vocabulary is at the best distance.

**Every other suspected typo goes to `suggestions` only.**

**c) Plurals, tenses and spelling variants are never "fixed".**

- They are known words through the inflection rule.
- UK/US variants (minimise/minimize) are handled only from a pair list (`v24/normalise/variants.json`), append-only:
  the other form is appended and both are kept.
- The pair list starts as `draft`. Phase 2 (`--verified-only`) uses only pairs marked `verified`.

**d) Protected technical terms are never changed** (`v24/normalise/protected_terms.json`):

- evaluation-budget and run terms: evals, fevals, fes, nfe, nfes, budget, budgets, runs, trials, iterations,
  generations, evaluations, seeds;
- dimension tokens: dim, dims, dimension(s), d, and tokens such as D=30 or 10D, as before;
- every word of Step 1's wrong-word list: evals, moves, couple, deadline, mental, adventure, platformer, supervisor,
  recovers.

**e) Ambiguous abbreviations become suggestions only**, never auto-expanded (`v24/normalise/ambiguous.json`). Each one
is classified from general knowledge:

| abbreviation | readings |
|---|---|
| GP | genetic programming, or Gaussian process (surrogates, Bayesian optimisation) |
| ES | evolution strategy, or early stopping, expert system, or a non-English word |
| EDA | estimation of distribution algorithm, or exploratory data analysis, electronic design automation |
| HV | hypervolume, or high voltage (power-grid applications) |
| COCO | the COCO/BBOB platform, or the Common Objects in Context image dataset (machine-learning queries) |
| SAT | boolean satisfiability, or satellite, or an exam |

`glossary.json` itself is not edited: its SHA-256 stays `7d77273c…`, and its review table stays as it is. The
ambiguous list, the protected terms and the variant pairs are separate files.

## Tuning data

**Allowed:**

- **Paper-derived out-of-fold queries of the automatic evaluation**, through the existing harness.
  - **Fold seeds:** 42 (`folds.csv`) and 43 (`folds_seed43.csv`).
  - **Training-only indexes:** each fold's index is rebuilt from the training papers only, with the frozen
    `v2_entities_pipeline.py --hold-out`, written to a scratch folder, so nothing is written under `retrieval_v2/`.
    The query's own paper is never in its index.
  - **K:** the recorded per-fold K of `report_v21.md` (seed 42: 100 for every fold; seed 43: 50, 100, 100, 100, 50).
  - **Stacker for fold f:** the frozen `v21.Stacker` class, fitted on the stored candidate rows of folds ≠ f.
  - **Blend:** `blend.blend` at λ = 0.5, with hygiene popularity padding, as in `run_v22.py`.
  - **Harness check:** on clean text, the reproduced stacked and blend top 5s must equal the recorded
    `results_v21_seed*.csv` and `results_v22_seed*.csv`. Any mismatch stops the evaluation.
- **Knowledge-base text.**

**Not allowed:** the 55 development queries (except the single final check, metric 4) and the 60 independent-test
queries (never read).

## Metrics and pre-registered rules

The blend (product) is primary; the stacked ranker is reported. "Seed 42" means fold seed 42 with typo seed 42, and
"seed 43" means fold seed 43 with typo seed 43.

**1. False corrections** on the clean paper-derived query text, both seeds.

- **Rule:** 0 applied changes on protected technical terms (d), **and** an applied-replacement rate below 0.5% of
  tokens.
- **Applied replacement:** a word rewritten in place, by a typo fix.
- **Not counted in the rate:** appended expansions and variant appends. They are reported separately.
- **Every applied change is reported.**

**2. Synthetic-typo recovery** on the paper-derived queries.

- **Typos:** 1 to 3 per query, injected exactly as in Step 1 (distinct words of at least 6 letters; substitution,
  deletion, insertion or transposition).
- **Comparison:** hit@5 and MRR for clean text vs typo text vs typo text plus the normaliser.
- **Recovered:** metric(typo + normaliser) − metric(typo), with a 95% paired bootstrap (10,000 resamples, seed 42).
- **Rule:** adopt the typo handling only if the blend's hit@5 recovery has an interval excluding zero **on both
  seeds**.
- **Subsample:** if the runtime is too long, a seeded random subsample of at least 300 queries per seed may be used,
  and is stated.

**3. Harm** on the clean paper-derived queries, both seeds.

- **Rule:** baseline vs normalised hit@5, hit@1 and MRR must not be worse. Each point estimate must be ≥ 0, for the
  blend.

**4. Final single check on the 55 development queries**, run once, after the rule is frozen.

- **Rule:** no harm as a point estimate (blend hit@5, hit@1 and MRR ≥ 0).
- **Listed:** every query whose gold family enters or leaves the top 5.

**Frozen rule.** Before any evaluation, the module files, `vocab.json`, `variants.json`, `protected_terms.json`,
`ambiguous.json` and `glossary.json` are committed, and their SHA-256 values are recorded in
`v24/normalise/RULE_SHA256_1b.txt`.

## Labels and decision

**Every number is labelled "exploratory"** while any glossary, variant or ambiguous entry is unverified. That is the
case now: all of them are draft.

**The recommendation:**

| outcome | recommendation |
|---|---|
| rules 1–4 all met | adopt the typo handling (still exploratory until review) |
| rules 1, 3 and 4 met, rule 2 not | adopt in part: show-back suggestions plus confident domain-term fixes, with no claimed recovery |
| rule 1 or 3 fails | drop the typo handling |

## Honest limits

- **Paper-derived text is cleaner and more formal than human queries.** It is generated from paper fields, with
  benchmark names masked, so it rarely contains real typos or everyday wording.
- **The synthetic typo test says nothing about real users' typo rate.** Step 1 found only 4 real typos in the 55
  development queries.
- **The rule's ingredients were designed after seeing Step 1's development-query results.** That covers the
  wrong-word list, the GP ambiguity and the inflection guard. So the final development check is not fully independent
  of them.
