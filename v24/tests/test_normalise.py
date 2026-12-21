"""Unit tests for the v2.4 query-normalisation module, Step 1b redesign (experimental; not used by the app or v2.3).
Test sentences are written for the tests; none is a development or test query."""
import json
import time

import pytest

from normalise import VERSION, base_forms, normalise

SAMPLES = ['benchmarks for TSP with a GA', 'bumpy functions with many local optima, D=30, CEC 2017 F15',
           'multi-objectve probelms with two goals that fight', 'rastrign and schwefel functions',
           'delivery routes for trucks with time windows', 'the answer changes each run',
           'MOEA/D vs NSGA-II on DTLZ and WFG', 'which suite should I use for my new algorithm',
           'minimise the colour budget', 'GP symbolic regression that recovers physics']

# Step 1: the 12 wrong replacements on clean development queries (9 distinct words), plus Q16's recovers/recovery.
STEP1_WRONG = ['moves', 'moves', 'platformer', 'adventure', 'evals', 'evals', 'mental', 'supervisor', 'couple',
               'couple', 'deadline', 'recovers']
STEP1_INFLECTIONS = ['winners', 'streets', 'judged', 'strings', 'versions', 'turbines', 'millions', 'workers',
                     'skills', 'breaks', 'students', 'curricula']


def applied_typos(r):
    return [c for c in r.changes if c['rule'] == 'typo']


@pytest.mark.parametrize('q', SAMPLES)
def test_idempotent(q):
    a = normalise(q).augmented
    assert normalise(a).augmented == a


@pytest.mark.parametrize('w', sorted(set(STEP1_WRONG)))
def test_step1_wrong_words_never_changed(w):
    r = normalise(f'my method handles the {w} quickly')
    assert f' {w} ' in r.augmented and not applied_typos(r)


@pytest.mark.parametrize('w', STEP1_INFLECTIONS)
def test_plurals_and_tenses_never_fixed(w):
    r = normalise(f'about the {w} here')
    assert f' {w} ' in r.augmented and not applied_typos(r)


def test_q16_case_recovers_and_ambiguous_gp():
    r = normalise('doing GP symbolic regression and want data where the method recovers the formula')
    assert 'recovers' in r.augmented and not applied_typos(r)
    assert 'genetic programming' not in r.augmented and 'Gaussian process' not in r.augmented
    assert any(s['token'] == 'GP' and s['rule'] == 'ambiguous_abbreviation' for s in r.suggestions)


def test_suggestions_are_never_applied():
    for q in ['an algorthm for routing', 'doing GP and ES on HV problems with an EDA', 'a nw algorthm for this']:
        r = normalise(q)
        assert r.augmented.startswith(q)                           # nothing in the user's text replaced
        for s in r.suggestions:
            for sug in (s['suggestion'] if isinstance(s['suggestion'], list) else [s['suggestion']]):
                if sug:
                    assert sug.lower() not in r.augmented.lower() or sug.lower() in q.lower()


def test_domain_term_typos_applied():
    assert normalise('rastrign function').augmented == 'rastrigin function'
    assert normalise('multimodl landscapes').augmented.startswith('multimodal landscapes')
    r = normalise('rastrign function')
    assert r.changes == [{'token': 'rastrign', 'replacement': 'rastrigin', 'rule': 'typo', 'confidence': 1.0}]


def test_non_domain_typo_is_only_a_suggestion():
    r = normalise('a new algorthm')
    assert r.augmented == 'a new algorthm' and r.suggestions and r.suggestions[0]['suggestion'] == 'algorithm'


def test_variants_append_only_both_kept():
    r = normalise('minimise the colour cost')               # 'minimise' is not in the knowledge base, 'minimize' is
    assert r.augmented == 'minimise the colour cost minimize' and not applied_typos(r)
    assert [c['rule'] for c in r.changes] == ['variant']


def test_protected_terms_untouched():
    q = 'rastrigin schwefel ackley griewank rosenbrock nsga moead BBOB CEC2017 F15 D=30 10D 2017 evals fevals nfes budget'
    r = normalise(q)
    assert r.augmented.startswith(q) and not applied_typos(r)


def test_us_spelling_gets_no_variant():
    r = normalise('continuous optimization benchmarks')
    assert r.augmented == 'continuous optimization benchmarks' and r.changes == []


def test_clean_text_unchanged():
    for q in ['which benchmark functions are standard for continuous optimization',
              'multimodal functions with many variables', 'scheduling problems with constraints']:
        r = normalise(q)
        assert r.augmented == q and r.changes == []


def test_exact_case_abbreviations():
    assert 'differential evolution' in normalise('a DE variant').augmented
    assert 'differential evolution' not in normalise('de la cruz').augmented


def test_base_forms():
    assert {'judge', 'winner', 'stop', 'curriculum', 'study'} <= base_forms('judged') | base_forms('winners') | \
        base_forms('stopped') | base_forms('curricula') | base_forms('studies')


def test_deterministic_and_json():
    a = [normalise(q).to_dict() for q in SAMPLES]
    assert a == [normalise(q).to_dict() for q in SAMPLES]
    assert json.loads(json.dumps(a)) == a and all(x['version'] == VERSION for x in a)
    assert set(a[0]) == {'original', 'augmented', 'changes', 'suggestions', 'version'}


def test_speed_under_10ms():
    normalise('warm up')
    t = time.perf_counter()
    for _ in range(20):
        for q in SAMPLES:
            normalise(q)
    assert (time.perf_counter() - t) / (20 * len(SAMPLES)) < 0.010
