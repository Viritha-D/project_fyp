"""
Provider-agnostic LLM clients for query understanding. Interface: complete(system, user) -> text, raising
ClientError on any failure. Standard library only (urllib).

MockClient              deterministic, offline (tests)
AnthropicMessagesClient Claude Messages API over HTTPS. Key from EVOLVE_LLM_KEY (never logged or stored), model
                        from EVOLVE_LLM_MODEL (default claude-opus-5-6). Timeout, retry with exponential backoff on
                        429 / 5xx / connection errors, and a rate limiter (default 10 requests per minute).
                        No temperature is sent: the current API version rejects sampling parameters on every model.
"""

import json
import os
import socket
import threading
import time
import urllib.error
import urllib.request

API_VERSION = '2026-10-21'
DEFAULT_MODEL = 'claude-opus-5-6'


class ClientError(RuntimeError):
    def __init__(self, kind, message):
        super().__init__(f'{kind}: {message}')
        self.kind = kind            # no_key | timeout | rate_limit | http | connection | refusal | incomplete | bad_response


class MockClient:
    """responses: a dict query-substring -> text, or a callable(system, user) -> text, or a ClientError to raise."""
    name = 'mock'

    def __init__(self, responses, model='mock-model'):
        self.responses, self.model, self.calls = responses, model, 0

    def complete(self, system, user):
        self.calls += 1
        r = self.responses
        if callable(r) and not isinstance(r, type):
            r = r(system, user)
        elif isinstance(r, dict):
            r = next((v for k, v in r.items() if k in user), ClientError('bad_response', 'no mock response'))
        if isinstance(r, ClientError):
            raise r
        return r


class RateLimiter:
    def __init__(self, per_minute=10, clock=time.monotonic, sleep=time.sleep):
        self.interval = 60.0 / max(1, int(per_minute))
        self.clock, self.sleep, self.next_ok, self.lock = clock, sleep, 0.0, threading.Lock()

    def wait(self):
        with self.lock:
            now = self.clock()
            if now < self.next_ok:
                self.sleep(self.next_ok - now)
                now = self.next_ok
            self.next_ok = now + self.interval


class AnthropicMessagesClient:
    name = 'anthropic-messages'

    def __init__(self, api_key=None, model=None, base_url=None, timeout=30.0, max_retries=3, per_minute=10,
                 max_tokens=2048, structured=None, opener=None, sleep=time.sleep):
        self.api_key = api_key if api_key is not None else os.environ.get('EVOLVE_LLM_KEY', '')
        self.model = model or os.environ.get('EVOLVE_LLM_MODEL') or DEFAULT_MODEL
        self.base_url = (base_url or os.environ.get('EVOLVE_LLM_BASE_URL') or 'https://api.anthropic.com').rstrip('/')
        self.timeout, self.max_retries, self.max_tokens = timeout, max_retries, max_tokens
        self.structured = os.environ.get('EVOLVE_LLM_STRUCTURED') == '1' if structured is None else structured
        self.limiter = RateLimiter(int(os.environ.get('EVOLVE_LLM_RPM', per_minute)), sleep=sleep)
        self.opener, self.sleep = opener or urllib.request.urlopen, sleep

    def _body(self, system, user):
        body = {'model': self.model, 'max_tokens': self.max_tokens, 'system': system,
                'messages': [{'role': 'user', 'content': user}]}
        if self.structured:                                  # opt-in (EVOLVE_LLM_STRUCTURED=1); untested offline
            from .schema import ALL_KEYS
            body['output_config'] = {'format': {'type': 'json_schema', 'schema': {
                'type': 'object', 'required': list(ALL_KEYS), 'additionalProperties': False,
                'properties': {k: {} for k in ALL_KEYS}}}}
        return body

    def complete(self, system, user):
        if not self.api_key:
            raise ClientError('no_key', 'EVOLVE_LLM_KEY is not set')
        data = json.dumps(self._body(system, user)).encode('utf-8')
        last = None
        for attempt in range(self.max_retries + 1):
            self.limiter.wait()
            req = urllib.request.Request(f'{self.base_url}/v1/messages', data=data, method='POST', headers={
                'x-api-key': self.api_key, 'anthropic-version': API_VERSION, 'content-type': 'application/json'})
            try:
                with self.opener(req, timeout=self.timeout) as resp:
                    payload = json.loads(resp.read().decode('utf-8'))
                return self._text(payload)
            except urllib.error.HTTPError as e:
                kind = 'rate_limit' if e.code == 429 else 'http'
                last = ClientError(kind, f'HTTP {e.code}')
                if e.code != 429 and e.code < 500:
                    raise last from None                     # 4xx other than 429: not retryable
            except (socket.timeout, TimeoutError) as e:
                last = ClientError('timeout', str(e) or 'timed out')
            except urllib.error.URLError as e:
                last = ClientError('timeout' if isinstance(e.reason, socket.timeout) else 'connection', str(e.reason))
            except (json.JSONDecodeError, UnicodeDecodeError):
                raise ClientError('bad_response', 'response body is not JSON') from None
            if attempt < self.max_retries:
                self.sleep(min(2 ** attempt, 30))
        raise last

    @staticmethod
    def _text(payload):
        stop = payload.get('stop_reason')
        if stop == 'refusal':
            raise ClientError('refusal', 'the model declined')
        if stop != 'end_turn':
            raise ClientError('incomplete', f'stop_reason {stop!r}')
        texts = [b.get('text', '') for b in payload.get('content', []) if isinstance(b, dict) and b.get('type') == 'text']
        if not texts:
            raise ClientError('bad_response', 'no text block')
        return ''.join(texts)
