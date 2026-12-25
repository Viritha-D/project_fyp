# Spot-check pack: experiment-setup hints and algorithm view (v24 Step 4)

**Status: PENDING HUMAN CHECK.** Nothing in this pack has been judged.

## Sample

30 of the 90 displayed statistics, drawn with `random.Random(42)` from the sorted list of every displayed statistic (family × field blocks and algorithm-view entries).

## Instructions

For each item:

1. Read the source rows quoted under it. They come from `master_dataset_clean.csv` and are grouped by paper.
2. Check that the displayed numbers follow from those rows under the rules in `STEP4_CRITERIA.md`.
3. Check that each raw value really states that setting.
4. Fill in "check" with `OK` or `problem: …`.

**Rows quoted.** Up to the first 12 papers are quoted; every supporting row ID is listed in `hints.json`.

**Already done automatically.** Every displayed number has been recomputed from its listed rows. This pack is the human check that the rows say what the numbers claim.

## 1. Benchmark family leukemia (F00017): max_evaluations_or_generations

**Displayed:** median 100, interquartile range 50 to 10000, range 50 to 400000, reported in 5 papers; 2 of them report 10000.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Max_Evaluations_or_Generations` |
|---|---|---|---|---|
| High Dimensional Feature Selection Method of Dual Gbest Update on PSO | 2019, CEC | P2019_CEC_045_Ext_19, P2019_CEC_045_Ext_20, P2019_CEC_045_Ext_21, P2019_CEC_045_Ext_22 (+2 more) | Leukemia | 10000; 50 |
| Multi-layer Heterogeneous Ensemble with Classifier and Feature Selection | 2020, GECCO | P2020_GECCO_095_Ext_13 | Leukemia | 100 |
| Cooperative Coevolutionary Multiobjective Genetic Programming for Microarray Data Classif… | 2021, GECCO | P2021_GECCO_065_Ext_03, P2021_GECCO_065_Ext_05 | Leukemia1; Leukemia2 | 400000 |
| Genetic Programming for Borderline Instance Detection in High-dimensional Unbalanced Clas… | 2021, GECCO | P2021_GECCO_064_Ext_04, P2021_GECCO_064_Ext_10 | Leukemia | 50 |
| Archive-based multiple feature construction methods using adaptive Genetic Programming | 2024, GECCO | P2024_GECCO_041_Ext_06, P2024_GECCO_041_Ext_07 | Leukemia | 10000 |

**Check:** ____________ (OK / problem: …)

## 2. Benchmark family ZDT (F00032): max_evaluations_or_generations

**Displayed:** median 6500, interquartile range 600 to 10000, range 100 to 80000, reported in 20 papers; 7 of them report 10000.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Max_Evaluations_or_Generations` |
|---|---|---|---|---|
| A Surrogate-Assisted Offspring Generation Method for Expensive Multi-objective Optimizati… | 2020, CEC | P2020_CEC_009_Ext_01, P2020_CEC_009_Ext_02, P2020_CEC_009_Ext_03, P2020_CEC_009_Ext_04 (+41 more) | ZDT1; ZDT2; ZDT3; ZDT4; ZDT6 | 200 |
| An Approximated Domination Relationship based on Binary Classifiers for Evolutionary Mult… | 2021, CEC | P2021_CEC_095_Ext_01, P2021_CEC_095_Ext_02, P2021_CEC_095_Ext_03, P2021_CEC_095_Ext_04 (+11 more) | ZDT1; ZDT2; ZDT3; ZDT4; ZDT6 | 10000 |
| A New Arithmetic Optimization Algorithm for Solving Real-World Multiobjective CEC-2021 Co… | 2021, CEC | P2021_CEC_081_Ext_01, P2021_CEC_081_Ext_02, P2021_CEC_081_Ext_03, P2021_CEC_081_Ext_04 (+21 more) | ZDT1; ZDT2; ZDT3; ZDT4; ZDT6 | 80000 |
| The Combination of MOEA/D and WOF for Solving High-dimensional Expensive Multiobjective O… | 2023, CEC | P2023_CEC_335_Ext_01, P2023_CEC_335_Ext_02, P2023_CEC_335_Ext_03, P2023_CEC_335_Ext_04 (+1 more) | ZDT1; ZDT2; ZDT3; ZDT4; ZDT6 | 3000 |
| A Meta-Learning-Based Surrogate-Assisted Evolutionary Algorithm for Expensive Multi-Objec… | 2024, CEC | P2024_CEC_345_Ext_01, P2024_CEC_345_Ext_02, P2024_CEC_345_Ext_03, P2024_CEC_345_Ext_04 (+1 more) | ZDT1; ZDT2; ZDT3; ZDT4; ZDT6 | 10000 |
| Deep Reinforcement Learning Based Adaptive Environmental Selection for Evolutionary Multi… | 2024, CEC | P2024_CEC_374_Ext_01 | ZDT, DTLZ, WFG, MaF suites | 10000 |
| Computation of the improvement directions of the Pareto front and its application to MOEAs | 2020, GECCO | P2020_GECCO_023_Ext_01, P2020_GECCO_023_Ext_02 | ZDT Suite | 5000; 6500 |
| Gap Finding and Validation in Evolutionary Multi- and Many-Objective Optimization | 2020, GECCO | P2020_GECCO_102_Ext_01 | ZDT3 | 600 |
| Surrogate Assisted Evolutionary Algorithm for Medium Scale Multi-Objective Optimisation P… | 2020, GECCO | P2020_GECCO_116_Ext_01, P2020_GECCO_116_Ext_02, P2020_GECCO_116_Ext_03, P2020_GECCO_116_Ext_04 (+4 more) | ZDT1; ZDT2; ZDT3; ZDT4; ZDT6 | 10000 |
| Bayesian Preference Learning for Interactive Multi-objective Optimisation | 2021, GECCO | P2021_GECCO_084_Ext_01, P2021_GECCO_084_Ext_02, P2021_GECCO_084_Ext_03, P2021_GECCO_084_Ext_04 (+4 more) | ZDT1; ZDT2; ZDT3; ZDT4 | 100; 250 |
| Hypervolume in Biobjective Optimization Cannot Converge Faster Than Ω(1/p) | 2021, GECCO | P2021_GECCO_047_Ext_03, P2021_GECCO_047_Ext_06 | zdt1; zdt2 | 10000 |
| A Bounded Archive Based for Bi-objective Problems based on Distance and ̵-dominance to av… | 2022, GECCO | P2022_GECCO_033_Ext_01, P2022_GECCO_033_Ext_02, P2022_GECCO_033_Ext_03, P2022_GECCO_033_Ext_04 (+4 more) | ZDT1; ZDT2; ZDT3; ZDT4; ZDT5; ZDT6 | 1000 |
| … and 8 more papers (row IDs in `hints.json`) | | | | |

**Check:** ____________ (OK / problem: …)

## 3. Benchmark family ZDT (F00032): population_size

**Displayed:** median 100, interquartile range 80 to 100, range 5 to 120, reported in 20 papers; 13 of them report 100.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Population_Size` |
|---|---|---|---|---|
| A Surrogate-Assisted Offspring Generation Method for Expensive Multi-objective Optimizati… | 2020, CEC | P2020_CEC_009_Ext_01, P2020_CEC_009_Ext_02, P2020_CEC_009_Ext_03, P2020_CEC_009_Ext_04 (+41 more) | ZDT1; ZDT2; ZDT3; ZDT4; ZDT6 | 20; 80 |
| An Approximated Domination Relationship based on Binary Classifiers for Evolutionary Mult… | 2021, CEC | P2021_CEC_095_Ext_01, P2021_CEC_095_Ext_02, P2021_CEC_095_Ext_03, P2021_CEC_095_Ext_04 (+11 more) | ZDT1; ZDT2; ZDT3; ZDT4; ZDT6 | 100 |
| A New Arithmetic Optimization Algorithm for Solving Real-World Multiobjective CEC-2021 Co… | 2021, CEC | P2021_CEC_081_Ext_01, P2021_CEC_081_Ext_02, P2021_CEC_081_Ext_03, P2021_CEC_081_Ext_04 (+21 more) | ZDT1; ZDT2; ZDT3; ZDT4; ZDT6 | 100 |
| The Combination of MOEA/D and WOF for Solving High-dimensional Expensive Multiobjective O… | 2023, CEC | P2023_CEC_335_Ext_01, P2023_CEC_335_Ext_02, P2023_CEC_335_Ext_03, P2023_CEC_335_Ext_04 (+1 more) | ZDT1; ZDT2; ZDT3; ZDT4; ZDT6 | 100 |
| A Meta-Learning-Based Surrogate-Assisted Evolutionary Algorithm for Expensive Multi-Objec… | 2024, CEC | P2024_CEC_345_Ext_01, P2024_CEC_345_Ext_02, P2024_CEC_345_Ext_03, P2024_CEC_345_Ext_04 (+1 more) | ZDT1; ZDT2; ZDT3; ZDT4; ZDT6 | 100 |
| Deep Reinforcement Learning Based Adaptive Environmental Selection for Evolutionary Multi… | 2024, CEC | P2024_CEC_374_Ext_01 | ZDT, DTLZ, WFG, MaF suites | 100 |
| Computation of the improvement directions of the Pareto front and its application to MOEAs | 2020, GECCO | P2020_GECCO_023_Ext_01, P2020_GECCO_023_Ext_02 | ZDT Suite | 50 |
| Gap Finding and Validation in Evolutionary Multi- and Many-Objective Optimization | 2020, GECCO | P2020_GECCO_102_Ext_01 | ZDT3 | 92 |
| Surrogate Assisted Evolutionary Algorithm for Medium Scale Multi-Objective Optimisation P… | 2020, GECCO | P2020_GECCO_116_Ext_01, P2020_GECCO_116_Ext_02, P2020_GECCO_116_Ext_03, P2020_GECCO_116_Ext_04 (+4 more) | ZDT1; ZDT2; ZDT3; ZDT4; ZDT6 | 100 |
| Bayesian Preference Learning for Interactive Multi-objective Optimisation | 2021, GECCO | P2021_GECCO_084_Ext_01, P2021_GECCO_084_Ext_02, P2021_GECCO_084_Ext_03, P2021_GECCO_084_Ext_04 (+4 more) | ZDT1; ZDT2; ZDT3; ZDT4 | 100 |
| Hypervolume in Biobjective Optimization Cannot Converge Faster Than Ω(1/p) | 2021, GECCO | P2021_GECCO_047_Ext_03, P2021_GECCO_047_Ext_06 | zdt1; zdt2 | 100 |
| A Bounded Archive Based for Bi-objective Problems based on Distance and ̵-dominance to av… | 2022, GECCO | P2022_GECCO_033_Ext_01, P2022_GECCO_033_Ext_02, P2022_GECCO_033_Ext_03, P2022_GECCO_033_Ext_04 (+4 more) | ZDT1; ZDT2; ZDT3; ZDT4; ZDT5; ZDT6 | 50 |
| … and 8 more papers (row IDs in `hints.json`) | | | | |

**Check:** ____________ (OK / problem: …)

## 4. Benchmark family CEC 2020 suite (F00043): max_evaluations_or_generations

**Displayed:** median 10000, interquartile range 10000 to 10000, range 500 to 10000000, reported in 5 papers; 3 of them report 10000.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Max_Evaluations_or_Generations` |
|---|---|---|---|---|
| COLSHADE for Real-World Single-Objective Constrained Optimization Problems | 2020, CEC | P2020_CEC_019_Ext_01, P2020_CEC_019_Ext_02, P2020_CEC_019_Ext_03, P2020_CEC_019_Ext_04 | CEC 2020 Real-World Single-Objective Constrained Optimizati… | 10000 |
| Improving Cuckoo Search: Incorporating Changes for CEC 2017 and CEC 2020 Benchmark Proble… | 2020, CEC | P2020_CEC_048_Ext_04, P2020_CEC_048_Ext_05, P2020_CEC_048_Ext_06, P2020_CEC_048_Ext_07 | CEC 2020 Suite (F1-F10) | 1000000; 10000000; 3000000; 50000 |
| Novelty Search in Particle Swarm Optimization | 2021, CEC | P2021_CEC_146_Ext_01, P2021_CEC_146_Ext_02, P2021_CEC_146_Ext_03, P2021_CEC_146_Ext_04 (+2 more) | CEC 2020 single objective bound-constrained optimization be… | 10000 |
| Step-Size Individualization: a case study for the Fish School Search Family | 2022, CEC | P2022_CEC_237_Ext_01 | CEC 2020 Suite | 10000 |
| BKA optimization algorithm based on sine-cosine guidelines | 2024, CEC | P2024_CEC_362_Ext_01, P2024_CEC_362_Ext_02, P2024_CEC_362_Ext_03, P2024_CEC_362_Ext_04 (+3 more) | CEC 2020 | 500 |

**Check:** ____________ (OK / problem: …)

## 5. Benchmark family rosenbrock (F00053): dimensionality

**Displayed:** median 20, interquartile range 3 to 80, range 2 to 1000, reported in 19 papers.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Dimensionality` |
|---|---|---|---|---|
| EOS: a Parallel, Self-Adaptive, Multi-Population Evolutionary Algorithm for Constrained G… | 2020, CEC | P2020_CEC_024_Ext_01, P2020_CEC_024_Ext_02 | Rosenbrock function | 100D |
| PSO with Coupled Map Lattice and Worker Ant’s Law | 2021, CEC | P2021_CEC_152_Ext_02 | Rosenbrock function | 30D |
| An Anisotropic Expected Improvement Criterion for Kriging-Assisted Evolutionary Computati… | 2023, CEC | P2023_CEC_261_Ext_02 | Rosenbrock | 30D, 50D, 100D |
| BSO-AL: Brain Storm Optimization Algorithm with Adaptive Learning Strategy | 2023, CEC | P2023_CEC_018_Ext_03, P2023_CEC_018_Ext_10, P2023_CEC_018_Ext_17, P2023_CEC_018_Ext_24 | Rosenbrock | 10D, 20D, 40D |
| A More Efficient Rank-one Covariance Matrix Update for Evolution Strategies | 2015, FOGA | P2015_FOGA_002_Ext_01, P2015_FOGA_002_Ext_02, P2015_FOGA_002_Ext_03, P2015_FOGA_002_Ext_04 (+12 more) | Rosenbrock (rotated); Rosenbrock (unrotated) | 100D; 200D; 400D; 800D |
| Convergence of Factored Evolutionary Algorithms | 2017, FOGA | P2017_FOGA_021_Ext_03, P2017_FOGA_021_Ext_04 | Rosenbrock | 30D |
| Modelling Parameter Configuration Spaces with Local Optima Networks | 2020, GECCO | P2020_GECCO_133_Ext_02 | Rosenbrock | 2D |
| Directing Evolution: The Automated Design of Evolutionary Pathways Using Directed Graphs | 2021, GECCO | P2021_GECCO_085_Ext_09, P2021_GECCO_085_Ext_10 | Rosenbrock (f8) | 3D |
| PSAF: A Probabilistic Surrogate-Assisted Framework for Single-Objective Optimization | 2021, GECCO | P2021_GECCO_007_Ext_04 | Rosenbrock | 2D |
| Effective Mutation Rate Adaptation through Group Elite Selection | 2022, GECCO | P2022_GECCO_040_Ext_03 | Rosenbrock | 100D |
| Progressive Sampling Surrogate-Assisted Particle Swarm Optimization for Large-Scale Expen… | 2022, GECCO | P2022_GECCO_073_Ext_03, P2022_GECCO_073_Ext_13, P2022_GECCO_073_Ext_23, P2022_GECCO_073_Ext_33 (+1 more) | Rosenbrock (F3) | 100D, 200D, 300D |
| Search Space Selection Using Constrained Mixed-Integer Optimization Method | 2025, GECCO | P2025_GECCO_085_Ext_03, P2025_GECCO_085_Ext_06 | Rosenbrock | 10D, 20D |
| … and 7 more papers (row IDs in `hints.json`) | | | | |

**Check:** ____________ (OK / problem: …)

## 6. Benchmark family rosenbrock (F00053): max_evaluations_or_generations

**Displayed:** median 10000, interquartile range 1000 to 10000, range 50 to 10000000, reported in 21 papers; 7 of them report 10000.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Max_Evaluations_or_Generations` |
|---|---|---|---|---|
| EOS: a Parallel, Self-Adaptive, Multi-Population Evolutionary Algorithm for Constrained G… | 2020, CEC | P2020_CEC_024_Ext_01, P2020_CEC_024_Ext_02 | Rosenbrock function | 20000 |
| PSO with Coupled Map Lattice and Worker Ant’s Law | 2021, CEC | P2021_CEC_152_Ext_02 | Rosenbrock function | 50000 |
| An Anisotropic Expected Improvement Criterion for Kriging-Assisted Evolutionary Computati… | 2023, CEC | P2023_CEC_261_Ext_02 | Rosenbrock | 1000 |
| BSO-AL: Brain Storm Optimization Algorithm with Adaptive Learning Strategy | 2023, CEC | P2023_CEC_018_Ext_03, P2023_CEC_018_Ext_10, P2023_CEC_018_Ext_17, P2023_CEC_018_Ext_24 | Rosenbrock | 500 |
| EVOAL: A Domain-specific Language-based Approach to Optimisation | 2023, CEC | P2023_CEC_287_Ext_02 | Rosenbrock | 10000 |
| A More Efficient Rank-one Covariance Matrix Update for Evolution Strategies | 2015, FOGA | P2015_FOGA_002_Ext_01, P2015_FOGA_002_Ext_02, P2015_FOGA_002_Ext_03, P2015_FOGA_002_Ext_04 (+12 more) | Rosenbrock (rotated); Rosenbrock (unrotated) | 10000 |
| Convergence of Factored Evolutionary Algorithms | 2017, FOGA | P2017_FOGA_021_Ext_03, P2017_FOGA_021_Ext_04 | Rosenbrock | 10000 |
| Leveraging Conditional Linkage Models in Gray-box Optimization with the Real-Valued Gene-… | 2020, GECCO | P2020_GECCO_024_Ext_01, P2020_GECCO_024_Ext_02 | Rosenbrock | 10000000 |
| Modelling Parameter Configuration Spaces with Local Optima Networks | 2020, GECCO | P2020_GECCO_133_Ext_02 | Rosenbrock | 100000 |
| Directing Evolution: The Automated Design of Evolutionary Pathways Using Directed Graphs | 2021, GECCO | P2021_GECCO_085_Ext_09, P2021_GECCO_085_Ext_10 | Rosenbrock (f8) | 10000 |
| PSAF: A Probabilistic Surrogate-Assisted Framework for Single-Objective Optimization | 2021, GECCO | P2021_GECCO_007_Ext_04 | Rosenbrock | 200 |
| Effective Mutation Rate Adaptation through Group Elite Selection | 2022, GECCO | P2022_GECCO_040_Ext_03 | Rosenbrock | 50 |
| … and 9 more papers (row IDs in `hints.json`) | | | | |

**Check:** ____________ (OK / problem: …)

## 7. Benchmark family rastrigin (F00054): max_evaluations_or_generations

**Displayed:** median 10000, interquartile range 1000 to 10000, range 8 to 3000000, reported in 27 papers; 10 of them report 10000.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Max_Evaluations_or_Generations` |
|---|---|---|---|---|
| EOS: a Parallel, Self-Adaptive, Multi-Population Evolutionary Algorithm for Constrained G… | 2020, CEC | P2020_CEC_024_Ext_03, P2020_CEC_024_Ext_04 | Rastrigin function | 20000 |
| Evolving Neural Networks through a Reverse Encoding Tree | 2020, CEC | P2020_CEC_031_Ext_33, P2020_CEC_031_Ext_34, P2020_CEC_031_Ext_35, P2020_CEC_031_Ext_36 | Rastrigin function (visualized as Mount Everest) | 100; 20; 200; 8 |
| An Exploration-only Exploitation-only Hybrid for Large Scale Global Optimization | 2021, CEC | P2021_CEC_099_Ext_01 | Rastrigin | 3000000 |
| PSO with Coupled Map Lattice and Worker Ant’s Law | 2021, CEC | P2021_CEC_152_Ext_03 | Rastrigin function | 50000 |
| Methods to Detect and Address Stall in Particle Swarm Optimization | 2022, CEC | P2022_CEC_213_Ext_01 | Rastrigin | 6000 |
| BSO-AL: Brain Storm Optimization Algorithm with Adaptive Learning Strategy | 2023, CEC | P2023_CEC_018_Ext_02, P2023_CEC_018_Ext_09, P2023_CEC_018_Ext_16, P2023_CEC_018_Ext_23 | Rastrigin | 500 |
| Understanding Simple Asynchronous Evolutionary Algorithms | 2015, FOGA | P2015_FOGA_017_Ext_03, P2015_FOGA_017_Ext_04 | Rastrigin | 1000 |
| Convergence of Factored Evolutionary Algorithms | 2017, FOGA | P2017_FOGA_021_Ext_01, P2017_FOGA_021_Ext_02 | Rastrigin | 10000 |
| Asymptotic Convergence Rates for Averaging Strategies | 2021, FOGA | P2021_FOGA_047_Ext_02, P2021_FOGA_047_Ext_05 | Rastrigin function | 10000 |
| Non-Local Optimization: Imposing Structure on Optimization Problems by Relaxation | 2021, FOGA | P2021_FOGA_052_Ext_01 | Rastrigin | 10000 |
| Convergence Properties of the (μ/μ_I, λ)-ES on the Rastrigin Function | 2023, FOGA | P2023_FOGA_059_Ext_01, P2023_FOGA_059_Ext_02 | Rastrigin | 10000; 400 |
| Covariance Matrix Adaptation for the Rapid Illumination of Behavior Space | 2020, GECCO | P2020_GECCO_048_Ext_04, P2020_GECCO_048_Ext_05, P2020_GECCO_048_Ext_06 | Rastrigin | 2500000 |
| … and 15 more papers (row IDs in `hints.json`) | | | | |

**Check:** ____________ (OK / problem: …)

## 8. Benchmark family CEC 2017 suite (F00090): max_evaluations_or_generations

**Displayed:** median 10000, interquartile range 10000 to 50000, range 100 to 500000, reported in 44 papers; 24 of them report 10000.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Max_Evaluations_or_Generations` |
|---|---|---|---|---|
| Improving Cuckoo Search: Incorporating Changes for CEC 2017 and CEC 2020 Benchmark Proble… | 2020, CEC | P2020_CEC_048_Ext_01, P2020_CEC_048_Ext_02, P2020_CEC_048_Ext_03, P2020_CEC_048_Ext_08 (+5 more) | CEC 2017 Suite | 10000; 100000; 300000; 500000 |
| An Enhanced Differential Evolution Algorithm Using a Novel Clustering-based Mutation Oper… | 2021, CEC | P2021_CEC_096_Ext_01, P2021_CEC_096_Ext_02, P2021_CEC_096_Ext_03, P2021_CEC_096_Ext_04 (+176 more) | CEC2017 F1 (Shifted and Rotated Bent Cigar Function); CEC20… | 150000; 300000; 90000 |
| An Enhanced Levy-Based Whale Optimization Algorithm for Global Optimization | 2021, CEC | P2021_CEC_097_Ext_01, P2021_CEC_097_Ext_02 | CEC 2017 test suite | 100000; 300000 |
| A New Step-Size Adaptation Rule for CMA-ES Based on the Population Midpoint Fitness | 2021, CEC | P2021_CEC_083_Ext_03, P2021_CEC_083_Ext_04, P2021_CEC_083_Ext_05, P2021_CEC_083_Ext_10 (+14 more) | CEC 2017 Special Session and Competition on Real-Parameter … | 10000 |
| A Novel Surrogate-guided Jaya Algorithm for the Continuous Numerical Optimization Problems | 2021, CEC | P2021_CEC_084_Ext_01, P2021_CEC_084_Ext_02, P2021_CEC_084_Ext_03, P2021_CEC_084_Ext_04 (+1 more) | CEC 2017 Benchmark Suite | 10000 |
| Efficient Feature Selection Method for Histopathological Images Using Modified Golden Eag… | 2021, CEC | P2021_CEC_114_Ext_01, P2021_CEC_114_Ext_02, P2021_CEC_114_Ext_03, P2021_CEC_114_Ext_04 (+2 more) | CEC 2017 Suite (f1, f4, f5, f10, f15, f18, f23) | 10000 |
| Genetic Algorithm Assisted HIDMS-PSO: A New Hybrid Algorithm for Global Optimisation | 2021, CEC | P2021_CEC_121_Ext_03, P2021_CEC_121_Ext_04 | CEC'17 | 300000; 500000 |
| HIDMS-PSO with Bio-inspired Fission-Fusion Behaviour and a Quorum Decision Mechanism | 2021, CEC | P2021_CEC_127_Ext_01 | CEC'17 test suite | 10000 |
| Hybridizing Cuckoo Search with Naked Mole-rat Algorithm: Adapting for CEC 2017 and CEC 20… | 2021, CEC | P2021_CEC_129_Ext_01 | CEC 2017 Benchmark Suite | 10000 |
| Memetic Differential Evolution Using Coordinate Descent | 2021, CEC | P2021_CEC_138_Ext_01, P2021_CEC_138_Ext_02, P2021_CEC_138_Ext_03 | CEC-2017 benchmark functions (F1, F3-F30) | 10000 |
| A Covariance Matrix Adaptation Evolution Strategy-based Manta Ray Foraging Optimization | 2022, CEC | P2022_CEC_172_Ext_01, P2022_CEC_172_Ext_02, P2022_CEC_172_Ext_03, P2022_CEC_172_Ext_04 (+1 more) | CEC'2017 benchmark function suit | 10000 |
| An Adaptive Version of Differential Evolution for Solving CEC2014, CEC 2017 and CEC 2022 … | 2022, CEC | P2022_CEC_186_Ext_02 | CEC 2017 | 10000 |
| … and 32 more papers (row IDs in `hints.json`) | | | | |

**Check:** ____________ (OK / problem: …)

## 9. Benchmark family CEC 2017 suite (F00090): population_size

**Displayed:** median 100, interquartile range 50 to 100, range 5 to 1000, reported in 44 papers; 32 of them report 100.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Population_Size` |
|---|---|---|---|---|
| Improving Cuckoo Search: Incorporating Changes for CEC 2017 and CEC 2020 Benchmark Proble… | 2020, CEC | P2020_CEC_048_Ext_01, P2020_CEC_048_Ext_02, P2020_CEC_048_Ext_03, P2020_CEC_048_Ext_08 (+5 more) | CEC 2017 Suite | 100; 50 |
| An Enhanced Differential Evolution Algorithm Using a Novel Clustering-based Mutation Oper… | 2021, CEC | P2021_CEC_096_Ext_01, P2021_CEC_096_Ext_02, P2021_CEC_096_Ext_03, P2021_CEC_096_Ext_04 (+176 more) | CEC2017 F1 (Shifted and Rotated Bent Cigar Function); CEC20… | 50 |
| An Enhanced Levy-Based Whale Optimization Algorithm for Global Optimization | 2021, CEC | P2021_CEC_097_Ext_01, P2021_CEC_097_Ext_02 | CEC 2017 test suite | 30 |
| A New Step-Size Adaptation Rule for CMA-ES Based on the Population Midpoint Fitness | 2021, CEC | P2021_CEC_083_Ext_03, P2021_CEC_083_Ext_04, P2021_CEC_083_Ext_05, P2021_CEC_083_Ext_10 (+14 more) | CEC 2017 Special Session and Competition on Real-Parameter … | 100 |
| A Novel Surrogate-guided Jaya Algorithm for the Continuous Numerical Optimization Problems | 2021, CEC | P2021_CEC_084_Ext_01, P2021_CEC_084_Ext_02, P2021_CEC_084_Ext_03, P2021_CEC_084_Ext_04 (+1 more) | CEC 2017 Benchmark Suite | 100 |
| Efficient Feature Selection Method for Histopathological Images Using Modified Golden Eag… | 2021, CEC | P2021_CEC_114_Ext_01, P2021_CEC_114_Ext_02, P2021_CEC_114_Ext_03, P2021_CEC_114_Ext_04 (+2 more) | CEC 2017 Suite (f1, f4, f5, f10, f15, f18, f23) | 100 |
| Genetic Algorithm Assisted HIDMS-PSO: A New Hybrid Algorithm for Global Optimisation | 2021, CEC | P2021_CEC_121_Ext_03, P2021_CEC_121_Ext_04 | CEC'17 | 40 |
| HIDMS-PSO with Bio-inspired Fission-Fusion Behaviour and a Quorum Decision Mechanism | 2021, CEC | P2021_CEC_127_Ext_01 | CEC'17 test suite | 40 |
| Hybridizing Cuckoo Search with Naked Mole-rat Algorithm: Adapting for CEC 2017 and CEC 20… | 2021, CEC | P2021_CEC_129_Ext_01 | CEC 2017 Benchmark Suite | 100 |
| Memetic Differential Evolution Using Coordinate Descent | 2021, CEC | P2021_CEC_138_Ext_01, P2021_CEC_138_Ext_02, P2021_CEC_138_Ext_03 | CEC-2017 benchmark functions (F1, F3-F30) | 100 |
| A Covariance Matrix Adaptation Evolution Strategy-based Manta Ray Foraging Optimization | 2022, CEC | P2022_CEC_172_Ext_01, P2022_CEC_172_Ext_02, P2022_CEC_172_Ext_03, P2022_CEC_172_Ext_04 (+1 more) | CEC'2017 benchmark function suit | 100 |
| An Adaptive Version of Differential Evolution for Solving CEC2014, CEC 2017 and CEC 2022 … | 2022, CEC | P2022_CEC_186_Ext_02 | CEC 2017 | 100 |
| … and 32 more papers (row IDs in `hints.json`) | | | | |

**Check:** ____________ (OK / problem: …)

## 10. Benchmark family WFG (F00093): max_evaluations_or_generations

**Displayed:** median 10000, interquartile range 500 to 10000, range 150 to 1000000, reported in 15 papers; 9 of them report 10000.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Max_Evaluations_or_Generations` |
|---|---|---|---|---|
| Multi/Many-Objective Optimization Via A New Preference Indicator | 2020, CEC | P2020_CEC_052_Ext_04, P2020_CEC_052_Ext_05, P2020_CEC_052_Ext_09, P2020_CEC_052_Ext_10 (+4 more) | WFG1; WFG2 | 500 |
| Riesz s-energy-based Reference Sets for Multi-Objective Optimization | 2020, CEC | P2020_CEC_063_Ext_101, P2020_CEC_063_Ext_102, P2020_CEC_063_Ext_103, P2020_CEC_063_Ext_104 (+56 more) | WFG1; WFG2; WFG3; WFG4 | 10000; 100000 |
| Hypervolume Subset Selection for Triangular and Inverted Triangular Pareto Fronts of Thre… | 2017, FOGA | P2017_FOGA_023_Ext_10 | WFG3 | 1000000 |
| Multiobjective Tree-structured Parzen Estimator for Computationally Expensive Optimizatio… | 2020, GECCO | P2020_GECCO_099_Ext_01, P2020_GECCO_099_Ext_02, P2020_GECCO_099_Ext_03, P2020_GECCO_099_Ext_04 (+20 more) | WFG4; WFG5; WFG6; WFG7; WFG8; WFG9 | 250 |
| On the elicitation of indirect preferences in interactive evolutionary multiple objective… | 2020, GECCO | P2020_GECCO_131_Ext_01, P2020_GECCO_131_Ext_02, P2020_GECCO_131_Ext_03, P2020_GECCO_131_Ext_04 (+5 more) | WFG Benchmark Suite (WFG1-9) | 10000 |
| Interactive evolutionary multiple objective optimization algorithm using a fast calculati… | 2021, GECCO | P2021_GECCO_086_Ext_01, P2021_GECCO_086_Ext_02, P2021_GECCO_086_Ext_03 | WFG Suite (WFG1-9) | 10000 |
| An Improved Pareto Front Modeling Algorithm for Large-scale Many-Objective Optimization | 2022, GECCO | P2022_GECCO_052_Ext_01, P2022_GECCO_052_Ext_03, P2022_GECCO_052_Ext_05, P2022_GECCO_052_Ext_07 (+2 more) | WFG Suite | 10000 |
| Guiding Surrogate-Assisted Multi-Objective Optimisation with Decision Maker Preferences | 2022, GECCO | P2022_GECCO_029_Ext_01, P2022_GECCO_029_Ext_02, P2022_GECCO_029_Ext_03, P2022_GECCO_029_Ext_04 (+14 more) | WFG1; WFG2; WFG3; WFG4; WFG5; WFG6 | 150 |
| MBORE: Multi-objective Bayesian Optimisation by Density-Ratio Estimation | 2022, GECCO | P2022_GECCO_022_Ext_04, P2022_GECCO_022_Ext_05, P2022_GECCO_022_Ext_06, P2022_GECCO_022_Ext_10 (+2 more) | High-dimensional WFG; WFG | 300 |
| Improving the Convergence and Diversity of Evolutionary Algorithms in Biobjective Optimiz… | 2025, GECCO | P2025_GECCO_009_Ext_01, P2025_GECCO_009_Ext_02, P2025_GECCO_009_Ext_03, P2025_GECCO_009_Ext_04 (+23 more) | WFG1; WFG2; WFG3; WFG4; WFG5; WFG6; WFG7; WFG8; WFG9 | 10000; 40000; 5000; 6000; 8000 |
| Model-Adaptive Reference Points Generation based on Gaussian Process for Many-Objective O… | 2025, GECCO | P2025_GECCO_052_Ext_07, P2025_GECCO_052_Ext_08, P2025_GECCO_052_Ext_09 | WFG1; WFG2; WFG9 | 10000 |
| Deep Reinforcement Learning Based Environmental and Mating Selection for Evolutionary Mul… | 2026, GECCO | P2026_GECCO_151_Ext_02 | WFG Suite | 10000 |
| … and 3 more papers (row IDs in `hints.json`) | | | | |

**Check:** ____________ (OK / problem: …)

## 11. Benchmark family mnist (F00097): max_evaluations_or_generations

**Displayed:** median 100, interquartile range 40 to 400, range 30 to 10000, reported in 6 papers; 1 of them report 10000.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Max_Evaluations_or_Generations` |
|---|---|---|---|---|
| Quantum-Inspired Evolutionary Algorithm for Convolutional Neural Networks Architecture Se… | 2020, CEC | P2020_CEC_060_Ext_01, P2020_CEC_060_Ext_04, P2020_CEC_060_Ext_07 | MNIST | 30 |
| Exploring the Evolution of GANs through Quality Diversity | 2020, GECCO | P2020_GECCO_032_Ext_01, P2020_GECCO_032_Ext_02, P2020_GECCO_032_Ext_03 | MNIST | 50 |
| Genetic Adversarial Training of Decision Trees | 2021, GECCO | P2021_GECCO_066_Ext_07, P2021_GECCO_066_Ext_08, P2021_GECCO_066_Ext_09 | mnist; mnist-1-5; mnist-2-6 | 100 |
| Semi-Supervised Learning with Coevolutionary Generative Adversarial Networks | 2023, GECCO | P2023_GECCO_080_Ext_01, P2023_GECCO_080_Ext_03 | MNIST | 100; 10000 |
| Evolutionary Data Subset Selection for Class-Incremental Learning on Memory-Constrained S… | 2024, GECCO | P2024_GECCO_008_Ext_01, P2024_GECCO_008_Ext_02 | MNIST (Class-incremental); MNIST (Non-incremental) | 40; 400 |
| Generating High-Dimensional Prototypes with a Classifier System by Evolving in Latent Spa… | 2024, GECCO | P2024_GECCO_101_Ext_01, P2024_GECCO_101_Ext_03, P2024_GECCO_101_Ext_05 | MNIST | 500 |

**Check:** ____________ (OK / problem: …)

## 12. Benchmark family mnist (F00097): population_size

**Displayed:** median 100, interquartile range 10 to 100, range 9 to 12800, reported in 6 papers; 3 of them report 100.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Population_Size` |
|---|---|---|---|---|
| Quantum-Inspired Evolutionary Algorithm for Convolutional Neural Networks Architecture Se… | 2020, CEC | P2020_CEC_060_Ext_01, P2020_CEC_060_Ext_04, P2020_CEC_060_Ext_07 | MNIST | 30 |
| Exploring the Evolution of GANs through Quality Diversity | 2020, GECCO | P2020_GECCO_032_Ext_01, P2020_GECCO_032_Ext_02, P2020_GECCO_032_Ext_03 | MNIST | 10 |
| Genetic Adversarial Training of Decision Trees | 2021, GECCO | P2021_GECCO_066_Ext_07, P2021_GECCO_066_Ext_08, P2021_GECCO_066_Ext_09 | mnist; mnist-1-5; mnist-2-6 | 100 |
| Semi-Supervised Learning with Coevolutionary Generative Adversarial Networks | 2023, GECCO | P2023_GECCO_080_Ext_01, P2023_GECCO_080_Ext_03 | MNIST | 100; 9 |
| Evolutionary Data Subset Selection for Class-Incremental Learning on Memory-Constrained S… | 2024, GECCO | P2024_GECCO_008_Ext_01, P2024_GECCO_008_Ext_02 | MNIST (Class-incremental); MNIST (Non-incremental) | 100 |
| Generating High-Dimensional Prototypes with a Classifier System by Evolving in Latent Spa… | 2024, GECCO | P2024_GECCO_101_Ext_01, P2024_GECCO_101_Ext_03, P2024_GECCO_101_Ext_05 | MNIST | 12800 |

**Check:** ____________ (OK / problem: …)

## 13. Benchmark family CEC 2013 suite (F00135): dimensionality

**Displayed:** median 50, interquartile range 30 to 1000, range 1 to 100000, reported in 16 papers.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Dimensionality` |
|---|---|---|---|---|
| A Knowledge Transfer-Based Evolutionary Algorithm for Multimodal Optimization | 2021, CEC | P2021_CEC_078_Ext_01, P2021_CEC_078_Ext_02, P2021_CEC_078_Ext_03, P2021_CEC_078_Ext_04 (+136 more) | F1 (CEC'2013 Niching Benchmark Suite); F10 (CEC'2013 Nichin… | 10D; 1D; 20D; 2D; 3D; 5D |
| A Modified APSODEE for Large Scale Optimization | 2021, CEC | P2021_CEC_080_Ext_01, P2021_CEC_080_Ext_02, P2021_CEC_080_Ext_03, P2021_CEC_080_Ext_04 (+116 more) | CEC 2013 F1; CEC 2013 F10; CEC 2013 F11; CEC 2013 F12; CEC … | 1000D |
| A New Step-Size Adaptation Rule for CMA-ES Based on the Population Midpoint Fitness | 2021, CEC | P2021_CEC_083_Ext_01, P2021_CEC_083_Ext_02, P2021_CEC_083_Ext_08, P2021_CEC_083_Ext_09 (+8 more) | CEC 2013 Special Session and Competition on Real-Parameter … | 30D; 50D |
| A Step-Size Adaptive Hill-Climbing Algorithm for Local Search | 2021, CEC | P2021_CEC_088_Ext_01, P2021_CEC_088_Ext_02, P2021_CEC_088_Ext_03, P2021_CEC_088_Ext_04 (+2 more) | CEC'2013 Test Suite (28 functions) | 50D |
| Large Scale Distributed Optimization using Apache Spark: Distributed Scalable Shade-Bat (… | 2021, CEC | P2021_CEC_134_Ext_02, P2021_CEC_134_Ext_03 | CEC 2013 LSGO benchmark function suite | 1000D, 2000D |
| Machine Learning for Determining the Transition Point in Hybrid Metaheuristics | 2021, CEC | P2021_CEC_137_Ext_01, P2021_CEC_137_Ext_02 | CEC'13 benchmark functions (28 functions) | 30D |
| Random Learning Particle Swarm Optimization with Quasi-Newton Exploitation Mechanism | 2022, CEC | P2022_CEC_227_Ext_01, P2022_CEC_227_Ext_02 | CEC-2013 Suite (F1-F28) | 30D; 50D |
| Restructuring Particle Swarm Optimization algorithm based on linear system theory | 2022, CEC | P2022_CEC_232_Ext_01, P2022_CEC_232_Ext_02, P2022_CEC_232_Ext_03, P2022_CEC_232_Ext_04 (+1 more) | CEC 2013 Benchmark Functions | 50D |
| Solving IEEE CEC-2013 Real Parameter Optimization Problems using Harmony Search Algorithm | 2022, CEC | P2022_CEC_236_Ext_01 | CEC-2013 Real Parameter Optimization Test Suite | 2D, 5D, 10D, 30D, 50D, 100D |
| A Data-centric Approach to Parameter Tuning, an Application to Differential Evolution | 2023, CEC | P2023_CEC_248_Ext_01 | IEEE CEC'13 benchmark suite | 30D |
| Block Differential Evolution | 2023, CEC | P2023_CEC_269_Ext_01, P2023_CEC_269_Ext_02 | CEC-2013 LSGO Benchmark Suite | 1000D, 10000D, 100000D |
| Opposition-Based Jellyfish Search for Feature Selection | 2023, CEC | P2023_CEC_311_Ext_01 | CEC'2013 Large-Scale Global Optimization benchmark | 1000D |
| … and 4 more papers (row IDs in `hints.json`) | | | | |

**Check:** ____________ (OK / problem: …)

## 14. Benchmark family CEC 2013 suite (F00135): population_size

**Displayed:** median 100, interquartile range 100 to 100, range 10 to 1000, reported in 22 papers; 17 of them report 100.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Population_Size` |
|---|---|---|---|---|
| A Knowledge Transfer-Based Evolutionary Algorithm for Multimodal Optimization | 2021, CEC | P2021_CEC_078_Ext_01, P2021_CEC_078_Ext_02, P2021_CEC_078_Ext_03, P2021_CEC_078_Ext_04 (+136 more) | F1 (CEC'2013 Niching Benchmark Suite); F10 (CEC'2013 Nichin… | 100 |
| A Modified APSODEE for Large Scale Optimization | 2021, CEC | P2021_CEC_080_Ext_01, P2021_CEC_080_Ext_02, P2021_CEC_080_Ext_03, P2021_CEC_080_Ext_04 (+116 more) | CEC 2013 F1; CEC 2013 F10; CEC 2013 F11; CEC 2013 F12; CEC … | 100 |
| A New Step-Size Adaptation Rule for CMA-ES Based on the Population Midpoint Fitness | 2021, CEC | P2021_CEC_083_Ext_01, P2021_CEC_083_Ext_02, P2021_CEC_083_Ext_08, P2021_CEC_083_Ext_09 (+8 more) | CEC 2013 Special Session and Competition on Real-Parameter … | 100 |
| An Exploration-only Exploitation-only Hybrid for Large Scale Global Optimization | 2021, CEC | P2021_CEC_099_Ext_02 | CEC 2013 LSGO Suite | 100 |
| A Step-Size Adaptive Hill-Climbing Algorithm for Local Search | 2021, CEC | P2021_CEC_088_Ext_01, P2021_CEC_088_Ext_02, P2021_CEC_088_Ext_03, P2021_CEC_088_Ext_04 (+8 more) | CEC'2013 Test Suite (15 functions for large-scale global op… | 100 |
| Cooperative Chaotic Evolution | 2021, CEC | P2021_CEC_107_Ext_01, P2021_CEC_107_Ext_02, P2021_CEC_107_Ext_03, P2021_CEC_107_Ext_04 | CEC 2013 test suite (28 functions) | 50 |
| Large Scale Distributed Optimization using Apache Spark: Distributed Scalable Shade-Bat (… | 2021, CEC | P2021_CEC_134_Ext_01, P2021_CEC_134_Ext_02, P2021_CEC_134_Ext_03 | CEC 2013 LSGO benchmark function suite | 100; 1000 |
| Machine Learning for Determining the Transition Point in Hybrid Metaheuristics | 2021, CEC | P2021_CEC_137_Ext_01, P2021_CEC_137_Ext_02 | CEC'13 benchmark functions (28 functions) | 100 |
| A Multifactorial Cellular Genetic Algorithm for Multimodal Multitask Optimization | 2022, CEC | P2022_CEC_175_Ext_01, P2022_CEC_175_Ext_02 | CEC'2013 Multimodal Optimization Benchmark | 50 |
| Random Learning Particle Swarm Optimization with Quasi-Newton Exploitation Mechanism | 2022, CEC | P2022_CEC_227_Ext_01, P2022_CEC_227_Ext_02 | CEC-2013 Suite (F1-F28) | 100 |
| Restructuring Particle Swarm Optimization algorithm based on linear system theory | 2022, CEC | P2022_CEC_232_Ext_01, P2022_CEC_232_Ext_02, P2022_CEC_232_Ext_03, P2022_CEC_232_Ext_04 (+1 more) | CEC 2013 Benchmark Functions | 30 |
| Solving IEEE CEC-2013 Real Parameter Optimization Problems using Harmony Search Algorithm | 2022, CEC | P2022_CEC_236_Ext_01 | CEC-2013 Real Parameter Optimization Test Suite | 100 |
| … and 10 more papers (row IDs in `hints.json`) | | | | |

**Check:** ____________ (OK / problem: …)

## 15. Benchmark family Traveling Salesman Problem (F00160): max_evaluations_or_generations

**Displayed:** median 10000, interquartile range 10000 to 10000, range 80 to 5000000, reported in 5 papers; 3 of them report 10000.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Max_Evaluations_or_Generations` |
|---|---|---|---|---|
| An Adaptive and Near Parameter-Free BRKGA Using Q-Learning Method | 2021, CEC | P2021_CEC_093_Ext_01, P2021_CEC_093_Ext_02, P2021_CEC_093_Ext_03 | Traveling Salesman Problem (TSP) | 10000 |
| On the Potential of Normalized TSP Features for Automated Algorithm Selection | 2021, FOGA | P2021_FOGA_054_Ext_02 | Traveling Salesperson Problem (FOGA2019) | 10000 |
| Evolutionary Algorithm with Cross-Generation Environmental Selection for Traveling Salesm… | 2024, GECCO | P2024_GECCO_010_Ext_01, P2024_GECCO_010_Ext_02, P2024_GECCO_010_Ext_03 | Traveling Salesman Problem | 10000 |
| Greedy Strategies to Improve Phased Genetic Programming When Applied Directly to the Trav… | 2024, GECCO | P2024_GECCO_020_Ext_01, P2024_GECCO_020_Ext_02, P2024_GECCO_020_Ext_03, P2024_GECCO_020_Ext_04 (+2 more) | Traveling Salesman Problem | 100000; 500000; 5000000 |
| A Comparative Study of Large-Scale Variants of CMA-ES | 2018, PPSN | P2018_PPSN_002_Ext_06 | Traveling Salesman Problem | 80 |

**Check:** ____________ (OK / problem: …)

## 16. Benchmark family CEC 2015 suite (F00244): dimensionality

**Displayed:** median 30, interquartile range 10 to 50, range 10 to 100, reported in 5 papers.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Dimensionality` |
|---|---|---|---|---|
| Adaptive Multi-subpopulation based Differential Evolution for Global Optimization | 2022, CEC | P2022_CEC_183_Ext_01 | CEC'2015 Suite (F1-F15) | 30D, 50D, 100D |
| Differential Evolution with Clustering-based Niching and Adaptive Mutation for Global Opt… | 2023, CEC | P2023_CEC_279_Ext_01, P2023_CEC_279_Ext_02 | CEC'2015 test suite (F1-F15) | 30D, 50D, 100D |
| Differential Evolution with Fitness-based Niching and Adaptive Mutation for Global Optimi… | 2023, CEC | P2023_CEC_280_Ext_01, P2023_CEC_280_Ext_02, P2023_CEC_280_Ext_03, P2023_CEC_280_Ext_04 (+1 more) | CEC 2015 Benchmark Suite | 30D, 50D, 100D |
| Generalization Ability of Feature-based Performance Prediction Models: A Statistical Anal… | 2024, CEC | P2024_CEC_392_Ext_04 | CEC 2015 | 10D |
| SELECTOR: Selecting a Representative Benchmark Suite for Reproducible Statistical Compari… | 2022, GECCO | P2022_GECCO_015_Ext_04, P2022_GECCO_015_Ext_09, P2022_GECCO_015_Ext_14 | CEC2015 | 10D |

**Check:** ____________ (OK / problem: …)

## 17. Benchmark family griewank (F00294): max_evaluations_or_generations

**Displayed:** median 1000, interquartile range 300 to 10000, range 200 to 10000, reported in 8 papers; 3 of them report 10000.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Max_Evaluations_or_Generations` |
|---|---|---|---|---|
| An Anisotropic Expected Improvement Criterion for Kriging-Assisted Evolutionary Computati… | 2023, CEC | P2023_CEC_261_Ext_04 | Griewank | 1000 |
| BSO-AL: Brain Storm Optimization Algorithm with Adaptive Learning Strategy | 2023, CEC | P2023_CEC_018_Ext_04, P2023_CEC_018_Ext_11, P2023_CEC_018_Ext_18, P2023_CEC_018_Ext_25 | Griewank | 500 |
| Asymptotic Convergence Rates for Averaging Strategies | 2021, FOGA | P2021_FOGA_047_Ext_07 | Griewank function | 10000 |
| Distributed Random Walks for Fitness Landscape Analysis | 2020, GECCO | P2020_GECCO_079_Ext_09, P2020_GECCO_079_Ext_10, P2020_GECCO_079_Ext_11, P2020_GECCO_079_Ext_12 (+4 more) | Griewank | 10000 |
| On detecting the novelties in metaphor-based algorithms | 2021, GECCO | P2021_GECCO_028_Ext_01, P2021_GECCO_028_Ext_06 | Griewank | 200 |
| Progressive Sampling Surrogate-Assisted Particle Swarm Optimization for Large-Scale Expen… | 2022, GECCO | P2022_GECCO_073_Ext_05, P2022_GECCO_073_Ext_15, P2022_GECCO_073_Ext_25, P2022_GECCO_073_Ext_35 (+1 more) | Griewank (F5) | 1000 |
| Using Variable Interaction Graphs to Improve Particle Swarm Optimization | 2025, GECCO | P2025_GECCO_017_Ext_13, P2025_GECCO_017_Ext_14 | Griewank | 300 |
| Performance of proposed PSO on benchmark functions | 2015, PReMI | P2015_PReMI_060_Ext_08 | Griewank | 10000 |

**Check:** ____________ (OK / problem: …)

## 18. Benchmark family griewank (F00294): population_size

**Displayed:** median 100, interquartile range 50 to 100, range 50 to 100, reported in 8 papers; 5 of them report 100.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Population_Size` |
|---|---|---|---|---|
| An Anisotropic Expected Improvement Criterion for Kriging-Assisted Evolutionary Computati… | 2023, CEC | P2023_CEC_261_Ext_04 | Griewank | 50 |
| BSO-AL: Brain Storm Optimization Algorithm with Adaptive Learning Strategy | 2023, CEC | P2023_CEC_018_Ext_04, P2023_CEC_018_Ext_11, P2023_CEC_018_Ext_18, P2023_CEC_018_Ext_25 | Griewank | 100 |
| Asymptotic Convergence Rates for Averaging Strategies | 2021, FOGA | P2021_FOGA_047_Ext_07 | Griewank function | 100 |
| Distributed Random Walks for Fitness Landscape Analysis | 2020, GECCO | P2020_GECCO_079_Ext_09, P2020_GECCO_079_Ext_10, P2020_GECCO_079_Ext_11, P2020_GECCO_079_Ext_12 (+4 more) | Griewank | 100 |
| On detecting the novelties in metaphor-based algorithms | 2021, GECCO | P2021_GECCO_028_Ext_01, P2021_GECCO_028_Ext_06 | Griewank | 50 |
| Progressive Sampling Surrogate-Assisted Particle Swarm Optimization for Large-Scale Expen… | 2022, GECCO | P2022_GECCO_073_Ext_05, P2022_GECCO_073_Ext_15, P2022_GECCO_073_Ext_25, P2022_GECCO_073_Ext_35 (+1 more) | Griewank (F5) | 100 |
| Using Variable Interaction Graphs to Improve Particle Swarm Optimization | 2025, GECCO | P2025_GECCO_017_Ext_13, P2025_GECCO_017_Ext_14 | Griewank | 50 |
| Performance of proposed PSO on benchmark functions | 2015, PReMI | P2015_PReMI_060_Ext_08 | Griewank | 100 |

**Check:** ____________ (OK / problem: …)

## 19. Benchmark family NK landscape (F00299): population_size

**Displayed:** median 100, interquartile range 100 to 100, range 1 to 400, reported in 14 papers; 10 of them report 100.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Population_Size` |
|---|---|---|---|---|
| Random Walks on Local Optima Networks | 2023, CEC | P2023_CEC_062_Ext_01 | NK landscape | 100 |
| Partition Crossover for Pseudo-Boolean Optimization | 2015, FOGA | P2015_FOGA_014_Ext_01, P2015_FOGA_014_Ext_02, P2015_FOGA_014_Ext_03, P2015_FOGA_014_Ext_04 (+4 more) | Adjacent NK Landscape; Random NK Landscape | 50 |
| Convergence of Factored Evolutionary Algorithms | 2017, FOGA | P2017_FOGA_021_Ext_07 | NK Landscape (N=25, K=5) | 400 |
| Partition Crossover can Linearize Local Optima Lattices of k-bounded Pseudo-Boolean Funct… | 2023, FOGA | P2023_FOGA_067_Ext_01, P2023_FOGA_067_Ext_02, P2023_FOGA_067_Ext_03, P2023_FOGA_067_Ext_04 | Adjacent NK Landscape (N=30, k=3); Adjacent NK Landscape (N… | 100 |
| Comparative Mixing for DSMGA-II | 2020, GECCO | P2020_GECCO_073_Ext_04, P2020_GECCO_073_Ext_10, P2020_GECCO_073_Ext_16, P2020_GECCO_073_Ext_22 (+1 more) | NK-landscapes | 100 |
| Multi-layer local optima networks for the analysis of advanced local search-based algorit… | 2020, GECCO | P2020_GECCO_087_Ext_01, P2020_GECCO_087_Ext_02, P2020_GECCO_087_Ext_03 | NK-landscape | 100 |
| Surrogate-assisted Multi-objective Combinatorial Optimization based on Decomposition and … | 2020, GECCO | P2020_GECCO_105_Ext_01, P2020_GECCO_105_Ext_02, P2020_GECCO_105_Ext_03, P2020_GECCO_105_Ext_04 (+1 more) | Bi-objective NK Landscapes | 50 |
| Understanding Transforms of Pseudo-Boolean Functions | 2020, GECCO | P2020_GECCO_142_Ext_03 | NK-Landscapes | 100 |
| A Graph Coloring based Parallel Hill Climber for Large-scale NK-landscapes | 2021, GECCO | P2021_GECCO_022_Ext_01, P2021_GECCO_022_Ext_02, P2021_GECCO_022_Ext_03, P2021_GECCO_022_Ext_04 | NK-landscapes | 100 |
| Local Search Pivoting Rules and the Landscape Global Structure | 2021, GECCO | P2021_GECCO_083_Ext_01, P2021_GECCO_083_Ext_02, P2021_GECCO_083_Ext_03, P2021_GECCO_083_Ext_04 (+1 more) | NK landscapes | 100 |
| Iterated Local Search with Perturbation based on Variables Interaction for Pseudo-Boolean… | 2022, GECCO | P2022_GECCO_067_Ext_01, P2022_GECCO_067_Ext_02, P2022_GECCO_067_Ext_03, P2022_GECCO_067_Ext_04 | Adjacent NK landscapes; Random NK landscapes | 1 |
| Multi-objective NK Landscapes with Heterogeneous Objectives | 2022, GECCO | P2022_GECCO_019_Ext_01 | Heterogeneous Bi-objective NK Landscapes | 100 |
| … and 2 more papers (row IDs in `hints.json`) | | | | |

**Check:** ____________ (OK / problem: …)

## 20. Benchmark family BBOB (COCO) (F00434): dimensionality

**Displayed:** median 5, interquartile range 3 to 10, range 2 to 320, reported in 29 papers.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Dimensionality` |
|---|---|---|---|---|
| Generalization Ability of Feature-based Performance Prediction Models: A Statistical Anal… | 2024, CEC | P2024_CEC_392_Ext_01 | BBOB | 10D |
| Curing ill-Conditionality via Representation-Agnostic Distance-Driven Perturbations | 2023, FOGA | P2023_FOGA_060_Ext_05, P2023_FOGA_060_Ext_06, P2023_FOGA_060_Ext_07 | COCO/BBOB-MIXINT suite | 40D |
| Neural Networks as Black-Box Benchmark Functions Optimized for Exploratory Landscape Feat… | 2023, FOGA | P2023_FOGA_066_Ext_02, P2023_FOGA_066_Ext_03, P2023_FOGA_066_Ext_04, P2023_FOGA_066_Ext_05 (+2 more) | BBOB Suite; NN-imitated BBOB Suite | 2D, 3D |
| Analyzing Adaptive Parameter Landscapes in Parameter Adaptation Methods for Differential … | 2020, GECCO | P2020_GECCO_129_Ext_01, P2020_GECCO_129_Ext_02, P2020_GECCO_129_Ext_03, P2020_GECCO_129_Ext_04 (+2 more) | BBOB f1 (Sphere function); BBOB f22 (Gallagher's Gaussian 2… | 20D |
| Designing parallelism in Surrogate-assisted multiobjective optimization based on decompos… | 2020, GECCO | P2020_GECCO_152_Ext_01, P2020_GECCO_152_Ext_02, P2020_GECCO_152_Ext_03, P2020_GECCO_152_Ext_04 (+3 more) | bbob-biobj f1-f1 (Sphere-Sphere); bbob-biobj f1-f20 (Sphere… | 10D |
| Expected Improvement versus Predicted Value in Surrogate-Based Optimization | 2020, GECCO | P2020_GECCO_112_Ext_01, P2020_GECCO_112_Ext_02, P2020_GECCO_112_Ext_03, P2020_GECCO_112_Ext_04 | Rastrigin (BBOB F3); Sharp Ridge (BBOB F13) | 2D, 3D, 5D, 10D |
| Integrated vs. Sequential Approaches for Selecting and Tuning CMA-ES Variants | 2020, GECCO | P2020_GECCO_136_Ext_01, P2020_GECCO_136_Ext_02 | BBOB F12; BBOB Suite | 5D |
| Landscape-Aware Fixed-Budget Performance Regression and Algorithm Selection for Modular C… | 2020, GECCO | P2020_GECCO_162_Ext_01, P2020_GECCO_162_Ext_02, P2020_GECCO_162_Ext_03, P2020_GECCO_162_Ext_04 (+20 more) | BBOB Testbed | 5D |
| Towards Dynamic Algorithm Selection for Numerical Black-Box Optimization: Investigating B… | 2020, GECCO | P2020_GECCO_137_Ext_01, P2020_GECCO_137_Ext_02, P2020_GECCO_137_Ext_03 | BBOB noiseless suite; BBOB noiseless suite (Function 12); B… | 10D; 3D; 5D |
| The Impact of Hyper-Parameter Tuning for Landscape-Aware Performance Regression and Algor… | 2021, GECCO | P2021_GECCO_038_Ext_01, P2021_GECCO_038_Ext_02, P2021_GECCO_038_Ext_03, P2021_GECCO_038_Ext_04 | BBOB noiseless testbed | 5D |
| A Collection of Deep Learning-based Feature-Free Approaches for Characterizing Single-Obj… | 2022, GECCO | P2022_GECCO_059_Ext_01, P2022_GECCO_059_Ext_02, P2022_GECCO_059_Ext_03 | BBOB Suite | 2D, 3D, 5D, 10D |
| A Two-phase Framework with a Bézier Simplex-based Interpolation Method for Computationall… | 2022, GECCO | P2022_GECCO_064_Ext_01, P2022_GECCO_064_Ext_02 | 55 bi-objective BBOB problems | 2D, 3D, 5D, 10D, 20D |
| … and 17 more papers (row IDs in `hints.json`) | | | | |

**Check:** ____________ (OK / problem: …)

## 21. Benchmark family OneMax (F00445): population_size

**Displayed:** median 2, interquartile range 1 to 100, range 1 to 40000, reported in 32 papers; 11 of them report 100.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Population_Size` |
|---|---|---|---|---|
| (1+1) EA on Generalized Dynamic OneMax | 2015, FOGA | P2015_FOGA_001_Ext_01 | Generalized Dynamic OneMax | 1 |
| Efficient Optimisation of Noisy Fitness Functions with Population-based Evolutionary Algo… | 2015, FOGA | P2015_FOGA_005_Ext_01, P2015_FOGA_005_Ext_03, P2015_FOGA_005_Ext_04, P2015_FOGA_005_Ext_06 (+1 more) | ONEMAX; ONEMAX (Additive Exponential Noise); ONEMAX (Additi… | 100 |
| Fixed Budget Performance of the (1+1) EA on Linear Functions | 2015, FOGA | P2015_FOGA_008_Ext_02, P2015_FOGA_008_Ext_03 | OneMax | 1 |
| Run-Time Analysis of Population-Based Evolutionary Algorithm in Noisy Environments | 2015, FOGA | P2015_FOGA_015_Ext_01, P2015_FOGA_015_Ext_02 | Onemax; Onemax with Noise | 100 |
| Analysis of the (1+1) EA on Subclasses of Linear Functions under Uniform and Linear Const… | 2017, FOGA | P2017_FOGA_019_Ext_01, P2017_FOGA_019_Ext_05 | OneMax under linear constraint; OneMax under uniform constr… | 1 |
| An Application of Stochastic Differential Equations to Evolutionary Algorithms | 2017, FOGA | P2017_FOGA_018_Ext_03, P2017_FOGA_018_Ext_04 | OneMax | 1 |
| Lower Bounds on the Run Time of the Univariate Marginal Distribution Algorithm on OneMax | 2017, FOGA | P2017_FOGA_025_Ext_01 | OneMax | 100 |
| Resampling vs Recombination: a Statistical Run Time Estimation | 2017, FOGA | P2017_FOGA_030_Ext_01, P2017_FOGA_030_Ext_02, P2017_FOGA_030_Ext_03, P2017_FOGA_030_Ext_04 | OneMax | 100 |
| Runtime Analysis of a Discrete Particle Swarm Optimization Algorithm on Sorting and OneMax | 2017, FOGA | P2017_FOGA_031_Ext_02 | OneMax | 1 |
| Sharp Bounds on the Runtime of the (1+1) EA via Drift Analysis and Analytic Combinatorial… | 2019, FOGA | P2019_FOGA_043_Ext_01 | OneMax | 1 |
| The Benefits and Limitations of Voting Mechanisms in Evolutionary Optimisation | 2019, FOGA | P2019_FOGA_045_Ext_01, P2019_FOGA_045_Ext_03, P2019_FOGA_045_Ext_05, P2019_FOGA_045_Ext_06 (+4 more) | Noisy OneMax; OneMax | 100 |
| Automatic Adaptation of Hypermutation Rates for Multimodal Optimisation | 2021, FOGA | P2021_FOGA_048_Ext_01, P2021_FOGA_048_Ext_02 | OneMax | 1 |
| … and 20 more papers (row IDs in `hints.json`) | | | | |

**Check:** ____________ (OK / problem: …)

## 22. Benchmark family Jump (F00465): population_size

**Displayed:** median 100, interquartile range 1 to 100, range 1 to 32768, reported in 12 papers; 7 of them report 100.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Population_Size` |
|---|---|---|---|---|
| On the Black-Box Complexity of Example Functions: The Real Jump Function | 2015, FOGA | P2015_FOGA_012_Ext_01 | Jumpk function (Jk) | 1 |
| An Exponential Lower Bound for the Runtime of the Compact Genetic Algorithm on Jump Funct… | 2019, FOGA | P2019_FOGA_033_Ext_01 | Jump Functions | 100 |
| The Benefits and Limitations of Voting Mechanisms in Evolutionary Optimisation | 2019, FOGA | P2019_FOGA_045_Ext_02 | Jump | 100 |
| Automatic Adaptation of Hypermutation Rates for Multimodal Optimisation | 2021, FOGA | P2021_FOGA_048_Ext_07, P2021_FOGA_048_Ext_08 | Jump_k | 1 |
| Do Additional Optima Speed Up Evolutionary Algorithms? | 2021, FOGA | P2021_FOGA_050_Ext_03 | Jump | 1 |
| On Crossing Fitness Valleys with Majority-Vote Crossover and Estimation-of-Distribution A… | 2021, FOGA | P2021_FOGA_053_Ext_01, P2021_FOGA_053_Ext_02, P2021_FOGA_053_Ext_03, P2021_FOGA_053_Ext_04 (+2 more) | JumpOffset; JumpOffsetSpike | 3 |
| Does Comma Selection Help To Cope With Local Optima? | 2020, GECCO | P2020_GECCO_038_Ext_01, P2020_GECCO_038_Ext_02 | Jump Function | 100 |
| From Understanding Genetic Drift to a Smart-Restart Parameter-less Compact Genetic Algori… | 2020, GECCO | P2020_GECCO_040_Ext_03, P2020_GECCO_040_Ext_07, P2020_GECCO_040_Ext_11 | Jump | 100; 32768 |
| On the Choice of the Parameter Control Mechanism in the (1+(̵, ̵)) Genetic Algorithm | 2020, GECCO | P2020_GECCO_161_Ext_03, P2020_GECCO_161_Ext_04, P2020_GECCO_161_Ext_05 | Jump_k | 100 |
| Self-Adjusting Evolutionary Algorithms for Multimodal Optimization | 2020, GECCO | P2020_GECCO_110_Ext_01, P2020_GECCO_110_Ext_02 | Jump | 1 |
| The (1 + (̢, ̢)) GA Is Even Faster on Multimodal Problems | 2020, GECCO | P2020_GECCO_010_Ext_01 | Jump functions | 100 |
| Parent Selection Mechanisms in Elitist Crossover-Based Algorithms | 2026, GECCO | P2026_GECCO_107_Ext_01 | Jump_k | 100 |

**Check:** ____________ (OK / problem: …)

## 23. Benchmark family TSPLIB (F00499): max_evaluations_or_generations

**Displayed:** median 10000, interquartile range 10000 to 10000, range 1000 to 500000, reported in 9 papers; 6 of them report 10000.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Max_Evaluations_or_Generations` |
|---|---|---|---|---|
| Computing Diverse Sets of High Quality TSP Tours by EAX-Based Evolutionary Diversity Opti… | 2021, FOGA | P2021_FOGA_049_Ext_01, P2021_FOGA_049_Ext_02, P2021_FOGA_049_Ext_03, P2021_FOGA_049_Ext_04 | Traveling Salesperson Problem (TSPlib) | 500000 |
| Evolving Diverse Sets of Tours for the Travelling Salesperson Problem | 2020, GECCO | P2020_GECCO_037_Ext_07, P2020_GECCO_037_Ext_08, P2020_GECCO_037_Ext_09, P2020_GECCO_037_Ext_10 (+2 more) | TSPlib (eil51, eil76, eil101) | 10000 |
| Why Many Travelling Salesman Problem Instances Are Easier Than You Think | 2020, GECCO | P2020_GECCO_135_Ext_01, P2020_GECCO_135_Ext_02, P2020_GECCO_135_Ext_03, P2020_GECCO_135_Ext_04 (+2 more) | att532; u2319 | 10000 |
| An Efficient Implementation of Iterative Partial Transcription for the Traveling Salesman… | 2021, GECCO | P2021_GECCO_055_Ext_01, P2021_GECCO_055_Ext_02, P2021_GECCO_055_Ext_03, P2021_GECCO_055_Ext_04 (+6 more) | ali535; pcb3038; pla7397; pr1002; pr2392 | 10000 |
| Partial-ACO as a GA Mutation Operator Applied to TSP Instances | 2021, GECCO | P2021_GECCO_015_Ext_01, P2021_GECCO_015_Ext_02, P2021_GECCO_015_Ext_03, P2021_GECCO_015_Ext_04 (+6 more) | lin318; pcb442; pr1002; pr2392; rat783 | 100000 |
| A new Ant Colony Optimization metaheuristic based on Pheromone guided Local Search instea… | 2022, GECCO | P2022_GECCO_057_Ext_01, P2022_GECCO_057_Ext_02, P2022_GECCO_057_Ext_03, P2022_GECCO_057_Ext_04 (+4 more) | berlin52; eil51; kroA200; pcb442 | 1000; 10000; 1500 |
| Niching-based Evolutionary Diversity Optimization for the Traveling Salesperson Problem | 2022, GECCO | P2022_GECCO_024_Ext_01, P2022_GECCO_024_Ext_02, P2022_GECCO_024_Ext_03, P2022_GECCO_024_Ext_04 | TSPLIB | 10000 |
| Diversity Optimization for the Detection and Concealment of Spatially Defined Communicati… | 2023, GECCO | P2023_GECCO_060_Ext_01, P2023_GECCO_060_Ext_02, P2023_GECCO_060_Ext_03 | AMASF (TSPLIB instances: ulysses16, bays29, berlin52, st70,… | 10000 |
| Vehicle Routing Problem with Resource-Constrained Pickup and Delivery: A Heuristic-Inform… | 2026, GECCO | P2026_GECCO_139_Ext_01, P2026_GECCO_139_Ext_02, P2026_GECCO_139_Ext_03, P2026_GECCO_139_Ext_04 (+2 more) | TSPlib-derived VRP-RPD Benchmarks | 2000; 5000 |

**Check:** ____________ (OK / problem: …)

## 24. Benchmark family TSPLIB (F00499): population_size

**Displayed:** median 100, interquartile range 50 to 200, range 5 to 16384, reported in 9 papers; 3 of them report 100.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Population_Size` |
|---|---|---|---|---|
| Computing Diverse Sets of High Quality TSP Tours by EAX-Based Evolutionary Diversity Opti… | 2021, FOGA | P2021_FOGA_049_Ext_01, P2021_FOGA_049_Ext_02, P2021_FOGA_049_Ext_03, P2021_FOGA_049_Ext_04 | Traveling Salesperson Problem (TSPlib) | 50 |
| Evolving Diverse Sets of Tours for the Travelling Salesperson Problem | 2020, GECCO | P2020_GECCO_037_Ext_07, P2020_GECCO_037_Ext_08, P2020_GECCO_037_Ext_09, P2020_GECCO_037_Ext_10 (+2 more) | TSPlib (eil51, eil76, eil101) | 100 |
| Why Many Travelling Salesman Problem Instances Are Easier Than You Think | 2020, GECCO | P2020_GECCO_135_Ext_01, P2020_GECCO_135_Ext_02, P2020_GECCO_135_Ext_03, P2020_GECCO_135_Ext_04 (+2 more) | att532; u2319 | 16384; 300 |
| An Efficient Implementation of Iterative Partial Transcription for the Traveling Salesman… | 2021, GECCO | P2021_GECCO_055_Ext_01, P2021_GECCO_055_Ext_02, P2021_GECCO_055_Ext_03, P2021_GECCO_055_Ext_04 (+6 more) | ali535; pcb3038; pla7397; pr1002; pr2392 | 100 |
| Partial-ACO as a GA Mutation Operator Applied to TSP Instances | 2021, GECCO | P2021_GECCO_015_Ext_01, P2021_GECCO_015_Ext_02, P2021_GECCO_015_Ext_03, P2021_GECCO_015_Ext_04 (+6 more) | lin318; pcb442; pr1002; pr2392; rat783 | 128 |
| A new Ant Colony Optimization metaheuristic based on Pheromone guided Local Search instea… | 2022, GECCO | P2022_GECCO_057_Ext_01, P2022_GECCO_057_Ext_02, P2022_GECCO_057_Ext_03, P2022_GECCO_057_Ext_04 (+4 more) | berlin52; eil51; kroA200; pcb442 | 10; 200; 25; 442 |
| Niching-based Evolutionary Diversity Optimization for the Traveling Salesperson Problem | 2022, GECCO | P2022_GECCO_024_Ext_01, P2022_GECCO_024_Ext_02, P2022_GECCO_024_Ext_03, P2022_GECCO_024_Ext_04 | TSPLIB | 100 |
| Diversity Optimization for the Detection and Concealment of Spatially Defined Communicati… | 2023, GECCO | P2023_GECCO_060_Ext_01, P2023_GECCO_060_Ext_02, P2023_GECCO_060_Ext_03 | AMASF (TSPLIB instances: ulysses16, bays29, berlin52, st70,… | 5 |
| Vehicle Routing Problem with Resource-Constrained Pickup and Delivery: A Heuristic-Inform… | 2026, GECCO | P2026_GECCO_139_Ext_01, P2026_GECCO_139_Ext_02, P2026_GECCO_139_Ext_03, P2026_GECCO_139_Ext_04 (+2 more) | TSPlib-derived VRP-RPD Benchmarks | 10000; 512 |

**Check:** ____________ (OK / problem: …)

## 25. Benchmark family schwefel (F00660): population_size

**Displayed:** median 50, interquartile range 50 to 100, range 4 to 100, reported in 6 papers; 3 of them report 100.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Population_Size` |
|---|---|---|---|---|
| Distributed Random Walks for Fitness Landscape Analysis | 2020, GECCO | P2020_GECCO_079_Ext_41, P2020_GECCO_079_Ext_42, P2020_GECCO_079_Ext_43, P2020_GECCO_079_Ext_44 (+4 more) | Schwefel 2.26 | 100 |
| Modelling Parameter Configuration Spaces with Local Optima Networks | 2020, GECCO | P2020_GECCO_133_Ext_06 | Schwefel | 4 |
| On detecting the novelties in metaphor-based algorithms | 2021, GECCO | P2021_GECCO_028_Ext_02, P2021_GECCO_028_Ext_07 | Schwefel | 50 |
| Using Variable Interaction Graphs to Improve Particle Swarm Optimization | 2025, GECCO | P2025_GECCO_017_Ext_05, P2025_GECCO_017_Ext_06 | Schwefel 2.22 | 50 |
| Does Dimensionality Reduction via Random Projections Preserve Landscape Features? | 2026, GECCO | P2026_GECCO_104_Ext_03 | Schwefel (f20) | 100 |
| A Comparative Study of Large-Scale Variants of CMA-ES | 2018, PPSN | P2018_PPSN_002_Ext_13, P2018_PPSN_002_Ext_14, P2018_PPSN_002_Ext_15 | Schwefel12 | 100 |

**Check:** ____________ (OK / problem: …)

## 26. Benchmark family cifar image classification (F00723): max_evaluations_or_generations

**Displayed:** median 500, interquartile range 10 to 10000, range 10 to 10000, reported in 7 papers; 3 of them report 10000.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Max_Evaluations_or_Generations` |
|---|---|---|---|---|
| Neural Architecture Search for Sparse DenseNets with Dynamic Compression | 2020, GECCO | P2020_GECCO_097_Ext_01, P2020_GECCO_097_Ext_02 | CIFAR10 Image Classification; CIFAR100 Image Classification | 10 |
| TAGA: A Transfer-based Black-box Adversarial Attack with Genetic Algorithms | 2022, GECCO | P2022_GECCO_037_Ext_02 | CIFAR10 Image Classification | 500 |
| An Effective One-Shot Neural Architecture Search Method with Supernet Fine-Tuning for Ima… | 2023, GECCO | P2023_GECCO_088_Ext_01, P2023_GECCO_088_Ext_02, P2023_GECCO_088_Ext_04, P2023_GECCO_088_Ext_05 | CIFAR10 Image Classification; CIFAR100 Image Classification | 10 |
| Revisiting Evolutionary Algorithms for Optimization for Deep Learning: Introducing DL-HEA | 2024, GECCO | P2024_GECCO_039_Ext_02, P2024_GECCO_039_Ext_03, P2024_GECCO_039_Ext_05, P2024_GECCO_039_Ext_06 (+2 more) | CIFAR10 Image Classification (ResNet18); CIFAR10 Image Clas… | 120; 50 |
| EvoBatch: A Mini-Batch, Compute-Constrained Evolutionary Algorithm Reduces the Generaliza… | 2026, GECCO | P2026_GECCO_057_Ext_01, P2026_GECCO_057_Ext_02, P2026_GECCO_057_Ext_03, P2026_GECCO_057_Ext_04 | CIFAR-10 Image Classification (ResNet34); CIFAR-100 Image C… | 10000 |
| Not Reported | 2023, PReMI | P2023_PReMI_358_Ext_01 | CIFAR-10 Image Classification | 10000 |
| Search-Time Efficient Device Constraints-Aware Neural Architecture Search | 2023, PReMI | P2023_PReMI_357_Ext_01, P2023_PReMI_357_Ext_02 | CIFAR-10 Image Classification; CIFAR-100 Image Classificati… | 10000 |

**Check:** ____________ (OK / problem: …)

## 27. Benchmark family MaF (F01149): population_size

**Displayed:** median 100, interquartile range 100 to 100, range 100 to 126, reported in 6 papers; 5 of them report 100.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Population_Size` |
|---|---|---|---|---|
| Social Learning Particle Swarm Optimization with Two-surrogate Collaboration for Offline … | 2022, GECCO | P2022_GECCO_075_Ext_02, P2022_GECCO_075_Ext_04 | MaF Suite | 100 |
| Many-Objective Evolutionary Optimization using Density Peaks Scoring Selection Strategy | 2024, GECCO | P2024_GECCO_031_Ext_01, P2024_GECCO_031_Ext_03, P2024_GECCO_031_Ext_04, P2024_GECCO_031_Ext_05 (+1 more) | MaF Suite (MaF1-MaF6) | 100 |
| A New Framework for Visualising Diversity Properties of Pareto Front Approximations in Ma… | 2025, GECCO | P2025_GECCO_089_Ext_01, P2025_GECCO_089_Ext_02 | MaF 5; MaF 6 | 100 |
| Model-Adaptive Reference Points Generation based on Gaussian Process for Many-Objective O… | 2025, GECCO | P2025_GECCO_052_Ext_10, P2025_GECCO_052_Ext_11 | MAF1; MAF2 | 100 |
| Deep Reinforcement Learning Based Environmental and Mating Selection for Evolutionary Mul… | 2026, GECCO | P2026_GECCO_151_Ext_03 | MaF Suite | 126 |
| Not All Problems Are Equal: Weighted Performance Profiles for Many-Objective Optimization | 2026, GECCO | P2026_GECCO_142_Ext_01, P2026_GECCO_142_Ext_03, P2026_GECCO_142_Ext_05 | MaF (1-15) | 100 |

**Check:** ____________ (OK / problem: …)

## 28. Algorithm family "Differential Evolution (DE)" (key `differential evolution`) with benchmark family CEC 2017 suite (F00090)

**Displayed:** reported in 8 papers.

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

## 29. Algorithm family "MOEA/D" (key `multi-objective evolutionary algorithm based on decomposition`) with benchmark family DTLZ (F00033)

**Displayed:** reported in 6 papers.

| paper (title) | year, venue | row IDs | benchmark name(s) | raw value(s) of `Algorithm_Name` |
|---|---|---|---|---|
| Handling Constrained Multi-Objective Optimization with Objective Space Mapping to Decisio… | 2020, CEC | P2020_CEC_042_Ext_13, P2020_CEC_042_Ext_14, P2020_CEC_042_Ext_15, P2020_CEC_042_Ext_16 | C1-DTLZ1; C1-DTLZ3; C2-DTLZ2; C3-DTLZ4 | MOEA/D |
| Multi/Many-Objective Optimization Via A New Preference Indicator | 2020, CEC | P2020_CEC_052_Ext_11, P2020_CEC_052_Ext_12, P2020_CEC_052_Ext_13 | DTLZ1; DTLZ2; DTLZ4 | MOEA/D |
| Another Difficulty of Inverted Triangular Pareto Fronts for Decomposition-Based Multi-Obj… | 2020, GECCO | P2020_GECCO_060_Ext_01, P2020_GECCO_060_Ext_02, P2020_GECCO_060_Ext_03, P2020_GECCO_060_Ext_04 (+1 more) | DTLZ1; minus-DTLZ1; minus-DTLZ2; minus-DTLZ3; minus-DTLZ4 | MOEA/D |
| An Enhanced Adaptive Geometry Evolutionary Algorithm Using Stochastic Diversity Mechanism | 2022, GECCO | P2022_GECCO_007_Ext_05 | DTLZ Benchmark Suite | MOEA/D |
| Multi-objective L-shaped Test Functions | 2025, GECCO | P2025_GECCO_001_Ext_02, P2025_GECCO_001_Ext_04, P2025_GECCO_001_Ext_06, P2025_GECCO_001_Ext_08 (+16 more) | DTLZ2; DTLZ2µ; DTLZ2µH; DTLZ2α; DTLZ2αH | MOEA/D |
| Benchmarking Stopping Criteria for Evolutionary Multi-objective Optimization | 2026, GECCO | P2026_GECCO_064_Ext_25, P2026_GECCO_064_Ext_26, P2026_GECCO_064_Ext_27, P2026_GECCO_064_Ext_28 (+3 more) | DTLZ1; DTLZ2; DTLZ3; DTLZ4; DTLZ5; DTLZ6; DTLZ7 | MOEA/D |

**Check:** ____________ (OK / problem: …)

## 30. Algorithm family "NSGA-III" (key `nsga-iii`) with benchmark family DTLZ (F00033)

**Displayed:** reported in 8 papers.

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

