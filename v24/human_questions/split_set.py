"""
Split a LOCKED, labelled question set into a development part and a sealed part. Stratified by `kind`, with a fixed
seed. Writes the two ID lists (the `code` of each question). Standard library only.

Refuses to run unless:
  - the lock note exists (written by lock_set.py), and its SHA-256 matches the file now;
  - every row has `code` and `kind`, and the codes are unique;
  - the output ID lists do not exist yet (no overwrite).

Per kind, codes are sorted, shuffled with random.Random(seed), and the first round(n * dev_fraction) go to development
(default 1/3, i.e. about 50 of 150); the rest are sealed. The sealed part is run once, after the method is frozen.

Usage (do NOT run until the real set is collected, cleaned, labelled and locked):
  python v24/human_questions/split_set.py labelled_set.json --lock labelled_set.json.lock.json --out-dir split/
"""

import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lock_set import default_note, sha256_file  # noqa: E402


def split(path, lock_note=None, out_dir='.', seed=42, dev_fraction=1 / 3):
    path = Path(path)
    note = Path(lock_note) if lock_note else default_note(path)
    if not note.exists():
        raise RuntimeError(f'refusing to split: lock note {note} does not exist (run lock_set.py first)')
    rec = json.loads(note.read_text(encoding='utf-8'))
    if rec.get('sha256') != sha256_file(path):
        raise RuntimeError('refusing to split: the file changed since it was locked (SHA-256 differs)')
    rows = json.loads(path.read_text(encoding='utf-8'))
    if not all(isinstance(r, dict) and r.get('code') and r.get('kind') for r in rows):
        raise RuntimeError('refusing to split: every row needs a code and a kind')
    codes = [r['code'] for r in rows]
    if len(set(codes)) != len(codes):
        raise RuntimeError('refusing to split: duplicate codes')
    out_dir = Path(out_dir)
    dev_p, sealed_p = out_dir / 'dev_ids.json', out_dir / 'sealed_ids.json'
    for p in (dev_p, sealed_p):
        if p.exists():
            raise RuntimeError(f'refusing to overwrite {p}')
    by_kind = {}
    for r in rows:
        by_kind.setdefault(r['kind'], []).append(r['code'])
    rng = random.Random(seed)
    dev, sealed = [], []
    for kind in sorted(by_kind):
        c = sorted(by_kind[kind])
        rng.shuffle(c)
        k = round(len(c) * dev_fraction)
        dev += c[:k]
        sealed += c[k:]
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = {'source_file': path.name, 'source_sha256': rec['sha256'], 'seed': seed, 'dev_fraction': dev_fraction,
            'stratified_by': 'kind'}
    with open(dev_p, 'x', encoding='utf-8') as fh:
        fh.write(json.dumps({**meta, 'part': 'development', 'ids': sorted(dev)}, indent=1) + '\n')
    with open(sealed_p, 'x', encoding='utf-8') as fh:
        fh.write(json.dumps({**meta, 'part': 'sealed', 'ids': sorted(sealed)}, indent=1) + '\n')
    return sorted(dev), sorted(sealed)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('file')
    ap.add_argument('--lock')
    ap.add_argument('--out-dir', default='.')
    ap.add_argument('--seed', type=int, default=42)
    ap.add_argument('--dev-fraction', type=float, default=1 / 3)
    a = ap.parse_args()
    try:
        dev, sealed = split(a.file, a.lock, a.out_dir, a.seed, a.dev_fraction)
    except RuntimeError as e:
        print(f'REFUSED: {e}')
        return 2
    print(f'development {len(dev)}, sealed {len(sealed)} -> {a.out_dir}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
