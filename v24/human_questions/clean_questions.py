"""
Clean a collected set of human-written questions (v24/human_questions/README.md). Standard library only. It NEVER calls
the recommender, a model or the network; it only reads repository name lists and the input file.

Input: a JSON list of {code, question, kind, benchmarks, sure, source}. Rows are processed in input order. The first
rule that applies removes a row, and its reason is logged:
  1. malformed     a field is missing, or the question is empty
  2. too short     fewer than MIN_WORDS (8) whitespace-separated words
  3. names benchmark  the question contains a benchmark family or alias name from the repository (whole-word match on
                   lower-cased alphanumeric tokens). Which names count:
                     - multi-word names, unless every word is generic (GENERIC below);
                     - single-word names only if they contain a digit (cec2017, berlin52), were an all-capitals acronym of
                       at least 3 letters in the repository (ZDT, BBOB), or are a protected benchmark-function name from
                       v24/normalise/glossary.json (rastrigin, ackley, ...). An all-capitals word counts as an
                       acronym only if the repository never writes it in lower or mixed case (so CAR ~ car does not).
                   Many single-word names are ordinary words (ball, car, birds), so they do not count. Names listed in
                   --keep-names (one per line) never count, nor do names that differ from one only by generic words
                   ('rastrigin function' for 'rastrigin'): that is the human override after reviewing the log.
  4. exact duplicate   same normalised text (lower-case alphanumeric tokens joined by spaces) as an earlier kept row
  5. near duplicate    Jaccard similarity of normalised token sets >= NEAR_DUP (0.8) with an earlier kept row
Outputs: the cleaned list (same fields) and a removal log [{code, reason, detail}].

Usage: python v24/human_questions/clean_questions.py responses.json cleaned.json removals.json [--keep-names names.txt]
"""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIELDS = ('code', 'question', 'kind', 'benchmarks', 'sure', 'source')
MIN_WORDS, NEAR_DUP = 8, 0.8
GENERIC = {'a', 'an', 'the', 'of', 'for', 'and', 'or', 'in', 'on', 'with', 'to', 'problem', 'problems', 'benchmark',
           'benchmarks', 'function', 'functions', 'suite', 'suites', 'set', 'sets', 'test', 'tests', 'instance',
           'instances', 'dataset', 'datasets', 'data', 'task', 'tasks', 'optimization', 'optimisation', 'library',
           'collection', 'real', 'world', 'case', 'study', 'model', 'models', 'network', 'networks', 'game', 'games'}


def tokens(text):
    return re.findall(r'[a-z0-9]+', str(text).lower())


def norm(text):
    return ' '.join(tokens(text))


def jaccard(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if a | b else 1.0


def benchmark_names(root=ROOT, keep=()):
    """Normalised names that count as naming a benchmark (rules in the module docstring)."""
    raw = [f['family_name'] for f in json.loads((root / 'families_v5.json').read_text(encoding='utf-8'))]
    for e in json.loads((root / 'problem_entities_enriched_v2.json').read_text(encoding='utf-8')):
        raw += (e.get('aliases') or {}).get('benchmark_names') or []
    protect = {e['from'].lower() for e in json.loads((root / 'v24/normalise/glossary.json').read_text(encoding='utf-8'))['entries']
               if e['rule'] == 'protect'}
    keep = {norm(k) for k in keep}
    not_caps = {w.lower() for n in raw for w in re.findall(r'[A-Za-z0-9]+', n) if not w.isupper()}
    names = set()
    for n in raw:
        t = tokens(n)
        if not t:
            continue
        key = ' '.join(t)
        if len(t) > 1:
            ok = not all(w in GENERIC for w in t)
        else:
            w = t[0]
            acronym = w not in not_caps and any(len(p) >= 3 and p.isalpha() and p.isupper() for p in re.findall(r'[A-Za-z0-9]+', n))
            ok = (any(c.isdigit() for c in w) and len(w) >= 4) or acronym or w in protect
        core = ' '.join(w for w in t if w not in GENERIC)          # 'rastrigin function' -> 'rastrigin'
        if ok and key not in keep and core not in keep:
            names.add(key)
    return names


def find_name(question_norm, names):
    padded = f' {question_norm} '
    hits = [n for n in names if f' {n} ' in padded]
    return max(hits, key=len) if hits else None


def clean(rows, names):
    kept, removed, seen = [], [], []
    for r in rows:
        code = r.get('code') if isinstance(r, dict) else None
        if not isinstance(r, dict) or any(f not in r for f in FIELDS) or not str(r.get('question', '')).strip():
            removed.append({'code': code, 'reason': 'malformed', 'detail': 'missing field or empty question'})
            continue
        q = str(r['question'])
        if len(q.split()) < MIN_WORDS:
            removed.append({'code': code, 'reason': 'too short', 'detail': f'{len(q.split())} words < {MIN_WORDS}'})
            continue
        qn = norm(q)
        hit = find_name(qn, names)
        if hit:
            removed.append({'code': code, 'reason': 'names benchmark', 'detail': hit})
            continue
        dup = next((s for s in seen if s[1] == qn), None)
        if dup:
            removed.append({'code': code, 'reason': 'exact duplicate', 'detail': f'same as {dup[0]}'})
            continue
        near = next((s for s in seen if jaccard(s[2], tokens(q)) >= NEAR_DUP), None)
        if near:
            removed.append({'code': code, 'reason': 'near duplicate',
                            'detail': f'Jaccard {jaccard(near[2], tokens(q)):.2f} >= {NEAR_DUP} with {near[0]}'})
            continue
        seen.append((code, qn, tokens(q)))
        kept.append({f: r[f] for f in FIELDS})
    return kept, removed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('input')
    ap.add_argument('cleaned')
    ap.add_argument('removals')
    ap.add_argument('--keep-names', help='file with names (one per line) that must NOT count as benchmark names')
    a = ap.parse_args()
    for out in (a.cleaned, a.removals):
        if Path(out).exists():
            sys.exit(f'refusing to overwrite {out}')
    keep = Path(a.keep_names).read_text(encoding='utf-8').splitlines() if a.keep_names else ()
    rows = json.loads(Path(a.input).read_text(encoding='utf-8'))
    kept, removed = clean(rows, benchmark_names(keep=keep))
    Path(a.cleaned).write_text(json.dumps(kept, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    Path(a.removals).write_text(json.dumps(removed, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'{len(rows)} in, {len(kept)} kept, {len(removed)} removed')
    return 0


if __name__ == '__main__':
    sys.exit(main())
