"""
Query understanding with show-back (v24/understand/STEP2_CRITERIA.md). Experimental and default OFF: nothing in
app.py or v2.3 imports it.

understand(query, client=None, cache_dir=None) -> dict:
  status        'understood' | 'understanding unavailable'
  reason        why understanding is unavailable (None when understood)
  fields        validated understanding (unsupported fields downgraded to unknown)
  validation    accepted / rejected counts with reasons, and the independent unsupported count (must be 0)
  retrieval_text  original query + appended validated terms + suggested spellings (append-only)
  showback      plain-English "what I understood" block
  fallback      the Step 1c glossary-only normaliser result (used for retrieval_text when understanding fails)

No query text is written to disk unless cache_dir is given (only the evaluation script passes one).
"""

import hashlib
import json
import re
from pathlib import Path

from . import schema
from .clients import ClientError
from .prompt import PROMPT_VERSION, SYSTEM, user_message

LABELS = {'problem_type': 'problem type', 'objectives': 'objectives', 'constraints': 'constraints', 'noise': 'noise',
          'expensive_evaluations': 'expensive evaluations', 'dynamic': 'dynamic (changes over time)',
          'dimensionality': 'dimensionality', 'algorithm_family': 'algorithm family'}


def _glossary(query, verified_only):
    from normalise import normalise                        # Step 1c module (v24/normalise), glossary-only
    return normalise(query, verified_only=verified_only)


def cache_key(provider, model, query):
    """SHA-256 of (provider, model, prompt version, query) (Amendment 1)."""
    return hashlib.sha256(json.dumps([provider, model, PROMPT_VERSION, query]).encode('utf-8')).hexdigest()


def _present(term, text):
    return re.search(r'(?<![a-z0-9])' + re.escape(term.lower()) + r'(?![a-z0-9])', text.lower()) is not None


def retrieval_text(query, fields):
    """Append-only: original + validated technical terms + suggested spellings not already present."""
    out = str(query)
    for t in [x['term'] for x in fields.get('technical_terms', [])] + [s['suggested'] for s in fields.get('spelling_suggestions', [])]:
        if not _present(t, out):
            out += ' ' + t
    assert out.startswith(str(query))
    return out


def showback(result):
    if result['status'] != 'understood':
        return ('What I understood: understanding is unavailable right now, so your question is used as written'
                + (' (with standard glossary terms appended).' if result['fallback']['changes'] else '.'))
    f = result['fields']
    lines, missing = ['What I understood (please check; these are suggestions, not facts):'], []
    for k, label in LABELS.items():
        v = f[k]['value']
        if v == 'unknown':
            missing.append(label)
        else:
            lines.append(f'- {label}: {v} (suggested; you wrote "{f[k]["evidence"]}")')
    if f['technical_terms']:
        lines.append('- related technical terms added to the search (suggested): ' + ', '.join(t['term'] for t in f['technical_terms']))
    for s in f['spelling_suggestions']:
        lines.append(f'- did you mean "{s["suggested"]}" for "{s["original"]}"?')
    lines.append('- not stated: ' + (', '.join(missing) if missing else 'nothing'))
    return '\n'.join(lines)


def understand(query, client=None, cache_dir=None, verified_only=False):
    query = str(query)
    fb = _glossary(query, verified_only)
    res = {'query': query, 'status': 'understanding unavailable', 'reason': None, 'fields': None, 'validation': None,
           'retrieval_text': fb.augmented, 'fallback': fb.to_dict(), 'provider': getattr(client, 'provider', None),
           'model': getattr(client, 'model', None),
           'prompt_version': PROMPT_VERSION, 'from_cache': False}
    if client is None:
        res['reason'] = 'no client configured (understanding is off)'
        res['showback'] = showback(res)
        return res
    raw, path = None, None
    if cache_dir is not None:
        path = Path(cache_dir) / f'{cache_key(client.provider, client.model, query)}.json'
        if path.exists():
            raw, res['from_cache'] = json.loads(path.read_text(encoding='utf-8'))['response'], True
    try:
        if raw is None:
            raw = client.complete(SYSTEM, user_message(query))
            if path is not None:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps({'provider': client.provider, 'model': client.model,
                                            'prompt_version': PROMPT_VERSION, 'query': query,
                                            'response': raw}, ensure_ascii=False) + '\n', encoding='utf-8')
        fields, report = schema.validate(raw, query)
    except ClientError as e:
        res['reason'] = f'client failure ({e.kind})'
    except schema.SchemaError as e:
        res['reason'] = f'invalid response ({e})'
    else:
        report['unsupported_after_validation'] = schema.unsupported_count(fields, query)
        assert report['unsupported_after_validation'] == 0
        res.update(status='understood', fields=fields, validation=report, retrieval_text=retrieval_text(query, fields))
    res['showback'] = showback(res)
    assert res['retrieval_text'].startswith(query)
    return res
