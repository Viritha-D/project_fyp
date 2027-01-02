"""
Write the labelling sheets (CSV, outside the repository; v24/eval/EVAL_PLAN.md section 3).

  questions: one sheet per labeller with the two assigned authors' questions mixed and shuffled (fixed seed).
             Columns: question_id, question, kind, family_ids, confidence, note (the last three blank).
             The group column is never written.
  formulas:  one sheet per labeller with the assigned author's formulas (shuffled, fixed seed).
             Columns: formula_id, formula, dimension, lower_bound, upper_bound, your_family, note.
  round3:    for questions where the two labellers share no family (and neither wrote none or unsure), one sheet per
             author with both labellers' answers; the author writes the chosen labeller's code or "cannot decide".

Usage:
  python v24/eval/tools/make_labelling_sheets.py questions --questions q_all.json --out-dir DIR
  python v24/eval/tools/make_labelling_sheets.py formulas --formulas f_all.json --out-dir DIR
  python v24/eval/tools/make_labelling_sheets.py round3 --questions q_all.json --sheets DIR --families families.csv \
      --out-dir DIR
"""
import argparse
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

R3_COLUMNS = ('question_id', 'question', 'labeller_1', 'families_1', 'labeller_2', 'families_2', 'choice', 'note')


def question_sheets(rows, out_dir, seed=C.SHEET_SEED):
    out, written = Path(out_dir), {}
    for i, lab in enumerate(C.AUTHORS):
        items = sorted((r for r in rows if r['author'] in C.Q_ASSIGN[lab]), key=lambda r: r['question_id'])
        random.Random(seed + i).shuffle(items)
        sheet = [{'question_id': r['question_id'], 'question': r['question'], 'kind': r['kind']} for r in items]
        p = out / f'labels_{lab}_{C.NAMES[lab]}_questions.csv'
        written[p.name] = C.write_csv(p, C.Q_SHEET_COLUMNS, sheet)
    return written


def formula_sheets(rows, out_dir, seed=C.SHEET_SEED):
    out, written = Path(out_dir), {}
    for i, lab in enumerate(C.AUTHORS):
        items = sorted((r for r in rows if r['author'] == C.F_ASSIGN[lab]), key=lambda r: r['formula_id'])
        random.Random(seed + 100 + i).shuffle(items)
        sheet = [{c: r.get(c, '') for c in C.F_SHEET_COLUMNS[:5]} for r in items]
        p = out / f'labels_{lab}_{C.NAMES[lab]}_formulas.csv'
        written[p.name] = C.write_csv(p, C.F_SHEET_COLUMNS, sheet)
    return written


def round3_sheets(rows, sheets_dir, families_path, out_dir):
    import compute_gold as G
    labels, errors = G.read_question_sheets(rows, sheets_dir, G.load_families(families_path))
    if errors:
        raise SystemExit(f'{len(errors)} labelling-sheet errors; fix them first (run compute_gold.py for the list)')
    names = G.family_names(families_path)
    need = G.no_overlap_cases(rows, labels)
    out, written = Path(out_dir), {}
    for author in C.AUTHORS:
        mine = [r for r in rows if r['author'] == author and r['question_id'] in need]
        if not mine:
            continue
        sheet = []
        for r in mine:
            (l1, s1), (l2, s2) = sorted(labels[r['question_id']].items())
            fmt = lambda s: '; '.join(f'{f} {names.get(f, "")}'.strip() for f in sorted(s))  # noqa: E731
            sheet.append({'question_id': r['question_id'], 'question': r['question'], 'labeller_1': l1,
                          'families_1': fmt(s1['families']), 'labeller_2': l2, 'families_2': fmt(s2['families'])})
        p = out / f'round3_{author}_{C.NAMES[author]}.csv'
        written[p.name] = C.write_csv(p, R3_COLUMNS, sheet)
    return written, sorted(need)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    q = sub.add_parser('questions')
    q.add_argument('--questions', required=True)
    q.add_argument('--out-dir', required=True)
    f = sub.add_parser('formulas')
    f.add_argument('--formulas', required=True)
    f.add_argument('--out-dir', required=True)
    r = sub.add_parser('round3')
    r.add_argument('--questions', required=True)
    r.add_argument('--sheets', required=True, help='directory with the filled question labelling sheets')
    r.add_argument('--families', required=True, help='families list (CSV with a family_id column)')
    r.add_argument('--out-dir', required=True)
    a = ap.parse_args(argv)
    if C.inside_repo(a.out_dir):
        raise SystemExit('labelling sheets are CSV files and stay outside the repository; choose another --out-dir')
    if a.cmd == 'questions':
        w = question_sheets(C.read_json(a.questions), a.out_dir)
    elif a.cmd == 'formulas':
        w = formula_sheets(C.read_json(a.formulas), a.out_dir)
    else:
        w, need = round3_sheets(C.read_json(a.questions), a.sheets, a.families, a.out_dir)
        print(f'{len(need)} questions need Round 3')
    for name, h in sorted(w.items()):
        print(f'{name}  sha256 {h}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
