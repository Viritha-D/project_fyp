# Glossary review (v2.4 Step 1)

Glossary: `v24/normalise/glossary.json`, SHA-256 `7d77273cea71d265a0a64f16a0e9c194577dab250e142b98c4b8fd45b8085f9a`. All 145 entries are **draft**. They were drafted from general domain knowledge and repository vocabulary, without opening the development or test query files.

**How to review.** For each row, write keep, edit (with the new text) or reject in the Decision column. Then set `status` in glossary.json to `verified` or `rejected`, and rerun `python v24/run_step1_eval.py --verified-only`.

The example effect is the module applied to the short sentence shown, which is synthetic, not a development query.

| # | rule | from | to (appended) | match | example input | example output | decision (keep / edit / reject) |
|---|---|---|---|---|---|---|---|
| 1 | abbreviation | `TSP` | `travelling salesman problem traveling salesman` | any | benchmarks for TSP | benchmarks for TSP travelling salesman problem traveling salesman | |
| 2 | abbreviation | `CVRP` | `capacitated vehicle routing problem` | any | benchmarks for CVRP | benchmarks for CVRP capacitated vehicle routing problem | |
| 3 | abbreviation | `VRP` | `vehicle routing problem` | any | benchmarks for VRP | benchmarks for VRP vehicle routing problem | |
| 4 | abbreviation | `VRPTW` | `vehicle routing problem with time windows` | any | benchmarks for VRPTW | benchmarks for VRPTW vehicle routing problem with time windows | |
| 5 | abbreviation | `MOEA` | `multi-objective evolutionary algorithm` | any | benchmarks for MOEA | benchmarks for MOEA multi-objective evolutionary algorithm | |
| 6 | abbreviation | `MOEAs` | `multi-objective evolutionary algorithms` | any | benchmarks for MOEAs | benchmarks for MOEAs multi-objective evolutionary algorithms | |
| 7 | abbreviation | `MOO` | `multi-objective optimization` | exact | benchmarks for MOO | benchmarks for MOO multi-objective optimization | |
| 8 | abbreviation | `MOP` | `multi-objective optimization problem` | exact | benchmarks for MOP | benchmarks for MOP multi-objective optimization problem | |
| 9 | abbreviation | `MaOP` | `many-objective optimization problem` | exact | benchmarks for MaOP | benchmarks for MaOP many-objective optimization problem | |
| 10 | abbreviation | `NAS` | `neural architecture search` | exact | benchmarks for NAS | benchmarks for NAS neural architecture search | |
| 11 | abbreviation | `HPO` | `hyperparameter optimization` | any | benchmarks for HPO | benchmarks for HPO hyperparameter optimization | |
| 12 | abbreviation | `GA` | `genetic algorithm` | exact | benchmarks for GA | benchmarks for GA genetic algorithm | |
| 13 | abbreviation | `DE` | `differential evolution` | exact | benchmarks for DE | benchmarks for DE differential evolution | |
| 14 | abbreviation | `PSO` | `particle swarm optimization` | any | benchmarks for PSO | benchmarks for PSO particle swarm optimization | |
| 15 | abbreviation | `ACO` | `ant colony optimization` | any | benchmarks for ACO | benchmarks for ACO ant colony optimization | |
| 16 | abbreviation | `ES` | `evolution strategy` | exact | benchmarks for ES | benchmarks for ES evolution strategy | |
| 17 | abbreviation | `CMA-ES` | `covariance matrix adaptation evolution strategy` | any | benchmarks for CMA-ES | benchmarks for CMA-ES covariance matrix adaptation evolution strategy | |
| 18 | abbreviation | `EDA` | `estimation of distribution algorithm` | exact | benchmarks for EDA | benchmarks for EDA estimation of distribution algorithm | |
| 19 | abbreviation | `GP` | `genetic programming` | exact | benchmarks for GP | benchmarks for GP genetic programming | |
| 20 | abbreviation | `CEC` | `IEEE Congress on Evolutionary Computation benchmark suite` | any | benchmarks for CEC | benchmarks for CEC IEEE Congress on Evolutionary Computation benchmark suite | |
| 21 | abbreviation | `BBOB` | `black-box optimization benchmarking COCO` | any | benchmarks for BBOB | benchmarks for BBOB black-box optimization benchmarking COCO comparing continuous optimizers | |
| 22 | abbreviation | `COCO` | `comparing continuous optimizers BBOB` | exact | benchmarks for COCO | benchmarks for COCO comparing continuous optimizers BBOB black-box optimization benchmarking | |
| 23 | abbreviation | `QAP` | `quadratic assignment problem` | any | benchmarks for QAP | benchmarks for QAP quadratic assignment problem | |
| 24 | abbreviation | `JSSP` | `job shop scheduling problem` | any | benchmarks for JSSP | benchmarks for JSSP job shop scheduling problem | |
| 25 | abbreviation | `JSP` | `job shop scheduling problem` | exact | benchmarks for JSP | benchmarks for JSP job shop scheduling problem | |
| 26 | abbreviation | `FJSP` | `flexible job shop scheduling problem` | any | benchmarks for FJSP | benchmarks for FJSP flexible job shop scheduling problem | |
| 27 | abbreviation | `PFSP` | `permutation flow shop scheduling problem` | any | benchmarks for PFSP | benchmarks for PFSP permutation flow shop scheduling problem | |
| 28 | abbreviation | `MKP` | `multidimensional knapsack problem` | any | benchmarks for MKP | benchmarks for MKP multidimensional knapsack problem | |
| 29 | abbreviation | `SAT` | `boolean satisfiability` | exact | benchmarks for SAT | benchmarks for SAT boolean satisfiability | |
| 30 | abbreviation | `MAX-SAT` | `maximum satisfiability` | any | benchmarks for MAX-SAT | benchmarks for MAX-SAT maximum satisfiability | |
| 31 | abbreviation | `MaxSAT` | `maximum satisfiability` | any | benchmarks for MaxSAT | benchmarks for MaxSAT maximum satisfiability | |
| 32 | abbreviation | `RL` | `reinforcement learning` | exact | benchmarks for RL | benchmarks for RL reinforcement learning | |
| 33 | abbreviation | `LSGO` | `large-scale global optimization` | any | benchmarks for LSGO | benchmarks for LSGO large-scale global optimization | |
| 34 | abbreviation | `UAV` | `unmanned aerial vehicle` | any | benchmarks for UAV | benchmarks for UAV unmanned aerial vehicle | |
| 35 | abbreviation | `MOEA/D` | `multi-objective evolutionary algorithm based on decomposition` | any | benchmarks for MOEA/D | benchmarks for MOEA/D multi-objective evolutionary algorithm based on decomposition | |
| 36 | abbreviation | `NSGA-II` | `non-dominated sorting genetic algorithm` | any | benchmarks for NSGA-II | benchmarks for NSGA-II non-dominated sorting genetic algorithm | |
| 37 | abbreviation | `HV` | `hypervolume` | exact | benchmarks for HV | benchmarks for HV hypervolume | |
| 38 | abbreviation | `IGD` | `inverted generational distance` | any | benchmarks for IGD | benchmarks for IGD inverted generational distance | |
| 39 | abbreviation | `TTP` | `travelling thief problem` | any | benchmarks for TTP | benchmarks for TTP travelling thief problem | |
| 40 | abbreviation | `BBO` | `black-box optimization` | exact | benchmarks for BBO | benchmarks for BBO black-box optimization | |
| 41 | abbreviation | `DOP` | `dynamic optimization problem` | exact | benchmarks for DOP | benchmarks for DOP dynamic optimization problem | |
| 42 | abbreviation | `DOPs` | `dynamic optimization problems` | exact | benchmarks for DOPs | benchmarks for DOPs dynamic optimization problems | |
| 43 | abbreviation | `MINLP` | `mixed-integer nonlinear programming` | any | benchmarks for MINLP | benchmarks for MINLP mixed-integer nonlinear programming | |
| 44 | abbreviation | `MIP` | `mixed-integer programming` | exact | benchmarks for MIP | benchmarks for MIP mixed-integer programming | |
| 45 | abbreviation | `EA` | `evolutionary algorithm` | exact | benchmarks for EA | benchmarks for EA evolutionary algorithm | |
| 46 | abbreviation | `EAs` | `evolutionary algorithms` | exact | benchmarks for EAs | benchmarks for EAs evolutionary algorithms | |
| 47 | abbreviation | `GECCO` | `Genetic and Evolutionary Computation Conference` | any | benchmarks for GECCO | benchmarks for GECCO Genetic and Evolutionary Computation Conference | |
| 48 | abbreviation | `CNN` | `convolutional neural network` | exact | benchmarks for CNN | benchmarks for CNN convolutional neural network | |
| 49 | abbreviation | `ML` | `machine learning` | exact | benchmarks for ML | benchmarks for ML machine learning | |
| 50 | phrase | `bumpy` | `multimodal rugged` | any | problem with bumpy | problem with bumpy multimodal rugged | |
| 51 | phrase | `many peaks` | `multimodal` | any | problem with many peaks | problem with many peaks multimodal | |
| 52 | phrase | `lots of peaks` | `multimodal` | any | problem with lots of peaks | problem with lots of peaks multimodal | |
| 53 | phrase | `lots of local optima` | `multimodal` | any | problem with lots of local optima | problem with lots of local optima multimodal | |
| 54 | phrase | `many local optima` | `multimodal` | any | problem with many local optima | problem with many local optima multimodal | |
| 55 | phrase | `lots of local minima` | `multimodal` | any | problem with lots of local minima | problem with lots of local minima multimodal | |
| 56 | phrase | `many local minima` | `multimodal` | any | problem with many local minima | problem with many local minima multimodal | |
| 57 | phrase | `one peak` | `unimodal` | any | problem with one peak | problem with one peak unimodal | |
| 58 | phrase | `single peak` | `unimodal` | any | problem with single peak | problem with single peak unimodal | |
| 59 | phrase | `one valley` | `unimodal` | any | problem with one valley | problem with one valley unimodal | |
| 60 | phrase | `two goals` | `multi-objective conflicting objectives` | any | problem with two goals | problem with two goals multi-objective conflicting objectives | |
| 61 | phrase | `two objectives` | `multi-objective` | any | problem with two objectives | problem with two objectives multi-objective | |
| 62 | phrase | `goals that fight` | `multi-objective conflicting objectives` | any | problem with goals that fight | problem with goals that fight multi-objective conflicting objectives | |
| 63 | phrase | `competing goals` | `multi-objective conflicting objectives` | any | problem with competing goals | problem with competing goals multi-objective conflicting objectives | |
| 64 | phrase | `conflicting goals` | `multi-objective conflicting objectives` | any | problem with conflicting goals | problem with conflicting goals multi-objective objectives | |
| 65 | phrase | `trade-off` | `multi-objective` | any | problem with trade-off | problem with trade-off multi-objective | |
| 66 | phrase | `tradeoff` | `multi-objective` | any | problem with tradeoff | problem with tradeoff multi-objective | |
| 67 | phrase | `trade off` | `multi-objective` | any | problem with trade off | problem with trade off multi-objective | |
| 68 | phrase | `many goals` | `many-objective` | any | problem with many goals | problem with many goals many-objective | |
| 69 | phrase | `several goals` | `multi-objective` | any | problem with several goals | problem with several goals multi-objective | |
| 70 | phrase | `answer changes each run` | `noisy` | any | problem with answer changes each run | problem with answer changes each run noisy | |
| 71 | phrase | `results change each run` | `noisy` | any | problem with results change each run | problem with results change each run noisy | |
| 72 | phrase | `different every run` | `noisy` | any | problem with different every run | problem with different every run noisy | |
| 73 | phrase | `changes every time` | `noisy` | any | problem with changes every time | problem with changes every time noisy | |
| 74 | phrase | `random noise` | `noisy` | any | problem with random noise | problem with random noise noisy | |
| 75 | phrase | `noisy evaluations` | `noisy` | any | problem with noisy evaluations | problem with noisy evaluations | |
| 76 | phrase | `changes over time` | `dynamic optimization` | any | problem with changes over time | problem with changes over time dynamic optimization | |
| 77 | phrase | `moving optimum` | `dynamic optimization` | any | problem with moving optimum | problem with moving optimum dynamic optimization | |
| 78 | phrase | `environment changes` | `dynamic optimization` | any | problem with environment changes | problem with environment changes dynamic optimization | |
| 79 | phrase | `slow to evaluate` | `expensive optimization surrogate` | any | problem with slow to evaluate | problem with slow to evaluate expensive optimization surrogate | |
| 80 | phrase | `takes hours to evaluate` | `expensive optimization surrogate` | any | problem with takes hours to evaluate | problem with takes hours to evaluate expensive optimization surrogate | |
| 81 | phrase | `costly to evaluate` | `expensive optimization surrogate` | any | problem with costly to evaluate | problem with costly to evaluate expensive optimization surrogate | |
| 82 | phrase | `delivery routes` | `vehicle routing` | any | problem with delivery routes | problem with delivery routes vehicle routing | |
| 83 | phrase | `delivery trucks` | `vehicle routing` | any | problem with delivery trucks | problem with delivery trucks vehicle routing | |
| 84 | phrase | `delivery vans` | `vehicle routing` | any | problem with delivery vans | problem with delivery vans vehicle routing | |
| 85 | phrase | `visit cities` | `travelling salesman` | any | problem with visit cities | problem with visit cities travelling salesman | |
| 86 | phrase | `visiting cities` | `travelling salesman` | any | problem with visiting cities | problem with visiting cities travelling salesman | |
| 87 | phrase | `shortest tour` | `travelling salesman` | any | problem with shortest tour | problem with shortest tour travelling salesman | |
| 88 | phrase | `jobs on machines` | `job shop scheduling` | any | problem with jobs on machines | problem with jobs on machines job shop scheduling | |
| 89 | phrase | `machine scheduling` | `job shop scheduling` | any | problem with machine scheduling | problem with machine scheduling job shop | |
| 90 | phrase | `exam timetable` | `timetabling` | any | problem with exam timetable | problem with exam timetable timetabling | |
| 91 | phrase | `class schedule` | `timetabling` | any | problem with class schedule | problem with class schedule timetabling | |
| 92 | phrase | `school timetable` | `timetabling` | any | problem with school timetable | problem with school timetable timetabling | |
| 93 | phrase | `yes/no decisions` | `binary` | any | problem with yes/no decisions | problem with yes/no decisions binary | |
| 94 | phrase | `on/off decisions` | `binary` | any | problem with on/off decisions | problem with on/off decisions binary | |
| 95 | phrase | `yes or no decisions` | `binary` | any | problem with yes or no decisions | problem with yes or no decisions binary | |
| 96 | phrase | `whole numbers` | `integer` | any | problem with whole numbers | problem with whole numbers integer | |
| 97 | phrase | `tune hyperparameters` | `hyperparameter optimization` | any | problem with tune hyperparameters | problem with tune hyperparameters hyperparameter optimization | |
| 98 | phrase | `tuning hyperparameters` | `hyperparameter optimization` | any | problem with tuning hyperparameters | problem with tuning hyperparameters hyperparameter optimization | |
| 99 | phrase | `network architecture` | `neural architecture search` | any | problem with network architecture | problem with network architecture neural search | |
| 100 | phrase | `packing boxes` | `bin packing` | any | problem with packing boxes | problem with packing boxes bin | |
| 101 | phrase | `pack boxes` | `bin packing` | any | problem with pack boxes | problem with pack boxes bin packing | |
| 102 | phrase | `flat regions` | `plateau` | any | problem with flat regions | problem with flat regions plateau | |
| 103 | phrase | `flat areas` | `plateau` | any | problem with flat areas | problem with flat areas plateau | |
| 104 | phrase | `misleading` | `deceptive` | any | problem with misleading | problem with misleading deceptive | |
| 105 | phrase | `thousands of variables` | `large-scale high-dimensional` | any | problem with thousands of variables | problem with thousands of variables large-scale high-dimensional | |
| 106 | phrase | `huge number of variables` | `large-scale high-dimensional` | any | problem with huge number of variables | problem with huge number of variables large-scale high-dimensional | |
| 107 | phrase | `no gradient` | `black-box derivative-free` | any | problem with no gradient | problem with no gradient black-box derivative-free | |
| 108 | phrase | `no gradients` | `black-box derivative-free` | any | problem with no gradients | problem with no gradients black-box derivative-free | |
| 109 | phrase | `black box` | `black-box` | any | problem with black box | problem with black box black-box | |
| 110 | phrase | `restrictions` | `constraints` | any | problem with restrictions | problem with restrictions constraints | |
| 111 | protect | `rastrigin` | – (never typo-corrected) | any | rastrigixn function | rastrigin function | |
| 112 | protect | `schwefel` | – (never typo-corrected) | any | schwefexl function | schwefel function | |
| 113 | protect | `ackley` | – (never typo-corrected) | any | acklexy function | ackley function | |
| 114 | protect | `griewank` | – (never typo-corrected) | any | griewanxk function | griewanxk function | |
| 115 | protect | `rosenbrock` | – (never typo-corrected) | any | rosenbrocxk function | rosenbrock function | |
| 116 | protect | `sphere` | – (never typo-corrected) | any | spherxe function | sphere function | |
| 117 | protect | `weierstrass` | – (never typo-corrected) | any | weierstrasxs function | weierstrass function | |
| 118 | protect | `katsuura` | – (never typo-corrected) | any | katsuurxa function | katsuura function | |
| 119 | protect | `lunacek` | – (never typo-corrected) | any | lunacexk function | lunacek function | |
| 120 | protect | `nsga` | – (never typo-corrected) | any | nsga function | nsga function | |
| 121 | protect | `moead` | – (never typo-corrected) | any | moeaxd function | moead function | |
| 122 | protect | `zdt` | – (never typo-corrected) | any | zdt function | zdt function | |
| 123 | protect | `dtlz` | – (never typo-corrected) | any | dtlz function | dtlz function | |
| 124 | protect | `wfg` | – (never typo-corrected) | any | wfg function | wfg function | |
| 125 | protect | `bbob` | – (never typo-corrected) | any | bbob function | bbob function black-box optimization benchmarking COCO comparing continuous optimizers | |
| 126 | protect | `coco` | – (never typo-corrected) | any | coco function | coco function | |
| 127 | protect | `cec` | – (never typo-corrected) | any | cec function | cec function IEEE Congress on Evolutionary Computation benchmark suite | |
| 128 | protect | `tsplib` | – (never typo-corrected) | any | tsplixb function | tsplib function | |
| 129 | protect | `onemax` | – (never typo-corrected) | any | onemaxx function | onemax function | |
| 130 | protect | `leadingones` | – (never typo-corrected) | any | leadingonexs function | leadingones function | |
| 131 | protect | `maxsat` | – (never typo-corrected) | any | maxsaxt function | maxsat function maximum satisfiability | |
| 132 | protect | `cvrplib` | – (never typo-corrected) | any | cvrplixb function | cvrplib function | |
| 133 | protect | `qaplib` | – (never typo-corrected) | any | qaplixb function | qaplib function | |
| 134 | protect | `jsplib` | – (never typo-corrected) | any | jsplixb function | jsplib function | |
| 135 | protect | `taillard` | – (never typo-corrected) | any | taillarxd function | taillard function | |
| 136 | protect | `solomon` | – (never typo-corrected) | any | solomoxn function | solomon function | |
| 137 | protect | `nasbench` | – (never typo-corrected) | any | nasbencxh function | nasbench function | |
| 138 | protect | `hpobench` | – (never typo-corrected) | any | hpobencxh function | hpobench function | |
| 139 | protect | `mujoco` | – (never typo-corrected) | any | mujocxo function | mujoco function | |
| 140 | protect | `openai` | – (never typo-corrected) | any | openaxi function | openai function | |
| 141 | protect | `pygmo` | – (never typo-corrected) | any | pygmxo function | pygmo function | |
| 142 | protect | `jmetal` | – (never typo-corrected) | any | jmetaxl function | jmetal function | |
| 143 | protect | `pymoo` | – (never typo-corrected) | any | pymoxo function | pymoo function | |
| 144 | protect | `platemo` | – (never typo-corrected) | any | platemxo function | platemo function | |
| 145 | protect | `cmaes` | – (never typo-corrected) | any | cmaexs function | cmaes function | |

For protect rows, the example shows a one-letter misspelling of the protected name and what the typo rule makes of it. A protected name itself is never changed.

**Notes from the drafter's own check.** These are not decisions.

- **Row 75, `noisy evaluations`:** no effect, because its target "noisy" is already in the phrase. It is redundant and
  can be rejected.
- **Protect row `griewank`:** the demo misspelling "griewanxk" is one edit from both "griewank" and "griewangk" (an
  alternative spelling that occurs in the knowledge base). The tie rule therefore leaves it unchanged and logs it as
  uncertain. This is intended behaviour.
