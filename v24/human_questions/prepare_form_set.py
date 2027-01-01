"""
Prepare the collected form responses (Google Form CSV export) for the human-question set. Standard library only.
It NEVER calls the recommender, a model or the network, and it contains no data: it reads the CSV given on the
command line and writes to an output folder given on the command line (keep that folder outside the repository).

Steps, in order:
  1. Read every response. raw_responses.json keeps each response exactly as exported; raw_responses.csv is a byte copy.
  2. Drop the form's test submission (contributor code "TEST").
  3. Normalise the contributor code to "C" plus its two leading digits, upper case (a lower-case "c01" or a code with
     form links pasted after it). Every changed code is logged with the reason.
  4. Remove duplicates ONLY, with clean_questions.clean() given an empty benchmark-name set: exact duplicates and
     near duplicates at its default threshold (Jaccard >= 0.8). The earlier submission is kept. The benchmark-name and
     short-question filters are NOT applied; what they would remove is counted in report.json.
  5. Give each remaining question an opaque ID (Q001, Q002, ... in submission order).

Outputs in the output folder (refuses a folder that already holds files):
  raw_responses.json, raw_responses.csv, code_normalisation_log.json, removals.json,
  cleaned_questions.json   [{question_id, question}]
  private_mapping.json     [{question_id, contributor_code, timestamp, kind, benchmarks_suggested, how_sure, source, raw_row}]
  report.json              counts only
Optional --questions-v1 PATH also writes [{question_id, question, kind}] (no contributor or confidence fields).

Usage: python v24/human_questions/prepare_form_set.py responses.csv OUT_DIR [--questions-v1 questions_v1.json]
"""

import argparse
import csv
import hashlib
import json
import re
import shutil
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clean_questions as cq  # noqa: E402

COLS = {'Contributor code': 'code', 'Your question': 'question', 'Kind of question': 'kind',
        'Benchmarks or test problems I would use': 'benchmarks', 'How sure I am': 'sure',
        'Where my answer comes from': 'source'}
TEST_CODE = 'TEST'


def parse_time(stamp):
    return datetime.strptime(re.sub(r'\s*GMT[+-]\d{1,2}:\d{2}$', '', stamp), '%Y/%m/%d %I:%M:%S %p')


def normalise_code(code):
    m = re.match(r'^\s*[cC](\d{2})', code)
    if not m:
        raise ValueError(f'contributor code not of the form C plus two digits: {code!r}')
    return 'C' + m.group(1)


def read_responses(csv_path):
    with open(csv_path, encoding='utf-8', newline='') as fh:
        return list(csv.DictReader(fh))


def prepare(raw):
    """raw: list of CSV rows (dicts keyed by the form's column names), in file order."""
    times = [parse_time(r['Timestamp']) for r in raw]
    if times != sorted(times):
        raise ValueError('responses are not in submission order')
    dropped, codelog, rows = [], [], []
    for i, r in enumerate(raw, 1):
        c0 = r['Contributor code']
        if c0.strip() == TEST_CODE:
            dropped.append({'row': i, 'code': c0, 'reason': 'TEST row (form test submission)'})
            continue
        c = normalise_code(c0)
        if c != c0:
            codelog.append({'row': i, 'timestamp': r['Timestamp'], 'was': c0, 'now': c,
                            'why': 'pasted form links after the code' if 'http' in c0 else 'lower-case c'})
        rows.append({'_row': i, '_ts': r['Timestamp'], **{v: r[k] for k, v in COLS.items()}, 'code': c})

    names = cq.benchmark_names()
    would_name = [r['_row'] for r in rows if cq.find_name(cq.norm(r['question']), names)]
    short_kept = [r['_row'] for r in rows if len(r['question'].split()) < cq.MIN_WORDS]
    if short_kept:
        raise ValueError(f'questions under {cq.MIN_WORDS} words after the TEST drop (rows {short_kept}); '
                         'the duplicate-only pass below would remove them as too short')

    kept, removed = cq.clean([{f: r[f] for f in cq.FIELDS} for r in rows], set())    # empty name set: duplicates only
    if any(x['reason'] not in ('exact duplicate', 'near duplicate') for x in removed):
        raise ValueError(f'unexpected removal reason: {removed}')
    # attach row numbers with the same module functions, then check the result equals clean()
    seen, out_rows, rem_rows = [], [], []
    for r in rows:
        qn, tk = cq.norm(r['question']), cq.tokens(r['question'])
        ex = next((s for s in seen if s[1] == qn), None)
        near = None if ex else next((s for s in seen if cq.jaccard(s[2], tk) >= cq.NEAR_DUP), None)
        if ex or near:
            s = ex or near
            rem_rows.append({'row': r['_row'], 'timestamp': r['_ts'], 'code': r['code'],
                             'reason': 'exact duplicate' if ex else 'near duplicate',
                             'kept_row': s[0]['_row'], 'kept_timestamp': s[0]['_ts'], 'kept_code': s[0]['code'],
                             'jaccard': round(cq.jaccard(s[2], tk), 3), 'same_kind': s[0]['kind'] == r['kind']})
            continue
        seen.append((r, qn, tk))
        out_rows.append(r)
    assert [{f: r[f] for f in cq.FIELDS} for r in out_rows] == kept
    assert [x['reason'] for x in rem_rows] == [x['reason'] for x in removed]

    cleaned, mapping = [], []
    for i, r in enumerate(out_rows, 1):
        qid = f'Q{i:03d}'
        cleaned.append({'question_id': qid, 'question': r['question']})
        mapping.append({'question_id': qid, 'contributor_code': r['code'], 'timestamp': r['_ts'], 'kind': r['kind'],
                        'benchmarks_suggested': r['benchmarks'], 'how_sure': r['sure'], 'source': r['source'],
                        'raw_row': r['_row']})
    before = Counter(r['code'] for r in rows)
    after = Counter(m['contributor_code'] for m in mapping)
    report = {'responses_in': len(raw), 'test_rows_dropped': len(dropped), 'duplicates_removed': len(rem_rows),
              'questions_out': len(cleaned), 'contributors': len(after),
              'first_submission': raw[0]['Timestamp'] if raw else None,
              'last_submission': raw[-1]['Timestamp'] if raw else None,
              'per_contributor_before_dedup': dict(sorted(before.items())),
              'per_contributor_after': dict(sorted(after.items())),
              'by_kind_after': dict(Counter(m['kind'] for m in mapping)),
              'by_kind_before_dedup': dict(Counter(r['kind'] for r in rows)),
              'name_filter_would_remove': len(would_name), 'short_filter_would_remove_after_test_drop': len(short_kept),
              'status': 'unlabelled, unlocked, unused; no system output'}
    return {'cleaned': cleaned, 'mapping': mapping, 'removals': dropped + rem_rows, 'codelog': codelog,
            'report': report}


def questions_v1(cleaned, mapping):
    kind = {m['question_id']: m['kind'] for m in mapping}
    return [{'question_id': c['question_id'], 'question': c['question'], 'kind': kind[c['question_id']]} for c in cleaned]


def _dump(path, obj):
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(obj, fh, indent=1, ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('csv')
    ap.add_argument('out_dir')
    ap.add_argument('--questions-v1', help='also write [{question_id, question, kind}] to this path')
    a = ap.parse_args()
    out = Path(a.out_dir)
    if out.exists() and any(out.iterdir()):
        sys.exit(f'refusing to write into a folder that already holds files: {out}')
    if a.questions_v1 and Path(a.questions_v1).exists():
        sys.exit(f'refusing to overwrite {a.questions_v1}')
    out.mkdir(parents=True, exist_ok=True)
    raw = read_responses(a.csv)
    res = prepare(raw)
    res['report'] = {'source_csv_sha256': hashlib.sha256(Path(a.csv).read_bytes()).hexdigest(), **res['report']}
    _dump(out / 'raw_responses.json', raw)
    shutil.copyfile(a.csv, out / 'raw_responses.csv')
    _dump(out / 'cleaned_questions.json', res['cleaned'])
    _dump(out / 'private_mapping.json', res['mapping'])
    _dump(out / 'removals.json', res['removals'])
    _dump(out / 'code_normalisation_log.json', res['codelog'])
    _dump(out / 'report.json', res['report'])
    if a.questions_v1:
        with open(a.questions_v1, 'w', encoding='utf-8') as fh:
            fh.write(json.dumps(questions_v1(res['cleaned'], res['mapping']), indent=1, ensure_ascii=False) + '\n')
    r = res['report']
    print(f"{r['responses_in']} responses in, {r['test_rows_dropped']} TEST dropped, "
          f"{r['duplicates_removed']} duplicates removed, {r['questions_out']} questions out")
    return 0


if __name__ == '__main__':
    sys.exit(main())
