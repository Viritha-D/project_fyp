"""
Tally filled review judging sheets (v24/understand/review_judging_sheet.md, one copy per judge).

For each judge: how many rows were answered, the count and rate of "yes" (the show-back states something not in the
query), and the Wilson 95% interval of that rate. Between judges: percent agreement and Cohen's kappa for every pair
(rows both answered), plus Fleiss' kappa when three or more judges answered the same rows. Unanswered or invalid
answers are reported, not guessed. Standard library only; no tool, model or network is used.

Usage: python v24/understand/tally_review.py review_judging_A.md review_judging_B.md [...] [--json]
"""

import argparse
import itertools
import json
import math
import re
import sys
from pathlib import Path

ANSWER_COL = 3          # 0-based: '#', 'query', 'show-back output', 'Does the output state ... (yes/no)', ...


def parse_sheet(path):
    text = Path(path).read_text(encoding='utf-8')
    m = re.search(r'\*\*Judge ID:\*\*\s*([^\n]*)', text)
    judge = (re.sub(r'\(.*?\)', '', m.group(1)).strip(' _') if m else '') or Path(path).stem   # ignore the placeholder hint
    answers, invalid = {}, []
    for line in text.splitlines():
        if not re.match(r'^\|\s*\d+\s*\|', line):
            continue
        cells = [c.strip() for c in re.split(r'(?<!\\)\|', line)[1:-1]]
        if len(cells) <= ANSWER_COL:
            continue
        row, a = int(cells[0]), cells[ANSWER_COL].strip().lower()
        if a in ('yes', 'no'):
            answers[row] = a == 'yes'
        elif a:
            invalid.append(row)
    return judge, answers, invalid


def wilson(k, n, z=1.959964):
    if n == 0:
        return (float('nan'), float('nan'))
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def cohen_kappa(a, b):
    n = len(a)
    if n == 0:
        return float('nan')
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def fleiss_kappa(table):
    """table: list of [n_yes, n_no] per item, same number of raters per item."""
    if not table:
        return float('nan')
    r = sum(table[0])
    n = len(table)
    p_yes = sum(t[0] for t in table) / (n * r)
    pj = [p_yes, 1 - p_yes]
    P = [(sum(c * c for c in t) - r) / (r * (r - 1)) for t in table]
    pbar, pe = sum(P) / n, sum(p * p for p in pj)
    return 1.0 if pe == 1 else (pbar - pe) / (1 - pe)


def tally(paths):
    sheets = [parse_sheet(p) for p in paths]
    out = {'judges': [], 'pairs': [], 'fleiss': None}
    for judge, ans, invalid in sheets:
        n, k = len(ans), sum(ans.values())
        lo, hi = wilson(k, n)
        out['judges'].append({'judge': judge, 'answered': n, 'yes': k, 'yes_rate': k / n if n else float('nan'),
                              'wilson95': [lo, hi], 'invalid_rows': invalid})
    for (j1, a1, _), (j2, a2, _) in itertools.combinations(sheets, 2):
        rows = sorted(set(a1) & set(a2))
        x, y = [a1[r] for r in rows], [a2[r] for r in rows]
        out['pairs'].append({'judges': [j1, j2], 'rows_both': len(rows),
                             'percent_agreement': (sum(p == q for p, q in zip(x, y)) / len(rows)) if rows else float('nan'),
                             'cohen_kappa': cohen_kappa(x, y),
                             'disagreements': [r for r, p, q in zip(rows, x, y) if p != q]})
    if len(sheets) >= 3:
        common = sorted(set.intersection(*(set(a) for _, a, _ in sheets)))
        table = [[sum(a[r] for _, a, _ in sheets), sum(not a[r] for _, a, _ in sheets)] for r in common]
        out['fleiss'] = {'rows': len(common), 'kappa': fleiss_kappa(table)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('sheets', nargs='+')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    res = tally(a.sheets)
    if a.json:
        print(json.dumps(res, indent=1))
        return 0
    print('Per judge ("yes" = the show-back states something not in the query):')
    for j in res['judges']:
        lo, hi = j['wilson95']
        print(f"  {j['judge']}: answered {j['answered']}, yes {j['yes']} ({j['yes_rate']:.1%}), "
              f"Wilson 95% [{lo:.1%}, {hi:.1%}]" + (f"; invalid answers in rows {j['invalid_rows']}" if j['invalid_rows'] else ''))
    for p in res['pairs']:
        print(f"  {p['judges'][0]} vs {p['judges'][1]}: {p['rows_both']} rows, agreement {p['percent_agreement']:.1%}, "
              f"Cohen's kappa {p['cohen_kappa']:.2f}; disagreements in rows {p['disagreements']}")
    if res['fleiss']:
        print(f"  Fleiss' kappa over {res['fleiss']['rows']} rows answered by all: {res['fleiss']['kappa']:.2f}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
