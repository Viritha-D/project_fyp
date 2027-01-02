# Rollback record for the EvOLve app (v24 Step 0)

Recorded 2027-01-02 (UTC) on `v2.4-dev`. The app was not changed in this step. The machine-readable copy is
`v24/rollback_manifest.json`.

## What the current app is

| | |
|---|---|
| **`main`** | `3ff62f5` (2026-10-28). **It contains no `app.py` and no app files**: 43 files of the early pipeline. It is an ancestor of `v2.4-dev`. |
| **App version** | The app lives only on `v2.4-dev`. The last commit that changed it is **`2456191`** (2026-11-15). `app.py` and every file the app reads are byte-identical at `2456191` and at `v2.4-dev` `749c0fb`, and so are the whole `app/`, `retrieval_v2/` and `selflearn/` directories. |
| **`v2.4-dev` HEAD when recorded** | `749c0fb` |
| **Python, Streamlit** | Python 3.13.18; Streamlit 1.67.0 (`requirements.txt` pins `streamlit==1.67.0`, `pandas==3.1.1`, `numpy==2.5.4`). The live ranking ran with sentence-transformers 6.2.0 and torch 2.15.0+cpu. |
| **Frozen hashes** | `retrieval_v2/evaluation/FROZEN_HASHES.txt` 20/20 OK and `FROZEN_HASHES_v23.txt` 19/19 OK, at the start, midway and end of this step. |

## Rollback tags

| tag | commit | what it is |
|---|---|---|
| `rollback-app-2456191` | `2456191` | the last commit that changed the app (the app version above) |
| `rollback-v24dev-pre-eval` | `749c0fb` | `v2.4-dev` before any v2.4 evaluation step |

Both are annotated tags (tagger Darshan07), created 2027-01-02. **They are local only: they are not on the remote**
(PUSH_TAGS = NO). They exist only in this clone until they are pushed with `git push origin <tagname>`.

`rollback-app-main-3ff62f5` was **not** created, because `main` has no app, so a tag there would restore no app.

## Files the app reads (SHA-256 at `2456191` = `749c0fb`)

None is in Git LFS, none is among the 27 locally modified CSVs, and no app file imports anything from `v24/`.

**Read at start-up in gallery (precomputed) mode.** This list was traced with an audit hook during a real launch, and
nothing was opened for writing.

| file | SHA-256 |
|---|---|
| `app.py` | `3c6f21ac21cbbc51672cd6c043135369e89cc8fff624776eb5a4e613e50fbbd4` |
| `app/streamlit_app.py` | `ad289fb7f9af81c3dbb0a76389e74aef0508d472d59f859354ed4f0d53660a84` |
| `app/core.py` | `277d6620143b15c66f2658bfb485b660f9aefb9e90e2415615f85db2d18990b4` |
| `app/site_data.json` | `97124f2f3ef0f4fd3848bf3aa98e382aba41e6ff5055bdbed18f07743fc9fc3b` |
| `app/gallery.json` | `dafc70fcef9b2b785540c0ce6365de0f0bc29ce78d194125bce51514d3cd43ea` |
| `app/demo_inputs.json` | `1979795e9b7df5204ecc6d074a7ddc6929fd34409f4ce8b956207d760c35bab0` |
| `retrieval_v2/evaluation/FROZEN_HASHES_v23.txt` | `a58b851a5dcf55a1bb375aaab8d252ae77b11cd141ec2f6128a73236611fb155` |
| `retrieval_v2/recommend_v23.py` | `48a52c2966e3c30fa6f5c11bea094f380329f8d4b331f0ea7023bbdde414a3fe` |

**Added by live-mode ranking.** This list was traced offline while ranking, and no test-query file was opened.

| file | SHA-256 |
|---|---|
| `app/live.py` | `007706b2defa2a82719a93827505411941a6e24807b125e3724643b4da0be665` |
| `entity_embeddings_v2.npy` | `05bc9a29d12e6ef2d893da6fb99db1625c2544c0e298a44deaa90363736bd0e1` |
| `entity_ids_order_v2.txt` | `11d341ef398cc03ed7118ebd9b71d07cf06acbfd5ee2029d03710519aaa02e59` |
| `entity_notes_v2.json` | `429353214edb0a9b4ec7e48bfd9779417bd066b8b4828de477b6c51dda353791` |
| `entity_to_family_v5.csv` | `fe97735e7cb3b205c0f8fbe71aabfcaf68b30009440be34dc685402101a39700` |
| `families_v5.json` | `0bc4dccb2aa69d638b8629637334750168e535a9fe6d147063ea6f5d26adc2d1` |
| `family_notes_v5.json` | `4a4c7ffa386e161d86bcc256dcb58765544acedfd146d672e49f05c13d34168b` |
| `paper_embeddings.npy` | `fe085978336570f51fa62b77713dfb28023ac5ddccb5389d572dc49d9e4c683c` |
| `paper_to_entity_map_v2.csv` | `abe4c16683529fb1a33c5aa3c94069f0aa8c1accee4521ca9fdc669c5159c73a` |
| `papers_master_with_matching_text_v2.csv` | `d044beaf46234641241c75dd6d66109809a9bf92a7b87ddab7e08c62c0c8b7af` |
| `problem_entities_enriched_v2.json` | `46e0f3d6d95e654151aee5783b165af7c211dbdabb89cf42e5a2c41f5ab2c6f2` |
| `retrieval_v2/config.json` | `91049e910e497ce940938d9e7915cfe350e66b9f2b7f70549fe9f15b509b2767` |
| `retrieval_v2/v21_model.json` | `693077aacaf6992b95072a6ca87a206fb39def398776ce8cb97904a439146aae` |
| `retrieval_v2/v22/v22_selection.json` | `4a0ddb56d1bc0acfd8746f77f6f5c30f0f9e1f52c3c97cddf649d9aa2a45543a` |

The live ranking also loads the two Hugging Face models named in `retrieval_v2/config.json`
(sentence-transformers/all-mpnet-base-v2 and cross-encoder/ms-marco-MiniLM-L-6-v2) from the local cache, which is
outside the repository.

## How to roll back (no history rewrite)

```bash
git fetch origin                                   # the tags are local only; in a fresh clone recreate them, or use the commit ids
git switch -c rollback-check rollback-app-2456191  # new local branch at the app version; nothing is rewritten
sha256sum app.py                                   # expect 3c6f21ac21cbbc51672cd6c043135369e89cc8fff624776eb5a4e613e50fbbd4
grep -v '^#' retrieval_v2/evaluation/FROZEN_HASHES_v23.txt | sha256sum -c --strict --quiet && echo frozen ok
env -u DEMO_MODE streamlit run app.py --server.headless true --server.port 8501 --server.address 127.0.0.1
```

A fresh clone doesn't have the tags, so use `git switch -c rollback-check 2456191` there.

**A separate checkout that leaves the current one untouched:**
`git worktree add --detach /tmp/evolve_rollback rollback-app-2456191`. Run the same launch inside it, then
`git worktree remove /tmp/evolve_rollback`. Set `GIT_LFS_SKIP_SMUDGE=1` for the `worktree add` so that no LFS download
is attempted; the app needs no LFS file.

**Going back to the deployed state:** deploy (or merge) that branch or commit. To undo a later change on `v2.4-dev`
without rewriting history, use `git revert <commit>`.

**A healthy launch looks like this:**
- `curl http://127.0.0.1:8501/_stcore/health` returns `ok`.
- The page shows "Gallery: precomputed examples", and all 6 items open with content.
- There are 0 exceptions on the page and in the log.
- The footer reads "Mode: precomputed", and `recommend_v23.py` sha256 `48a52c29…` "matches FROZEN_HASHES_v23.txt".

Binding to `127.0.0.1` matters: without it, Streamlit looks up its external URL at start-up (a connection to an outside
host). With it, the traced launch made 0 outbound connections.

## Results in this step

| check | result |
|---|---|
| **Smoke test at `749c0fb`, gallery mode** | health ok, 6 of 6 items, 0 exceptions |
| **Rollback drill** | temporary worktree `/tmp/evolve_rollback_drill` at `rollback-app-2456191`: `app.py` SHA-256 equals the recorded one; 22 of 22 app files match; launch health ok, 6 of 6 items, 0 exceptions; worktree removed; no repository file changed |
| **Regression baseline** | see the next section |

## Regression baseline (`v24/regression/`)

**The queries.** `regression_queries.json` holds 20 short queries written for this check. It is marked "regression
check only, never used for evaluation", and the queries are not from any evaluation set.

**The ranking function.** The queries were ranked with the function whose output the app's live search shows:
`retrieval_v2/recommend_v23.py` `recommend_v23(query, k=5)`, which `app/live.py` calls.
- It was called directly, because `live.recommend` also writes to `selflearn/store/learned.jsonl`, a repository file.
- The independent test is reported in `retrieval_v2/RESULTS.md`, so the app's test-query guard is inactive and reads
  no test query.
- No v24 module was imported.

**The runs.** Three separate offline processes ran under `v24/normalise/review/run_offline_audited.py`, with
`HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1`. The wrapper refused all network calls and logged every file opened.

**The result.** All three runs were byte-identical (SHA-256 `8a992d7d…`). `baseline_outputs_v23.json` is run 1,
unchanged: the top-5 family ids and scores per query. **With every v24 switch off, the app must reproduce this file
byte for byte.**

To rerun it, run the script below under the offline wrapper and compare the output with `cmp`. The runner stayed
outside the repository; it is reproduced here.

```python
import json, os, sys
ROOT = '<repository root>'
for p in ('retrieval_v2', 'retrieval_v2/evaluation', 'retrieval_v2/v22', 'app'):
    sys.path.insert(0, f'{ROOT}/{p}')
OUT = os.environ['REG_OUT']

def main():
    import core, recommend_v23
    actual, expected, ok = core.frozen_hash_status(); assert ok
    qs = json.load(open(f'{ROOT}/v24/regression/regression_queries.json', encoding='utf-8'))
    out = [{'id': q['id'], 'top5': [{'family_id': f['family_id'], 'score': f['probability']}
                                    for f in recommend_v23.recommend_v23(q['text'], k=5)['families']]}
           for q in qs['queries']]
    doc = {'function': 'retrieval_v2/recommend_v23.py recommend_v23(query, k=5)', 'recommend_v23_sha256': actual,
           'n_queries': len(out), 'results': out}
    open(OUT, 'w', encoding='utf-8').write(json.dumps(doc, indent=1, sort_keys=True) + '\n')
```

```bash
REG_OUT=/tmp/reg.json HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 \
  python v24/normalise/review/run_offline_audited.py path/to/run_regression.py
cmp /tmp/reg.json v24/regression/baseline_outputs_v23.json && echo "matches baseline"
```

The byte-for-byte comparison holds on this environment (the versions above, CPU). Other library versions or hardware
may change the last digits of the scores.
