"""Tests for tally_review.py with clearly FAKE, labelled sample sheets (never real judgements)."""
import math

from understand.tally_review import cohen_kappa, fleiss_kappa, parse_sheet, tally, wilson

HEAD = ('| # | query | show-back output | Does the output state anything not in the query? (yes/no) | Which field | Notes |\n'
        '|---|---|---|---|---|---|\n')


def fake_sheet(tmp_path, judge, answers):
    rows = ''.join(f'| {i} | FAKE query {i} | FAKE show-back {i} | {a} |  | FAKE |\n' for i, a in enumerate(answers, 1))
    p = tmp_path / f'review_judging_{judge}.md'
    p.write_text(f'# FAKE SAMPLE SHEET (test data only)\n\n**Judge ID:** {judge}\n\n' + HEAD + rows)
    return p


def test_parse_counts_and_invalid(tmp_path):
    p = fake_sheet(tmp_path, 'FAKE-A', ['yes', 'no', 'No', '', 'maybe'])
    judge, ans, invalid = parse_sheet(p)
    assert judge == 'FAKE-A' and ans == {1: True, 2: False, 3: False} and invalid == [5]


def test_wilson_known_values():
    lo, hi = wilson(0, 30)
    assert lo == 0.0 and abs(hi - 0.1135) < 1e-3
    lo, hi = wilson(15, 30)
    assert abs(lo - 0.3315) < 1e-3 and abs(hi - 0.6685) < 1e-3
    assert all(math.isnan(x) for x in wilson(0, 0))


def test_kappas():
    assert cohen_kappa([True, False, True, False], [True, False, True, False]) == 1.0
    assert abs(cohen_kappa([True, True, False, False], [True, False, True, False])) < 1e-12
    assert fleiss_kappa([[3, 0], [0, 3], [3, 0], [0, 3]]) == 1.0


def test_tally_two_and_three_judges(tmp_path):
    a = fake_sheet(tmp_path, 'FAKE-A', ['yes', 'no', 'no', 'yes', 'no', 'no'])
    b = fake_sheet(tmp_path, 'FAKE-B', ['yes', 'no', 'yes', 'yes', 'no', ''])
    c = fake_sheet(tmp_path, 'FAKE-C', ['yes', 'no', 'no', 'yes', 'no', 'no'])
    res = tally([a, b, c])
    ja = res['judges'][0]
    assert ja['answered'] == 6 and ja['yes'] == 2 and abs(ja['yes_rate'] - 1 / 3) < 1e-12
    ab = res['pairs'][0]
    assert ab['rows_both'] == 5 and ab['disagreements'] == [3] and abs(ab['percent_agreement'] - 0.8) < 1e-12
    assert res['pairs'][1]['percent_agreement'] == 1.0          # FAKE-A vs FAKE-C identical
    assert res['fleiss']['rows'] == 5
