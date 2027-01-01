"""Tests for v24/hints Step 5B: benchmark family -> algorithms (algorithms_by_family.json) and its lookup."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HINTS_DIR = Path(__file__).resolve().parents[1] / 'hints'
ROOT = HINTS_DIR.parents[1]
sys.path.insert(0, str(HINTS_DIR))
import build_family_algorithms as B  # noqa: E402
import family_algorithms as FA  # noqa: E402

DATA = json.loads((HINTS_DIR / 'algorithms_by_family.json').read_text(encoding='utf-8'))
MAN = json.loads((HINTS_DIR / 'algorithms_by_family_manifest.json').read_text(encoding='utf-8'))
HINTS_SHA = 'cad43fcada7cbe8bc006b48858a5f5d66c7d8c2d0a38ff29baac37c2a153d0ee'


def _row(pid, paper, fam, algo):
    return {'Paper_ID': pid, '_paper_key': paper, '_family': fam, '_algo': algo, 'Algorithm_Name': algo.upper()}


def test_family_entry_rules_on_synthetic_rows():
    rs = [_row(f'r{a}{p}', f'p{p}', 'F1', a) for a, n in (('a', 7), ('b', 5), ('c', 4), ('d', 6), ('e', 5),
                                                             ('f', 5), ('g', 9)) for p in range(n)]
    e = B.family_entry(rs, 'fam')
    assert [(x['key'], x['n_papers']) for x in e['algorithms']] == [('g', 9), ('a', 7), ('d', 6), ('b', 5), ('e', 5)]
    assert e['algorithms_at_5_or_more_not_in_top'] == 1 and e['algorithms_under_5_papers'] == 1
    assert e['n_papers'] == 9


def test_same_paper_counts_once():
    rs = [_row(f'r{i}', 'p1', 'F1', 'a') for i in range(10)]
    e = B.family_entry(rs, 'fam')
    assert e['algorithms'] == [] and e['algorithms_under_5_papers'] == 1 and e['n_papers'] == 1


def test_committed_file_rules():
    assert DATA['winners_extractable'] is False and 'Winning_Strategy equals Algorithm_Name' in DATA['winners_reason']
    assert DATA['min_papers'] == 5 and DATA['top_k'] == 5 and DATA['wording'] == 'reported in N papers'
    for fam in DATA['families'].values():
        assert fam['n_papers'] >= 5 and len(fam['algorithms']) <= 5
        assert all(a['n_papers'] >= 5 and a['rows'] for a in fam['algorithms'])
        ns = [a['n_papers'] for a in fam['algorithms']]
        assert ns == sorted(ns, reverse=True)
    assert MAN['smallest_displayed_n'] >= 5


def test_check_mode_zero_problems_and_hints_unchanged():
    n, probs = B.check(DATA, MAN, committed_hints_sha=HINTS_SHA)
    assert n > 0 and probs == []
    assert hashlib.sha256((HINTS_DIR / 'hints.json').read_bytes()).hexdigest() == HINTS_SHA


def test_rebuild_is_byte_identical():
    r = subprocess.run([sys.executable, str(HINTS_DIR / 'build_family_algorithms.py'), '--check'],
                       capture_output=True, text=True)
    assert r.returncode == 0 and ', 0 problems' in r.stdout, r.stdout + r.stderr


def test_lookup_by_id_and_name():
    fid = next(f for f, v in DATA['families'].items() if v['algorithms'])
    a = FA.get_family_algorithms(fid)
    b = FA.get_family_algorithms(DATA['families'][fid]['name'].upper())
    assert a['found'] and a == b
    assert 'reported in' in a['text'] and 'not which performed best' in a['text']
    assert all('rows' not in x for x in a['algorithms'])
    low = a['text'].lower()
    assert 'recommend' not in low and 'best algorithm' not in low


def test_lookup_family_without_algorithm_and_unknown():
    empty = [f for f, v in DATA['families'].items() if not v['algorithms']]
    if empty:
        out = FA.get_family_algorithms(empty[0])
        assert out['found'] and 'No algorithm is reported on it in at least 5 papers.' in out['text']
    miss = FA.get_family_algorithms('no such family xyz')
    assert miss['found'] is False and 'at least 5 papers' in miss['text']


def test_spot_check_pack_pending_and_complete():
    text = (HINTS_DIR / 'spot_check_pack_algorithms.md').read_text(encoding='utf-8')
    n_entries = sum(len(v['algorithms']) for v in DATA['families'].values())
    assert 'PENDING HUMAN CHECK' in text
    assert text.count('**Check:** ____________') == min(30, n_entries)


def test_app_does_not_import_new_modules():
    src = (ROOT / 'app.py').read_text(encoding='utf-8')
    assert 'family_algorithms' not in src and 'build_family_algorithms' not in src
