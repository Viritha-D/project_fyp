"""
v2.4 Step 4: build experiment-setup hints and the algorithm view (rules: v24/hints/STEP4_CRITERIA.md).

Deterministic and standard library only. Reads master_dataset_clean.csv (read only; if the checkout holds a Git LFS
pointer, the verified local LFS object is read instead) and the recommender's existing mapping
(paper_to_entity_map_v2.csv -> entity_to_family_v5.csv, names from families_v5.json). Writes v24/hints/hints.json and
v24/hints/hints_manifest.json. No LLM, no network, no effect on ranking.

Usage: python v24/hints/build_hints.py [--out-dir v24/hints] [--check]
"""

import argparse
import csv
import hashlib
import io
import json
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
VERSION = 'v2.4-hints-1'
SOURCE = ROOT / 'master_dataset_clean.csv'
MAP = ROOT / 'paper_to_entity_map_v2.csv'
E2F = ROOT / 'entity_to_family_v5.csv'
FAMILIES = ROOT / 'families_v5.json'
GLOSSARY = ROOT / 'v24/normalise/glossary.json'
AMBIGUOUS = ROOT / 'v24/normalise/ambiguous.json'
MIN_PAPERS = 5
TOP_K = 5
FIELDS = {'dimensionality': 'Dimensionality',
          'max_evaluations_or_generations': 'Max_Evaluations_or_Generations',
          'population_size': 'Population_Size'}
CAVEAT_FIELDS = ('max_evaluations_or_generations', 'population_size')   # never marked missing in the source
NOT_REPORTED = {'', 'not reported', 'nr', 'n/a', 'na', 'unknown', 'none'}
LFS_HEAD = b'version https://git-lfs.github.com/spec/v1'

csv.field_size_limit(10 ** 9)


# ---------------------------------------------------------------------------------------------- source reading
def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def read_source(path=SOURCE):
    """Bytes of the CSV and how they were obtained. An LFS pointer is resolved to the local LFS object, whose SHA-256
    and size must equal the pointer's; nothing is ever written."""
    raw = Path(path).read_bytes()
    if not raw.startswith(LFS_HEAD):
        return raw, {'read_from': 'file', 'lfs_pointer': False}
    meta = dict(line.split(' ', 1) for line in raw.decode('ascii').strip().splitlines())
    oid = meta['oid'].split(':', 1)[1]
    size = int(meta['size'])
    obj = ROOT / '.git' / 'lfs' / 'objects' / oid[:2] / oid[2:4] / oid
    if not obj.exists():
        raise FileNotFoundError(f'{path} is a Git LFS pointer and the object {oid[:12]}... is not available locally '
                                '(run "git lfs pull" for this file)')
    data = obj.read_bytes()
    if len(data) != size or sha256_bytes(data) != oid:
        raise ValueError('local LFS object does not match its pointer (size or SHA-256)')
    return data, {'read_from': 'local LFS object (verified against the pointer)', 'lfs_pointer': True}


def load_rows(source=SOURCE):
    data, how = read_source(source)
    rows = list(csv.DictReader(io.StringIO(data.decode('utf-8'), newline='')))
    mp = list(csv.DictReader(open(MAP, newline='', encoding='utf-8')))
    if [m['paper_id'] for m in mp] != [r['Paper_ID'] for r in rows]:
        raise ValueError('paper_to_entity_map_v2.csv does not list the source rows in the same order')
    e2f = {r['entity_id']: r['family_id'] for r in csv.DictReader(open(E2F, newline='', encoding='utf-8'))}
    for r, m in zip(rows, mp):
        r['_paper_key'] = m['paper_key']
        r['_family'] = e2f.get(m['entity_id']) if m['resolution_method'] != 'no_benchmark_name' else None
    return rows, data, how


def family_names():
    return {f['family_id']: f['family_name'] for f in json.loads(FAMILIES.read_text(encoding='utf-8'))}


# ---------------------------------------------------------------------------------------------- strict parsers
_NUM = r'\d+(?:\.\d+)?(?:[eE]\+?\d+)?'
_DIM_UNIT = r'(?:\s*[dD]\b|\s+(?:decision\s+)?variables?\b|\s+dimensions?\b)?'
_SEP = r'\s*(?:,|;|/|&|\band\b)\s*'


def _to_int(tok):
    """Positive whole number from a token; decimals only in scientific notation that yields a whole number."""
    if '.' in tok and not re.search(r'[eE]', tok):
        return None
    try:
        v = float(tok) if re.search(r'[eE]', tok) else int(tok)
    except ValueError:
        return None
    if isinstance(v, float):
        if not v.is_integer():
            return None
        v = int(v)
    return v if v > 0 else None


def parse_value(raw, field):
    """(sorted list of positive ints, None) or (None, reason) with reason in
    {'not reported', 'variable', 'range', 'unparseable'}."""
    s = str(raw).strip()
    low = s.lower()
    if low in NOT_REPORTED:
        return None, 'not reported'
    if low.startswith('variable'):
        return None, 'variable'
    s = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', s)                   # thousands commas: 100,000 -> 100000
    unit = _DIM_UNIT if field == 'dimensionality' else ''
    item = rf'({_NUM}){unit}'
    if re.fullmatch(rf'{item}\s*(?:to|-|–|—)\s*{item}', s, flags=re.I):
        return None, 'range'
    vals = []
    for part in re.split(_SEP, s, flags=re.I):
        m = re.fullmatch(item, part, flags=re.I)
        v = _to_int(m.group(1)) if m else None
        if v is None:
            return None, 'unparseable'
        vals.append(v)
    return sorted(set(vals)), None


# ---------------------------------------------------------------------------------------------- statistics
def weighted_stats(paper_values):
    """paper_values: {paper_key: set of ints}. Each paper has weight 1 split over its values. Quantiles return the
    smallest reported value whose cumulative weight >= q * N (exact fractions)."""
    pts = defaultdict(Fraction)
    for vals in paper_values.values():
        for v in vals:
            pts[v] += Fraction(1, len(vals))
    n = len(paper_values)
    order = sorted(pts)

    def q(p):
        cum = Fraction(0)
        for v in order:
            cum += pts[v]
            if cum >= p * n:
                return v
        return order[-1]
    return {'n_papers': n, 'median': q(Fraction(1, 2)), 'q1': q(Fraction(1, 4)), 'q3': q(Fraction(3, 4)),
            'min': order[0], 'max': order[-1]}


def global_modes(rows):
    modes = {}
    for f, col in FIELDS.items():
        c = Counter()
        for r in rows:
            if r['_family']:
                vals, _ = parse_value(r[col], f)
                c.update(vals or [])
        modes[f] = min(c, key=lambda v: (-c[v], v)) if c else None
    return modes


def field_stat(rows_in_family, f, mode):
    """The displayed statistic of one family and field, or the 'too few papers' marker."""
    col = FIELDS[f]
    per_paper, support = defaultdict(set), []
    for r in rows_in_family:
        vals, _ = parse_value(r[col], f)
        if vals:
            per_paper[r['_paper_key']].update(vals)
            support.append(r['Paper_ID'])
    if len(per_paper) < MIN_PAPERS:
        return {'shown': False, 'note': 'too few papers'}
    st = weighted_stats(per_paper)
    st.update(shown=True, rows=sorted(support))
    if f in CAVEAT_FIELDS and mode is not None:
        st['mode_value'] = mode
        st['papers_reporting_mode'] = sum(mode in v for v in per_paper.values())
    return st


# ---------------------------------------------------------------------------------------------- algorithm key
def abbreviations():
    amb = {a['abbr'].lower() for a in json.loads(AMBIGUOUS.read_text(encoding='utf-8'))['entries']}
    return {e['from'].lower(): e['to'] for e in json.loads(GLOSSARY.read_text(encoding='utf-8'))['entries']
            if e['rule'] == 'abbreviation' and e['from'].lower() not in amb}


def norm_name(s):
    return re.sub(r'\s+', ' ', str(s).strip().lower())


def algorithm_key(name, abbr=None):
    """Grouping key (grouping only): normalised name; a whole-name glossary abbreviation becomes its expansion;
    'X (Y)' with Y a glossary abbreviation expanding to X becomes the expansion. None for not-reported names."""
    abbr = abbreviations() if abbr is None else abbr
    n = norm_name(name)
    if n in NOT_REPORTED:
        return None
    if n in abbr:
        return norm_name(abbr[n])
    m = re.fullmatch(r'(.+?)\s*\(([^()]+)\)', n)
    if m and m.group(2).strip() in abbr and norm_name(abbr[m.group(2).strip()]) == m.group(1).strip():
        return m.group(1).strip()
    return n


# ---------------------------------------------------------------------------------------------- build
def build(source=SOURCE):
    rows, data, how = load_rows(source)
    names = family_names()
    abbr = abbreviations()
    mapped = [r for r in rows if r['_family']]
    unmapped = Counter(r['Benchmark_Name'] for r in rows if not r['_family'])
    modes = global_modes(rows)
    by_family = defaultdict(list)
    for r in mapped:
        by_family[r['_family']].append(r)

    families = {}
    for fid in sorted(by_family):
        fields = {f: field_stat(by_family[fid], f, modes[f]) for f in FIELDS}
        families[fid] = {'name': names.get(fid, fid), 'fields': fields}

    by_algo = defaultdict(list)
    for r in mapped:
        k = algorithm_key(r['Algorithm_Name'], abbr)
        if k:
            by_algo[k].append(r)
    algorithms = {}
    for k in sorted(by_algo):
        rs = by_algo[k]
        papers = {r['_paper_key'] for r in rs}
        if len(papers) < MIN_PAPERS:
            continue
        fam_papers, fam_rows = defaultdict(set), defaultdict(list)
        for r in rs:
            fam_papers[r['_family']].add(r['_paper_key'])
            fam_rows[r['_family']].append(r['Paper_ID'])
        ranked = sorted(fam_papers, key=lambda f: (-len(fam_papers[f]), f))
        top = [{'family_id': f, 'family_name': names.get(f, f), 'n_papers': len(fam_papers[f]), 'rows': sorted(fam_rows[f])}
               for f in ranked if len(fam_papers[f]) >= MIN_PAPERS][:TOP_K]
        raw_by_papers = defaultdict(set)
        for r in rs:
            raw_by_papers[r['Algorithm_Name'].strip()].add(r['_paper_key'])
        raw = sorted(raw_by_papers, key=lambda x: (-len(raw_by_papers[x]), x))
        algorithms[k] = {'label': raw[0], 'raw_names': raw[:5], 'n_papers': len(papers),
                         'rows': sorted(r['Paper_ID'] for r in rs), 'top': top,
                         'families_under_5_papers': sum(1 for f in fam_papers if len(fam_papers[f]) < MIN_PAPERS)}

    hints = {'version': VERSION, 'source_sha256': sha256_bytes(data), 'min_papers': MIN_PAPERS,
             'global_modes': modes, 'families': families, 'algorithms': algorithms}

    rates = {}
    papers_all = {r['_paper_key'] for r in mapped}
    for f, col in FIELDS.items():
        reasons, ok_papers, ok_rows = Counter(), set(), 0
        for r in mapped:
            vals, why = parse_value(r[col], f)
            if vals:
                ok_rows += 1
                ok_papers.add(r['_paper_key'])
            else:
                reasons[why] += 1
        rates[f] = {'rows_parsed': ok_rows, 'rows_total': len(mapped), 'row_rate': round(ok_rows / len(mapped), 4),
                    'papers_with_value': len(ok_papers), 'papers_total': len(papers_all),
                    'paper_rate': round(len(ok_papers) / len(papers_all), 4), 'excluded_by_reason': dict(sorted(reasons.items()))}
    shown_any = sum(any(x['shown'] for x in fam['fields'].values()) for fam in families.values())
    manifest = {
        'version': VERSION,
        'input': {'file': 'master_dataset_clean.csv', 'sha256': sha256_bytes(data), 'bytes': len(data), **how},
        'mapping_sha256': {p.name: sha256_bytes(p.read_bytes()) for p in (MAP, E2F, FAMILIES, GLOSSARY, AMBIGUOUS)},
        'rows': len(rows), 'rows_mapped': len(mapped), 'unmapped_by_benchmark_name': dict(sorted(unmapped.items())),
        'distinct_original_paper_id': len({r['Original_Paper_ID'] for r in rows}),
        'distinct_paper_id_roots': len({re.sub(r'_Ext_\d+$', '', r['Paper_ID']) for r in rows}),
        'papers': len({r['_paper_key'] for r in rows}),
        'parse_rates': rates,
        'families_with_rows': len(families), 'families_with_a_displayed_statistic': shown_any,
        'coverage': round(shown_any / len(families), 4) if families else 0.0,
        'displayed_family_statistics': sum(x['shown'] for fam in families.values() for x in fam['fields'].values()),
        'algorithm_families_total': len(by_algo), 'algorithm_families_shown': len(algorithms),
        'global_modes': modes,
    }
    return hints, manifest


def dumps(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False) + '\n'


# ---------------------------------------------------------------------------------------------- traceability
def check_traceability(hints, source=SOURCE):
    """Recompute every displayed number from its listed source rows only (re-read from the source). Returns
    (numbers checked, list of problems). Also checks completeness and the under-5 rule."""
    rows, data, _ = load_rows(source)
    by_id = {r['Paper_ID']: r for r in rows}
    problems, checked = [], 0
    if hints['source_sha256'] != sha256_bytes(data):
        problems.append('source SHA-256 differs from the one recorded in hints.json')
    modes = global_modes(rows)
    for fid, fam in hints['families'].items():
        fam_rows = [r for r in rows if r['_family'] == fid]
        for f, st in fam['fields'].items():
            if not st['shown']:
                if any(k in st for k in ('n_papers', 'median', 'q1', 'q3', 'min', 'max')):
                    problems.append(f'{fid}/{f}: hidden statistic carries numbers')
                continue
            listed = [by_id.get(i) for i in st['rows']]
            if None in listed or any(r['_family'] != fid for r in listed):
                problems.append(f'{fid}/{f}: a listed row is missing or belongs to another family')
                continue
            expect = sorted(r['Paper_ID'] for r in fam_rows if parse_value(r[FIELDS[f]], f)[0])
            if expect != st['rows']:
                problems.append(f'{fid}/{f}: listed rows are not exactly the supporting rows')
            again = field_stat(listed, f, modes[f])
            for k in ('n_papers', 'median', 'q1', 'q3', 'min', 'max', 'mode_value', 'papers_reporting_mode'):
                if k in st or k in again:
                    checked += 1
                    if st.get(k) != again.get(k):
                        problems.append(f'{fid}/{f}: {k} {st.get(k)} != recomputed {again.get(k)}')
            if st['n_papers'] < MIN_PAPERS:
                problems.append(f'{fid}/{f}: shown with fewer than {MIN_PAPERS} papers')
    abbr = abbreviations()
    for k, a in hints['algorithms'].items():
        listed = [by_id.get(i) for i in a['rows']]
        if None in listed or any(algorithm_key(r['Algorithm_Name'], abbr) != k or not r['_family'] for r in listed):
            problems.append(f'algorithm {k}: a listed row is missing or has another key')
            continue
        checked += 1
        if len({r['_paper_key'] for r in listed}) != a['n_papers'] or a['n_papers'] < MIN_PAPERS:
            problems.append(f'algorithm {k}: n_papers does not recompute or is under {MIN_PAPERS}')
        for t in a['top']:
            trs = [by_id.get(i) for i in t['rows']]
            checked += 1
            if None in trs or any(r['_family'] != t['family_id'] or algorithm_key(r['Algorithm_Name'], abbr) != k for r in trs):
                problems.append(f'algorithm {k} / {t["family_id"]}: a listed row does not belong')
            elif len({r['_paper_key'] for r in trs}) != t['n_papers'] or t['n_papers'] < MIN_PAPERS:
                problems.append(f'algorithm {k} / {t["family_id"]}: n_papers does not recompute or is under {MIN_PAPERS}')
    return checked, problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out-dir', default=str(HERE))
    ap.add_argument('--check', action='store_true', help='run the traceability check on the written hints.json')
    a = ap.parse_args()
    out = Path(a.out_dir)
    hints, manifest = build()
    text = dumps(hints)
    (out / 'hints.json').write_text(text, encoding='utf-8')
    manifest['hints_sha256'] = sha256_bytes(text.encode('utf-8'))
    manifest['hints_bytes'] = len(text.encode('utf-8'))
    (out / 'hints_manifest.json').write_text(json.dumps(manifest, indent=1, sort_keys=True) + '\n', encoding='utf-8')
    print(f'hints.json {manifest["hints_bytes"]} bytes, sha256 {manifest["hints_sha256"][:16]}...; '
          f'coverage {manifest["families_with_a_displayed_statistic"]}/{manifest["families_with_rows"]}')
    if a.check:
        n, problems = check_traceability(json.loads(text))
        print(f'traceability: {n} displayed numbers checked, {len(problems)} problems')
        for p in problems[:20]:
            print('  ' + p)
        return 1 if problems else 0
    return 0


if __name__ == '__main__':
    sys.exit(main())
