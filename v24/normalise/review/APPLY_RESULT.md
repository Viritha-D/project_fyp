# Glossary review: result of applying the decisions

Date: 2026-12-29. Facts only. The plan was committed and pushed in `APPLY_PLAN.md` (commit `2e9215c`) before any glossary file changed.

## Statuses applied

The rule: both reviewers A gives `verified`; both R gives `rejected`; any other pair stays `draft`. There was no third reviewer.

| Status | Total | `glossary.json` | `variants.json` | `ambiguous.json` | As planned |
|---|---|---|---|---|---|
| `verified` | 134 | 90 | 38 | 6 | yes |
| `rejected` | 39 | 39 | 0 | 0 | yes |
| `draft` | 16 | 16 | 0 | 0 | yes |

- **Rejected rows:** the 35 inert protect rows (111 to 145) and four other rows: 40 (`BBO`), 60 (`two goals`), 88 (`jobs on machines`) and 89 (`machine scheduling`).
- **Draft rows:** 28, 39, 65, 66, 67, 70, 71, 72, 73, 79, 80, 81, 99, 104, 107 and 108.
- **What changed:** 173 rows changed status and the other 16 stayed `draft`. Only `status` values changed. No other field, row text, row order or row count changed, and this was checked field by field.
- **Not changed:** the module code (`core.py`, `__init__.py`), `RULE_SHA256_1c.txt`, `GLOSSARY_SHA256.txt`, and all earlier results and notes.

| File | Old SHA-256 | New SHA-256 (equal to the plan) |
|---|---|---|
| `glossary.json` | `7d77273cea71d265a0a64f16a0e9c194577dab250e142b98c4b8fd45b8085f9a` | `50a20fd5f4f985c71cbb6780080aade80ccc75c15530f5b838746872e20ef6b2` |
| `variants.json` | `a664ac2454c963bfffccbc11a989d5307e8bba852133467993861b2403a0aa79` | `8f34affb45b741ecdac5e4011daabba16e14df60865f17b3d015f5266a6829a2` |
| `ambiguous.json` | `1868765048a9fd118b5bccbdcd54f1e83cda019cb9c2464445578ec1d843c063` | `fb769c254b9b3fe2a78e8c627d6adc195b1ced710dc3a1c8053f488690691dda` |

## How the re-run was done

- **Commands:** `python v24/run_step1c_eval.py --verified-only` and `python v24/run_step1_eval.py --verified-only`. Each ran through a wrapper outside the repository, as the plan describes:
  - an audit hook recorded every file opened and would have stopped the run on any test-query file;
  - `rule_check` was replaced by a check of `core.py` and `__init__.py` against `RULE_SHA256_1c.txt`, and of the three JSON files against the planned hashes. Both checks passed.
- **What the runs read:**
  - the paper-derived queries, folds, candidates and earlier recorded rankings (Step 1c);
  - the 55 development queries, `queries_v2.csv`, with their recorded rankings (Step 1).
- **Test queries:** no file of the 60 test queries was opened by either run.
- **Network:**
  - The first attempt at each run let the embedding-model loader contact the Hugging Face Hub, to check the version of models that were already cached. That breaks the no-network rule.
  - The Step 1c attempt was stopped before it finished, and its output was not used.
  - Both runs were then repeated with `HF_HUB_OFFLINE=1` and an audit hook that refuses any socket connection. These offline runs are the results reported here.
  - The offline Step 1 result is identical to the first attempt's.
- **Result files:** written to new files and moved, unchanged, into this folder. Earlier results were not overwritten:
  - `results_step1c_paper_verified.json`
  - `results_step1_phase2.json`
- **No re-decisions:** no glossary row was edited, added or re-decided after the results.

## Paper-derived queries (Step 1c), compared with the earlier run

The earlier run is `v24/results_step1c_paper.json`: the same module version (`v2.4-normalise-0.3`), with every row draft and so used. Both runs reproduce the recorded baseline top-5 for every query (558 of 558 and 548 of 548).

**Applied changes and suggestions:**

| Seed | n | Applied changes | Queries changed | Phrase changes | Suggestions |
|---|---|---|---|---|---|
| 42 | 558 | 249 → 248 | 186 → 185 | 4 → 3 | 51 → 51 |
| 43 | 548 | 254 → 253 | 190 → 189 | 5 → 4 | 49 → 49 |

The only change that differs in each seed is one change from row 107 (`no gradient`, now draft), which is no longer applied.

**Harm** (normalised minus baseline, with the 95% bootstrap interval):

| Seed | System | Metric | Earlier | Verified-only |
|---|---|---|---|---|
| 42 | blend | hit@1 | −0.0018 [−0.0125, +0.0090] | −0.0018 [−0.0125, +0.0090] |
| 42 | blend | hit@5 | −0.0018 [−0.0108, +0.0072] | −0.0018 [−0.0108, +0.0072] |
| 42 | blend | MRR | −0.0024 [−0.0105, +0.0051] | −0.0024 [−0.0105, +0.0051] |
| 42 | stacked | hit@1 | +0.0018 [−0.0072, +0.0108] | +0.0018 [−0.0072, +0.0108] |
| 42 | stacked | hit@5 | +0.0018 [−0.0108, +0.0161] | +0.0018 [−0.0108, +0.0161] |
| 42 | stacked | MRR | +0.0008 [−0.0058, +0.0075] | +0.0008 [−0.0058, +0.0075] |
| 43 | blend | hit@1 | +0.0000 [−0.0109, +0.0109] | +0.0000 [−0.0109, +0.0109] |
| 43 | blend | hit@5 | +0.0018 [−0.0073, +0.0109] | +0.0018 [−0.0073, +0.0109] |
| 43 | blend | MRR | +0.0016 [−0.0060, +0.0092] | +0.0016 [−0.0060, +0.0092] |
| 43 | stacked | hit@1 | +0.0036 [−0.0055, +0.0128] | +0.0036 [−0.0055, +0.0128] |
| 43 | stacked | hit@5 | +0.0073 [−0.0073, +0.0219] | +0.0073 [−0.0073, +0.0219] |
| 43 | stacked | MRR | +0.0022 [−0.0043, +0.0085] | +0.0022 [−0.0043, +0.0085] |

Every metric and interval is identical, so the one change that was dropped did not alter any ranking metric.

## Development queries (Step 1), compared with the earlier run

The earlier development run, `v24/results_step1_phase1.json`, used module `v2.4-normalise-0.1`. That version still had the typo rule, which Step 1c removed. The two runs therefore differ in the module, not only in the statuses.

**Effect of the statuses alone, on text:** with module 0.3, the augmented text of all 55 development queries is identical in two settings:

- with the old files in default mode (every row draft and used);
- with the new files in verified-only mode.

In both settings 23 queries change and there are 29 applied changes. No rejected or draft row fires on any development query.

**Side by side with Phase 1** (110 entries used, module 0.1) and Phase 2 (90 verified entries, module 0.3):

| System | Metric | Baseline | Normalised, P1 → P2 | Diff [95% interval], P1 → P2 |
|---|---|---|---|---|
| blend | hit@1 | 0.382 | 0.418 → 0.455 | +0.036 [−0.055, +0.127] → +0.073 [+0.018, +0.145] |
| blend | hit@5 | 0.600 | 0.600 → 0.600 | +0.000 [−0.073, +0.073] → +0.000 [−0.055, +0.055] |
| blend | MRR | 0.468 | 0.495 → 0.520 | +0.027 [−0.046, +0.098] → +0.052 [+0.010, +0.102] |
| stacked | hit@1 | 0.200 | 0.236 → 0.218 | +0.036 [−0.036, +0.109] → +0.018 [−0.036, +0.091] |
| stacked | hit@5 | 0.491 | 0.545 → 0.564 | +0.055 [−0.018, +0.127] → +0.073 [+0.018, +0.145] |
| stacked | MRR | 0.336 | 0.368 → 0.358 | +0.031 [−0.016, +0.087] → +0.022 [−0.019, +0.074] |

**Other measures:**

- **Synthetic typo test:** typos restored exactly, 88 → 3 (seed 42) and 82 → 0 (seed 43). The module has had no typo rule since Step 1c.
- **Clean development queries (Test 3):** changes 96 → 29.
- **Baseline reproduction:** 55 of 55 in both runs.

## Effect of the 39 rejected and 16 draft rows

- **Rejected rows:** none of the 39 rejected rows produced a change in either query set, before or after.
- **Draft rows:** of the 16 draft rows, only row 107 (`no gradient`) appeared. It applied one change in each paper-query seed before, and none now. No ranking metric changed.
- **Development queries:** no draft row appears in any development query.

These numbers are from paper-derived and development queries. They are not an independent test. The 60 test queries were not used.

## Offline run record (added 2027-01-01)

### The first attempts, which were not used

| Attempt | Script | Time (UTC, 2026-12-29) | Outcome |
|---|---|---|---|
| 1 | `run_step1_eval.py --verified-only` | 08:11:52 to 08:14:33 | finished; its result is byte-identical to the offline run |
| 2 | `run_step1c_eval.py --verified-only` | 08:14:38 to about 08:23 | stopped by me before it finished; no output kept |

**Host contacted:** both attempts logged the warning "You are sending unauthenticated requests to the HF Hub". That means the Hugging Face Hub, `huggingface.co`.

**Purpose, as observed:** model version checks only. In the offline runs, the same loader logged the two requests it would otherwise have made, both metadata lookups for models already in the local cache:

- `https://huggingface.co/api/models/sentence-transformers/all-mpnet-base-v2`
- `https://huggingface.co/api/models/cross-encoder/ms-marco-MiniLM-L-6-v2`

In both offline runs it then used the cached version. The logs show nothing else that touched the network.

**Was query text sent? This cannot be confirmed from a guard record.** The first attempts ran before the socket guard was added, and nothing captured their network traffic. The logs are consistent with metadata lookups only: the embeddings and the cross-encoder are computed locally from cached weights. But that is what the library is expected to do, not something recorded for those attempts.

### The runs that were used

- **Offline settings:** `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1`, through an audit hook that refuses any socket connection and stops on any test-query file.
- **Outcome:** both runs finished.
- **What the guard shows:** it logs the files opened, not connection attempts. So it shows only that no connection error was raised, not a count of attempts. The loader's own messages show that offline mode stopped the Hub lookups before any connection.
- **Check of the committed wrapper:** `run_offline_audited.py` is committed alongside this note. On 2027-01-01 the development-query run was repeated with it, and the result was byte-identical to `results_step1_phase2.json`.

### Exact commands

Run from the repository root, with the project's Python environment:

```
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python v24/normalise/review/run_offline_audited.py v24/run_step1_eval.py --verified-only
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python v24/normalise/review/run_offline_audited.py v24/run_step1c_eval.py --verified-only
```

- **Why the wrapper is needed for Step 1c:** the plain command, `HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python v24/run_step1c_eval.py --verified-only`, now stops at its own `rule_check`. `RULE_SHA256_1c.txt` holds the glossary hashes from before the review statuses were set. The wrapper replaces only that check, as the plan describes.
- **Where output goes:** the scripts write `v24/results_step1_phase2.json` and `v24/results_step1c_paper_verified.json`. The committed copies are in this folder.
