"""
v2.4 query normalisation, Step 1c (glossary-driven only). Deterministic, standard library only. Experimental and
default OFF: nothing in app.py or v2.3 imports it.

normalise(query, include_draft=False) -> Normalised(original, augmented, changes, suggestions, version)
  rows used     by default only rows with status 'verified'. include_draft=True also uses 'draft' rows. Rows with
                status 'rejected' are never used. The older keyword verified_only keeps its meaning
                (verified_only=False is include_draft=True); include_draft=True with verified_only=True is an error.
  changes      applied, all APPEND-ONLY (the user's text is never rewritten):
               - abbreviation expansions (glossary.json, rule 'abbreviation')
               - everyday-to-technical phrases (glossary.json, rule 'phrase')
               - spelling variants (variants.json): when the UK form occurs, the US form is appended (the knowledge
                 base mostly uses US spelling); both forms are kept
  suggestions  NOT applied: ambiguous abbreviations (ambiguous.json, e.g. GP, ES)

Every applied change must come from a glossary entry (hard assertion). Step 1c removed the typo auto-correction, the
typo suggestions and the vocabulary built for them (Step 1 and 1b reports; git history keeps the experiment).
normalise(normalise(q).augmented) adds nothing.
"""

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from pathlib import Path

VERSION = 'v2.4-normalise-0.3'
HERE = Path(__file__).resolve().parent
PART = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9'\-/=.+]*[A-Za-z0-9]|[A-Za-z0-9]")
RULE_FILES = ('core.py', '__init__.py', 'glossary.json', 'variants.json', 'ambiguous.json')


@dataclass
class Normalised:
    original: str
    augmented: str
    changes: list = field(default_factory=list)
    suggestions: list = field(default_factory=list)
    version: str = VERSION

    def to_dict(self):
        return asdict(self)


def _load(name):
    return json.loads((HERE / name).read_text(encoding='utf-8'))


@lru_cache(maxsize=2)
def _resources(verified_only):
    use = lambda st: st != 'rejected' and (not verified_only or st == 'verified')
    ambiguous = {e['abbr']: e for e in _load('ambiguous.json')['entries']}           # always applied (a restriction)
    entries = [e for e in _load('glossary.json')['entries'] if use(e['status'])]
    abbrev = [e for e in entries if e['rule'] == 'abbreviation' and e['from'] not in ambiguous]
    phrases = sorted((e for e in entries if e['rule'] == 'phrase'), key=lambda e: -len(e['from']))
    variants = {p['uk']: p['us'] for p in _load('variants.json')['pairs'] if use(p['status'])}
    allowed = ({('abbreviation', e['from'], e['to']) for e in abbrev} | {('phrase', e['from'], e['to']) for e in phrases}
               | {('variant', uk, us) for uk, us in variants.items()})
    return {'ambiguous': ambiguous, 'abbrev': abbrev, 'phrases': phrases, 'variants': variants, 'allowed': allowed}


def _present(term, low):
    return re.search(r'(?<![a-z0-9])' + re.escape(term.lower()) + r'(?![a-z0-9])', low) is not None


def normalise(query, include_draft=False, *, verified_only=None):
    if verified_only is not None:
        if include_draft and verified_only:
            raise ValueError('include_draft=True conflicts with verified_only=True')
        include_draft = not verified_only
    res = _resources(not include_draft)
    original = str(query)
    changes, suggestions, appended = [], [], []
    for tok in TOKEN.findall(original):
        if tok in res['ambiguous']:
            e = res['ambiguous'][tok]
            suggestions.append({'token': tok, 'suggestion': e['readings'], 'rule': 'ambiguous_abbreviation',
                                'reason': e['why']})
    for _ in range(3):                                 # expansions of appended text too (fixed point, idempotence)
        added = False
        for e in res['abbrev'] + res['phrases']:
            text = original + (' ' + ' '.join(appended) if appended else '')
            low = text.lower()
            if e['rule'] == 'abbreviation' and e['match'] == 'exact':
                hit = e['from'] in set(TOKEN.findall(text))
            else:
                hit = _present(e['from'], low)
            if not hit:
                continue
            missing = [w for w in e['to'].split() if not _present(w, low)]
            if missing:
                appended.append(' '.join(missing))
                changes.append({'token': e['from'], 'replacement': e['to'], 'rule': e['rule'], 'confidence': 1.0})
                added = True
        low = (original + (' ' + ' '.join(appended) if appended else '')).lower()
        for w in sorted({t.lower() for t in PART.findall(low)}):
            us = res['variants'].get(w)
            if us and not _present(us, low):
                appended.append(us)
                low += ' ' + us
                changes.append({'token': w, 'replacement': us, 'rule': 'variant', 'confidence': 1.0})
                added = True
        if not added:
            break
    for c in changes:                                  # hard guarantee: nothing outside the glossary is ever applied
        assert (c['rule'], c['token'], c['replacement']) in res['allowed'], f'change not from a glossary entry: {c}'
    augmented = original + (' ' + ' '.join(appended) if appended else '')
    assert augmented.startswith(original)              # append-only: the user's text is never rewritten
    return Normalised(original=original, augmented=augmented, changes=changes, suggestions=suggestions, version=VERSION)


def rule_sha256():
    return {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest() for f in RULE_FILES}


def glossary_sha256():
    return hashlib.sha256((HERE / 'glossary.json').read_bytes()).hexdigest()
