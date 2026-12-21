# v2.4 Step 1 report: query normalisation (EXPLORATORY, NOT QUOTABLE)

| | |
|---|---|
| branch | `v2.4-dev`, created from `539bd3f` |
| date | 2026-12-21 |
| criteria | `v24/STEP1_CRITERIA.md`, committed first (`9b13033`) |
| module | `v24/normalise/` (version `v2.4-normalise-0.1`) |
| glossary | `v24/normalise/glossary.json`, SHA-256 `7d77273cea71d265a0a64f16a0e9c194577dab250e142b98c4b8fd45b8085f9a`, committed before any evaluation (`e8c9458`) |
| raw results | `v24/results_step1_phase1.json` |

**Every number in this report is Phase 1: "exploratory, not quotable".** It uses all glossary entries, and all
110 expansion entries are still `draft`. **Phase 2 did not run:** no entry is `verified` yet
(`python v24/run_step1_eval.py --verified-only` stops and says so).

**v2.3 is unchanged and was not touched.** Frozen numbers stay as they are: the stacked ranker's 43.3% hit@5 on the
independent test, and the blend's 50.0% as a selection number.

## Recommendation

**Do not adopt the module as it stands.** The decision rule is not met, even exploratorily:

| condition | outcome |
|---|---|
| (1) no harm: blend hit@5 difference ≥ 0 | met as a point estimate (+0.000) |
| (2) no technical term wrongly changed | **fails on the assistant's reading**: `evals`→`fvals` appears twice. 10 other replacements put a different word in place of an everyday word (for example `deadline`→`headline`, `moves`→`modes`, `mental`→`rental`). The human review is still pending, and only it decides. |
| (3) typo recovery with an interval excluding zero on both seeds | **fails**: +0.036 on both seeds, both intervals including zero |

- **The typo rule needs redesigning before any rerun.** Its vocabulary (repository terms plus a small common-English
  list) lacks ordinary words and inflections. So on clean text it "corrects" valid words: 29 of its 33 replacements
  were not real typos.
- **The expansions look plausible.** Abbreviations and phrases moved gold families both ways, so no benefit is shown on
  this small set.

## What was done

1. **Discovery** (`v24/DISCOVERY.md`). The rankers were called unedited: `recommend_v23.rank_batch_v23` for the blend
   (primary) and `recommend_v21.rank_batch` for the stacked ranker. The metrics are the existing `evaluate.per_query`.
   The baseline reproduced the saved results exactly: blend 55/55 and
   stacked 55/55 identical top 5s.
2. **Criteria committed first**, then the glossary (with its SHA-256), then the vocabulary, module and tests.
3. **Module.** `normalise(query)` returns original, augmented, changes and version. It is standard library only,
   deterministic, idempotent and under 10 ms per query after loading; the unit tests check all of these.
   - **Typo rule:** fixes only when one vocabulary word is clearly closest (edit distance 1, or 2 for words of 8 or
     more letters). Ties are left unchanged and logged as `uncertain`. Protected: numbers, tokens with digits or `=`,
     acronyms, words shorter than 5 letters, and the glossary's protected names.
   - **Abbreviation and phrase rules:** append only.
4. **Phase 1 evaluation** on the 55 development queries. Bootstrap: 10,000 resamples, seed 42.

## Test 1: harm check (clean development queries, n = 55; exploratory)

| system | metric | baseline | normalised | difference [95% paired bootstrap] |
|---|---|---|---|---|
| blend | hit@1 | 0.382 | 0.418 | +0.036 [-0.055, +0.127] |
| blend | hit@5 | 0.600 | 0.600 | +0.000 [-0.073, +0.073] |
| blend | mrr | 0.468 | 0.495 | +0.027 [-0.046, +0.098] |
| stacked | hit@1 | 0.200 | 0.236 | +0.036 [-0.036, +0.109] |
| stacked | hit@5 | 0.491 | 0.545 | +0.055 [-0.018, +0.127] |
| stacked | mrr | 0.336 | 0.368 | +0.031 [-0.016, +0.087] |

**Development queries whose gold family entered or left the top 5:**

| system | query | gold entered top 5 | gold left top 5 | hit@5 baseline → normalised | what changed in the query |
|---|---|---|---|---|---|
| blend | Q05 | F00196, F00499 | – | 0 → 1 | TSP expanded |
| blend | Q11 | F01489 | – | 1 → 1 | MOEAs expanded |
| blend | Q16 | – | F01863 | 1 → 0 | recovers→recovery (false fix), GP expanded |
| blend | Q36 | F00205 | – | 1 → 1 | NAS expanded |
| blend | Q37 | – | F00120 | 1 → 0 | GP expanded |
| blend | Q45 | F00033 | – | 0 → 1 | disconected→disconnected, varibles→variables (true fixes) |
| blend | Q47 | F00434 | – | 1 → 1 | breaks→break, versions→version (inflections) |
| stacked | Q05 | F00196, F00499 | – | 0 → 1 | TSP expanded |
| stacked | Q11 | F01489 | – | 0 → 1 | MOEAs expanded |
| stacked | Q36 | F01671 | – | 0 → 1 | NAS expanded |
| stacked | Q37 | – | F00120 | 1 → 0 | GP expanded |
| stacked | Q39 | F00445 | – | 0 → 1 | deadline→headline (false fix), GA expanded |
| stacked | Q40 | F00653 | – | 1 → 1 | delivery vans → vehicle routing |

For the blend: 2 queries gained a top-5 hit (Q05, Q45) and 2 lost one (Q16, Q37), so the net hit@5 change is 0.

## Test 2: typo robustness (SYNTHETIC typos; exploratory)

Each query got 1 to 3 character-level typos (substitution, deletion, insertion or adjacent transposition) in distinct
words of at least 6 letters. The ranker was run on the clean text, the typo text and the typo text after
normalisation. "Restored exactly" counts injected typos whose original word is back in the normalised text.

| seed | system | typos injected (restored exactly by the module) | hit@5 clean | hit@5 typo | hit@5 typo + normalised | drop [95%] | recovered [95%] | recovered / drop [95%] |
|---|---|---|---|---|---|---|---|---|
| 42 | blend | 112 (88) | 0.600 | 0.545 | 0.582 | +0.055 [-0.018, +0.127] | +0.036 [-0.055, +0.145] | 0.67 [-2.00, 3.00] |
| 42 | stacked | 112 (88) | 0.491 | 0.473 | 0.527 | +0.018 [-0.073, +0.109] | +0.055 [-0.055, +0.182] | 3.00 [0.00, 5.00] |
| 43 | blend | 109 (82) | 0.600 | 0.545 | 0.582 | +0.055 [-0.036, +0.145] | +0.036 [-0.036, +0.109] | 0.67 [-1.00, 3.00] |
| 43 | stacked | 109 (82) | 0.491 | 0.473 | 0.509 | +0.018 [-0.073, +0.109] | +0.036 [-0.091, +0.164] | 2.00 [-1.00, 5.00] |

- **Small effect of typos.** The synthetic typos cost the blend 3 top-5 hits out of 55 on each seed.
- **Partial recovery.** Normalisation won back 2 of those 3 on each seed.
- **Not significant.** Every recovery interval includes zero.
- **What the typo rule does with injected typos:** it restored about 3 in 4 exactly (88 of 112 on seed 42, 82 of 109
  on seed 43).

## Test 3: every token the module changed on the clean development queries (exploratory; needs human review)

There were 96 entries. Of the 33 typo replacements, the assistant's reading is:

| category | count |
|---|---|
| correct fixes | 4 |
| spelling variants (the user's word changed) | 3 |
| inflections changed, not typos | 14 |
| wrong words | 12, including `evals`→`fvals` twice |

Also: 40 words were left unchanged and logged as uncertain, and 23 expansions were appended. **The last column is
for the human reviewer; the assistant's column does not decide.**

| # | query | rule | token | replacement / appended | confidence | assistant assessment (not a decision) | human decision |
|---|---|---|---|---|---|---|---|
| 1 | Q02 | typo | `winners` | `winner` | 1.0 | not a typo: inflection changed (plural, tense); meaning mostly kept | |
| 2 | Q04 | typo | `moves` | `modes` | 1.0 | WRONG: a different word | |
| 3 | Q04 | abbreviation | `MOEA` | `multi-objective evolutionary algorithm` | 1.0 | expansion appended; plausible in context | |
| 4 | Q05 | abbreviation | `TSP` | `travelling salesman problem traveling salesman` | 1.0 | expansion appended; plausible in context | |
| 5 | Q06 | uncertain | `select` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 6 | Q06 | uncertain | `depends` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 7 | Q07 | uncertain | `salting` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 8 | Q07 | typo | `streets` | `street` | 1.0 | not a typo: inflection changed (plural, tense); meaning mostly kept | |
| 9 | Q08 | typo | `platformer` | `platform` | 0.8 | WRONG: a different word | |
| 10 | Q08 | typo | `adventure` | `venture` | 0.8 | WRONG: a different word | |
| 11 | Q08 | typo | `judged` | `judge` | 1.0 | not a typo: inflection changed (plural, tense); meaning mostly kept | |
| 12 | Q08 | uncertain | `playability` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 13 | Q09 | typo | `moves` | `modes` | 1.0 | WRONG: a different word | |
| 14 | Q10 | phrase | `two objectives` | `multi-objective` | 1.0 | expansion appended; plausible in context | |
| 15 | Q11 | abbreviation | `MOEAs` | `multi-objective evolutionary algorithms` | 1.0 | expansion appended; plausible in context | |
| 16 | Q12 | phrase | `two objectives` | `multi-objective` | 1.0 | expansion appended; plausible in context | |
| 17 | Q13 | typo | `strings` | `string` | 1.0 | not a typo: inflection changed (plural, tense); meaning mostly kept | |
| 18 | Q14 | typo | `dimesions` | `dimensions` | 1.0 | correct fix | |
| 19 | Q14 | typo | `evals` | `fvals` | 1.0 | WRONG: technical term changed | |
| 20 | Q15 | uncertain | `hundred` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 21 | Q16 | typo | `recovers` | `recovery` | 1.0 | WRONG: changed word form and meaning | |
| 22 | Q16 | abbreviation | `GP` | `genetic programming` | 1.0 | expansion appended; plausible in context | |
| 23 | Q18 | uncertain | `colours` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 24 | Q18 | abbreviation | `GA` | `genetic algorithm` | 1.0 | expansion appended; plausible in context | |
| 25 | Q20 | abbreviation | `MOEA` | `multi-objective evolutionary algorithm` | 1.0 | expansion appended; plausible in context | |
| 26 | Q20 | abbreviation | `MOEA/D` | `multi-objective evolutionary algorithm based on decomposition` | 1.0 | expansion appended; plausible in context | |
| 27 | Q20 | abbreviation | `NSGA-II` | `non-dominated sorting genetic algorithm` | 1.0 | expansion appended; plausible in context | |
| 28 | Q21 | uncertain | `periods` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 29 | Q21 | typo | `curricula` | `curriculum` | 0.8 | not a typo: inflection changed (plural, tense); meaning mostly kept | |
| 30 | Q21 | uncertain | `clashes` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 31 | Q22 | uncertain | `seizures` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 32 | Q22 | typo | `mental` | `rental` | 1.0 | WRONG: a different word | |
| 33 | Q23 | uncertain | `exactly` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 34 | Q24 | abbreviation | `DE` | `differential evolution` | 1.0 | expansion appended; plausible in context | |
| 35 | Q25 | typo | `supervisor` | `supervised` | 0.8 | WRONG: a different word | |
| 36 | Q25 | uncertain | `usual` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 37 | Q25 | typo | `couple` | `coupled` | 1.0 | WRONG: a different word | |
| 38 | Q25 | uncertain | `include` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 39 | Q26 | uncertain | `underpowered` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 40 | Q26 | uncertain | `forth` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 41 | Q26 | typo | `versions` | `version` | 1.0 | not a typo: inflection changed (plural, tense); meaning mostly kept | |
| 42 | Q27 | uncertain | `fuzzifier` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 43 | Q27 | abbreviation | `PSO` | `particle swarm optimization` | 1.0 | expansion appended; plausible in context | |
| 44 | Q28 | abbreviation | `EA` | `evolutionary algorithm` | 1.0 | expansion appended; plausible in context | |
| 45 | Q29 | uncertain | `sitting` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 46 | Q29 | typo | `boundry` | `boundary` | 1.0 | correct fix | |
| 47 | Q29 | abbreviation | `PSO` | `particle swarm optimization` | 1.0 | expansion appended; plausible in context | |
| 48 | Q30 | uncertain | `slippery` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 49 | Q30 | uncertain | `tiles` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 50 | Q30 | uncertain | `falling` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 51 | Q30 | uncertain | `holes` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 52 | Q32 | typo | `minimise` | `minimize` | 1.0 | spelling variant; the user word changed, meaning kept | |
| 53 | Q32 | typo | `turbines` | `turbine` | 1.0 | not a typo: inflection changed (plural, tense); meaning mostly kept | |
| 54 | Q32 | uncertain | `thier` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 55 | Q33 | uncertain | `choosing` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 56 | Q33 | uncertain | `places` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 57 | Q33 | uncertain | `collect` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 58 | Q33 | typo | `versions` | `version` | 1.0 | not a typo: inflection changed (plural, tense); meaning mostly kept | |
| 59 | Q33 | uncertain | `hundreds` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 60 | Q34 | abbreviation | `GA` | `genetic algorithm` | 1.0 | expansion appended; plausible in context | |
| 61 | Q35 | abbreviation | `DE` | `differential evolution` | 1.0 | expansion appended; plausible in context | |
| 62 | Q36 | uncertain | `phones` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 63 | Q36 | abbreviation | `NAS` | `neural architecture search` | 1.0 | expansion appended; plausible in context | |
| 64 | Q37 | uncertain | `solubility` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 65 | Q37 | uncertain | `hydration` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 66 | Q37 | abbreviation | `GP` | `genetic programming` | 1.0 | expansion appended; plausible in context (ambiguous: GP could mean Gaussian process) | |
| 67 | Q38 | typo | `couple` | `coupled` | 1.0 | WRONG: a different word | |
| 68 | Q38 | abbreviation | `MOEA` | `multi-objective evolutionary algorithm` | 1.0 | expansion appended; plausible in context | |
| 69 | Q39 | typo | `deadline` | `headline` | 1.0 | WRONG: a different word | |
| 70 | Q39 | uncertain | `friday` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 71 | Q39 | abbreviation | `GA` | `genetic algorithm` | 1.0 | expansion appended; plausible in context | |
| 72 | Q40 | phrase | `delivery vans` | `vehicle routing` | 1.0 | expansion appended; plausible in context | |
| 73 | Q42 | uncertain | `steeper` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 74 | Q42 | abbreviation | `ES` | `evolution strategy` | 1.0 | expansion appended; plausible in context | |
| 75 | Q44 | typo | `millions` | `million` | 1.0 | not a typo: inflection changed (plural, tense); meaning mostly kept | |
| 76 | Q45 | typo | `disconected` | `disconnected` | 1.0 | correct fix | |
| 77 | Q45 | uncertain | `pieces` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 78 | Q45 | typo | `varibles` | `variables` | 1.0 | correct fix | |
| 79 | Q46 | typo | `workers` | `worker` | 1.0 | not a typo: inflection changed (plural, tense); meaning mostly kept | |
| 80 | Q46 | typo | `skills` | `skill` | 1.0 | not a typo: inflection changed (plural, tense); meaning mostly kept | |
| 81 | Q46 | typo | `minimise` | `minimize` | 1.0 | spelling variant; the user word changed, meaning kept | |
| 82 | Q47 | uncertain | `suspect` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 83 | Q47 | typo | `breaks` | `break` | 1.0 | not a typo: inflection changed (plural, tense); meaning mostly kept | |
| 84 | Q47 | typo | `versions` | `version` | 1.0 | not a typo: inflection changed (plural, tense); meaning mostly kept | |
| 85 | Q48 | uncertain | `modulated` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 86 | Q49 | uncertain | `joints` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 87 | Q50 | typo | `grayscale` | `grey-scale` | 0.8 | spelling variant; the user word changed | |
| 88 | Q50 | abbreviation | `CNN` | `convolutional neural network` | 1.0 | expansion appended; plausible in context | |
| 89 | Q51 | uncertain | `mixes` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 90 | Q52 | uncertain | `newer` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 91 | Q53 | uncertain | `older` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 92 | Q54 | typo | `evals` | `fvals` | 1.0 | WRONG: technical term changed | |
| 93 | Q55 | uncertain | `plots` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 94 | Q55 | typo | `students` | `student` | 1.0 | not a typo: inflection changed (plural, tense); meaning mostly kept | |
| 95 | Q55 | uncertain | `watch` | – | 0.0 | left unchanged (no clear closest word); logged only | |
| 96 | Q55 | uncertain | `crazy` | – | 0.0 | left unchanged (no clear closest word); logged only | |

## What worked and what did not

**Worked:**

- deterministic, idempotent and fast;
- the protected names and numbers stayed untouched;
- the expansions read as plausible in context;
- the baseline reproduced exactly;
- the evaluation runs unchanged with `--verified-only` after review.

**Did not:**

- **The typo rule is unsafe on clean text.** Plurals and inflections are missing from its vocabulary, so it rewrites
  valid words.
- **The expansions showed no hit@5 gain** on this set: +0.000 for the blend, +0.055 [−0.018, +0.127] for the stacked
  ranker.
- **The typo recovery was not significant.**

**Suggested before any rerun.** This is a proposal, not done here, because tuning on these 55 queries would make them
useless for evaluation:

- **Typo rule:**
  - never replace a word that equals a vocabulary word after removing common suffixes (-s, -es, -ed, -ing, -er);
  - add a general English word list;
  - never change technical abbreviations such as `evals`;
  - or switch the typo rule to log-only.
- **Expansions:** review the glossary in `glossary_review.md`. GP is ambiguous (genetic programming or Gaussian process).
- **New data:** evaluate on new held-out human queries, never the 60 test queries.

## Honest limits

- **The 55 development queries are the selection set,** and they are small: one query moves hit@5 by 0.018.
- **Test 2 is synthetic.**
- **The glossary drafter is not blind to the development set.** It was drafted without opening the query file, but the
  drafter had seen some development queries in earlier work.
- **The changes listed in Test 3 have not had a human review yet.**

## Verification

- **Frozen hashes:** `v24/preflight.txt`, `v24/midflight.txt` and `v24/postflight.txt` each show 20/20 OK and 19/19 OK.
- **Changed files:** `git diff --stat 539bd3f` shows only new files under `v24/`.
- **Existing tests:** the suite gives 87 passed and 1 skipped, the same as before. The module's own unit tests: 15
  passed.
- **App:** it launches in gallery mode, unchanged.
- **LFS:** `git check-attr filter` is `unspecified` (not lfs) for every new file.
- **Reproduce** (the pinned live environment, `app/requirements-live.txt` plus CPU torch, which the frozen code needs):
  `python v24/run_step1_eval.py` (Phase 1), or `python v24/run_step1_eval.py --verified-only` (Phase 2).
