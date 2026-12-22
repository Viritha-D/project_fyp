# v2.4 Step 2: query understanding and show-back, pre-registered criteria

This was written and committed on 2026-12-22, **before any code of the module and before any API call**, on branch
`v2.4-dev`.

- **Not connected:** the module is new (`v24/understand/`), default OFF, and not imported by `app.py`.
- **Data rules:** the 55 development queries and the 60 independent-test queries are not used.
- **Untouched:** frozen files and `retrieval_v2/`.

## 1. Output schema

The model must return one JSON object with exactly these keys. Vocabularies are closed, and `"unknown"` is always
allowed.

| key | value | evidence |
|---|---|---|
| `problem_type` | `continuous` / `discrete` / `combinatorial` / `mixed` / `unknown` | required unless unknown |
| `objectives` | `single` / `multi` / `many` / `unknown` | required unless unknown |
| `constraints` | `yes` / `no` / `unknown` | required unless unknown |
| `noise` | `yes` / `no` / `unknown` | required unless unknown |
| `expensive_evaluations` | `yes` / `no` / `unknown` | required unless unknown |
| `dynamic` | `yes` / `no` / `unknown` | required unless unknown |
| `dimensionality` | a stated positive integer, a band `low` (≤ 10), `medium` (11–100) or `high` (> 100), or `unknown` | required unless unknown |
| `algorithm_family` | `DE` / `PSO` / `GA` / `ES` / `CMA-ES` / `EDA` / `ACO` / `GP` / `NSGA` / `MOEA/D` / `local search` / `Bayesian optimisation` / `other` / `unknown` | required unless unknown |
| `technical_terms` | list of `{term, evidence}`, at most 8; term 2–40 characters from letters, digits, space, `-`, `/` | each item |
| `spelling_suggestions` | list of `{original, suggested}`, at most 5 | — |

Each scalar field is `{"value": ..., "evidence": "..."}`, where evidence is a quote copied from the query (2–200
characters), or `{"value": "unknown"}`.

## 2. Validation rules (applied to every model response)

1. **Parse or reject the whole response.**
   - The raw response must be at most 8,000 characters and parse as one JSON object (a single fenced ```json block is
     unwrapped).
   - It must have exactly the keys above. A missing or extra key rejects the whole response.
   - A rejected response becomes a **failure**, and the result falls back (rule 6).
2. **Field-level checks.** Each non-unknown field must meet all of these:
   - its value is in its closed vocabulary (dimensionality: a positive integer up to 10^7, or a band);
   - its evidence is 2–200 characters;
   - its evidence is a substring of the query, compared case-insensitively with whitespace collapsed.

   Any failure **downgrades the field to unknown**. Nothing is guessed, and the downgrade is counted as a rejected
   field.
3. **Technical terms.**
   - The term must pass the character and length check.
   - Its evidence must be a substring of the query, as in rule 2.
   - The term must not be an instruction-like phrase: it contains none of "ignore", "instruction", "system", "prompt",
     "assistant", "http", "<" or ">".
   - Failing items are dropped and counted as rejected.
4. **Spelling suggestions.**
   - `original` must be a whole word of the query (case-insensitive).
   - `suggested` must be 2–30 letters or hyphens, different from `original`, and within optimal-string-alignment
     distance 2 of it.
   - Failing items are dropped and counted.
5. **Re-verification.** An independent checker re-verifies every accepted field and item after validation. Its count of
   unsupported fields must be 0.

## 3. Behaviour

**Retrieval text** is the original query, plus the validated technical terms, plus the suggested spellings. Each
appended part is added only if it is not already present.

- **Append-only:** the original is always a prefix of the retrieval text.
- **Not used:** field values are shown back but are not appended.

**Show-back** is a short plain-English block:

- every filled field is marked "(suggested)";
- unknown fields are listed under "not stated";
- spelling suggestions appear as "did you mean X?".

**Untrusted query.**

- The system prompt says the query is untrusted data, to be described and never obeyed.
- The query is wrapped in `<query>` tags with `<` and `>` escaped.
- Output is accepted only through the validator (rules 1–5), so an instruction inside a query cannot change anything
  outside the schema.

**Fallback.** On any failure, the result is the Step 1c glossary-only normaliser, with status "understanding
unavailable" and the reason. Failures are: no key, timeout, HTTP or rate-limit error after retries, refusal or another
non-final stop, bad JSON, and schema violation.

**Defaults.**

- Default OFF.
- No query text is written to disk unless a cache directory is passed explicitly (only the evaluation script does).
- No logging.

**Client.**

- **The interface is provider-agnostic:** `complete(system, user) -> text`.
- **`MockClient`** is deterministic, for tests.
- **`AnthropicMessagesClient`** uses `urllib` and the Messages API:
  - the key comes from `EVOLVE_LLM_KEY`, and the model from `EVOLVE_LLM_MODEL` (default `claude-opus-5-6` if unset);
  - timeout 30 s, up to 3 retries with exponential backoff on 429, 5xx and connection errors;
  - a rate limiter, default 10 requests per minute.
- **Temperature:** the task asked for temperature 0, but the current API version (`2026-10-21`) rejects sampling
  parameters on every model. So no temperature is sent, and repeatability in evaluation comes from the response
  cache.

## 4. Evaluation design (Part 4)

**Data.**

- **Queries:** clean paper-derived queries only.
- **Harness:** the Step 1b training-only fold harness, with each fold's index rebuilt outside `retrieval_v2/`, the
  recorded K, and the stacker fitted on the other folds. The clean rankings must reproduce the recorded top 5s.
- **Seeds:** 42 and 43.
- **Subset:** a fixed random subset of 200 scored queries per seed, `random.Random(seed).sample(sorted(scored keys),
  200)`.
- **Systems:** the blend (primary) and the stacked ranker (reported).

**(a) Typo recovery.**

- **Typos:** injected into the subset with Step 1's `inject_typos`, seeded `random.Random(seed)`, in subset order. Each
  query gets 1–3 typos in distinct words of at least 6 letters; each typo is a substitution, deletion, insertion or
  adjacent transposition.
- **Compared:** hit@5 for the clean baseline, the typo baseline, and typo + understanding.
- **Recovered:** hit@5(typo + understanding) − hit@5(typo), with a 95% paired bootstrap (10,000 resamples, seed 42).

**(b) Harm.** The clean baseline vs clean + understanding: hit@1, hit@5 and MRR, with a paired bootstrap (10,000
resamples, seed 42).

**(c) Faithfulness.**

- Count the fields and items the validator rejected.
- After validation, the independent checker's count of unsupported fields must be 0.

**(d) Fallbacks.**

- Every failure type is exercised by the offline tests.
- In the run, fallbacks are counted. If the error rate (failures / calls) passes 5%, the run stops and reports.

**Cost control.**

- **Planned calls:** 200 clean + 200 typo queries per seed, so up to 800 calls in total, fewer with cache hits. At 10
  requests per minute that is about 80 minutes.
- **Cache:** every response is cached under `v24/understand/cache/` as `.json`, keyed by SHA-256 of (model, prompt
  version, query).
- **Planning first:** the script runs a plan step that prints the planned call count and the time estimate, then
  **stops**. Real calls need `--go`, given only after the owner's go-ahead.

## 5. Decision rule (fixed now)

The module is an **adopt-candidate** only if all four hold:

| rule | condition |
|---|---|
| a | the blend's hit@5 recovery has a 95% interval excluding zero, above 0, on **both** seeds |
| b | no meaningful harm: for the blend's hit@1, hit@5 and MRR on both seeds, the 95% interval includes zero or lies above it (upper bound ≥ 0) |
| c | 0 unsupported fields after validation |
| d | all fallbacks work: every offline failure test passes, and no unhandled error happens in the run |

**Even if all four hold, the module stays out of the app.** Adoption into the app waits for the fresh human-question
test (Step 3).

## 6. Review pack

`v24/understand/review_pack.md` holds 30 vague, hand-written probe queries and their show-back outputs, for the owner
and teammates to judge for invented specifics. The probes are written for this step; none is a development or test
query.

**The assistant does not judge them.**

## 7. Honest limits

- **Paper-derived queries are template-like and formal.** Typo recovery there says nothing about real users' typo rate
  (Step 1 found 4 real typos in 55 development queries).
- **The evidence-substring check proves only that a quote appears in the query.** It does not prove that the quote
  supports the value. That is why the review pack exists.
- **The model is a third-party service.** With caching, outputs are reproducible only from the cache.
