"""
Shadow mode: for the 55 development queries, print the existing trigger decision and the experimental calibrated
decision side by side. Nothing in the app changes: this script only reads calibration/dev_features.json and
calibration/calibrator.json and prints.

existing  = (p1 < 0.0134) OR feature conflict  (selflearn/trigger.py, as the app runs it; p1 = stacked probability of the
            blend 0.5 rank-1 family)
calibrated = calibrated_confidence(..., method) < threshold chosen on the paper-derived set (calibrator.json)

Usage: python calibration/shadow.py [--method logistic|platt|isotonic] [--target hit1|hit5]
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'calibration'))
from calibrate import calibrated_confidence  # noqa: E402


def shadow_rows(method='logistic', target='hit1'):
    dev = json.loads((ROOT / 'calibration/dev_features.json').read_text(encoding='utf-8'))
    params = json.loads((ROOT / 'calibration/calibrator.json').read_text(encoding='utf-8'))
    t_cur = params['current_trigger_threshold']
    t_cal = params['systems']['blend'][target]['thresholds'][method]
    out = []
    for r in dev['rows']:
        s = r['blend']
        conf = calibrated_confidence(s, method=method, system='blend', target=target, params=params)
        out.append({'query_id': r['query_id'], 'group': r['group'], 'p1': s['p1'],
                    'existing_low_p1': s['p1'] < t_cur, 'existing_conflict': r['feature_conflict'],
                    'existing_triggered': s['p1'] < t_cur or r['feature_conflict'],
                    'calibrated_conf': conf, 'calibrated_triggered': conf < t_cal, 'top1_correct': bool(s['hit1']),
                    'top5_correct': bool(s['hit5'])})
    return out, t_cur, t_cal


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--method', default='logistic', choices=['logistic', 'platt', 'isotonic'])
    ap.add_argument('--target', default='hit1', choices=['hit1', 'hit5'])
    a = ap.parse_args()
    rows, t_cur, t_cal = shadow_rows(a.method, a.target)
    print(f'Shadow mode (no app behaviour changes). Development queries only (n = {len(rows)}); the threshold {t_cur} '
          f'was chosen on them, so the existing trigger is in-sample here.')
    print(f'existing: p1 < {t_cur} OR feature conflict | calibrated: {a.method} ({a.target}) < {t_cal:.4f}\n')
    print(f'{"query":6} {"group":28} {"p1":>7} {"existing":>9} {"calib.conf":>10} {"calibrated":>10} {"top1 ok":>8} {"top5 ok":>8}')
    for r in rows:
        ex = 'FLAG' + ('*' if r['existing_conflict'] else '') if r['existing_triggered'] else '-'
        print(f"{r['query_id']:6} {r['group'][:28]:28} {r['p1']:7.4f} {ex:>9} {r['calibrated_conf']:10.3f} "
              f"{'FLAG' if r['calibrated_triggered'] else '-':>10} {str(r['top1_correct']):>8} {str(r['top5_correct']):>8}")
    agree = sum(r['existing_triggered'] == r['calibrated_triggered'] for r in rows)
    print(f"\nflagged: existing {sum(r['existing_triggered'] for r in rows)}, calibrated {sum(r['calibrated_triggered'] for r in rows)}; "
          f"same decision on {agree} of {len(rows)} queries. (* = feature-conflict branch)")


if __name__ == '__main__':
    sys.exit(main())
