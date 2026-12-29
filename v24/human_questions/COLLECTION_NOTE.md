# Human questions: collection note

Facts only. No question text is in this repository. The questions and a private mapping file are kept outside it.

## Collection

- **Form:** "EvOLve: your optimisation questions" (Google Form). Its responses were exported as one CSV.
- **Dates:** responses were submitted from 2026-12-25 to 2026-12-29 (timestamps in GMT+5:30).
- **Responses:** 102 rows in the export, including 1 test submission.
- **Contributors:** 15 distinct contributor codes after normalisation (C01–C07, C10, C12, C15–C20). The test row's code was "TEST".

## Removed

- **The test submission (1 row):** contributor code "TEST", submitted 2026-12-25, before the first contributor response.
- **Duplicates (1 row):** one exact duplicate, found by the duplicate rule of `v24/human_questions/clean_questions.py` (identical normalised text).
  - The two copies came from the same contributor (C01), 11 seconds apart.
  - The copies differ only in "Kind of question" (Applied, then Theory).
  - The earlier submission was kept.
- **Near duplicates:** none at the module's default threshold (Jaccard ≥ 0.8). The highest similarity between two kept questions is 0.40.
- **Filters not applied:** the module's benchmark-name filter and short-question filter were not applied.
  - The short-question filter (fewer than 8 words) would have removed only the test row.
  - The benchmark-name filter would have removed 23 questions. The names it matched were "evolutionary algorithm" (21 questions), "job shop scheduling" (1) and "large search space" (1), all names that appear in the repository's name lists.

**Result:** 102 responses in, 2 removed, 100 questions out, with opaque IDs Q001 to Q100 in submission order.

| Kind of question | Questions |
|---|---|
| Applied | 57 |
| Theory | 31 |
| Unusual | 12 |

## Normalised

- **Contributor codes:** 9 codes were normalised to "C" plus two digits, upper-case. Every change is logged in the private folder.
  - 7 were a lower-case "c01".
  - 2 had form links pasted after the code. In one of these, the links were followed by further codes (C08, C09, C10). Each was given its leading code (C07 and C17).
- **Questions and other answers:** not changed. In 53 questions the answer starts with a title line (and sometimes "Question:") before the question itself. These were kept as written.

## Where the answers come from, and authorship

- **Source field:** the form recorded the source of each answer only as "My own experience", "A paper I know" or "A guess". After cleaning, the counts are 34, 37 and 29.
- **AI assistance:** the form did **not** ask whether an AI assistant helped write a question, so AI assistance is not ruled out. Authorship was not verified.
- **Non-team status:** we did not verify that the contributors are not members of the team.
- **Other fields, after cleaning:**
  - Contributors suggested benchmarks for 52 of the 100 questions.
  - "How sure I am": Sure 66, Fairly sure 30, Unsure 4.

## Status

- **Deferred:** labelling, locking and splitting.
- **Not run:** EvOLve, the normaliser and the understanding module have not been run on these questions.
- **No system output** exists for them.
- **Unused:** the cleaned set is unlabelled, unlocked and unused.
