"""
Paper-derived (automatic-evaluation) dataset for the calibration experiment, read-only from the existing out-of-fold
files of retrieval_v2/evaluation (evaluate_v21.py outputs) and retrieval_v2/v22 (blend rankings).

Nested refit (calibration/CRITERIA.md): for outer fold f, the inner probabilities of the rows in folds g != f come from
the frozen v21.Stacker class fitted on the candidate rows of folds outside {f, g}. Fold f keeps the stored
out-of-fold `prob` (stacker fitted on folds != f); build() checks that refitting on folds != f reproduces it.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'calibration'), str(ROOT / 'retrieval_v2'), str(ROOT / 'retrieval_v2/evaluation')]
import v21  # noqa: E402  (frozen; only its Stacker class and FEATURES list are used, nothing is written)

from signals import SIGNALS, query_signals, stacked_order  # noqa: E402

EV = ROOT / 'retrieval_v2/evaluation'


def build(seed):
    C = pd.read_csv(EV / f'candidates_v21_seed{seed}.csv', keep_default_na=False)
    R = pd.read_csv(EV / f'results_v21_seed{seed}.csv', keep_default_na=False)
    B = pd.read_csv(ROOT / f'retrieval_v2/v22/results_v22_seed{seed}.csv', keep_default_na=False)
    Q = pd.read_csv(EV / 'queries_auto.csv', keep_default_na=False).set_index('paper_key')
    X, y, fold = C[v21.FEATURES].to_numpy(float), C['label'].to_numpy(int), C['fold'].to_numpy(int)
    stored = C['prob'].to_numpy(float)
    folds = sorted(set(fold))
    inner, repro = {}, 0.0
    for f in folds:
        out = fold == f
        repro = max(repro, float(np.max(np.abs(v21.Stacker().fit(X[~out], y[~out]).proba(X[out]) - stored[out]))))
        p = np.full(len(C), np.nan)
        for g in folds:
            if g == f:
                continue
            tr, te = (fold != f) & (fold != g), fold == g
            p[te] = v21.Stacker().fit(X[tr], y[tr]).proba(X[te])
        inner[f] = p
    top = {s: dict(zip(g['paper_key'], g['top5'])) for s, g in R.groupby('system')}
    meta = R[R.system == 'stacked'].set_index('paper_key')
    bl = B[B.system == 'blend lambda=0.5'].set_index('key')
    rows = []
    for pk, ix in C.groupby('paper_key').indices.items():
        rows.append({'paper_key': pk, 'fold': int(fold[ix[0]]), 'category': meta.loc[pk, 'Category'],
                     'text': Q.loc[pk, 'query'], 'ix': ix, 'fam': C['family_id'].to_numpy()[ix], 'lab': y[ix],
                     'sig1': {s: top[s][pk].split(';')[0] for s in SIGNALS},
                     'blend_top': bl.loc[pk, 'top5'].split(';'), 'blend_hit1': int(float(bl.loc[pk, 'hit@1'])),
                     'blend_hit5': int(float(bl.loc[pk, 'hit@5'])),
                     'rec_stacked_hit1': int(float(meta.loc[pk, 'hit@1'])), 'rec_stacked_hit5': int(float(meta.loc[pk, 'hit@5']))})
    return {'seed': seed, 'rows': rows, 'stored': stored, 'inner': inner, 'folds': folds, 'repro_max_abs_diff': repro,
            'n_candidate_rows': len(C)}


def example(row, probs, system):
    """Features and targets of one paper query under a probability vector over all candidate rows."""
    cp = dict(zip(row['fam'], probs[row['ix']].tolist()))
    lab = dict(zip(row['fam'], row['lab'].tolist()))
    if system == 'stacked':
        top = stacked_order(cp)
        h1, h5 = lab[top[0]], int(any(lab[f] for f in top[:5]))
    else:
        top, h1, h5 = row['blend_top'], row['blend_hit1'], row['blend_hit5']
    return {**query_signals(cp, top, row['sig1'], row['text']), 'hit1': int(h1), 'hit5': int(h5)}
