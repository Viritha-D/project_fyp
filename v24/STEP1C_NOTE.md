# v2.4 Step 1c note: cleanup to a glossary-only normaliser

| | |
|---|---|
| branch | `v2.4-dev` |
| module version | `v2.4-normalise-0.3` |
| frozen rule | `v24/normalise/RULE_SHA256_1c.txt`, recorded before the harm check |
| raw results | `v24/results_step1c_paper.json` |

**Every number here is exploratory:** 189 glossary/variant/ambiguous entries unverified. Phase 2 (`--verified-only`) has not run.

**The module is default OFF.** Nothing in `app.py`, the Streamlit app or v2.3 imports it, and every frozen file is
untouched.

## What the module now does

`normalise(query)` returns original, augmented, changes, suggestions and version. It is glossary-driven only and
append-only: the user's text is never rewritten.

- **Abbreviation expansions** (`glossary.json`, rule `abbreviation`): the full term is appended. Short ambiguous forms
  match only in exact case (for example GA, DE).
- **Everyday-to-technical phrases** (`glossary.json`, rule `phrase`): the technical term is appended.
- **Spelling variants** (`variants.json`): when a UK form occurs, the US form is appended, because the knowledge base
  mostly uses US spelling. Both forms are kept.
- **Ambiguous abbreviations** (`ambiguous.json`: GP, ES, EDA, HV, COCO, SAT): offered as suggestions only, never
  expanded.
- **Hard assertions:** every applied change must match a glossary entry (rule, trigger and appended term), and the
  augmented text must start with the original text.
- **`--verified-only`** restricts it to entries marked `verified`. None is verified yet, so in that mode it changes
  nothing.

## What was removed, and why

**Removed:**

- the typo auto-correction path and the typo suggestions;
- `build_vocab.py`, `vocab.json` (the knowledge-base vocabulary and its domain-term list);
- `protected_terms.json`, which existed only to guard the typo rule.

**Why:**

- **Step 1:** 29 of 33 typo replacements on clean development queries were not real typos, and the recovery was not
  significant.
- **Step 1b:** pre-registered rules 1 and 2 failed. On clean paper-derived text, 2.86% and 2.85% of tokens were
  rewritten, almost all "developed"→"developer", because of one dataset name. Further wrong rewrites:
  ParamRLS→paramils, decreasing→increasing, explore→explored. The recovery did not exclude zero on seed 43.
- **The cause is structural.** Without a general English word list, an "unknown word near a domain term" is not a
  safe trigger. As decided, no word list is added.
- **Git history keeps the experiment:** Step 1 up to `872d379`, Step 1b up to `d037c4b`.

**Historical scripts.** `run_step1b_eval.py` checks the Step 1b rule hashes (`RULE_SHA256_1b.txt`), so it now refuses
to run against this module, by design. `run_step1_eval.py` still runs, with `--verified-only`.

**Inert protect rows.** The glossary's `protect` rows guarded the typo rule and now do nothing. The glossary and its
review table are unchanged (SHA-256 `7d77273c…`), so the "example output" column of the protect rows still shows the
removed typo behaviour.

**Regression tests.** "developed", Step 1's wrong words (moves, platformer, adventure, evals, mental, supervisor,
couple, deadline, recovers), ParamRLS, decreasing and explore must all stay unchanged. All 42 module tests pass.

## Harm check on the clean paper-derived queries (exploratory)

The harness is Step 1b's:

- each fold's index is rebuilt from the training papers only, outside `retrieval_v2/`;
- K is the recorded per-fold value;
- the stacker is fitted on the other folds' stored candidate rows.

The clean rankings reproduced the recorded top 5s exactly: 558/558
and 548/548. The development and test queries were not used.

| fold seed | queries | queries changed | applied changes (all append-only) | by rule | ambiguous-abbreviation suggestions (not applied) |
|---|---|---|---|---|---|
| 42 | 558 | 186 | 249 | variant 20, abbreviation 225, phrase 4 | 51 (HV 31, ES 6, GP 12, COCO 2) |
| 43 | 548 | 190 | 254 | abbreviation 229, variant 20, phrase 5 | 49 (HV 30, GP 12, ES 5, COCO 2) |

| fold seed | system | hit@1 baseline → normalised (difference [95%]) | hit@5 | MRR |
|---|---|---|---|---|
| 42 | blend | 0.116 → 0.115 (-0.002 [-0.013, +0.009]) | 0.190 → 0.188 (-0.002 [-0.011, +0.007]) | 0.159 → 0.156 (-0.002 [-0.010, +0.005]) |
| 42 | stacked | 0.172 → 0.174 (+0.002 [-0.007, +0.011]) | 0.376 → 0.378 (+0.002 [-0.011, +0.016]) | 0.255 → 0.255 (+0.001 [-0.006, +0.007]) |
| 43 | blend | 0.111 → 0.111 (+0.000 [-0.011, +0.011]) | 0.212 → 0.214 (+0.002 [-0.007, +0.011]) | 0.160 → 0.161 (+0.002 [-0.006, +0.009]) |
| 43 | stacked | 0.166 → 0.170 (+0.004 [-0.005, +0.013]) | 0.352 → 0.359 (+0.007 [-0.007, +0.022]) | 0.244 → 0.246 (+0.002 [-0.004, +0.009]) |

**Reading.**

- **The blend changes by at most one query either way** on the 558 / 548 queries. Seed 42 is −0.002 on all three
  metrics, which is one query. Seed 43 is +0.000 to +0.002.
- **Every interval includes zero.** No harm and no benefit are shown on paper-derived text.
- **Paper-derived text rarely uses everyday wording.** So this check mainly exercises the abbreviation entries, not the
  phrase map.

**Applied changes, by glossary entry:**

| rule | glossary entry | seed 42 | seed 43 |
|---|---|---|---|
| abbreviation | `MOEA` | 39 | 40 |
| abbreviation | `CMA-ES` | 36 | 36 |
| abbreviation | `EA` | 36 | 35 |
| abbreviation | `MOEA/D` | 29 | 30 |
| abbreviation | `NSGA-II` | 29 | 29 |
| abbreviation | `IGD` | 21 | 22 |
| abbreviation | `PSO` | 17 | 18 |
| abbreviation | `GA` | 12 | 12 |
| variant | `optimisation` | 10 | 10 |
| phrase | `flat regions` | 3 | 4 |
| abbreviation | `DE` | 3 | 3 |
| variant | `normalised` | 3 | 3 |
| variant | `neighbourhood` | 2 | 2 |
| variant | `randomised` | 2 | 2 |
| phrase | `no gradient` | 1 | 1 |
| variant | `grey` | 1 | 1 |
| variant | `neighbour` | 1 | 1 |
| abbreviation | `HPO` | 1 | 1 |
| abbreviation | `NAS` | 1 | 1 |
| variant | `maximising` | 1 | 1 |
| abbreviation | `ACO` | 1 | 1 |
| abbreviation | `CNN` | 0 | 1 |

## Adoption is deferred

The module is not adopted, and stays default OFF and unconnected to `app.py`, until both of these hold:

- **(a)** the glossary, variant pairs and ambiguous list are human-verified (`v24/normalise/glossary_review.md`), and
  Phase 2 is rerun with `--verified-only`;
- **(b)** fresh human-written questions exist for a new evaluation. The 55 development queries are spent for
  normalisation decisions, and the 60 independent-test queries are never used.
