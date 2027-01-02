"""Rank the regression queries with the function the app's live search uses for ranking,
recommend_v23.recommend_v23(query, k=5) (called by app/live.py), no v24 module imported. Writes JSON to OUT."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # repository root
for p in ('retrieval_v2', 'retrieval_v2/evaluation', 'retrieval_v2/v22', 'app'):
    sys.path.insert(0, f'{ROOT}/{p}')
OUT = os.environ['REG_OUT']


def main():
    import core
    import recommend_v23
    actual, expected, ok = core.frozen_hash_status()
    assert ok, 'frozen hash mismatch'
    qs = json.load(open(f'{ROOT}/v24/regression/regression_queries.json', encoding='utf-8'))
    out = []
    for q in qs['queries']:
        r = recommend_v23.recommend_v23(q['text'], k=5)
        out.append({'id': q['id'], 'top5': [{'family_id': f['family_id'], 'score': f['probability']}
                                            for f in r['families']]})
    assert not any(m.startswith(('normalise', 'understand', 'hints', 'ela', 'family_algorithms'))
                   for m in sys.modules), 'a v24 module was imported'
    doc = {'function': 'retrieval_v2/recommend_v23.py recommend_v23(query, k=5)', 'recommend_v23_sha256': actual,
           'n_queries': len(out), 'results': out}
    open(OUT, 'w', encoding='utf-8').write(json.dumps(doc, indent=1, sort_keys=True) + '\n')
    print('wrote', OUT)
