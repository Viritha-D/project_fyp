"""Unit tests for the v2.4 query-normalisation module, Step 1c: glossary-driven only, append-only, default OFF.
Test sentences are written for the tests; none is a development or test query."""
import json
import time
from pathlib import Path

import pytest

from normalise import VERSION, normalise
from normalise.core import _resources

SAMPLES = ['benchmarks for TSP with a GA', 'bumpy functions with many local optima, D=30, CEC 2017 F15',
           'multi-objectve probelms with two goals that fight', 'rastrign and schwefel functions',
           'delivery routes for trucks with time windows', 'the answer changes each run',
           'MOEA/D vs NSGA-II on DTLZ and WFG', 'which suite should I use for my new algorithm',
           'minimise the colour budget', 'GP symbolic regression that recovers physics']

# Words that earlier versions wrongly rewrote: Step 1's 12 wrong replacements on development queries (9 distinct
# words) and Step 1b's wrong rewrites on paper-derived queries.
MUST_STAY = ['developed', 'moves', 'platformer', 'adventure', 'evals', 'mental', 'supervisor', 'couple', 'deadline',
             'recovers', 'ParamRLS', 'decreasing', 'explore']


@pytest.mark.parametrize('w', MUST_STAY)
def test_regression_words_stay_unchanged(w):
    q = f'I {w} things in this setting'
    r = normalise(q)
    assert r.augmented == q and r.changes == [] and r.suggestions == []


@pytest.mark.parametrize('q', SAMPLES)
def test_append_only_and_idempotent(q):
    r = normalise(q)
    assert r.augmented.startswith(q)                       # the user's text is never rewritten
    assert normalise(r.augmented).augmented == r.augmented


def test_no_typo_path_left():
    r = normalise('rastrign and multimodl functions with seperable variables, an algorthm')
    assert r.augmented == r.original and r.changes == [] and r.suggestions == []


@pytest.mark.parametrize('q', SAMPLES)
def test_every_change_comes_from_the_glossary(q):
    allowed = _resources(False)['allowed']
    for c in normalise(q).changes:
        assert (c['rule'], c['token'], c['replacement']) in allowed
        assert c['rule'] in ('abbreviation', 'phrase', 'variant')


def test_expansions():
    r = normalise('benchmarks for TSP with a GA')
    assert r.augmented == 'benchmarks for TSP with a GA travelling salesman problem traveling salesman genetic algorithm'
    assert 'vehicle routing' in normalise('delivery routes for trucks').augmented
    assert normalise('bumpy landscapes').augmented.endswith('multimodal rugged')


def test_ambiguous_abbreviations_are_suggestions_only():
    r = normalise('doing GP and ES on HV problems with an EDA')
    assert r.augmented == 'doing GP and ES on HV problems with an EDA' and r.changes == []
    assert [s['token'] for s in r.suggestions] == ['GP', 'ES', 'HV', 'EDA']
    assert all(s['rule'] == 'ambiguous_abbreviation' for s in r.suggestions)


def test_variants_uk_to_us_append_only():
    r = normalise('minimise the cost')
    assert r.augmented == 'minimise the cost minimize' and [c['rule'] for c in r.changes] == ['variant']
    assert normalise('minimize the cost').augmented == 'minimize the cost'      # US spelling: nothing appended


def test_exact_case_abbreviations():
    assert 'differential evolution' in normalise('a DE variant').augmented
    assert 'differential evolution' not in normalise('de la cruz').augmented


def test_protected_tokens_untouched():
    q = 'rastrigin CEC2017 F15 D=30 10D 2017 evals fevals nfes budget'
    r = normalise(q)
    assert r.augmented.startswith(q)


def _row(n):
    return json.loads((Path(__file__).resolve().parents[1] / 'normalise/glossary.json').read_text(encoding='utf-8'))['entries'][n - 1]


def test_verified_only_draft_row_does_not_fire():
    assert (_row(107)['from'], _row(107)['status']) == ('no gradient', 'draft')
    r = normalise('a problem with no gradient', verified_only=True)
    assert r.changes == [] and r.augmented == r.original


def test_verified_only_verified_row_fires():
    assert (_row(1)['from'], _row(1)['status']) == ('TSP', 'verified')
    r = normalise('benchmarks for TSP', verified_only=True)
    assert [c['token'] for c in r.changes] == ['TSP']
    assert r.augmented == 'benchmarks for TSP ' + _row(1)['to']


def test_rejected_row_never_fires():
    assert (_row(40)['from'], _row(40)['status'], _row(40)['match']) == ('BBO', 'rejected', 'exact')
    for verified_only in (True, False):
        r = normalise('benchmarks for BBO', verified_only=verified_only)
        assert r.changes == [] and r.augmented == r.original


def test_default_skips_draft_and_rejected_rows():
    assert (_row(60)['from'], _row(60)['status']) == ('two goals', 'rejected')
    for q in ('a problem with no gradient', 'benchmarks for BBO', 'a problem with two goals'):
        r = normalise(q)                                            # default: verified rows only
        assert r.changes == [] and r.augmented == r.original, q
    assert [c['token'] for c in normalise('benchmarks for TSP').changes] == ['TSP']


def test_include_draft_uses_draft_rows_never_rejected():
    r = normalise('a problem with no gradient', include_draft=True)
    assert [c['token'] for c in r.changes] == ['no gradient']
    assert r.augmented == 'a problem with no gradient ' + _row(107)['to']
    for q in ('benchmarks for BBO', 'a problem with two goals'):
        r = normalise(q, include_draft=True)
        assert r.changes == [] and r.augmented == r.original, q


def test_legacy_verified_only_keyword_keeps_its_meaning():
    for q in ('a problem with no gradient and TSP', 'benchmarks for BBO'):
        assert normalise(q, verified_only=False).to_dict() == normalise(q, include_draft=True).to_dict()
        assert normalise(q, verified_only=True).to_dict() == normalise(q).to_dict()
    with pytest.raises(ValueError):
        normalise('benchmarks for TSP', include_draft=True, verified_only=True)


def test_verified_only_uses_only_verified_rows():
    # Statuses come from the glossary files (set by the reviews), so this holds whatever the current statuses are.
    rows = lambda res: res['abbrev'] + res['phrases']                # ambiguous rows are suggestions only, never here
    full, verified = rows(_resources(False)), rows(_resources(True))
    assert verified and all(e['status'] == 'verified' for e in verified)
    assert not any(e['status'] == 'rejected' for e in full)        # rejected rows are never used in either mode
    unverified = [e for e in full if e['status'] != 'verified']
    for e in unverified:                                            # a draft row's own text triggers nothing from it
        r = normalise(f"benchmarks for {e['from']}", verified_only=True)
        assert all(c['token'] != e['from'] for c in r.changes), e['from']
    for e in verified[:10]:                                         # and a verified row's text is still expanded
        r = normalise(f"benchmarks for {e['from']}", verified_only=True)
        assert any(c['token'] == e['from'] for c in r.changes), e['from']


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
