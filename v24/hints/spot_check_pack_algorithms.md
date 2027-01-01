# Spot-check pack: benchmark family → algorithms (v24 Step 5B)

**Status: PENDING HUMAN CHECK.** Nothing in this pack has been judged.

## Sample

The criteria (`STEP5B_CRITERIA.md` 4(d)) ask for 30 entries drawn with `random.Random(42)` from the sorted list of displayed (family, algorithm) entries. **Only 5 entries are displayed**, so this pack holds 5 items: every displayed entry. The rules were not changed to obtain more.

## Instructions

For each item:

1. Read the source rows quoted under it. They come from `master_dataset_clean.csv` and are grouped by paper.
2. Check that each paper really reports using that algorithm on that benchmark family.
3. Check that the raw algorithm names grouped under the label are the same algorithm.
4. Fill in "check" with `OK` or `problem: …`.

**Rows quoted.** Up to the first 12 papers are quoted; every supporting row ID is listed in `algorithms_by_family.json`.

**Already done automatically.** Every displayed count has been recomputed from its listed rows (`build_family_algorithms.py --check`). This pack is the human check that the rows say what the counts claim.

## 1. Benchmark family DTLZ (F00033) with algorithm "NSGA-II" (key `non-dominated sorting genetic algorithm`)

**Displayed:** reported in 8 papers (family: 45 papers). Raw names grouped: NSGA-II.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Algorithm_Name` |
|---|---|---|---|---|
| Handling Constrained Multi-Objective Optimization with Objective Space Mapping to Decisio… | 2020, CEC | P2020_CEC_042_Ext_09, P2020_CEC_042_Ext_10, P2020_CEC_042_Ext_11, P2020_CEC_042_Ext_12 | C1-DTLZ1; C1-DTLZ3; C2-DTLZ2; C3-DTLZ4 | NSGA-II |
| Computation of the improvement directions of the Pareto front and its application to MOEAs | 2020, GECCO | P2020_GECCO_023_Ext_04 | DTLZ Suite | NSGA-II |
| Effects of Dominance Resistant Solutions on the Performance of Evolutionary Multi-Objecti… | 2020, GECCO | P2020_GECCO_065_Ext_01, P2020_GECCO_065_Ext_04, P2020_GECCO_065_Ext_07 | DTLZ1; DTLZ2; DTLZ3 | NSGA-II |
| An Enhanced Adaptive Geometry Evolutionary Algorithm Using Stochastic Diversity Mechanism | 2022, GECCO | P2022_GECCO_007_Ext_03 | DTLZ Benchmark Suite | NSGA-II |
| Many-Objective Evolutionary Optimization using Density Peaks Scoring Selection Strategy | 2024, GECCO | P2024_GECCO_031_Ext_07 | DTLZ Suite (DTLZ1-DTLZ3) | NSGA-II |
| COTLEA: COpula-based Transfer Learning Evolutionary Algorithm for Multi-Objective Optimiz… | 2025, GECCO | P2025_GECCO_007_Ext_01, P2025_GECCO_007_Ext_02, P2025_GECCO_007_Ext_04, P2025_GECCO_007_Ext_05 (+3 more) | DTLZ 1; DTLZ 2; DTLZ 3; DTLZ 4; DTLZ 5; DTLZ 6; DTLZ 7 | NSGA-II |
| Multi-objective L-shaped Test Functions | 2025, GECCO | P2025_GECCO_001_Ext_01, P2025_GECCO_001_Ext_03, P2025_GECCO_001_Ext_05, P2025_GECCO_001_Ext_07 (+16 more) | DTLZ2; DTLZ2µ; DTLZ2µH; DTLZ2α; DTLZ2αH | NSGA-II |
| Benchmarking Stopping Criteria for Evolutionary Multi-objective Optimization | 2026, GECCO | P2026_GECCO_064_Ext_01, P2026_GECCO_064_Ext_02, P2026_GECCO_064_Ext_03, P2026_GECCO_064_Ext_04 (+3 more) | DTLZ1; DTLZ2; DTLZ3; DTLZ4; DTLZ5; DTLZ6; DTLZ7 | NSGA-II |

**Check:** ____________ (OK / problem: …)

## 2. Benchmark family DTLZ (F00033) with algorithm "NSGA-III" (key `nsga-iii`)

**Displayed:** reported in 8 papers (family: 45 papers). Raw names grouped: NSGA-III.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Algorithm_Name` |
|---|---|---|---|---|
| A Surrogate-Assisted Offspring Generation Method for Expensive Multi-objective Optimizati… | 2020, CEC | P2020_CEC_009_Ext_16, P2020_CEC_009_Ext_17, P2020_CEC_009_Ext_18, P2020_CEC_009_Ext_19 (+17 more) | DTLZ1; DTLZ2; DTLZ3; DTLZ4; DTLZ5; DTLZ6; DTLZ7 | NSGA-III |
| Multi/Many-Objective Optimization Via A New Preference Indicator | 2020, CEC | P2020_CEC_052_Ext_06, P2020_CEC_052_Ext_07, P2020_CEC_052_Ext_08 | DTLZ1; DTLZ2; DTLZ4 | NSGA-III |
| Another Difficulty of Inverted Triangular Pareto Fronts for Decomposition-Based Multi-Obj… | 2020, GECCO | P2020_GECCO_060_Ext_06 | minus-DTLZ2 | NSGA-III |
| Effects of Dominance Resistant Solutions on the Performance of Evolutionary Multi-Objecti… | 2020, GECCO | P2020_GECCO_065_Ext_02, P2020_GECCO_065_Ext_05, P2020_GECCO_065_Ext_08 | DTLZ1; DTLZ2; DTLZ3 | NSGA-III |
| Gap Finding and Validation in Evolutionary Multi- and Many-Objective Optimization | 2020, GECCO | P2020_GECCO_102_Ext_02, P2020_GECCO_102_Ext_03, P2020_GECCO_102_Ext_04, P2020_GECCO_102_Ext_05 | DTLZ2orig; DTLZ2void; DTLZ7 | NSGA-III |
| An Enhanced Adaptive Geometry Evolutionary Algorithm Using Stochastic Diversity Mechanism | 2022, GECCO | P2022_GECCO_007_Ext_04 | DTLZ Benchmark Suite | NSGA-III |
| Benchmarking Stopping Criteria for Evolutionary Multi-objective Optimization | 2026, GECCO | P2026_GECCO_064_Ext_33, P2026_GECCO_064_Ext_34, P2026_GECCO_064_Ext_35, P2026_GECCO_064_Ext_36 (+3 more) | DTLZ1; DTLZ2; DTLZ3; DTLZ4; DTLZ5; DTLZ6; DTLZ7 | NSGA-III |
| Online Model Selection for Restricted Covariance Matrix Adaptation | 2016, PPSN | P2016_PPSN_001_Ext_12 | DTLZ Test Suite | NSGA-III |

**Check:** ____________ (OK / problem: …)

## 3. Benchmark family DTLZ (F00033) with algorithm "MOEA/D" (key `multi-objective evolutionary algorithm based on decomposition`)

**Displayed:** reported in 6 papers (family: 45 papers). Raw names grouped: MOEA/D.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Algorithm_Name` |
|---|---|---|---|---|
| Handling Constrained Multi-Objective Optimization with Objective Space Mapping to Decisio… | 2020, CEC | P2020_CEC_042_Ext_13, P2020_CEC_042_Ext_14, P2020_CEC_042_Ext_15, P2020_CEC_042_Ext_16 | C1-DTLZ1; C1-DTLZ3; C2-DTLZ2; C3-DTLZ4 | MOEA/D |
| Multi/Many-Objective Optimization Via A New Preference Indicator | 2020, CEC | P2020_CEC_052_Ext_11, P2020_CEC_052_Ext_12, P2020_CEC_052_Ext_13 | DTLZ1; DTLZ2; DTLZ4 | MOEA/D |
| Another Difficulty of Inverted Triangular Pareto Fronts for Decomposition-Based Multi-Obj… | 2020, GECCO | P2020_GECCO_060_Ext_01, P2020_GECCO_060_Ext_02, P2020_GECCO_060_Ext_03, P2020_GECCO_060_Ext_04 (+1 more) | DTLZ1; minus-DTLZ1; minus-DTLZ2; minus-DTLZ3; minus-DTLZ4 | MOEA/D |
| An Enhanced Adaptive Geometry Evolutionary Algorithm Using Stochastic Diversity Mechanism | 2022, GECCO | P2022_GECCO_007_Ext_05 | DTLZ Benchmark Suite | MOEA/D |
| Multi-objective L-shaped Test Functions | 2025, GECCO | P2025_GECCO_001_Ext_02, P2025_GECCO_001_Ext_04, P2025_GECCO_001_Ext_06, P2025_GECCO_001_Ext_08 (+16 more) | DTLZ2; DTLZ2µ; DTLZ2µH; DTLZ2α; DTLZ2αH | MOEA/D |
| Benchmarking Stopping Criteria for Evolutionary Multi-objective Optimization | 2026, GECCO | P2026_GECCO_064_Ext_25, P2026_GECCO_064_Ext_26, P2026_GECCO_064_Ext_27, P2026_GECCO_064_Ext_28 (+3 more) | DTLZ1; DTLZ2; DTLZ3; DTLZ4; DTLZ5; DTLZ6; DTLZ7 | MOEA/D |

**Check:** ____________ (OK / problem: …)

## 4. Benchmark family CEC 2017 suite (F00090) with algorithm "DE" (key `differential evolution`)

**Displayed:** reported in 8 papers (family: 44 papers). Raw names grouped: DE, Differential Evolution (DE).

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Algorithm_Name` |
|---|---|---|---|---|
| An Enhanced Differential Evolution Algorithm Using a Novel Clustering-based Mutation Oper… | 2021, CEC | P2021_CEC_096_Ext_02, P2021_CEC_096_Ext_04, P2021_CEC_096_Ext_06, P2021_CEC_096_Ext_08 (+86 more) | CEC2017 F1 (Shifted and Rotated Bent Cigar Function); CEC20… | Differential Evolution (DE) |
| Memetic Differential Evolution Using Coordinate Descent | 2021, CEC | P2021_CEC_138_Ext_02 | CEC-2017 benchmark functions (F1, F3-F30) | Differential Evolution (DE) |
| An Optimal-Parent-Crossover based Differential Evolution | 2022, CEC | P2022_CEC_192_Ext_02 | IEEE CEC 2017 Suite | DE |
| A Population Resource Allocation-based Adaptive Spherical Search Algorithm | 2022, CEC | P2022_CEC_178_Ext_04 | CEC 2017 Suite | DE |
| Improving the optimization performance by an adaptable design: A dynamic selection of ope… | 2022, CEC | P2022_CEC_210_Ext_07 | CEC 2017 | DE |
| Guerrilla Warfare Strategy Ameliorate Besiege and Conquer Algorithm for Complex Optimizat… | 2024, CEC | P2024_CEC_394_Ext_12 | IEEE CEC 2017 benchmark functions | DE |
| SELECTOR: Selecting a Representative Benchmark Suite for Reproducible Statistical Compari… | 2022, GECCO | P2022_GECCO_015_Ext_15 | CEC2017 | Differential Evolution (DE) |
| Designing Black-Box Optimizers with PushGP | 2024, GECCO | P2024_GECCO_083_Ext_03 | CEC 2017 Suite | Differential Evolution (DE) |

**Check:** ____________ (OK / problem: …)

## 5. Benchmark family OneMax (F00445) with algorithm "(1+1) EA" (key `(1+1) ea`)

**Displayed:** reported in 6 papers (family: 32 papers). Raw names grouped: (1+1) EA.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Algorithm_Name` |
|---|---|---|---|---|
| Fixed Budget Performance of the (1+1) EA on Linear Functions | 2015, FOGA | P2015_FOGA_008_Ext_02, P2015_FOGA_008_Ext_03 | OneMax | (1+1) EA |
| Analysis of the (1+1) EA on Subclasses of Linear Functions under Uniform and Linear Const… | 2017, FOGA | P2017_FOGA_019_Ext_01, P2017_FOGA_019_Ext_05 | OneMax under linear constraint; OneMax under uniform constr… | (1+1) EA |
| An Application of Stochastic Differential Equations to Evolutionary Algorithms | 2017, FOGA | P2017_FOGA_018_Ext_04 | OneMax | (1+1) EA |
| Sharp Bounds on the Runtime of the (1+1) EA via Drift Analysis and Analytic Combinatorial… | 2019, FOGA | P2019_FOGA_043_Ext_01 | OneMax | (1+1) EA |
| Do Additional Optima Speed Up Evolutionary Algorithms? | 2021, FOGA | P2021_FOGA_050_Ext_01 | OneMax | (1+1) EA |
| A Generic Framework for Optimisation under Uncertainty with Recourse: Theory and Examples | 2026, GECCO | P2026_GECCO_065_Ext_02 | OneMax (MoBB) with recourse | (1+1) EA |

**Check:** ____________ (OK / problem: …)

