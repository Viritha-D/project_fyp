"""Unit tests for the experimental calibration module (default-off; the app never imports it)."""
import json
import math
from pathlib import Path

import numpy as np
import pytest

import calibrate as cal
from signals import FEATURES, entropy5, query_signals, stacked_order

HERE = Path(__file__).resolve().parents[1]


def test_metrics_basic():
    y = np.array([1, 0, 1, 0])
    assert cal.brier([1, 0, 1, 0], y) == 0.0
    assert cal.brier([0.5] * 4, y) == pytest.approx(0.25)
    assert cal.ece([0.5] * 4, y) == pytest.approx(0.0)
    assert cal.ece([0.9, 0.9, 0.9, 0.9], y) == pytest.approx(0.4)
    assert cal.log_loss([0.5] * 4, y) == pytest.approx(math.log(2))


def test_auc_and_youden():
    y = np.array([1, 1, 0, 0])
    assert cal.auc([0.9, 0.8, 0.2, 0.1], y) == 1.0
    assert cal.auc([0.1, 0.2, 0.8, 0.9], y) == 0.0
    assert cal.auc([0.5] * 4, y) == 0.5
    j, sens, spec = cal.youden(np.array([False, False, True, True]), y)      # flags exactly the wrong ones
    assert (j, sens, spec) == (1.0, 1.0, 1.0)


def test_choose_threshold_ties_go_to_smaller():
    t, j = cal.choose_threshold([0.1, 0.2, 0.3, 0.4], [0, 0, 1, 1])
    assert t == pytest.approx(0.25) and j == pytest.approx(1.0)


def test_reliability_bins():
    rel = cal.reliability([0.05, 0.15, 0.95], [0, 1, 1], bins=10)
    assert [b['n'] for b in rel] == [1, 1, 0, 0, 0, 0, 0, 0, 0, 1]


def test_exported_params_match_sklearn():
    from sklearn.isotonic import IsotonicRegression
    from sklearn.linear_model import LogisticRegression
    rng = np.random.default_rng(42)
    p = rng.uniform(0.001, 0.5, 300)
    y = (rng.uniform(size=300) < p).astype(int)
    pl = cal.fit_platt(p, y)
    ref = LogisticRegression(C=1e6, max_iter=5000, random_state=42).fit(cal._logit(p)[:, None], y)
    assert np.allclose(cal.apply_platt(pl, p), ref.predict_proba(cal._logit(p)[:, None])[:, 1])
    iso = cal.fit_isotonic(p, y)
    ref = IsotonicRegression(y_min=0, y_max=1, out_of_bounds='clip').fit(p, y)
    assert np.allclose(cal.apply_isotonic(iso, p), ref.predict(p))
    X = np.c_[p, rng.normal(size=300)]
    lg = cal.fit_logistic(X, y, ['a', 'b'])
    assert np.all((cal.apply_logistic(lg, X) > 0) & (cal.apply_logistic(lg, X) < 1))


def test_single_monotone_transform_keeps_auc():
    rng = np.random.default_rng(42)
    p = rng.uniform(0.001, 0.5, 200)
    y = (rng.uniform(size=200) < p).astype(int)
    assert cal.auc(cal.apply_platt(cal.fit_platt(p, y), p), y) == pytest.approx(cal.auc(p, y))


def test_signals():
    probs = {'F2': 0.3, 'F1': 0.3, 'F3': 0.1}
    assert stacked_order(probs) == ['F1', 'F2', 'F3']                       # ties by family id
    s = query_signals(probs, ['F9', 'F1'], {'popularity': 'F9', 'bm25_only': 'F9', 'dense_only': 'F1',
                                           'full_v2': 'F9', 'paper_knn': 'F2'}, 'a b c')
    assert s['p1'] == 0.0 and s['margin'] == -0.3 and s['agree'] == 3.0     # F9 is not a stacked candidate
    assert s['n_cands'] == 3.0 and s['stacked_p1'] == 0.3 and s['log_len'] == pytest.approx(math.log(4))
    assert entropy5({'a': 0.5, 'b': 0.5}) == pytest.approx(math.log(2))


def test_calibrator_json_and_apply():
    params = json.loads((HERE / 'calibrator.json').read_text())
    assert 'EXPERIMENTAL' in params['about']
    for system in ('blend', 'stacked'):
        for target in ('hit1', 'hit5'):
            p = params['systems'][system][target]
            assert p['logistic']['features'] == FEATURES[system] and len(FEATURES[system]) <= 8
    sig = {'p1': 0.05, 'margin': 0.01, 'entropy5': 1.5, 'agree': 2.0, 'n_cands': 25.0, 'log_len': 3.0, 'stacked_p1': 0.08}
    assert cal.calibrated_confidence(sig, method='raw') == 0.05
    for m in ('platt', 'isotonic', 'logistic'):
        assert 0.0 <= cal.calibrated_confidence(sig, method=m, params=params) <= 1.0


def test_shadow_runs_without_app():
    import ast
    import shadow
    rows, t_cur, _ = shadow.shadow_rows()
    assert len(rows) == 55 and t_cur == 0.0134
    assert sum(r['existing_triggered'] for r in rows) == 7        # as selflearn/threshold.json: 7 triggered by either rule
    for f in ('shadow.py', 'calibrate.py', 'signals.py'):              # the experiment never imports the app or the fallback
        tree = ast.parse((HERE / f).read_text())
        mods = {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module} | \
               {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        assert not {m for m in mods if m.split('.')[0] in ('app', 'streamlit', 'selflearn', 'core', 'live')}, (f, mods)
