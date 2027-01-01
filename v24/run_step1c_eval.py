"""
v2.4 Step 1c harm check of the glossary-only normaliser on the CLEAN paper-derived out-of-fold queries (fold seeds 42
and 43), with the Step 1b harness: each fold's index rebuilt from the training papers only (frozen
v2_entities_pipeline.py --hold-out, into --fold-dir outside retrieval_v2/), recorded per-fold K, stacker fitted on the
other folds' stored candidate rows, blend 0.5. The clean rankings must reproduce the recorded top 5s.

Reports hit@1, hit@5 and MRR, baseline vs normalised (paired bootstrap, 10,000 resamples, seed 42), and every applied
change. The 55 development queries and the 60 independent-test queries are NOT used.

  python v24/run_step1c_eval.py [--include-draft] [--fold-dir DIR]
Verified glossary rows only by default (--verified-only is accepted and means the same); --include-draft also uses
draft rows. Rejected rows are never used.
Writes v24/results_step1c_paper[_verified].json. All numbers are exploratory while any glossary entry is unverified.
"""

import argparse
import collections
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'v24'), str(ROOT / 'retrieval_v2'), str(ROOT / 'retrieval_v2/evaluation'), str(ROOT / 'retrieval_v2/v22')]
from normalise import VERSION, normalise, rule_sha256  # noqa: E402
from run_step1_eval import paired  # noqa: E402
from run_step1b_eval import EV, FOLDS_FILE, FoldRanker, label  # noqa: E402

METRICS = ('hit@1', 'hit@5', 'mrr')


def rule_check():
    frozen = {}
    for line in (ROOT / 'v24/normalise/RULE_SHA256_1c.txt').read_text().splitlines():
        if line and not line.startswith('#'):
            h, p = line.split(None, 1)
            frozen[Path(p).name] = h
    now = rule_sha256()
    assert now == frozen, f'rule files differ from RULE_SHA256_1c.txt: {[k for k in now if now[k] != frozen.get(k)]}'
    return now


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--verified-only', action='store_true', help='the default; kept for older commands')
    ap.add_argument('--include-draft', action='store_true', help='also use glossary rows with status draft')
    ap.add_argument('--seeds', type=int, nargs='+', default=[42, 43])
    ap.add_argument('--fold-dir', default=str(Path(tempfile.gettempdir()) / 'v24_fold_indexes'))
    a = ap.parse_args()
    if a.include_draft and a.verified_only:
        ap.error('--include-draft and --verified-only contradict each other')
    a.verified_only = not a.include_draft
    assert 'retrieval_v2' not in Path(a.fold_dir).resolve().parts, 'fold indexes must not be written under retrieval_v2/'
    import evaluate as ev
    import numpy as np
    import pandas as pd
    import v21
    res = {'label': label(a.verified_only), 'module_version': VERSION, 'rule_sha256': rule_check(),
           'verified_only': a.verified_only, 'bootstrap': {'resamples': 10000, 'seed': 42}}
    rows, aliases, fams = ev.load()
    exclude = v21.excluded_entities()
    emb_all = np.load(ROOT / 'paper_embeddings.npy')
    fam_kind = {f: x['family_kind'] for f, x in fams.items()}
    by_paper = {k: g for k, g in rows.groupby('paper_key')}
    qtext = {k: ev.build_query(g, aliases) for k, g in by_paper.items()}
    for seed in a.seeds:
        papers = pd.read_csv(FOLDS_FILE[seed], dtype={'fold': int}, keep_default_na=False)
        CR = pd.read_csv(EV / f'candidates_v21_seed{seed}.csv', keep_default_na=False)
        old_s = pd.read_csv(EV / f'results_v21_seed{seed}.csv', keep_default_na=False)
        old_s = dict(zip(old_s[old_s.system == 'stacked'].paper_key, old_s[old_s.system == 'stacked'].top5))
        old_b = pd.read_csv(ROOT / f'retrieval_v2/v22/results_v22_seed{seed}.csv', keep_default_na=False)
        old_b = dict(zip(old_b[old_b.system == 'blend lambda=0.5'].key, old_b[old_b.system == 'blend lambda=0.5'].top5))
        Q, rankers = [], {}
        for fold in range(5):
            held = set(papers.loc[papers.fold == fold, 'paper_key'])
            rankers[fold] = FoldRanker(seed, fold, held, rows, emb_all, exclude, fam_kind, CR, a.fold_dir)
            Q += [(k, fold, set(by_paper[k]['family_id']) & rankers[fold].seen) for k in sorted(held)
                  if set(by_paper[k]['family_id']) & rankers[fold].seen]
        keys = [q[0] for q in Q]
        clean = [qtext[k] for k in keys]
        norm = [normalise(t, verified_only=a.verified_only) for t in clean]
        ranked = {'clean': [None] * len(Q), 'norm': [None] * len(Q)}
        for fold in range(5):
            ii = [i for i, q in enumerate(Q) if q[1] == fold]
            for i, r in zip(ii, rankers[fold].rank([clean[i] for i in ii])):
                ranked['clean'][i] = r
            todo = [i for i in ii if norm[i].augmented != clean[i]]
            done = dict(zip(todo, rankers[fold].rank([norm[i].augmented for i in todo]))) if todo else {}
            for i in ii:
                ranked['norm'][i] = done.get(i, ranked['clean'][i])
            print(f'seed {seed} fold {fold}: {len(ii)} queries, {len(todo)} changed by the normaliser', flush=True)
        repro = {'n': len(Q), 'stacked_top5_equal_recorded': sum(';'.join(r['stacked'][:5]) == old_s[k] for k, r in zip(keys, ranked['clean'])),
                 'blend_top5_equal_recorded': sum(';'.join(r['blend'][:5]) == old_b[k] for k, r in zip(keys, ranked['clean']))}
        print('reproduction', repro, flush=True)
        if repro['stacked_top5_equal_recorded'] != len(Q) or repro['blend_top5_equal_recorded'] != len(Q):
            res[f'seed{seed}'] = {'reproduction': repro, 'stopped': 'harness did not reproduce the recorded clean top 5s'}
            continue
        m = {c: {s: [ev.per_query(r[s][:10], q[2]) for r, q in zip(ranked[c], Q)] for s in ('blend', 'stacked')} for c in ranked}
        applied = [{'key': k, **c} for k, n in zip(keys, norm) for c in n.changes]
        res[f'seed{seed}'] = {
            'reproduction': repro, 'n': len(Q),
            'applied_changes': {'count': len(applied), 'queries_changed': sum(n.augmented != t for n, t in zip(norm, clean)),
                                'by_rule': dict(collections.Counter(c['rule'] for c in applied)),
                                'grouped': [{'rule': r, 'token': t, 'replacement': p, 'count': n} for (r, t, p), n in
                                            collections.Counter((c['rule'], c['token'], c['replacement']) for c in applied).most_common()],
                                'all': applied},
            'suggestions': {'count': sum(len(n.suggestions) for n in norm),
                            'grouped': dict(collections.Counter(s['token'] for n in norm for s in n.suggestions))},
            'systems': {s: {'baseline': {k: sum(x[k] for x in m['clean'][s]) / len(Q) for k in METRICS},
                            'normalised': {k: sum(x[k] for x in m['norm'][s]) / len(Q) for k in METRICS},
                            'harm': {k: paired([x[k] for x in m['clean'][s]], [x[k] for x in m['norm'][s]]) for k in METRICS}}
                        for s in ('blend', 'stacked')}}
    name = 'results_step1c_paper' + ('_verified' if a.verified_only else '') + '.json'
    (ROOT / 'v24' / name).write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float) + '\n', encoding='utf-8')
    print(f'wrote v24/{name}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
