"""
Output schema and validator for query understanding (v24/understand/STEP2_CRITERIA.md, sections 1-2).
The model's output is untrusted: it is accepted only through validate(), which downgrades every field whose
evidence is not a quote from the query. Standard library only.
"""

import json
import re

MAX_RAW_CHARS = 8000
SCALAR_VOCAB = {
    'problem_type': ('continuous', 'discrete', 'combinatorial', 'mixed'),
    'objectives': ('single', 'multi', 'many'),
    'constraints': ('yes', 'no'),
    'noise': ('yes', 'no'),
    'expensive_evaluations': ('yes', 'no'),
    'dynamic': ('yes', 'no'),
    'algorithm_family': ('DE', 'PSO', 'GA', 'ES', 'CMA-ES', 'EDA', 'ACO', 'GP', 'NSGA', 'MOEA/D', 'local search',
                         'Bayesian optimisation', 'other'),
}
DIM_BANDS = ('low', 'medium', 'high')
SCALAR_KEYS = tuple(SCALAR_VOCAB) + ('dimensionality',)
LIST_KEYS = ('technical_terms', 'spelling_suggestions')
ALL_KEYS = SCALAR_KEYS + LIST_KEYS
MAX_TERMS, MAX_SPELL = 8, 5
TERM_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9 \-/]{0,38}[A-Za-z0-9]$')
WORD_RE = re.compile(r'^[A-Za-z][A-Za-z\-]{1,29}$')
BANNED_IN_TERM = ('ignore', 'instruction', 'system', 'prompt', 'assistant', 'http', '<', '>')


class SchemaError(ValueError):
    """The whole response is rejected (rule 1)."""


def _norm(s):
    return re.sub(r'\s+', ' ', str(s)).strip().casefold()


# Stricter than STEP2_CRITERIA.md rule 2 (added while building, before any API call): evidence that quotes an
# instruction-like part of the query (schema key names, "ignore ... instructions") is rejected, so a query cannot
# fill a field by telling the model what to put there.
SUSPICIOUS_EVIDENCE = re.compile(r'problem_type|objectives\s*:|algorithm_family|technical_terms|spelling_suggestions|'
                                 r'expensive_evaluations|dimensionality\s*[:=]|\bignore\b|\binstruction|\bsystem prompt|'
                                 r'\bassistant\b|\bset (the )?(field|value)', re.I)


def quote_ok(evidence, query):
    """Evidence is 2-200 characters, a substring of the query (case-insensitive, whitespace collapsed), and not an
    instruction-like quote."""
    if not isinstance(evidence, str) or not 2 <= len(evidence.strip()) <= 200:
        return False
    if SUSPICIOUS_EVIDENCE.search(evidence):
        return False
    return _norm(evidence) in _norm(query)


def osa(a, b):
    d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1):
        d[i][0] = i
    for j in range(len(b) + 1):
        d[0][j] = j
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            c = 0 if a[i - 1] == b[j - 1] else 1
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + c)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[len(a)][len(b)]


def parse(raw):
    """Rule 1: raw text -> dict with exactly ALL_KEYS, or SchemaError."""
    if not isinstance(raw, str) or len(raw) > MAX_RAW_CHARS:
        raise SchemaError('response missing or longer than the cap')
    text = raw.strip()
    m = re.fullmatch(r'```(?:json)?\s*(.*?)\s*```', text, re.S)
    if m:
        text = m.group(1)
    try:
        obj = json.loads(text)
    except json.JSONDecodeError as e:
        raise SchemaError(f'not JSON: {e.msg}') from None
    if not isinstance(obj, dict):
        raise SchemaError('not a JSON object')
    if set(obj) != set(ALL_KEYS):
        raise SchemaError(f'keys differ from the schema: missing {sorted(set(ALL_KEYS) - set(obj))}, '
                          f'extra {sorted(set(obj) - set(ALL_KEYS))}')
    return obj


def _dim_ok(v):
    if v in DIM_BANDS:
        return True
    if isinstance(v, bool):
        return False
    if isinstance(v, int):
        return 1 <= v <= 10 ** 7
    return isinstance(v, str) and v.isdigit() and 1 <= int(v) <= 10 ** 7


def validate(raw, query):
    """
    Returns (fields, report). fields: the validated understanding (every rejected field set to unknown, rejected list
    items dropped). report: counts of accepted and rejected fields/items with reasons. Raises SchemaError (rule 1).
    """
    obj = parse(raw)
    fields, rejected, accepted = {}, [], 0
    for k in SCALAR_KEYS:
        v = obj[k]
        if not isinstance(v, dict) or 'value' not in v:
            rejected.append({'field': k, 'reason': 'not an object with a value'})
            fields[k] = {'value': 'unknown'}
            continue
        val = v['value']
        if val == 'unknown':
            fields[k] = {'value': 'unknown'}
            continue
        vocab_ok = _dim_ok(val) if k == 'dimensionality' else val in SCALAR_VOCAB[k]
        if not vocab_ok:
            rejected.append({'field': k, 'reason': f'value outside the closed vocabulary: {str(val)[:40]!r}'})
            fields[k] = {'value': 'unknown'}
        elif not quote_ok(v.get('evidence'), query):
            rejected.append({'field': k, 'reason': 'evidence is not a quote from the query'})
            fields[k] = {'value': 'unknown'}
        else:
            fields[k] = {'value': int(val) if k == 'dimensionality' and str(val).isdigit() else val,
                         'evidence': v['evidence'].strip()}
            accepted += 1
    terms = []
    raw_terms = obj['technical_terms'] if isinstance(obj['technical_terms'], list) else []
    if not isinstance(obj['technical_terms'], list):
        rejected.append({'field': 'technical_terms', 'reason': 'not a list'})
    for t in raw_terms[:MAX_TERMS]:
        term = t.get('term') if isinstance(t, dict) else None
        if not (isinstance(term, str) and TERM_RE.match(term.strip())):
            rejected.append({'field': 'technical_terms', 'reason': 'term fails the character/length check'})
        elif any(b in term.lower() for b in BANNED_IN_TERM):
            rejected.append({'field': 'technical_terms', 'reason': 'instruction-like term'})
        elif not quote_ok(t.get('evidence'), query):
            rejected.append({'field': 'technical_terms', 'reason': 'evidence is not a quote from the query'})
        elif term.strip().casefold() not in {x['term'].casefold() for x in terms}:
            terms.append({'term': term.strip(), 'evidence': t['evidence'].strip()})
            accepted += 1
    if isinstance(obj['technical_terms'], list) and len(obj['technical_terms']) > MAX_TERMS:
        rejected.append({'field': 'technical_terms', 'reason': f'{len(obj["technical_terms"]) - MAX_TERMS} items over the cap'})
    fields['technical_terms'] = terms
    words = {w.casefold() for w in re.findall(r"[A-Za-z][A-Za-z'\-]*", query)}
    spell = []
    raw_spell = obj['spelling_suggestions'] if isinstance(obj['spelling_suggestions'], list) else []
    if not isinstance(obj['spelling_suggestions'], list):
        rejected.append({'field': 'spelling_suggestions', 'reason': 'not a list'})
    for s in raw_spell[:MAX_SPELL]:
        o = s.get('original') if isinstance(s, dict) else None
        g = s.get('suggested') if isinstance(s, dict) else None
        if not (isinstance(o, str) and isinstance(g, str)):
            rejected.append({'field': 'spelling_suggestions', 'reason': 'not an {original, suggested} pair'})
        elif o.casefold() not in words:
            rejected.append({'field': 'spelling_suggestions', 'reason': 'original is not a word of the query'})
        elif not WORD_RE.match(g) or g.casefold() == o.casefold() or osa(o.casefold(), g.casefold()) > 2:
            rejected.append({'field': 'spelling_suggestions', 'reason': 'suggestion fails the word/distance check'})
        else:
            spell.append({'original': o, 'suggested': g})
            accepted += 1
    if isinstance(obj['spelling_suggestions'], list) and len(obj['spelling_suggestions']) > MAX_SPELL:
        rejected.append({'field': 'spelling_suggestions', 'reason': f'{len(obj["spelling_suggestions"]) - MAX_SPELL} items over the cap'})
    fields['spelling_suggestions'] = spell
    return fields, {'accepted': accepted, 'rejected': len(rejected), 'rejected_detail': rejected}


def unsupported_count(fields, query):
    """Independent re-check (rule 5): how many accepted fields/items are NOT supported by the query. Must be 0."""
    n = 0
    for k in SCALAR_KEYS:
        f = fields.get(k, {'value': 'unknown'})
        if f['value'] != 'unknown' and not quote_ok(f.get('evidence'), query):
            n += 1
    n += sum(1 for t in fields.get('technical_terms', []) if not quote_ok(t.get('evidence'), query))
    words = {w.casefold() for w in re.findall(r"[A-Za-z][A-Za-z'\-]*", query)}
    n += sum(1 for s in fields.get('spelling_suggestions', []) if s['original'].casefold() not in words)
    return n
