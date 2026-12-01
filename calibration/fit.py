"""
Fit the experimental calibrators on ALL seed-42 paper-derived out-of-fold predictions and save calibration/calibrator.json.
Default-off: nothing in the app or the frozen system reads calibrator.json. The held-out evaluation is
calibration/evaluate.py; this file only produces the parameters that calibrated_confidence() and shadow.py use.

Usage: python calibration/fit.py   (frozen environment)
"""

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'calibration'))
import calibrate as cal  # noqa: E402
import evaluate  # noqa: E402
import paper_data  # noqa: E402


def main():
    d = paper_data.build(42)
    out = {'about': 'EXPERIMENTAL, default-off calibrators (calibration/REPORT.md). Fitted on all seed-42 paper-derived '
                    'out-of-fold predictions. They did not meet the pre-registered decision rule and do not transfer to '
                    'human-written queries; do not use them to change app behaviour.',
           'fitted_on': {'set': 'automatic evaluation, seed 42 (out-of-fold)', 'n': len(d['rows'])},
           'versions': evaluate.versions(), 'seed': cal.SEED, 'current_trigger_threshold': evaluate.E_T, 'systems': {}}
    for system in evaluate.SYSTEMS:
        rows = [paper_data.example(r, d['stored'], system) for r in d['rows']]
        out['systems'][system] = {}
        for target in evaluate.TARGETS:
            y = np.array([r[target] for r in rows])
            params = evaluate.fit_all(rows, system, target)
            conf = evaluate.predict(params, rows, system)
            params['thresholds'] = {k: cal.choose_threshold(conf[c], y)[0]
                                    for k, c in (('raw', 'A'), ('platt', 'B'), ('isotonic', 'C'), ('logistic', 'D'))}
            params['observed_rate'] = float(y.mean())
            out['systems'][system][target] = params
    (ROOT / 'calibration/calibrator.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8')
    b = out['systems']['blend']['hit1']['logistic']
    print('blend hit1 logistic (standardised coefficients):',
          {f: round(c, 3) for f, c in zip(b['features'], b['coef'])}, 'intercept', round(b['intercept'], 3))
    print('thresholds blend hit1:', {k: round(v, 4) for k, v in out['systems']['blend']['hit1']['thresholds'].items()})


if __name__ == '__main__':
    sys.exit(main())
