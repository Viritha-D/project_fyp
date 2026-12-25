# Amendment 2 to Step 2: error accounting, failure logging and partial results (resuming Part 4)

| | |
|---|---|
| date | 2026-12-25 |
| committed | after Part 4 run 1 stopped (`STEP2_RUN_1.md`), before any code change of this amendment and before any new API call |

## Why

Run 1 stopped under the pre-registered 5% error rule: 25 failures in 498 calls. That exposed three defects in the
evaluation script, all in bookkeeping rather than in the rules being tested:

1. **Inconsistent denominator.** Failures counted cached responses that fail validation, but the call counter counted
   only new calls. A resumed run would stop at once on the 9 cached malformed responses, whatever the true error rate.
2. **Failure reasons were lost.** They were kept in memory only, so the kinds of run 1's 16 client failures (rate
   limit, server error or timeout) are unknown.
3. **No partial results.** Nothing was written when the run stopped. Seed 42's completed work produced no output.

## What changes

**1. Error accounting.**

- Every response used by the evaluation counts as one **call**, whether it came from the cache or from the API. Every
  call that ends in a fallback counts as one **failure**.
- The **error rate** is failures / calls over all calls so far.
- The **5% stop** applies once 20 or more calls have been made. **The threshold does not change.**

**2. Resuming and retries.**

- The resumed run reuses run 1's 482 cached responses as they are. **They are not re-requested**, so the 9 cached
  schema failures stay failures.
- Run 1's 16 client failures returned no response, so the resumed run requests those queries again. That is the
  ordinary first attempt in this run, with the same client: 3 retries with backoff, and the same limiter.

**3. Failure log.** Each failure is appended to `v24/understand/failures_run2.jsonl`. A line holds the seed, the
condition (clean or typo), the SHA-256 of the query, the failure reason and the UTC time. **It holds no query text and
no key.**

**4. Partial results.** After each seed finishes, its results are written to `v24/results_step2_paper.json`, with
`complete: false` until both seeds finish. On a stop, the file records the stop reason and the counts.

## What does not change

These are all as in `STEP2_CRITERIA.md` and Amendment 1 (with its two addenda):

- the schema and the validation rules;
- the provider and model (`gemini` / `gemini-3.5-flash-lite`) and the prompt version;
- the data, subsets, seeds, typo injection and harness;
- metrics (a)–(d);
- the decision rule, including that adoption into the app waits for Step 3;
- the 5% threshold itself.

## Honest note

**This amendment comes after a stopped run.** Its run-1 counts are reported unchanged in `STEP2_RUN_1.md`: 25 / 498 =
5.02%.

**The resumed run's error rate is computed over the final set of responses.** That set is run 1's cached responses
plus the new calls. A resumed run can therefore pass the 5% limit only if retrying run 1's 16 client failures lowers
the failure count.

**Both numbers will be reported side by side:** run 1's rate, and the final rate.
