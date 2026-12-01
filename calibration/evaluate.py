"""
Held-out evaluation of candidates A-E (calibration/CRITERIA.md). Read-only on every existing file.

1. Paper-derived set, seeds 42 (primary) and 43 (replication): nested 5-fold CV on the existing folds. Calibrators and
   D's / A-C's trigger thresholds are fitted on training folds only (inner OOF stacker probabilities) and applied to
   the held-out fold (stored OOF probabilities). Systems: blend (primary) and stacked; targets hit1 (primary) and hit5.
2. Distribution shift: fit on all seed-42 paper-derived predictions, evaluate on the 55 development queries
   (calibration/dev_features.json). E and E+ are in-sample there (the threshold 0.0134 was chosen on these queries).
3. Paired bootstrap: 10,000 resamples, seed 42.

Writes calibration/results.json and calibration/results_tables.md.
Usage: python calibration/evaluate.py   (frozen environment)
"""

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'calibration'))
import calibrate as cal  # noqa: E402
import paper_data  # noqa: E402
from signals import FEATURES  # noqa: E402

E_T = 0.0134
B_RESAMPLES = 10_000
CANDS = ['A', 'B', 'C', 'D']
SYSTEMS, TARGETS = ('blend', 'stacked'), ('hit1', 'hit5')


def fit_all(train, system, target):
    p1 = np.array([r['p1'] for r in train])
    y = np.array([r[target] for r in train])
    X = cal.feature_matrix(train, system)
    return {'platt': cal.fit_platt(p1, y), 'isotonic': cal.fit_isotonic(p1, y),
            'logistic': cal.fit_logistic(X, y, FEATURES[system])}


def predict(params, rows, system):
    p1 = np.array([r['p1'] for r in rows])
    return {'A': p1, 'B': cal.apply_platt(params['platt'], p1), 'C': cal.apply_isotonic(params['isotonic'], p1),
            'D': cal.apply_logistic(params['logistic'], cal.feature_matrix(rows, system))}


def summarize(conf, flags, y):
    out = {}
    for c in conf:
        j, se, sp = cal.youden(flags[c], y)
        out[c] = {'n': int(len(y)), 'brier': cal.brier(conf[c], y), 'log_loss': cal.log_loss(conf[c], y),
                  'ece10': cal.ece(conf[c], y, 10), 'ece5': cal.ece(conf[c], y, 5), 'auc': cal.auc(conf[c], y),
                  'youden_j': j, 'sensitivity': se, 'specificity': sp, 'n_flagged': int(np.sum(flags[c])),
                  'mean_conf': float(np.mean(conf[c])), 'observed': float(np.mean(y)),
                  'reliability10': cal.reliability(conf[c], y, 10), 'reliability5': cal.reliability(conf[c], y, 5)}
    return out


def bootstrap(conf, flags, y, extra_flags=None):
    """Paired bootstrap over queries. Differences: AUC and J vs E (E's AUC = A's AUC: E is a threshold on p1),
    Brier and ECE10 vs A. extra_flags: {name: flags} compared on J with E (e.g. E+)."""
    rng = np.random.default_rng(cal.SEED)
    n = len(y)
    keys = [f'auc {c}-E' for c in 'BCD'] + [f'J {c}-E' for c in CANDS] + [f'brier {c}-A' for c in 'BCD'] + \
           [f'ece10 {c}-A' for c in 'BCD'] + [f'J {k}-E' for k in (extra_flags or {})]
    acc = {k: np.empty(B_RESAMPLES) for k in keys}
    allf = {**flags, **(extra_flags or {})}
    for b in range(B_RESAMPLES):
        i = rng.integers(0, n, n)
        yb = y[i]
        a = {c: cal.auc(conf[c][i], yb) for c in CANDS}
        j = {c: cal.youden(allf[c][i], yb)[0] for c in allf}
        br = {c: cal.brier(conf[c][i], yb) for c in CANDS}
        ec = {c: cal.ece(conf[c][i], yb, 10) for c in CANDS}
        for c in 'BCD':
            acc[f'auc {c}-E'][b] = a[c] - a['A']
            acc[f'brier {c}-A'][b] = br[c] - br['A']
            acc[f'ece10 {c}-A'][b] = ec[c] - ec['A']
        for c in CANDS:
            acc[f'J {c}-E'][b] = j[c] - j['E']
        for k in (extra_flags or {}):
            acc[f'J {k}-E'][b] = j[k] - j['E']
    point = {}
    j0 = {c: cal.youden(allf[c], y)[0] for c in allf}
    a0 = {c: cal.auc(conf[c], y) for c in CANDS}
    for c in 'BCD':
        point[f'auc {c}-E'] = a0[c] - a0['A']
        point[f'brier {c}-A'] = cal.brier(conf[c], y) - cal.brier(conf['A'], y)
        point[f'ece10 {c}-A'] = cal.ece(conf[c], y, 10) - cal.ece(conf['A'], y, 10)
    for c in CANDS:
        point[f'J {c}-E'] = j0[c] - j0['E']
    for k in (extra_flags or {}):
        point[f'J {k}-E'] = j0[k] - j0['E']
    return {k: {'diff': float(point[k]), 'lo': float(np.nanpercentile(acc[k], 2.5)),
                'hi': float(np.nanpercentile(acc[k], 97.5))} for k in keys}


def nested_cv(d, system, target):
    rows = d['rows']
    held = [paper_data.example(r, d['stored'], system) for r in rows]
    y = np.array([h[target] for h in held])
    fold = np.array([r['fold'] for r in rows])
    conf = {c: np.zeros(len(rows)) for c in CANDS}
    flags = {c: np.zeros(len(rows), bool) for c in CANDS}
    thresholds = {c: {} for c in CANDS}
    for f in d['folds']:
        tr_rows = [paper_data.example(r, d['inner'][f], system) for r in rows if r['fold'] != f]
        ytr = np.array([r[target] for r in tr_rows])
        params = fit_all(tr_rows, system, target)
        ctr = predict(params, tr_rows, system)
        te = fold == f
        cte = predict(params, [h for h, m in zip(held, te) if m], system)
        for c in CANDS:
            t, _ = cal.choose_threshold(ctr[c], ytr)
            thresholds[c][int(f)] = t
            conf[c][te] = cte[c]
            flags[c][te] = cte[c] < t
    flags['E'] = conf['A'] < E_T
    res = summarize(conf, flags, y)
    res['E'] = {k: res['A'][k] for k in ('n', 'auc', 'observed')}
    j, se, sp = cal.youden(flags['E'], y)
    res['E'].update({'youden_j': j, 'sensitivity': se, 'specificity': sp, 'n_flagged': int(flags['E'].sum()),
                     'threshold': E_T})
    for c in CANDS:
        res[c]['thresholds_by_fold'] = thresholds[c]
    groups = {}
    for g in sorted({r['category'] for r in rows}):
        m = np.array([r['category'] == g for r in rows])
        groups[g] = {'n': int(m.sum()), 'observed': float(y[m].mean()),
                     **{f'mean_conf_{c}': float(conf[c][m].mean()) for c in CANDS}}
    return {'n': len(rows), 'base_rate': float(y.mean()), 'candidates': res,
            'bootstrap': bootstrap(conf, flags, y), 'groups': groups}


def shift_check(d42, dev, system, target):
    train = [paper_data.example(r, d42['stored'], system) for r in d42['rows']]
    ytr = np.array([r[target] for r in train])
    params = fit_all(train, system, target)
    ctr = predict(params, train, system)
    test = [r[system] for r in dev['rows']]
    y = np.array([r[target] for r in test])
    conf = predict(params, test, system)
    th = {c: cal.choose_threshold(ctr[c], ytr)[0] for c in CANDS}
    flags = {c: conf[c] < th[c] for c in CANDS}
    flags['E'] = conf['A'] < E_T
    extra = {}
    if system == 'blend':
        extra['E+'] = flags['E'] | np.array([r['feature_conflict'] for r in dev['rows']])
    res = summarize(conf, flags, y)
    for name in ['E'] + list(extra):
        fl = flags['E'] if name == 'E' else extra[name]
        j, se, sp = cal.youden(fl, y)
        res[name] = {'n': int(len(y)), 'auc': res['A']['auc'] if name == 'E' else None, 'youden_j': j,
                     'sensitivity': se, 'specificity': sp, 'n_flagged': int(fl.sum()), 'in_sample': True}
    for c in CANDS:
        res[c]['threshold_from_paper_set'] = th[c]
    groups = {}
    for g in sorted({r['group'] for r in dev['rows']}):
        m = np.array([r['group'] == g for r in dev['rows']])
        groups[g] = {'n': int(m.sum()), 'observed': float(y[m].mean()),
                     **{f'mean_conf_{c}': float(conf[c][m].mean()) for c in CANDS}}
    return {'n': len(y), 'base_rate': float(y.mean()), 'candidates': res,
            'bootstrap': bootstrap(conf, flags, y, extra), 'groups': groups}


def versions():
    import platform
    import pandas
    import scipy
    import sklearn
    return {'python': platform.python_version(), 'numpy': np.__version__, 'scipy': scipy.__version__,
            'scikit-learn': sklearn.__version__, 'pandas': pandas.__version__}


# ------------------------------------------------------------------------------------------------------ tables
def f3(x):
    return '–' if x is None or (isinstance(x, float) and np.isnan(x)) else f'{x:.3f}'


def ci(b):
    return f"{b['diff']:+.3f} [{b['lo']:+.3f}, {b['hi']:+.3f}]"


def table_block(title, r):
    c = r['candidates']
    L = [f'### {title}', '', f"n = {r['n']}; observed rate = {r['base_rate']:.3f}", '',
         '| candidate | Brier | log loss | ECE (10 bins) | ECE (5 bins) | AUC | Youden J | sensitivity | specificity | flagged |',
         '|---|---|---|---|---|---|---|---|---|---|']
    for k in CANDS:
        x = c[k]
        L.append(f"| {k} | {f3(x['brier'])} | {f3(x['log_loss'])} | {f3(x['ece10'])} | {f3(x['ece5'])} | {f3(x['auc'])} | "
                 f"{f3(x['youden_j'])} | {f3(x['sensitivity'])} | {f3(x['specificity'])} | {x['n_flagged']} |")
    for k in [k for k in ('E', 'E+') if k in c]:
        x = c[k]
        tag = ' (in-sample)' if x.get('in_sample') else ''
        L.append(f"| {k}{tag} | – | – | – | – | {f3(x.get('auc'))} | {f3(x['youden_j'])} | {f3(x['sensitivity'])} | "
                 f"{f3(x['specificity'])} | {x['n_flagged']} |")
    L += ['', 'Paired bootstrap, 10,000 resamples, seed 42 (difference [95% interval]):', '',
          '| comparison | difference |', '|---|---|']
    L += [f'| {k} | {ci(v)} |' for k, v in r['bootstrap'].items()]
    return L


def reliability_block(title, r, cands=CANDS, key='reliability10'):
    L = [f'#### Reliability, {title} ({key[-2:] if key.endswith("10") else "5"} equal-width bins; * = fewer than 20 queries)', '',
         '| bin | ' + ' | '.join(f'{c}: n / predicted / observed' for c in cands) + ' |', '|---|' + '---|' * len(cands)]
    nb = len(r['candidates']['A'][key])
    for b in range(nb):
        cells = []
        for c in cands:
            x = r['candidates'][c][key][b]
            cells.append('–' if x['n'] == 0 else f"{x['n']}{'*' if x['n'] < 20 else ''} / {x['mean_pred']:.3f} / {x['observed']:.3f}")
        lo, hi = r['candidates']['A'][key][b]['lo'], r['candidates']['A'][key][b]['hi']
        L.append(f'| {lo:.1f}–{hi:.1f} | ' + ' | '.join(cells) + ' |')
    return L


def group_block(title, r):
    L = [f'#### Groups, {title}', '', '| group | n | observed | mean A | mean B | mean C | mean D |', '|---|---|---|---|---|---|---|']
    for g, x in r['groups'].items():
        L.append(f"| {g} | {x['n']} | {x['observed']:.3f} | " + ' | '.join(f"{x[f'mean_conf_{c}']:.3f}" for c in CANDS) + ' |')
    return L


def decision(r):
    c, b = r['candidates'], r['bootstrap']
    out = {}
    for k in 'BCD':
        cond1 = c[k]['brier'] < c['A']['brier'] and c[k]['ece10'] < c['A']['ece10']
        cond2 = (c[k]['auc'] > c['E']['auc'] and b[f'auc {k}-E']['lo'] > 0 and
                 c[k]['youden_j'] > c['E']['youden_j'] and b[f'J {k}-E']['lo'] > 0)
        out[k] = {'calibration_beats_raw': bool(cond1), 'trigger_beats_E_with_ci': bool(cond2), 'adopt': bool(cond1 and cond2)}
    return out


def main():
    dev = json.loads((ROOT / 'calibration/dev_features.json').read_text(encoding='utf-8'))
    data = {s: paper_data.build(s) for s in (42, 43)}
    res = {'versions': versions(), 'e_threshold': E_T, 'bootstrap_resamples': B_RESAMPLES, 'seed': cal.SEED,
           'nested_repro_max_abs_diff': {s: data[s]['repro_max_abs_diff'] for s in data}, 'paper': {}, 'dev_shift': {}}
    for s in (42, 43):
        for system in SYSTEMS:
            for target in TARGETS:
                k = f'seed{s} {system} {target}'
                res['paper'][k] = nested_cv(data[s], system, target)
                res['paper'][k]['decision'] = decision(res['paper'][k])
                print(k, 'done', flush=True)
    for system in SYSTEMS:
        for target in TARGETS:
            k = f'{system} {target}'
            res['dev_shift'][k] = shift_check(data[42], dev, system, target)
            res['dev_shift'][k]['decision_descriptive_only'] = decision(res['dev_shift'][k])
            print('dev', k, 'done', flush=True)
    (ROOT / 'calibration/results.json').write_text(json.dumps(res, indent=1, default=float) + '\n', encoding='utf-8')
    L = ['# Calibration results (generated by calibration/evaluate.py; do not edit by hand)', '',
         f"Versions: {res['versions']}. Bootstrap: {B_RESAMPLES} resamples, seed {cal.SEED}. E: p1 < {E_T}.",
         f"Nested refit check (max |refit - stored prob|): {res['nested_repro_max_abs_diff']}.", '',
         '## Paper-derived set, held-out (nested 5-fold CV)', '']
    for k, r in res['paper'].items():
        L += table_block(k, r) + [''] + reliability_block(k, r) + [''] + reliability_block(k, r, key='reliability5') + \
             [''] + group_block(k, r) + ['', f"Decision rule: {json.dumps(r['decision'])}", '']
    L += ['## Distribution shift: fit on paper-derived seed 42, evaluate on the 55 development queries', '',
          'E and E+ are in-sample here: the threshold 0.0134 was chosen on these queries. Descriptive only.', '']
    for k, r in res['dev_shift'].items():
        L += table_block(f'dev {k}', r) + [''] + reliability_block(f'dev {k}', r) + [''] + group_block(f'dev {k}', r) + \
             ['', f"Decision rule (descriptive only): {json.dumps(r['decision_descriptive_only'])}", '']
    (ROOT / 'calibration/results_tables.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    print('wrote calibration/results.json and calibration/results_tables.md')


if __name__ == '__main__':
    sys.exit(main())
