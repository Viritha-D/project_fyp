# Human questions: lock note for `questions_v1.json`

**Locked:** 2027-01-01 at 05:59:06 UTC, with `v24/human_questions/lock_set.py`. The lock record is `questions_v1.json.lock.json`, next to the file.

## What was locked

- **File:** `v24/human_questions/questions_v1.json`, 100 questions (Q001 to Q100), 39,036 bytes.
- **Fields:** each item has exactly three fields: `question_id`, `question` and `kind`.
- **Left out:** contributor codes, timestamps, benchmark suggestions, "how sure" and "where my answer comes from" answers. These stay in a private mapping file outside the repository.
- **SHA-256 of `questions_v1.json`:** `25b4aaa160d8989d460f4e15c5c658683b0ec373c226d848e8bc756824d5d4ff`
- **Made from:** the form's original responses CSV (102 responses), kept outside the repository.
- **SHA-256 of that CSV:** `aac1b85dd4f3714e0f586d731ff4fbea220181bbd27c8fa20b2e49a8046f5730`

## How it was made

The set was made by `v24/human_questions/prepare_form_set.py` with `--questions-v1`. The script:

- dropped the form's test row;
- normalised contributor codes;
- removed one exact duplicate;
- numbered the questions in submission order.

Rerunning the script on the same CSV reproduces, byte for byte, the seven files of the cleaned set kept outside the repository. What was removed and normalised is recorded in `COLLECTION_NOTE.md`.

## What the set is and is not

- **Questions only:** there are no labels (no gold benchmarks or families). There is no development/sealed split, and `split_set.py` has not been run.
- **Which lock:** the workflow in the README locks a labelled set. This lock is of the unlabelled questions. A labelled set, when made, gets its own lock.
- **No system output:** no EvOLve, normaliser or query-understanding output exists for these questions, and none of those has been run on them.
- **Not verified:** authorship, and whether an AI assistant helped write a question. The form did not ask about AI assistance (see `COLLECTION_NOTE.md`). Neither was the contributors' non-team status.
