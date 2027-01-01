"""Landscape features for a typed formula and the closest reference families (v24 Step 5A, STEP5_CRITERIA.md).

Default OFF: app.py does not import this module. Standard library only. analyse() never raises on user input; it
returns {'ok': False, ...} with the fixed unsupported-input message and a reason instead.
"""
import json
import math
import operator
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from formula import UNSUPPORTED, Formula, FormulaError  # noqa: E402

VERSION = 'v2.4-ela-1'
SEED = 20270101
WALK_STEPS = 200
MAX_BOX = 1e6
FEATURES = ('y_skew', 'y_kurt', 'lin_r2', 'quad_r2', 'quad_cond', 'disp10', 'fdc', 'walk_acf1', 'walk_turns')
REFERENCE = HERE / 'reference_features.json'
TOP = 3


# ---------------------------------------------------------------------------------------------- sampling
def design_size(d):
    return min(50 * d, 1000)


def max_evaluations(d):
    return design_size(d) + WALK_STEPS + 1


def sample(f, lower, upper):
    """Design sample and random walk (STEP5_CRITERIA.md section 4). Returns (X, y, walk_y) or raises FormulaError."""
    d, rng, w = f.dim, random.Random(SEED), upper - lower
    X = [[lower + w * rng.random() for _ in range(d)] for _ in range(design_size(d))]
    p = [lower + w * rng.random() for _ in range(d)]
    walk = [p]
    sigma = 0.05 * w / math.sqrt(d)
    for _ in range(WALK_STEPS):
        q = []
        for v in p:
            v += rng.gauss(0.0, sigma)
            for _ in range(8):                     # reflect back into the box; steps are ~5% of the side
                if v < lower:
                    v = 2 * lower - v
                elif v > upper:
                    v = 2 * upper - v
                else:
                    break
            q.append(min(max(v, lower), upper))
        walk.append(q)
        p = q
    y = [f.value(x) for x in X]
    wy = [f.value(x) for x in walk]
    if any(v is None for v in y) or any(v is None for v in wy):
        raise FormulaError('non_finite', 'undefined or overflowing at some sampled points in the box '
                           '(for example division by zero, log or sqrt of a negative number, or overflow)')
    if max(y) == min(y):
        raise FormulaError('constant', 'the formula is constant on the sampled points')
    return X, y, wy


# ---------------------------------------------------------------------------------------------- features
def _moments(y):
    n = len(y)
    m = sum(y) / n
    c = [v - m for v in y]
    m2 = sum(v * v for v in c) / n
    m3 = sum(v ** 3 for v in c) / n
    m4 = sum(v ** 4 for v in c) / n
    return m3 / m2 ** 1.5, m4 / m2 ** 2 - 3.0


def _solve(A, b):
    """Gaussian elimination with partial pivoting on copies of A and b."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        pv = M[c][c]
        if pv == 0.0:
            continue
        for r in range(c + 1, n):
            fct = M[r][c] / pv
            if fct:
                Mr, Mc = M[r], M[c]
                for k in range(c, n + 1):
                    Mr[k] -= fct * Mc[k]
    x = [0.0] * n
    for c in range(n - 1, -1, -1):
        s = M[c][n] - sum(M[c][k] * x[k] for k in range(c + 1, n))
        x[c] = s / M[c][c] if M[c][c] else 0.0
    return x


def _fit(cols, y):
    """Least squares by the normal equations with a ridge of 1e-10 * trace / p. Returns (coefficients, R^2)."""
    p = len(cols)
    A = [[0.0] * p for _ in range(p)]
    for j in range(p):
        for k in range(j, p):
            A[j][k] = A[k][j] = math.fsum(map(operator.mul, cols[j], cols[k]))
    lam = 1e-10 * sum(A[j][j] for j in range(p)) / p
    for j in range(p):
        A[j][j] += lam
    b = [math.fsum(map(operator.mul, c, y)) for c in cols]
    beta = _solve(A, b)
    n = len(y)
    pred = [0.0] * n
    for bj, c in zip(beta, cols):
        pred = [pv + bj * cv for pv, cv in zip(pred, c)]
    m = sum(y) / n
    sst = math.fsum((v - m) ** 2 for v in y)
    sse = math.fsum((v - q) ** 2 for v, q in zip(y, pred))
    return beta, 1.0 - sse / sst


def _corr(a, b):
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    sab = math.fsum((u - ma) * (v - mb) for u, v in zip(a, b))
    saa = math.fsum((u - ma) ** 2 for u in a)
    sbb = math.fsum((v - mb) ** 2 for v in b)
    return sab / math.sqrt(saa * sbb) if saa > 0 and sbb > 0 else 0.0


def _mean_pairwise(P):
    n = len(P)
    return math.fsum(math.dist(P[i], P[j]) for i in range(n) for j in range(i + 1, n)) / (n * (n - 1) / 2)


def features(X, y, wy, lower, upper):
    n, d = len(X), len(X[0])
    skew, kurt = _moments(y)
    z = [[(2 * v - lower - upper) / (upper - lower) for v in row] for row in X]
    one = [1.0] * n
    lin = [one] + [[row[i] for row in z] for i in range(d)]
    _, lin_r2 = _fit(lin, y)
    quad = lin + [[row[i] ** 2 for row in z] for i in range(d)]
    beta, quad_r2 = _fit(quad, y)
    a = [abs(v) for v in beta[1 + d:]]
    cond = 8.0 if min(a) == 0.0 else min(max(math.log10(max(a) / min(a)), 0.0), 8.0)
    order = sorted(range(n), key=lambda i: (y[i], i))
    k = max(2, math.ceil(0.1 * n))
    disp = _mean_pairwise([X[i] for i in order[:k]]) / _mean_pairwise(X)
    best = X[order[0]]
    fdc = _corr(y, [math.dist(x, best) for x in X])
    m = sum(wy) / len(wy)
    c = [v - m for v in wy]
    den = math.fsum(v * v for v in c)
    acf = math.fsum(c[t] * c[t + 1] for t in range(len(c) - 1)) / den if den > 0 else 0.0
    diffs = [wy[t + 1] - wy[t] for t in range(len(wy) - 1)]
    turns = sum(1 for t in range(len(diffs) - 1) if diffs[t] * diffs[t + 1] < 0) / (len(diffs) - 1)
    return dict(zip(FEATURES, (skew, kurt, lin_r2, quad_r2, cond, disp, fdc, acf, turns)))


def check_box(lower, upper):
    for v in (lower, upper):
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or abs(v) > MAX_BOX:
            raise FormulaError('bad_bounds', f'box bounds must be finite numbers within ±{MAX_BOX:g}')
    if not lower < upper:
        raise FormulaError('bad_bounds', 'the lower bound must be below the upper bound')
    return float(lower), float(upper)


def measure(text, lower=-5.0, upper=5.0):
    """(Formula, features) for a formula text; raises FormulaError on anything unsupported."""
    lower, upper = check_box(lower, upper)
    f = Formula(text)
    X, y, wy = sample(f, lower, upper)
    return f, features(X, y, wy, lower, upper)


# ---------------------------------------------------------------------------------------------- matching
def load_reference(path=REFERENCE):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def standardiser(entries):
    mean, sd = {}, {}
    for k in FEATURES:
        vals = [e['features'][k] for e in entries]
        m = sum(vals) / len(vals)
        s = math.sqrt(sum((v - m) ** 2 for v in vals) / len(vals))
        mean[k], sd[k] = m, (s if s > 0 else 1.0)
    return mean, sd


def rank_families(feat, ref):
    mean, sd = standardiser(ref['entries'])
    z = {k: (feat[k] - mean[k]) / sd[k] for k in FEATURES}
    best = {}
    for e in ref['entries']:
        dist = math.sqrt(sum((z[k] - (e['features'][k] - mean[k]) / sd[k]) ** 2 for k in FEATURES))
        cur = best.get(e['family_id'])
        if cur is None or dist < cur[0]:
            best[e['family_id']] = (dist, e)
    order = sorted(best, key=lambda fid: (best[fid][0], fid))
    return [{'family_id': fid, 'family_name': best[fid][1]['family_name'], 'distance': best[fid][0],
             'nearest_reference_dimension': best[fid][1]['dimension']} for fid in order]


def analyse(text, lower=-5.0, upper=5.0, reference=None):
    """Features of the formula and the three closest reference families, or a rejection. Never raises on input."""
    try:
        f, feat = measure(text, lower, upper)
    except FormulaError as ex:
        return {'ok': False, 'version': VERSION, 'reason': ex.code, 'detail': ex.detail,
                'message': f'{UNSUPPORTED} Reason: {ex.detail}.'}
    ref = reference or load_reference()
    ranked = rank_families(feat, ref)
    top = [dict(r, distance=round(r['distance'], 6)) for r in ranked[:TOP]]
    lines = [f'Landscape features of this {f.dim}-dimensional formula on the box [{lower:g}, {upper:g}] are closest to:']
    lines += [f"{i}. {t['family_name']} ({t['family_id']}), distance {t['distance']:.3f}" for i, t in enumerate(top, 1)]
    lines.append(f"Only {len(ref['families'])} classic benchmark families are in the reference set, so any other "
                 'formula can only be matched to the nearest of them. This is a similarity, not a recommendation.')
    return {'ok': True, 'version': VERSION, 'dimension': f.dim, 'box': [lower, upper],
            'evaluations': max_evaluations(f.dim), 'features': {k: round(v, 6) for k, v in feat.items()},
            'closest': top, 'text': '\n'.join(lines)}
