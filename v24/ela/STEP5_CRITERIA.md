# v2.4 Step 5A: formula input with landscape features (pre-registered)

| | |
|---|---|
| date | 2027-01-01 |
| committed | before any code of this step, and before any landscape feature has been computed. This step makes no LLM or network calls. |
| status | exploratory. **Default OFF.** `app.py` does not import `v24/ela/`, and the module never affects ranking. |

## 1. Purpose

The user types **one continuous, single-objective, unconstrained, noise-free formula** in variables `x1..xd` (or
`x[1]..x[d]`). The module:

1. measures a small, fixed set of landscape features by sampling the formula inside a box;
2. compares them with a reference set;
3. lists the three closest benchmark families from the knowledge base (`families_v5.json`).

The wording is always "landscape features closest to", never "recommended" or "best".

## 2. What exists already (state check, 2027-01-01)

**No ELA code, features or reports are in the repository.** The one ELA asset is the tracked file
`ELA Integration Plan Inputs, Reference Library and Mapping.pdf`. It is a Git LFS pointer (oid `032dac10...`, 345,101
bytes) whose object is **not** available locally, so its content is unknown and unused here.

**Consequences:**
- The files `ela_feature_validation.md`, `ELA_and_Description_Report` and `ELA_Input_Methods_Report` do not exist on any
  branch or in the history.
- No precomputed per-function or per-family features exist.
- The word "ELA" appears elsewhere only in family and paper names, for example the family "Point Cloud ELA Feature
  Matching".

So the reference set is built here from a small set of classic functions (section 6). **Coverage is limited to those 17
families.** Any other formula can only be matched to the nearest of them.

## 3. Input and the safe parser

**Input.** A formula string and an optional box `(lower, upper)`, applied to every variable. The default box is
`(-5, 5)`.

**Parser.** It uses `ast.parse(..., mode='eval')` followed by a whitelist walk. It **never** uses `eval`, `exec`,
`compile` on code objects, `__import__`, `importlib` or any dynamic import. The formula is evaluated by the module's own
tree interpreter over Python floats, so integer arithmetic is never performed.

**Whitelist; anything else is rejected:**
- Numeric literals: finite, with |value| ≤ 1e12.
- Variables: `xK` or `x[K]`, with K a positive integer literal.
- Binary `+ - * / **`; unary `+ -`; parentheses.
- Single-argument calls, with no keywords or starred arguments, to `abs`, `sqrt`, `exp`, `log`, `sin`, `cos` or `tan`.
- The constants `pi` and `e`.

`^` is rejected with the hint "use ** for powers".

**Limits, checked in this order:**

| check | limit |
|---|---|
| characters | printable ASCII only (codes 32 to 126); anything else is rejected, which rules out every unicode trick |
| length | at most 10,000 characters |
| parse | a syntax error, recursion error or memory error gives a rejection |
| AST nodes | at most 4,000 |
| AST depth | at most 200 (measured iteratively) |
| dimension | d = the highest variable index; every index 1..d must appear; 2 ≤ d ≤ 50 |
| box | finite, lower < upper, \|lower\|, \|upper\| ≤ 1e6 |

**Evaluation rules:**
- `**` is computed with `math.pow`.
- Any math error (domain error, overflow, division by zero) makes that point non-finite.
- **If any sampled value is non-finite, the formula is rejected**, with "undefined or overflowing at some sampled
  points". Points are never dropped.
- A formula whose sampled values are all equal is rejected as constant.

**Unsupported inputs** get this fixed message, followed by the specific reason:

> Formula input supports one continuous, single-objective, unconstrained, noise-free formula in variables x1..xd (or
> x[1]..x[d]), with d from 2 to 50, using numbers, + - * / **, parentheses, abs, sqrt, exp, log, sin, cos, tan, pi and
> e. Combinatorial problems, constraints, noise, several objectives and text descriptions are not supported here; use
> the text search instead.

The specific reasons are:
- a comparison is a constraint;
- a comma is several objectives;
- an unknown name such as `rand` is noise;
- text that does not parse is a description.

## 4. Sampling (fixed)

- The seed is `random.Random(20270101)`, created fresh for each analysis.
- **Design sample:** n = min(50·d, 1000) points, uniform in the box.
- **Random walk:** 200 steps. It starts at a uniform point. Each step adds an independent Gaussian with
  σ = 0.05·(upper − lower)/√d to each coordinate, so a step is about 5% of the box side. A coordinate that leaves the
  box is reflected back into it.
- **Maximum evaluations per analysis:** 1,000 + 201 = 1,201.

## 5. Features (fixed list of 9; all unchanged by y → a·y + b with a > 0)

For fitting, x is scaled to [−1, 1] using the box.

| name | definition |
|---|---|
| `y_skew` | sample skewness of the design-sample values |
| `y_kurt` | sample excess kurtosis of the design-sample values |
| `lin_r2` | R² of the least-squares fit y ~ 1 + x |
| `quad_r2` | R² of the least-squares fit y ~ 1 + x + x² (no interactions) |
| `quad_cond` | log10(max\|aᵢ\| / min\|aᵢ\|) over the x² coefficients of that fit, capped to [0, 8]; 8 if min\|aᵢ\| = 0 |
| `disp10` | mean pairwise distance of the best 10% of design points divided by the mean pairwise distance of all design points |
| `fdc` | Pearson correlation between y and the distance to the best design point |
| `walk_acf1` | lag-1 autocorrelation of y along the walk |
| `walk_turns` | share of consecutive differences along the walk whose sign changes |

**Fitting details:**
- The least-squares fits use the normal equations, solved by Gaussian elimination with partial pivoting and a ridge of
  1e-10·trace/p.
- For R², a total sum of squares of 0 never occurs, because constant formulas are rejected first.
- Features are reported rounded to 6 decimals. Matching uses the unrounded values.

## 6. Reference set and matching (fixed)

**Families.** The 17 families below. Each formula follows the textbook definition, on the family's standard box, at
d ∈ {2, 5, 10, 20}, which gives 68 reference entries. Each reference formula is written out explicitly in `x1..xd` and
goes through the same parser and sampler.

| family (id in `families_v5.json`) | definition | box |
|---|---|---|
| sphere (F00266) | Σ xᵢ² | [−5.12, 5.12] |
| ellipsoid (F00319) | Σ 10^(6(i−1)/(d−1)) xᵢ² | [−5, 5] |
| rastrigin (F00054) | 10d + Σ (xᵢ² − 10 cos 2πxᵢ) | [−5.12, 5.12] |
| rosenbrock (F00053) | Σ_{i<d} 100(xᵢ₊₁ − xᵢ²)² + (1 − xᵢ)² | [−5, 10] |
| ackley (F00320) | −20 exp(−0.2 √(Σxᵢ²/d)) − exp(Σ cos(2πxᵢ)/d) + 20 + e | [−32.768, 32.768] |
| griewank (F00294) | 1 + Σ xᵢ²/4000 − Π cos(xᵢ/√i) | [−600, 600] |
| schwefel (F00660) | 418.9829d − Σ xᵢ sin √\|xᵢ\| | [−500, 500] |
| cigar (F00446) | x₁² + 10⁶ Σ_{i≥2} xᵢ² | [−5, 5] |
| discus (F00447) | 10⁶ x₁² + Σ_{i≥2} xᵢ² | [−5, 5] |
| different powers (F00048) | Σ \|xᵢ\|^(2 + 4(i−1)/(d−1)) | [−5, 5] |
| Zakharov (F00874) | Σ xᵢ² + (Σ 0.5 i xᵢ)² + (Σ 0.5 i xᵢ)⁴ | [−5, 10] |
| Levy (F01912) | sin²(πw₁) + Σ_{i<d} (wᵢ−1)²(1 + 10 sin²(πwᵢ+1)) + (w_d−1)²(1 + sin²(2πw_d)), with wᵢ = 1 + (xᵢ−1)/4 | [−10, 10] |
| F4 (Styblinski-Tang) (F01737) | 0.5 Σ (xᵢ⁴ − 16xᵢ² + 5xᵢ) | [−5, 5] |
| Alpine (F01495) | Σ \|xᵢ sin xᵢ + 0.1 xᵢ\| | [−10, 10] |
| Salomon (F00659) | 1 − cos(2π √Σxᵢ²) + 0.1 √Σxᵢ² | [−100, 100] |
| Dixon-Price (F01494) | (x₁ − 1)² + Σ_{i≥2} i (2xᵢ² − xᵢ₋₁)² | [−10, 10] |
| Michalewicz (F00872) | −Σ sin(xᵢ) sin(i xᵢ²/π)^20 | [0, π] |

"Schwefel" names several functions in the literature. This one is the common 2.26 form. The family label follows the
knowledge base's `schwefel` family.

**Matching:**
1. Each feature is z-scored with the mean and population standard deviation over the 68 reference entries; a standard
   deviation of 0 is replaced by 1.
2. Distances are Euclidean on the 9 z-scores.
3. A family's distance is the minimum over its four entries.
4. Families are ranked by distance, ties broken by family id, and the top 3 are shown with their `families_v5.json`
   names and distances.

## 7. Acceptance rules (fixed now)

**(a) Safety.** A fixed adversarial list of 64 items is committed now with this file
(`v24/ela/adversarial_inputs.json`). It covers attribute access, double underscores, imports, calls, huge exponents,
division by zero, overflow, very long and deeply nested input, and unicode tricks.
- Every item must be rejected, with **zero code execution**: a marker file that the payloads try to create must not
  exist, and a test checks that the module's source contains none of `eval(`, `exec(`, `__import__`, `importlib` and
  `compile(`.
- Every item must finish in under 5 seconds (no hang).

**(b) Determinism.** The same input gives byte-identical output (JSON with sorted keys) on two runs.

**(c) Tests.** The module tests and the existing suite pass.

**(d) Held-out formula set.** It is written and committed **before** the feature extractor exists
(`v24/ela/heldout_v1.json`).
- **Content:** every reference family, twice.
  - **A (plain):** the textbook formula at a dimension not in the reference set.
  - **B (shifted and scaled):** every xᵢ is replaced by (xᵢ − sᵢ) with sᵢ = (upper − lower)·(0.2·frac(0.618034·i) −
    0.1), so each shift is within ±10% of the box side, and the output becomes 3·f + 100.
- **Dimensions:** for family k in the order of the section 6 table (k = 0..16), A uses [3, 7, 15, 30][k mod 4] and B
  uses [3, 7, 15, 30][(k+2) mod 4].
- **Size:** 34 items, each labelled with its family from its standard definition, on its standard box.
- **Exclusions:** any item whose family is not in `families_v5.json` is excluded and reported. All 17 families are in
  the knowledge base.
- **Rejections:** a held-out item the parser rejects counts as a miss, never as an exclusion.
- **Reporting:** top-3 accuracy is reported as information, with a 95% Wilson interval, **not as pass or fail**. Top-1
  accuracy and every miss are reported too.
- **The set is run once.** No change to features, matching or the reference set after seeing the result.

**Stated limit of (d).** The held-out formulas come from the same textbook definitions as the reference set. They
differ only in dimension, shift and output scaling. So (d) measures whether the matcher is consistent across those
changes. It does **not** measure recognition of families outside the reference set, or of formulas users actually
write.
