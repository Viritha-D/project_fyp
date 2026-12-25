# Human-written question set (Step 3): protocol and tools

## Purpose

Every result so far comes from:

- paper-derived queries (template-like and formal);
- the 55 development queries, which are now spent for normalisation decisions;
- the 60 independent-test queries, which stay sealed and untouched.

The **human question set** gives a second, separate test on fresh questions written by people outside the project. It
decides whether anything from v2.4 (for example, query understanding) can be adopted into the app. Nothing here calls
the recommender.

## Protocol

1. **Collect.** 15 to 20 outside contributors who have not seen the system write questions (aim for about 150 after
   cleaning). Each question records `{code, question, kind, benchmarks, sure, source}`:
   - `code`: a unique ID;
   - `kind`: for example applied, theory or unusual;
   - `benchmarks`: the contributor's own answer;
   - `sure`: how sure they are;
   - `source`: the contributor code, not a name.
2. **Convert outside the repository.**
   - Responses arrive as **CSV from Google Forms**. Convert them to a **`.json` list outside the repository** before
     use.
   - **Never commit a `.csv`.** `main`'s `.gitattributes` sends `*.csv` to Git LFS.
   - Do not commit personal data. Use contributor codes only.
3. **Clean** with `clean_questions.py`. It removes malformed rows, questions under 8 words, questions that name a
   benchmark, exact duplicates and near-duplicates (token-set Jaccard ≥ 0.8). It logs every removal with its reason.
   Review the log; `--keep-names` overrides a wrongly matched name.
4. **Label.** Two labellers assign the gold benchmark families independently. A third resolves their disagreements.
   Report the agreement before resolution.
5. **Lock** the labelled set with `lock_set.py`, which records its SHA-256 in a dated note. Commit the note. The set
   itself may stay outside the repository if it holds anything sensitive.
6. **Split once** with `split_set.py`: about 50 development and 100 sealed, stratified by `kind`, seed 42. The script
   refuses to run without the lock note, or if the file changed since it was locked.
7. **Use the parts.** Pre-register the evaluation before any run.
   - **The development part** may be used for checks.
   - **The sealed part is run exactly once,** after the method is frozen.
8. **Report** the result as a **second, separate test** with its uncertainty range (95% intervals), next to the
   existing results and never pooled with them. Small sets give wide intervals. **Never describe a result as "high
   accuracy".**

## Tools (standard library only; none calls the recommender, a model or the network)

| file | what it does |
|---|---|
| `clean_questions.py` | cleaning (rules and thresholds in its docstring); writes the cleaned list and a removal log, and refuses to overwrite |
| `lock_set.py` | SHA-256 of a file and a dated lock note; refuses to overwrite an existing note |
| `split_set.py` | stratified development/sealed split with a fixed seed; writes the ID lists; refuses without a valid lock and refuses to overwrite. **Do not run it until the real set is locked.** |

The tests in `v24/tests/test_human_questions.py` use only synthetic questions, clearly labelled FAKE.
