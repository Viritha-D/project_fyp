# v2.4 Step 2 note: query understanding and show-back

## Status

| part | state |
|---|---|
| 0, housekeeping | **done**: `glossary_review.md` regenerated for the glossary-only module. `glossary.json` is unchanged and still holds 35 protect rows, now inert; they are listed in commit `5244022` and in the review table. |
| 1, criteria | **done**: `STEP2_CRITERIA.md`, committed before any code and before any API call (`62ba0e4`) |
| 2, module | **done**: `v24/understand/`, standard library only, with a `urllib` client. Default OFF and not imported by `app.py`. |
| 3, offline tests | **done**: 33 understanding tests, all passing with no network. The module tests total 75 with the 42 normaliser tests. The existing suite is unchanged. |
| 4, evaluation | **waiting**: `EVOLVE_LLM_KEY` was not set, so no API call was made |

**Part 4 plan** (`python v24/run_step2_eval.py`, which plans only and calls nothing):

- **Planned calls:** 735 unique queries, from 200 clean and 200 typo queries per seed, seeds 42 and 43 (the two seeds'
  subsets overlap). That is **735 API calls**.
- **Time:** about **74 minutes** at the default 10 requests per minute, more if retries are needed.
- **To run it after the go-ahead:** set `EVOLVE_LLM_KEY` (and optionally `EVOLVE_LLM_MODEL`), then run
  `python v24/run_step2_eval.py --go`.
- **Cache:** responses are cached under `v24/understand/cache/`.
- **Stop rule:** the run stops if the error rate passes 5%.

**Review pack.** `review_pack.md` holds 30 vague probes. It is **pending**: without a key, every probe shows the
fallback. Regenerate it with a key before judging (`python v24/understand/make_review_pack.py --cache`).

## Adoption

The module is not adopted.

- **Even if Part 4 meets all four pre-registered rules** (a: recovery on both seeds; b: no meaningful harm; c: 0
  unsupported fields; d: fallbacks work), it stays an adopt-**candidate** only.
- **Adoption into the app waits for the fresh human-question test (Step 3).** The 55 development queries are spent,
  and the 60 independent-test queries are never used.
- **The review pack must also be judged by people,** for invented specifics.

## Deviations from the request or the criteria, decided before any API call

1. **No temperature is sent.** The request asked for temperature 0, but the current Messages API version
   (`2026-10-21`) rejects sampling parameters on every model. Repeatability comes from the response cache instead.
2. **The evidence check is stricter than criteria rule 2.** Evidence that quotes instruction-like text (schema key
   names, "ignore … instructions", "system prompt") is rejected, so a query cannot fill a field by telling the model
   what to put there. This only rejects more.
3. **Structured output is an opt-in flag** (`EVOLVE_LLM_STRUCTURED=1`), **untested.** Its request shape could not be
   checked without a key. By default the client relies on the prompt plus the strict validator.
4. **A refusal is a failure, not a retry.** A refusal (or any non-final stop) falls back to the glossary-only
   normaliser. The provider's server-side refusal fallback is not used, to keep the client provider-agnostic.
5. **Default model.** It is `claude-opus-5-6` when `EVOLVE_LLM_MODEL` is unset. That model requires 30-day data
   retention on the provider's side; set `EVOLVE_LLM_MODEL` if that does not suit your data policy.

## Not verified

- **No real API call was made.** The real client was tested only against a fake HTTP opener, which exercised the
  request shape, every failure path, the retries and the rate limiter. Whether the model follows the schema, how often
  the validator rejects fields, and whether any recovery or harm appears are all unknown until Part 4 runs.
- **The evidence check proves a quote exists, not that it supports the value.** Human review of the review pack covers
  this.

## Amendment 1 (2026-12-22): provider changed to Gemini

See `AMENDMENT_1.md`.

- **Provider:** Part 4 uses the Gemini API (`GeminiClient`, `urllib`), because the available key is a Google key. The
  provider is chosen with `EVOLVE_LLM_PROVIDER` (`gemini` or `anthropic`), with **no default**.
- **Model:** exactly one, from `EVOLVE_LLM_MODEL`, with **no default**. The evaluation refuses `--go` without it.
- **Recording:** the provider and model are recorded in every result and cache file.
- **Unchanged:** the schema, the validation rules, the evaluation design and the decision rule.

Deviations 1 and 5 above apply to the Anthropic client only. Gemini is sent `temperature: 0`, and has no default model.

**Gemini client tests:** 22 offline tests with a fake opener. They cover success, a bad JSON body, bad model JSON,
rate limits with and without recovery, timeouts, a missing key, a missing or invalid model, blocked and incomplete
responses, provider selection and the cache key. They also check that the key goes in the header, not the URL or the
body, and that it never appears in any exception or result.

**Not verified:** no real Gemini call has been made. The request and response shapes follow Google's public REST
`generateContent` format, but they are untested against the live service.

## Part 4 completed (2026-12-25)

See `STEP2_RESULTS.md`.

| rule | result |
|---|---|
| (a) recovery on both seeds | failed: seed 42 lower bound exactly 0; seed 43 interval includes 0 |
| (b) no meaningful harm | met |
| (c) 0 unsupported fields | met |
| (d) fallbacks work | met |

**Not an adopt-candidate.** The final error rate was 1.375% (11 / 800); run 1 stopped at 5.02%.

The review pack now has real outputs and awaits human judging.
