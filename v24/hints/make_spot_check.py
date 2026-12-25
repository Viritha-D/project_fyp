"""
Write v24/hints/spot_check_pack.md: 30 displayed statistics drawn with random.Random(42) from all displayed statistics
(family x field blocks and algorithm-view entries, in sorted order), each with its source rows quoted from the CSV.
Every item is marked pending human check; nothing is judged here. Standard library only.

Usage: python v24/hints/make_spot_check.py
"""

import json
import random
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_hints import FIELDS, load_rows  # noqa: E402

N_ITEMS, SEED, MAX_PAPERS_QUOTED = 30, 42, 12


def cell(s, n=90):
    s = ' '.join(str(s).split()).replace('|', '/')
    return s if len(s) <= n else s[:n - 1] + '…'


def pool(h):
    items = []
    for fid in sorted(h['families']):
        for f in sorted(h['families'][fid]['fields']):
            if h['families'][fid]['fields'][f]['shown']:
                items.append(('family', fid, f))
    for k in sorted(h['algorithms']):
        for t in h['algorithms'][k]['top']:
            items.append(('algorithm', k, t['family_id']))
    return items


def main():
    h = json.loads((HERE / 'hints.json').read_text(encoding='utf-8'))
    rows, _, _ = load_rows()
    by_id = {r['Paper_ID']: r for r in rows}
    items = pool(h)
    picked = sorted(random.Random(SEED).sample(range(len(items)), N_ITEMS))
    L = ['# Spot-check pack: experiment-setup hints and algorithm view (v24 Step 4)', '',
         '**Status: PENDING HUMAN CHECK.** Nothing in this pack has been judged.', '',
         '## Sample', '',
         f'{N_ITEMS} of the {len(items)} displayed statistics, drawn with `random.Random({SEED})` from the sorted list of '
         'every displayed statistic (family × field blocks and algorithm-view entries).', '',
         '## Instructions', '',
         'For each item:',
         '',
         '1. Read the source rows quoted under it. They come from `master_dataset_clean.csv` and are grouped by paper.',
         '2. Check that the displayed numbers follow from those rows under the rules in `STEP4_CRITERIA.md`.',
         '3. Check that each raw value really states that setting.',
         '4. Fill in "check" with `OK` or `problem: …`.',
         '',
         '**Rows quoted.** Up to the first 12 papers are quoted; every supporting row ID is listed in `hints.json`.',
         '',
         '**Already done automatically.** Every displayed number has been recomputed from its listed rows. This pack is the '
         'human check that the rows say what the numbers claim.', '']
    for n, i in enumerate(picked, 1):
        kind, a, b = items[i]
        if kind == 'family':
            fam = h['families'][a]
            st = fam['fields'][b]
            L += [f'## {n}. Benchmark family {fam["name"]} ({a}): {b}', '',
                  f'**Displayed:** median {st["median"]}, interquartile range {st["q1"]} to {st["q3"]}, range {st["min"]} to '
                  f'{st["max"]}, reported in {st["n_papers"]} papers'
                  + (f'; {st["papers_reporting_mode"]} of them report {st["mode_value"]}' if 'mode_value' in st else '') + '.', '']
            col = FIELDS[b]
        else:
            alg = h['algorithms'][a]
            t = next(x for x in alg['top'] if x['family_id'] == b)
            st = t
            L += [f'## {n}. Algorithm family "{alg["label"]}" (key `{a}`) with benchmark family {t["family_name"]} ({b})', '',
                  f'**Displayed:** reported in {t["n_papers"]} papers.', '']
            col = 'Algorithm_Name'
        per_paper = defaultdict(list)
        for rid in st['rows']:
            per_paper[by_id[rid]['_paper_key']].append(by_id[rid])
        L += ['| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of ' + f'`{col}` |', '|---|---|---|---|---|']
        for pk in sorted(per_paper)[:MAX_PAPERS_QUOTED]:
            rs = per_paper[pk]
            L.append(f'| {cell(rs[0]["Paper_Title"])} | {rs[0]["Year"]}, {rs[0]["Conference"]} | '
                     f'{cell(", ".join(r["Paper_ID"] for r in rs[:4]) + (f" (+{len(rs) - 4} more)" if len(rs) > 4 else ""), 120)} | '
                     f'{cell("; ".join(sorted({r["Benchmark_Name"] for r in rs})), 60)} | '
                     f'{cell("; ".join(sorted({r[col].strip() for r in rs})), 60)} |')
        if len(per_paper) > MAX_PAPERS_QUOTED:
            L.append(f'| … and {len(per_paper) - MAX_PAPERS_QUOTED} more papers (row IDs in `hints.json`) | | | | |')
        L += ['', '**Check:** ____________ (OK / problem: …)', '']
    (HERE / 'spot_check_pack.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    print(f'spot_check_pack.md: {N_ITEMS} of {len(items)} displayed statistics')
    return 0


if __name__ == '__main__':
    sys.exit(main())
