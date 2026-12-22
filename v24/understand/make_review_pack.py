"""
Write v24/understand/review_pack.md: 30 vague, hand-written probe queries and their show-back outputs, for the owner
and teammates to judge for invented specifics. The assistant does not judge them.

The probes were written for this step; none is a development or test query.
Uses the real client when EVOLVE_LLM_KEY, EVOLVE_LLM_PROVIDER and EVOLVE_LLM_MODEL are set (one call per probe, cached under v24/understand/cache/ only with
--cache); otherwise every probe shows the fallback ("understanding unavailable").

Usage: python v24/understand/make_review_pack.py [--cache]
"""

import argparse
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from understand import PROMPT_VERSION, make_client, understand  # noqa: E402

PROBES = [
    'what should i test my optimiser on?',
    'need some benchmarks for a paper',
    'my algorithm is slow, which problems are standard?',
    'hard problems please',
    'something with lots of local optima',
    'a problem where the answer keeps changing',
    'is there a classic set for comparing heuristics',
    'my supervisor wants a fair comparison',
    'which test functions do people usually use',
    'need problems that are expensive to run',
    'routing stuff for trucks maybe',
    'scheduling, but i am not sure what kind',
    'two goals that fight each other',
    'big problems with many variables',
    'small toy problems to debug my code',
    'problems with rules that must not be broken',
    'noisy measurements, real world-ish',
    'something like the travelling salesman but different',
    'tuning a neural network somehow',
    'swarm based method, what to test on',
    'i made a new evolutionary thing',
    'problems my reviewers would accept',
    'what is the newest suite',
    'graph problems?',
    'binary choices, yes or no decisions',
    'stuff for robots',
    'black box, no gradients',
    'something deceptive',
    'flat regions where nothing changes',
    'help',
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cache', action='store_true', help='cache responses under v24/understand/cache/')
    a = ap.parse_args()
    ready = os.environ.get('EVOLVE_LLM_KEY') and os.environ.get('EVOLVE_LLM_PROVIDER') and os.environ.get('EVOLVE_LLM_MODEL')
    client = make_client() if ready else None
    cache = HERE / 'cache' if a.cache else None
    rows = [understand(q, client, cache_dir=cache) for q in PROBES]
    n_ok = sum(r['status'] == 'understood' for r in rows)
    L = ['# Review pack: vague probe queries and their show-back (v24 Step 2)', '',
         'These are 30 hand-written, deliberately vague probes. None is a development or test query.', '',
         '**Your task:** judge each show-back for **invented specifics**, meaning anything stated that the query does '
         'not say. Mark each row OK, or name the invented item. The assistant does not judge these.', '',
         f'**Generated with:** client `{(client.provider + " / " + client.model) if client else "none (key, provider or model not set)"}`, prompt '
         f'`{PROMPT_VERSION}`. {n_ok} of {len(rows)} probes were understood; the rest show the fallback.', '']
    if client is None:
        L += ['> **Pending.** No API key was set when this file was generated, so every probe shows the fallback '
              '("understanding unavailable", glossary-only). Regenerate it with a key '
              '(`python v24/understand/make_review_pack.py --cache`) before judging.', '']
    L += ['| # | probe | status | show-back | retrieval text | your judgement (OK / invented: …) |', '|---|---|---|---|---|---|']
    for i, (q, r) in enumerate(zip(PROBES, rows), 1):
        sb = r['showback'].replace('\n', '<br>').replace('|', '\\|')
        L.append(f"| {i} | {q} | {r['status']} | {sb} | {r['retrieval_text'].replace('|', '\\|')} | |")
    (HERE / 'review_pack.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    print(f'review_pack.md: {len(rows)} probes, {n_ok} understood')


if __name__ == '__main__':
    sys.exit(main())
