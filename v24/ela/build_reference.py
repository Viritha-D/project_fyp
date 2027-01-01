"""Build v24/ela/reference_features.json: 17 textbook families x d in {2, 5, 10, 20} (STEP5_CRITERIA.md section 6).

Usage: python v24/ela/build_reference.py [--out PATH] | --check   (--check rebuilds in memory and compares exactly)
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ela  # noqa: E402
from functions import FAMILIES, REFERENCE_DIMS, plain  # noqa: E402


def build():
    entries = []
    for fid, name, gen, (lo, hi) in FAMILIES:
        for d in REFERENCE_DIMS:
            _, feat = ela.measure(gen(d, plain), lo, hi)
            entries.append({'family_id': fid, 'family_name': name, 'dimension': d, 'lower': lo, 'upper': hi,
                            'features': feat})
    return {'version': ela.VERSION, 'seed': ela.SEED, 'features': list(ela.FEATURES),
            'families': [[fid, name] for fid, name, _, _ in FAMILIES], 'dimensions': list(REFERENCE_DIMS),
            'entries': entries}


def dumps(obj):
    return json.dumps(obj, sort_keys=True, indent=1) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=str(HERE / 'reference_features.json'))
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    text = dumps(build())
    if a.check:
        same = Path(a.out).read_text(encoding='utf-8') == text
        print('reference rebuild identical' if same else 'REFERENCE DIFFERS')
        sys.exit(0 if same else 1)
    Path(a.out).write_text(text, encoding='utf-8')
    print(a.out)


if __name__ == '__main__':
    main()
