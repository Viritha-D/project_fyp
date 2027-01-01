"""Lookups for v24/hints/algorithms_by_family.json (Step 5B): benchmark family -> algorithms reported on it.

Default OFF: app.py does not import this module. Standard library only. Counts say how often papers report using an
algorithm on a family, never which performed best; winners are not extractable from the source.
"""
import json
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent / 'algorithms_by_family.json'


@lru_cache(maxsize=4)
def _load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def find_family(query, path=None):
    """Family ids matching a family id (exact) or a family name (case-insensitive, exact)."""
    d = _load(str(path or DATA))
    q = str(query).strip()
    if q in d['families']:
        return [q]
    return sorted(fid for fid, f in d['families'].items() if f['name'].strip().lower() == q.lower())


def get_family_algorithms(family, path=None):
    """Algorithms most often reported on a benchmark family, with paper counts, plus a text block."""
    d = _load(str(path or DATA))
    ids = find_family(family, path)
    if len(ids) != 1:
        msg = (f'"{family}" matches several families: {", ".join(ids)}; use a family id.' if ids else
               f'"{family}" is not a benchmark family with rows from at least {d["min_papers"]} papers.')
        return {'found': False, 'query': str(family), 'candidates': ids, 'text': msg}
    fid = ids[0]
    f = d['families'][fid]
    lines = [f"Algorithms most often reported on {f['name']} ({fid}), from {f['n_papers']} papers. Counts say how often "
             'papers reported using them, not which performed best; the source does not record winners.']
    for i, a in enumerate(f['algorithms'], 1):
        lines.append(f"{i}. {a['label']}: reported in {a['n_papers']} papers.")
    if not f['algorithms']:
        lines.append(f"No algorithm is reported on it in at least {d['min_papers']} papers.")
    if f['algorithms_under_5_papers']:
        lines.append(f"{f['algorithms_under_5_papers']} other algorithms are each reported on it in fewer than "
                     f"{d['min_papers']} papers and are not listed.")
    return {'found': True, 'family_id': fid, 'name': f['name'], 'n_papers': f['n_papers'],
            'algorithms': [{k: v for k, v in a.items() if k != 'rows'} for a in f['algorithms']],
            'algorithms_under_5_papers': f['algorithms_under_5_papers'], 'winners_extractable': d['winners_extractable'],
            'text': '\n'.join(lines)}
