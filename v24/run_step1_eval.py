"""
v2.4 Step 1 offline evaluation of query normalisation (v24/STEP1_CRITERIA.md). Read-only on every existing file.

Calls the frozen rankers unedited: recommend_v23.rank_batch_v23 (blend 0.5, primary) and recommend_v21.rank_batch
(stacked). Metrics: the existing evaluate.per_query. Paired bootstrap: 10,000 resamples, seed 42 (standard library).
Development queries only (queries_v2); the 60 independent-test queries are never read.

  python v24/run_step1_eval.py                 # Phase 2 (default): only glossary entries with status 'verified'
  python v24/run_step1_eval.py --verified-only # the same; the flag is kept for older commands
  python v24/run_step1_eval.py --include-draft # Phase 1: verified and draft entries (exploratory, not quotable)
Rejected entries are never used.

Writes v24/results_step1_phase1.json or v24/results_step1_phase2.json.
"""

import argparse
import csv
import hashlib
import json
import random
import re
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'v24'), str(ROOT / 'retrieval_v2'), str(ROOT / 'retrieval_v2/evaluation'), str(ROOT / 'retrieval_v2/v22')]
from normalise import VERSION, normalise  # noqa: E402

DEV = ROOT / 'retrieval_v2/evaluation/queries_v2.csv'
GLOSSARY = ROOT / 'v24/normalise/glossary.json'
B, SEED = 10_000, 42
METRICS = ('hit@1', 'hit@5', 'mrr')
LONG_WORD = re.compile(r'(?<![A-Za-z])[A-Za-z]{6,}(?![A-Za-z])')


# ------------------------------------------------------------------------------------------------- helpers
def paired(a, b, seed=SEED):
    """Mean of b - a over queries with a 95% paired-bootstrap interval."""
    d = [y - x for x, y in zip(a, b)]
    n, rng = len(d), random.Random(seed)
    means = sorted(sum(d[rng.randrange(n)] for _ in range(n)) / n for _ in range(B))
    return {'diff': sum(d) / n, 'lo': means[int(0.025 * B)], 'hi': means[int(0.975 * B) - 1], 'n': n}


def recovery_ratio(clean, typo, norm, seed=SEED):
    """(norm - typo) / (clean - typo) with a paired-bootstrap interval over resamples with a positive drop."""
    n, rng = len(clean), random.Random(seed)
    num = sum(norm) - sum(typo)
    den = sum(clean) - sum(typo)
    vals = []
    for _ in range(B):
        idx = [rng.randrange(n) for _ in range(n)]
        dd = sum(clean[i] - typo[i] for i in idx)
        if dd > 0:
            vals.append(sum(norm[i] - typo[i] for i in idx) / dd)
    vals.sort()
    return {'ratio': (num / den) if den > 0 else None, 'lo': vals[int(0.025 * len(vals))] if vals else None,
            'hi': vals[int(0.975 * len(vals)) - 1] if vals else None, 'resamples_with_positive_drop': len(vals)}


def inject_typos(text, rng):
    """1-3 character-level typos in distinct words of >= 6 letters (substitution, deletion, insertion, transposition)."""
    words = [m for m in LONG_WORD.finditer(text)]
    k = rng.choice([1, 2, 3])
    chosen = sorted(rng.sample(range(len(words)), min(k, len(words))))
    out, last, log = [], 0, []
    for i in chosen:
        m = words[i]
        w = m.group(0)
        op = rng.choice(['sub', 'del', 'ins', 'swap'])
        if op == 'sub':
            p = rng.randrange(len(w))
            new = w[:p] + rng.choice([c for c in string.ascii_lowercase if c != w[p].lower()]) + w[p + 1:]
        elif op == 'del':
            p = rng.randrange(len(w))
            new = w[:p] + w[p + 1:]
        elif op == 'ins':
            p = rng.randrange(len(w) + 1)
            new = w[:p] + rng.choice(string.ascii_lowercase) + w[p:]
        else:
            p = rng.randrange(len(w) - 1)
            new = w[:p] + w[p + 1] + w[p] + w[p + 2:]
        out += [text[last:m.start()], new]
        last = m.end()
        log.append({'word': w, 'typo': new, 'op': op})
    return ''.join(out) + text[last:], log


class Ranker:
    def __init__(self):
        import evaluate
        import recommend_v21
        import recommend_v23
        self.per_query, self.r21, self.r23 = evaluate.per_query, recommend_v21, recommend_v23

    def run(self, texts, golds):
        blend = self.r23.rank_batch_v23(texts)
        stacked = [r['order'] for r in self.r21.rank_batch(texts)]
        out = {}
        for name, lists in (('blend', blend), ('stacked', stacked)):
            out[name] = [{**{m: self.per_query(lst[:10], g)[m] for m in METRICS}, 'top5': lst[:5]} for lst, g in zip(lists, golds)]
        return out


def col(rows, m):
    return [r[m] for r in rows]


# ------------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--verified-only', action='store_true', help='the default; kept for older commands')
    ap.add_argument('--include-draft', action='store_true', help='also use glossary entries with status draft')
    a = ap.parse_args()
    if a.include_draft and a.verified_only:
        ap.error('--include-draft and --verified-only contradict each other')
    a.verified_only = not a.include_draft
    phase = 2 if a.verified_only else 1
    g = json.loads(GLOSSARY.read_text(encoding='utf-8'))
    sha = hashlib.sha256(GLOSSARY.read_bytes()).hexdigest()
    n_used = sum(1 for e in g['entries'] if e['rule'] != 'protect' and e['status'] != 'rejected'
                 and (not a.verified_only or e['status'] == 'verified'))
    label = 'EXPLORATORY, NOT QUOTABLE (Phase 1: all glossary entries, including draft)' if phase == 1 else \
            'Phase 2: verified glossary entries only'
    if a.verified_only and n_used == 0:
        print('Phase 2: no glossary entry has status "verified" yet, so Phase 2 is not run. Review '
              'v24/normalise/glossary_review.md, set statuses in glossary.json, and rerun with --verified-only.')
        return 0
    Q = list(csv.DictReader(open(DEV, encoding='utf-8')))
    texts = [q['query_text'] for q in Q]
    golds = [{x.strip() for x in q['gold_families'].split(';') if x.strip()} for q in Q]
    norm = [normalise(t, verified_only=a.verified_only) for t in texts]
    rk = Ranker()
    base = rk.run(texts, golds)
    nrm = rk.run([n.augmented for n in norm], golds)
    # baseline reproduction vs saved results
    saved_b = {r['key']: r['top5'] for r in csv.DictReader(open(ROOT / 'retrieval_v2/v22/results_v22_queries_v2.csv', encoding='utf-8'))
               if r['system'] == 'blend lambda=0.5'}
    saved_s = {r['query_id']: r['top5'] for r in csv.DictReader(open(ROOT / 'retrieval_v2/evaluation/results_queries_v2.csv', encoding='utf-8'))
               if r['system'] == 'stacked'}
    repro = {'blend_top5_equal_saved': sum(';'.join(b['top5']) == saved_b[q['query_id']] for q, b in zip(Q, base['blend'])),
             'stacked_top5_equal_saved': sum(';'.join(s['top5']) == saved_s[q['query_id']] for q, s in zip(Q, base['stacked']))}
    res = {'label': label, 'phase': phase, 'module_version': VERSION, 'glossary_sha256': sha,
           'glossary_entries_used': n_used, 'n': len(Q), 'bootstrap': {'resamples': B, 'seed': SEED},
           'baseline_reproduction': repro, 'test1': {}, 'test2': {}, 'test3': []}
    # Test 1
    for sysn in ('blend', 'stacked'):
        t = {m: {'baseline': sum(col(base[sysn], m)) / len(Q), 'normalised': sum(col(nrm[sysn], m)) / len(Q),
                 **paired(col(base[sysn], m), col(nrm[sysn], m))} for m in METRICS}
        moved = []
        for q, gd, b, n in zip(Q, golds, base[sysn], nrm[sysn]):
            ent, lft = sorted(gd & (set(n['top5']) - set(b['top5']))), sorted(gd & (set(b['top5']) - set(n['top5'])))
            if ent or lft:
                moved.append({'query_id': q['query_id'], 'gold_entered_top5': ent, 'gold_left_top5': lft,
                              'hit5_baseline': b['hit@5'], 'hit5_normalised': n['hit@5']})
        t['gold_moves'] = moved
        res['test1'][sysn] = t
    # Test 3 (clean development queries)
    for q, n in zip(Q, norm):
        for c in n.changes:
            res['test3'].append({'query_id': q['query_id'], **c})
    # Test 2 (synthetic typos)
    for seed in (42, 43):
        rng = random.Random(seed)
        typo, logs = zip(*[inject_typos(t, rng) for t in texts])
        tn = [normalise(t, verified_only=a.verified_only) for t in typo]
        rt, rtn = rk.run(list(typo), golds), rk.run([x.augmented for x in tn], golds)
        fixed_back = sum(1 for lg, x in zip(logs, tn) for e in lg if re.search(r'(?<![A-Za-z])' + re.escape(e['word']) + r'(?![A-Za-z])', x.augmented))
        entry = {'n_typos': sum(len(lg) for lg in logs), 'typos_restored_exactly': fixed_back, 'systems': {},
                 'queries': [{'query_id': q['query_id'], 'typo_text': t, 'typos': lg, 'normalised': x.augmented,
                              'changes': x.changes} for q, t, lg, x in zip(Q, typo, logs, tn)]}
        for sysn in ('blend', 'stacked'):
            c, ty, tyn = col(base[sysn], 'hit@5'), col(rt[sysn], 'hit@5'), col(rtn[sysn], 'hit@5')
            entry['systems'][sysn] = {'hit5_clean': sum(c) / len(Q), 'hit5_typo': sum(ty) / len(Q), 'hit5_typo_normalised': sum(tyn) / len(Q),
                                      'drop': paired(ty, c), 'recovered': paired(ty, tyn), 'recovery_ratio': recovery_ratio(c, ty, tyn)}
        res['test2'][f'seed{seed}'] = entry
    out = ROOT / f'v24/results_step1_phase{phase}.json'
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    print(label)
    print(json.dumps({'reproduction': repro, 'glossary_sha256': sha, 'entries_used': n_used}, indent=1))
    for sysn in ('blend', 'stacked'):
        print(sysn, {m: (round(res['test1'][sysn][m]['baseline'], 3), round(res['test1'][sysn][m]['normalised'], 3),
                         round(res['test1'][sysn][m]['diff'], 3), round(res['test1'][sysn][m]['lo'], 3), round(res['test1'][sysn][m]['hi'], 3))
                     for m in METRICS})
    for k, e in res['test2'].items():
        for sysn, s in e['systems'].items():
            print(k, sysn, {x: round(s[x], 3) for x in ('hit5_clean', 'hit5_typo', 'hit5_typo_normalised')},
                  'recovered', {x: round(v, 3) for x, v in s['recovered'].items() if x != 'n'}, 'typos', e['n_typos'], 'restored', e['typos_restored_exactly'])
    print('test3 changes on clean dev queries:', len(res['test3']))
    print(f'wrote {out}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
