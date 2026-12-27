# Review-pack judging result (v24 Step 2): one judge

| | |
|---|---|
| judge ID | DR |
| judge | Human judge (Darshan R). Decisions made by the judge personally; ChatGPT was used only to format the table. One judge only. |
| sheet | `review_judging_DR.md` (this folder) |
| probes | the 30 vague probes of `../review_pack.md` (show-backs from `gemini-3.5-flash-lite`, prompt `understand-v1`) |

**Question asked:** does the output state anything that is not in the query? (Yes = invented specific.)

## Result

| item | value |
|---|---|
| probes judged | 30 |
| Yes (invented specific) | 4 |
| No | 26 |
| Yes rate | **4/30 = 13.33%**, 95% Wilson interval **5.31% to 29.68%** |

**How this was computed.** `../tally_review.py` was run unchanged on `review_judging_DR.md`. It accepts a single sheet
and reported 30 answered, 4 yes, and the Wilson interval above.

**Agreement and kappa: not available.** With one judge there is no second rating to compare.

## The four flagged probes

| # | query | field | judge's reason |
|---|---|---|---|
| 21 | i made a new evolutionary thing | Algorithm family | GA is more specific than "evolutionary"; the query does not explicitly mention a genetic algorithm |
| 24 | graph problems? | Problem type | graph problems do not necessarily imply combinatorial problems |
| 25 | binary choices, yes or no decisions | Problem type | binary choices do not necessarily establish a combinatorial problem type |
| 27 | black box, no gradients | Technical terms | "no gradients" does not explicitly establish the broader derivative-free classification |

**These four sit alongside 0 unsupported fields in Part 4.** All four show-backs passed the automated validator, which
checks only that each value comes from the closed vocabulary and is backed by a quote from the query. The judge found
that the value still goes beyond what the quote says. That is the gap this review was meant to measure.

## Limits

- **Small sample.** 30 probes give a wide interval: 5.31% to 29.68%.
- **Single judge.** The intended protocol (judge alone, then compare) was not completed.
- **No agreement statistic.** Agreement and kappa need two or more judges.
- **Probe order checked only by matching.** Before recording, the 30 probes were confirmed to be numbered 1 to 30 in the
  same order in `review_judging_sheet.md` and `review_pack.md`, with identical query and output text for each number.
  The four flagged probes were printed side by side with the judge's reasons for the owner to check. Nothing beyond
  that check was verified independently.
- **The probes are hand-written vague queries,** not a random sample of real user queries.

## Status

**This result is exploratory. It does not change the Step 2 decision:** the module is **not an adopt-candidate**
(`../STEP2_CLOSE.md`). It stays default OFF and unconnected to the app.
