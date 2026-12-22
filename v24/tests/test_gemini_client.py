"""Offline tests for GeminiClient (Amendment 1): fake HTTP opener, no network. The key used here is a fake test
value, never a real credential."""
import io
import json
import socket
import urllib.error

import pytest

from understand import ClientError, GeminiClient, make_client, understand
from understand.core import cache_key
from understand import schema

FAKE_KEY = 'FAKE-TEST-KEY-0123456789-not-a-credential'


def resp_text():
    base = {k: {'value': 'unknown'} for k in schema.SCALAR_KEYS}
    base.update(technical_terms=[], spelling_suggestions=[])
    return json.dumps(base)


OK = {'candidates': [{'content': {'parts': [{'text': resp_text()}]}, 'finishReason': 'STOP'}]}


class FakeResp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def http_error(code, url='https://generativelanguage.googleapis.com/x'):
    return urllib.error.HTTPError(url, code, 'err', {'x-goog-api-key': FAKE_KEY}, io.BytesIO(b'{}'))


def make(effect, **kw):
    seen = {'n': 0, 'reqs': []}

    def opener(req, timeout):
        seen['n'] += 1
        seen['reqs'].append(req)
        seen['timeout'] = timeout
        e = effect(seen['n'])
        if isinstance(e, BaseException):
            raise e
        return FakeResp(e if isinstance(e, bytes) else json.dumps(e).encode())
    kw.setdefault('api_key', FAKE_KEY)
    kw.setdefault('model', 'gemini-test-model')
    c = GeminiClient(opener=opener, sleep=lambda s: None, **kw)
    c.limiter.sleep = lambda s: None
    return c, seen


def test_success_and_request_shape():
    c, seen = make(lambda n: OK)
    r = understand('a continuous problem', c)
    assert r['status'] == 'understood' and r['provider'] == 'gemini' and r['model'] == 'gemini-test-model'
    req = seen['reqs'][0]
    body = json.loads(req.data)
    assert body['generationConfig']['temperature'] == 0
    assert body['generationConfig']['responseMimeType'] == 'application/json'
    assert 'UNTRUSTED DATA' in body['systemInstruction']['parts'][0]['text']
    assert req.full_url == 'https://generativelanguage.googleapis.com/v1beta/models/gemini-test-model:generateContent'
    assert seen['timeout'] == 30.0


def test_key_in_header_not_url_or_body():
    c, seen = make(lambda n: OK)
    c.complete('s', 'u')
    req = seen['reqs'][0]
    assert req.get_header('X-goog-api-key') == FAKE_KEY
    assert FAKE_KEY not in req.full_url and 'key=' not in req.full_url
    assert FAKE_KEY not in req.data.decode()


def test_bad_json_body():
    c, _ = make(lambda n: b'<html>not json</html>')
    with pytest.raises(ClientError) as ei:
        c.complete('s', 'u')
    assert ei.value.kind == 'bad_response'
    assert understand('a problem', c)['reason'] == 'client failure (bad_response)'


def test_bad_model_json_falls_back():
    c, _ = make(lambda n: {'candidates': [{'content': {'parts': [{'text': 'not json'}]}, 'finishReason': 'STOP'}]})
    r = understand('a problem', c)
    assert r['status'] == 'understanding unavailable' and r['reason'].startswith('invalid response')


def test_rate_limit_retries_then_fails():
    sleeps = []
    c, seen = make(lambda n: http_error(429))
    c.sleep = sleeps.append
    with pytest.raises(ClientError) as ei:
        c.complete('s', 'u')
    assert ei.value.kind == 'rate_limit' and seen['n'] == 4 and sleeps == [1, 2, 4]


def test_rate_limit_then_success():
    c, seen = make(lambda n: http_error(429) if n == 1 else OK)
    assert understand('a problem', c)['status'] == 'understood' and seen['n'] == 2


def test_timeout():
    c, _ = make(lambda n: socket.timeout('timed out'))
    with pytest.raises(ClientError) as ei:
        c.complete('s', 'u')
    assert ei.value.kind == 'timeout'


def test_missing_key(monkeypatch):
    monkeypatch.delenv('EVOLVE_LLM_KEY', raising=False)
    c = GeminiClient(model='gemini-test-model')
    with pytest.raises(ClientError) as ei:
        c.complete('s', 'u')
    assert ei.value.kind == 'no_key'
    assert understand('a problem', c)['reason'] == 'client failure (no_key)'


def test_missing_or_invalid_model(monkeypatch):
    monkeypatch.delenv('EVOLVE_LLM_MODEL', raising=False)
    for model in (None, '', '../../etc', 'a/b'):
        c = GeminiClient(api_key=FAKE_KEY, model=model, opener=lambda *a, **k: FakeResp(json.dumps(OK).encode()))
        with pytest.raises(ClientError) as ei:
            c.complete('s', 'u')
        assert ei.value.kind == 'no_model'


@pytest.mark.parametrize('payload,kind', [
    ({'promptFeedback': {'blockReason': 'SAFETY'}}, 'refusal'),
    ({'candidates': [{'finishReason': 'SAFETY', 'content': {'parts': []}}]}, 'refusal'),
    ({'candidates': [{'finishReason': 'MAX_TOKENS', 'content': {'parts': [{'text': '{'}]}}]}, 'incomplete'),
    ({'candidates': []}, 'bad_response'),
])
def test_blocked_or_incomplete(payload, kind):
    c, _ = make(lambda n: payload)
    with pytest.raises(ClientError) as ei:
        c.complete('s', 'u')
    assert ei.value.kind == kind


@pytest.mark.parametrize('effect', [
    lambda n: http_error(429), lambda n: http_error(500), lambda n: http_error(403),
    lambda n: socket.timeout('t'), lambda n: urllib.error.URLError(f'boom {FAKE_KEY}'),
    lambda n: b'garbage', lambda n: {'promptFeedback': {'blockReason': 'OTHER'}},
])
def test_key_never_in_exception_text(effect):
    c, _ = make(effect)
    with pytest.raises(ClientError) as ei:
        c.complete('s', 'u')
    e = ei.value
    texts = [str(e), repr(e), str(e.__cause__), str(e.__context__) if not e.__suppress_context__ else '']
    assert all(FAKE_KEY not in t for t in texts)
    assert 'x-goog-api-key' not in str(e).lower()
    r = understand('a problem', c)
    assert FAKE_KEY not in json.dumps(r)


def test_make_client_requires_provider(monkeypatch):
    monkeypatch.delenv('EVOLVE_LLM_PROVIDER', raising=False)
    with pytest.raises(ValueError):
        make_client()
    monkeypatch.setenv('EVOLVE_LLM_PROVIDER', 'gemini')
    assert make_client(api_key=FAKE_KEY, model='m').provider == 'gemini'
    monkeypatch.setenv('EVOLVE_LLM_PROVIDER', 'anthropic')
    assert make_client(api_key=FAKE_KEY, model='m').provider == 'anthropic'
    monkeypatch.setenv('EVOLVE_LLM_PROVIDER', 'other')
    with pytest.raises(ValueError):
        make_client()


def test_cache_key_includes_provider_and_model():
    assert cache_key('gemini', 'm', 'q') != cache_key('anthropic', 'm', 'q') != cache_key('gemini', 'n', 'q')
