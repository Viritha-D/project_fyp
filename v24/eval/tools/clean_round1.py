"""
Check the Round 1 sheets (exported as CSV, kept outside the repository) and write q_all.json / f_all.json plus a report
of every issue and a manifest of SHA-256 values. Nothing is dropped or changed: every row is kept exactly as written,
and every problem is reported for a person to decide (v24/eval/EVAL_PLAN.md section 2).

Question sheets: question_id, group, kind, question, ai_used
Formula sheets:  formula_id, formula, dimension, lower_bound, upper_bound, your_name_for_it, source, ai_used, intended

Usage:
  python v24/eval/tools/clean_round1.py --questions SN.csv AP.csv VD.csv AK.csv \
      [--formulas SN_F.csv AP_F.csv VD_F.csv AK_F.csv] --out-dir DIR
"""
import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

WORDS_MIN, WORDS_MAX = 5, 40


def _dups(items, key_fn, kind):
    """Exact and near duplicates (lower-cased, punctuation removed), within and across authors."""
    issues = []
    for label, fn in (('exact_duplicate', lambda t: t), ('near_duplicate', key_fn)):
        groups = defaultdict(list)
        for iid, text in items:
            if str(text).strip():
                groups[fn(text)].append(iid)
        for ids in groups.values():
            if len(ids) > 1:
                authors = {C.author_of(i) for i in ids}
                issues.append({'issue': label, 'kind': kind, 'ids': sorted(ids),
                               'scope': 'within author' if len(authors) == 1 else 'across authors'})
    exact = {tuple(i['ids']) for i in issues if i['issue'] == 'exact_duplicate'}
    return [i for i in issues if not (i['issue'] == 'near_duplicate' and tuple(i['ids']) in exact)]


def check_questions(paths):
    rows, issues = [], []
    for p in paths:
        cols, data = C.read_csv(p)
        missing = [c for c in C.Q_COLUMNS if c not in cols]
        extra = [c for c in cols if c not in C.Q_COLUMNS]
        if missing:
            issues.append({'issue': 'missing_columns', 'file': str(p), 'columns': missing})
        if extra:
            issues.append({'issue': 'extra_columns', 'file': str(p), 'columns': extra})
        for n, r in enumerate(data, 2):
            qid = r.get('question_id', '')
            where = {'file': str(p), 'line': n, 'question_id': qid}
            m = C.Q_ID.fullmatch(qid)
            if not m or not 1 <= int(m.group(2)) <= C.Q_PER_AUTHOR:
                issues.append({'issue': 'bad_id', **where})
            if r.get('group', '') not in C.GROUPS:
                issues.append({'issue': 'bad_group', 'value': r.get('group', ''), **where})
            if r.get('kind', '') not in C.KINDS:
                issues.append({'issue': 'bad_kind', 'value': r.get('kind', ''), **where})
            if r.get('ai_used', '') not in C.YES_NO:
                issues.append({'issue': 'bad_ai_used', 'value': r.get('ai_used', ''), **where})
            q = r.get('question', '')
            if not q.strip():
                issues.append({'issue': 'blank_question', **where})
            else:
                w = len(q.split())
                if not WORDS_MIN <= w <= WORDS_MAX:
                    issues.append({'issue': 'word_count_outside_5_to_40', 'words': w, **where})
            rows.append({'question_id': qid, 'author': C.author_of(qid), 'group': r.get('group', ''),
                         'kind': r.get('kind', ''), 'question': q, 'ai_used': r.get('ai_used', '')})
    for qid, n in Counter(r['question_id'] for r in rows).items():
        if n > 1:
            issues.append({'issue': 'duplicate_id', 'question_id': qid, 'count': n})
    issues += _dups([(r['question_id'], r['question']) for r in rows], C.near_key, 'question')
    counts = {a: Counter(r['group'] for r in rows if r['author'] == a) for a in C.AUTHORS}
    for a in C.AUTHORS:
        total = sum(counts[a].values())
        if total != C.Q_PER_AUTHOR:
            issues.append({'issue': 'author_count', 'author': a, 'count': total, 'expected': C.Q_PER_AUTHOR})
        for g, t in C.GROUP_TARGET.items():
            if counts[a][g] != t:
                issues.append({'issue': 'group_count_deviation', 'author': a, 'group': g, 'count': counts[a][g],
                               'target': t, 'note': 'reported only (targets are "about")'})
    summary = {a: dict(sorted(counts[a].items())) for a in C.AUTHORS}
    return sorted(rows, key=lambda r: r['question_id']), issues, summary


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def check_formulas(paths):
    rows, issues = [], []
    for p in paths:
        cols, data = C.read_csv(p)
        missing = [c for c in C.F_COLUMNS if c not in cols]
        extra = [c for c in cols if c not in C.F_COLUMNS]
        if missing:
            issues.append({'issue': 'missing_columns', 'file': str(p), 'columns': missing})
        if extra:
            issues.append({'issue': 'extra_columns', 'file': str(p), 'columns': extra})
        for n, r in enumerate(data, 2):
            fid = r.get('formula_id', '')
            where = {'file': str(p), 'line': n, 'formula_id': fid}
            m = C.F_ID.fullmatch(fid)
            if not m or not 1 <= int(m.group(2)) <= C.F_PER_AUTHOR:
                issues.append({'issue': 'bad_id', **where})
            if not r.get('formula', '').strip():
                issues.append({'issue': 'blank_formula', **where})
            d = r.get('dimension', '')
            if not (d.strip().isdigit() and 2 <= int(d) <= 50):
                issues.append({'issue': 'dimension_not_integer_2_to_50', 'value': d, **where})
            lo, hi = _num(r.get('lower_bound')), _num(r.get('upper_bound'))
            if lo is None or hi is None or not lo < hi:
                issues.append({'issue': 'bad_bounds', 'value': [r.get('lower_bound', ''), r.get('upper_bound', '')],
                               **where})
            if r.get('ai_used', '') not in C.YES_NO:
                issues.append({'issue': 'bad_ai_used', 'value': r.get('ai_used', ''), **where})
            if r.get('intended', '') not in C.INTENDED:
                issues.append({'issue': 'bad_intended', 'value': r.get('intended', ''), **where})
            rows.append({'formula_id': fid, 'author': C.author_of(fid),
                         **{c: r.get(c, '') for c in C.F_COLUMNS if c != 'formula_id'}})
    for fid, n in Counter(r['formula_id'] for r in rows).items():
        if n > 1:
            issues.append({'issue': 'duplicate_id', 'formula_id': fid, 'count': n})
    issues += _dups([(r['formula_id'], r['formula']) for r in rows], lambda t: ''.join(str(t).split()), 'formula')
    counts = {a: Counter(r['intended'] for r in rows if r['author'] == a) for a in C.AUTHORS}
    for a in C.AUTHORS:
        total = sum(counts[a].values())
        if total != C.F_PER_AUTHOR:
            issues.append({'issue': 'author_count', 'author': a, 'count': total, 'expected': C.F_PER_AUTHOR})
        for k, t in C.INTENDED_TARGET.items():
            if counts[a][k] != t:
                issues.append({'issue': 'intended_count_deviation', 'author': a, 'intended': k,
                               'count': counts[a][k], 'target': t, 'note': 'reported only'})
    summary = {a: dict(sorted(counts[a].items())) for a in C.AUTHORS}
    return sorted(rows, key=lambda r: r['formula_id']), issues, summary


def run(questions, formulas, out_dir):
    out = Path(out_dir)
    manifest = {'tool': 'clean_round1.py', 'inputs': {}, 'outputs': {}}
    report = {'note': 'Nothing was dropped or changed. Every issue below needs a decision by a person.'}
    if questions:
        rows, issues, summary = check_questions(questions)
        manifest['inputs'].update({str(p): C.sha256_file(p) for p in questions})
        manifest['outputs']['q_all.json'] = C.write_json(out / 'q_all.json', rows)
        report['questions'] = {'rows': len(rows), 'group_counts_by_author': summary, 'issues': issues}
    if formulas:
        rows, issues, summary = check_formulas(formulas)
        manifest['inputs'].update({str(p): C.sha256_file(p) for p in formulas})
        manifest['outputs']['f_all.json'] = C.write_json(out / 'f_all.json', rows)
        report['formulas'] = {'rows': len(rows), 'intended_counts_by_author': summary, 'issues': issues}
    manifest['outputs']['clean_report.json'] = C.write_json(out / 'clean_report.json', report)
    C.write_json(out / 'clean_manifest.json', manifest)
    return report, manifest


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--questions', nargs='*', default=[], help='the four question sheets (CSV)')
    ap.add_argument('--formulas', nargs='*', default=[], help='the four formula sheets (CSV)')
    ap.add_argument('--out-dir', required=True)
    a = ap.parse_args(argv)
    if not a.questions and not a.formulas:
        ap.error('give --questions and/or --formulas')
    report, _ = run(a.questions, a.formulas, a.out_dir)
    for k in ('questions', 'formulas'):
        if k in report:
            print(f"{k}: {report[k]['rows']} rows, {len(report[k]['issues'])} issues (see clean_report.json)")
    return 0


if __name__ == '__main__':
    sys.exit(main())
