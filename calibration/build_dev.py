"""
Regenerate per-query ranker outputs for the 55 development queries (queries_v2) with the frozen code, unedited:
recommend_v21.rank_batch (stacked candidates and probabilities) and recommend_v23.rank_batch_v23 (blend 0.5 ranking).
Also the full current trigger's feature-conflict flag (selflearn), for E+.

Checks that the regenerated top 5s equal results_queries_v2.csv (stacked) and results_v22_queries_v2.csv (blend 0.5).
The 60 independent-test queries are not read.

Writes calibration/dev_features.json.  Usage: python calibration/build_dev.py   (frozen environment, models cached)
"""

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'calibration'), str(ROOT / 'retrieval_v2'), str(ROOT / 'retrieval_v2/evaluation'),
                str(ROOT / 'retrieval_v2/v22')]
from signals import query_signals, stacked_order  # noqa: E402

EV = ROOT / 'retrieval_v2/evaluation'


def main():
    import recommend_v21
    import recommend_v23
    from selflearn.extract import extract
    from selflearn.matcher import conflicts_with_all
    from selflearn.profiles import build_family_profiles

    Q = list(csv.DictReader(open(EV / 'queries_v2.csv', encoding='utf-8')))
    texts = [q['query_text'] for q in Q]
    old = {}
    for r in csv.DictReader(open(EV / 'results_queries_v2.csv', encoding='utf-8')):
        old.setdefault(r['query_id'], {})[r['system']] = r
    old_blend = {r['key']: r for r in csv.DictReader(open(ROOT / 'retrieval_v2/v22/results_v22_queries_v2.csv', encoding='utf-8'))
                 if r['system'] == 'blend lambda=0.5'}
    rb = recommend_v21.rank_batch(texts)
    bl = recommend_v23.rank_batch_v23(texts)
    profiles = build_family_profiles()
    rows, mism = [], {'stacked_top5': 0, 'blend_top5': 0}
    for q, r, b in zip(Q, rb, bl):
        qid = q['query_id']
        gold = {g.strip() for g in q['gold_families'].split(';') if g.strip()}
        probs = {f: float(c['prob']) for f, c in r['cands'].items()}
        st = r['order']
        mism['stacked_top5'] += ';'.join(st[:5]) != old[qid]['stacked']['top5']
        okey = next((k for k in old_blend if k == qid or k.endswith(qid)), None)
        mism['blend_top5'] += okey is None or ';'.join(b[:5]) != old_blend[okey]['top5']
        sig1 = {s: old[qid][s]['top5'].split(';')[0] for s in ('popularity', 'bm25_only', 'dense_only', 'full_v2', 'paper_knn')}
        row = {'query_id': qid, 'group': old[qid]['stacked']['group'], 'query_text': q['query_text'],
               'blend': {**query_signals(probs, b, sig1, q['query_text']),
                         'hit1': int(b[0] in gold), 'hit5': int(bool(gold & set(b[:5])))},
               'stacked': {**query_signals(probs, st, sig1, q['query_text']),
                           'hit1': int(st[0] in gold), 'hit5': int(bool(gold & set(st[:5])))},
               'feature_conflict': bool(conflicts_with_all(extract(q['query_text']), profiles, b[:5]))}
        assert stacked_order(probs)[0] == st[0]
        rows.append(row)
    out = {'about': 'Development queries (queries_v2), regenerated with frozen rank_batch / rank_batch_v23. '
                    'Selection set: lambda and the trigger threshold 0.0134 were chosen on it.',
           'n': len(rows), 'top5_mismatches_vs_saved_results': mism, 'rows': rows}
    (ROOT / 'calibration/dev_features.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8')
    print(json.dumps({'n': len(rows), 'mismatches': mism,
                      'stacked hit@1/hit@5': [sum(r['stacked']['hit1'] for r in rows), sum(r['stacked']['hit5'] for r in rows)],
                      'blend hit@1/hit@5': [sum(r['blend']['hit1'] for r in rows), sum(r['blend']['hit5'] for r in rows)],
                      'blend p1 < 0.0134': sum(r['blend']['p1'] < 0.0134 for r in rows),
                      'feature_conflict': sum(r['feature_conflict'] for r in rows)}))


if __name__ == '__main__':
    sys.exit(main())
