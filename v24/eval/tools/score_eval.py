"""
Score the runs and apply the decision rules of v24/eval/EVAL_PLAN.md section 6 mechanically.

  per question   hit@1, hit@5 and reciprocal rank (family level; rank within the 5 returned families, 0 if no gold
                 family is in the top 5); dropped questions (no gold) are excluded
  statistics     paired differences against C0 with a paired bootstrap (10,000 resamples, seed 42, 95% percentile
                 interval) for C1 and C2, on the targeted subset, the controls (group D), all sealed questions and
                 each group separately (hit@5), with primary (union) and strict (intersection) gold
  formulas       top-1, top-3 with the Wilson 95% interval, parse-rejection rate on supported formulas, rejection of
                 intended-unsupported formulas, count of "none of the 17"
  show-backs     the 40-item sample (seed 42) of sealed targeted C2 show-backs, and the flagged share from the judges
  rule table     one pass/fail line per rule (a)-(g) with the numbers used; the decision is mechanical

Usage:
  python v24/eval/tools/score_eval.py showback-sample --c2 preds_C2_sealed.json --questions q_all.json \
      --gold gold.json --out-dir DIR
  python v24/eval/tools/score_eval.py score --questions q_all.json --gold gold.json --c0 preds_C0_sealed.json \
      [--c1 preds_C1_sealed.json] [--c2 preds_C2_sealed.json] [--judgements J1.csv J2.csv] \
      [--formulas f_all.json --f-preds preds_F.json] --out scores.json
"""
import argparse
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

TARGETED = {'C1': ('A', 'B'), 'C2': ('A', 'B', 'C')}
CONTROL = ('D',)
SB_COLUMNS = ('question_id', 'question', 'showback', 'states_something_not_said', 'note')
QUESTION_TO_JUDGE = 'states something the query did not say: yes or no'


# ---------------------------------------------------------------------------------------------- per question
def per_question(top5, gold):
    top5 = list(top5)[:5]
    rank = next((i for i, f in enumerate(top5, 1) if f in gold), None)
    return {'hit1': 1 if rank == 1 else 0, 'hit5': 1 if rank else 0, 'rr': 1.0 / rank if rank else 0.0}


def scores_for(preds, gold, version):
    out = {}
    for it in preds['items']:
        g = gold.get(it['question_id'])
        if g is not None:
            out[it['question_id']] = per_question(it['top5'], set(g[version]))
    return out


def compare(base, new, ids, metric):
    ids = sorted(i for i in ids if i in base and i in new)
    return C.paired_bootstrap([base[i][metric] for i in ids], [new[i][metric] for i in ids])


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None


# ---------------------------------------------------------------------------------------------- rules
def rule_a(r):
    ok = C.gt(r['lo'], 0.0) and C.ge(r['diff'], 0.03)
    return ok, f"targeted hit@5 diff {_f(r['diff'])}, 95% CI [{_f(r['lo'])}, {_f(r['hi'])}], n={r['n']}; " \
               f"needs lower bound > 0 and diff >= +0.030"


def rule_b(r):
    ok = C.ge(r['diff'], -0.03) and C.ge(r['lo'], -0.10)
    return ok, f"control hit@5 diff {_f(r['diff'])}, 95% CI [{_f(r['lo'])}, {_f(r['hi'])}], n={r['n']}; " \
               f"needs diff >= -0.030 and lower bound >= -0.100"


def rule_c(n, failures, not_fallen_back, unsupported, unknown_unsupported):
    rate = failures / n if n else None
    ok = n > 0 and C.le(rate, 0.03) and not_fallen_back == 0 and unsupported == 0 and unknown_unsupported == 0
    return ok, (f'error rate {failures}/{n} = {_f(rate)} (needs <= 0.030); failures not falling back to C0: '
                f'{not_fallen_back} (needs 0); unsupported fields after validation: {unsupported}, not reported: '
                f'{unknown_unsupported} (needs 0)')


def rule_d(flagged, n, judges):
    share = flagged / n if n else None
    ok = n > 0 and C.le(share, 0.10)
    note = '' if judges >= 2 else '; ONLY ONE JUDGE AVAILABLE (same limit kept)'
    return ok, f'flagged {flagged}/{n} = {_f(share)} (needs <= 0.100){note}'


def rule_e(n_intended_unsupported, rejected_fixed):
    ok = n_intended_unsupported > 0 and rejected_fixed == n_intended_unsupported
    return ok, (f'intended-unsupported formulas rejected with the fixed message: {rejected_fixed}/'
                f'{n_intended_unsupported} (needs all)')


def rule_f(k, n):
    lo, hi = C.wilson(k, n)
    p = k / n if n else None
    ok = n > 0 and C.ge(p, 0.60) and C.gt(lo, 0.30)
    return ok, (f'top-3 {k}/{n} = {_f(p)}, Wilson 95% [{_f(lo)}, {_f(hi)}]; needs >= 0.600 and lower bound > 0.300 '
                f'(chance 3/17 = 0.176)')


def rule_g(texts, family_names):
    names = '|'.join(re.escape(n) for n in sorted(family_names, key=len, reverse=True))
    bad = re.compile(rf"\b(is|it's|is actually)\s+(a|an|the)?\s*({names})\b", re.I) if names else None
    hits = [t for t in texts if bad and bad.search(t or '')]
    return not hits, f'outputs saying the function "is" a family: {len(hits)} of {len(texts)} (needs 0)'


def _f(x):
    return 'n/a' if x is None else f'{x:.3f}'


# ---------------------------------------------------------------------------------------------- show-backs
def showback_sample(c2, gold, rows):
    group = {r['question_id']: r['group'] for r in rows}
    pool = sorted(i['question_id'] for i in c2['items']
                  if group.get(i['question_id']) in TARGETED['C2'] and not i.get('fallback') and i.get('showback')
                  and i['question_id'] in gold)
    k = min(C.SHOWBACK_SAMPLE, len(pool))
    return sorted(random.Random(C.SHOWBACK_SEED).sample(pool, k)), len(pool)


def read_judgements(paths, sample, rows):
    """Each sheet: SB_COLUMNS plus a judge code in the file name (judge_<CODE>_...). A judge's answer on a question
    they wrote is refused."""
    author = {r['question_id']: r['author'] for r in rows}
    flags, errors, judges = {q: [] for q in sample}, [], set()
    for p in paths:
        m = re.search(r'judge_(SN|AP|VD|AK)', Path(p).name)
        if not m:
            errors.append({'error': 'judge code missing from file name (judge_<SN|AP|VD|AK>_...)', 'file': str(p)})
            continue
        judge = m.group(1)
        judges.add(judge)
        _, data = C.read_csv(p)
        for r in data:
            q, v = r.get('question_id', ''), r.get('states_something_not_said', '').strip().lower()
            if q not in flags:
                errors.append({'error': 'not in the sample', 'question_id': q, 'judge': judge})
            elif author.get(q) == judge:
                errors.append({'error': 'judge wrote this question', 'question_id': q, 'judge': judge})
            elif v not in C.YES_NO:
                errors.append({'error': 'answer must be yes or no', 'question_id': q, 'judge': judge})
            else:
                flags[q].append((judge, v == 'yes'))
    return flags, errors, judges


# ---------------------------------------------------------------------------------------------- score
def score(rows, gold_doc, c0, c1=None, c2=None, judgements=None, frows=None, fpreds=None):
    gold = gold_doc['questions']
    group = {r['question_id']: r['group'] for r in rows}
    res = {'plan': 'v24/eval/EVAL_PLAN.md section 6', 'mechanical': True, 'rules': [], 'text': {}, 'formulas': None}
    base = {v: scores_for(c0, gold, v) for v in ('primary', 'strict')}
    res['text']['C0'] = {v: {m: mean(s[m] for s in base[v].values()) for m in ('hit1', 'hit5', 'rr')} | {'n': len(base[v])}
                         for v in base}
    gains = {}
    for name, preds in (('C1', c1), ('C2', c2)):
        if preds is None:
            continue
        new = {v: scores_for(preds, gold, v) for v in ('primary', 'strict')}
        mismatch = sorted(i['question_id'] for i in preds['items']
                          if 'c0_top5' in i and i['question_id'] in {x['question_id'] for x in c0['items']}
                          and i['c0_top5'] != next(x['top5'] for x in c0['items'] if x['question_id'] == i['question_id']))
        subsets = {'targeted': [q for q in new['primary'] if group[q] in TARGETED[name]],
                   'control': [q for q in new['primary'] if group[q] in CONTROL],
                   'all': list(new['primary'])}
        out = {'c0_mismatch_in_run': mismatch}
        for v in ('primary', 'strict'):
            d = {}
            for sname, ids in subsets.items():
                ids = [q for q in ids if q in new[v]]
                d[sname] = {m: compare(base[v], new[v], ids, m) for m in ('hit5', 'hit1', 'rr')}
            for g in C.GROUPS:
                d[f'group_{g}'] = {'hit5': compare(base[v], new[v], [q for q in new[v] if group[q] == g], 'hit5')}
            d['absolute'] = {m: mean(s[m] for s in new[v].values()) for m in ('hit1', 'hit5', 'rr')}
            out[v] = d
        res['text'][name] = out
        gains[name] = out['primary']['targeted']['hit5']['diff']
        passes = []
        ok, txt = rule_a(out['primary']['targeted']['hit5'])
        res['rules'].append({'rule': f'(a) benefit {name}', 'pass': ok, 'numbers': txt})
        passes.append(ok)
        ok, txt = rule_b(out['primary']['control']['hit5'])
        res['rules'].append({'rule': f'(b) no harm {name}', 'pass': ok, 'numbers': txt})
        passes.append(ok)
        if name == 'C2':
            items = preds['items']
            fails = [i for i in items if i.get('fallback')]
            not_fb = sum(1 for i in fails if i['top5'] != i['c0_top5'])
            ok_items = [i for i in items if not i.get('fallback')]
            unsup = sum(i.get('unsupported_after_validation') or 0 for i in ok_items)
            unknown = sum(1 for i in ok_items if i.get('unsupported_after_validation') is None)
            ok, txt = rule_c(len(items), len(fails), not_fb, unsup, unknown)
            res['rules'].append({'rule': '(c) safety C2', 'pass': ok, 'numbers': txt})
            passes.append(ok)
            sample, pool = showback_sample(preds, gold, rows)
            if judgements:
                flags, errors, judges = judgements
                if errors:
                    raise SystemExit(f'judgement sheet errors: {errors}')
                missing = [q for q in sample if not flags.get(q)]
                flagged = [q for q in sample if any(f for _, f in flags.get(q, []))]
                ok, txt = rule_d(len(flagged), len(sample) - len(missing), len(judges))
                txt += f'; sample {len(sample)} of {pool} eligible; unjudged {len(missing)}; flagged items: {flagged}'
                if missing:
                    ok = False
            else:
                ok, txt = False, f'no judgements given (sample {len(sample)} of {pool} eligible)'
            res['rules'].append({'rule': '(d) show-back honesty C2', 'pass': ok, 'numbers': txt})
            passes.append(ok)
        res['text'][name]['adopted_by_rules'] = all(passes)
    adopted = [n for n in gains if res['text'][n]['adopted_by_rules']]
    if len(adopted) == 2:
        pick = max(adopted, key=lambda n: gains[n])
        res['choice'] = f'both pass; only {pick} is used (larger targeted hit@5 gain: ' + \
                        ', '.join(f'{n} {gains[n]:.3f}' for n in adopted) + ')'
    else:
        res['choice'] = f'adopted text module: {adopted[0] if adopted else "none"}'
    if frows is not None and fpreds is not None:
        res['formulas'] = score_formulas(frows, fpreds, gold_doc.get('formulas') or {}, res['rules'])
    return res


def score_formulas(frows, fpreds, flabels, rules):
    from compute_gold import reference_families
    ref = reference_families()
    pred = {i['formula_id']: i for i in fpreds['items']}
    intended = {r['formula_id']: r['intended'] for r in frows}
    unsup = [f for f, v in intended.items() if v == 'unsupported']
    rejected_fixed = sum(1 for f in unsup if f in pred and not pred[f]['ok'] and pred[f]['fixed_message'])
    sup = [f for f, v in intended.items() if v == 'supported']
    sup_rejected = sum(1 for f in sup if f in pred and not pred[f]['ok'])
    labelled = sorted(f for f, v in flabels.items() if v['label'] in ref)
    top1 = sum(1 for f in labelled if pred.get(f, {}).get('closest', [])[:1] == [flabels[f]['label']])
    top3 = sum(1 for f in labelled if flabels[f]['label'] in pred.get(f, {}).get('closest', [])[:3])
    ok, txt = rule_e(len(unsup), rejected_fixed)
    rules.append({'rule': '(e) formula safety', 'pass': ok, 'numbers': txt})
    ok_f, txt = rule_f(top3, len(labelled))
    rules.append({'rule': '(f) formula usefulness', 'pass': ok_f, 'numbers': txt})
    ok_g, txt = rule_g([i.get('text') for i in fpreds['items'] if i['ok']], ref.values())
    rules.append({'rule': '(g) wording (nearest landscape features, never "is")', 'pass': ok_g, 'numbers': txt})
    return {'n': len(frows), 'intended_unsupported': len(unsup), 'rejected_with_fixed_message': rejected_fixed,
            'supported': len(sup), 'parse_rejection_rate_supported': sup_rejected / len(sup) if sup else None,
            'labelled_with_a_family': len(labelled), 'top1': top1, 'top3': top3,
            'top3_wilson': C.wilson(top3, len(labelled)),
            'none_of_the_17': sum(1 for v in flabels.values() if v['label'] == C.F_NONE),
            'cannot_tell': sum(1 for v in flabels.values() if v['label'] == C.F_CANNOT),
            'adopted_by_rules': ok and ok_f}


def print_table(res):
    print('Decision rules (EVAL_PLAN.md section 6). The decision is mechanical: each line is computed, not judged.')
    for r in res['rules']:
        print(f"  {'PASS' if r['pass'] else 'FAIL'}  {r['rule']}: {r['numbers']}")
    print(' ', res['choice'])
    if res.get('formulas'):
        print(f"  formula module adopted by rules (e) and (f): {res['formulas']['adopted_by_rules']}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('showback-sample', help='write the 40-item show-back sheet for the judges (CSV, outside repo)')
    s.add_argument('--c2', required=True)
    s.add_argument('--questions', required=True)
    s.add_argument('--gold', required=True)
    s.add_argument('--out-dir', required=True)
    r = sub.add_parser('score')
    r.add_argument('--questions', required=True)
    r.add_argument('--gold', required=True)
    r.add_argument('--c0', required=True)
    r.add_argument('--c1')
    r.add_argument('--c2')
    r.add_argument('--judgements', nargs='*', default=[])
    r.add_argument('--formulas')
    r.add_argument('--f-preds')
    r.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    rows, gold_doc = C.read_json(a.questions), C.read_json(a.gold)
    if a.cmd == 'showback-sample':
        c2 = C.read_json(a.c2)
        sample, pool = showback_sample(c2, gold_doc['questions'], rows)
        by = {i['question_id']: i for i in c2['items']}
        text = {q['question_id']: q['question'] for q in rows}
        p = Path(a.out_dir) / 'showback_sample.csv'
        h = C.write_csv(p, SB_COLUMNS, [{'question_id': q, 'question': text[q], 'showback': by[q]['showback']}
                                        for q in sample])
        print(f'{len(sample)} of {pool} eligible show-backs -> {p} (sha256 {h}). Question for each judge: '
              f'"{QUESTION_TO_JUDGE}". Save each judge\'s copy as judge_<CODE>_showback.csv; a judge never answers '
              'for a question they wrote.')
        return 0
    c1 = C.read_json(a.c1) if a.c1 else None
    c2 = C.read_json(a.c2) if a.c2 else None
    judg = None
    if a.judgements and c2 is not None:
        sample, _ = showback_sample(c2, gold_doc['questions'], rows)
        judg = read_judgements(a.judgements, sample, rows)
    res = score(rows, gold_doc, C.read_json(a.c0), c1, c2, judg,
                C.read_json(a.formulas) if a.formulas else None, C.read_json(a.f_preds) if a.f_preds else None)
    h = C.write_json(a.out, res)
    print_table(res)
    print(f'scores written to {a.out} (sha256 {h})')
    return 0


if __name__ == '__main__':
    sys.exit(main())
