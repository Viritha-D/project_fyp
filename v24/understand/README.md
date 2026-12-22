# v24/understand: query understanding and show-back (experimental, default OFF)

This step reads a user's problem description and does three things:

- it extracts what the user **stated**, in a closed schema, where every filled field carries a quote from the user's
  own text;
- it shows that back as "what I understood";
- it appends validated technical terms and suggested spellings to the retrieval text.

The user's text is never rewritten.

**It is not connected to the app.** `app.py` and the Streamlit app do not import it, and v2.3 is unchanged.

The design and evaluation are pre-registered in `STEP2_CRITERIA.md`.

## Privacy

> **When this is enabled, the user's query text is sent to a third-party LLM provider** (Google's Gemini API or the
> Anthropic Messages API, as chosen with `EVOLVE_LLM_PROVIDER`) over HTTPS. Do not enable it where queries may contain personal or confidential information, unless
> that is acceptable under your data policy and the provider's terms. With it off (the default), nothing leaves the
> machine.

- **No logging.** The module does not log queries.
- **The cache is opt-in.** It writes query text and model responses to disk only when a `cache_dir` is passed
  explicitly. Only the evaluation script does that, under `v24/understand/cache/`.
- **The API key is never written anywhere.** It is read from the environment at call time and sent only in the
  request header. Never commit a key.

## Enabling it (local experiments only)

| variable | meaning |
|---|---|
| `EVOLVE_LLM_PROVIDER` | `gemini` or `anthropic`. **No default** (Amendment 1). |
| `EVOLVE_LLM_KEY` | API key. Required; with no key, every call falls back. Gemini sends it only in the `x-goog-api-key` header, never in the URL. |
| `EVOLVE_LLM_MODEL` | Model ID. **No default for Gemini or for the Part 4 evaluation.** The Anthropic client alone falls back to `claude-opus-5-6`. |
| `EVOLVE_LLM_BASE_URL` | API base URL. Defaults to the provider's public endpoint. |
| `EVOLVE_LLM_RPM` | Rate limit in requests per minute. Defaults to 10. |
| `EVOLVE_LLM_STRUCTURED=1` | Opt-in: also sends `output_config.format` (JSON schema). **Not tested here, because no key was available.** |

```python
import sys; sys.path.insert(0, 'v24')
from understand import understand, make_client          # provider from EVOLVE_LLM_PROVIDER
r = understand("my GA keeps getting stuck on bumpy functions", make_client())
print(r['showback']); print(r['retrieval_text'])
```

**Temperature.** Gemini is sent `temperature: 0`, with JSON response mode. The Anthropic client sends no temperature,
because the current API version (`2026-10-21`) rejects sampling parameters on every model. Repeatability in evaluation
also comes from the response cache, which is keyed by provider, model, prompt version and query.

## Safety and fallback behaviour

- **The query is untrusted data.** The system prompt says so, and the query is wrapped in `<query>` tags with `<` and
  `>` escaped.
- **Model output goes through `schema.validate`** before anything is used:
  - **Whole response rejected:** wrong keys, non-JSON, or over 8,000 characters. The result falls back.
  - **Field downgraded to unknown:** the value is outside the closed vocabulary, or the evidence is not a quote from
    the query.
  - **Evidence quoting instruction-like text** (schema key names, "ignore … instructions") is also rejected.
- **Independent re-check.** After validation, an independent check counts unsupported fields, and that count must be
  0. This is asserted in code.
- **Fallback.** On any failure, the result is the Step 1c glossary-only normaliser, with status
  `understanding unavailable` and the reason. Failures are: no key, timeout, rate limit or HTTP error after 3 retries
  with backoff, refusal, an incomplete response, a bad body, and a schema violation.

**What the evidence check cannot prove.** A quote can be in the query without supporting the value; for example, the
quote "functions" for `problem_type: continuous`. That is why every filled field is shown as "(suggested)", and why
`review_pack.md` exists for human judging.

## Files

| file | role |
|---|---|
| `schema.py` | closed schema, validator, independent re-check |
| `prompt.py` | system prompt, query wrapping, `PROMPT_VERSION` |
| `clients.py` | `MockClient`, `GeminiClient` and `AnthropicMessagesClient` (urllib), `make_client`, `RateLimiter`, `ClientError` |
| `core.py` | `understand()`, `retrieval_text()`, `showback()` |
| `make_review_pack.py` | writes `review_pack.md` (30 vague probes and their show-back) |
| `../run_step2_eval.py` | Part 4 evaluation (plans first; real calls only with `--go`) |
| `../tests/test_understand.py`, `../tests/test_gemini_client.py` | offline tests, no network |
