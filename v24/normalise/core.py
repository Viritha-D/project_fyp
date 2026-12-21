"""
v2.4 query normalisation, Step 1b redesign (v24/STEP1B_CRITERIA.md). Deterministic, standard library only.

normalise(query, verified_only=False) -> Normalised(original, augmented, changes, suggestions, version)
  changes      applied: typo fixes, appended expansions and appended spelling variants
  suggestions  NOT applied (for a later "did you mean" show-back): uncertain typos, typos whose best match is not a
               domain term, and ambiguous abbreviations

Typo rule. A suspected typo is applied only when ALL hold:
  1. the token (and every simple de-inflected form of it) is absent from the whole knowledge-base vocabulary;
  2. its unique best match is a protected domain term (vocab.json 'domain_terms');
  3. optimal-string-alignment distance 1 (2 only for tokens of >= 9 letters);
  4. exactly one vocabulary word is at that best distance.
Never changed: protected technical terms (protected_terms.json), protected glossary names, numbers and tokens with
digits or '=' (2017, F15, D=30, 10D), acronyms (2+ capitals), words shorter than MIN_LEN.
Expansions (glossary abbreviations and phrases) and UK/US variants (variants.json) are append-only; a variant is
appended only when the user's form is absent from the knowledge base and the other form is present. Ambiguous
abbreviations (ambiguous.json) are suggestions only. normalise(normalise(q).augmented) adds nothing.
"""

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from pathlib import Path

VERSION = 'v2.4-normalise-0.2'
HERE = Path(__file__).resolve().parent
MIN_LEN = 5
LONG_LEN = 9
PART = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9'\-/=.+]*[A-Za-z0-9]|[A-Za-z0-9]")
VOWELS = set('aeiou')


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


def _deletes(w, n):
    out, frontier = {w}, {w}
    for _ in range(n):
        frontier = {x[:i] + x[i + 1:] for x in frontier for i in range(len(x))}
        out |= frontier
    return out


@lru_cache(maxsize=2)
def _resources(verified_only):
    g = _load('glossary.json')
    use = lambda st: st != 'rejected' and (not verified_only or st == 'verified')
    entries = [e for e in g['entries'] if use(e['status'])]
    v = _load('vocab.json')
    vocab, domain = set(v['words']), set(v['domain_terms'])
    protect = {e['from'].lower() for e in g['entries'] if e['rule'] == 'protect' and e['status'] != 'rejected'}
    protect |= {w for grp in _load('protected_terms.json')['groups'].values() for w in grp}
    ambiguous = {e['abbr']: e for e in _load('ambiguous.json')['entries']}
    abbrev = [e for e in entries if e['rule'] == 'abbreviation' and e['from'] not in ambiguous]
    phrases = sorted((e for e in entries if e['rule'] == 'phrase'), key=lambda e: -len(e['from']))
    variants, variant_forms = {}, set()
    for p in _load('variants.json')['pairs']:
        variant_forms |= {p['uk'], p['us']}            # every listed form is a known word (never typo-corrected)
        if use(p['status']):
            variants[p['uk']], variants[p['us']] = p['us'], p['uk']
    idx1, idx2 = {}, {}
    for w in vocab:
        if len(w) >= MIN_LEN - 1:
            for d in _deletes(w, 1):
                idx1.setdefault(d, []).append(w)
        if len(w) >= LONG_LEN - 2:
            for d in _deletes(w, 2):
                idx2.setdefault(d, []).append(w)
    kb_vocab = set(vocab)                              # knowledge-base words only (before adding variant forms)
    vocab |= variant_forms
    return {'kb_vocab': kb_vocab, 'vocab': vocab, 'domain': domain, 'protect': protect, 'ambiguous': ambiguous, 'abbrev': abbrev,
            'phrases': phrases, 'variants': variants, 'idx1': idx1, 'idx2': idx2}


def _osa(a, b):
    """Optimal string alignment distance (Levenshtein + adjacent transposition)."""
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


def base_forms(w):
    """Simple de-inflected forms: -s, -es, -ed, -ing, -ly, -ies/-ied -> -y, doubled consonant, silent e restored, and
    common Latin/Greek plurals (-a -> -um/-on, -ae -> -a, -i -> -us, -ices -> -ix/-ex, -es -> -is)."""
    out = {w}
    for suf in ('s', 'es', 'ed', 'ing', 'ly', 'd'):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            stem = w[:-len(suf)]
            out.add(stem)
            if suf in ('ed', 'ing'):
                out.add(stem + 'e')                                     # judged -> judge, making -> make
                if len(stem) >= 2 and stem[-1] == stem[-2] and stem[-1] not in VOWELS:
                    out.add(stem[:-1])                                  # stopped -> stop
    for suf in ('ies', 'ied'):
        if w.endswith(suf) and len(w) > 4:
            out.add(w[:-3] + 'y')
    for plural, singular in (('ices', 'ix'), ('ices', 'ex'), ('ae', 'a'), ('a', 'um'), ('i', 'us'), ('es', 'is'), ('a', 'on')):
        if w.endswith(plural) and len(w) - len(plural) >= 3:            # Latin / Greek plurals: curricula -> curriculum
            out.add(w[:-len(plural)] + singular)
    return out


def known(w, res):
    return any(b in res['vocab'] for b in base_forms(w))


def _typo(word, res):
    """None: not a suspected typo. Otherwise ('apply', replacement, confidence) or ('suggest', suggestion, candidates)."""
    w = word.lower()
    if (len(w) < MIN_LEN or not w.isalpha() or (word.isupper() and len(word) >= 2) or w in res['protect']
            or known(w, res)):
        return None
    maxd = 2 if len(w) >= LONG_LEN else 1
    idx = res['idx2'] if maxd == 2 else res['idx1']
    cands = set()
    for d in _deletes(w, maxd):
        cands.update(idx.get(d, ()))
    scored = sorted((_osa(w, c), c) for c in cands if abs(len(c) - len(w)) <= maxd)
    scored = [(dist, c) for dist, c in scored if dist <= maxd]
    if not scored:
        return None                                                     # unknown word, nothing close: leave it
    best = scored[0][0]
    top = [c for dist, c in scored if dist == best]
    if len(top) == 1 and top[0] in res['domain']:
        return ('apply', top[0], 1.0 if best == 1 else 0.8)
    return ('suggest', top[0] if len(top) == 1 else None, top[:5])


def _present(term, low):
    return re.search(r'(?<![a-z0-9])' + re.escape(term.lower()) + r'(?![a-z0-9])', low) is not None


def normalise(query, verified_only=False):
    res = _resources(bool(verified_only))
    original = str(query)
    changes, suggestions, out, last = [], [], [], 0
    for m in TOKEN.finditer(original):
        tok = m.group(0)
        if any(ch.isdigit() for ch in tok) or '=' in tok:
            continue                                                    # numbers, F15, D=30, 10D: protected
        if tok in res['ambiguous']:
            e = res['ambiguous'][tok]
            suggestions.append({'token': tok, 'suggestion': e['readings'], 'rule': 'ambiguous_abbreviation',
                                'reason': e['why']})
            continue
        for p in PART.finditer(tok):
            part = p.group(0)
            r = _typo(part, res)
            if r is None:
                continue
            if r[0] == 'apply':
                start, end = m.start() + p.start(), m.start() + p.end()
                out.append(original[last:start])
                out.append(r[1] if not part[0].isupper() else r[1].capitalize())
                last = end
                changes.append({'token': part, 'replacement': r[1], 'rule': 'typo', 'confidence': r[2]})
            else:
                suggestions.append({'token': part, 'suggestion': r[1], 'rule': 'typo',
                                    'reason': 'best match not a protected domain term' if r[1] else
                                              f'tie between {len(r[2])} candidates', 'candidates': r[2]})
    fixed = ''.join(out) + original[last:]
    appended = []
    for _ in range(3):                                 # expansions of appended text too (fixed point, idempotence)
        added = False
        for e in res['abbrev'] + res['phrases']:
            text = fixed + (' ' + ' '.join(appended) if appended else '')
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
        text = fixed + (' ' + ' '.join(appended) if appended else '')
        low = text.lower()
        for w in sorted({t.lower() for t in PART.findall(text)}):
            other = res['variants'].get(w)
            # append the other spelling only when it helps matching: the user's form is not in the knowledge base
            # and the other form is (in practice UK -> US); both forms are kept
            if other and w not in res['kb_vocab'] and other in res['kb_vocab'] and not _present(other, low):
                appended.append(other)
                low += ' ' + other
                changes.append({'token': w, 'replacement': other, 'rule': 'variant', 'confidence': 1.0})
                added = True
        if not added:
            break
    augmented = fixed + (' ' + ' '.join(appended) if appended else '')
    return Normalised(original=original, augmented=augmented, changes=changes, suggestions=suggestions, version=VERSION)


RULE_FILES = ('core.py', '__init__.py', 'vocab.json', 'variants.json', 'protected_terms.json', 'ambiguous.json', 'glossary.json')


def rule_sha256():
    return {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest() for f in RULE_FILES}


def glossary_sha256():
    return hashlib.sha256((HERE / 'glossary.json').read_bytes()).hexdigest()
