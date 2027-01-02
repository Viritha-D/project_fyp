"""Shared helpers for the v24 evaluation tools (v24/eval/EVAL_PLAN.md). Standard library only.

Everything the plan fixes lives here once: authors, the labelling assignment, group targets, seeds, the paired
bootstrap (the same method as v24/run_step1_eval.py) and the Wilson interval.
"""
import csv
import hashlib
import json
import math
import random
import re
import string
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PLAN = ROOT / 'v24/eval/EVAL_PLAN.md'

AUTHORS = ('SN', 'AP', 'VD', 'AK')
NAMES = {'SN': 'Sanjesh', 'AP': 'Adarsh', 'VD': 'Viritha', 'AK': 'Ananth'}
GROUPS = ('A', 'B', 'C', 'D')
GROUP_TARGET = {'A': 12, 'B': 13, 'C': 12, 'D': 13}          # "about", per person (plan section 2)
KINDS = ('Applied', 'Theory', 'Unusual')
YES_NO = ('yes', 'no')
INTENDED = ('supported', 'unsupported')
INTENDED_TARGET = {'supported': 12, 'unsupported': 3}        # per person (plan section 2)
Q_PER_AUTHOR, F_PER_AUTHOR = 50, 15

# Plan section 3: labeller -> the authors whose questions (resp. formulas) they label.
Q_ASSIGN = {'SN': ('VD', 'AK'), 'AP': ('SN', 'AK'), 'VD': ('SN', 'AP'), 'AK': ('AP', 'VD')}
F_ASSIGN = {'SN': 'AP', 'AP': 'VD', 'VD': 'AK', 'AK': 'SN'}
MAX_FAMILIES = {'A': 3, 'B': 3, 'C': 5, 'D': 3}              # 1 to 3, up to 5 for a vague question (group C)

SPLIT_SEED, DEV_SHARE = 2027, 0.4                            # plan section 4
BOOT_B, BOOT_SEED = 10_000, 42                               # plan section 5
SHOWBACK_SAMPLE, SHOWBACK_SEED = 40, 42                      # plan section 6 (d)
SHEET_SEED = 2027                                            # shuffling of labelling sheets (display order only)
EPS = 1e-9                                                   # tolerance for threshold comparisons

Q_COLUMNS = ('question_id', 'group', 'kind', 'question', 'ai_used')
F_COLUMNS = ('formula_id', 'formula', 'dimension', 'lower_bound', 'upper_bound', 'your_name_for_it', 'source',
             'ai_used', 'intended')
Q_SHEET_COLUMNS = ('question_id', 'question', 'kind', 'family_ids', 'confidence', 'note')
F_SHEET_COLUMNS = ('formula_id', 'formula', 'dimension', 'lower_bound', 'upper_bound', 'your_family', 'note')
Q_ID = re.compile(r'(SN|AP|VD|AK)-(\d{3})')
F_ID = re.compile(r'(SN|AP|VD|AK)-F(\d{2})')
NONE_LABELS, UNSURE_LABELS = ('none',), ('unsure',)
F_NONE, F_CANNOT = 'none of the 17', 'cannot tell'


def sha256_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def sha256_text(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()


def dumps(obj):
    return json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=False) + '\n'


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dumps(obj), encoding='utf-8')
    return sha256_file(path)


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def read_csv(path):
    with open(path, encoding='utf-8-sig', newline='') as fh:
        r = csv.DictReader(fh)
        return list(r.fieldnames or []), list(r)


def write_csv(path, columns, rows):
    path = Path(path)
    refuse_csv_in_repo(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(columns))
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, '') for c in columns})
    return sha256_file(path)


def inside_repo(path):
    try:
        Path(path).resolve().relative_to(ROOT)
        return True
    except ValueError:
        return False


def refuse_csv_in_repo(path):
    """CSV files (raw sheets, labelling sheets) are never written inside the repository (plan section 2)."""
    if inside_repo(path):
        raise SystemExit(f'refusing to write a CSV inside the repository: {path}')


def author_of(item_id):
    m = re.match(r'(SN|AP|VD|AK)-', str(item_id))
    return m.group(1) if m else None


_PUNCT = str.maketrans({c: ' ' for c in string.punctuation})


def near_key(text):
    """Near-duplicate key: lower-cased, punctuation removed, whitespace collapsed."""
    return ' '.join(str(text).lower().translate(_PUNCT).split())


def round_half_up(x):
    return int(math.floor(x + 0.5))


def paired_bootstrap(a, b, resamples=BOOT_B, seed=BOOT_SEED):
    """Mean of b - a over questions with a 95% percentile interval from a paired bootstrap (resample questions with
    replacement). Same method as v24/run_step1_eval.py paired()."""
    d = [y - x for x, y in zip(a, b)]
    n = len(d)
    if n == 0:
        return {'diff': None, 'lo': None, 'hi': None, 'n': 0}
    rng = random.Random(seed)
    means = sorted(sum(d[rng.randrange(n)] for _ in range(n)) / n for _ in range(resamples))
    return {'diff': sum(d) / n, 'lo': means[int(0.025 * resamples)], 'hi': means[int(0.975 * resamples) - 1], 'n': n}


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (None, None)
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (mid - half, mid + half)


def ge(x, t):
    return x is not None and x >= t - EPS


def gt(x, t):
    return x is not None and x > t + EPS


def le(x, t):
    return x is not None and x <= t + EPS


if __name__ == '__main__':
    import argparse
    argparse.ArgumentParser(description=__doc__ + '\nShared constants and helpers; imported by the other tools, '
                            'nothing to run.').parse_args()
