"""Unit tests for the v2.4 query-normalisation module (experimental; not used by the app or v2.3)."""
import json
import time

import pytest

from normalise import VERSION, normalise

SAMPLES = ['benchmarks for TSP with a GA', 'bumpy functions with many local optima, D=30, CEC 2017 F15',
           'multi-objectve probelms with two goals that fight', 'rastrign and schwefel functions',
           'delivery routes for trucks with time windows', 'the answer changes each run',
           'MOEA/D vs NSGA-II on DTLZ and WFG', 'which suite should I use for my new algorithm']


@pytest.mark.parametrize('q', SAMPLES)
def test_idempotent(q):
    a = normalise(q).augmented
    assert normalise(a).augmented == a


def test_clean_text_unchanged():
    for q in ['which benchmark functions are standard for continuous optimization',
              'multimodal functions with many variables', 'scheduling problems with constraints']:
        r = normalise(q)
        assert r.augmented == q and r.changes == []


def test_protected_terms_untouched():
    q = 'rastrigin schwefel ackley griewank rosenbrock nsga moead BBOB CEC2017 F15 D=30 10D 2017 HPOBench'
    r = normalise(q)
    assert r.augmented.startswith(q)                    # nothing in the user's text replaced
    assert not [c for c in r.changes if c['rule'] in ('typo', 'uncertain')]


def test_typo_fixed_and_logged():
    r = normalise('rastrign function')
    assert r.augmented == 'rastrigin function'
    assert r.changes == [{'token': 'rastrign', 'replacement': 'rastrigin', 'rule': 'typo', 'confidence': 1.0}]
    assert normalise('multi-objectve problems').augmented.startswith('multi-objective problems')


def test_no_user_word_deleted_by_expansions():
    q = 'need delivery routes and a GA'
    r = normalise(q)
    assert r.augmented.startswith(q) and 'vehicle routing' in r.augmented and 'genetic algorithm' in r.augmented


def test_exact_case_abbreviations():
    assert 'differential evolution' in normalise('a DE variant').augmented
    assert 'differential evolution' not in normalise('de la cruz').augmented      # lower-case 'de' is not DE


def test_deterministic_and_json():
    a = [normalise(q).to_dict() for q in SAMPLES]
    b = [normalise(q).to_dict() for q in SAMPLES]
    assert a == b
    s = json.dumps(a)
    assert json.loads(s) == a and all(x['version'] == VERSION for x in a)
    assert set(a[0]) == {'original', 'augmented', 'changes', 'version'}


def test_speed_under_10ms():
    normalise('warm up')                                   # resources load once
    t = time.perf_counter()
    for _ in range(20):
        for q in SAMPLES:
            normalise(q)
    per = (time.perf_counter() - t) / (20 * len(SAMPLES))
    assert per < 0.010, per
