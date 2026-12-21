"""
v2.4 query normalisation (Step 1): deterministic, standard library only, append-only for expansions.

normalise(query, verified_only=False) -> Normalised(original, augmented, changes, version)

Rules (glossary in glossary.json, vocabulary in vocab.json):
1. typo: an unknown lowercase word of at least MIN_LEN letters is replaced only by a single, clearly closest vocabulary
   word: optimal-string-alignment distance 1 (or 2 for words of at least LONG_LEN letters), ties left unchanged and
   logged as 'uncertain'. Never changed: vocabulary words, protected glossary terms, numbers and tokens with digits
   (2017, F15, D=30, 10D), acronyms (2+ capitals), words shorter than MIN_LEN, tokens with '-', '/', '=' or digits.
2. abbreviation: append the full term (exact-case match for short ambiguous ones, e.g. GA, DE; any case otherwise).
3. phrase: everyday wording -> technical term, appended.
Appended terms are added once, only if not already present, so normalise(normalise(q).augmented) adds nothing.
"""

import json
import re
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from pathlib import Path

VERSION = 'v2.4-normalise-0.1'
HERE = Path(__file__).resolve().parent
MIN_LEN = 5
LONG_LEN = 8
PART = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9'\-/=.+]*[A-Za-z0-9]|[A-Za-z0-9]")


@dataclass
class Normalised:
    original: str
    augmented: str
    changes: list = field(default_factory=list)
    version: str = VERSION

    def to_dict(self):
        return asdict(self)


# ------------------------------------------------------------------------------------------------- resources
@lru_cache(maxsize=2)
def _resources(verified_only):
    g = json.loads((HERE / 'glossary.json').read_text(encoding='utf-8'))
    entries = [e for e in g['entries'] if e['status'] != 'rejected' and (not verified_only or e['status'] == 'verified')]
    vocab = set(json.loads((HERE / 'vocab.json').read_text(encoding='utf-8'))['words'])
    protect = {e['from'].lower() for e in g['entries'] if e['rule'] == 'protect' and e['status'] != 'rejected'}
    abbrev = [e for e in entries if e['rule'] == 'abbreviation']
    phrases = sorted((e for e in entries if e['rule'] == 'phrase'), key=lambda e: -len(e['from']))
    deletes = {}
    for w in vocab:
        if len(w) >= MIN_LEN - 2:
            for d in _deletes(w, 2):
                deletes.setdefault(d, set()).add(w)
    return {'vocab': vocab, 'protect': protect, 'abbrev': abbrev, 'phrases': phrases, 'deletes': deletes,
            'glossary_sha256': _sha256(HERE / 'glossary.json')}


def _sha256(p):
    import hashlib
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _deletes(w, n):
    out, frontier = {w}, {w}
    for _ in range(n):
        frontier = {x[:i] + x[i + 1:] for x in frontier for i in range(len(x))}
        out |= frontier
    return out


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


# ------------------------------------------------------------------------------------------------- rules
def _typo_candidate(word, res):
    """(replacement, confidence) for a confident fix, ('', 0.0) if tied/uncertain, None if not a typo candidate."""
    w = word.lower()
    if (len(w) < MIN_LEN or not w.isalpha() or word.isupper() and len(word) >= 2 or w in res['vocab']
            or w in res['protect']):
        return None
    maxd = 2 if len(w) >= LONG_LEN else 1
    cands = set()
    for d in _deletes(w, maxd):
        cands |= res['deletes'].get(d, set())
    scored = sorted((_osa(w, c), c) for c in cands if abs(len(c) - len(w)) <= maxd)
    scored = [(dist, c) for dist, c in scored if dist <= maxd]
    if not scored:
        return ('', 0.0)
    best = scored[0][0]
    top = [c for dist, c in scored if dist == best]
    if len(top) != 1:
        return ('', 0.0)
    return (top[0], 1.0 if best == 1 else 0.8)


def _present(term, low):
    return re.search(r'(?<![a-z0-9])' + re.escape(term.lower()) + r'(?![a-z0-9])', low) is not None


def normalise(query, verified_only=False):
    res = _resources(bool(verified_only))
    original = str(query)
    changes, out, last = [], [], 0
    for m in TOKEN.finditer(original):
        tok = m.group(0)
        if any(ch.isdigit() for ch in tok) or '=' in tok:
            continue                                    # numbers, F15, D=30, 10D, CEC2017: protected
        for p in PART.finditer(tok):                    # whole word, or each part of a hyphen/slash compound
            part = p.group(0)
            r = _typo_candidate(part, res)
            if r is None:
                continue
            rep, conf = r
            start, end = m.start() + p.start(), m.start() + p.end()
            if rep:
                out.append(original[last:start])
                out.append(rep if not part[0].isupper() else rep.capitalize())
                last = end
                changes.append({'token': part, 'replacement': rep, 'rule': 'typo', 'confidence': conf})
            else:
                changes.append({'token': part, 'replacement': None, 'rule': 'uncertain', 'confidence': 0.0})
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
        if not added:
            break
    augmented = fixed + (' ' + ' '.join(appended) if appended else '')
    return Normalised(original=original, augmented=augmented, changes=changes, version=VERSION)


def glossary_sha256():
    return _sha256(HERE / 'glossary.json')
