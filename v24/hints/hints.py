"""
v2.4 Step 4 lookups over v24/hints/hints.json (built by build_hints.py). Standard library only.

Nothing here is called by the app or by the recommender; it has no effect on ranking. Every number is a count of
published papers or a value reported in them ("reported in N papers"), never a recommendation.

    get_family_hints(family)      family ID (F00123) or exact family name, case-insensitive
    get_algorithm_view(algorithm) any algorithm name; grouped with the pre-registered key (STEP4_CRITERIA.md section 5)
"""

import json
from functools import lru_cache
from pathlib import Path

HINTS = Path(__file__).resolve().parent / 'hints.json'
LABELS = {'dimensionality': 'Dimensionality',
          'max_evaluations_or_generations': 'Max evaluations or generations (the source does not say which)',
          'population_size': 'Population size'}
CAVEAT = ('The source never marks this field as missing, so values may include fill-ins from data extraction '
          'rather than settings stated in the paper.')


@lru_cache(maxsize=4)
def _load(path=str(HINTS)):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def _find_family(h, family):
    q = str(family).strip()
    if q in h['families']:
        return q
    ql = q.lower()
    hits = [fid for fid, f in h['families'].items() if f['name'].lower() == ql]
    return hits[0] if len(hits) == 1 else None


def _field_line(f, st):
    if not st['shown']:
        return f'- {LABELS[f]}: too few papers.'
    line = (f"- {LABELS[f]}: median {st['median']} (interquartile range {st['q1']} to {st['q3']}; "
            f"range {st['min']} to {st['max']}), reported in {st['n_papers']} papers.")
    if 'mode_value' in st:
        share = st['papers_reporting_mode'] / st['n_papers']
        line += (f" {share:.0%} of these papers report {st['mode_value']}, the most common value in the whole dataset. "
                 + CAVEAT)
    return line


def get_family_hints(family, path=None):
    """Structured settings for one benchmark family, plus a plain-English text block."""
    h = _load(str(path or HINTS))
    fid = _find_family(h, family)
    if fid is None:
        return {'found': False, 'query': str(family), 'text': f'No benchmark family matches "{family}".'}
    fam = h['families'][fid]
    fields = {f: {k: v for k, v in st.items() if k != 'rows'} for f, st in fam['fields'].items()}
    lines = [f"Experiment settings reported in published papers for {fam['name']} ({fid}). These are values papers "
             "reported, not recommendations; papers that did not state a setting are not counted."]
    lines += [_field_line(f, fam['fields'][f]) for f in LABELS]
    return {'found': True, 'family_id': fid, 'family_name': fam['name'], 'fields': fields,
            'source_rows': {f: st.get('rows', []) for f, st in fam['fields'].items()}, 'text': '\n'.join(lines)}


def get_algorithm_view(algorithm, path=None):
    """Benchmark families an algorithm family is most often tested on, with paper counts, plus a text block."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from build_hints import algorithm_key
    h = _load(str(path or HINTS))
    key = algorithm_key(algorithm)
    a = h['algorithms'].get(key) if key else None
    if a is None:
        return {'found': False, 'query': str(algorithm), 'key': key,
                'text': f'"{algorithm}" is not an algorithm family reported in at least {h["min_papers"]} papers.'}
    lines = [f"Benchmark families most often used with {a['label']} (names grouped: {', '.join(a['raw_names'])}), "
             f"from {a['n_papers']} papers. Counts say how often papers reported the pairing, not what to use."]
    for i, t in enumerate(a['top'], 1):
        lines.append(f"{i}. {t['family_name']} ({t['family_id']}): reported in {t['n_papers']} papers.")
    if not a['top']:
        lines.append('No benchmark family is reported with it in at least 5 papers.')
    if a['families_under_5_papers']:
        lines.append(f"{a['families_under_5_papers']} other benchmark families are each reported with it in fewer "
                     "than 5 papers and are not listed.")
    return {'found': True, 'key': key, 'label': a['label'], 'raw_names': a['raw_names'], 'n_papers': a['n_papers'],
            'top': [{k: v for k, v in t.items() if k != 'rows'} for t in a['top']],
            'families_under_5_papers': a['families_under_5_papers'], 'text': '\n'.join(lines)}
