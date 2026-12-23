# Amendment 1 to Step 2 (`STEP2_CRITERIA.md`)

| | |
|---|---|
| date | 2026-12-22 |
| committed | before any code of this amendment, and before any API call (none has been made in Step 2) |

## What changes

**1. The provider for Part 4 is the Gemini API**, through Google's REST `generateContent` endpoint, instead of the
Anthropic Messages API. The reason is that the key available for this project is a Google key.

- The Anthropic client stays in the code.
- The provider is selected with `EVOLVE_LLM_PROVIDER` (`gemini` or `anthropic`). It has **no default**, and the
  evaluation refuses to run without it.

**2. Exactly one model is used for Part 4.**

- Its name comes from `EVOLVE_LLM_MODEL`, which the owner sets. **There is no default:** the evaluation and the Gemini
  client refuse to run without it.
- The model is fixed before any result is seen. It is the value of `EVOLVE_LLM_MODEL` when the first real call is made.
- The provider and the model name are recorded in every result file.

**3. Gemini client details.**

- **Key:** read only from `EVOLVE_LLM_KEY` and sent only in the `x-goog-api-key` header, never in the URL.
- **Generation settings:** temperature 0, and JSON response mode (`responseMimeType: application/json`).
- **Shared with the existing client:** the same timeout (30 s), up to 3 retries with exponential backoff on 429, 5xx
  and connection errors, and the same rate limiter (default 10 requests per minute).
- **No leaks:** error messages and any logs never contain the key or the request headers.

**4. Cache key.** It is the SHA-256 of (provider, model, prompt version, query). Responses from different providers or
models can therefore never be mixed.

**5. Temperature note.** On Gemini, `temperature: 0` is sent, as Step 2 originally asked. Section 3 of the criteria
(which omits temperature) still applies to the Anthropic client only.

## What does not change

These are all exactly as committed in `STEP2_CRITERIA.md` (`62ba0e4`):

- the output schema;
- the validation rules (including the stricter evidence check recorded in `STEP2_NOTE.md`);
- the show-back;
- the fallback;
- the evaluation design: data, subsets, seeds, typo injection, harness and metrics (a)–(d);
- the cost control: plan first, real calls only with `--go` after the owner's go-ahead, and a stop at a 5% error rate;
- the decision rule;
- the rule that adoption into the app waits for Step 3.

## Addendum (2026-12-23): the Part 4 model, fixed before any generation result

**Model: `gemini-2.5-flash-lite`, provider `gemini`.**

The owner asked the assistant to choose a Gemini model available on the free tier. The model was chosen before any
generation call. The only call so far was a read-only listing of the models the key can use.

**Why this model:**

- **Stable, pinned name.** It is not a preview and not a `-latest` alias, so it cannot change during the run.
- **Free-tier quota.** The flash-lite tier has the largest free-tier daily request quota. That covers the 735 planned
  evaluation calls plus 30 review-pack calls. The current quota could not be checked through the API, so this is
  **unverified**.
- **No thinking by default.** It returns plain JSON.

The model is set for the run as `EVOLVE_LLM_MODEL=gemini-2.5-flash-lite`, and recorded in every result and cache
file. Nothing else in this amendment or in `STEP2_CRITERIA.md` changes.

## Addendum 2 (2026-12-23): the model changes to `gemini-3.5-flash-lite`, still before any generation result

**What happened.** The first `--go` attempt with `gemini-2.5-flash-lite` produced no generation result: no response
was cached and no result file was written. The API answered 404, saying the model "is no longer available to new
users" and recommending `gemini-3.5-flash-lite`. The run was stopped.

**The model is now `gemini-3.5-flash-lite`**, provider `gemini`.

- **Same reasoning as the first addendum:** a stable, pinned flash-lite model, not a preview or `-latest` alias, chosen
  at the owner's request for the free tier.
- **Probe before choosing:** one trivial request ("Reply with the JSON {\"ok\": true}", unrelated to any evaluation
  query) confirmed that it works with JSON mode and returns no thinking parts.
- **Fixed now**, still before any generation result on evaluation data, and recorded in every result and cache file.

**Calls made so far.** One model listing; one 404 diagnostic on the old model; one trivial probe on the new model; and
the stopped first attempt, which cached nothing. None of these touched evaluation queries in a way that produced a
result.
