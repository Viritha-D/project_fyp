"""Textbook benchmark formulas written out explicitly in x1..xd (v24 Step 5A, STEP5_CRITERIA.md section 6).

Each generator takes the dimension d and a function v(i) that returns the text of variable i (1-based), so the same
definition yields the plain formula ("x3") and the shifted one ("(x3 - 0.25)"). Standard library only; this file only
builds strings and evaluates nothing.
"""
import math

_PI = repr(math.pi)


def _sum(terms):
    return '(' + ' + '.join(terms) + ')'


def sphere(d, v):
    return _sum(f'{v(i)}**2' for i in range(1, d + 1))


def ellipsoid(d, v):
    return _sum(f'{10 ** (6 * (i - 1) / (d - 1))!r}*{v(i)}**2' for i in range(1, d + 1))


def rastrigin(d, v):
    return f'{10 * d} + ' + _sum(f'({v(i)}**2 - 10*cos(2*pi*{v(i)}))' for i in range(1, d + 1))


def rosenbrock(d, v):
    return _sum(f'100*({v(i + 1)} - {v(i)}**2)**2 + (1 - {v(i)})**2' for i in range(1, d))


def ackley(d, v):
    sq = _sum(f'{v(i)}**2' for i in range(1, d + 1))
    cs = _sum(f'cos(2*pi*{v(i)})' for i in range(1, d + 1))
    return f'-20*exp(-0.2*sqrt({sq}/{d})) - exp({cs}/{d}) + 20 + e'


def griewank(d, v):
    sq = _sum(f'{v(i)}**2' for i in range(1, d + 1))
    pr = '*'.join(f'cos({v(i)}/sqrt({i}))' for i in range(1, d + 1))
    return f'1 + {sq}/4000 - {pr}'


def schwefel(d, v):
    return f'{418.9829 * d!r} - ' + _sum(f'{v(i)}*sin(sqrt(abs({v(i)})))' for i in range(1, d + 1))


def cigar(d, v):
    return f'{v(1)}**2 + 1000000*' + _sum(f'{v(i)}**2' for i in range(2, d + 1))


def discus(d, v):
    return f'1000000*{v(1)}**2 + ' + _sum(f'{v(i)}**2' for i in range(2, d + 1))


def different_powers(d, v):
    return _sum(f'abs({v(i)})**{2 + 4 * (i - 1) / (d - 1)!r}' for i in range(1, d + 1))


def zakharov(d, v):
    s1 = _sum(f'{v(i)}**2' for i in range(1, d + 1))
    s2 = _sum(f'{0.5 * i!r}*{v(i)}' for i in range(1, d + 1))
    return f'{s1} + {s2}**2 + {s2}**4'


def levy(d, v):
    w = lambda i: f'(1 + ({v(i)} - 1)/4)'  # noqa: E731
    mid = [f'({w(i)} - 1)**2*(1 + 10*sin(pi*{w(i)} + 1)**2)' for i in range(1, d)]
    return f'sin(pi*{w(1)})**2 + ' + _sum(mid) + f' + ({w(d)} - 1)**2*(1 + sin(2*pi*{w(d)})**2)'


def styblinski_tang(d, v):
    return '0.5*' + _sum(f'({v(i)}**4 - 16*{v(i)}**2 + 5*{v(i)})' for i in range(1, d + 1))


def alpine(d, v):
    return _sum(f'abs({v(i)}*sin({v(i)}) + 0.1*{v(i)})' for i in range(1, d + 1))


def salomon(d, v):
    r = 'sqrt(' + _sum(f'{v(i)}**2' for i in range(1, d + 1)) + ')'
    return f'1 - cos(2*pi*{r}) + 0.1*{r}'


def dixon_price(d, v):
    return f'({v(1)} - 1)**2 + ' + _sum(f'{i}*(2*{v(i)}**2 - {v(i - 1)})**2' for i in range(2, d + 1))


def michalewicz(d, v):
    return '-' + _sum(f'sin({v(i)})*sin({i}*{v(i)}**2/pi)**20' for i in range(1, d + 1))


# family id, family name (families_v5.json), generator, standard box. Order = STEP5_CRITERIA.md section 6 table (k).
FAMILIES = [
    ('F00266', 'sphere', sphere, (-5.12, 5.12)),
    ('F00319', 'ellipsoid', ellipsoid, (-5.0, 5.0)),
    ('F00054', 'rastrigin', rastrigin, (-5.12, 5.12)),
    ('F00053', 'rosenbrock', rosenbrock, (-5.0, 10.0)),
    ('F00320', 'ackley', ackley, (-32.768, 32.768)),
    ('F00294', 'griewank', griewank, (-600.0, 600.0)),
    ('F00660', 'schwefel', schwefel, (-500.0, 500.0)),
    ('F00446', 'cigar', cigar, (-5.0, 5.0)),
    ('F00447', 'discus', discus, (-5.0, 5.0)),
    ('F00048', 'different powers', different_powers, (-5.0, 5.0)),
    ('F00874', 'Zakharov', zakharov, (-5.0, 10.0)),
    ('F01912', 'Levy', levy, (-10.0, 10.0)),
    ('F01737', 'F4 (Styblinski-Tang)', styblinski_tang, (-5.0, 5.0)),
    ('F01495', 'Alpine', alpine, (-10.0, 10.0)),
    ('F00659', 'Salomon', salomon, (-100.0, 100.0)),
    ('F01494', 'Dixon-Price', dixon_price, (-10.0, 10.0)),
    ('F00872', 'Michalewicz', michalewicz, (0.0, math.pi)),
]
REFERENCE_DIMS = (2, 5, 10, 20)
HELDOUT_DIMS = (3, 7, 15, 30)


def plain(i):
    return f'x{i}'


def shifted(lower, upper):
    """s_i = (upper - lower) * (0.2 * frac(0.618034 * i) - 0.1), rounded to 6 decimals (STEP5_CRITERIA.md 7(d))."""
    def v(i):
        s = round((upper - lower) * (0.2 * ((0.618034 * i) % 1.0) - 0.1), 6)
        return f'(x{i} - {s!r})' if s >= 0 else f'(x{i} + {-s!r})'
    return v
