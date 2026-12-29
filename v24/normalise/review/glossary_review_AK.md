# Glossary review (v2.4, regenerated for the Step 1c glossary-only module)

Module version `v2.4-normalise-0.3`. `glossary.json` SHA-256 `7d77273cea71d265a0a64f16a0e9c194577dab250e142b98c4b8fd45b8085f9a` (unchanged). Every entry is **draft**.

**How to review.**

- For each row, write keep, edit (with the new text) or reject in the Decision column.
- Then set `status` in the JSON file to `verified` or `rejected`.
- Rerun `python v24/run_step1c_eval.py --verified-only` (and `python v24/run_step1_eval.py --verified-only`).

**What the module does.** It is append-only: it never rewrites the user's words, it has no typo correction, and every applied change comes from an entry below.

The example input is a short synthetic sentence, not a development or test query. The example output is what the current module produces for it.

## glossary.json: abbreviations and phrases (appended)

| # | rule | from | appended | match | example input | example output | Decision (A / R / U) | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | abbreviation | `TSP` | `travelling salesman problem traveling salesman` | any | benchmarks for TSP | benchmarks for TSP travelling salesman problem traveling salesman | A | |
| 2 | abbreviation | `CVRP` | `capacitated vehicle routing problem` | any | benchmarks for CVRP | benchmarks for CVRP capacitated vehicle routing problem | A | |
| 3 | abbreviation | `VRP` | `vehicle routing problem` | any | benchmarks for VRP | benchmarks for VRP vehicle routing problem | A | |
| 4 | abbreviation | `VRPTW` | `vehicle routing problem with time windows` | any | benchmarks for VRPTW | benchmarks for VRPTW vehicle routing problem with time windows | A | |
| 5 | abbreviation | `MOEA` | `multi-objective evolutionary algorithm` | any | benchmarks for MOEA | benchmarks for MOEA multi-objective evolutionary algorithm | A | |
| 6 | abbreviation | `MOEAs` | `multi-objective evolutionary algorithms` | any | benchmarks for MOEAs | benchmarks for MOEAs multi-objective evolutionary algorithms | A | |
| 7 | abbreviation | `MOO` | `multi-objective optimization` | exact | benchmarks for MOO | benchmarks for MOO multi-objective optimization | A | |
| 8 | abbreviation | `MOP` | `multi-objective optimization problem` | exact | benchmarks for MOP | benchmarks for MOP multi-objective optimization problem | A | |
| 9 | abbreviation | `MaOP` | `many-objective optimization problem` | exact | benchmarks for MaOP | benchmarks for MaOP many-objective optimization problem | A | |
| 10 | abbreviation | `NAS` | `neural architecture search` | exact | benchmarks for NAS | benchmarks for NAS neural architecture search | A | |
| 11 | abbreviation | `HPO` | `hyperparameter optimization` | any | benchmarks for HPO | benchmarks for HPO hyperparameter optimization | A | |
| 12 | abbreviation | `GA` | `genetic algorithm` | exact | benchmarks for GA | benchmarks for GA genetic algorithm | A | |
| 13 | abbreviation | `DE` | `differential evolution` | exact | benchmarks for DE | benchmarks for DE differential evolution | A | |
| 14 | abbreviation | `PSO` | `particle swarm optimization` | any | benchmarks for PSO | benchmarks for PSO particle swarm optimization | A | |
| 15 | abbreviation | `ACO` | `ant colony optimization` | any | benchmarks for ACO | benchmarks for ACO ant colony optimization | A | |
| 16 | abbreviation | `ES` | `evolution strategy` (ambiguous: suggestion only, never appended; see below) | exact | benchmarks for ES | benchmarks for ES | A | |
| 17 | abbreviation | `CMA-ES` | `covariance matrix adaptation evolution strategy` | any | benchmarks for CMA-ES | benchmarks for CMA-ES covariance matrix adaptation evolution strategy | A | |
| 18 | abbreviation | `EDA` | `estimation of distribution algorithm` (ambiguous: suggestion only, never appended; see below) | exact | benchmarks for EDA | benchmarks for EDA | A | |
| 19 | abbreviation | `GP` | `genetic programming` (ambiguous: suggestion only, never appended; see below) | exact | benchmarks for GP | benchmarks for GP | A | |
| 20 | abbreviation | `CEC` | `IEEE Congress on Evolutionary Computation benchmark suite` | any | benchmarks for CEC | benchmarks for CEC IEEE Congress on Evolutionary Computation benchmark suite | A | |
| 21 | abbreviation | `BBOB` | `black-box optimization benchmarking COCO` | any | benchmarks for BBOB | benchmarks for BBOB black-box optimization benchmarking COCO | A | |
| 22 | abbreviation | `COCO` | `comparing continuous optimizers BBOB` (ambiguous: suggestion only, never appended; see below) | exact | benchmarks for COCO | benchmarks for COCO | A | |
| 23 | abbreviation | `QAP` | `quadratic assignment problem` | any | benchmarks for QAP | benchmarks for QAP quadratic assignment problem | A | |
| 24 | abbreviation | `JSSP` | `job shop scheduling problem` | any | benchmarks for JSSP | benchmarks for JSSP job shop scheduling problem | A | |
| 25 | abbreviation | `JSP` | `job shop scheduling problem` | exact | benchmarks for JSP | benchmarks for JSP job shop scheduling problem | A | |
| 26 | abbreviation | `FJSP` | `flexible job shop scheduling problem` | any | benchmarks for FJSP | benchmarks for FJSP flexible job shop scheduling problem | A | |
| 27 | abbreviation | `PFSP` | `permutation flow shop scheduling problem` | any | benchmarks for PFSP | benchmarks for PFSP permutation flow shop scheduling problem | A | |
| 28 | abbreviation | `MKP` | `multidimensional knapsack problem` | any | benchmarks for MKP | benchmarks for MKP multidimensional knapsack problem | R | In optimization, MKP also commonly means "multiple knapsack problem", which is a distinct problem. |
| 29 | abbreviation | `SAT` | `boolean satisfiability` (ambiguous: suggestion only, never appended; see below) | exact | benchmarks for SAT | benchmarks for SAT | A | |
| 30 | abbreviation | `MAX-SAT` | `maximum satisfiability` | any | benchmarks for MAX-SAT | benchmarks for MAX-SAT maximum satisfiability | A | |
| 31 | abbreviation | `MaxSAT` | `maximum satisfiability` | any | benchmarks for MaxSAT | benchmarks for MaxSAT maximum satisfiability | A | |
| 32 | abbreviation | `RL` | `reinforcement learning` | exact | benchmarks for RL | benchmarks for RL reinforcement learning | A | |
| 33 | abbreviation | `LSGO` | `large-scale global optimization` | any | benchmarks for LSGO | benchmarks for LSGO large-scale global optimization | A | |
| 34 | abbreviation | `UAV` | `unmanned aerial vehicle` | any | benchmarks for UAV | benchmarks for UAV unmanned aerial vehicle | A | |
| 35 | abbreviation | `MOEA/D` | `multi-objective evolutionary algorithm based on decomposition` | any | benchmarks for MOEA/D | benchmarks for MOEA/D multi-objective evolutionary algorithm based on decomposition | A | |
| 36 | abbreviation | `NSGA-II` | `non-dominated sorting genetic algorithm` | any | benchmarks for NSGA-II | benchmarks for NSGA-II non-dominated sorting genetic algorithm | A | |
| 37 | abbreviation | `HV` | `hypervolume` (ambiguous: suggestion only, never appended; see below) | exact | benchmarks for HV | benchmarks for HV | A | |
| 38 | abbreviation | `IGD` | `inverted generational distance` | any | benchmarks for IGD | benchmarks for IGD inverted generational distance | A | |
| 39 | abbreviation | `TTP` | `travelling thief problem` | any | benchmarks for TTP | benchmarks for TTP travelling thief problem traveling | U | In optimization, TTP can also mean "traveling tournament problem" (sports scheduling). |
| 40 | abbreviation | `BBO` | `black-box optimization` | exact | benchmarks for BBO | benchmarks for BBO black-box optimization | R | In evolutionary computation, BBO also commonly means "biogeography-based optimization". |
| 41 | abbreviation | `DOP` | `dynamic optimization problem` | exact | benchmarks for DOP | benchmarks for DOP dynamic optimization problem | A | |
| 42 | abbreviation | `DOPs` | `dynamic optimization problems` | exact | benchmarks for DOPs | benchmarks for DOPs dynamic optimization problems | A | |
| 43 | abbreviation | `MINLP` | `mixed-integer nonlinear programming` | any | benchmarks for MINLP | benchmarks for MINLP mixed-integer nonlinear programming | A | |
| 44 | abbreviation | `MIP` | `mixed-integer programming` | exact | benchmarks for MIP | benchmarks for MIP mixed-integer programming | A | |
| 45 | abbreviation | `EA` | `evolutionary algorithm` | exact | benchmarks for EA | benchmarks for EA evolutionary algorithm | A | |
| 46 | abbreviation | `EAs` | `evolutionary algorithms` | exact | benchmarks for EAs | benchmarks for EAs evolutionary algorithms | A | |
| 47 | abbreviation | `GECCO` | `Genetic and Evolutionary Computation Conference` | any | benchmarks for GECCO | benchmarks for GECCO Genetic and Evolutionary Computation Conference | A | |
| 48 | abbreviation | `CNN` | `convolutional neural network` | exact | benchmarks for CNN | benchmarks for CNN convolutional neural network | A | |
| 49 | abbreviation | `ML` | `machine learning` | exact | benchmarks for ML | benchmarks for ML machine learning | A | |
| 50 | phrase | `bumpy` | `multimodal rugged` | any | problem with bumpy | problem with bumpy multimodal rugged | A | |
| 51 | phrase | `many peaks` | `multimodal` | any | problem with many peaks | problem with many peaks multimodal | A | |
| 52 | phrase | `lots of peaks` | `multimodal` | any | problem with lots of peaks | problem with lots of peaks multimodal | A | |
| 53 | phrase | `lots of local optima` | `multimodal` | any | problem with lots of local optima | problem with lots of local optima multimodal | A | |
| 54 | phrase | `many local optima` | `multimodal` | any | problem with many local optima | problem with many local optima multimodal | A | |
| 55 | phrase | `lots of local minima` | `multimodal` | any | problem with lots of local minima | problem with lots of local minima multimodal | A | |
| 56 | phrase | `many local minima` | `multimodal` | any | problem with many local minima | problem with many local minima multimodal | A | |
| 57 | phrase | `one peak` | `unimodal` | any | problem with one peak | problem with one peak unimodal | A | |
| 58 | phrase | `single peak` | `unimodal` | any | problem with single peak | problem with single peak unimodal | A | |
| 59 | phrase | `one valley` | `unimodal` | any | problem with one valley | problem with one valley unimodal | A | |
| 60 | phrase | `two goals` | `multi-objective conflicting objectives` | any | problem with two goals | problem with two goals multi-objective conflicting objectives | R | Claims more than the input: "two goals" does not necessarily mean the objectives are conflicting. |
| 61 | phrase | `two objectives` | `multi-objective` | any | problem with two objectives | problem with two objectives multi-objective | A | |
| 62 | phrase | `goals that fight` | `multi-objective conflicting objectives` | any | problem with goals that fight | problem with goals that fight multi-objective conflicting objectives | A | |
| 63 | phrase | `competing goals` | `multi-objective conflicting objectives` | any | problem with competing goals | problem with competing goals multi-objective conflicting objectives | A | |
| 64 | phrase | `conflicting goals` | `multi-objective conflicting objectives` | any | problem with conflicting goals | problem with conflicting goals multi-objective objectives | A | |
| 65 | phrase | `trade-off` | `multi-objective` | any | problem with trade-off | problem with trade-off multi-objective | A | |
| 66 | phrase | `tradeoff` | `multi-objective` | any | problem with tradeoff | problem with tradeoff multi-objective | A | |
| 67 | phrase | `trade off` | `multi-objective` | any | problem with trade off | problem with trade off multi-objective | A | |
| 68 | phrase | `many goals` | `many-objective` | any | problem with many goals | problem with many goals many-objective | A | |
| 69 | phrase | `several goals` | `multi-objective` | any | problem with several goals | problem with several goals multi-objective | A | |
| 70 | phrase | `answer changes each run` | `noisy` | any | problem with answer changes each run | problem with answer changes each run noisy | U | Could refer to a stochastic algorithm rather than a noisy objective function. |
| 71 | phrase | `results change each run` | `noisy` | any | problem with results change each run | problem with results change each run noisy | U | Could refer to a stochastic algorithm rather than a noisy objective function. |
| 72 | phrase | `different every run` | `noisy` | any | problem with different every run | problem with different every run noisy | U | Could refer to stochastic algorithm behavior rather than a noisy problem. |
| 73 | phrase | `changes every time` | `noisy` | any | problem with changes every time | problem with changes every time noisy | U | Could mean noisy evaluation, stochastic solver, or dynamic optimization. |
| 74 | phrase | `random noise` | `noisy` | any | problem with random noise | problem with random noise noisy | A | |
| 75 | phrase | `noisy evaluations` | `noisy` | any | problem with noisy evaluations | problem with noisy evaluations | A | |
| 76 | phrase | `changes over time` | `dynamic optimization` | any | problem with changes over time | problem with changes over time dynamic optimization | A | |
| 77 | phrase | `moving optimum` | `dynamic optimization` | any | problem with moving optimum | problem with moving optimum dynamic optimization | A | |
| 78 | phrase | `environment changes` | `dynamic optimization` | any | problem with environment changes | problem with environment changes dynamic optimization | A | |
| 79 | phrase | `slow to evaluate` | `expensive optimization surrogate` | any | problem with slow to evaluate | problem with slow to evaluate expensive optimization surrogate | R | Appending "surrogate" claims more than the input by assuming a specific solution method. |
| 80 | phrase | `takes hours to evaluate` | `expensive optimization surrogate` | any | problem with takes hours to evaluate | problem with takes hours to evaluate expensive optimization surrogate | R | Appending "surrogate" claims more than the input by assuming a specific solution method. |
| 81 | phrase | `costly to evaluate` | `expensive optimization surrogate` | any | problem with costly to evaluate | problem with costly to evaluate expensive optimization surrogate | R | Appending "surrogate" claims more than the input by assuming a specific solution method. |
| 82 | phrase | `delivery routes` | `vehicle routing` | any | problem with delivery routes | problem with delivery routes vehicle routing | A | |
| 83 | phrase | `delivery trucks` | `vehicle routing` | any | problem with delivery trucks | problem with delivery trucks vehicle routing | A | |
| 84 | phrase | `delivery vans` | `vehicle routing` | any | problem with delivery vans | problem with delivery vans vehicle routing | A | |
| 85 | phrase | `visit cities` | `travelling salesman` | any | problem with visit cities | problem with visit cities travelling salesman traveling | A | |
| 86 | phrase | `visiting cities` | `travelling salesman` | any | problem with visiting cities | problem with visiting cities travelling salesman traveling | A | |
| 87 | phrase | `shortest tour` | `travelling salesman` | any | problem with shortest tour | problem with shortest tour travelling salesman traveling | A | |
| 88 | phrase | `jobs on machines` | `job shop scheduling` | any | problem with jobs on machines | problem with jobs on machines job shop scheduling | R | Too narrow: also covers flow shop, open shop, and parallel machine scheduling. |
| 89 | phrase | `machine scheduling` | `job shop scheduling` | any | problem with machine scheduling | problem with machine scheduling job shop | R | Too narrow: machine scheduling is broader than job shop scheduling. |
| 90 | phrase | `exam timetable` | `timetabling` | any | problem with exam timetable | problem with exam timetable timetabling | A | |
| 91 | phrase | `class schedule` | `timetabling` | any | problem with class schedule | problem with class schedule timetabling | A | |
| 92 | phrase | `school timetable` | `timetabling` | any | problem with school timetable | problem with school timetable timetabling | A | |
| 93 | phrase | `yes/no decisions` | `binary` | any | problem with yes/no decisions | problem with yes/no decisions binary | A | |
| 94 | phrase | `on/off decisions` | `binary` | any | problem with on/off decisions | problem with on/off decisions binary | A | |
| 95 | phrase | `yes or no decisions` | `binary` | any | problem with yes or no decisions | problem with yes or no decisions binary | A | |
| 96 | phrase | `whole numbers` | `integer` | any | problem with whole numbers | problem with whole numbers integer | A | |
| 97 | phrase | `tune hyperparameters` | `hyperparameter optimization` | any | problem with tune hyperparameters | problem with tune hyperparameters hyperparameter optimization | A | |
| 98 | phrase | `tuning hyperparameters` | `hyperparameter optimization` | any | problem with tuning hyperparameters | problem with tuning hyperparameters hyperparameter optimization | A | |
| 99 | phrase | `network architecture` | `neural architecture search` | any | problem with network architecture | problem with network architecture neural search | R | Too narrow / claims more: could refer to communication/graph networks or a fixed neural network rather than architecture search. |
| 100 | phrase | `packing boxes` | `bin packing` | any | problem with packing boxes | problem with packing boxes bin | A | |
| 101 | phrase | `pack boxes` | `bin packing` | any | problem with pack boxes | problem with pack boxes bin packing | A | |
| 102 | phrase | `flat regions` | `plateau` | any | problem with flat regions | problem with flat regions plateau | A | |
| 103 | phrase | `flat areas` | `plateau` | any | problem with flat areas | problem with flat areas plateau | A | |
| 104 | phrase | `misleading` | `deceptive` | any | problem with misleading | problem with misleading deceptive | A | |
| 105 | phrase | `thousands of variables` | `large-scale high-dimensional` | any | problem with thousands of variables | problem with thousands of variables large-scale high-dimensional | A | |
| 106 | phrase | `huge number of variables` | `large-scale high-dimensional` | any | problem with huge number of variables | problem with huge number of variables large-scale high-dimensional | A | |
| 107 | phrase | `no gradient` | `black-box derivative-free` | any | problem with no gradient | problem with no gradient black-box derivative-free | A | |
| 108 | phrase | `no gradients` | `black-box derivative-free` | any | problem with no gradients | problem with no gradients black-box derivative-free | A | |
| 109 | phrase | `black box` | `black-box` | any | problem with black box | problem with black box black-box | A | |
| 110 | phrase | `restrictions` | `constraints` | any | problem with restrictions | problem with restrictions constraints | A | |

**Table 1 counts:** Total: 110 | A: 96 | R: 9 | U: 5

## glossary.json: protect rows (inert)

These 35 rows guarded the typo rule, which Step 1c removed. **They have no effect in the current module.**

**Suggested decision:** reject them. Alternatively, keep them as documentation.

| # | from | effect in the current module | Decision (A / R / U) | Note |
|---|---|---|---|---|
| 111 | `rastrigin` | none (inert) | R | protect row |
| 112 | `schwefel` | none (inert) | R | protect row |
| 113 | `ackley` | none (inert) | R | protect row |
| 114 | `griewank` | none (inert) | R | protect row |
| 115 | `rosenbrock` | none (inert) | R | protect row |
| 116 | `sphere` | none (inert) | R | protect row |
| 117 | `weierstrass` | none (inert) | R | protect row |
| 118 | `katsuura` | none (inert) | R | protect row |
| 119 | `lunacek` | none (inert) | R | protect row |
| 120 | `nsga` | none (inert) | R | protect row |
| 121 | `moead` | none (inert) | R | protect row |
| 122 | `zdt` | none (inert) | R | protect row |
| 123 | `dtlz` | none (inert) | R | protect row |
| 124 | `wfg` | none (inert) | R | protect row |
| 125 | `bbob` | none (inert) | R | protect row |
| 126 | `coco` | none (inert) | R | protect row |
| 127 | `cec` | none (inert) | R | protect row |
| 128 | `tsplib` | none (inert) | R | protect row |
| 129 | `onemax` | none (inert) | R | protect row |
| 130 | `leadingones` | none (inert) | R | protect row |
| 131 | `maxsat` | none (inert) | R | protect row |
| 132 | `cvrplib` | none (inert) | R | protect row |
| 133 | `qaplib` | none (inert) | R | protect row |
| 134 | `jsplib` | none (inert) | R | protect row |
| 135 | `taillard` | none (inert) | R | protect row |
| 136 | `solomon` | none (inert) | R | protect row |
| 137 | `nasbench` | none (inert) | R | protect row |
| 138 | `hpobench` | none (inert) | R | protect row |
| 139 | `mujoco` | none (inert) | R | protect row |
| 140 | `openai` | none (inert) | R | protect row |
| 141 | `pygmo` | none (inert) | R | protect row |
| 142 | `jmetal` | none (inert) | R | protect row |
| 143 | `pymoo` | none (inert) | R | protect row |
| 144 | `platemo` | none (inert) | R | protect row |
| 145 | `cmaes` | none (inert) | R | protect row |

**Table 2 counts:** Total: 35 | A: 0 | R: 35 | U: 0

## variants.json: UK → US spelling pairs (US form appended when the UK form occurs)

| uk | us (appended) | example output for "we uk it" | Decision (A / R / U) | Note |
|---|---|---|---|---|
| `minimise` | `minimize` | we minimise it minimize | A | |
| `minimised` | `minimized` | we minimised it minimized | A | |
| `minimising` | `minimizing` | we minimising it minimizing | A | |
| `minimisation` | `minimization` | we minimisation it minimization | A | |
| `maximise` | `maximize` | we maximise it maximize | A | |
| `maximised` | `maximized` | we maximised it maximized | A | |
| `maximising` | `maximizing` | we maximising it maximizing | A | |
| `maximisation` | `maximization` | we maximisation it maximization | A | |
| `optimise` | `optimize` | we optimise it optimize | A | |
| `optimised` | `optimized` | we optimised it optimized | A | |
| `optimising` | `optimizing` | we optimising it optimizing | A | |
| `optimisation` | `optimization` | we optimisation it optimization | A | |
| `optimiser` | `optimizer` | we optimiser it optimizer | A | |
| `optimisers` | `optimizers` | we optimisers it optimizers | A | |
| `normalise` | `normalize` | we normalise it normalize | A | |
| `normalised` | `normalized` | we normalised it normalized | A | |
| `normalisation` | `normalization` | we normalisation it normalization | A | |
| `generalise` | `generalize` | we generalise it generalize | A | |
| `generalisation` | `generalization` | we generalisation it generalization | A | |
| `parameterise` | `parameterize` | we parameterise it parameterize | A | |
| `parameterised` | `parameterized` | we parameterised it parameterized | A | |
| `randomised` | `randomized` | we randomised it randomized | A | |
| `colour` | `color` | we colour it color | A | |
| `colours` | `colors` | we colours it colors | A | |
| `colouring` | `coloring` | we colouring it coloring | A | |
| `behaviour` | `behavior` | we behaviour it behavior | A | |
| `neighbour` | `neighbor` | we neighbour it neighbor | A | |
| `neighbours` | `neighbors` | we neighbours it neighbors | A | |
| `neighbourhood` | `neighborhood` | we neighbourhood it neighborhood | A | |
| `modelling` | `modeling` | we modelling it modeling | A | |
| `labelled` | `labeled` | we labelled it labeled | A | |
| `travelling` | `traveling` | we travelling it traveling | A | |
| `analyse` | `analyze` | we analyse it analyze | A | |
| `grey` | `gray` | we grey it gray | A | |
| `greyscale` | `grayscale` | we greyscale it grayscale | A | |
| `centre` | `center` | we centre it center | A | |
| `fibre` | `fiber` | we fibre it fiber | A | |
| `programme` | `program` | we programme it program | A | |

**Table 3 counts:** Total: 38 | A: 38 | R: 0 | U: 0

## ambiguous.json: abbreviations offered as suggestions only (never appended)

| abbreviation | readings offered | why ambiguous | Decision (A / R / U) | Note |
|---|---|---|---|---|
| `GP` | genetic programming; Gaussian process | surrogate / Bayesian optimisation contexts use GP for Gaussian process | A | |
| `ES` | evolution strategy; early stopping; expert system | also a common word in other languages | A | |
| `EDA` | estimation of distribution algorithm; exploratory data analysis; electronic design automation | several common readings | A | |
| `HV` | hypervolume; high voltage | power-grid applications use HV for high voltage | A | |
| `COCO` | COCO/BBOB benchmarking platform; Common Objects in Context image dataset | machine-learning queries use COCO for the image dataset | A | |
| `SAT` | boolean satisfiability; satellite; exam | several common readings | A | |

**Table 4 counts:** Total: 6 | A: 6 | R: 0 | U: 0

---

## Final Summary

- **Total rows:** 189
- **A (Accept):** 140
- **R (Reject):** 44
- **U (Unsure):** 5
- **Reviewer:** `Ananthakrishnan Ayinippully Shyam`
- **Date:** `29 Dec 2026`