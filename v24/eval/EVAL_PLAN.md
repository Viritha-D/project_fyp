# v2.4 evaluation plan (pre-registered, Step 1)

| | |
|---|---|
| **date** | 2027-01-02 |
| **committed** | before any Round 1 submission is opened, before any label exists and before any system is run on the new sets |
| **branch** | `v2.4-dev` |
| **status of the app** | unchanged. The rollback point is in `v24/ROLLBACK.md`. |

As of this commit, Darshan R has not opened any Round 1 submission.

The rules below are fixed by this commit. None of them may be changed after any new data has been opened.

## 1. Purpose and allowed claims

**Purpose.** To test once, on new team-written questions and formulas, whether the v2.4 features help, and to decide by
fixed rules whether to put them in the app.

**Allowed wording**, for example: "On a set of 200 team-written questions with typos, abbreviations, vague wording and
clear controls, module X changed family-level hit@5 by +a [low, high]."

**Not allowed:**
- "improves accuracy";
- "high accuracy";
- any claim about real users;
- any claim that an algorithm "won" or is "best".

## 2. The data

**Question set Q: 200 questions.**
- **Writers:** 50 questions each by Sanjesh (ids SN-001..SN-050), Adarsh (AP-001..AP-050), Viritha (VD-001..VD-050)
  and Ananth (AK-001..AK-050).
- **Four groups:**

  | group | content | about, per person |
  |---|---|---|
  | A | typos and everyday words | 12 |
  | B | abbreviations, jargon and UK spellings | 13 |
  | C | vague | 12 |
  | D | clear controls | 13 |

- **Recorded per row:** `kind` (Applied, Theory, Unusual) and `ai_used` (yes or no).

**Formula set F: 60 formulas.**
- 15 per person, with ids SN-F01.. and likewise AP-F01.., VD-F01.. and AK-F01...
- Of each person's 15, 12 are intended as supported (single-objective, continuous) and 3 as unsupported.

**Writers.**
- The writers are team members who know what the features do.
- The form's rules: each question is written by the writer themselves, is not run in the app, and is not discussed.
- This is recorded as a limitation (section 7).

**Excluded from this evaluation and never to be run:**
- the 60 independent test queries;
- the 55 development queries;
- the 400 spent Step 2 queries;
- the 100 locked human questions (`v24/human_questions/questions_v1.json`).

**Storage.**
- The raw sheets and exports stay outside the repository. Raw CSV files are never committed.
- The repository gets only `.json` files (questions, labels, split, manifest), with their SHA-256 values.

## 3. Labels (gold)

**Who labels each question.** Two teammates who did not write it label it independently:

| labeller | labels the questions of |
|---|---|
| Sanjesh | Viritha and Ananth |
| Adarsh | Sanjesh and Ananth |
| Viritha | Sanjesh and Adarsh |
| Ananth | Adarsh and Viritha |

**What a labeller records.** Either 1 to 3 `family_id`s from `families_browse.csv` (up to 5 for a vague question), or
"none", or "unsure". Plus a confidence.

**Gold sets:**
- **Primary gold:** the **union** of the families chosen by the two labellers.
- **Secondary (strict) gold:** the **intersection**.
- **No shared family:** if the two labellers share no family, the author picks which labeller's answer fits better
  (Round 3). The chosen labeller's set is then the gold in both versions. If the author cannot decide, the question is
  dropped.

**Dropped questions:**
- A question is also dropped if either labeller wrote "none" or "unsure".
- Dropped questions are counted, listed by group and reported.
- If more than 15% of the sealed questions are dropped, the result says so.

**Labeller agreement** is reported as:
- the share of questions where the two labellers share at least one family;
- the mean Jaccard overlap.

**Formula labels.**
- One teammate labels each person's formulas:

  | labeller | labels the formulas of |
  |---|---|
  | Sanjesh | Adarsh |
  | Adarsh | Viritha |
  | Viritha | Ananth |
  | Ananth | Sanjesh |

- The labeller picks the closest of the 17 reference families, or "none of the 17", or "cannot tell".

**Rules for all labels:**
- No labeller sees any system output.
- Labels are locked, with their SHA-256 recorded, before any system is run on the questions.

## 4. Split

**How the split is made.**
- It is made on question text and group only, before labels exist.
- It is random with the fixed seed **2027**, stratified by group and author: about **40% development, 60% sealed**.
- The split file and its hash are committed before labelling starts.

**What each part may be used for:**
- **Development set:** may be used to debug code. It may **not** be used to change any rule, threshold or setting in
  this plan.
- **Sealed set:** run once per configuration, after the configuration is frozen and hashed.

**Formulas are not split.** The whole formula set F is run once, after the formula module's configuration is frozen.

## 5. Configurations and metrics

**Configurations:**

| | configuration |
|---|---|
| **C0**, baseline | `retrieval_v2/recommend_v23.py` `recommend_v23(query, k=5)`, with no v24 module |
| **C1** | C0 with the glossary normaliser in its default (verified-only) mode |
| **C2** | C0 with the query-understanding module (LLM, closed vocabulary, show-back, glossary fallback on failure). The key is taken only from the environment secret `EVOLVE_LLM_KEY`. |

- No other combinations are tested.
- If both C1 and C2 pass their rules, the app uses only the one with the larger paired hit@5 gain on its targeted
  sealed subset, not both together.

**Metrics:**
- A hit is judged at the family level, as in v2.3: a question is a hit at k if any of the top-k families is in its gold
  set.
- **Primary metric:** hit@5. **Secondary:** hit@1 and MRR.

**Statistics:**
- Per-question paired differences against C0.
- Paired bootstrap: 10,000 resamples, seed 42, 95% percentile interval.
- Also reported: the strict-gold version, and each group separately.

**Subsets:**
- **Targeted:** for C1, groups A and B of the sealed set; for C2, groups A, B and C.
- **Control:** group D.

**How runs are made:**
- No run may write to `selflearn/store/learned.jsonl` or to any repository file.
- Runs use the ranking function directly (not `live.recommend`), offline, with the audit wrapper
  (`v24/normalise/review/run_offline_audited.py`) for anything that loads models.
- The LLM call for C2 is the only allowed network call. Its failures fall back, and count as the baseline result for
  that question (intention to treat).

**Number of runs.** One run per configuration on the sealed set. A rerun is allowed only after an infrastructure crash;
it is logged, and no setting changes.

## 6. Decision rules (fixed now)

### Text modules (C1 and C2), each judged on its own sealed run

- **(a) Benefit.** On its targeted sealed subset, the 95% interval of the hit@5 difference has a lower bound > 0, **and**
  the point estimate is at least +0.03.
- **(b) No harm.** On the sealed controls (group D):
  - the hit@5 difference point estimate is at least −0.03;
  - the interval's lower bound is not below −0.10.

  This is a coarse check, because D is small.
- **(c) Safety (C2 only).**
  - The error rate is at most 3%.
  - Every failure falls back.
  - There are 0 unsupported fields after validation.
- **(d) Show-back honesty (C2 only).**
  - A random sample of 40 sealed targeted show-backs (seed 42) is judged by two people who did not write those questions.
  - The question put to each judge: "states something the query did not say: yes or no".
  - A show-back counts as flagged if either judge flags it.
  - The flagged share must be at most 10% as a point estimate.
  - Every flagged item is listed.
  - If only one judge is available, the report says so and keeps the same limit.

**Adoption.** A module is adopted for the app only if (a), (b), (c) and (d), where they apply, all hold. Otherwise it is
not adopted, and the result is reported as it is.

### Formula module (Step 5A), run once on F

- **(e) Safety.** Every formula labelled as intended-unsupported is rejected with the fixed message, and no code runs.
  The rejected count is reported.
- **(f) Usefulness.** Among formulas labelled with one of the 17 families:
  - the top-3 match rate has a point estimate of at least 60%;
  - its Wilson 95% lower bound is above 30%. Chance for top-3 of 17 is 17.6%.

  Also reported: top-1, the parse-rejection rate on supported formulas, and how many formulas were labelled "none of
  the 17".
- **(g) Wording.** The app may say "nearest landscape features". It must never say the function "is" a family.

**Adoption.** The formula module is adopted only if (e) and (f) hold.

### Display features (hints, and the family-to-algorithms view)

- No accuracy metric applies. The report gives how often each would appear for the sealed questions' top-5 families.
- The usefulness test is a small human task. Its protocol and thresholds are committed as `v24/eval/STEP6_CRITERIA.md`
  before any participant is recruited.
- The algorithm view may never show winners or "best". It may only say "reported in N papers".
- Until that test passes, these features stay off.

## 7. Limitations to state in any report

- The writers and labellers are team members.
- The questions are written by people who know the features.
- The sealed set is about 120 questions, so only large effects can be detected.
- The gold labels come from two people.
- The union gold is lenient.
- Conclusions apply to this set only.

## 8. After the result

- Apply the rules mechanically.
- Write the result, update `v24/STATUS.md` and the evidence summary, and report negative results as negative.
- If nothing passes, the app stays as it is.
- App integration (Step 10) happens only for adopted modules, on a separate branch off `v2.4-dev`, never `main`.
