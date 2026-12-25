# Step 2 closed: query understanding and show-back

Closed on 2026-12-25 on `v2.4-dev`. The full numbers are in `STEP2_REPORT.md` and `STEP2_RESULTS.md`.

## Outcome under the pre-registered rule (`STEP2_CRITERIA.md`, section 5)

| rule | result |
|---|---|
| (a) typo recovery: the blend's hit@5 interval above 0 on both seeds | **missed on both seeds.** Seed 42: +0.030 [+0.000, +0.065]; seed 43: +0.025 [−0.005, +0.055]. |
| (b) no meaningful harm on clean queries | met. No harm was shown. |
| (c) 0 unsupported fields after validation | met: 0 on both seeds |
| (d) fallbacks work | met. The final error rate was 1.375% (11 of 800), and every failure fell back. |

**The module is NOT an adopt-candidate.**

## The evaluation queries are spent

- **The 400 paper-derived evaluation queries are spent** for this module: the 200-per-seed subsets of seeds 42 and 43,
  clean and typo'd.
- **No re-run on them is allowed,** and neither is any prompt change, model change or validator change evaluated on
  them.
- **A changed module needs new evaluation data** and new pre-registered criteria.
- **The cached responses stay committed** as the record of this run.

## Review pack

`review_pack.md` holds real show-backs for 30 vague probes. **It is pending human judging. The assistant has not
judged it.** The judging sheet (`review_judging_sheet.md`) and the tally script (`tally_review.py`) are ready for the
owner and teammates.

## State of the module

- **Default OFF.** `v24/understand/` is not imported by `app.py` or by anything the Streamlit app reads, and the app is
  unchanged.
- **Unchanged:** v2.3, every frozen file and everything under `retrieval_v2/`.
- **What adoption would need:** a new pre-registered evaluation on fresh, human-written questions (Step 3), plus the
  human judgement of the review pack.
