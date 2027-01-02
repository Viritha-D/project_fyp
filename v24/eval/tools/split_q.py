"""
Split the question set into development and sealed parts (v24/eval/EVAL_PLAN.md section 4).

Uses question ids and groups only (the author comes from the id prefix); it never reads labels, question text or any
other field. Random with the fixed seed 2027, stratified by group and author: in each (group, author) cell the
development count is 0.4 x n rounded half-up, the rest are sealed. Deterministic: the same input gives a
byte-identical split.json.

Usage: python v24/eval/tools/split_q.py --questions q_all.json --out split.json
"""
import argparse
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402


def split(id_groups, seed=C.SPLIT_SEED, share=C.DEV_SHARE):
    """id_groups: iterable of (question_id, group). Returns (development ids, sealed ids, per-cell counts)."""
    pairs = list(id_groups)
    ids = [i for i, _ in pairs]
    if len(set(ids)) != len(ids):
        raise SystemExit('duplicate question ids: resolve them before splitting')
    cells = defaultdict(list)
    for qid, g in pairs:
        a = C.author_of(qid)
        if a is None or g not in C.GROUPS:
            raise SystemExit(f'cannot split {qid!r}: unknown author or group {g!r}')
        cells[(g, a)].append(qid)
    rng = random.Random(seed)
    dev, sealed, counts = [], [], {}
    for key in sorted(cells):
        members = sorted(cells[key])
        rng.shuffle(members)
        k = C.round_half_up(share * len(members))
        dev += members[:k]
        sealed += members[k:]
        counts[f'{key[0]}|{key[1]}'] = {'n': len(members), 'development': k, 'sealed': len(members) - k}
    return sorted(dev), sorted(sealed), counts


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--questions', required=True, help='q_all.json from clean_round1.py')
    ap.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    rows = C.read_json(a.questions)
    dev, sealed, counts = split((r['question_id'], r['group']) for r in rows)
    doc = {'rule': 'EVAL_PLAN.md section 4: seed 2027, stratified by group and author, development = round-half-up('
                   '0.4 x n) per cell, rest sealed; ids and groups only',
           'seed': C.SPLIT_SEED, 'input_sha256': C.sha256_file(a.questions), 'development': dev, 'sealed': sealed,
           'counts': {'development': len(dev), 'sealed': len(sealed), 'by_cell': counts}}
    h = C.write_json(a.out, doc)
    print(f'development {len(dev)}, sealed {len(sealed)}; split.json sha256 {h}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
