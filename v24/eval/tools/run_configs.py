"""
Produce ranked family lists per question for C0, C1 and C2, and formula results for the formula module (F), as
defined in v24/eval/EVAL_PLAN.md section 5. The ranking function, the text transforms, the LLM client and the formula
function are plug-ins, so everything can be tested with stubs.

  C0  recommend_v23(query, k=5), no v24 module
  C1  C0 on normalise(query).augmented (glossary normaliser, default mode: verified rows only)
  C2  C0 on understand(query).retrieval_text; a failure (status not "understood", or any exception) is recorded as a
      fallback event and the question is scored with the C0 result (intention to treat)
  F   ela.analyse(formula, lower, upper) for every formula (formulas are not split; run once)

Guards, enforced in code:
  (a) the development set runs freely;
  (b) the sealed set (and F) runs only if --frozen names a frozen-config file whose recorded hash matches the current
      module files and settings, and only if the runs file (default v24/eval/sealed_runs.json) does not already list a
      completed run of that configuration; the runs file is written after the run (a crash is logged there and does
      not block a rerun with unchanged settings);
  (c) while running, any write inside the repository other than the output path and the runs file is refused (an
      audit hook), so nothing can be written to selflearn/store; test-query and other excluded files cannot be opened;
  (d) the LLM key is read only from the environment variable EVOLVE_LLM_KEY and is never printed, logged or written;
  (e) network: C0, C1 and F refuse every connection; C2 may connect only to its LLM host.

Usage:
  python v24/eval/tools/run_configs.py freeze --config C1 --out frozen_C1.json
  python v24/eval/tools/run_configs.py run --config C1 --set development --questions q_all.json --split split.json \
      --out preds_C1_dev.json
  python v24/eval/tools/run_configs.py run --config C1 --set sealed --questions q_all.json --split split.json \
      --frozen frozen_C1.json --out preds_C1_sealed.json
  python v24/eval/tools/run_configs.py run --config F --formulas f_all.json --frozen frozen_F.json --out preds_F.json
Run with HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 (models load from the local cache).
"""
import argparse
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

ROOT = C.ROOT
CONFIGS = ('C0', 'C1', 'C2', 'F')
TEXT_CONFIGS = ('C0', 'C1', 'C2')
DEFAULT_RUNS = ROOT / 'v24/eval/sealed_runs.json'
KEY_ENV = 'EVOLVE_LLM_KEY'
EXCLUDED = re.compile(r'queries_t[1-5]|scored_queries_final|queries_v2\.csv|queries_auto|results_v21_seed|'
                      r'candidates_v21_seed|results_v22_seed|questions_v1\.json|evolve_questions|human_quer')
NORMALISE_FILES = [f'v24/normalise/{f}' for f in ('__init__.py', 'core.py', 'glossary.json', 'variants.json',
                                                  'ambiguous.json')]
UNDERSTAND_FILES = [f'v24/understand/{f}' for f in ('__init__.py', 'core.py', 'schema.py', 'prompt.py', 'clients.py')]
ELA_FILES = [f'v24/ela/{f}' for f in ('__init__.py', 'formula.py', 'ela.py', 'functions.py', 'reference_features.json')]


# ---------------------------------------------------------------------------------------------- frozen config
def frozen_v23_files():
    hf = 'retrieval_v2/evaluation/FROZEN_HASHES_v23.txt'
    files = [line.split(None, 1)[1].strip() for line in (ROOT / hf).read_text(encoding='utf-8').splitlines()
             if line.strip() and not line.startswith('#')]
    return sorted(set(files + [hf]))


def config_files(name):
    if name == 'F':
        return ELA_FILES
    files = frozen_v23_files()
    if name == 'C1':
        files += NORMALISE_FILES
    if name == 'C2':
        files += NORMALISE_FILES + UNDERSTAND_FILES
    return files


def config_settings(name):
    if name == 'F':
        return {'module': 'v24/ela/ela.py analyse(formula, lower, upper)', 'top': 3,
                'blank_bounds': 'module default box'}
    s = {'ranker': 'retrieval_v2/recommend_v23.py recommend_v23(query, k=5)', 'k': 5}
    if name == 'C1':
        s['transform'] = 'v24/normalise normalise(query).augmented, default mode (verified rows only)'
    if name == 'C2':
        s.update(transform='v24/understand understand(query, client).retrieval_text',
                 provider=os.environ.get('EVOLVE_LLM_PROVIDER', ''), model=os.environ.get('EVOLVE_LLM_MODEL', ''),
                 base_url=os.environ.get('EVOLVE_LLM_BASE_URL', ''), key_source=f'environment variable {KEY_ENV}',
                 failure_rule='fallback event recorded; scored as the C0 result (intention to treat)')
    return s


def fingerprint(name, settings=None):
    files = {f: C.sha256_file(ROOT / f) for f in config_files(name)}
    body = {'config': name, 'settings': settings if settings is not None else config_settings(name), 'files': files}
    return {**body, 'config_hash': C.sha256_text(C.dumps(body))}


def check_frozen(name, frozen_path, settings=None):
    if not frozen_path or not Path(frozen_path).exists():
        raise SystemExit(f'sealed runs need a frozen-config file for {name} (run_configs.py freeze); none given')
    frozen, now = C.read_json(frozen_path), fingerprint(name, settings)
    if frozen.get('config') != name or frozen.get('config_hash') != now['config_hash']:
        diff = sorted(f for f in set(frozen.get('files', {})) | set(now['files'])
                      if frozen.get('files', {}).get(f) != now['files'].get(f))
        raise SystemExit(f'frozen config does not match the current files/settings for {name}; refusing. '
                         f'Changed files: {diff}; settings equal: {frozen.get("settings") == now["settings"]}')
    return now


def completed_runs(runs_file):
    p = Path(runs_file)
    return [r for r in (C.read_json(p) if p.exists() else []) if r.get('status') == 'completed']


def append_run(runs_file, entry):
    p = Path(runs_file)
    runs = C.read_json(p) if p.exists() else []
    runs.append(entry)
    C.write_json(p, runs)


# ---------------------------------------------------------------------------------------------- guard (audit hook)
_G = {'on': False, 'allowed': set(), 'hosts': set()}
_WRITE = os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_TRUNC


def _in_repo(p):
    return p == str(ROOT) or p.startswith(str(ROOT) + os.sep)


def _hook(ev, args):
    if not _G['on']:
        return
    if ev == 'open' and args and isinstance(args[0], (str, bytes, os.PathLike)):
        p = os.path.abspath(os.fsdecode(args[0]))
        if EXCLUDED.search(p):
            raise PermissionError(f'excluded evaluation file refused: {p}')
        mode = args[1] if len(args) > 1 else None
        flags = args[2] if len(args) > 2 else 0
        write = (isinstance(mode, str) and any(c in mode for c in 'wax+')) or (isinstance(flags, int) and flags & _WRITE)
        if write and _in_repo(p) and p not in _G['allowed']:
            raise PermissionError(f'write inside the repository refused: {p}')
    elif ev in ('os.rename', 'os.remove', 'os.rmdir', 'os.mkdir', 'os.symlink', 'os.link', 'shutil.rmtree',
                'shutil.move', 'shutil.copyfile'):
        for a in args[:2]:
            if isinstance(a, (str, bytes, os.PathLike)):
                p = os.path.abspath(os.fsdecode(a))
                if _in_repo(p) and p not in _G['allowed']:
                    raise PermissionError(f'{ev} inside the repository refused: {p}')
    elif ev == 'socket.getaddrinfo':
        host = args[0].decode() if isinstance(args[0], bytes) else args[0]
        if host not in _G['hosts']:
            raise ConnectionRefusedError(f'network refused: {host}')
    elif ev == 'socket.connect' and not _G['hosts']:
        raise ConnectionRefusedError('network refused')


_HOOKED = []


class guard:
    def __init__(self, allowed_writes, hosts=()):
        self.allowed, self.hosts = {os.path.abspath(str(p)) for p in allowed_writes}, set(hosts)

    def __enter__(self):
        if not _HOOKED:
            sys.addaudithook(_hook)
            _HOOKED.append(True)
        _G.update(on=True, allowed=self.allowed, hosts=self.hosts)
        return self

    def __exit__(self, *exc):
        _G.update(on=False, allowed=set(), hosts=set())
        return False


# ---------------------------------------------------------------------------------------------- default plug-ins
def default_ranker():
    for p in ('retrieval_v2', 'retrieval_v2/evaluation', 'retrieval_v2/v22', 'app'):
        sys.path.insert(0, str(ROOT / p))
    import core
    import recommend_v23
    assert core.frozen_hash_status()[2], 'recommend_v23.py does not match FROZEN_HASHES_v23.txt'
    return lambda text: [f['family_id'] for f in recommend_v23.recommend_v23(text, k=5)['families']]


def default_normaliser():
    sys.path.insert(0, str(ROOT / 'v24'))
    from normalise import normalise
    return lambda q: normalise(q).augmented


def default_understander(client):
    sys.path.insert(0, str(ROOT / 'v24'))
    from understand.core import understand
    return lambda q: understand(q, client=client)


def default_client():
    if not os.environ.get(KEY_ENV):
        raise SystemExit(f'C2 needs the key in the environment variable {KEY_ENV}')
    sys.path.insert(0, str(ROOT / 'v24'))
    from understand.clients import make_client
    return make_client()                       # the client reads EVOLVE_LLM_KEY itself; the key never passes here


def default_formula_fn():
    sys.path.insert(0, str(ROOT / 'v24/ela'))
    import ela
    return ela.analyse, ela.UNSUPPORTED


# ---------------------------------------------------------------------------------------------- runs
def _text_items(config, qs, ranker, normaliser, understander):
    items = []
    for q in qs:
        base = ranker(q['question'])
        it = {'question_id': q['question_id'], 'c0_top5': base}
        if config == 'C0':
            it['top5'] = base
        elif config == 'C1':
            text = normaliser(q['question'])
            it.update(top5=ranker(text) if text != q['question'] else base, text_changed=text != q['question'])
        else:
            try:
                res = understander(q['question'])
                ok = res.get('status') == 'understood'
                reason = None if ok else (res.get('reason') or 'understanding unavailable')
            except Exception as e:                       # noqa: BLE001 - any failure falls back (plan section 5)
                res, ok, reason = {}, False, f'exception ({type(e).__name__})'
            if ok:
                text = res['retrieval_text']
                it.update(top5=ranker(text) if text != q['question'] else base, fallback=False,
                          text_changed=text != q['question'], showback=res.get('showback'),
                          unsupported_after_validation=(res.get('validation') or {}).get('unsupported_after_validation'))
            else:
                it.update(top5=base, fallback=True, fallback_reason=reason, scored_as='C0 (intention to treat)')
        items.append(it)
    return items


def _formula_items(frows, formula_fn, unsupported_msg):
    items = []
    for r in frows:
        lo, hi = r.get('lower_bound', ''), r.get('upper_bound', '')
        kw = {}
        if str(lo).strip() and str(hi).strip():
            try:
                kw = {'lower': float(lo), 'upper': float(hi)}
            except ValueError:
                kw = {'lower': lo, 'upper': hi}          # passed through: the module rejects bad bounds itself
        out = formula_fn(r['formula'], **kw)
        items.append({'formula_id': r['formula_id'], 'ok': bool(out.get('ok')), 'reason': out.get('reason'),
                      'fixed_message': (not out.get('ok')) and str(out.get('message', '')).startswith(unsupported_msg),
                      'closest': [c['family_id'] for c in out.get('closest', [])],
                      'dimension_detected': out.get('dimension'), 'text': out.get('text')})
    return items


def run(config, set_name, out, *, questions=None, split=None, formulas=None, frozen=None, runs_file=DEFAULT_RUNS,
        ranker=None, normaliser=None, understander=None, client=None, formula_fn=None, unsupported_msg=None,
        settings=None, hosts=None):
    if config not in CONFIGS:
        raise SystemExit(f'unknown configuration {config}')
    out, runs_file = Path(out).resolve(), Path(runs_file).resolve()
    if 'selflearn' in out.parts:
        raise SystemExit('refusing to write under selflearn/')
    once = config == 'F' or set_name == 'sealed'
    fp = check_frozen(config, frozen, settings) if once else fingerprint(config, settings)
    if once and any(r['config'] == config for r in completed_runs(runs_file)):
        raise SystemExit(f'{runs_file} already lists a completed run of {config}; one run per configuration')
    key = os.environ.get(KEY_ENV, '')
    if config == 'C2' and understander is None:
        client = client or default_client()
        hosts = hosts if hosts is not None else {urlparse(getattr(client, 'base_url', '')).hostname} - {None}
        understander = default_understander(client)
    allowed = [out] + ([runs_file] if once else [])
    started = datetime.now(timezone.utc).isoformat(timespec='seconds')
    try:
        with guard(allowed, hosts or ()):
            if config == 'F':
                if formula_fn is None:
                    formula_fn, unsupported_msg = default_formula_fn()
                frows = C.read_json(formulas)
                items = _formula_items(frows, formula_fn, unsupported_msg)
                inputs = {'formulas': C.sha256_file(formulas)}
            else:
                if set_name not in ('development', 'sealed'):
                    raise SystemExit('--set must be development or sealed')
                ids = set(C.read_json(split)[set_name])
                qs = sorted((q for q in C.read_json(questions) if q['question_id'] in ids),
                            key=lambda q: q['question_id'])
                ranker = ranker or default_ranker()
                if config == 'C1':
                    normaliser = normaliser or default_normaliser()
                items = _text_items(config, qs, ranker, normaliser, understander)
                inputs = {'questions': C.sha256_file(questions), 'split': C.sha256_file(split)}
            doc = {'config': config, 'set': set_name if config != 'F' else 'all', 'config_hash': fp['config_hash'],
                   'settings': fp['settings'], 'inputs_sha256': inputs, 'n': len(items),
                   'fallbacks': sum(1 for i in items if i.get('fallback')), 'items': items, 'started_utc': started}
            text = C.dumps(doc)
            if key and key in text:
                raise RuntimeError('the LLM key would appear in the output; refusing to write')
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(text, encoding='utf-8')
            if once:
                append_run(runs_file, {'config': config, 'set': doc['set'], 'config_hash': fp['config_hash'],
                                       'status': 'completed', 'started_utc': started,
                                       'finished_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'),
                                       'output': str(out), 'output_sha256': C.sha256_file(out), 'n': len(items)})
    except (Exception, KeyboardInterrupt) as e:
        if once and not isinstance(e, SystemExit):
            with guard([runs_file]):
                append_run(runs_file, {'config': config, 'set': set_name, 'config_hash': fp['config_hash'],
                                       'status': 'crashed', 'error': type(e).__name__, 'started_utc': started})
        raise
    return doc


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    f = sub.add_parser('freeze', help='write the frozen-config file for a configuration')
    f.add_argument('--config', required=True, choices=CONFIGS)
    f.add_argument('--out', required=True)
    r = sub.add_parser('run')
    r.add_argument('--config', required=True, choices=CONFIGS)
    r.add_argument('--set', choices=('development', 'sealed'))
    r.add_argument('--questions')
    r.add_argument('--split')
    r.add_argument('--formulas')
    r.add_argument('--frozen')
    r.add_argument('--runs-file', default=str(DEFAULT_RUNS))
    r.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    if a.cmd == 'freeze':
        h = C.write_json(a.out, fingerprint(a.config))
        print(f'frozen config for {a.config} written ({a.out}, sha256 {h})')
        return 0
    if a.config != 'F' and not (a.set and a.questions and a.split):
        ap.error('text configurations need --set, --questions and --split')
    if a.config == 'F' and not a.formulas:
        ap.error('F needs --formulas')
    doc = run(a.config, a.set, a.out, questions=a.questions, split=a.split, formulas=a.formulas, frozen=a.frozen,
              runs_file=a.runs_file)
    print(f"{a.config} {doc['set']}: {doc['n']} items, {doc['fallbacks']} fallbacks -> {a.out}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
