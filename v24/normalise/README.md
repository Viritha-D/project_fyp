# v24/normalise: glossary-driven query normaliser (experimental, default OFF)

Appends expansions (abbreviations, everyday phrases, UK→US spellings) to a query from the reviewed glossary files in
this folder. It never rewrites the user's words. `app.py` does not import it. Background: `v24/STEP1C_NOTE.md`; review
and results: `review/APPLY_RESULT.md`.

## Which glossary rows are used

Each row in `glossary.json`, `variants.json` and `ambiguous.json` has a `status` set by the two human reviews:
`verified`, `draft` (the reviewers did not agree) or `rejected`.

| call | verified rows | draft rows | rejected rows |
|---|---|---|---|
| `normalise(query)` (the default) | used | **not used** | never used |
| `normalise(query, include_draft=True)` | used | used | never used |

- The default changed on 2027-01-01. Before, `normalise(query)` also used draft rows, and only `verified_only=True`
  skipped them.
- The older keyword still works with its old meaning: `verified_only=True` is the default, and `verified_only=False`
  is `include_draft=True`. `include_draft=True` with `verified_only=True` raises `ValueError`. Pass both as keywords:
  a positional second argument now means `include_draft`.
- Callers that pass `verified_only` explicitly behave exactly as before. This includes the glossary fallback in
  `v24/understand/core.py`, whose own default is `verified_only=False`, so it still uses draft rows. It was not changed.
- Evaluation scripts `v24/run_step1_eval.py` and `v24/run_step1c_eval.py`: verified rows by default; `--include-draft`
  adds draft rows; `--verified-only` is still accepted and means the default.
- Matching and output for each mode are unchanged. The module version string stays `v2.4-normalise-0.3`. The code
  hashes after this change are in `RULE_SHA256_1d.txt`.
