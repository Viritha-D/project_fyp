# v24/ela: formula input with landscape features (Step 5A, experimental)

**Default OFF.** `app.py` and v2.3 do not import this module, and it never affects ranking. The rules are
pre-registered in `STEP5_CRITERIA.md`. The code uses the standard library only and makes no LLM or network calls.

## What it does

`ela.analyse(formula, lower=-5, upper=5)` takes one continuous, single-objective formula in `x1..xd` or `x[1]..x[d]`
(2 ≤ d ≤ 50) and a box applied to every variable. It returns either of two results:

- **Accepted:** `{'ok': True, 'features': {...9 features...}, 'closest': [3 families], 'text': ...}`. The features
  are measured from at most 1,201 evaluations with a fixed seed, and `closest` lists the 3 reference families whose
  features are nearest.
- **Rejected:** `{'ok': False, 'reason': ..., 'message': ...}`. The message is the fixed unsupported-input text plus
  the reason.

```python
import sys; sys.path.insert(0, 'v24/ela')
import ela
print(ela.analyse('x1**2 + x2**2 + x3**2', -5.12, 5.12)['text'])
```

## Files

| file | role |
|---|---|
| `formula.py` | safe parser: ASCII only, length, node and depth limits, AST whitelist, own float interpreter; no eval, exec or dynamic import |
| `ela.py` | sampler, the 9 features, z-scored nearest-family matching, `analyse()` |
| `functions.py` | the 17 textbook formulas, written out in `x1..xd` |
| `build_reference.py` | builds `reference_features.json` (17 families × d ∈ {2, 5, 10, 20}); `--check` rebuilds and compares byte for byte |
| `make_heldout.py`, `heldout_v1.json` | held-out set, 34 items; committed before the feature code |
| `run_heldout.py` | runs the held-out set once and writes `results_step5.json`; refuses to overwrite it |
| `adversarial_inputs.json` | the fixed 64-item safety list; tested in `v24/tests/test_ela.py` |

## Limits

- **Coverage is limited to the 17 reference families**: sphere, ellipsoid, rastrigin, rosenbrock, ackley, griewank,
  schwefel, cigar, discus, different powers, Zakharov, Levy, Styblinski-Tang, Alpine, Salomon, Dixon-Price and
  Michalewicz. Any other formula is matched to the nearest of these, so a top-3 list is a similarity to these families
  only. It is never a recommendation and never says the formula *is* that family.
- **Identical references.** Some reference entries cannot be told apart by construction:
  - At d = 2, cigar and ellipsoid are the same function.
  - Griewank on its standard box [−600, 600] has features almost identical to sphere's, because its cosine term is
    negligible at that scale.
- **The box matters.** Features describe the formula on the given box. The default (−5, 5) can differ a lot from a
  family's standard box; Schwefel on (−5, 5), for example, looks smooth.
- **Strict evaluation.** Any undefined or overflowing value at a sampled point rejects the formula (for example
  `log(x1)` on a box that includes 0). Points are never dropped.
- **Not in the formula language:** sums or products over an index, piecewise functions, floor, noise, constraints,
  integer or combinatorial variables, several objectives.
- **An edge case outside the pre-registration.** If every value along the random walk is equal while the design sample
  is not constant, `walk_acf1` and `walk_turns` are set to 0.
- **What the held-out evaluation can show.** The held-out formulas use the same textbook definitions as the reference
  set, changed only by dimension, shift and output scaling. So that evaluation measures consistency, not recognition of
  new families or of formulas users write.
- "Schwefel" names several functions. The one used is the 2.26 form, labelled with the knowledge base's `schwefel`
  family.
