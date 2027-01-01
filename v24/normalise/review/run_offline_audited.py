"""
Run a v24 evaluation script's main() offline and audited (used for the verified-only re-run, APPLY_RESULT.md).

- Refuses any socket connection (audit hook on socket.connect / socket.getaddrinfo). Also set HF_HUB_OFFLINE=1 and
  TRANSFORMERS_OFFLINE=1 so the model loader uses its local cache without trying the Hub.
- Records every file opened and stops if a test-query file is opened (queries_t1..t4, scored_queries_final, ...).
- For run_step1c_eval.py only: its rule_check() compares the rule files with RULE_SHA256_1c.txt, which holds the
  glossary hashes from BEFORE the review statuses were set. It is replaced here by a check that core.py and
  __init__.py match one recorded pin file in full (RULE_SHA256_1c.txt, or RULE_SHA256_1d.txt after the
  verified-by-default change) and that the three JSON files match the hashes pre-registered in APPLY_PLAN.md.
  Nothing in the repository is edited.

Usage (from the repository root):
  HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python v24/normalise/review/run_offline_audited.py v24/run_step1_eval.py --verified-only
  HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python v24/normalise/review/run_offline_audited.py v24/run_step1c_eval.py --verified-only
"""

import importlib.util
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
BAD = re.compile(r'queries_t[1-4]|scored_queries_final|test_queries|human_quer|evolve_questions')
CODE_PINS = ('RULE_SHA256_1c.txt', 'RULE_SHA256_1d.txt')
CODE_FILES = ('core.py', '__init__.py')
EXPECT = {'glossary.json': '50a20fd5f4f985c71cbb6780080aade80ccc75c15530f5b838746872e20ef6b2',   # APPLY_PLAN.md
          'variants.json': '8f34affb45b741ecdac5e4011daabba16e14df60865f17b3d015f5266a6829a2',
          'ambiguous.json': 'fb769c254b9b3fe2a78e8c627d6adc195b1ced710dc3a1c8053f488690691dda'}


class TestQueryRead(Exception):
    pass


def main():
    script, sys.argv = sys.argv[1], sys.argv[1:]
    opened = set()

    def hook(ev, args):
        if ev == 'open' and args and isinstance(args[0], (str, bytes, os.PathLike)):
            p = os.path.abspath(os.fsdecode(args[0]))
            opened.add(p)
            if BAD.search(p):
                raise TestQueryRead(p)
        if ev in ('socket.connect', 'socket.getaddrinfo'):
            raise ConnectionRefusedError(f'network call blocked by audit hook: {ev} {args[:2]}')

    sys.addaudithook(hook)
    sys.path.insert(0, os.path.join(ROOT, 'v24'))
    spec = importlib.util.spec_from_file_location('evalmod', os.path.join(ROOT, script))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if hasattr(mod, 'rule_check'):
        def rule_check():
            from normalise import rule_sha256
            now, matched = rule_sha256(), None
            for pin in CODE_PINS:
                path = os.path.join(ROOT, 'v24/normalise', pin)
                if not os.path.exists(path):
                    continue
                pinned = {}
                for line in open(path).read().splitlines():
                    if line and not line.startswith('#'):
                        h, p = line.split(None, 1)
                        pinned[os.path.basename(p)] = h
                if all(now[k] == pinned[k] for k in CODE_FILES):
                    matched = pin
                    break
            assert matched, f'core.py/__init__.py match none of {CODE_PINS}'
            bad = [k for k in EXPECT if now[k] != EXPECT[k]]
            assert not bad, f'JSON files differ from APPLY_PLAN.md: {bad}'
            print(f'rule check: core.py/__init__.py match {matched}; JSON files match APPLY_PLAN.md')
            return now
        mod.rule_check = rule_check
    try:
        mod.main()
    finally:
        rel = sorted(os.path.relpath(p, ROOT) for p in opened
                     if p.startswith(ROOT) and '/.git/' not in p and '__pycache__' not in p and not p.endswith('.py'))
        print('data files opened under the repo:', len(rel))
        for p in rel:
            print('  ', p)
        print('test-query files opened:', [p for p in opened if BAD.search(p)])


if __name__ == '__main__':
    main()
