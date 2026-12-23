# Objectives, flux ranges and sampling

An ecModel has the structure of a conventional GEM, so functions for a conventional GEM accept it. GECKO adds functions that take the enzyme constraints into account and map the results to the reactions of the conventional GEM. The analyses below set an objective, compute flux ranges or samples, and map the results to the conventional GEM for comparison.

<!-- workflow-place -->
:::::{dropdown} Place in the workflow

The diagram orders the functions of this page within the [workflow](workflow.md). Boxes with a dashed outline are optional steps, a dotted arrow is an optional path, and a diamond is a choice. Rounded boxes with a dotted outline are the context, other pages or the model to start from, and a click on one opens its page.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```{mermaid}
:align: left

---
config:
  flowchart:
    useMaxWidth: false
---
flowchart TB
  classDef opt stroke-dasharray: 5 4
  classDef ctx fill:transparent,stroke-dasharray: 2 3
  PV(["Start: a functional or relaxed ecModel"]):::ctx
  OB["set the objective<br/>setParam, solveLP"]
  FV["ecFVA, plotEcFVA"]
  RS["randomSampling (RAVEN)"]
  MP["mapRxnsToConv"]
  PV --> OB
  OB --> FV
  OB --> RS
  OB --> MP
  RS --> MP
  NE(["Find engineering targets"]):::ctx
  NU(["Enzyme usage and bottlenecks"]):::ctx
  PV -.-> NE
  PV -.-> NU
  click PV href "first-ecmodel.html"
  click NE href "engineering-targets.html"
  click NU href "enzyme-usage.html"
```
:::
:::{tab-item} 🐍 Python
:sync: python

```{mermaid}
:align: left

---
config:
  flowchart:
    useMaxWidth: false
---
flowchart TB
  classDef opt stroke-dasharray: 5 4
  classDef ctx fill:transparent,stroke-dasharray: 2 3
  PV(["Start: a functional or relaxed ecModel"]):::ctx
  OB["set the objective<br/>model.objective, model.optimize"]
  FV["ec_fva"]
  RS["random_sampling (raven-toolbox)"]
  MP["map_rxns_to_conv"]
  PV --> OB
  OB --> FV
  OB --> RS
  OB --> MP
  RS --> MP
  NE(["Find engineering targets"]):::ctx
  NU(["Enzyme usage and bottlenecks"]):::ctx
  PV -.-> NE
  PV -.-> NU
  click PV href "first-ecmodel.html"
  click NE href "engineering-targets.html"
  click NU href "enzyme-usage.html"
```
:::
::::
:::::

## Functions

| MATLAB | Python | Note |
| --- | --- | --- |
| `setParam(..., 'obj', ...)` and `solveLP` | `model.objective` and `model.optimize()` | set the objective and solve |
| `setProtPoolSize` | `set_prot_pool_size` | change the upper bound of the protein pool exchange |
| `mapRxnsToConv` | `map_rxns_to_conv` | map fluxes of the ecModel to the reactions of the conventional GEM |
| `ecFVA` | `ec_fva` | flux variability analysis, mapped to the reactions of the conventional GEM |
| `plotEcFVA` | (none) | plot the cumulative distribution of the flux ranges |
| `randomSampling` (RAVEN) | `random_sampling` (raven-toolbox) | draw flux vectors from the solution space |

## Setup

The examples use the model adapter parameters `params`, the ecModel, the conventional GEM that the ecModel was made from, and for some sections the flux data of `data/fluxData.tsv` ([Project folder and data files](data-folder-files.md)):

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
adapter  = ModelAdapterManager.setDefault('ecMyModel');
params   = adapter.getParameters();
model    = loadConventionalGEM();
ecModel  = loadEcModel();        % models/ecModel.yml
fluxData = loadFluxData(fullfile(params.path, 'data', 'fluxData.tsv'));
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import ModelAdapter, load_conventional_gem, load_ec_model, load_flux_data

adapter = ModelAdapter.from_folder("ecMyModel")
params = adapter.params
model = load_conventional_gem(adapter)
ec_model = load_ec_model("ecModel.yml", adapter=adapter)
flux_data = load_flux_data(params.path / "data" / "fluxData.tsv")
```
:::
::::

[Find engineering targets](engineering-targets.md), [Make a context-specific ecModel](context-ecmodel.md) and [Enzyme usage and bottlenecks](enzyme-usage.md) use the same setup.

## Choose an analysis

| Question | Analysis | Needs | Result |
| --- | --- | --- | --- |
| How fast can the cell grow under these constraints? | maximise growth | the biomass reaction of the model adapter | the maximum growth rate and one flux distribution |
| Which flux distribution uses the least protein at this growth rate? | minimise `prot_pool_exchange` at fixed growth | a growth rate, measured or from the first objective | the minimum protein pool usage in mg/gDCW and its flux distribution |
| How far can each reaction vary? | `ecFVA` / `ec_fva` | the conventional GEM that the ecModel was made from | the minimum and maximum flux of each reaction of the conventional GEM |
| How are fluxes distributed over the solution space? | random sampling | a convergence check across independent chains | a matrix of flux vectors |
| Which reactions and genes to change to make a product? | `ecFSEOF` / `ec_fseof`, see [Find engineering targets](engineering-targets.md) | a production reaction and the carbon source uptake reaction | reaction and gene targets with a suggested action |
| How do the fluxes compare with those of the conventional GEM? | `mapRxnsToConv` / `map_rxns_to_conv` | the conventional GEM that the ecModel was made from | a flux vector in the reaction order of the conventional GEM |
| What does a tissue, cell line or strain do? | `getSubsetEcModel` / `get_subset_ec_model`, see [Make a context-specific ecModel](context-ecmodel.md) | a context-specific GEM made from the same GEM as the ecModel | a context-specific ecModel |

[Enzyme usage and bottlenecks](enzyme-usage.md) describes the analyses of single enzymes: which enzymes a solution uses, and which enzymes limit the objective.

For flux ranges, use `ecFVA` (Python `ec_fva`). Sampling an ecModel of yeast takes hours. In a comparison with a time limit of 4 hours per run, only the default method `'crhmc'` came close to convergence (see [Sample the solution space](#sample-the-solution-space)).

## Set the objective

### Maximise growth

The biomass reaction of the model adapter is the objective. The protein pool exchange limits growth when its flux reaches the upper bound that `setProtPoolSize` (Python `set_prot_pool_size`) sets ([Set the protein pool](protein-pool.md)). The output is the maximum growth rate (1/h) of the ecModel of the `full_ecModel` tutorial.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
ecModel = setParam(ecModel, 'obj', params.bioRxn, 1);
sol = solveLP(ecModel);
maxGrowth = sol.f
```

```text
maxGrowth =
    0.4110
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
ec_model.objective = params.bio_rxn
sol = ec_model.optimize()
max_growth = sol.objective_value
print(max_growth)
```

```text
0.4109957...
```
:::
::::

To see the effect of the protein pool constraint, solve a copy of the ecModel with an unlimited pool: `setProtPoolSize(ecModel, Inf)` in MATLAB, and in Python `set_prot_pool_size(ec_model_copy, p_tot=math.inf)` on a copy made with `ec_model.copy()`, because the Python function changes the model in place. Each enzyme usage reaction has an upper bound of 1000 mg/gDCW unless proteomics data constrain it, so the copy has no effective enzyme constraint. The `full_ecModel` tutorial of GECKO makes this comparison for yeast: its function `code/plotCrabtree.m` (Python `code/plot_crabtree.py`) simulates the exchange fluxes over a range of growth rates and plots them against measured fluxes, and the tutorial runs it on the ecModel and on a copy with an unlimited pool.

### Minimise protein pool usage at fixed growth

`prot_pool_exchange` runs forward: its flux is the protein that the solution draws from the pool, a positive number in mg/gDCW. Fix growth at a value slightly below the maximum, for example 99 %. The second problem then stays feasible within the tolerance of the solver. Then minimise the flux of `prot_pool_exchange`. The output is the minimal protein pool usage (mg/gDCW) at 99 % of the maximum growth rate.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

`solveLP` maximises the objective, so the coefficient -1 minimises the flux, and `sol.f` is the negative of the pool usage.

```matlab
ecModel = setParam(ecModel, 'lb', params.bioRxn, 0.99 * maxGrowth);
ecModel = setParam(ecModel, 'obj', 'prot_pool_exchange', -1);
sol = solveLP(ecModel);
poolUsage = -sol.f   % mg/gDCW
```

```text
poolUsage =
  110.8311
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
ec_model.reactions.get_by_id(params.bio_rxn).lower_bound = 0.99 * max_growth
ec_model.objective = "prot_pool_exchange"
ec_model.objective_direction = "min"
sol = ec_model.optimize()
pool_usage = sol.objective_value   # mg/gDCW
print(pool_usage)
```

```text
110.83113...
```
:::
::::

For a measured growth rate, call `constrainFluxData` (Python `apply_flux_data_constraints`) with the option `maxMinGrowth` (Python `max_min_growth`) set to `min`: the measured growth rate becomes the lower bound of the biomass reaction. [Constrain enzymes with proteomics](proteomics.md) describes the flux data file.

If `prot_pool_exchange` or the `usage_prot_*` reactions carry negative flux, the model has these reactions in the reverse direction. `upgradeEcModel` (Python: `upgrade_ec_model`) turns them forward, and `loadEcModel` (Python: `load_ec_model`) does this with a warning when it loads such a model ([GECKO 3 to GECKO 4](../gecko3-to-gecko4.md)).

## Compare the solution space with the conventional GEM

`ecFVA` (Python `ec_fva`) groups the reactions of the ecModel by identifier without the suffixes `_REV` and `_EXP_<n>`: the isozyme copies and the reverse copy of a reaction form one group. For each group it minimises and maximises the combined flux, which takes two linear problems per group, the enzyme usage reactions and `prot_pool_exchange` included. The result has the reaction order of the conventional GEM and leaves out the enzyme usage reactions; for those, run a plain FVA on the ecModel (`getAllowedBounds` in RAVEN, `cobra.flux_analysis.flux_variability_analysis` in Python). The objective of the model is not used: each reaction varies within the bounds of the model, so set the bounds that define the condition (growth rate, uptake rates) on all models first. A conventional GEM that does not match the ecModel raises an error after all problems are solved.

The example gives the conventional GEM and the ecModel the same exchange constraints from `fluxData` (Python `flux_data`), the output of `loadFluxData` (Python `load_flux_data`), and compares the ranges. The output is the median range of the fluxes (in mmol per gDCW and hour) of the conventional GEM and of the ecModel for the first condition of the `full_ecModel` tutorial. It is from one run with Gurobi and is [not checked automatically](index.md#executed-examples):

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

<!-- run-examples: skip -->

```matlab
model   = constrainFluxData(model, fluxData, 1, 'max', 'loose');
ecModel = constrainFluxData(ecModel, fluxData, 1, 'max', 'loose');

[minFlux(:,1), maxFlux(:,1)] = ecFVA(model, model);
[minFlux(:,2), maxFlux(:,2)] = ecFVA(ecModel, model);
plotEcFVA(minFlux, maxFlux);
median(maxFlux - minFlux)
```

```text
ans =
    0.8427    0.6275
```

The first value is the median range of the conventional GEM and the second value that of the ecModel.

`ecFVA` runs in parallel when the Parallel Computing Toolbox is installed (option `runParallel`, default `true`). `plotEcFVA` takes one column per model, leaves out the reactions whose minimum and maximum are both 0, and plots the cumulative distribution of the ranges (`maxFlux - minFlux`) on a log scale, with the median of each model in the legend. These medians are higher than the printed medians, which include the reactions without flux.
:::
:::{tab-item} 🐍 Python
:sync: python

<!-- run-examples: skip -->

```python
from geckopy import apply_flux_data_constraints, ec_fva

for m in (model, ec_model):
    apply_flux_data_constraints(
        m, flux_data, condition=0, max_min_growth="max",
        loose_strict_flux="loose", bio_rxn=params.bio_rxn, c_source=params.c_source,
    )

fva_gem = ec_fva(model, model)
fva_ec = ec_fva(ec_model, model)
ranges = (fva_ec["max_flux"] - fva_ec["min_flux"]).rename("ecModel").to_frame()
ranges["GEM"] = fva_gem["max_flux"] - fva_gem["min_flux"]
print(ranges.median())
```

```text
ecModel    0.627495
GEM        0.842736
dtype: float64
```

`ec_fva` returns a DataFrame indexed by the reaction identifiers of the conventional GEM, with the columns `min_flux` and `max_flux`. The option `n_proc` sets the number of worker processes (default `cobra.Configuration().processes`). With the solver GLPK, `ec_fva` is slow on a genome-scale ecModel: the examples of this page without the sampling take about 21 minutes. A commercial solver (`ec_model.solver = "gurobi"`, with a licence) or more worker processes shorten the run.
:::
::::

The bounds of this example are upper limits: `'max'` sets the measured growth rate as the upper bound, and `'loose'` bounds each exchange flux between 0 and the measured value. The ranges therefore include flux distributions without growth. For the ranges at a growth rate, set the lower bound of the biomass reaction on both models before the call, to a value that both models reach, for example 99 % of the lower of their two maximum growth rates. With the bounds of this example, the conventional GEM reaches 0.0876 1/h, below the measured 0.1 1/h.

In MATLAB, `plotEcFVA` plots the distribution of the ranges; geckopy has no counterpart.

A smaller range in the ecModel than in the conventional GEM shows a reaction that the enzyme constraints restrict. A proteomics-constrained ecModel ([Constrain enzymes with proteomics](proteomics.md)) can be added as a third column.

## Sample the solution space

FVA gives the extremes of each reaction, one reaction at a time. A sampler draws flux vectors from the space that the bounds of the model define, so the samples depend on every bound of the model at the time of the call (growth rate, uptake rates, enzyme bounds). The samplers are part of RAVEN (MATLAB) and raven-toolbox (Python). The default method `'crhmc'` needs a compiled solver, which is downloaded on the first use. When no method is given and this solver is not available, both toolboxes give a warning and use `'achr'`. The last column of the table shows the result on an ecModel of yeast with 8,010 reactions, measured in MATLAB with a time limit of 4 hours per run. A split R-hat below 1.01 means that independent runs agree.

| `method` | Samples | Result on the ecModel of yeast |
| --- | --- | --- |
| `'crhmc'` (default) | points inside the solution space | split R-hat at most 1.017; every run stopped at the time limit, with 140 to 339 samples |
| `'achr'` | points inside the solution space | split R-hat up to 10.2, so the runs do not agree |
| `'chrr'` | points inside the solution space | no samples; the setup had not finished after 4.8 hours, when the job ended |
| `'randomObjective'` (Python: `"random_objective"`) | corners of the solution space | not measured; each sample optimises a random objective of a few reactions; in MATLAB, the `usage_prot_*` reactions of an ecModel are not used as objectives |

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

<!-- run-examples: skip -->

```matlab
samples = randomSampling(ecModel, 200, 'method', 'crhmc', ...
    'maxTime', 14400, 'seed', 1);
mappedSamples = mapRxnsToConv(ecModel, model, samples);
```
:::
:::{tab-item} 🐍 Python
:sync: python

<!-- run-examples: skip -->

```python
from geckopy import map_rxns_to_conv
from raven_toolbox.analysis import random_sampling

result = random_sampling(
    ec_model, n_samples=200, method="crhmc", max_time=14400, seed=1,
)
samples = result.samples[[r.id for r in ec_model.reactions]].T.to_numpy()
mapped_samples = map_rxns_to_conv(ec_model, model, samples).mapped_flux
```

`result.samples` has one sample per row and one reaction per column, so the matrix is transposed before mapping.
:::
::::

The method first computes the flux range of every reaction, which takes two linear problems per reaction. The sampler then stops when the estimated number of independent samples reaches the requested number, or after `maxTime` (Python `max_time`) seconds, by default 28800 (8 hours). In the second case it returns the samples drawn so far, with a warning.

Check the convergence before the samples are used. `'crhmc'` runs four chains and returns the largest split R-hat over the reactions in `info.rhatMax` (Python `result.info.rhat_max`). In MATLAB, `info` is the third output of `randomSampling`. For the other methods, run several chains with different seeds and compare them, for example with the R-hat statistic. [Random sampling](inv:raven:std:doc#guide/sampling) describes the methods, their options and the check.

## Map fluxes to the conventional GEM

A flux vector of an ecModel has more reactions than one of the conventional GEM: isozyme copies, reverse copies and the enzyme usage reactions. `mapRxnsToConv` (Python `map_rxns_to_conv`) subtracts the flux of each reverse copy, adds the isozyme copies, and returns the fluxes in the reaction order of the conventional GEM. It also accepts a matrix with one flux vector per column, such as the samples above.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
sol = solveLP(ecModel);
[mappedFlux, enzUsageFlux, usageEnz] = mapRxnsToConv(ecModel, model, sol.x);
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import map_rxns_to_conv

sol = ec_model.optimize()
mapped = map_rxns_to_conv(ec_model, model, sol.fluxes)
mapped.mapped_flux, mapped.enz_usage_flux, mapped.usage_enz
```
:::
::::

`enzUsageFlux` (Python: `enz_usage_flux`) holds the fluxes of the `usage_prot_*` reactions and of `prot_pool_exchange`, and `usageEnz` (Python: `usage_enz`) their labels: the protein identifier, or `pool` for the protein pool exchange. The function matches reactions by identifier. A reaction of the conventional GEM that is missing from the ecModel raises an error, but a reaction whose stoichiometry or direction was changed in the ecModel after `makeEcModel` (Python `make_ec_model`) is mapped without a warning.

## Troubleshooting

| Problem | Possible reason | Solution |
| --- | --- | --- |
| `prot_pool_exchange` or the `usage_prot_*` reactions carry negative flux | the model has these reactions in the reverse direction and was not loaded with `loadEcModel` (Python: `load_ec_model`) | Run `upgradeEcModel` (Python: `upgrade_ec_model`) |
| `mapRxnsToConv` (Python `map_rxns_to_conv`) or `ecFVA` (Python `ec_fva`) raises an error that reactions of the conventional GEM are missing from the ecModel | the conventional GEM differs from the GEM that the ecModel was made from | Pass the GEM that `makeEcModel` (Python `make_ec_model`) started from |
| The `ecFVA` (Python: `ec_fva`) ranges of the ecModel reach 1000 for many reactions | the bounds of the condition are missing, so the default bounds limit the fluxes | Set the growth rate and the uptake rates before `ecFVA` (Python: `ec_fva`) |
| In MATLAB, `ecFVA` returns `NaN` for part of the reactions of the ecModel | the solver is GLPK, which does not solve every linear problem of the ecModel | Select Gurobi with `setRavenSolver('gurobi')` |
| Independent sampling chains give different flux distributions | the chains have not converged | With `'crhmc'`, raise `maxTime` (Python: `max_time`) or combine runs with different seeds. With `'achr'` or `'chrr'`, use `'crhmc'` |

## See also

- [Enzyme usage and bottlenecks](enzyme-usage.md): the enzymes that a solution uses and the enzymes that limit the objective.
- [Find engineering targets](engineering-targets.md): flux scanning with `ecFSEOF` (Python `ec_fseof`) for the production of a compound.
- [Make a context-specific ecModel](context-ecmodel.md): trim a generic ecModel to a tissue, cell line or strain.
- [Load and simulate an ecModel](basic-model-operations.md): bounds, objectives and flux inspection.
- [Constrain enzymes with proteomics](proteomics.md): the flux data file and the proteomics-constrained ecModel.
- [Set the protein pool](protein-pool.md): the upper bound of `prot_pool_exchange`.
- [API reference](../api/index.md): the signature of each function in the table.
