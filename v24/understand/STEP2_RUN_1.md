# Step 2, Part 4: run 1 (2026-12-23), STOPPED by the pre-registered 5% error rule

| | |
|---|---|
| provider / model | `gemini` / `gemini-3.5-flash-lite` (Amendment 1, addendum 2) |
| prompt | `understand-v1` |
| rate | 10 requests per minute |
| planned calls | 735 |

**Outcome.** The run stopped after **498 calls with 25 failures (5.02%)**, passing the 5% limit. **No result file was
written, so the decision rule was not evaluated.** Seed 42's 400 understanding calls had finished, and seed 43's were
in progress.

## Failures

**9 schema failures.** These responses were cached and rejected by the validator, then fell back correctly.

| count | what the model returned |
|---|---|
| 7 | a mangled `technical_terms` key: 3 with a leading space; 4 with a partly Cyrillic name (`технічних_terms`, `технический_ terms`, `технический_термины`, `технический_terms`) |
| 2 | invalid JSON ("Expecting ':' delimiter") |

**16 client failures.** These calls returned no response (498 calls, 482 cached responses). Their kinds (rate limit,
server error or timeout) were not recorded: the script keeps failure reasons in memory and writes them only at the
end. That is a weakness of the script.

## Faithfulness on the 473 valid cached responses

**Fields accepted: 3,063; rejected: 260.**

| rejection reason | count |
|---|---|
| value outside the closed vocabulary | 198 |
| term fails the character/length check | 27 |
| evidence is not a quote from the query | 18 |
| spelling original is not a word of the query | 11 |
| instruction-like term | 3 |
| suggestion fails the word/distance check | 3 |

**Unsupported fields after validation: 0.**

## Preserved

- **Cache:** the 482 responses are kept under `v24/understand/cache/`, keyed by provider, model, prompt version and
  query, so a resumed run reuses them without new calls.
- **No secrets:** no key is stored there (scrub-checked).

## Not explained

The first launch attempt (with `gemini-2.5-flash-lite`, which returns 404 for new users) sat idle for several minutes
without reaching its own error stop. It was killed by hand. It cached nothing and wrote nothing.
