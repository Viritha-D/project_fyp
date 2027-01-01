"""Run the held-out formula set ONCE (STEP5_CRITERIA.md 7(d)) and write v24/ela/results_step5.json.

Refuses to overwrite an existing results file, so a second run needs a deliberate manual step.
Usage: python v24/ela/run_heldout.py
"""
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ela  # noqa: E402

OUT = HERE / 'results_step5.json'


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(mid - half, 4), round(mid + half, 4)]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    if OUT.exists():
        sys.exit(f'{OUT} exists; the held-out set is run once only.')
    held = json.loads((HERE / 'heldout_v1.json').read_text(encoding='utf-8'))
    ref = ela.load_reference()
    rows, top1, top3 = [], 0, 0
    for it in held['items']:
        out = ela.analyse(it['formula'], it['lower'], it['upper'], reference=ref)
        got = [c['family_id'] for c in out.get('closest', [])]
        rank = got.index(it['family_id']) + 1 if it['family_id'] in got else None
        top1 += rank == 1
        top3 += rank is not None
        rows.append({'id': it['id'], 'family_id': it['family_id'], 'family_name': it['family_name'],
                     'variant': it['variant'], 'dimension': it['dimension'], 'ok': out['ok'],
                     'reason': out.get('reason'), 'rank_of_true_family': rank, 'closest': out.get('closest', []),
                     'features': out.get('features')})
    n = len(rows)
    res = {'version': ela.VERSION, 'rule': 'STEP5_CRITERIA.md 7(d): run once; reported as information, not pass/fail',
           'inputs_sha256': {p: sha(HERE / p) for p in ('heldout_v1.json', 'reference_features.json', 'ela.py',
                                                          'formula.py', 'functions.py')},
           'n_items': n, 'excluded_not_in_knowledge_base': len(held['excluded_not_in_knowledge_base']),
           'rejected_by_parser_or_sampler': sum(not r['ok'] for r in rows),
           'top3': {'k': top3, 'n': n, 'rate': round(top3 / n, 4), 'wilson95': wilson(top3, n)},
           'top1': {'k': top1, 'n': n, 'rate': round(top1 / n, 4), 'wilson95': wilson(top1, n)},
           'misses_top3': [r['id'] for r in rows if r['rank_of_true_family'] is None],
           'items': rows}
    OUT.write_text(json.dumps(res, indent=1, sort_keys=True) + '\n', encoding='utf-8')
    print(json.dumps({k: res[k] for k in ('n_items', 'rejected_by_parser_or_sampler', 'top3', 'top1',
                                          'misses_top3')}, indent=1))


if __name__ == '__main__':
    main()
