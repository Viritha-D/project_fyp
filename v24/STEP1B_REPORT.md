# v2.4 Step 1b report: typo-handling redesign (EXPLORATORY)

| | |
|---|---|
| branch | `v2.4-dev` |
| criteria | `v24/STEP1B_CRITERIA.md`, committed first (`68df3a2`) |
| frozen rule | `v24/normalise/RULE_SHA256_1b.txt` (`d086078`), recorded before any evaluation; module version `v2.4-normalise-0.2` |
| raw results | `v24/results_step1b_paper.json` (metrics 1–3), `v24/results_step1b_dev.json` (metric 4) |

**Every number here is exploratory.** 189 glossary/variant/ambiguous entries unverified, so Phase 2 (`--verified-only`) has not run.

**v2.3 and every frozen file are untouched.** Frozen numbers stay as they are: the stacked ranker's 43.3% hit@5 on the
independent test, and the blend's 50.0% as a selection number.

## Recommendation: drop the typo handling as frozen

The pre-registered table says "rule 1 or 3 fails → drop the typo handling", and rule 1 failed.

| rule | outcome |
|---|---|
| 1. false corrections on clean paper-derived text: 0 on protected terms, and below 0.5% of tokens | **FAILED**: 0 protected-term changes, but 2.86% (seed 42) and 2.85% (seed 43) applied replacements |
| 2. hit@5 recovery with an interval excluding zero on both seeds (blend) | **FAILED**: seed 42 +0.025 [+0.002, +0.048]; seed 43 +0.009 [−0.013, +0.031] |
| 3. no harm on clean paper-derived queries (blend point estimates ≥ 0) | met on both seeds, but confounded (see below) |
| 4. final development check: no harm as a point estimate | met: blend hit@1 +0.073, hit@5 +0.018, MRR +0.058. The only typo fixes applied were the 4 real typos. |

**Why rule 1 failed.** A single systematic error dominates.

- Every paper-derived query starts "I developed …". "developed" is not in the knowledge-base vocabulary, and nothing
  ending in "develop-" is either. The closest unique word, "developer", counts as a domain term only because of one
  knowledge-base dataset name, "Stack Overflow questions and Android Developer Guides".
- So the rule rewrote it in every query: 558 and 548 times, 1,106 wrong rewrites from one stray dataset name.
- The other applied changes were also wrong: ParamRLS→paramils, decreasing→increasing, explore→explored.
- **The design fails because it has no general English vocabulary.** The knowledge base lacks many ordinary words and
  their forms, so "unknown word near a domain term" is not a safe trigger for a fix.

**Why rule 3 is confounded.** The harm check compares clean with normalised text, and every normalised paper-derived
query also had "developed" rewritten to "developer". So the small gains (blend seed 42: hit@5 +0.022) cannot be
attributed to the expansions alone.

**What did work:**

- On the 55 development queries, the typo rule applied exactly the 4 real typos and nothing else (rate
  0.33%). The Step 1 wrong words were all left alone, and GP and ES went to suggestions.
- On paper-derived text there were 0 changes to protected technical terms.

**The honest reading.** Human queries are less template-like than paper-derived ones. The rule needs a general English
word list before it can be trusted, because the knowledge base alone does not cover everyday words. Adding such a list
needs your approval of its source and licence, so none was added. A redesigned rule would also need new tuning data
and a new final check, because this development check has now been used.

**Expansions** (abbreviations, phrases and variants) are not decided by this table. They stay `draft` pending your
review of `glossary_review.md`.

## Metric 1: false corrections on clean paper-derived text (both fold seeds)

| fold seed | queries | tokens | applied replacements | rate | limit | protected-term changes | appended expansions/variants | suggestions |
|---|---|---|---|---|---|---|---|---|
| 42 | 558 | 19676 | 562 | **2.86%** | < 0.5% | 0 | 229 | 60 |
| 43 | 548 | 19356 | 551 | **2.85%** | < 0.5% | 0 | 234 | 58 |

**Every applied change, grouped** (the per-query list is in `results_step1b_paper.json`, `applied_list`):

| fold seed | applied change (token → replacement) | count | assessment |
|---|---|---|---|
| 42 | `developed` → `developer` | 558 | WRONG (template word "I developed"; "developed" is absent from the knowledge-base vocabulary) |
| 42 | `ParamRLS` → `paramils` | 2 | WRONG (ParamRLS and ParamILS are different algorithms) |
| 42 | `decreasing` → `increasing` | 1 | WRONG (meaning inverted) |
| 42 | `explore` → `explored` | 1 | WRONG (word form changed) |
| 43 | `developed` → `developer` | 548 | WRONG (template word "I developed"; "developed" is absent from the knowledge-base vocabulary) |
| 43 | `ParamRLS` → `paramils` | 2 | WRONG (ParamRLS and ParamILS are different algorithms) |
| 43 | `explore` → `explored` | 1 | WRONG (word form changed) |

## Metric 2: synthetic-typo recovery (SYNTHETIC; paper-derived; typos injected as in Step 1)

Fold seed 42 is paired with typo seed 42, and fold seed 43 with typo seed 43.

| fold seed | system | hit@5 clean / typo / typo+norm | drop hit@5 | recovered hit@5 | recovered MRR | typos injected |
|---|---|---|---|---|---|---|
| 42 | blend | 0.190 / 0.181 / 0.206 | +0.009 [-0.011, +0.029] | **+0.025 [+0.002, +0.048]** | +0.015 [-0.000, +0.032] | 1130 |
| 42 | stacked | 0.376 / 0.366 / 0.376 | +0.011 [-0.007, +0.029] | **+0.011 [-0.005, +0.027]** | +0.003 [-0.012, +0.018] | 1130 |
| 43 | blend | 0.212 / 0.195 / 0.204 | +0.016 [-0.005, +0.038] | **+0.009 [-0.013, +0.031]** | +0.007 [-0.007, +0.022] | 1119 |
| 43 | stacked | 0.352 / 0.363 / 0.363 | -0.011 [-0.029, +0.007] | **+0.000 [-0.016, +0.015]** | +0.004 [-0.007, +0.016] | 1119 |

## Metric 3: harm on clean paper-derived queries (normalised − baseline; paired bootstrap, 10,000 resamples, seed 42)

| fold seed | system | condition means (hit@1 / hit@5 / MRR) | harm: normalised − baseline, hit@1 | hit@5 | MRR |
|---|---|---|---|---|---|
| 42 | blend | clean 0.116 / 0.190 / 0.159; normalised 0.127 / 0.211 / 0.170 | +0.011 [+0.000, +0.022] | +0.022 [+0.007, +0.036] | +0.011 [+0.002, +0.021] |
| 42 | stacked | clean 0.172 / 0.376 / 0.255; normalised 0.179 / 0.375 / 0.259 | +0.007 [-0.007, +0.022] | -0.002 [-0.020, +0.016] | +0.004 [-0.006, +0.014] |
| 43 | blend | clean 0.111 / 0.212 / 0.160; normalised 0.115 / 0.219 / 0.165 | +0.004 [-0.015, +0.020] | +0.007 [-0.009, +0.024] | +0.005 [-0.009, +0.020] |
| 43 | stacked | clean 0.166 / 0.352 / 0.244; normalised 0.170 / 0.356 / 0.246 | +0.004 [-0.009, +0.016] | +0.004 [-0.011, +0.018] | +0.002 [-0.007, +0.012] |

## Harness check

| fold seed | queries | stacked top 5 equal to recorded | blend top 5 equal to recorded |
|---|---|---|---|
| 42 | 558 | 558 | 558 |
| 43 | 548 | 548 | 548 |

- **How the indexes were built:** each fold's index was rebuilt from its training papers only, with frozen
  `v2_entities_pipeline.py --hold-out`, into a scratch folder outside the repository. The query's own paper is never in
  its index.
- **K:** the recorded per-fold values.
- **Stacker:** fitted on the stored candidate rows of the other folds.
- **Result:** the clean rankings reproduce the recorded results exactly.
- **No subsample:** all 558 and 548 queries were used.

## Metric 4: the single final check on the 55 development queries (run once, after the freeze)

| system | hit@1 | hit@5 | MRR |
|---|---|---|---|
| blend | 0.382 → 0.455, +0.073 [+0.018, +0.145] | 0.600 → 0.618, +0.018 [-0.036, +0.091] | 0.468 → 0.526, +0.058 [+0.013, +0.115] |
| stacked | 0.200 → 0.236, +0.036 [-0.036, +0.109] | 0.491 → 0.545, +0.055 [+0.000, +0.127] | 0.336 → 0.372, +0.035 [-0.009, +0.089] |

**Queries whose gold family entered or left the top 5:**

| system | query | gold entered top 5 | gold left top 5 | hit@5 baseline → normalised |
|---|---|---|---|---|
| blend | Q05 | F00196, F00499 | – | 0 → 1 |
| blend | Q11 | F01489 | – | 1 → 1 |
| blend | Q36 | F00205 | – | 1 → 1 |
| blend | Q38 | – | F00136 | 1 → 0 |
| blend | Q45 | F00033 | – | 0 → 1 |
| stacked | Q05 | F00196, F00499 | – | 0 → 1 |
| stacked | Q11 | F01489 | – | 0 → 1 |
| stacked | Q36 | F01671 | – | 0 → 1 |
| stacked | Q40 | F00653 | – | 1 → 1 |

**Applied changes on the clean development queries** (27 in total: 4 typo fixes, the rest
appended expansions and variants):

| query | rule | token | replacement / appended |
|---|---|---|---|
| Q04 | abbreviation | `MOEA` | `multi-objective evolutionary algorithm` |
| Q05 | abbreviation | `TSP` | `travelling salesman problem traveling salesman` |
| Q10 | phrase | `two objectives` | `multi-objective` |
| Q11 | abbreviation | `MOEAs` | `multi-objective evolutionary algorithms` |
| Q12 | phrase | `two objectives` | `multi-objective` |
| Q14 | typo | `dimesions` | `dimensions` |
| Q18 | abbreviation | `GA` | `genetic algorithm` |
| Q18 | variant | `colours` | `colors` |
| Q20 | abbreviation | `MOEA` | `multi-objective evolutionary algorithm` |
| Q20 | abbreviation | `MOEA/D` | `multi-objective evolutionary algorithm based on decomposition` |
| Q20 | abbreviation | `NSGA-II` | `non-dominated sorting genetic algorithm` |
| Q24 | abbreviation | `DE` | `differential evolution` |
| Q27 | abbreviation | `PSO` | `particle swarm optimization` |
| Q28 | abbreviation | `EA` | `evolutionary algorithm` |
| Q29 | typo | `boundry` | `boundary` |
| Q29 | abbreviation | `PSO` | `particle swarm optimization` |
| Q32 | variant | `minimise` | `minimize` |
| Q34 | abbreviation | `GA` | `genetic algorithm` |
| Q35 | abbreviation | `DE` | `differential evolution` |
| Q36 | abbreviation | `NAS` | `neural architecture search` |
| Q38 | abbreviation | `MOEA` | `multi-objective evolutionary algorithm` |
| Q39 | abbreviation | `GA` | `genetic algorithm` |
| Q40 | phrase | `delivery vans` | `vehicle routing` |
| Q45 | typo | `disconected` | `disconnected` |
| Q45 | typo | `varibles` | `variables` |
| Q46 | variant | `minimise` | `minimize` |
| Q50 | abbreviation | `CNN` | `convolutional neural network` |

**Suggestions, not applied** (for a later "did you mean"):

| query | rule | token | suggestion (not applied) |
|---|---|---|---|
| Q16 | ambiguous_abbreviation | `GP` | ['genetic programming', 'Gaussian process'] |
| Q21 | typo | `clashes` | tie: classes, crashes |
| Q25 | typo | `include` | tie: included, includes |
| Q29 | typo | `sitting` | tie: fitting, hitting, setting |
| Q30 | typo | `tiles` | tie: files, miles, ties, times, titles |
| Q32 | typo | `thier` | tie: their, thief |
| Q37 | ambiguous_abbreviation | `GP` | ['genetic programming', 'Gaussian process'] |
| Q42 | ambiguous_abbreviation | `ES` | ['evolution strategy', 'early stopping', 'expert system'] |
| Q52 | typo | `newer` | tie: fewer, never |
| Q53 | typo | `older` | tie: lder, order |
| Q55 | typo | `plots` | tie: lots, plos |
| Q55 | typo | `watch` | tie: batch, hatch, match, patch |

## What changed from Step 1, and deviations to note

- **Design changes:** applied changes and suggestions are now separate. Typos are fixed only towards domain terms.
  Inflections, including Latin and Greek plurals, count as known. Variant pairs are append-only. Protected technical
  terms were added, and 6 abbreviations are ambiguous and become suggestions only.
- **Three details were set while building, before the freeze**, by reasoning from synthetic examples, not from
  evaluation data. They are recorded here because the criteria did not spell them out:
  1. **Variant forms are known words.** Every listed variant form counts as known, so "minimise" is never "fixed" to
     "minimize".
  2. **When a variant is appended.** Only when the user's form is absent from the knowledge base and the other form is
     present. Otherwise "optimisation" would be appended to every US-spelled query.
  3. **Latin and Greek plurals** (curricula, criteria) are treated as inflections. "curricula" came from Step 1's
     development list.
- **The vocabulary is the whole knowledge base:** every text source, about 15,000 words. As noted above, it still
  lacks many everyday English words.

## Honest limits

- **Paper-derived text is cleaner and more template-like than human queries.** The "I developed" failure is specific
  to that template, but it shows a general weakness.
- **The synthetic typo test says nothing about real users' typo rate.** Step 1 found 4 real typos in 55 development
  queries.
- **The development check was not fully independent of the rule's ingredients.** The wrong-word list, the GP ambiguity
  and the plural guard came from Step 1's development results, and the development set is now used for this rule.

## Verification

- **Frozen hashes:** `v24/preflight_1b.txt`, `v24/midflight_1b.txt` and `v24/postflight_1b.txt` each show 20/20 OK
  and 19/19 OK.
- **Rule freeze:** the rule files still match `RULE_SHA256_1b.txt`, and the glossary's SHA-256 is unchanged
  (`7d77273c…`).
- **Existing tests:** 87 passed and 1 skipped, as before. The module's own tests: 43 passed, including regressions for
  every Step 1 wrong word, Q16, and suggestions never being applied.
- **App:** it launches in gallery mode, unchanged, with all 6 gallery examples.
- **Phase 2:** `run_step1_eval.py --verified-only` and `run_step1b_eval.py --verified-only` are kept. Phase 2 waits for
  human review.
