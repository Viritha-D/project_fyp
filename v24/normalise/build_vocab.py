"""
Build v24/normalise/vocab.json: the words the typo rule treats as known (never changed; candidates for corrections).
Standard library only. Reads repository vocabulary only; never opens the development or test query files.

Sources:
- family names (families_v5.json), entity canonical names and benchmark-name aliases (problem_entities_enriched_v2.json)
- knowledge-base fields of papers_master_with_matching_text_v2.csv: Benchmark_Name, Dataset_Name, Problem_Context,
  Landscape_Characteristics, Modality, Separability, Algorithm_Name, Performance_Metric, Environment, Target_Landscape,
  Evaluation_Dataset, Industry (all words), and matching_text (Step 1b: every word, MIN_FREQ = 1, i.e. the whole
  knowledge-base vocabulary)
- Step 1b: every word of the knowledge-base prose as well: entity_notes_v2.json, family_notes_v5.json, all string
  values of problem_entities_enriched_v2.json and families_v5.json, and every column of the master CSV
Step 1b also writes 'domain_terms': words of >= 5 letters, not in COMMON_ENGLISH, that occur in Benchmark_Name,
Dataset_Name, Algorithm_Name, Landscape_Characteristics, Modality or Separability, in family names, in entity canonical
names / aliases, or in the glossary (protected names and expansion targets). Only these can be targets of an applied
typo fix (v24/STEP1B_CRITERIA.md).
- paper titles (paper_index.csv)
- glossary terms (from / to of every entry)
- COMMON_ENGLISH below: a curated list of everyday English words (general knowledge), so ordinary words are not
  "corrected" towards domain words.

Usage: python v24/normalise/build_vocab.py
"""

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / 'vocab.json'
MIN_FREQ = 1
DOMAIN_FIELDS = ['Benchmark_Name', 'Dataset_Name', 'Algorithm_Name', 'Landscape_Characteristics', 'Modality', 'Separability']
WORD = re.compile(r"[a-z][a-z'\-]*[a-z]|[a-z]")
FIELDS = ['Benchmark_Name', 'Dataset_Name', 'Problem_Context', 'Landscape_Characteristics', 'Modality', 'Separability',
          'Algorithm_Name', 'Performance_Metric', 'Environment', 'Target_Landscape', 'Evaluation_Dataset', 'Industry']

COMMON_ENGLISH = """
a about above across actually after again against all almost along already also although always am among an and
another any anyone anything are around as ask asked at available away back bad based basically be because been
before being below best better between big both bring but by can cannot case cases change changed changes check
choose chosen come compare compared comparing could current currently data day decide different do does doing done
down during each easy either else end enough even every everyone everything example examples exist exists fast few
find finding first fit for found from get gets getting give given go goes going good got great had hard has have
having help here high how however i idea if important in instead into is it its itself just keep kind know known large
last least less let like likely little long look looking lot lots low made main make makes making many may maybe me
mean means might mine more most mostly much must my need needed needs never new next nice no none not nothing now
number of off often old on once one only or other others our out over own paper papers part people per perhaps
pick place plan please point possible pretty probably problem problems quick quite rather real really recent right
same say see seem seems set several should show shown similar simple since size small so some someone something
sometimes sort start still stuff such suggest suggestions sure take test tested testing tests than that the their them
then there these they thing things think this those though three through time times to together too tried true try
trying two type types under until up us use used useful uses using usually very want wanted wants was way ways we well
went were what when where whether which while who whole why will with within without work works would year years yes
yet you your standard newest latest fair fairly compare against looking recommend recommendation recommended benchmark
benchmarks suite suites function functions problem instance instances set sets dataset datasets algorithm algorithms
method methods optimisation optimization optimise optimize optimiser optimizer evolutionary evolution genetic variant
variants paper papers literature community common commonly popular widely typical typically classic classical
"""


def words(text):
    return WORD.findall(str(text).lower())


def walk(o, out):
    if isinstance(o, str):
        out.update(words(o))
    elif isinstance(o, dict):
        for v in o.values():
            walk(v, out)
    elif isinstance(o, list):
        for v in o:
            walk(v, out)


def main():
    vocab, domain = Counter(), set()
    for f in json.loads((ROOT / 'families_v5.json').read_text(encoding='utf-8')):
        vocab.update(words(f['family_name']))
        domain.update(words(f['family_name']))
    for e in json.loads((ROOT / 'problem_entities_enriched_v2.json').read_text(encoding='utf-8')):
        vocab.update(words(e.get('canonical_name', '')))
        domain.update(words(e.get('canonical_name', '')))
        for a in (e.get('aliases') or {}).get('benchmark_names', []) or []:
            vocab.update(words(a))
            domain.update(words(a))
    mt = Counter()
    with open(ROOT / 'papers_master_with_matching_text_v2.csv', encoding='utf-8', newline='') as fh:
        for r in csv.DictReader(fh):
            for v in r.values():                       # Step 1b: every column (whole knowledge-base vocabulary)
                vocab.update(words(v))
            for k in DOMAIN_FIELDS:
                domain.update(words(r.get(k, '')))
            mt.update(words(r.get('matching_text', '')))
    vocab.update({w: c for w, c in mt.items() if c >= MIN_FREQ})
    for f in ('entity_notes_v2.json', 'family_notes_v5.json', 'problem_entities_enriched_v2.json', 'families_v5.json'):
        walk(json.loads((ROOT / f).read_text(encoding='utf-8')), vocab)
    with open(ROOT / 'paper_index.csv', encoding='utf-8', newline='') as fh:
        rd = csv.DictReader(fh)
        tcol = next((c for c in rd.fieldnames if 'title' in c.lower()), None)
        for r in rd:
            if tcol:
                vocab.update(words(r[tcol]))
    g = json.loads((Path(__file__).resolve().parent / 'glossary.json').read_text(encoding='utf-8'))
    for e in g['entries']:
        vocab.update(words(e['from']))
        vocab.update(words(e['to'] or ''))
        if e['rule'] == 'protect':
            domain.update(words(e['from']))
        domain.update(words(e['to'] or ''))
    vocab.update(words(COMMON_ENGLISH))
    vocab = {w: c for w, c in vocab.items() if len(w) >= 2 and not any(ch.isdigit() for ch in w)}
    common = set(words(COMMON_ENGLISH))
    domain = sorted(w for w in domain if w in vocab and len(w) >= 5 and w.isalpha() and w not in common)
    OUT.write_text(json.dumps({'about': 'Typo-rule vocabulary (word -> count over its sources); built by build_vocab.py from '
                                        'repository vocabulary only (no development or test queries).',
                               'min_freq_matching_text': MIN_FREQ, 'n_words': len(vocab), 'n_domain_terms': len(domain),
                               'domain_terms': domain, 'words': dict(sorted(vocab.items()))}, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'vocab.json: {len(vocab)} words, {len(domain)} domain terms, {OUT.stat().st_size / 1e6:.2f} MB')


if __name__ == '__main__':
    sys.exit(main())
