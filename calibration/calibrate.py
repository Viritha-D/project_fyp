"""
Calibrators and metrics for the confidence-calibration experiment (calibration/CRITERIA.md). Default-off: nothing in
the app or the frozen system imports this module.

Fitting uses scikit-learn (already pinned in app/requirements-live.txt). Every calibrator is exported to plain numbers,
and predictions are always computed from those exported parameters with numpy, so evaluation, calibrator.json and
calibrated_confidence() share one code path.

  A raw p1 | B Platt on logit(p1) | C isotonic on p1 | D L2 logistic regression on the signals (calibration/signals.py)
"""

import json
from pathlib import Path

import numpy as np

from signals import FEATURES

EPS = 1e-6
SEED = 42
CALIBRATOR_FILE = Path(__file__).resolve().parent / 'calibrator.json'


def _logit(p):
    p = np.clip(np.asarray(p, float), EPS, 1 - EPS)
    return np.log(p / (1 - p))


# ----------------------------------------------------------------------------------------------------- fitting
def fit_platt(p1, y):
    from sklearn.linear_model import LogisticRegression
    m = LogisticRegression(C=1e6, max_iter=5000, random_state=SEED).fit(_logit(p1)[:, None], np.asarray(y, int))
    return {'a': float(m.coef_[0, 0]), 'b': float(m.intercept_[0])}


def fit_isotonic(p1, y):
    from sklearn.isotonic import IsotonicRegression
    m = IsotonicRegression(y_min=0.0, y_max=1.0, increasing=True, out_of_bounds='clip').fit(np.asarray(p1, float),
                                                                                             np.asarray(y, float))
    return {'x': [float(v) for v in m.X_thresholds_], 'y': [float(v) for v in m.y_thresholds_]}


def fit_logistic(X, y, names):
    from sklearn.linear_model import LogisticRegression
    X = np.asarray(X, float)
    mean, scale = X.mean(0), X.std(0)
    scale[scale == 0] = 1.0
    m = LogisticRegression(C=1.0, max_iter=5000, random_state=SEED).fit((X - mean) / scale, np.asarray(y, int))
    return {'features': list(names), 'mean': mean.tolist(), 'scale': scale.tolist(), 'coef': m.coef_[0].tolist(),
            'intercept': float(m.intercept_[0])}


# ---------------------------------------------------------------------------------------------------- applying
def apply_platt(params, p1):
    return 1 / (1 + np.exp(-(params['a'] * _logit(p1) + params['b'])))


def apply_isotonic(params, p1):
    return np.interp(np.asarray(p1, float), params['x'], params['y'])


def apply_logistic(params, X):
    z = (np.asarray(X, float) - np.asarray(params['mean'])) / np.asarray(params['scale'])
    return 1 / (1 + np.exp(-(z @ np.asarray(params['coef']) + params['intercept'])))


def feature_matrix(rows, system):
    return np.array([[r[f] for f in FEATURES[system]] for r in rows], float)


def calibrated_confidence(signals, method='logistic', system='blend', target='hit1', params=None):
    """
    Calibrated probability that the system's top-1 (target 'hit1') or top-5 (target 'hit5') is correct, for one query.
    signals: the dict from signals.query_signals(...). method: 'raw' | 'platt' | 'isotonic' | 'logistic'.
    params: a calibrator.json dict (default: load calibration/calibrator.json). Experimental, default-off.
    """
    if method == 'raw':
        return float(signals['p1'])
    if params is None:
        params = json.loads(CALIBRATOR_FILE.read_text(encoding='utf-8'))
    p = params['systems'][system][target][method]
    if method == 'platt':
        return float(apply_platt(p, [signals['p1']])[0])
    if method == 'isotonic':
        return float(apply_isotonic(p, [signals['p1']])[0])
    if method == 'logistic':
        return float(apply_logistic(p, [[signals[f] for f in p['features']]])[0])
    raise ValueError(f'unknown method {method!r}')


# ----------------------------------------------------------------------------------------------------- metrics
def brier(p, y):
    return float(np.mean((np.asarray(p, float) - np.asarray(y, float)) ** 2))


def log_loss(p, y):
    p, y = np.clip(np.asarray(p, float), EPS, 1 - EPS), np.asarray(y, float)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def reliability(p, y, bins=10):
    """Equal-width bins on [0, 1]: list of {lo, hi, n, mean_pred, observed}."""
    p, y = np.asarray(p, float), np.asarray(y, float)
    idx = np.minimum((p * bins).astype(int), bins - 1)
    out = []
    for b in range(bins):
        m = idx == b
        out.append({'lo': b / bins, 'hi': (b + 1) / bins, 'n': int(m.sum()),
                    'mean_pred': float(p[m].mean()) if m.any() else None,
                    'observed': float(y[m].mean()) if m.any() else None})
    return out


def ece(p, y, bins=10):
    p, y = np.asarray(p, float), np.asarray(y, float)
    idx = np.minimum((p * bins).astype(int), bins - 1)
    tot = np.bincount(idx, minlength=bins)
    sp = np.bincount(idx, weights=p, minlength=bins)
    sy = np.bincount(idx, weights=y, minlength=bins)
    m = tot > 0
    return float(np.sum(np.abs(sp[m] - sy[m])) / len(p))


def auc(conf, y):
    """P(confidence of a correct answer > confidence of a wrong one), ties count 1/2."""
    from scipy.stats import rankdata
    conf, y = np.asarray(conf, float), np.asarray(y, int)
    n1, n0 = int(y.sum()), int(len(y) - y.sum())
    if n1 == 0 or n0 == 0:
        return float('nan')
    r = rankdata(conf)
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def youden(flag, y):
    """flag: True = flagged as wrong. Positive class = wrong answer (y == 0). J = sensitivity + specificity - 1."""
    flag, wrong = np.asarray(flag, bool), np.asarray(y, int) == 0
    nw, nc = int(wrong.sum()), int((~wrong).sum())
    if nw == 0 or nc == 0:
        return float('nan'), float('nan'), float('nan')
    sens = float((flag & wrong).sum() / nw)
    spec = float((~flag & ~wrong).sum() / nc)
    return sens + spec - 1, sens, spec


def choose_threshold(conf, y):
    """Threshold t (flag when conf < t) maximising Youden J; candidates are midpoints between consecutive distinct
    values; ties go to the smaller t (as selflearn/tools/choose_threshold.py). Returns (t, J)."""
    vals = np.unique(np.asarray(conf, float))
    best = (-np.inf, -np.inf)
    for t in (vals[:-1] + vals[1:]) / 2:
        j = youden(np.asarray(conf) < t, y)[0]
        if j > best[0] + 1e-12:
            best = (j, float(t))
    return best[1], best[0]
