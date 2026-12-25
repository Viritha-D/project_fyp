# v2.4 Step 2, Part 4: full report (for the owner's review)

This report was written from the committed result files only: `v24/results_step2_paper.json`, `v24/understand/failures_run2.jsonl`, `v24/understand/STEP2_RUN_1.md` and the committed response cache. No API call was made, no retrieval was run, and nothing was re-run to write it.

**One derived table.** The rejection reasons per seed come from re-applying the frozen validator to the committed cache. Their totals equal the results file exactly.

**All numbers here are exploratory.** The glossary is still unverified.

## Setup

| item | value |
|---|---|
| provider / model | `gemini` / `gemini-3.5-flash-lite` |
| prompt version | `understand-v1` |
| data | clean paper-derived out-of-fold queries; a fixed random subset of 200 per seed (seeds 42 and 43); synthetic typos (1–3 per query, Step 1 method) |
| harness | Step 1b training-only fold indexes; reproduced the recorded blend top 5s for 200/200 queries on both seeds |
| bootstrap | paired, 10,000 resamples, seed 42 |
| not used | the 55 development queries and the 60 independent-test queries |

**Pre-registration and amendments in force:**

| document | commit | what it fixes |
|---|---|---|
| `STEP2_CRITERIA.md` | `62ba0e4` | schema, validation, evaluation design, decision rule |
| `AMENDMENT_1.md` | `4aafd1e` | provider Anthropic → Gemini; one model from `EVOLVE_LLM_MODEL`, with no default |
| addendum 1 | `49f0895` | model `gemini-2.5-flash-lite`, fixed before any result; it then returned 404 for new users |
| addendum 2 | `401ebd1` | model `gemini-3.5-flash-lite`, still before any generation result |
| `AMENDMENT_2.md` | `af103e3` | consistent error accounting, failure log, partial results; threshold and decision rule unchanged |

## Seed 42

### Recovery (synthetic typos)

| system | hit@5 clean baseline | hit@5 typo baseline | hit@5 typo + understanding | recovered (typo + understanding − typo) [95%] | drop (clean − typo) [95%] |
|---|---|---|---|---|---|
| blend | 0.190 | 0.170 | 0.200 | +0.030 [+0.000, +0.065] | +0.020 [-0.015, +0.055] |
| stacked | 0.360 | 0.340 | 0.350 | +0.010 [-0.020, +0.040] | +0.020 [-0.010, +0.050] |

**Pre-registered rule (a):** the blend's recovered hit@5 interval must lie entirely above 0. **NOT MET** on this seed (lower bound +0.000).

### Harm on clean queries (clean + understanding − clean)

| system | hit@1 [95%] | hit@5 [95%] | MRR [95%] |
|---|---|---|---|
| blend | +0.000 [+0.000, +0.000] | +0.010 [+0.000, +0.025] | +0.003 [+0.000, +0.007] |
| stacked | +0.000 [+0.000, +0.000] | +0.000 [-0.015, +0.015] | +0.000 [-0.003, +0.003] |

**Pre-registered rule (b):** every blend interval reaches 0 or above. **MET** on this seed.

### Faithfulness (400 responses: 200 clean + 200 typo)

| item | count |
|---|---|
| responses understood (valid schema) | 394 |
| responses rejected as a whole (schema failure → fallback) | 6 (not JSON: 2, keys differ from the schema: 4) |
| fields and items before validation (accepted + rejected, valid responses) | 2818 |
| rejected by the validator | 221 |
| accepted | 2597 |
| **unsupported after validation** | **0** |

**Rejected by reason** (derived from the committed cache; the totals match the results file):

| reason | count |
|---|---|
| value outside the closed vocabulary | 172 |
| term fails the character/length check | 19 |
| evidence is not a quote from the query | 17 |
| original is not a word of the query | 9 |
| instruction-like term | 3 |
| suggestion fails the word/distance check | 1 |

## Seed 43

### Recovery (synthetic typos)

| system | hit@5 clean baseline | hit@5 typo baseline | hit@5 typo + understanding | recovered (typo + understanding − typo) [95%] | drop (clean − typo) [95%] |
|---|---|---|---|---|---|
| blend | 0.200 | 0.160 | 0.185 | +0.025 [-0.005, +0.055] | +0.040 [+0.015, +0.070] |
| stacked | 0.315 | 0.300 | 0.300 | +0.000 [-0.030, +0.025] | +0.015 [-0.010, +0.040] |

**Pre-registered rule (a):** the blend's recovered hit@5 interval must lie entirely above 0. **NOT MET** on this seed (lower bound -0.005).

### Harm on clean queries (clean + understanding − clean)

| system | hit@1 [95%] | hit@5 [95%] | MRR [95%] |
|---|---|---|---|
| blend | +0.010 [+0.000, +0.025] | +0.010 [+0.000, +0.025] | +0.009 [+0.000, +0.021] |
| stacked | +0.000 [+0.000, +0.000] | -0.005 [-0.025, +0.010] | +0.001 [-0.003, +0.004] |

**Pre-registered rule (b):** every blend interval reaches 0 or above. **MET** on this seed.

### Faithfulness (400 responses: 200 clean + 200 typo)

| item | count |
|---|---|
| responses understood (valid schema) | 395 |
| responses rejected as a whole (schema failure → fallback) | 5 (keys differ from the schema: 4, not JSON: 1) |
| fields and items before validation (accepted + rejected, valid responses) | 2873 |
| rejected by the validator | 212 |
| accepted | 2661 |
| **unsupported after validation** | **0** |

**Rejected by reason** (derived from the committed cache; the totals match the results file):

| reason | count |
|---|---|
| value outside the closed vocabulary | 166 |
| term fails the character/length check | 22 |
| evidence is not a quote from the query | 11 |
| suggestion fails the word/distance check | 6 |
| original is not a word of the query | 6 |
| instruction-like term | 1 |

## Failures and the error rate

| item | run 1 (`STEP2_RUN_1.md`, stopped) | final (run 2, Amendment 2 accounting) |
|---|---|---|
| calls | 498 (all new API calls) | 800 responses used: 253 new API calls, 547 from the cache |
| failures | 25 | **11** |
| error rate | 5.02% (passed 5%, so the run stopped) | **1.375%** (11 of 800) |
| by type | 9 schema failures; 16 client failures (no response; type not recorded) | 11 schema failures, 0 client failures |
| by HTTP status | not recorded in run 1 | none: no HTTP error in run 2 |

**Final failures by kind** (from `results_step2_paper.json`):

| failure | count |
|---|---|
| invalid response (not JSON: Expecting ':' delimiter) | 3 |
| invalid response (keys differ from the schema: missing ['technical_terms'], extra [' technical_terms']) | 3 |
| invalid response (keys differ from the schema: missing [], extra [' технический_ terms ']) | 1 |
| invalid response (keys differ from the schema: missing [], extra [' технический_термины']) | 1 |
| invalid response (keys differ from the schema: missing [], extra [' технический_terms']) | 2 |
| invalid response (keys differ from the schema: missing [], extra [' технічних_terms']) | 1 |

**Retries.** The client retries up to 3 times with backoff on 429, 5xx and connection errors. Individual retry attempts were not logged, so the number of retries is **not recorded**.

**Run 1's client failures.** All 16 got a valid or schema-checked response when requested again in run 2. Their original HTTP statuses are unknown.

## Decision (pre-registered, `STEP2_CRITERIA.md` section 5)

| rule | result |
|---|---|
| (a) blend hit@5 recovery above 0 on both seeds | **NOT MET**: seed 42 +0.030 [+0.000, +0.065]; seed 43 +0.025 [-0.005, +0.055] |
| (b) no meaningful harm | met on both seeds |
| (c) 0 unsupported fields after validation | met: 0 and 0 |
| (d) all fallbacks work | met: every failure fell back, with no unhandled error |
| **adopt-candidate** | **NO** |

## All Step 2 commits (Part 0 to the end of Part 4)

| commit | subject | author | committer |
|---|---|---|---|
| `5244022` | v24 2: regenerate glossary_review.md for the glossary-only module (protect rows relabelled inert) | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `62ba0e4` | v24 2: pre-registered criteria for query understanding and show-back (before any code or API call) | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `de66717` | v24 2: closed output schema, span validator and untrusted-query prompt | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `3e1e72c` | v24 2: provider-agnostic clients (MockClient; urllib Messages client with timeout, retry/backoff, rate limiter) | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `06b4d12` | v24 2: understand() with show-back, append-only retrieval text and glossary-only fallback | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `8d07da2` | v24 2: offline tests (schema, span validation, vague queries, injection, every fallback, append-only, cache) | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `2ed748a` | v24 2: README with privacy note (query text goes to a third-party provider when enabled) | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `95dbd38` | v24 2: review pack generator and 30 vague probes (pending: no API key, all show the fallback) | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `dbea507` | v24 2: Part 4 evaluation script (plan only by default; real calls only with --go) | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `683cd56` | v24 2: midway frozen hash check | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `fe89aa3` | v24 2: note (Parts 0-3 done; Part 4 waiting for an API key: 735 planned calls, about 74 min; adoption waits for Step 3) | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `2676dca` | v24 2: postflight frozen hash check | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `4aafd1e` | v24 2: Amendment 1 (provider Anthropic -> Gemini; one model from EVOLVE_LLM_MODEL, no default; schema, validation, evaluation and decision rule unchanged) | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `d8f518e` | v24 2: GeminiClient (urllib generateContent; key only in x-goog-api-key header; temperature 0; JSON mode) and make_client (EVOLVE_LLM_PROVIDER, no default) | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `e12219d` | v24 2: cache key = hash of (provider, model, prompt version, query); record provider and model in results | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `30cec7d` | v24 2: Gemini client tests with a fake opener (header not URL, key never in exception text) | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `56e2184` | v24 2: evaluation and review pack use make_client; --go refuses without provider and model | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `7fa14d2` | v24 2: README and note updated for Amendment 1 | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `d0ecfb1` | v24 2: postflight frozen hash check (Amendment 1) | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `49f0895` | v24 2: Amendment 1 addendum: Part 4 model fixed as gemini-2.5-flash-lite (owner asked for a free-tier choice), before any generation result | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `401ebd1` | v24 2: Amendment 1 addendum 2: model gemini-3.5-flash-lite (2.5-flash-lite returns 404 for new users), still before any generation result | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `df9a2a2` | v24 2: cache of 482 Gemini responses from Part 4 run 1 (gemini-3.5-flash-lite; no secrets) | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `4dce957` | v24 2: Part 4 run 1 stopped by the pre-registered 5% error rule (25/498); failure breakdown | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `af103e3` | v24 2: Amendment 2 (consistent error accounting, failure log, partial results) before resuming Part 4; threshold and decision rule unchanged | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `1893860` | v24 2: evaluation applies Amendment 2 (ErrorTracker with one denominator, failure log without query text, partial results per seed) | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `a3db4da` | v24 2: tests for the Amendment 2 error accounting | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `9c87a12` | v24 2: cache of the 253 new Part 4 responses and 30 review-pack responses (gemini-3.5-flash-lite; no secrets) | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `ad50e0b` | v24 2: Part 4 results (complete; error rate 11/800) and failure log (hashes and reasons only) | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `8b0d74a` | v24 2: review pack with real show-backs for 30 vague probes (for human judging) | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `f920875` | v24 2: Part 4 results write-up (rule a failed on both seeds: not an adopt-candidate; b, c, d met) | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |
| `e0892b1` | v24 2: postflight frozen hash check (Part 4) | Darshan07 <darshan2005rv@gmail.com> | Darshan07 <darshan2005rv@gmail.com> |

## Frozen-hash checks during Step 2

| file | FROZEN_HASHES.txt | FROZEN_HASHES_v23.txt |
|---|---|---|
| `v24/postflight_1c.txt` | 20/20 OK | 19/19 OK |
| `v24/understand/midflight_2.txt` | 20/20 OK | 19/19 OK |
| `v24/understand/postflight_2.txt` | 20/20 OK | 19/19 OK |
| `v24/understand/postflight_2a.txt` | 20/20 OK | 19/19 OK |
| `v24/understand/postflight_2b.txt` | 20/20 OK | 19/19 OK |

Each check printed exit status 0. No frozen file and nothing under `retrieval_v2/` changed during Step 2.
