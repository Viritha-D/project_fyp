"""Write v24/ela/heldout_v1.json, the held-out formula set of STEP5_CRITERIA.md 7(d). Builds strings only.

Usage: python v24/ela/make_heldout.py [--out PATH]
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from functions import FAMILIES, HELDOUT_DIMS, plain, shifted  # noqa: E402

ROOT = HERE.parents[1]


def build():
    known = {f['family_id'] for f in json.loads((ROOT / 'families_v5.json').read_text(encoding='utf-8'))}
    items, excluded = [], []
    for k, (fid, name, gen, (lo, hi)) in enumerate(FAMILIES):
        for variant, dim in (('A_plain', HELDOUT_DIMS[k % 4]), ('B_shifted_scaled', HELDOUT_DIMS[(k + 2) % 4])):
            if variant == 'A_plain':
                formula = gen(dim, plain)
            else:
                formula = f'3*({gen(dim, shifted(lo, hi))}) + 100'
            item = {'id': f'{fid}_{variant}_d{dim}', 'family_id': fid, 'family_name': name, 'variant': variant,
                    'dimension': dim, 'lower': lo, 'upper': hi, 'formula': formula}
            (items if fid in known else excluded).append(item)
    return {'description': 'Held-out formula set, STEP5_CRITERIA.md 7(d). Labels come from the standard definitions. '
                           'Written and committed before the feature extractor exists; run once.',
            'n_items': len(items), 'excluded_not_in_knowledge_base': excluded, 'items': items}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=str(HERE / 'heldout_v1.json'))
    a = ap.parse_args()
    Path(a.out).write_text(json.dumps(build(), indent=1, ensure_ascii=True) + '\n', encoding='utf-8')
    print(a.out)


if __name__ == '__main__':
    main()
