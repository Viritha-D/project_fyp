"""
Confidence signals for one query, computed from ranker outputs only (no gold labels, no new models).

Shared by the paper-derived set, the development queries and calibrated_confidence(). Definitions are fixed in
calibration/CRITERIA.md:
  p1, p2            probability of the system's rank-1 / rank-2 family (0.0 if that family is not a stacked candidate)
  margin            p1 - p2
  entropy5          entropy of the 5 highest stacked candidate probabilities, normalised to sum to 1
  agree             number of the 5 single signals (popularity, BM25, dense, full v2, paper-kNN) whose top-1 equals the
                    system's top-1
  n_cands           candidate-set size
  log_len           log(1 + query length in whitespace tokens)
  stacked_p1        stacked top-1 probability (blend system only; for the stacked system it equals p1)
"""

import math

SIGNALS = ('popularity', 'bm25_only', 'dense_only', 'full_v2', 'paper_knn')
FEATURES = {'blend': ['p1', 'margin', 'entropy5', 'agree', 'n_cands', 'log_len', 'stacked_p1'],
            'stacked': ['p1', 'margin', 'entropy5', 'agree', 'n_cands', 'log_len']}


def stacked_order(cand_probs):
    """cand_probs: {family_id: probability}. Stacked order: probability desc, ties by family id (as rank_batch)."""
    return [f for f, _ in sorted(cand_probs.items(), key=lambda x: (-x[1], x[0]))]


def entropy5(cand_probs):
    top = sorted(cand_probs.values(), reverse=True)[:5]
    s = sum(top)
    if s <= 0:
        return 0.0
    return float(-sum((p / s) * math.log(p / s) for p in top if p > 0))


def query_signals(cand_probs, system_top, signal_top1, query_text):
    """
    cand_probs:   {family_id: stacked probability} for every stacked candidate of the query
    system_top:   the system's ranked family ids (at least 2): stacked order or the blend ranking
    signal_top1:  {signal name: its top-1 family id} for the 5 single signals
    Returns the feature dict (all floats).
    """
    p1 = float(cand_probs.get(system_top[0], 0.0))
    p2 = float(cand_probs.get(system_top[1], 0.0)) if len(system_top) > 1 else 0.0
    st = stacked_order(cand_probs)
    return {'p1': p1, 'margin': p1 - p2, 'entropy5': entropy5(cand_probs),
            'agree': float(sum(signal_top1.get(s) == system_top[0] for s in SIGNALS)),
            'n_cands': float(len(cand_probs)), 'log_len': math.log1p(len(str(query_text).split())),
            'stacked_p1': float(cand_probs[st[0]]) if st else 0.0}
