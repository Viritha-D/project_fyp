"""
Build v24/hints/algorithms_by_family.json: for each benchmark family with rows from at least 5 distinct papers, the
algorithm families papers report using on it, top 5 by distinct papers, each "reported in N papers" (v24 Step 5B,
STEP5B_CRITERIA.md). Winners are not built: the source does not record them (section 2 of the criteria).

Reuses build_hints' source reader, row loader and algorithm_key unchanged; hints.json is never written.
Default OFF: app.py does not import this module. Standard library only.

Usage: python v24/hints/build_family_algorithms.py [--out-dir DIR] | --check
"""
import argparse
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_hints import (MIN_PAPERS, TOP_K, abbreviations, algorithm_key, dumps, family_names,  # noqa: E402
                         load_rows, sha256_bytes)

VERSION = 'v2.4-family-algorithms-1'
HINTS = HERE / 'hints.json'
OUT = 'algorithms_by_family.json'
MANIFEST = 'algorithms_by_family_manifest.json'
WINNERS_REASON = ('Winning_Strategy equals Algorithm_Name character for character in all 11,342 rows, and for every '
                  'paper its set of Winning_Strategy values equals its set of Algorithm_Name values; Is_Optimal_Found '
                  'says whether a row reached the optimum, not which algorithm won (STEP5B_CRITERIA.md section 2).')


def used_rows(rows, abbr):
    """Rows with a family and a reported algorithm name, each tagged with its algorithm key."""
    out = []
    for r in rows:
        k = algorithm_key(r['Algorithm_Name'], abbr) if r['_family'] else None
        if k:
            r['_algo'] = k
            out.append(r)
    return out


def family_entry(rs, name):
    """The displayed block of one family from its used rows (all of them)."""
    papers = {r['_paper_key'] for r in rs}
    by_algo = defaultdict(list)
    for r in rs:
        by_algo[r['_algo']].append(r)
    npap = {k: len({r['_paper_key'] for r in v}) for k, v in by_algo.items()}
    ranked = sorted(by_algo, key=lambda k: (-npap[k], k))
    shown = [k for k in ranked if npap[k] >= MIN_PAPERS][:TOP_K]
    algos = []
    for k in shown:
        raw = defaultdict(set)
        for r in by_algo[k]:
            raw[r['Algorithm_Name'].strip()].add(r['_paper_key'])
        names = sorted(raw, key=lambda x: (-len(raw[x]), x))
        algos.append({'key': k, 'label': names[0], 'raw_names': names[:5], 'n_papers': npap[k],
                      'rows': sorted(r['Paper_ID'] for r in by_algo[k])})
    return {'name': name, 'n_papers': len(papers), 'algorithms': algos,
            'algorithms_at_5_or_more_not_in_top': sum(1 for k in ranked if npap[k] >= MIN_PAPERS) - len(shown),
            'algorithms_under_5_papers': sum(1 for k in ranked if npap[k] < MIN_PAPERS)}


def build():
    rows, data, how = load_rows()
    names, abbr = family_names(), abbreviations()
    used = used_rows(rows, abbr)
    by_fam = defaultdict(list)
    for r in used:
        by_fam[r['_family']].append(r)
    families = {}
    for fid in sorted(by_fam):
        if len({r['_paper_key'] for r in by_fam[fid]}) >= MIN_PAPERS:
            families[fid] = family_entry(by_fam[fid], names.get(fid, fid))
    out = {'version': VERSION, 'source_sha256': sha256_bytes(data), 'min_papers': MIN_PAPERS, 'top_k': TOP_K,
           'wording': 'reported in N papers', 'winners_extractable': False, 'winners_reason': WINNERS_REASON,
           'families': families}
    shown = [a['n_papers'] for f in families.values() for a in f['algorithms']]
    manifest = {
        'version': VERSION,
        'input': {'file': 'master_dataset_clean.csv', 'sha256': sha256_bytes(data), 'bytes': len(data), **how},
        'hints_json_sha256_unchanged': hashlib.sha256(HINTS.read_bytes()).hexdigest(),
        'rows': len(rows), 'rows_with_family': sum(1 for r in rows if r['_family']), 'rows_used': len(used),
        'families_with_used_rows': len(by_fam), 'families_listed_5_or_more_papers': len(families),
        'families_with_at_least_one_algorithm_shown': sum(1 for f in families.values() if f['algorithms']),
        'displayed_entries': len(shown), 'smallest_displayed_n': min(shown) if shown else None,
        'algorithm_keys_total': len({r['_algo'] for r in used}),
        'winners_extractable': False,
    }
    return out, manifest


def check(out, manifest, committed_hints_sha=None):
    """Recompute every displayed number from its listed rows (re-read from the source), plus completeness, the
    under-5 rule and hints.json being unchanged. Returns (numbers checked, problems)."""
    rows, data, _ = load_rows()
    abbr = abbreviations()
    used = used_rows(rows, abbr)
    by_id = {r['Paper_ID']: r for r in rows}
    problems, checked = [], 0
    if out['source_sha256'] != sha256_bytes(data):
        problems.append('source SHA-256 differs')
    hs = hashlib.sha256(HINTS.read_bytes()).hexdigest()
    if hs != manifest['hints_json_sha256_unchanged'] or (committed_hints_sha and hs != committed_hints_sha):
        problems.append('hints.json changed')
    by_fam = defaultdict(list)
    for r in used:
        by_fam[r['_family']].append(r)
    expect_fams = {f for f, rs in by_fam.items() if len({r['_paper_key'] for r in rs}) >= MIN_PAPERS}
    if set(out['families']) != expect_fams:
        problems.append('listed families are not exactly the families with at least 5 papers')
    names = family_names()
    for fid, fam in out['families'].items():
        for a in fam['algorithms']:
            listed = [by_id.get(i) for i in a['rows']]
            if None in listed or any(r['_family'] != fid or r.get('_algo') != a['key'] for r in listed):
                problems.append(f'{fid}/{a["key"]}: a listed row is missing or belongs elsewhere')
                continue
            checked += 1
            if len({r['_paper_key'] for r in listed}) != a['n_papers']:
                problems.append(f'{fid}/{a["key"]}: n_papers does not recompute from its rows')
            if a['n_papers'] < MIN_PAPERS:
                problems.append(f'{fid}/{a["key"]}: shown with fewer than {MIN_PAPERS} papers')
            if sorted(r['Paper_ID'] for r in by_fam[fid] if r['_algo'] == a['key']) != a['rows']:
                problems.append(f'{fid}/{a["key"]}: listed rows are not exactly the supporting rows')
        again = family_entry(by_fam[fid], names.get(fid, fid)) if fid in by_fam else None
        checked += 1
        if again != fam:
            problems.append(f'{fid}: block does not recompute (ranking, counts or under-5 numbers)')
    return checked, problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out-dir', default=str(HERE))
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    d = Path(a.out_dir)
    if a.check:
        out = json.loads((d / OUT).read_text(encoding='utf-8'))
        man = json.loads((d / MANIFEST).read_text(encoding='utf-8'))
        rebuilt, rman = build()
        n, probs = check(out, man)
        if dumps(rebuilt) != (d / OUT).read_text(encoding='utf-8') or dumps(rman) != (d / MANIFEST).read_text(encoding='utf-8'):
            probs.append('a rebuild is not byte-identical to the files on disk')
        print(f'{n} displayed numbers and blocks checked, {len(probs)} problems')
        for p in probs[:20]:
            print('  ' + p)
        return 1 if probs else 0
    out, man = build()
    (d / OUT).write_text(dumps(out), encoding='utf-8')
    (d / MANIFEST).write_text(dumps(man), encoding='utf-8')
    print(json.dumps({k: man[k] for k in ('families_listed_5_or_more_papers', 'families_with_at_least_one_algorithm_shown',
                                          'displayed_entries', 'smallest_displayed_n')}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
