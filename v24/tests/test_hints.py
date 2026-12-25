"""Tests for v24/hints (Step 4). Parsers and statistics use synthetic values; the build tests read the real source."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'hints'))
import build_hints as b  # noqa: E402
import hints as H  # noqa: E402


@pytest.mark.parametrize('raw,field,expect', [
    ('30D', 'dimensionality', ([30], None)),
    ('30 D', 'dimensionality', ([30], None)),
    ('100,000D', 'dimensionality', ([100000], None)),
    ('2D, 5D, 10D', 'dimensionality', ([2, 5, 10], None)),
    ('30 and 50', 'dimensionality', ([30, 50], None)),
    ('30 and 50', 'population_size', ([30, 50], None)),
    ('3 variables', 'dimensionality', ([3], None)),
    ('12 decision variables', 'dimensionality', ([12], None)),
    ('1e5', 'max_evaluations_or_generations', ([100000], None)),
    ('3E6', 'max_evaluations_or_generations', ([3000000], None)),
    ('1.5e5', 'max_evaluations_or_generations', ([150000], None)),
    ('10000', 'max_evaluations_or_generations', ([10000], None)),
    ('10D to 100D', 'dimensionality', (None, 'range')),
    ('4-100D', 'dimensionality', (None, 'range')),
    ('10–100', 'population_size', (None, 'range')),
    ('', 'dimensionality', (None, 'not reported')),
    ('Not Reported', 'population_size', (None, 'not reported')),
    ('Variable (2-10 objectives)', 'dimensionality', (None, 'variable')),
    ('100 cities', 'dimensionality', (None, 'unparseable')),
    ('3D (objective space)', 'dimensionality', (None, 'unparseable')),
    ('High-dimensional', 'dimensionality', (None, 'unparseable')),
    ('2.5', 'population_size', (None, 'unparseable')),
    ('0', 'population_size', (None, 'unparseable')),
    ('30D', 'population_size', (None, 'unparseable')),        # units only for dimensionality
    ('1e-5', 'max_evaluations_or_generations', (None, 'unparseable')),
    ('about 100', 'population_size', (None, 'unparseable')),
])
def test_strict_parsers(raw, field, expect):
    assert b.parse_value(raw, field) == expect


def test_weighted_stats_return_reported_values_and_split_weight():
    # FAKE papers: P1 reports 10 and 30 (weight 1/2 each), P2..P5 report 30, 50, 50, 100
    st = b.weighted_stats({'P1': {10, 30}, 'P2': {30}, 'P3': {50}, 'P4': {50}, 'P5': {100}})
    assert st == {'n_papers': 5, 'median': 50, 'q1': 30, 'q3': 50, 'min': 10, 'max': 100}


def fake_rows(spec, family='F_FAKE', col='Population_Size'):
    """spec: list of (paper_key, raw value); one FAKE row each."""
    return [{'Paper_ID': f'FAKE_{i}', '_paper_key': pk, '_family': family, col: v} for i, (pk, v) in enumerate(spec)]


def test_papers_not_rows_one_paper_cannot_dominate():
    rows = fake_rows([('P1', '100')] * 50 + [('P2', '20'), ('P3', '20'), ('P4', '20'), ('P5', '20')])
    st = b.field_stat(rows, 'population_size', mode=100)
    assert st['shown'] and st['n_papers'] == 5 and st['median'] == 20 and st['papers_reporting_mode'] == 1
    assert len(st['rows']) == 54


def test_under_five_papers_is_hidden_with_no_numbers():
    rows = fake_rows([('P1', '100')] * 30 + [('P2', '50'), ('P3', '50'), ('P4', '50')])
    assert b.field_stat(rows, 'population_size', mode=100) == {'shown': False, 'note': 'too few papers'}


def test_unparseable_rows_do_not_count_as_support():
    rows = fake_rows([('P1', '10'), ('P2', '10'), ('P3', '10'), ('P4', '10'), ('P5', 'Not Reported'), ('P6', '10 cities')],
                     col='Dimensionality')
    assert b.field_stat(rows, 'dimensionality', mode=10)['shown'] is False


def test_algorithm_key_grouping():
    abbr = b.abbreviations()
    assert b.algorithm_key('Differential Evolution (DE)', abbr) == b.algorithm_key('DE', abbr) == \
        b.algorithm_key(' differential   evolution ', abbr) == 'differential evolution'
    assert b.algorithm_key('Hybrid Genetic Algorithm (HGA)', abbr) == 'hybrid genetic algorithm (hga)'
    assert b.algorithm_key('GP', abbr) == 'gp'                    # ambiguous abbreviation: not expanded
    assert b.algorithm_key('Not Reported', abbr) is None


@pytest.fixture(scope='module')
def built(tmp_path_factory):
    return b.build()


def test_build_is_deterministic(built):
    h2, m2 = b.build()
    assert b.sha256_bytes(b.dumps(built[0]).encode()) == b.sha256_bytes(b.dumps(h2).encode())
    assert json.dumps(built[1], sort_keys=True) == json.dumps(m2, sort_keys=True)


def test_traceability_check_passes_and_catches_tampering(built):
    h = json.loads(b.dumps(built[0]))
    n, problems = b.check_traceability(h)
    assert n > 0 and problems == []
    fid, f = next((fid, f) for fid, fam in h['families'].items() for f, st in fam['fields'].items() if st['shown'])
    h['families'][fid]['fields'][f]['median'] += 1
    assert any('median' in p for p in b.check_traceability(h)[1])


def test_no_displayed_statistic_under_five(built):
    h = built[0]
    for fam in h['families'].values():
        for st in fam['fields'].values():
            assert (not st['shown'] and set(st) == {'shown', 'note'}) or st['n_papers'] >= 5
    for a in h['algorithms'].values():
        assert a['n_papers'] >= 5 and all(t['n_papers'] >= 5 for t in a['top']) and len(a['top']) <= 5


def test_committed_hints_match_a_fresh_build(built):
    committed = (Path(b.HERE) / 'hints.json').read_text(encoding='utf-8')
    assert committed == b.dumps(built[0])
    manifest = json.loads((Path(b.HERE) / 'hints_manifest.json').read_text(encoding='utf-8'))
    assert manifest['hints_sha256'] == b.sha256_bytes(committed.encode('utf-8'))


def test_lookup_texts_use_reported_wording():
    h = json.loads((Path(b.HERE) / 'hints.json').read_text(encoding='utf-8'))
    fid = next(fid for fid, fam in h['families'].items() if any(st['shown'] for st in fam['fields'].values()))
    r = H.get_family_hints(fid)
    assert r['found'] and 'reported in' in r['text'] and 'recommend' not in r['text'].replace('not recommendations', '')
    assert H.get_family_hints(h['families'][fid]['name'].upper())['family_id'] == fid
    v = H.get_algorithm_view('DE')
    assert v['found'] and v['key'] == 'differential evolution' and 'reported in' in v['text']
    assert not H.get_family_hints('FAKE no such family')['found']
    assert not H.get_algorithm_view('FAKE no such algorithm')['found']
