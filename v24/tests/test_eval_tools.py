"""Tests for v24/eval/tools on generated FAKE data only (written to pytest's temporary directory, outside the repo).
No real question, label or formula is used; every fake text starts with FAKE."""
import csv
import json
import os
import random
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'v24/eval/tools'))
import common as C  # noqa: E402
import clean_round1  # noqa: E402
import compute_gold as G  # noqa: E402
import make_labelling_sheets as MLS  # noqa: E402
import run_configs as RC  # noqa: E402
import score_eval as SE  # noqa: E402
import split_q  # noqa: E402

GROUP_PLAN = ['A'] * 12 + ['B'] * 13 + ['C'] * 12 + ['D'] * 13
FAKE_FAMILIES = [f'F9{n:04d}' for n in range(30)]


# ------------------------------------------------------------------------------------------- fake data
def write_csv(path, cols, rows):
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    return path


def fake_question_rows(author):
    return [{'question_id': f'{author}-{i:03d}', 'group': g, 'kind': C.KINDS[i % 3],
             'question': f'FAKE question {author} {i} about benchmark number {i * 7} for testing only',
             'ai_used': 'no' if i % 4 else 'yes'} for i, g in enumerate(GROUP_PLAN, 1)]


def fake_formula_rows(author):
    return [{'formula_id': f'{author}-F{i:02d}', 'formula': f'x1**2 + {i}*x2**2 + {C.AUTHORS.index(author)}',
             'dimension': '2', 'lower_bound': '-5',
             'upper_bound': '5', 'your_name_for_it': f'FAKE {i}', 'source': 'FAKE', 'ai_used': 'no',
             'intended': 'supported' if i <= 12 else 'unsupported'} for i in range(1, 16)]


@pytest.fixture
def fake(tmp_path):
    d = tmp_path / 'FAKE_round1'
    d.mkdir()
    q = [write_csv(d / f'FAKE_{a}_questions.csv', list(C.Q_COLUMNS), fake_question_rows(a)) for a in C.AUTHORS]
    f = [write_csv(d / f'FAKE_{a}_formulas.csv', list(C.F_COLUMNS), fake_formula_rows(a)) for a in C.AUTHORS]
    fam = write_csv(tmp_path / 'FAKE_families.csv', ['family_id', 'family_name'],
                    [{'family_id': x, 'family_name': f'FAKE family {x}'} for x in FAKE_FAMILIES])
    return {'dir': tmp_path, 'q': q, 'f': f, 'families': fam}


def repo_state():
    out = subprocess.run(['git', 'status', '--porcelain', '--untracked-files=all'], cwd=ROOT, capture_output=True,
                         text=True, check=True).stdout
    return out


def files_under(d):
    return sorted(str(p.relative_to(d)) for p in Path(d).rglob('*') if p.is_file())


@pytest.fixture(autouse=True)
def repo_untouched():
    before = repo_state()
    yield
    assert repo_state() == before, 'a test changed the repository working tree'


# ------------------------------------------------------------------------------------------- clean_round1
def issues_of(report, kind, name):
    return [i for i in report[kind]['issues'] if i['issue'] == name]


def test_clean_accepts_well_formed_fake_data(fake):
    rep, man = clean_round1.run(fake['q'], fake['f'], fake['dir'] / 'out')
    assert rep['questions']['rows'] == 200 and rep['formulas']['rows'] == 60
    assert rep['questions']['issues'] == [] and rep['formulas']['issues'] == []
    qa = C.read_json(fake['dir'] / 'out/q_all.json')
    assert set(qa[0]) == {'question_id', 'author', 'group', 'kind', 'question', 'ai_used'}
    assert all(man['inputs'][str(p)] == C.sha256_file(p) for p in fake['q'] + fake['f'])
    assert man['outputs']['q_all.json'] == C.sha256_file(fake['dir'] / 'out/q_all.json')


def test_clean_reports_every_validation_and_drops_nothing(fake, tmp_path):
    rows = fake_question_rows('SN')
    rows[0].update(question_id='SN-051')                    # number out of range
    rows[1].update(question_id='XX-002')                    # bad prefix
    rows[2].update(group='E')
    rows[3].update(kind='Practical')
    rows[4].update(ai_used='maybe')
    rows[5].update(question='   ')
    rows[6].update(question='FAKE too short')
    rows[7].update(question='FAKE ' + 'word ' * 45)
    rows[8].update(question=rows[9]['question'])            # exact duplicate within author
    rows[10].update(question=rows[11]['question'].upper() + '?!')   # near duplicate within author
    write_csv(fake['q'][0], list(C.Q_COLUMNS), rows)
    ap = fake_question_rows('AP')
    ap[0].update(question=rows[20]['question'].replace(' ', '  ') + '.')  # near duplicate across authors
    write_csv(fake['q'][1], list(C.Q_COLUMNS), ap)
    rep, _ = clean_round1.run(fake['q'], [], tmp_path / 'o')
    assert rep['questions']['rows'] == 200                  # nothing dropped
    qa = C.read_json(tmp_path / 'o/q_all.json')
    assert any(r['question_id'] == 'SN-051' for r in qa) and any(r['group'] == 'E' for r in qa)
    assert {i['question_id'] for i in issues_of(rep, 'questions', 'bad_id')} == {'SN-051', 'XX-002'}
    for name in ('bad_group', 'bad_kind', 'bad_ai_used', 'blank_question'):
        assert len(issues_of(rep, 'questions', name)) == 1, name
    assert {i['words'] for i in issues_of(rep, 'questions', 'word_count_outside_5_to_40')} == {3, 46}
    ex = issues_of(rep, 'questions', 'exact_duplicate')
    assert [(i['ids'], i['scope']) for i in ex] == [(['SN-009', 'SN-010'], 'within author')]
    near = {(tuple(i['ids']), i['scope']) for i in issues_of(rep, 'questions', 'near_duplicate')}
    assert (('SN-011', 'SN-012'), 'within author') in near
    assert (('AP-001', 'SN-021'), 'across authors') in near
    dev = issues_of(rep, 'questions', 'group_count_deviation')
    assert dev and all(d['author'] == 'SN' for d in dev)    # reported, not failed


def test_clean_missing_columns_and_formula_checks(fake, tmp_path):
    rows = fake_question_rows('VD')
    write_csv(fake['q'][2], ['question_id', 'group', 'question'], [{k: r[k] for k in ('question_id', 'group', 'question')}
                                                                  for r in rows])
    fr = fake_formula_rows('AK')
    fr[0].update(intended='maybe')
    fr[1].update(dimension='1')
    fr[2].update(lower_bound='5', upper_bound='-5')
    fr[3].update(formula='')
    fr[4].update(formula_id='AK-F16')
    fr[5].update(formula=fr[6]['formula'].replace(' ', ''))   # same formula up to whitespace
    write_csv(fake['f'][3], list(C.F_COLUMNS), fr)
    rep, _ = clean_round1.run(fake['q'], fake['f'], tmp_path / 'o')
    miss = issues_of(rep, 'questions', 'missing_columns')
    assert miss and set(miss[0]['columns']) == {'kind', 'ai_used'}
    for name in ('bad_intended', 'dimension_not_integer_2_to_50', 'bad_bounds', 'blank_formula', 'bad_id'):
        assert len(issues_of(rep, 'formulas', name)) == 1, name
    assert issues_of(rep, 'formulas', 'near_duplicate')[0]['ids'] == ['AK-F06', 'AK-F07']
    assert any(i['author'] == 'AK' for i in issues_of(rep, 'formulas', 'intended_count_deviation'))
    assert rep['formulas']['rows'] == 60


# ------------------------------------------------------------------------------------------- split
def q_all(fake):
    clean_round1.run(fake['q'], fake['f'], fake['dir'] / 'out')
    return fake['dir'] / 'out/q_all.json'


def test_split_deterministic_stratified_and_label_free(fake, tmp_path):
    qp = q_all(fake)
    split_q.main(['--questions', str(qp), '--out', str(tmp_path / 's1.json')])
    split_q.main(['--questions', str(qp), '--out', str(tmp_path / 's2.json')])
    assert (tmp_path / 's1.json').read_bytes() == (tmp_path / 's2.json').read_bytes()
    s = C.read_json(tmp_path / 's1.json')
    assert not set(s['development']) & set(s['sealed'])
    assert len(s['development']) + len(s['sealed']) == 200
    for cell, c in s['counts']['by_cell'].items():
        assert c['development'] == C.round_half_up(0.4 * c['n'])      # 12 -> 5, 13 -> 5
    assert s['counts']['development'] == 80 and s['counts']['sealed'] == 120
    rows = C.read_json(qp)                                  # text and other fields play no part
    changed = [dict(r, question='FAKE changed', kind='Theory', ai_used='yes') for r in rows]
    assert split_q.split((r['question_id'], r['group']) for r in changed)[:2] == (s['development'], s['sealed'])
    assert split_q.split([(r['question_id'], r['group']) for r in rows], seed=1)[0] != s['development']


# ------------------------------------------------------------------------------------------- sheets
def test_labelling_sheets_no_group_and_deterministic_shuffle(fake, tmp_path):
    rows = C.read_json(q_all(fake))
    a = MLS.question_sheets(rows, tmp_path / 'a')
    b = MLS.question_sheets(rows, tmp_path / 'b')
    assert a == b and len(a) == 4
    for lab in C.AUTHORS:
        p = tmp_path / 'a' / f'labels_{lab}_{C.NAMES[lab]}_questions.csv'
        cols, data = C.read_csv(p)
        assert cols == list(C.Q_SHEET_COLUMNS) and 'group' not in cols
        ids = [r['question_id'] for r in data]
        assert {C.author_of(i) for i in ids} == set(C.Q_ASSIGN[lab]) and len(ids) == 100
        assert ids != sorted(ids)                           # shuffled
        assert all(r['family_ids'] == r['confidence'] == r['note'] == '' for r in data)
    fw = MLS.formula_sheets(C.read_json(fake['dir'] / 'out/f_all.json'), tmp_path / 'f')
    assert fw == MLS.formula_sheets(C.read_json(fake['dir'] / 'out/f_all.json'), tmp_path / 'f2')
    cols, data = C.read_csv(tmp_path / 'f' / 'labels_SN_Sanjesh_formulas.csv')
    assert cols == list(C.F_SHEET_COLUMNS) and {C.author_of(r['formula_id']) for r in data} == {'AP'}
    assert 'intended' not in cols
    with pytest.raises(SystemExit):
        MLS.main(['questions', '--questions', str(fake['dir'] / 'out/q_all.json'), '--out-dir', str(ROOT / 'v24/x')])


# ------------------------------------------------------------------------------------------- gold
def tiny_rows():
    return [{'question_id': f'SN-00{i}', 'author': 'SN', 'group': g, 'kind': 'Applied', 'question': f'FAKE {i}',
             'ai_used': 'no'} for i, g in enumerate('ABCDAB', 1)]


def fill_sheets(tmp_path, rows, answers):
    """answers: {question_id: (answer of AP, answer of VD)} (both label SN)."""
    d = tmp_path / 'sheets'
    d.mkdir(exist_ok=True)
    for lab in C.AUTHORS:
        mine = [r for r in rows if r['author'] in C.Q_ASSIGN[lab]]
        idx = {'AP': 0, 'VD': 1}.get(lab)
        write_csv(d / f'labels_{lab}_{C.NAMES[lab]}_questions.csv', list(C.Q_SHEET_COLUMNS),
                  [{'question_id': r['question_id'], 'question': r['question'], 'kind': r['kind'],
                    'family_ids': answers[r['question_id']][idx], 'confidence': 'high'} for r in mine])
    return d


HAND = {'SN-001': ('F90001; F90002', 'F90002 F90003'),     # overlap
        'SN-002': ('F90004', 'F90005'),                     # no overlap -> Round 3 (AP chosen)
        'SN-003': ('F90006', 'F90007'),                     # no overlap -> cannot decide -> dropped
        'SN-004': ('none', 'F90008'),                       # none -> dropped
        'SN-005': ('F90009', 'unsure'),                     # unsure -> dropped
        'SN-006': ('F90010,F90011', 'F90011')}              # overlap


def test_compute_gold_hand_cases(fake, tmp_path):
    rows = tiny_rows()
    d = fill_sheets(tmp_path, rows, HAND)
    labels, errors = G.read_question_sheets(rows, d, set(FAKE_FAMILIES))
    assert errors == []
    assert G.no_overlap_cases(rows, labels) == {'SN-002', 'SN-003'}
    split = {'development': ['SN-001'], 'sealed': [r['question_id'] for r in rows[1:]]}
    pending = G.compute(rows, split, labels, {})
    assert pending['pending_round3'] == ['SN-002', 'SN-003']
    res = G.compute(rows, split, labels, {'SN-002': 'AP', 'SN-003': 'cannot decide'})
    g = res['questions']
    assert g['SN-001'] == {'primary': ['F90001', 'F90002', 'F90003'], 'strict': ['F90002'], 'source': 'labellers overlap'}
    assert g['SN-002']['primary'] == g['SN-002']['strict'] == ['F90004']
    assert g['SN-006']['primary'] == ['F90010', 'F90011'] and g['SN-006']['strict'] == ['F90011']
    assert set(g) == {'SN-001', 'SN-002', 'SN-006'}
    assert {x['question_id']: x['reason'] for x in res['dropped']} == {
        'SN-003': 'no overlap; author cannot decide', 'SN-004': 'a labeller wrote none',
        'SN-005': 'a labeller wrote unsure'}
    assert res['drops_by_group'] == {'A': 1, 'C': 1, 'D': 1}
    assert res['sealed_dropped'] == {'dropped': 3, 'sealed': 5, 'share': 0.6}
    assert res['warning'] and '15%' in res['warning']
    ag = res['agreement']
    assert ag['share_sharing_a_family_both_gave_families'] == {'k': 2, 'n': 4, 'share': 0.5}
    assert ag['share_sharing_a_family_all_questions'] == {'k': 2, 'n': 6, 'share': 2 / 6}
    assert ag['mean_jaccard_both_gave_families'] == pytest.approx((1 / 3 + 0 + 0 + 1 / 2) / 4)


def test_compute_gold_validation_errors_block_output(fake, tmp_path):
    rows = tiny_rows()
    bad = dict(HAND, **{'SN-001': ('F99999', 'F90002'),                     # unknown id
                        'SN-002': ('F90001 F90002 F90003 F90004', 'F90001'),  # 4 families in group B
                        'SN-003': ('F90001 F90002 F90003 F90004 F90005', 'F90001'),  # 5 is fine in group C
                        'SN-004': ('none F90001', 'F90001'),                 # mixed
                        'SN-005': ('', 'F90001')})                           # blank
    d = fill_sheets(tmp_path, rows, bad)
    _, errors = G.read_question_sheets(rows, d, set(FAKE_FAMILIES))
    kinds = {(e['error'], e.get('question_id')) for e in errors}
    assert kinds == {('unknown_family_id', 'SN-001'), ('family_count_not_1_to_3', 'SN-002'),
                     ('families_mixed_with_none_or_unsure', 'SN-004'), ('not_labelled', 'SN-005')}
    qa, sp = tmp_path / 'q.json', tmp_path / 's.json'
    C.write_json(qa, rows)
    C.write_json(sp, {'development': [], 'sealed': [r['question_id'] for r in rows]})
    out = tmp_path / 'gold.json'
    assert G.main(['--questions', str(qa), '--split', str(sp), '--sheets', str(d), '--families',
                   str(fake['families']), '--out', str(out)]) == 1
    assert not out.exists()


def test_round3_sheets_and_choice(fake, tmp_path):
    rows = tiny_rows()
    d = fill_sheets(tmp_path, rows, HAND)
    written, need = MLS.round3_sheets(rows, d, fake['families'], tmp_path / 'r3')
    assert need == ['SN-002', 'SN-003'] and list(written) == ['round3_SN_Sanjesh.csv']
    cols, data = C.read_csv(tmp_path / 'r3/round3_SN_Sanjesh.csv')
    assert 'group' not in cols and [r['question_id'] for r in data] == need
    data[0]['choice'], data[1]['choice'] = 'Adarsh', 'cannot decide'
    write_csv(tmp_path / 'r3/round3_SN_Sanjesh.csv', cols, data)
    labels, _ = G.read_question_sheets(rows, d, set(FAKE_FAMILIES))
    choices, errors = G.read_round3(tmp_path / 'r3', labels)
    assert errors == [] and choices == {'SN-002': 'AP', 'SN-003': 'cannot decide'}
    data[0]['choice'] = 'SN'                                # the author is not one of the two labellers
    write_csv(tmp_path / 'r3/round3_SN_Sanjesh.csv', cols, data)
    assert G.read_round3(tmp_path / 'r3', labels)[1]


# ------------------------------------------------------------------------------------------- run_configs
def stub_ranker(text):
    r = random.Random(text)
    return r.sample(FAKE_FAMILIES, 5)


def setup_run(fake, tmp_path):
    qp = q_all(fake)
    sp = tmp_path / 'split.json'
    split_q.main(['--questions', str(qp), '--out', str(sp)])
    return qp, sp, tmp_path / 'FAKE_sealed_runs.json'


def test_run_configs_development_runs_freely(fake, tmp_path):
    qp, sp, runs = setup_run(fake, tmp_path)
    doc = RC.run('C1', 'development', tmp_path / 'p.json', questions=qp, split=sp, runs_file=runs,
                 ranker=stub_ranker, normaliser=lambda q: q + ' FAKE expansion' if 'about' in q else q)
    assert doc['n'] == 80 and not runs.exists()
    RC.run('C1', 'development', tmp_path / 'p2.json', questions=qp, split=sp, runs_file=runs, ranker=stub_ranker,
           normaliser=lambda q: q)


def test_run_configs_sealed_guards(fake, tmp_path):
    qp, sp, runs = setup_run(fake, tmp_path)
    kw = dict(questions=qp, split=sp, runs_file=runs, ranker=stub_ranker)
    with pytest.raises(SystemExit, match='frozen-config'):
        RC.run('C0', 'sealed', tmp_path / 'p.json', **kw)
    frozen = tmp_path / 'frozen_C0.json'
    C.write_json(frozen, RC.fingerprint('C0'))
    wrong = tmp_path / 'frozen_wrong.json'
    C.write_json(wrong, RC.fingerprint('C0', {'ranker': 'FAKE other settings'}))
    with pytest.raises(SystemExit, match='does not match'):
        RC.run('C0', 'sealed', tmp_path / 'p.json', frozen=wrong, **kw)
    tampered = dict(RC.fingerprint('C0'))
    tampered['files'] = dict(tampered['files'], **{'retrieval_v2/recommend_v23.py': '0' * 64})
    tampered['config_hash'] = C.sha256_text(C.dumps({k: tampered[k] for k in ('config', 'settings', 'files')}))
    C.write_json(wrong, tampered)
    with pytest.raises(SystemExit, match='recommend_v23.py'):
        RC.run('C0', 'sealed', tmp_path / 'p.json', frozen=wrong, **kw)
    assert not runs.exists() and not (tmp_path / 'p.json').exists()
    doc = RC.run('C0', 'sealed', tmp_path / 'p.json', frozen=frozen, **kw)
    assert doc['n'] == 120
    log = C.read_json(runs)
    assert [(r['config'], r['status']) for r in log] == [('C0', 'completed')]
    assert log[0]['output_sha256'] == C.sha256_file(tmp_path / 'p.json')
    with pytest.raises(SystemExit, match='already lists a completed run'):
        RC.run('C0', 'sealed', tmp_path / 'p_again.json', frozen=frozen, **kw)
    assert not (tmp_path / 'p_again.json').exists()


def test_run_configs_crash_is_logged_and_rerun_allowed(fake, tmp_path):
    qp, sp, runs = setup_run(fake, tmp_path)
    frozen = tmp_path / 'frozen_C0.json'
    C.write_json(frozen, RC.fingerprint('C0'))

    def crashing(text):
        raise OSError('FAKE infrastructure crash')
    with pytest.raises(OSError):
        RC.run('C0', 'sealed', tmp_path / 'p.json', questions=qp, split=sp, runs_file=runs, frozen=frozen,
               ranker=crashing)
    assert C.read_json(runs)[0]['status'] == 'crashed'
    RC.run('C0', 'sealed', tmp_path / 'p.json', questions=qp, split=sp, runs_file=runs, frozen=frozen,
           ranker=stub_ranker)
    assert [r['status'] for r in C.read_json(runs)] == ['crashed', 'completed']


def test_run_configs_c2_fallback_is_itt_and_key_never_written(fake, tmp_path, monkeypatch):
    qp, sp, runs = setup_run(fake, tmp_path)
    secret = 'FAKEKEY-' + 'z' * 30
    monkeypatch.setenv('EVOLVE_LLM_KEY', secret)
    calls = []

    def understander(q):
        calls.append(q)
        n = len(calls) % 3
        if n == 0:
            raise RuntimeError(f'FAKE failure mentioning {secret}')
        if n == 1:
            return {'status': 'understanding unavailable', 'reason': 'client failure (timeout)'}
        return {'status': 'understood', 'retrieval_text': q + ' FAKE term', 'showback': 'FAKE showback',
                'validation': {'unsupported_after_validation': 0}}
    out = tmp_path / 'c2.json'
    doc = RC.run('C2', 'development', out, questions=qp, split=sp, runs_file=runs, ranker=stub_ranker,
                 understander=understander)
    text = out.read_text()
    assert secret not in text
    fb = [i for i in doc['items'] if i['fallback']]
    assert len(fb) == doc['fallbacks'] and 0 < len(fb) < doc['n']
    assert all(i['top5'] == i['c0_top5'] and i['scored_as'] == 'C0 (intention to treat)' for i in fb)
    assert {i['fallback_reason'] for i in fb} == {'client failure (timeout)', 'exception (RuntimeError)'}
    ok = [i for i in doc['items'] if not i['fallback']]
    assert all(i['top5'] == stub_ranker(q['question'] + ' FAKE term') for i, q in
               zip(ok, [x for x in C.read_json(qp) if x['question_id'] in {i['question_id'] for i in ok}]))


def test_run_configs_refuses_repo_writes_and_selflearn(fake, tmp_path):
    qp, sp, runs = setup_run(fake, tmp_path)
    target = ROOT / 'selflearn/store/FAKE_should_not_exist.jsonl'

    def writer(text):
        open(target, 'a').write('FAKE')
        return stub_ranker(text)
    with pytest.raises(PermissionError, match='write inside the repository refused'):
        RC.run('C0', 'development', tmp_path / 'p.json', questions=qp, split=sp, runs_file=runs, ranker=writer)
    assert not target.exists()
    with pytest.raises(SystemExit, match='selflearn'):
        RC.run('C0', 'development', ROOT / 'selflearn/store/x.json', questions=qp, split=sp, runs_file=runs,
               ranker=stub_ranker)

    def reader(text):
        open(ROOT / 'retrieval_v2/evaluation/scored_queries_final.csv').read(10)
        return stub_ranker(text)
    with pytest.raises(PermissionError, match='excluded'):
        RC.run('C0', 'development', tmp_path / 'p.json', questions=qp, split=sp, runs_file=runs, ranker=reader)

    def net(text):
        import socket
        socket.getaddrinfo('example.com', 443)
    with pytest.raises(ConnectionRefusedError):
        RC.run('C0', 'development', tmp_path / 'p.json', questions=qp, split=sp, runs_file=runs, ranker=net)


def test_run_configs_formulas_once(fake, tmp_path):
    clean_round1.run([], fake['f'], tmp_path / 'o')
    runs, frozen = tmp_path / 'runs.json', tmp_path / 'frozen_F.json'
    C.write_json(frozen, RC.fingerprint('F'))
    msg = 'FAKE UNSUPPORTED.'

    def fn(text, lower=-5.0, upper=5.0):
        if text.endswith('3'):
            return {'ok': False, 'reason': 'fake', 'message': msg + ' Reason: fake.'}
        return {'ok': True, 'dimension': 2, 'closest': [{'family_id': 'F00266'}, {'family_id': 'F00319'},
                                                         {'family_id': 'F00054'}], 'text': 'FAKE nearest landscape features'}
    doc = RC.run('F', None, tmp_path / 'pf.json', formulas=tmp_path / 'o/f_all.json', frozen=frozen, runs_file=runs,
                 formula_fn=fn, unsupported_msg=msg)
    assert doc['n'] == 60 and sum(not i['ok'] for i in doc['items']) == 15
    assert all(i['fixed_message'] for i in doc['items'] if not i['ok'])
    with pytest.raises(SystemExit, match='already lists'):
        RC.run('F', None, tmp_path / 'pf2.json', formulas=tmp_path / 'o/f_all.json', frozen=frozen, runs_file=runs,
               formula_fn=fn, unsupported_msg=msg)


# ------------------------------------------------------------------------------------------- score_eval
def test_per_question_metrics():
    assert SE.per_question(['a', 'b', 'c', 'd', 'e'], {'a'}) == {'hit1': 1, 'hit5': 1, 'rr': 1.0}
    assert SE.per_question(['a', 'b', 'c', 'd', 'e'], {'c', 'e'}) == {'hit1': 0, 'hit5': 1, 'rr': 1 / 3}
    assert SE.per_question(['a', 'b', 'c', 'd', 'e', 'f'], {'f'}) == {'hit1': 0, 'hit5': 0, 'rr': 0.0}


def test_bootstrap_and_wilson_hand_checked():
    r = C.paired_bootstrap([0, 0, 0], [1, 1, 1])
    assert (r['diff'], r['lo'], r['hi'], r['n']) == (1.0, 1.0, 1.0, 3)
    r = C.paired_bootstrap([0, 0], [0, 1])           # resample means 0, 0.5, 1 with prob 1/4, 1/2, 1/4
    assert (r['diff'], r['lo'], r['hi']) == (0.5, 0.0, 1.0)
    assert C.paired_bootstrap([0, 1, 0, 1], [1, 1, 0, 1]) == C.paired_bootstrap([0, 1, 0, 1], [1, 1, 0, 1])
    lo, hi = C.wilson(6, 10)
    assert lo == pytest.approx(0.312674, abs=1e-6) and hi == pytest.approx(0.831820, abs=1e-6)
    lo, hi = C.wilson(0, 20)
    assert lo == pytest.approx(0.0, abs=1e-12) and hi == pytest.approx(0.161125, abs=1e-6)
    assert C.wilson(0, 0) == (None, None)


def test_rule_thresholds_exact():
    ci = lambda d, lo: {'diff': d, 'lo': lo, 'hi': 0.2, 'n': 60}  # noqa: E731
    assert SE.rule_a(ci(0.029, 0.001))[0] is False
    assert SE.rule_a(ci(0.030, 0.001))[0] is True
    assert SE.rule_a(ci(0.03 * 3 / 3 + 0.1 - 0.1, 0.001))[0] is True     # float noise around +0.030
    assert SE.rule_a(ci(0.050, 0.0))[0] is False                         # lower bound must be above 0
    assert SE.rule_b(ci(-0.031, -0.05))[0] is False
    assert SE.rule_b(ci(-0.030, -0.05))[0] is True
    assert SE.rule_b(ci(0.0, -0.100))[0] is True and SE.rule_b(ci(0.0, -0.101))[0] is False
    assert SE.rule_c(100, 3, 0, 0, 0)[0] is True and SE.rule_c(100, 4, 0, 0, 0)[0] is False
    assert SE.rule_c(100, 0, 1, 0, 0)[0] is False and SE.rule_c(100, 0, 0, 1, 0)[0] is False
    assert SE.rule_d(4, 40, 2)[0] is True and SE.rule_d(5, 40, 2)[0] is False
    assert 'ONLY ONE JUDGE' in SE.rule_d(0, 40, 1)[1]
    assert SE.rule_e(12, 12)[0] is True and SE.rule_e(12, 11)[0] is False
    assert SE.rule_f(6, 10)[0] is True and SE.rule_f(5, 10)[0] is False   # 6/10: Wilson lower 0.313 > 0.30
    assert SE.rule_f(3, 5)[0] is False                                    # 60% but Wilson lower 0.231
    assert SE.rule_g(['FAKE: nearest landscape features are sphere'], ['sphere'])[0] is True
    assert SE.rule_g(['FAKE: this function is a sphere'], ['sphere'])[0] is False


def fake_preds(config, qids, top_fn, **extra):
    return {'config': config, 'items': [dict({'question_id': q, 'top5': top_fn(q), 'c0_top5': ['F90029'] * 5},
                                             **extra.get(q, {})) for q in qids]}


def test_score_end_to_end_rule_table(tmp_path, capsys):
    rows = [{'question_id': f'SN-{i:03d}', 'author': 'SN', 'group': g, 'kind': 'Applied', 'question': f'FAKE {i}',
             'ai_used': 'no'} for i, g in enumerate(['A', 'B', 'C', 'D'] * 25, 1)]
    gold = {'questions': {r['question_id']: {'primary': ['F90001', 'F90002'], 'strict': ['F90001']} for r in rows}}
    ids = [r['question_id'] for r in rows]
    miss = ['F90029'] * 5
    c0 = fake_preds('C0', ids, lambda q: miss)
    c0['items'] = [dict(i, c0_top5=miss) for i in c0['items']]
    grp = {r['question_id']: r['group'] for r in rows}
    c1 = fake_preds('C1', ids, lambda q: ['F90002'] + miss[:4] if grp[q] in 'AB' else miss)
    c1['items'] = [dict(i, c0_top5=miss) for i in c1['items']]
    res = SE.score(rows, gold, c0, c1)
    t = res['text']['C1']['primary']
    assert t['targeted']['hit5']['diff'] == 1.0 and t['control']['hit5']['diff'] == 0.0
    assert res['text']['C1']['strict']['targeted']['hit5']['diff'] == 0.0      # F90002 is not strict gold
    assert [r['pass'] for r in res['rules']] == [True, True]
    assert res['choice'] == 'adopted text module: C1'
    SE.print_table(res)
    out = capsys.readouterr().out
    assert 'mechanical' in out and 'PASS  (a) benefit C1' in out


def test_score_c2_rules_and_showback_sample(tmp_path):
    rows = [{'question_id': f'{a}-{i:03d}', 'author': a, 'group': 'ABCD'[i % 4], 'kind': 'Applied',
             'question': f'FAKE {a} {i}', 'ai_used': 'no'} for a in ('SN', 'AP') for i in range(1, 51)]
    gold = {'questions': {r['question_id']: {'primary': ['F90001'], 'strict': ['F90001']} for r in rows}}
    ids = [r['question_id'] for r in rows]
    miss = ['F90029'] * 5
    c0 = fake_preds('C0', ids, lambda q: miss)
    c0['items'] = [dict(i, c0_top5=miss) for i in c0['items']]
    extra = {q: {'fallback': False, 'showback': f'FAKE showback {q}', 'unsupported_after_validation': 0} for q in ids}
    extra[ids[0]] = {'fallback': True}
    c2 = fake_preds('C2', ids, lambda q: miss if q == ids[0] else ['F90001'] + miss[:4], **extra)
    c2['items'] = [dict(i, c0_top5=miss) for i in c2['items']]
    sample, pool = SE.showback_sample(c2, gold['questions'], rows)
    assert len(sample) == 40 and sample == SE.showback_sample(c2, gold['questions'], rows)[0]
    assert ids[0] not in sample and all(r['group'] != 'D' for r in rows if r['question_id'] in sample)
    d = tmp_path / 'j'
    d.mkdir()
    author = {r['question_id']: r['author'] for r in rows}
    for judge in ('VD', 'AK'):
        write_csv(d / f'judge_{judge}_showback.csv', list(SE.SB_COLUMNS),
                  [{'question_id': q, 'states_something_not_said': 'yes' if q in sample[:2] and judge == 'VD' else 'no'}
                   for q in sample])
    j = SE.read_judgements(sorted(d.glob('*.csv')), sample, rows)
    assert j[1] == [] and j[2] == {'VD', 'AK'}
    res = SE.score(rows, gold, c0, None, c2, j)
    rules = {r['rule']: r for r in res['rules']}
    assert rules['(c) safety C2']['pass'] is True and '1/100' in rules['(c) safety C2']['numbers']
    assert rules['(d) show-back honesty C2']['pass'] is True and 'flagged 2/40' in rules['(d) show-back honesty C2']['numbers']
    write_csv(d / 'judge_SN_showback.csv', list(SE.SB_COLUMNS),
              [{'question_id': q, 'states_something_not_said': 'no'} for q in sample if author[q] == 'SN'][:1])
    assert any(e['error'] == 'judge wrote this question' for e in SE.read_judgements(sorted(d.glob('*.csv')), sample, rows)[1])


def test_score_formulas(tmp_path):
    frows = [{'formula_id': f'SN-F{i:02d}', 'author': 'SN', 'intended': 'supported' if i <= 12 else 'unsupported'}
             for i in range(1, 16)]
    items = []
    for i in range(1, 16):
        if i > 12:
            items.append({'formula_id': f'SN-F{i:02d}', 'ok': False, 'fixed_message': True, 'closest': []})
        elif i == 12:
            items.append({'formula_id': 'SN-F12', 'ok': False, 'fixed_message': True, 'closest': []})
        else:
            items.append({'formula_id': f'SN-F{i:02d}', 'ok': True, 'fixed_message': False,
                          'closest': ['F00266', 'F00319', 'F00054'], 'text': 'FAKE nearest landscape features'})
    labels = {f'SN-F{i:02d}': {'label': 'F00266' if i <= 6 else 'F00319' if i <= 9 else 'F99999'} for i in range(1, 11)}
    labels['SN-F10'] = {'label': C.F_NONE}
    labels['SN-F11'] = {'label': 'F00054'}
    labels['SN-F12'] = {'label': 'F00266'}                  # rejected by the parser: counts as a miss
    rules = []
    out = SE.score_formulas(frows, {'items': items}, labels, rules)
    assert out['intended_unsupported'] == 3 and out['rejected_with_fixed_message'] == 3
    assert out['labelled_with_a_family'] == 11 and out['top3'] == 10 and out['top1'] == 6
    assert out['none_of_the_17'] == 1
    assert out['parse_rejection_rate_supported'] == pytest.approx(1 / 12)
    assert [r['pass'] for r in rules] == [True, True, True] and out['adopted_by_rules'] is True


# ------------------------------------------------------------------------------------------- outputs only where told
def test_tools_write_only_to_their_output_paths(fake, tmp_path):
    work = tmp_path / 'work'
    work.mkdir()
    before_inputs = files_under(fake['dir'] / 'FAKE_round1')
    clean_round1.main(['--questions', *map(str, fake['q']), '--formulas', *map(str, fake['f']), '--out-dir', str(work / 'c')])
    assert files_under(work) == ['c/clean_manifest.json', 'c/clean_report.json', 'c/f_all.json', 'c/q_all.json']
    split_q.main(['--questions', str(work / 'c/q_all.json'), '--out', str(work / 'split.json')])
    MLS.main(['questions', '--questions', str(work / 'c/q_all.json'), '--out-dir', str(work / 'sheets')])
    MLS.main(['formulas', '--formulas', str(work / 'c/f_all.json'), '--out-dir', str(work / 'fsheets')])
    assert files_under(fake['dir'] / 'FAKE_round1') == before_inputs
    new = set(files_under(work)) - {'c/clean_manifest.json', 'c/clean_report.json', 'c/f_all.json', 'c/q_all.json'}
    assert new == {'split.json'} | {f'sheets/labels_{a}_{C.NAMES[a]}_questions.csv' for a in C.AUTHORS} | \
        {f'fsheets/labels_{a}_{C.NAMES[a]}_formulas.csv' for a in C.AUTHORS}
    with pytest.raises(SystemExit):
        C.write_csv(ROOT / 'v24/FAKE.csv', ['a'], [])
    assert not (ROOT / 'v24/FAKE.csv').exists()


def test_every_tool_has_help():
    for f in sorted((ROOT / 'v24/eval/tools').glob('*.py')):
        r = subprocess.run([sys.executable, str(f), '--help'], capture_output=True, text=True, cwd=str(ROOT))
        assert r.returncode == 0 and 'usage' in r.stdout, f.name
