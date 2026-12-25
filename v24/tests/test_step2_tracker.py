"""Amendment 2: error accounting of the Part 4 evaluation (offline)."""
import json

import pytest

from run_step2_eval import ErrorTracker


def r(ok=True, cached=False, reason=None):
    return {'status': 'understood' if ok else 'understanding unavailable', 'from_cache': cached,
            'reason': None if ok else (reason or 'client failure (http)')}


def test_cached_and_new_responses_share_one_denominator(tmp_path):
    t = ErrorTracker(tmp_path / 'f.jsonl')
    for i in range(200):                                   # 9 cached failures spread out (every 22nd call)
        fail = i % 22 == 21
        t.record(42, 'clean', f'q{i}', r(ok=not fail, cached=fail or i % 2 == 0, reason='invalid response (x)'))
    s = t.summary()
    assert s['calls'] == 200 and s['failures'] == 9 and s['error_rate'] == 0.045
    assert s['new_api_calls'] == sum(1 for i in range(200) if not (i % 22 == 21 or i % 2 == 0))


def test_stop_only_from_20_calls_and_above_5_percent(tmp_path):
    t = ErrorTracker(tmp_path / 'f.jsonl')
    for i in range(19):
        t.record(42, 'clean', f'q{i}', r(ok=False))                 # 19 failures, fewer than 20 calls: no stop
    with pytest.raises(RuntimeError):
        t.record(42, 'clean', 'q19', r(ok=False))
    t2 = ErrorTracker(tmp_path / 'g.jsonl')
    for i in range(100):
        t2.record(42, 'typo', f'q{i}', r(ok=i % 20 != 19))          # every 20th fails: never above 5%, no stop
    assert t2.summary()['error_rate'] == 0.05


def test_stop_is_checked_continuously(tmp_path):
    t = ErrorTracker(tmp_path / 'f.jsonl')
    for i in range(19):
        t.record(42, 'clean', f'q{i}', r(ok=i != 0))
    with pytest.raises(RuntimeError):                          # 2 failures in the first 20 calls = 10%
        t.record(42, 'clean', 'q19', r(ok=False))


def test_failure_log_has_hash_and_reason_but_no_query_text(tmp_path):
    t = ErrorTracker(tmp_path / 'f.jsonl')
    t.record(43, 'typo', 'secret looking query text', r(ok=False, reason='client failure (rate_limit)'))
    line = json.loads((tmp_path / 'f.jsonl').read_text().strip())
    assert set(line) == {'seed', 'condition', 'query_sha256', 'reason', 'from_cache', 'utc'}
    assert line['reason'] == 'client failure (rate_limit)' and 'secret looking' not in json.dumps(line)
    assert len(line['query_sha256']) == 64
