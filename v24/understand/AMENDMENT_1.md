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
