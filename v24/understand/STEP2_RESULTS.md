# v2.4 Step 2, Part 4 results: query understanding on paper-derived queries

| | |
|---|---|
| provider / model | `gemini` / `gemini-3.5-flash-lite` (Amendment 1 with addenda 1–2) |
| prompt | `understand-v1` |
| bootstrap | 10,000 resamples, seed 42 |
| raw results | `v24/results_step2_paper.json` |
| failure log | `v24/understand/failures_run2.jsonl` (query hashes and reasons only) |
| cache | 765 responses in `v24/understand/cache/` (735 evaluation responses plus 30 review-pack responses) |

**Data:** clean paper-derived out-of-fold queries, with a fixed random subset of 200 per seed (seeds 42 and 43). The
Step 1b training-only harness reproduced the recorded blend top 5s for 200/200 queries on both seeds. The 55
development queries and the 60 test queries were not used.

## Decision (pre-registered in `STEP2_CRITERIA.md` section 5)

| rule | result |
|---|---|
| (a) the blend's hit@5 recovery has an interval excluding zero on **both** seeds | **FAILED**: seed 42 +0.030 [+0.000, +0.065] (lower bound exactly 0, not above it); seed 43 +0.025 [−0.005, +0.055] |
| (b) no meaningful harm (every blend interval reaches 0 or above) | met |
| (c) 0 unsupported fields after validation | met: 0 on both seeds |
| (d) all fallbacks work | met: every failure fell back, with no unhandled error |
| **adopt-candidate** | **NO** |

**The module is not an adopt-candidate.** Adoption into the app would also have waited for the fresh human-question
test (Step 3) in any case.

## (a) Typo recovery (SYNTHETIC typos)

| seed | system | hit@5 clean | clean + understanding | typo | typo + understanding | (a) recovered hit@5 [95%] | drop from typos [95%] |
|---|---|---|---|---|---|---|---|
| 42 | blend | 0.190 | 0.200 | 0.170 | 0.200 | **+0.030 [+0.000, +0.065]** | +0.020 [-0.015, +0.055] |
| 42 | stacked | 0.360 | 0.360 | 0.340 | 0.350 | +0.010 [-0.020, +0.040] | +0.020 [-0.010, +0.050] |
| 43 | blend | 0.200 | 0.210 | 0.160 | 0.185 | **+0.025 [-0.005, +0.055]** | +0.040 [+0.015, +0.070] |
| 43 | stacked | 0.315 | 0.310 | 0.300 | 0.300 | +0.000 [-0.030, +0.025] | +0.015 [-0.010, +0.040] |

**Reading.**

- **The drop is small.** Synthetic typos cost the blend 0.020 (seed 42) and 0.040 (seed 43) hit@5, about 4–8 queries
  out of 200.
- **Understanding won back 0.030 and 0.025**, roughly all of the drop.
- **The intervals don't exclude zero at this sample size,** so recovery is not shown.

## (b) Harm: clean + understanding minus clean baseline

| seed | system | hit@1 | hit@5 | MRR |
|---|---|---|---|---|
| 42 | blend | +0.000 [+0.000, +0.000] | +0.010 [+0.000, +0.025] | +0.003 [+0.000, +0.007] |
| 42 | stacked | +0.000 [+0.000, +0.000] | +0.000 [-0.015, +0.015] | +0.000 [-0.003, +0.003] |
| 43 | blend | +0.010 [+0.000, +0.025] | +0.010 [+0.000, +0.025] | +0.009 [+0.000, +0.021] |
| 43 | stacked | +0.000 [+0.000, +0.000] | -0.005 [-0.025, +0.010] | +0.001 [-0.003, +0.004] |

**No harm is shown for the blend.** Every interval includes 0 or lies above it, and the point estimates are 0 to
+0.010.

## (c) Faithfulness

| seed | understood | fallbacks | fields accepted | fields rejected by validator | unsupported after validation |
|---|---|---|---|---|---|
| 42 | 394 / 400 | 6 | 2597 | 221 | **0** |
| 43 | 395 / 400 | 5 | 2661 | 212 | **0** |

**Every field and item the model filled was checked against the query.**

- The validator rejected about 8% of them, mostly values outside the closed vocabularies.
- **None of the accepted fields was unsupported.**
- The evidence check proves only that a quote exists, not that it supports the value. That is what `review_pack.md`
  is for.

## (d) Fallbacks and the error rate

| run | calls | failures | error rate |
|---|---|---|---|
| run 1 (`STEP2_RUN_1.md`) | 498 | 25 (9 malformed responses, 16 client failures) | 5.02%: stopped by the 5% rule |
| final (Amendment 2 accounting) | 800 responses used (253 new calls, the rest from the cache) | 11, all malformed responses | **1.375%** |

- **Run 1's 16 client failures all succeeded on retry.** Their original kinds remain unknown.
- **The 11 failures** were 9 replayed from run 1 plus 2 new: a mangled `technical_terms` key (a leading space, or a
  partly Cyrillic name) or invalid JSON. Every one fell back to the glossary-only normaliser.

## Review pack

`review_pack.md` now holds real show-backs for all 30 vague probes (30 of 30 understood). **It is for the owner and
teammates to judge for invented specifics. The assistant has not judged it.**

## Honest notes

- **Two amendments came after the criteria:**
  - **Amendment 1:** the provider changed to Gemini, and the model was fixed before any result (addendum 2 replaced
    a model that returns 404).
  - **Amendment 2:** the error accounting was fixed after run 1 stopped.
- **Unchanged:** the decision rule and the 5% threshold.
- **Repeatability:** the Gemini calls used temperature 0, but outputs are reproducible only from the committed cache.
- **Paper-derived queries are template-like and formal,** and the typos are synthetic. Real users' typo rate and
  phrasing may differ. Step 3 (fresh human-written questions) remains the test that matters for adoption.
