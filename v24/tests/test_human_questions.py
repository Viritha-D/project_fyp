"""Tests for v24/human_questions with SYNTHETIC questions only, all labelled FAKE (never real contributions)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'human_questions'))
import clean_questions as cq  # noqa: E402
import lock_set  # noqa: E402
import split_set  # noqa: E402


def fake(code, q, kind='applied'):
    return {'code': code, 'question': q, 'kind': kind, 'benchmarks': 'FAKE', 'sure': 'FAKE', 'source': 'FAKE-contributor'}


@pytest.fixture(scope='module')
def names():
    return cq.benchmark_names()


def test_benchmark_name_rules(names):
    assert 'cec2017' in names and 'rastrigin' in names and 'zdt' in names            # digit / protect / acronym
    assert 'car' not in names and 'ball' not in names and 'birds' not in names        # ordinary single words
    assert not any(all(w in cq.GENERIC for w in n.split()) for n in names)


def test_cleaning_reasons(names):
    rows = [
        fake('FAKE-01', 'FAKE: which test problems suit my new method for scheduling many machines quickly'),
        fake('FAKE-02', 'FAKE: too short question here'),
        fake('FAKE-03', 'FAKE: should I compare my optimiser on the rastrigin function with noise added'),
        fake('FAKE-04', 'FAKE: which test problems suit my new method for scheduling many machines quickly'),
        fake('FAKE-05', 'FAKE: which test problems suit my new method for scheduling many machines very quickly'),
        {'code': 'FAKE-06', 'question': 'FAKE: missing fields here but long enough to count as words'},
        fake('FAKE-07', 'FAKE: I want problems where a car must visit cities in a good order each day'),
    ]
    kept, removed = cq.clean(rows, names)
    reasons = {r['code']: r['reason'] for r in removed}
    assert [k['code'] for k in kept] == ['FAKE-01', 'FAKE-07']
    assert reasons == {'FAKE-02': 'too short', 'FAKE-03': 'names benchmark', 'FAKE-04': 'exact duplicate',
                       'FAKE-05': 'near duplicate', 'FAKE-06': 'malformed'}
    assert next(r for r in removed if r['code'] == 'FAKE-03')['detail'] == 'rastrigin function'          # the longest matching name is reported


def test_keep_names_override():
    names = cq.benchmark_names(keep=['rastrigin'])
    kept, removed = cq.clean([fake('FAKE-10', 'FAKE: should I compare my optimiser on the rastrigin function with noise')], names)
    assert len(kept) == 1 and not removed


def test_jaccard_threshold():
    a = cq.tokens('fake one two three four five six seven eight nine')
    b = cq.tokens('fake one two three four five six seven eight ten')
    assert cq.jaccard(a, b) == 9 / 11 and cq.jaccard(a, b) >= cq.NEAR_DUP


def test_lock_refuses_overwrite(tmp_path):
    f = tmp_path / 'FAKE_set.json'
    f.write_text(json.dumps([fake('FAKE-1', 'FAKE question text with enough words in it now')]))
    note, rec = lock_set.lock(f)
    assert rec['sha256'] == lock_set.sha256_file(f) and rec['items'] == 1 and note.exists()
    with pytest.raises(FileExistsError):
        lock_set.lock(f)


def test_split_requires_lock_and_is_stratified_and_fixed(tmp_path):
    rows = [fake(f'FAKE-{k[0]}{i:02d}', f'FAKE q {k} {i}', kind=k) for k in ('applied', 'theory', 'unusual') for i in range(30)]
    f = tmp_path / 'FAKE_labelled.json'
    f.write_text(json.dumps(rows))
    with pytest.raises(RuntimeError, match='lock note'):
        split_set.split(f, out_dir=tmp_path / 'a')
    lock_set.lock(f)
    dev, sealed = split_set.split(f, out_dir=tmp_path / 'a')
    assert len(dev) == 30 and len(sealed) == 60 and not set(dev) & set(sealed)
    assert sum(c.startswith('FAKE-a') for c in dev) == 10 and sum(c.startswith('FAKE-t') for c in dev) == 10
    dev2, _ = split_set.split(f, out_dir=tmp_path / 'b')
    assert dev2 == dev                                                          # fixed seed
    with pytest.raises(RuntimeError, match='overwrite'):
        split_set.split(f, out_dir=tmp_path / 'a')


def test_split_refuses_changed_file(tmp_path):
    f = tmp_path / 'FAKE_labelled.json'
    f.write_text(json.dumps([fake('FAKE-1', 'FAKE q', 'applied')]))
    lock_set.lock(f)
    f.write_text(json.dumps([fake('FAKE-1', 'FAKE q changed', 'applied')]))
    with pytest.raises(RuntimeError, match='changed'):
        split_set.split(f, out_dir=tmp_path / 'x')
