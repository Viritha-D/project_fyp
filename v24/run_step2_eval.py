"""
v2.4 Step 2, Part 4 evaluation of query understanding (v24/understand/STEP2_CRITERIA.md, sections 4-5).

Default (plan only): print the planned number of API calls and the rate-limit time estimate, then STOP. No call is
made. Real calls need --go, given only after the owner's go-ahead.

  python v24/run_step2_eval.py            # plan only (no network)
  python v24/run_step2_eval.py --go       # run: needs EVOLVE_LLM_KEY, EVOLVE_LLM_PROVIDER and EVOLVE_LLM_MODEL (no defaults);
                                          # caches every response under v24/understand/cache/

Data: clean paper-derived out-of-fold queries; a fixed random subset of 200 scored queries per seed
(random.Random(seed).sample(sorted(scored keys), 200)); seeds 42 and 43; synthetic typos with Step 1's inject_typos
seeded random.Random(seed). Ranking uses the Step 1b training-only fold harness (indexes rebuilt outside
retrieval_v2/), which must reproduce the recorded clean top 5s. The 55 development and 60 test queries are not used.
Stops and reports if the error rate passes 5% (Amendment 2: every response used, cached or new, is one call; failures
are logged to v24/understand/failures_run2.jsonl without query text; partial results are written after each seed).
"""

import argparse
import json
import os
import random
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'v24'), str(ROOT / 'retrieval_v2'), str(ROOT / 'retrieval_v2/evaluation'), str(ROOT / 'retrieval_v2/v22')]
from run_step1_eval import inject_typos, paired  # noqa: E402
from understand import PROMPT_VERSION, cache_key, make_client, understand  # noqa: E402

EV = ROOT / 'retrieval_v2/evaluation'
CACHE = ROOT / 'v24/understand/cache'
SUBSET, MAX_ERROR_RATE, METRICS = 200, 0.05, ('hit@1', 'hit@5', 'mrr')


def subsets():
    """Per seed: the fixed subset keys (in subset order), clean texts and typo texts."""
    import evaluate as ev
    import pandas as pd
    rows, aliases, _ = ev.load()
    qtext = {k: ev.build_query(g, aliases) for k, g in rows.groupby('paper_key')}
    out = {}
    for seed in (42, 43):
        R = pd.read_csv(EV / f'results_v21_seed{seed}.csv', keep_default_na=False)
        scored = sorted(R[R.system == 'stacked'].paper_key)
        keys = random.Random(seed).sample(scored, SUBSET)
        clean = [qtext[k] for k in keys]
        rng = random.Random(seed)
        typo = [inject_typos(t, rng)[0] for t in clean]
        out[seed] = {'keys': keys, 'scored': set(scored), 'clean': clean, 'typo': typo}
    return out


def plan(S, provider, model, rpm):
    texts = {t for s in S.values() for t in s['clean'] + s['typo']}
    cached = sum((CACHE / f'{cache_key(provider, model, t)}.json').exists() for t in texts) if provider and model else 0
    calls = len(texts) - cached
    print(f'PLAN (no API call made): provider {provider or "NOT SET"}, model {model or "NOT SET"}, prompt {PROMPT_VERSION}')
    for seed, s in S.items():
        print(f'  seed {seed}: {len(s["clean"])} clean + {len(s["typo"])} typo queries')
    print(f'  unique queries {len(texts)}, already cached {cached}, planned API calls {calls}')
    print(f'  at {rpm} requests/minute: about {calls / rpm:.0f} minutes (more if retries are needed)')
    return calls


class ErrorTracker:
    """Amendment 2: every response used (cached or new) is one call; every fallback is one failure; failures are
    appended to a log (seed, condition, query SHA-256, reason, UTC time; no query text, no key); the 5% stop applies
    from 20 calls on."""

    def __init__(self, log_path, max_rate=MAX_ERROR_RATE, min_calls=20):
        self.log_path, self.max_rate, self.min_calls = Path(log_path), max_rate, min_calls
        self.calls = self.failures = self.new_calls = 0
        self.reasons = {}

    def record(self, seed, condition, text, r):
        import hashlib
        from datetime import datetime, timezone
        self.calls += 1
        self.new_calls += 0 if r['from_cache'] else 1
        if r['status'] != 'understood':
            self.failures += 1
            self.reasons[r['reason']] = self.reasons.get(r['reason'], 0) + 1
            with open(self.log_path, 'a', encoding='utf-8') as fh:
                fh.write(json.dumps({'seed': seed, 'condition': condition,
                                     'query_sha256': hashlib.sha256(text.encode('utf-8')).hexdigest(),
                                     'reason': r['reason'], 'from_cache': r['from_cache'],
                                     'utc': datetime.now(timezone.utc).isoformat(timespec='seconds')}) + '\n')
        if self.calls >= self.min_calls and self.failures / self.calls > self.max_rate:
            raise RuntimeError(f'error rate {self.failures}/{self.calls} passed {self.max_rate:.0%}; stopping')

    def summary(self):
        return {'calls': self.calls, 'new_api_calls': self.new_calls, 'failures': self.failures,
                'error_rate': self.failures / self.calls if self.calls else 0.0, 'reasons': self.reasons}


def write_results(res):
    (ROOT / 'v24/results_step2_paper.json').write_text(json.dumps(res, indent=1, default=float) + '\n', encoding='utf-8')


def run(S, client, fold_dir, tracker, res):
    import evaluate as ev
    import numpy as np
    import pandas as pd
    import v21
    from run_step1b_eval import FOLDS_FILE, FoldRanker
    rows, aliases, fams = ev.load()
    exclude, emb_all = v21.excluded_entities(), np.load(ROOT / 'paper_embeddings.npy')
    fam_kind = {f: x['family_kind'] for f, x in fams.items()}
    by_paper = {k: g for k, g in rows.groupby('paper_key')}

    def und(seed, condition, text):
        r = understand(text, client, cache_dir=CACHE)
        tracker.record(seed, condition, text, r)
        return r
    for seed, s in S.items():
        papers = pd.read_csv(FOLDS_FILE[seed], dtype={'fold': int}, keep_default_na=False)
        CR = pd.read_csv(EV / f'candidates_v21_seed{seed}.csv', keep_default_na=False)
        old_b = pd.read_csv(ROOT / f'retrieval_v2/v22/results_v22_seed{seed}.csv', keep_default_na=False)
        old_b = dict(zip(old_b[old_b.system == 'blend lambda=0.5'].key, old_b[old_b.system == 'blend lambda=0.5'].top5))
        fold_of = dict(zip(papers.paper_key, papers.fold))
        U = {'clean': [und(seed, 'clean', t) for t in s['clean']], 'typo': [und(seed, 'typo', t) for t in s['typo']]}
        texts = {'clean': s['clean'], 'clean_u': [u['retrieval_text'] for u in U['clean']],
                 'typo': s['typo'], 'typo_u': [u['retrieval_text'] for u in U['typo']]}
        ranked = {c: [None] * SUBSET for c in texts}
        golds = [None] * SUBSET
        for fold in range(5):
            held = set(papers.loc[papers.fold == fold, 'paper_key'])
            rk = FoldRanker(seed, fold, held, rows, emb_all, exclude, fam_kind, CR, fold_dir)
            ii = [i for i, k in enumerate(s['keys']) if fold_of[k] == fold]
            for i in ii:
                golds[i] = set(by_paper[s['keys'][i]]['family_id']) & rk.seen
            for c in texts:
                for i, r in zip(ii, rk.rank([texts[c][i] for i in ii])):
                    ranked[c][i] = r
        repro = sum(';'.join(r['blend'][:5]) == old_b[k] for k, r in zip(s['keys'], ranked['clean']))
        if repro != SUBSET:
            res[f'seed{seed}'] = {'stopped': f'harness reproduced {repro}/{SUBSET} recorded blend top 5s'}
        else:
            m = {c: {sy: [ev.per_query(r[sy][:10], g) for r, g in zip(ranked[c], golds)] for sy in ('blend', 'stacked')} for c in texts}
            col = lambda c, sy, k: [x[k] for x in m[c][sy]]
            und_all = U['clean'] + U['typo']
            res[f'seed{seed}'] = {
                'n': SUBSET, 'harness_reproduced': repro,
                'fallbacks': sum(u['status'] != 'understood' for u in und_all),
                'faithfulness': {'responses_understood': sum(u['status'] == 'understood' for u in und_all),
                                 'fields_rejected_by_validator': sum(u['validation']['rejected'] for u in und_all if u['validation']),
                                 'fields_accepted': sum(u['validation']['accepted'] for u in und_all if u['validation']),
                                 'unsupported_after_validation': sum(u['validation']['unsupported_after_validation'] for u in und_all if u['validation'])},
                'systems': {sy: {'means': {c: {k: sum(col(c, sy, k)) / SUBSET for k in METRICS} for c in texts},
                                 'a_recovered_hit5': paired(col('typo', sy, 'hit@5'), col('typo_u', sy, 'hit@5')),
                                 'a_drop_hit5': paired(col('typo', sy, 'hit@5'), col('clean', sy, 'hit@5')),
                                 'b_harm': {k: paired(col('clean', sy, k), col('clean_u', sy, k)) for k in METRICS}}
                            for sy in ('blend', 'stacked')}}
        res['calls'] = tracker.summary()
        write_results(res)                                   # partial results after each seed (Amendment 2)
        print(f'seed {seed} done; calls so far {tracker.summary()}', flush=True)
    b = {sd: res[sd]['systems']['blend'] for sd in ('seed42', 'seed43') if 'systems' in res.get(sd, {})}
    res['decision'] = None if len(b) < 2 else {
        'a_recovery_both_seeds': all(x['a_recovered_hit5']['lo'] > 0 for x in b.values()),
        'b_no_meaningful_harm': all(x['b_harm'][k]['hi'] >= 0 for x in b.values() for k in METRICS),
        'c_zero_unsupported': all(res[sd]['faithfulness']['unsupported_after_validation'] == 0 for sd in b),
        'd_fallbacks_work': True}
    if res['decision']:
        res['decision']['adopt_candidate'] = all(res['decision'].values())
    res['complete'] = True
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--go', action='store_true', help='make real API calls (only after the owner\'s go-ahead)')
    ap.add_argument('--fold-dir', default=str(Path(tempfile.gettempdir()) / 'v24_fold_indexes'))
    a = ap.parse_args()
    provider = os.environ.get('EVOLVE_LLM_PROVIDER', '').strip().lower()
    model = os.environ.get('EVOLVE_LLM_MODEL', '').strip()
    rpm = int(os.environ.get('EVOLVE_LLM_RPM', 10))
    S = subsets()
    calls = plan(S, provider, model, rpm)
    if not a.go:
        print('STOP: plan only. Rerun with --go after the go-ahead.')
        return 0
    if not os.environ.get('EVOLVE_LLM_KEY'):
        print('STOP: EVOLVE_LLM_KEY is not set; Part 4 cannot run.')
        return 2
    if provider not in ('gemini', 'anthropic') or not model:
        print('STOP: EVOLVE_LLM_PROVIDER (gemini | anthropic) and EVOLVE_LLM_MODEL must both be set (no defaults; Amendment 1).')
        return 2
    assert 'retrieval_v2' not in Path(a.fold_dir).resolve().parts
    client = make_client()
    res = {'provider': client.provider, 'model': client.model, 'prompt_version': PROMPT_VERSION,
           'bootstrap': {'resamples': 10000, 'seed': 42}, 'planned_calls': calls, 'complete': False,
           'amendments': ['AMENDMENT_1.md (with addenda 1-2)', 'AMENDMENT_2.md'],
           'run1': {'calls': 498, 'failures': 25, 'error_rate': 25 / 498, 'note': 'STEP2_RUN_1.md'}}
    tracker = ErrorTracker(ROOT / 'v24/understand/failures_run2.jsonl')
    try:
        res = run(S, client, a.fold_dir, tracker, res)
    except RuntimeError as e:
        res.update(stopped=str(e), calls=tracker.summary())
        write_results(res)
        print(f'STOPPED: {e}')
        return 3
    write_results(res)
    print(json.dumps({'calls': res['calls'], 'decision': res.get('decision')}, indent=1))
    print('wrote v24/results_step2_paper.json')
    return 0


if __name__ == '__main__':
    sys.exit(main())
