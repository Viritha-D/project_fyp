"""
Compute the gold labels from the filled labelling sheets, exactly as v24/eval/EVAL_PLAN.md section 3 says.

  primary gold = union of the two labellers' families; strict gold = intersection;
  a question is dropped if either labeller wrote "none" or "unsure";
  if the two labellers share no family, the author's Round 3 choice gives the gold in both versions, and
  "cannot decide" drops the question.

Every sheet is validated first (family ids against the families list, 1 to 3 families, up to 5 for group C, the
assignment, missing or repeated questions). If any error or any unresolved Round 3 case remains, nothing is written
and the list is printed: the tool never fixes a label itself.

Reported: drops by group, the share of questions where the labellers share a family and the mean Jaccard (over
questions where both gave families, and over all questions), and a warning if more than 15% of the sealed questions
are dropped. Formula labels (closest of the 17 reference families, "none of the 17" or "cannot tell") are read too.

Usage:
  python v24/eval/tools/compute_gold.py --questions q_all.json --split split.json --sheets DIR \
      --families families_browse.csv [--round3 DIR] [--formulas f_all.json --formula-sheets DIR] --out gold.json
"""
import argparse
import importlib.util
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

SEP = re.compile(r'[;,\s]+')


def load_families(path):
    _, rows = C.read_csv(path)
    return {r['family_id'].strip() for r in rows if r.get('family_id', '').strip()}


def family_names(path):
    _, rows = C.read_csv(path)
    return {r['family_id'].strip(): r.get('family_name', '').strip() for r in rows}


def parse_cell(cell):
    """('families', set) | ('none', set()) | ('unsure', set()) | ('blank', set()) | ('mixed', set)."""
    toks = [t for t in SEP.split(str(cell).strip()) if t]
    low = [t.lower() for t in toks]
    if not toks:
        return 'blank', set()
    flags = {t for t in low if t in C.NONE_LABELS + C.UNSURE_LABELS}
    ids = {t for t, lt in zip(toks, low) if lt not in flags}
    if flags and ids or len(flags) > 1:
        return 'mixed', ids
    if flags:
        return flags.pop(), set()
    return 'families', ids


def _sheets(directory, pattern):
    found = {}
    for p in sorted(Path(directory).glob(pattern)):
        m = re.match(r'(?:labels|round3)_(SN|AP|VD|AK)_', p.name)
        if m:
            found[m.group(1)] = p
    return found


def read_question_sheets(rows, sheets_dir, families):
    by_id = {r['question_id']: r for r in rows}
    sheets = _sheets(sheets_dir, 'labels_*_questions.csv')
    labels, errors = {}, []
    for lab in C.AUTHORS:
        if lab not in sheets:
            errors.append({'error': 'missing_sheet', 'labeller': lab})
            continue
        cols, data = C.read_csv(sheets[lab])
        if 'group' in cols:
            errors.append({'error': 'group_column_present', 'labeller': lab})
        seen = Counter()
        for r in data:
            qid = r.get('question_id', '')
            seen[qid] += 1
            q = by_id.get(qid)
            where = {'labeller': lab, 'question_id': qid}
            if q is None:
                errors.append({'error': 'unknown_question', **where})
                continue
            if q['author'] not in C.Q_ASSIGN[lab]:
                errors.append({'error': 'not_assigned_to_this_labeller', **where})
                continue
            kind, fams = parse_cell(r.get('family_ids', ''))
            if kind == 'blank':
                errors.append({'error': 'not_labelled', **where})
            elif kind == 'mixed':
                errors.append({'error': 'families_mixed_with_none_or_unsure', **where})
            elif kind == 'families':
                bad = sorted(f for f in fams if f not in families)
                if bad:
                    errors.append({'error': 'unknown_family_id', 'family_ids': bad, **where})
                cap = C.MAX_FAMILIES.get(q['group'], 3)
                if not 1 <= len(fams) <= cap:
                    errors.append({'error': f'family_count_not_1_to_{cap}', 'count': len(fams), **where})
            labels.setdefault(qid, {})[lab] = {'kind': kind, 'families': sorted(fams),
                                               'confidence': r.get('confidence', '').strip()}
        for qid, n in seen.items():
            if n > 1:
                errors.append({'error': 'question_repeated_in_sheet', 'labeller': lab, 'question_id': qid})
        for q in rows:
            if q['author'] in C.Q_ASSIGN[lab] and q['question_id'] not in seen:
                errors.append({'error': 'assigned_question_missing', 'labeller': lab, 'question_id': q['question_id']})
    return labels, errors


def no_overlap_cases(rows, labels):
    """Question ids where both labellers gave families and share none (these need Round 3)."""
    out = set()
    for r in rows:
        lab = labels.get(r['question_id'], {})
        if len(lab) == 2 and all(v['kind'] == 'families' for v in lab.values()):
            a, b = (set(v['families']) for v in lab.values())
            if not a & b:
                out.add(r['question_id'])
    return out


def read_round3(round3_dir, labels):
    choices, errors = {}, []
    if not round3_dir:
        return choices, errors
    name_to_code = {v.lower(): k for k, v in C.NAMES.items()}
    for author, p in _sheets(round3_dir, 'round3_*.csv').items():
        _, data = C.read_csv(p)
        for r in data:
            qid, ch = r.get('question_id', ''), r.get('choice', '').strip()
            if C.author_of(qid) != author:
                errors.append({'error': 'round3_wrong_author', 'question_id': qid, 'sheet': p.name})
                continue
            if ch.lower() == 'cannot decide':
                choices[qid] = 'cannot decide'
                continue
            code = ch.upper() if ch.upper() in C.AUTHORS else name_to_code.get(ch.lower())
            if code is None or code not in labels.get(qid, {}):
                errors.append({'error': 'round3_choice_not_one_of_the_two_labellers', 'question_id': qid,
                               'value': ch})
                continue
            choices[qid] = code
    return choices, errors


def compute(rows, split, labels, choices):
    sealed = set(split['sealed'])
    gold, dropped, pending = {}, [], []
    both_fam, share_all, jac = [], [], []
    for r in rows:
        qid = r['question_id']
        lab = labels[qid]
        kinds = {v['kind'] for v in lab.values()}
        sets = {k: set(v['families']) for k, v in lab.items()}
        if kinds & {'none', 'unsure'}:
            share_all.append(0)
            dropped.append({'question_id': qid, 'group': r['group'], 'reason': 'a labeller wrote ' +
                            ' and '.join(sorted(kinds & {'none', 'unsure'}))})
            continue
        a, b = sets.values()
        inter, union = a & b, a | b
        both_fam.append(1 if inter else 0)
        share_all.append(1 if inter else 0)
        jac.append(len(inter) / len(union))
        if inter:
            gold[qid] = {'primary': sorted(union), 'strict': sorted(inter), 'source': 'labellers overlap'}
        elif qid not in choices:
            pending.append(qid)
        elif choices[qid] == 'cannot decide':
            dropped.append({'question_id': qid, 'group': r['group'], 'reason': 'no overlap; author cannot decide'})
        else:
            s = sorted(sets[choices[qid]])
            gold[qid] = {'primary': s, 'strict': s, 'source': f'round 3: labeller {choices[qid]} chosen'}
    n_sealed = sum(1 for r in rows if r['question_id'] in sealed)
    d_sealed = sum(1 for d in dropped if d['question_id'] in sealed)
    share = d_sealed / n_sealed if n_sealed else 0.0
    agreement = {
        'share_sharing_a_family_both_gave_families': {'k': sum(both_fam), 'n': len(both_fam),
                                                      'share': sum(both_fam) / len(both_fam) if both_fam else None},
        'share_sharing_a_family_all_questions': {'k': sum(share_all), 'n': len(share_all),
                                                 'share': sum(share_all) / len(share_all) if share_all else None},
        'mean_jaccard_both_gave_families': sum(jac) / len(jac) if jac else None}
    return {'questions': gold, 'dropped': dropped, 'pending_round3': sorted(pending),
            'drops_by_group': dict(sorted(Counter(d['group'] for d in dropped).items())),
            'sealed_dropped': {'dropped': d_sealed, 'sealed': n_sealed, 'share': share},
            'warning': (f'more than 15% of the sealed questions are dropped ({share:.1%})' if share > 0.15 + C.EPS
                        else None),
            'agreement': agreement}


def reference_families():
    spec = importlib.util.spec_from_file_location('ela_functions', C.ROOT / 'v24/ela/functions.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return {fid: name for fid, name, _, _ in mod.FAMILIES}


def read_formula_sheets(frows, sheets_dir):
    ref = reference_families()
    by_name = {n.lower(): f for f, n in ref.items()}
    sheets = _sheets(sheets_dir, 'labels_*_formulas.csv')
    by_id = {r['formula_id']: r for r in frows}
    out, errors = {}, []
    for lab in C.AUTHORS:
        if lab not in sheets:
            errors.append({'error': 'missing_formula_sheet', 'labeller': lab})
            continue
        _, data = C.read_csv(sheets[lab])
        seen = set()
        for r in data:
            fid, v = r.get('formula_id', ''), r.get('your_family', '').strip()
            seen.add(fid)
            if fid not in by_id or by_id[fid]['author'] != C.F_ASSIGN[lab]:
                errors.append({'error': 'formula_not_assigned_to_this_labeller', 'labeller': lab, 'formula_id': fid})
                continue
            if v in ref:
                label = v
            elif v.lower() in by_name:
                label = by_name[v.lower()]
            elif v.lower() in (C.F_NONE, C.F_CANNOT):
                label = v.lower()
            else:
                errors.append({'error': 'formula_label_not_recognised', 'labeller': lab, 'formula_id': fid, 'value': v})
                continue
            out[fid] = {'label': label, 'labeller': lab}
        for r in frows:
            if r['author'] == C.F_ASSIGN[lab] and r['formula_id'] not in seen:
                errors.append({'error': 'assigned_formula_missing', 'labeller': lab, 'formula_id': r['formula_id']})
    return out, errors


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--questions', required=True)
    ap.add_argument('--split', required=True)
    ap.add_argument('--sheets', required=True)
    ap.add_argument('--families', required=True)
    ap.add_argument('--round3')
    ap.add_argument('--formulas')
    ap.add_argument('--formula-sheets')
    ap.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    rows, split = C.read_json(a.questions), C.read_json(a.split)
    labels, errors = read_question_sheets(rows, a.sheets, load_families(a.families))
    choices, e3 = read_round3(a.round3, labels)
    errors += e3
    fgold = None
    if a.formulas:
        fgold, ef = read_formula_sheets(C.read_json(a.formulas), a.formula_sheets)
        errors += ef
    if errors:
        print(f'{len(errors)} errors; gold not written. Fix the sheets and run again:')
        for e in errors:
            print('  ', e)
        return 1
    res = compute(rows, split, labels, choices)
    if res['pending_round3']:
        print(f"{len(res['pending_round3'])} questions share no family and have no Round 3 choice yet; gold not "
              'written. Build the Round 3 sheets (make_labelling_sheets.py round3):', res['pending_round3'])
        return 1
    inputs = {'q_all': C.sha256_file(a.questions), 'split': C.sha256_file(a.split),
              'families': C.sha256_file(a.families),
              'sheets': {p.name: C.sha256_file(p) for p in sorted(Path(a.sheets).glob('labels_*.csv'))}}
    if a.round3:
        inputs['round3'] = {p.name: C.sha256_file(p) for p in sorted(Path(a.round3).glob('round3_*.csv'))}
    if a.formula_sheets:
        inputs['formula_sheets'] = {p.name: C.sha256_file(p) for p in sorted(Path(a.formula_sheets).glob('labels_*.csv'))}
    doc = {'rule': 'EVAL_PLAN.md section 3', 'inputs_sha256': inputs, **res, 'formulas': fgold}
    h = C.write_json(a.out, doc)
    ag = res['agreement']
    print(f"gold for {len(res['questions'])} questions, {len(res['dropped'])} dropped {res['drops_by_group']}; "
          f"share sharing a family {ag['share_sharing_a_family_both_gave_families']['share']}, mean Jaccard "
          f"{ag['mean_jaccard_both_gave_families']}; gold.json sha256 {h}")
    if res['warning']:
        print('WARNING:', res['warning'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
