"""Tests for v24/human_questions/prepare_form_set.py with FAKE form responses only (never real contributions)."""
import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest

HQ = Path(__file__).resolve().parents[1] / 'human_questions'
sys.path.insert(0, str(HQ))
import prepare_form_set as pfs  # noqa: E402

HEADER = ['Timestamp', 'Contributor code', 'Your question', 'Kind of question',
          'Benchmarks or test problems I would use', 'How sure I am', 'Where my answer comes from']
FAKE = [
    ('2030/01/01 9:00:00 am GMT+5:30', 'TEST', 'FAKE short test row', 'Theory', 'FAKE', 'Sure', 'A guess'),
    ('2030/01/01 9:05:00 am GMT+5:30', 'C01', 'FAKE question one about tuning a solver for widget scheduling tasks',
     'Applied', '', 'Sure', 'A guess'),
    ('2030/01/01 9:06:00 am GMT+5:30', 'c02', 'FAKE question two on keeping a population diverse during long searches',
     'Theory', 'FAKE list', 'Fairly sure', 'My own experience'),
    ('2030/01/01 9:07:00 am GMT+5:30', 'C03https://example.invalid/form;C04https://example.invalid/form',
     'FAKE question three about choosing a budget when each evaluation is very slow', 'Unusual', '', 'Unsure', 'A paper I know'),
    ('2030/01/01 9:08:00 am GMT+5:30', 'c02', 'FAKE question two on keeping a population diverse during long searches!',
     'Applied', '', 'Fairly sure', 'My own experience'),                                  # exact duplicate of row 3
    ('2030/01/01 9:09:00 am GMT+5:30', 'C01', 'FAKE question one about tuning a solver for widget scheduling task',
     'Applied', '', 'Sure', 'A guess'),                                                   # near duplicate of row 2
]


def write_csv(path, rows):
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, quoting=csv.QUOTE_ALL)
        w.writerow(HEADER)
        w.writerows(rows)
    return path


@pytest.fixture()
def res(tmp_path):
    return pfs.prepare(pfs.read_responses(write_csv(tmp_path / 'fake.csv', FAKE)))


def test_test_row_dropped_and_codes_normalised(res):
    assert res['removals'][0] == {'row': 1, 'code': 'TEST', 'reason': 'TEST row (form test submission)'}
    assert [(c['row'], c['now'], c['why']) for c in res['codelog']] == [
        (3, 'C02', 'lower-case c'), (4, 'C03', 'pasted form links after the code'), (5, 'C02', 'lower-case c')]


def test_duplicates_only_earlier_kept(res):
    rem = {r['row']: r for r in res['removals'][1:]}
    assert rem[5]['reason'] == 'exact duplicate' and rem[5]['kept_row'] == 3 and rem[5]['same_kind'] is False
    assert rem[6]['reason'] == 'near duplicate' and rem[6]['kept_row'] == 2 and rem[6]['jaccard'] >= 0.8
    assert [m['raw_row'] for m in res['mapping']] == [2, 3, 4]


def test_opaque_ids_in_submission_order(res):
    assert [c['question_id'] for c in res['cleaned']] == ['Q001', 'Q002', 'Q003']
    assert [m['contributor_code'] for m in res['mapping']] == ['C01', 'C02', 'C03']
    r = res['report']
    assert (r['responses_in'], r['test_rows_dropped'], r['duplicates_removed'], r['questions_out']) == (6, 1, 2, 3)


def test_questions_v1_holds_only_id_question_kind(res):
    q = pfs.questions_v1(res['cleaned'], res['mapping'])
    assert all(set(x) == {'question_id', 'question', 'kind'} for x in q)
    assert [x['kind'] for x in q] == ['Applied', 'Theory', 'Unusual']


def test_bad_code_and_order_refused(tmp_path):
    with pytest.raises(ValueError):
        pfs.prepare(pfs.read_responses(write_csv(tmp_path / 'a.csv', [FAKE[1][:1] + ('X9',) + FAKE[1][2:]])))
    with pytest.raises(ValueError):
        pfs.prepare(pfs.read_responses(write_csv(tmp_path / 'b.csv', [FAKE[2], FAKE[1]])))


def test_cli_writes_outputs_and_refuses_overwrite(tmp_path):
    src, out, qv1 = write_csv(tmp_path / 'fake.csv', FAKE), tmp_path / 'out', tmp_path / 'qv1.json'
    run = lambda: subprocess.run([sys.executable, str(HQ / 'prepare_form_set.py'), str(src), str(out),
                                  '--questions-v1', str(qv1)], capture_output=True, text=True)
    assert run().returncode == 0
    assert sorted(p.name for p in out.iterdir()) == sorted(
        ['raw_responses.json', 'raw_responses.csv', 'cleaned_questions.json', 'private_mapping.json',
         'removals.json', 'code_normalisation_log.json', 'report.json'])
    assert (out / 'raw_responses.csv').read_bytes() == src.read_bytes()
    assert len(json.loads(qv1.read_text(encoding='utf-8'))) == 3
    again = run()
    assert again.returncode != 0 and 'refusing' in again.stderr
