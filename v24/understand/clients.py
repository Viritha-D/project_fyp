"""
Provider-agnostic LLM clients for query understanding. Interface: complete(system, user) -> text, raising
ClientError on any failure. Standard library only (urllib). Attributes: provider, model.

MockClient              deterministic, offline (tests)
GeminiClient            Gemini REST generateContent (Amendment 1). Key ONLY from EVOLVE_LLM_KEY, sent ONLY in the
                        x-goog-api-key header (never in the URL); model from EVOLVE_LLM_MODEL, no default;
                        temperature 0; JSON response mode.
AnthropicMessagesClient Claude Messages API. Key from EVOLVE_LLM_KEY; model from EVOLVE_LLM_MODEL (default
                        claude-opus-5-6). No temperature is sent (the current API version rejects sampling parameters).
make_client()           picks the provider from EVOLVE_LLM_PROVIDER (gemini | anthropic); no default.

Both real clients: timeout 30 s, up to 3 retries with exponential backoff on 429 / 5xx / connection errors, rate
limiter (default 10 requests per minute). Error messages never contain the key, the URL query or request headers.
"""

import json
import os
import re
import socket
import threading
import time
import urllib.error
import urllib.request

API_VERSION = '2026-10-21'
DEFAULT_MODEL = 'claude-opus-5-6'                  # Anthropic client only; Gemini has no default model
MODEL_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._\-]{0,99}$')


class ClientError(RuntimeError):
    def __init__(self, kind, message):
        super().__init__(f'{kind}: {message}')
        self.kind = kind   # no_key | no_model | timeout | rate_limit | http | connection | refusal | incomplete | bad_response


class MockClient:
    """responses: a dict query-substring -> text, or a callable(system, user) -> text, or a ClientError to raise."""
    provider = 'mock'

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


class _HttpClient:
    """Shared POST loop: rate limit, timeout, retry with backoff; errors carry only a kind and a status code."""

    def __init__(self, api_key, timeout, max_retries, per_minute, opener, sleep):
        self.api_key = api_key if api_key is not None else os.environ.get('EVOLVE_LLM_KEY', '')
        self.timeout, self.max_retries = timeout, max_retries
        self.limiter = RateLimiter(int(os.environ.get('EVOLVE_LLM_RPM', per_minute)), sleep=sleep)
        self.opener, self.sleep = opener or urllib.request.urlopen, sleep

    def _post(self, url, headers, body):
        data = json.dumps(body).encode('utf-8')
        last = None
        for attempt in range(self.max_retries + 1):
            self.limiter.wait()
            req = urllib.request.Request(url, data=data, method='POST', headers=headers)
            try:
                with self.opener(req, timeout=self.timeout) as resp:
                    raw = resp.read()
                try:
                    return json.loads(raw.decode('utf-8'))
                except (json.JSONDecodeError, UnicodeDecodeError):
                    raise ClientError('bad_response', 'response body is not JSON') from None
            except urllib.error.HTTPError as e:
                code = e.code
                last = ClientError('rate_limit' if code == 429 else 'http', f'HTTP {code}')
                if code != 429 and code < 500:
                    raise last from None                     # 4xx other than 429: not retryable
            except (socket.timeout, TimeoutError):
                last = ClientError('timeout', 'request timed out')
            except urllib.error.URLError as e:
                last = ClientError('timeout' if isinstance(e.reason, socket.timeout) else 'connection',
                                   type(e.reason).__name__)
            if attempt < self.max_retries:
                self.sleep(min(2 ** attempt, 30))
        raise last from None


class GeminiClient(_HttpClient):
    provider = 'gemini'

    def __init__(self, api_key=None, model=None, base_url=None, timeout=30.0, max_retries=3, per_minute=10,
                 max_output_tokens=2048, opener=None, sleep=time.sleep):
        super().__init__(api_key, timeout, max_retries, per_minute, opener, sleep)
        self.model = model if model is not None else os.environ.get('EVOLVE_LLM_MODEL', '')
        self.base_url = (base_url or os.environ.get('EVOLVE_LLM_BASE_URL') or
                         'https://generativelanguage.googleapis.com').rstrip('/')
        self.max_output_tokens = max_output_tokens

    def _body(self, system, user):
        return {'systemInstruction': {'parts': [{'text': system}]},
                'contents': [{'role': 'user', 'parts': [{'text': user}]}],
                'generationConfig': {'temperature': 0, 'responseMimeType': 'application/json',
                                     'maxOutputTokens': self.max_output_tokens}}

    def complete(self, system, user):
        if not self.api_key:
            raise ClientError('no_key', 'EVOLVE_LLM_KEY is not set')
        if not self.model or not MODEL_RE.match(self.model):
            raise ClientError('no_model', 'EVOLVE_LLM_MODEL is not set or not a valid model name')
        url = f'{self.base_url}/v1beta/models/{self.model}:generateContent'          # no key in the URL
        payload = self._post(url, {'x-goog-api-key': self.api_key, 'content-type': 'application/json'},
                             self._body(system, user))
        return self._text(payload)

    @staticmethod
    def _text(payload):
        if not isinstance(payload, dict):
            raise ClientError('bad_response', 'response is not a JSON object')
        if (payload.get('promptFeedback') or {}).get('blockReason'):
            raise ClientError('refusal', 'prompt blocked by the provider')
        cands = payload.get('candidates') or []
        if not cands or not isinstance(cands[0], dict):
            raise ClientError('bad_response', 'no candidate')
        reason = cands[0].get('finishReason')
        if reason in ('SAFETY', 'RECITATION', 'PROHIBITED_CONTENT', 'BLOCKLIST', 'SPII'):
            raise ClientError('refusal', f'finishReason {reason}')
        if reason not in ('STOP', None):
            raise ClientError('incomplete', f'finishReason {reason}')
        parts = (cands[0].get('content') or {}).get('parts') or []
        texts = [p['text'] for p in parts if isinstance(p, dict) and isinstance(p.get('text'), str) and not p.get('thought')]
        if not texts:
            raise ClientError('bad_response', 'no text part')
        return ''.join(texts)


class AnthropicMessagesClient(_HttpClient):
    provider = 'anthropic'

    def __init__(self, api_key=None, model=None, base_url=None, timeout=30.0, max_retries=3, per_minute=10,
                 max_tokens=2048, structured=None, opener=None, sleep=time.sleep):
        super().__init__(api_key, timeout, max_retries, per_minute, opener, sleep)
        self.model = model or os.environ.get('EVOLVE_LLM_MODEL') or DEFAULT_MODEL
        self.base_url = (base_url or os.environ.get('EVOLVE_LLM_BASE_URL') or 'https://api.anthropic.com').rstrip('/')
        self.max_tokens = max_tokens
        self.structured = os.environ.get('EVOLVE_LLM_STRUCTURED') == '1' if structured is None else structured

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
        payload = self._post(f'{self.base_url}/v1/messages',
                             {'x-api-key': self.api_key, 'anthropic-version': API_VERSION,
                              'content-type': 'application/json'}, self._body(system, user))
        return self._text(payload)

    @staticmethod
    def _text(payload):
        stop = payload.get('stop_reason') if isinstance(payload, dict) else None
        if stop == 'refusal':
            raise ClientError('refusal', 'the model declined')
        if stop != 'end_turn':
            raise ClientError('incomplete', f'stop_reason {stop!r}')
        texts = [b.get('text', '') for b in payload.get('content', []) if isinstance(b, dict) and b.get('type') == 'text']
        if not texts:
            raise ClientError('bad_response', 'no text block')
        return ''.join(texts)


def make_client(**kw):
    """Client chosen by EVOLVE_LLM_PROVIDER (gemini | anthropic). No default: raises ValueError when unset."""
    p = os.environ.get('EVOLVE_LLM_PROVIDER', '').strip().lower()
    if p == 'gemini':
        return GeminiClient(**kw)
    if p == 'anthropic':
        return AnthropicMessagesClient(**kw)
    raise ValueError('EVOLVE_LLM_PROVIDER must be set to "gemini" or "anthropic" (no default)')
