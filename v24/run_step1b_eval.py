"""
v2.4 Step 1b evaluation (v24/STEP1B_CRITERIA.md). Read-only on every existing file; nothing is written under
retrieval_v2/.

  --paper       metrics 1-3 on the paper-derived out-of-fold queries of the automatic evaluation, fold seeds 42 and
                43. Each fold's index is rebuilt from the training papers only with the frozen
                `v2_entities_pipeline.py --hold-out`, into --fold-dir (a scratch folder). K = the recorded per-fold
                K (report_v21.md). Stacker for fold f = frozen v21.Stacker fitted on the stored candidate rows of
                folds != f. Blend = blend.blend at lambda 0.5 with hygiene popularity padding (as run_v22.py). The
                clean rankings must reproduce the recorded top 5s, otherwise the run stops.
  --dev-final   metric 4: the single final check on the 55 development queries (published index, frozen
                rank_batch_v23 / rank_batch), run once after the rule is frozen.
  --verified-only  only glossary entries / variant pairs with status 'verified' (Phase 2).

Writes v24/results_step1b_paper[_verified].json and v24/results_step1b_dev[_verified].json.
The 60 independent-test queries are never read.
"""

import argparse
import csv
import hashlib
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'v24'), str(ROOT / 'retrieval_v2'), str(ROOT / 'retrieval_v2/evaluation'), str(ROOT / 'retrieval_v2/v22')]
from normalise import VERSION, normalise, rule_sha256  # noqa: E402
from normalise.core import TOKEN, _resources  # noqa: E402
from run_step1_eval import inject_typos, paired, recovery_ratio  # noqa: E402  (same typo injection and bootstrap)

EV = ROOT / 'retrieval_v2/evaluation'
RECORDED_K = {42: [100, 100, 100, 100, 100], 43: [50, 100, 100, 100, 50]}     # report_v21.md, "K chosen by inner CV"
FOLDS_FILE = {42: EV / 'folds.csv', 43: EV / 'folds_seed43.csv'}
METRICS = ('hit@1', 'hit@5', 'mrr')


def rule_check():
    frozen = {}
    for line in (ROOT / 'v24/normalise/RULE_SHA256_1b.txt').read_text().splitlines():
        if line and not line.startswith('#'):
            h, p = line.split(None, 1)
            frozen[Path(p).name] = h
    now = rule_sha256()
    assert now == frozen, f'rule files differ from RULE_SHA256_1b.txt: {[k for k in now if now[k] != frozen.get(k)]}'
    return now


def label(res_verified_only):
    g = json.loads((ROOT / 'v24/normalise/glossary.json').read_text(encoding='utf-8'))['entries']
    v = json.loads((ROOT / 'v24/normalise/variants.json').read_text(encoding='utf-8'))['pairs']
    a = json.loads((ROOT / 'v24/normalise/ambiguous.json').read_text(encoding='utf-8'))['entries']
    unverified = sum(e['status'] == 'draft' for e in g + v + a)
    return ('EXPLORATORY' if unverified else 'all entries reviewed') + f' ({unverified} glossary/variant/ambiguous entries unverified)'


def false_corrections(texts, keys, verified_only):
    res = _resources(bool(verified_only))
    applied, expansions, suggestions, n_tokens, protected_hits = [], 0, 0, 0, []
    for k, t in zip(keys, texts):
        r = normalise(t, verified_only=verified_only)
        n_tokens += len(TOKEN.findall(t))
        for c in r.changes:
            if c['rule'] == 'typo':
                applied.append({'key': k, **c})
                if c['token'].lower() in res['protect']:
                    protected_hits.append({'key': k, **c})
            else:
                expansions += 1
        suggestions += len(r.suggestions)
    return {'n_queries': len(texts), 'n_tokens': n_tokens, 'applied_replacements': len(applied),
            'applied_rate': len(applied) / n_tokens if n_tokens else 0.0, 'protected_term_changes': protected_hits,
            'appended_expansions_and_variants': expansions, 'suggestions': suggestions, 'applied_list': applied}


# ------------------------------------------------------------------------------------------------- paper set
class FoldRanker:
    def __init__(self, seed, fold, held, rows, emb_all, exclude, fam_kind, CR, fold_dir):
        import hybrid
        import numpy as np
        import v21
        self.hybrid, self.v21, self.np = hybrid, v21, np
        out = Path(fold_dir) / f'seed{seed}' / f'fold{fold}'
        out.mkdir(parents=True, exist_ok=True)
        text = '\n'.join(sorted(held)) + '\n'
        digest = hashlib.sha256(text.encode()).hexdigest()
        stamp = out / 'build.sha256'
        if not stamp.exists() or stamp.read_text().strip() != digest or not (out / 'entity_embeddings.npy').exists():
            (out / 'heldout_paper_keys.txt').write_text(text, encoding='utf-8')
            r = subprocess.run([sys.executable, str(ROOT / 'v2_entities_pipeline.py'), '--hold-out',
                                str(out / 'heldout_paper_keys.txt'), '--out-dir', str(out)], capture_output=True, text=True)
            assert r.returncode == 0, r.stderr[-2000:]
            stamp.write_text(digest)
        train = rows[~rows['paper_key'].isin(held)]
        self.idx = hybrid.Index.from_holdout(out, train)
        self.clean = v21.clean_index(self.idx, train, exclude)
        self.knn = v21.PaperKNN(emb_all, train, exclude)
        self.K, self.fam_kind = RECORDED_K[seed][fold], fam_kind
        self.pop = v21.popularity_order(self.clean)
        tr = CR[CR['fold'] != fold]
        self.stacker = v21.Stacker().fit(tr[v21.FEATURES], tr['label'])
        self.seen = set(self.idx.fam.values())

    def rank(self, texts):
        import blend as bl
        V = self.hybrid.encode_queries(texts)
        PS = self.knn.paper_sims(V)
        votes = [self.knn.votes(PS[i], self.K) for i in range(len(texts))]
        cands, _ = self.v21.candidate_features(self.clean, texts, V, votes, self.fam_kind)
        full = self.idx.rank_full(texts, V)
        out = []
        for c, fr in zip(cands, full):
            p = self.stacker.proba([[x[f] for f in self.v21.FEATURES] for x in c]) if c else []
            st = [x['family_id'] for x, _ in sorted(zip(c, p), key=lambda z: (-z[1], z[0]['family_id']))]
            stacked = st + [f for f in self.pop if f not in set(st)]
            out.append({'stacked': stacked, 'blend': bl.blend([f['family_id'] for f in fr['families']], st, 0.5, self.pop)})
        return out


def paper(args):
    import evaluate as ev
    import numpy as np
    import pandas as pd
    import v21
    rows, aliases, fams = ev.load()
    exclude = v21.excluded_entities()
    emb_all = np.load(ROOT / 'paper_embeddings.npy')
    fam_kind = {f: x['family_kind'] for f, x in fams.items()}
    by_paper = {k: g for k, g in rows.groupby('paper_key')}
    qtext = {k: ev.build_query(g, aliases) for k, g in by_paper.items()}
    out = {}
    for seed in args.seeds:
        papers = pd.read_csv(FOLDS_FILE[seed], dtype={'fold': int}, keep_default_na=False)
        CR = pd.read_csv(EV / f'candidates_v21_seed{seed}.csv', keep_default_na=False)
        old_s = pd.read_csv(EV / f'results_v21_seed{seed}.csv', keep_default_na=False)
        old_s = dict(zip(old_s[old_s.system == 'stacked'].paper_key, old_s[old_s.system == 'stacked'].top5))
        old_b = pd.read_csv(ROOT / f'retrieval_v2/v22/results_v22_seed{seed}.csv', keep_default_na=False)
        old_b = dict(zip(old_b[old_b.system == 'blend lambda=0.5'].key, old_b[old_b.system == 'blend lambda=0.5'].top5))
        Q = []                                                         # (key, fold, gold, ranker)
        rankers = {}
        for fold in range(5):
            held = set(papers.loc[papers.fold == fold, 'paper_key'])
            rk = FoldRanker(seed, fold, held, rows, emb_all, exclude, fam_kind, CR, args.fold_dir)
            rankers[fold] = rk
            for k in sorted(held):
                g = set(by_paper[k]['family_id']) & rk.seen
                if g:
                    Q.append((k, fold, g))
            print(f'seed {seed} fold {fold}: index built; scored so far {len(Q)}', flush=True)
        if args.subsample and args.subsample < len(Q):
            Q = sorted(random.Random(42).sample(Q, args.subsample))
        keys = [q[0] for q in Q]
        clean = [qtext[k] for k in keys]
        rng = random.Random(seed)
        typo, logs = zip(*[inject_typos(t, rng) for t in clean])
        conds = {'clean': clean, 'clean_norm': [normalise(t, verified_only=args.verified_only).augmented for t in clean],
                 'typo': list(typo)}
        conds['typo_norm'] = [normalise(t, verified_only=args.verified_only).augmented for t in typo]
        ranked = {c: [None] * len(Q) for c in conds}
        for fold in range(5):
            ii = [i for i, q in enumerate(Q) if q[1] == fold]
            base = rankers[fold].rank([clean[i] for i in ii])
            for i, r in zip(ii, base):
                ranked['clean'][i] = r
            for c in ('clean_norm', 'typo', 'typo_norm'):
                todo = [i for i in ii if conds[c][i] != clean[i]]            # unchanged text -> the clean ranking
                done = dict(zip(todo, rankers[fold].rank([conds[c][i] for i in todo]))) if todo else {}
                for i in ii:
                    ranked[c][i] = done.get(i, ranked['clean'][i])
            print(f'seed {seed} fold {fold}: ranked {len(ii)} queries', flush=True)
        repro = {'n': len(Q), 'stacked_top5_equal_recorded': sum(';'.join(r['stacked'][:5]) == old_s[k] for k, r in zip(keys, ranked['clean'])),
                 'blend_top5_equal_recorded': sum(';'.join(r['blend'][:5]) == old_b[k] for k, r in zip(keys, ranked['clean']))}
        print('reproduction', repro, flush=True)
        if repro['stacked_top5_equal_recorded'] != len(Q) or repro['blend_top5_equal_recorded'] != len(Q):
            print('STOP: the harness does not reproduce the recorded clean top 5s; no metric is reported.')
            out[f'seed{seed}'] = {'reproduction': repro, 'stopped': True}
            continue
        import evaluate as ev2
        m = {c: {s: [ev2.per_query(r[s][:10], q[2]) for r, q in zip(ranked[c], Q)] for s in ('blend', 'stacked')} for c in conds}
        col = lambda c, s, k: [x[k] for x in m[c][s]]
        res = {'reproduction': repro, 'n': len(Q), 'subsample': args.subsample or None,
               'metric1_false_corrections_clean': false_corrections(clean, keys, args.verified_only),
               'typo_injection': {'seed': seed, 'n_typos': sum(len(l) for l in logs)}, 'systems': {}}
        for s in ('blend', 'stacked'):
            res['systems'][s] = {
                'means': {c: {k: sum(col(c, s, k)) / len(Q) for k in METRICS} for c in conds},
                'metric3_harm': {k: paired(col('clean', s, k), col('clean_norm', s, k)) for k in METRICS},
                'metric2_drop': {k: paired(col('typo', s, k), col('clean', s, k)) for k in ('hit@5', 'mrr')},
                'metric2_recovered': {k: paired(col('typo', s, k), col('typo_norm', s, k)) for k in ('hit@5', 'mrr')},
                'metric2_recovery_ratio_hit5': recovery_ratio(col('clean', s, 'hit@5'), col('typo', s, 'hit@5'), col('typo_norm', s, 'hit@5'))}
        res['typo_examples'] = [{'key': k, 'typos': l} for k, l in list(zip(keys, logs))[:20]]
        out[f'seed{seed}'] = res
    return out


# ------------------------------------------------------------------------------------------------- dev final
def dev_final(args):
    from run_step1_eval import Ranker
    Q = list(csv.DictReader(open(EV / 'queries_v2.csv', encoding='utf-8')))
    texts = [q['query_text'] for q in Q]
    golds = [{x.strip() for x in q['gold_families'].split(';') if x.strip()} for q in Q]
    norm = [normalise(t, verified_only=args.verified_only) for t in texts]
    rk = Ranker()
    base = rk.run(texts, golds)
    nrm = rk.run([n.augmented for n in norm], golds)
    res = {'n': len(Q), 'systems': {}, 'applied_changes': [], 'suggestions': [],
           'metric1_style_false_corrections': false_corrections(texts, [q['query_id'] for q in Q], args.verified_only)}
    for s in ('blend', 'stacked'):
        t = {k: {'baseline': sum(r[k] for r in base[s]) / len(Q), 'normalised': sum(r[k] for r in nrm[s]) / len(Q),
                 **paired([r[k] for r in base[s]], [r[k] for r in nrm[s]])} for k in METRICS}
        t['gold_moves'] = [{'query_id': q['query_id'], 'gold_entered_top5': sorted(g & (set(n['top5']) - set(b['top5']))),
                            'gold_left_top5': sorted(g & (set(b['top5']) - set(n['top5']))), 'hit5': [b['hit@5'], n['hit@5']]}
                           for q, g, b, n in zip(Q, golds, base[s], nrm[s]) if set(b['top5']) & g != set(n['top5']) & g]
        res['systems'][s] = t
    for q, n in zip(Q, norm):
        res['applied_changes'] += [{'query_id': q['query_id'], **c} for c in n.changes]
        res['suggestions'] += [{'query_id': q['query_id'], **c} for c in n.suggestions]
    return res


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--paper', action='store_true')
    g.add_argument('--dev-final', action='store_true')
    ap.add_argument('--verified-only', action='store_true')
    ap.add_argument('--seeds', type=int, nargs='+', default=[42, 43])
    ap.add_argument('--subsample', type=int, default=0, help='seeded random subsample (>= 300) of scored queries per seed')
    ap.add_argument('--fold-dir', default=str(Path(tempfile.gettempdir()) / 'v24_fold_indexes'))
    a = ap.parse_args()
    assert not (a.subsample and a.subsample < 300), 'subsample must be at least 300'
    assert 'retrieval_v2' not in Path(a.fold_dir).resolve().parts, 'fold indexes must not be written under retrieval_v2/'
    rules = rule_check()
    head = {'label': label(a.verified_only), 'module_version': VERSION, 'rule_sha256': rules,
            'verified_only': a.verified_only, 'bootstrap': {'resamples': 10000, 'seed': 42}}
    if a.verified_only:
        print('note: --verified-only uses only verified glossary entries and variant pairs')
    res = {**head, **(paper(a) if a.paper else dev_final(a))}
    name = ('results_step1b_paper' if a.paper else 'results_step1b_dev') + ('_verified' if a.verified_only else '') + '.json'
    (ROOT / 'v24' / name).write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float) + '\n', encoding='utf-8')
    print(f'wrote v24/{name}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
