# v2.4 Step 1 discovery (read-only)

This was written on branch `v2.4-dev`, created from `539bd3f` (claude/magical-pascal-uxsxvk), on 2026-12-21. Nothing
here is a result.

## a) Entry points that return ranked families (called, never edited)

| system | call | returns |
|---|---|---|
| blend 0.5 (v2.3 product) | `retrieval_v2/recommend_v23.py`: `rank_batch_v23(queries)` | per query, the blended family ids (full v2 and stacked by weighted reciprocal rank, λ = 0.5, padded with hygiene popularity). This is the batched path used to score the final test. |
| stacked ranker (v2.1/v2.2) | `retrieval_v2/recommend_v21.py`: `rank_batch(queries)` | per query, `order`: the stacked family ids, padded with popularity |

- **Both are importable without editing anything.** Put `retrieval_v2`, `retrieval_v2/evaluation` and
  `retrieval_v2/v22` on `sys.path`, as `recommend_v23.py` does itself.
- **The single-query path** `recommend_v23.recommend_v23(query, k)`, used by the app, gives the same ranking. That was
  checked earlier on the 55 development queries: identical top 5.
- **Normalisation is applied before the call.** The evaluation passes the augmented text as the query string, so no
  frozen file changes.

## b) Repository data that holds vocabulary (files and sizes only)

| file | size | vocabulary it holds |
|---|---|---|
| `families_v5.json` | 1.6 MB | 2,173 family names and kinds |
| `retrieval_v2/evaluation/families_browse.csv` | 355 KB | family_id, family_name, family_kind, category, n_papers, note_first_sentence |
| `problem_entities_enriched_v2.json` | 3.5 MB | 3,199 entities: canonical names, benchmark-name aliases, descriptions |
| `entity_notes_v2.json` | 5.4 MB | per-entity notes |
| `family_notes_v5.json` | 4.8 MB | per-family notes |
| `papers_master_with_matching_text_v2.csv` | 9.9 MB | 11,342 records: Benchmark_Name, Dataset_Name, Problem_Context, Landscape_Characteristics, Modality, Separability, Dimensionality, Algorithm_Name, matching_text |
| `paper_index.csv` | 415 KB | 1,488 paper titles |
| `entity_to_family_v5.csv` | 399 KB | entity → family |
| `selflearn/extract.py` | 7.2 KB | curated keyword lists (multi-objective, constraint, modality and landscape words) |

## c) The 55 development queries, and how the metrics are computed

- **Queries and gold:** `retrieval_v2/evaluation/queries_v2.csv`, with columns query_id, query_text, gold_families
  (`;`-separated family ids), gold_family_names and notes. The writer's groups are in the `group` column of
  `results_queries_v2.csv`.
- **Metrics:** `retrieval_v2/evaluation/evaluate.py`, `per_query(ranked_ids, gold)` returns hit@1, hit@3, hit@5,
  recall@5 and MRR (reciprocal rank within the top 10). `retrieval_v2/v22/run_v22.py` (`metrics_rows`) applies it to the
  blend and stacked rankings of `queries_v2`. The evaluation imports `per_query` unchanged.
- **Saved baselines to reproduce:**
  - `results_queries_v2.csv`: stacked hit@5 = 27/55;
  - `retrieval_v2/v22/results_v22_queries_v2.csv`: blend 0.5 hit@5 = 33/55.
- **Bootstrap:** the existing helpers use 1,000 resamples. Step 1 needs a 10,000-resample paired bootstrap with seed
  42, so the evaluation script adds one (standard library only).

**Not read:** the 60 independent-test queries (`queries_t1`, `queries_t3_resolved`, `queries_t4`).

## Notes

- **Exposure to development queries.** The glossary is built without opening `queries_v2.csv`. But this assistant has
  already seen some development queries in earlier work: the six gallery queries Q01, Q11, Q21, Q31, Q41 and Q51, and
  fragments in earlier result tables. So the "drafted without the dev set" condition cannot be fully guaranteed for
  the drafter's memory. That is one reason every glossary entry starts as `draft` and needs human verification.
- **Status noise in this container.** 27 plain CSVs that fall under main's `*.csv filter=lfs` show as modified in
  `git status`. Their bytes are identical to HEAD. They are never staged.
