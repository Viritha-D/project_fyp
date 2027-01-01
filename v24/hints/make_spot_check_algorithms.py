"""
Write v24/hints/spot_check_pack_algorithms.md: up to 30 displayed (family, algorithm) entries of
algorithms_by_family.json, drawn with random.Random(42) from their sorted list (all of them when there are 30 or
fewer), each with its source rows quoted. Marked pending human check; nothing is judged here. Standard library only.

Usage: python v24/hints/make_spot_check_algorithms.py
"""
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_hints import load_rows  # noqa: E402
from make_spot_check import MAX_PAPERS_QUOTED, cell  # noqa: E402

N_ITEMS, SEED = 30, 42


def main():
    d = json.loads((HERE / 'algorithms_by_family.json').read_text(encoding='utf-8'))
    rows, _, _ = load_rows()
    by_id = {r['Paper_ID']: r for r in rows}
    pool = [(fid, a['key']) for fid in sorted(d['families']) for a in d['families'][fid]['algorithms']]
    picked = sorted(random.Random(SEED).sample(range(len(pool)), min(N_ITEMS, len(pool))))
    L = ['# Spot-check pack: benchmark family → algorithms (v24 Step 5B)', '',
         '**Status: PENDING HUMAN CHECK.** Nothing in this pack has been judged.', '',
         '## Sample', '',
         f'The criteria (`STEP5B_CRITERIA.md` 4(d)) ask for 30 entries drawn with `random.Random({SEED})` from the sorted '
         f'list of displayed (family, algorithm) entries. **Only {len(pool)} entries are displayed**, so this pack holds '
         f'{len(picked)} items: every displayed entry. The rules were not changed to obtain more.', '',
         '## Instructions', '',
         'For each item:', '',
         '1. Read the source rows quoted under it. They come from `master_dataset_clean.csv` and are grouped by paper.',
         '2. Check that each paper really reports using that algorithm on that benchmark family.',
         '3. Check that the raw algorithm names grouped under the label are the same algorithm.',
         '4. Fill in "check" with `OK` or `problem: …`.', '',
         f'**Rows quoted.** Up to the first {MAX_PAPERS_QUOTED} papers are quoted; every supporting row ID is listed in '
         '`algorithms_by_family.json`.', '',
         '**Already done automatically.** Every displayed count has been recomputed from its listed rows '
         '(`build_family_algorithms.py --check`). This pack is the human check that the rows say what the counts claim.',
         '']
    for n, i in enumerate(picked, 1):
        fid, key = pool[i]
        fam = d['families'][fid]
        a = next(x for x in fam['algorithms'] if x['key'] == key)
        L += [f'## {n}. Benchmark family {fam["name"]} ({fid}) with algorithm "{a["label"]}" (key `{key}`)', '',
              f'**Displayed:** reported in {a["n_papers"]} papers (family: {fam["n_papers"]} papers). '
              f'Raw names grouped: {", ".join(a["raw_names"])}.', '']
        per_paper = defaultdict(list)
        for rid in a['rows']:
            per_paper[by_id[rid]['_paper_key']].append(by_id[rid])
        L += ['| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Algorithm_Name` |',
              '|---|---|---|---|---|']
        for pk in sorted(per_paper)[:MAX_PAPERS_QUOTED]:
            rs = per_paper[pk]
            ids = ', '.join(r['Paper_ID'] for r in rs[:4]) + (f' (+{len(rs) - 4} more)' if len(rs) > 4 else '')
            L.append(f'| {cell(rs[0]["Paper_Title"])} | {rs[0]["Year"]}, {rs[0]["Conference"]} | {cell(ids, 120)} | '
                     f'{cell("; ".join(sorted({r["Benchmark_Name"] for r in rs})), 60)} | '
                     f'{cell("; ".join(sorted({r["Algorithm_Name"].strip() for r in rs})), 60)} |')
        if len(per_paper) > MAX_PAPERS_QUOTED:
            L.append(f'| … and {len(per_paper) - MAX_PAPERS_QUOTED} more papers (row IDs in the JSON) | | | | |')
        L += ['', '**Check:** ____________ (OK / problem: …)', '']
    (HERE / 'spot_check_pack_algorithms.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    print(f'spot_check_pack_algorithms.md: {len(picked)} of {len(pool)} displayed entries')
    return 0


if __name__ == '__main__':
    sys.exit(main())
