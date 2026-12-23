# Set the protein pool

<!-- run-examples: skip-file -->

The protein pool limits the total mass of enzymes that an enzyme-constrained model (ecModel) can use. The result is an ecModel whose `prot_pool_exchange` has an upper bound calculated from $P_{tot}$, $f$ and $\sigma$, in mg/gDCW. $\sigma$ can be lowered later, when the growth rate after `sensitivityTuning` (Python `sensitivity_tuning`) is above the measured maximum growth rate.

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
  PV(["Previous: Choose the kcat sources"]):::ctx
  AD["Ptot, f and sigma<br/>of the model adapter"]
  CF["calculateFfactor<br/>f from PAXdb or proteomics"]:::opt
  FD["loadFluxData<br/>Ptot of a condition"]:::opt
  SP["setProtPoolSize"]
  TU(["Tune kcats with sensitivityTuning"]):::ctx
  AT(["Tune kcats with evotune"]):::ctx
  SF["sigmaFitter<br/>lowers sigma when growth is above the target"]:::opt
  PV --> AD --> SP
  CF -.-> SP
  FD -.-> SP
  SP --> TU -.-> SF
  NP(["Next: Constrain enzymes with proteomics (optional)"]):::ctx
  NA(["Next: Analyse an ecModel"]):::ctx
  TU --> NP
  TU --> NA
  SF --> NP
  SF --> NA
  SP -.->|evotune, no sigma fit| AT
  AT --> NP
  AT --> NA
  click AT href "evotune.html"
  click PV href "kcat-sources.html"
  click TU href "standard-tuning.html"
  click NP href "proteomics.html"
  click NA href "analysis.html"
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
  PV(["Previous: Choose the kcat sources"]):::ctx
  AD["Ptot, f and sigma<br/>of the model adapter"]
  CF["calculate_f_factor<br/>f from PAXdb or proteomics"]:::opt
  FD["load_flux_data<br/>Ptot of a condition"]:::opt
  SP["set_prot_pool_size"]
  TU(["Tune kcats with sensitivity_tuning"]):::ctx
  AT(["Tune kcats with evotune"]):::ctx
  SF["fit_sigma<br/>lowers sigma when growth is above the target"]:::opt
  PV --> AD --> SP
  CF -.-> SP
  FD -.-> SP
  SP --> TU -.-> SF
  NP(["Next: Constrain enzymes with proteomics (optional)"]):::ctx
  NA(["Next: Analyse an ecModel"]):::ctx
  TU --> NP
  TU --> NA
  SF --> NP
  SF --> NA
  SP -.->|evotune, no sigma fit| AT
  AT --> NP
  AT --> NA
  click AT href "evotune.html"
  click PV href "kcat-sources.html"
  click TU href "standard-tuning.html"
  click NP href "proteomics.html"
  click NA href "analysis.html"
```
:::
::::
:::::

## Functions

| MATLAB | Python | Note |
|---|---|---|
| `setProtPoolSize` | `set_prot_pool_size` | set the upper bound of `prot_pool_exchange` from $P_{tot}$, $f$ and $\sigma$ |
| `calculateFfactor` | `calculate_f_factor` | calculate $f$ from `data/paxDB.tsv` or from proteomics data |
| `loadFluxData` | `load_flux_data` | read `data/fluxData.tsv`, which has a total protein content per condition |
| `sigmaFitter` | `fit_sigma` | fit $\sigma$ so that the ecModel reaches a growth rate |

## Setup

The ecModel has *k*{sub}`cat` values applied (see [Choose the *k*{sub}`cat` sources](kcat-sources.md)). The adapter keys `sigma`, `p_tot`, `f` and `gr_exp` are described in [Model adapter parameters](model-adapter-parameters.md#model-and-protein-pool).

## The three parameters

`setProtPoolSize` (Python: `set_prot_pool_size`) sets the upper bound of `prot_pool_exchange` to

$$ P_{tot} \cdot f \cdot \sigma \cdot 1000 $$

in mg/gDCW, the same unit as the enzyme cost of the reactions.

| Parameter | TOML key (MATLAB name) | Meaning | Unit | Default |
|---|---|---|---|---|
| $P_{tot}$ | `p_tot` (`Ptot`) | total protein content of the cell | g protein per gDCW | 0.5 |
| $f$ | `f` | mass fraction of the total protein that the enzymes of the ecModel account for | g enzyme/g protein | 0.5 |
| $\sigma$ | `sigma` | average saturation of the enzymes: the fraction of their maximum rate at which the enzymes work in the cell | none, 0 to 1 | 0.5 |

With the three defaults, the bound is 0.5 × 0.5 × 0.5 × 1000 = 125 mg/gDCW.

## Choose where the values come from

| Value | Source | Needs | Section |
|---|---|---|---|
| $P_{tot}$, $f$, $\sigma$ | the model adapter | values from the literature, or the defaults | [Set the pool from the adapter](#set-the-pool-from-the-adapter) |
| $f$ | `calculateFfactor` / `calculate_f_factor` with `data/paxDB.tsv` | a [PAXdb](https://pax-db.org) abundance file of the organism | [Calculate f](#calculate-f) |
| $f$ | `calculateFfactor` / `calculate_f_factor` with proteomics data | absolute proteomics data, loaded with `loadProtData` / `load_prot_data` | [Calculate f](#calculate-f) |
| $P_{tot}$ | `data/fluxData.tsv` | a measured total protein content for the condition | [Use the protein content of a condition](#use-the-protein-content-of-a-condition) |
| $\sigma$ | `sigmaFitter` / `fit_sigma` | a measured maximum growth rate | [Fit sigma to a growth rate](#fit-sigma-to-a-growth-rate) |

$P_{tot}$ and $f$ are measured properties of the cell; set them from data when data exist. $\sigma$ has no direct measurement, so it is the parameter that is fitted.

## Set the pool from the adapter

Each of $P_{tot}$, $f$ and $\sigma$ that is not given is read from the model adapter. The examples print the upper bound of `prot_pool_exchange` (mg/gDCW) after each of two calls. The first call uses the adapter values of the `full_ecModel` tutorial, and the second uses the given values for $P_{tot}$ and $f$. The output on this page is from one run with Gurobi and is [not checked automatically](index.md#executed-examples).

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
ecModel = setProtPoolSize(ecModel);
ecModel.ub(strcmp(ecModel.rxns, 'prot_pool_exchange'))
ecModel = setProtPoolSize(ecModel, 'Ptot', 0.45, 'f', 0.4);
ecModel.ub(strcmp(ecModel.rxns, 'prot_pool_exchange'))
```

```text
ans =
   125
ans =
   90.0000
```

The options are `Ptot`, `f`, `sigma` and `modelAdapter`. Without `modelAdapter`, the default adapter is used. The arguments can also be given by position: `setProtPoolSize(ecModel, Ptot, f, sigma, modelAdapter)`.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import set_prot_pool_size

print(set_prot_pool_size(ec_model))
print(set_prot_pool_size(ec_model, p_tot=0.45, f=0.4))
```

```text
125.0
90.00000000000001
```

The keywords are `p_tot`, `f` and `sigma`, and the adapter values are those of `ec_model.adapter.params`. The function changes `ec_model` in place and returns the bound it set. It raises a `ValueError` when a value is missing and the ecModel has no adapter.
:::
::::

The values given as arguments are not written to `model_adapter.toml`. The next call without arguments uses the adapter values again, and `sigmaFitter` (Python `fit_sigma`) also reads $P_{tot}$ and $f$ from the adapter when they are not given. To keep a calculated $f$ or a measured $P_{tot}$, write it to the key `f` or `p_tot` of `model_adapter.toml` and load the adapter again, or give it in every call. Give a fitted $\sigma$ in later calls of `setProtPoolSize` (Python `set_prot_pool_size`).

## Calculate f

$f$ is the mass of the measured proteins that are enzymes of the ecModel (in `ec.enzymes`), divided by the mass of all measured proteins. The abundances can be in any unit that is proportional to mass, because the unit cancels in the ratio. The abundances of `data/paxDB.tsv` are numbers of molecules (parts per million), so `calculateFfactor` (Python `calculate_f_factor`) multiplies them by the molecular weight (MW) of the protein from `data/uniprot.tsv`. The abundances of proteomics data are summed as they are; `loadProtData` (Python `load_prot_data`) gives them in mg/gDCW (see [Constrain enzymes with proteomics](proteomics.md)).

Without proteomics data, the function reads `data/paxDB.tsv` of the project and maps its genes to UniProt identifiers through `data/uniprot.tsv`. When there is no `data/paxDB.tsv` either, it gives a warning and returns 0.5. The proteomics data are loaded without filters, because the default filters of `loadProtData` (Python `load_prot_data`) remove proteins and add one standard deviation to each mean, which changes $f$. With several conditions in the proteomics data, the abundance of a protein is averaged over the conditions in which it is measured; [Set the protein pool for the condition](proteomics.md#set-the-protein-pool-for-the-condition) shows how to select one condition. The option `enzymes` replaces `ec.enzymes` as the list of proteins counted as enzymes. The examples print the *f* from `data/paxDB.tsv` and the *f* from the proteomics data of the `full_ecModel` tutorial:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

From `data/paxDB.tsv`:

```matlab
f = calculateFfactor(ecModel)
ecModel = setProtPoolSize(ecModel, 'f', f);
```

```text
f =
    0.4478
```

From proteomics data with three replicates:

```matlab
protData = loadProtData(3, 'filterData', false);
f = calculateFfactor(ecModel, 'protData', protData)
```

```text
f =
    0.5332
```
:::
:::{tab-item} 🐍 Python
:sync: python

From `data/paxDB.tsv`:

```python
from geckopy import calculate_f_factor

f = calculate_f_factor(ec_model)
print(f)
print(set_prot_pool_size(ec_model, f=f))
```

The second number is the upper bound of `prot_pool_exchange` (mg/gDCW) that `set_prot_pool_size` returns with this *f*:

```text
0.44779338837830057
111.94888841756605
```

The project is the one of `ec_model.adapter`.

From proteomics data with three replicates:

```python
from geckopy import load_prot_data

prot_data = load_prot_data(
    ec_model.adapter.params.path / "data" / "proteomics.tsv", [3], filter_data=False,
)
f = calculate_f_factor(ec_model, prot_data)
print(f)
```

```text
0.5331538851120664
```
:::
::::

The function returns 0 when no measured protein is an enzyme of the ecModel, in Python with a warning. An $f$ of 0, or close to 0, means that the protein identifiers of the data do not match `ec.enzymes`.

## Use the protein content of a condition

`data/fluxData.tsv` has one row per condition, with the total protein content in the column `Ptot` (g/gDCW), the growth rate and the exchange fluxes. [Project folder and data files](data-folder-files.md#columns-of-the-flux-files) describes its columns. To set the pool for one condition, give its $P_{tot}$. The examples use the first condition of the tutorial and print the upper bound of `prot_pool_exchange` (mg/gDCW):

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
params = ModelAdapterManager.getDefault().getParameters();
fluxData = loadFluxData(fullfile(params.path, 'data', 'fluxData.tsv'));
ecModel = setProtPoolSize(ecModel, 'Ptot', fluxData.Ptot(1));
ecModel.ub(strcmp(ecModel.rxns, 'prot_pool_exchange'))
```

```text
ans =
  105.7000
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import load_flux_data

flux_data = load_flux_data(ec_model.adapter.params.path / "data" / "fluxData.tsv")
print(set_prot_pool_size(ec_model, p_tot=float(flux_data.p_tot[0])))
```

```text
105.7
```
:::
::::

`constrainFluxData` (Python: `apply_flux_data_constraints`) sets the exchange fluxes and the growth rate of a condition, and does not change the protein pool. [Constrain enzymes with proteomics](proteomics.md) uses $P_{tot}$ and $f$ of the same condition.

## Fit sigma to a growth rate

`sigmaFitter` (Python: `fit_sigma`) sets the protein pool for a series of $\sigma$ values, maximises the objective for each, and selects the $\sigma$ whose growth rate is closest to the target. The target is `gr_exp` of the adapter unless it is given. $P_{tot}$ and $f$ are read from the adapter unless they are given. A target growth rate that is not above 0 raises an error.

Before the scan, the function sets the bounds of the objective reaction to 0 and 1000, and these bounds stay on the resulting ecModel. The objective must be the growth reaction. When the target is the maximum growth rate of the organism, the uptake of the carbon source must be unconstrained (lower bound -1000), because a limited uptake can keep the growth rate below the target at every $\sigma$. By default, the scan tests $\sigma$ = 0.01, 0.02, ..., 1 and calculates for each the error $100 \times |\mu_{target} - \mu| / \mu_{target}$ in percent. A $\sigma$ at which the model has no solution counts as growth 0. The resulting ecModel has the protein pool set for the selected $\sigma$. The examples print the fitted $\sigma$ of the `full_ecModel` tutorial after the *k*{sub}`cat` tuning:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
[ecModel, sigma] = sigmaFitter(ecModel, 'makePlot', false);
sigma
```

```text
sigma =
    0.5000
```

The options are `growthRate`, `Ptot`, `f`, `makePlot` (default `true`, a plot of the error against $\sigma$) and `modelAdapter`, as name-value pairs or by position in this order.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import fit_sigma

fit = fit_sigma(ec_model)
print(fit.sigma)
```

```text
0.5
```

`fit_sigma` changes `ec_model` in place and returns a `SigmaFitterResult` with `sigma`, and the arrays `sigma_grid`, `growth_grid` and `error_grid` (the error in percent) for a plot. The keywords `growth_rate`, `p_tot` and `f` replace the adapter values. The keyword `method` selects the search:

- `method="grid"` (default) tests $\sigma$ = 1/n, 2/n, ..., 1 with n = `n_sigma_steps` (default 100) and selects the first $\sigma$ with the smallest error.
- `method="bisect"` uses that the growth rate does not decrease when $\sigma$ increases. It searches the smallest $\sigma$ at which the growth rate reaches the target, to a resolution of $10^{-6}$, so the result is in general not a multiple of 0.01. When the growth rate at $\sigma$ 1 is below the target, it searches the smallest $\sigma$ at which the growth rate is within a relative $10^{-9}$ of the growth rate at $\sigma$ 1, the start of the plateau. The arrays of the result contain the $\sigma$ values that were tested.
:::
::::

The examples use the adapter values of $P_{tot}$ and $f$. Give a calculated $f$ in the call: `sigmaFitter(ecModel, 'f', f)` (Python `fit_sigma(ec_model, f=f)`).

With steps of 0.01 for $\sigma$, the growth rate after the fit can be slightly below or above the target. In the tutorial, it is 0.4120 1/h for the target of 0.41 1/h. An ecModel that ends below the target is infeasible when its growth rate is fixed at the target, so fix the growth rate at or below the maximum growth rate of the ecModel.

:::{difference} the scan has a tolerance for rounding differences of the solver in MATLAB, and none in Python
When the target is above the growth rate at $\sigma$ = 1 and the growth rate is constant from some $\sigma$ on, the growth rates on this plateau can differ by rounding errors of the solver. In MATLAB, `sigmaFitter` selects the smallest $\sigma$ whose error is at most the smallest error plus $10^{-9} \times 100 \times \mu_{best} / \mu_{target}$, where $\mu_{best}$ is the growth rate at the $\sigma$ with the smallest error. This tolerance allows a difference in growth rate of a relative $10^{-9}$ of $\mu_{best}$, so the result is the first $\sigma$ of the plateau with every solver. In Python, `fit_sigma` with `method="grid"` has no tolerance, and the result can be a later $\sigma$ of the plateau.
:::

When the growth rate after the fit stays below the target by more than the effect of one step of $\sigma$, the fitted $\sigma$ shows what limits growth:

- A $\sigma$ of 1 means that the protein pool still limits growth at the largest $\sigma$. The *k*{sub}`cat` values are too low, or $P_{tot}$ or $f$ is too small.
- A $\sigma$ below 1 is the start of a growth plateau, on which the protein pool does not limit growth. A nutrient bound, the network of the conventional genome-scale metabolic model (GEM) or the bounds from measured enzyme concentrations limit growth.

## Sigma and *k*{sub}`cat` tuning

$\sigma$ changes the protein pool of all enzymes by the same factor, and a *k*{sub}`cat` tuning changes the *k*{sub}`cat` values of the enzymes that limit growth (see [Choose a *k*{sub}`cat` tuning](kcat-tuning.md)). The two correct different errors, so the direction of the error decides which one to change:

- **Growth rate below the target.** Check first that the conventional GEM reaches the target, and that $P_{tot}$, $f$ and $\sigma$ are realistic for the organism. When they are, *k*{sub}`cat` values that are too low limit growth: tune the *k*{sub}`cat` values. Raising $\sigma$ or the pool to reach the target makes the pool compensate for the *k*{sub}`cat` values that are too low; a $\sigma$ fitted to such an ecModel is above the adapter value, and it is 1 when the growth rate stays below the target at every $\sigma$.
- **Growth rate above the target**, with the adapter values or after `sensitivityTuning` (Python `sensitivity_tuning`): lower $\sigma$ with `sigmaFitter` (Python `fit_sigma`). `sensitivityTuning` (Python `sensitivity_tuning`) only raises *k*{sub}`cat` values and cannot lower the growth rate.

With `sensitivityTuning` (Python `sensitivity_tuning`), the order is:

1. Set the pool with the adapter values of $P_{tot}$, $f$ and $\sigma$.
2. Tune the *k*{sub}`cat` values. The tuning solves the model first and stops without a change when the growth rate is at or above the target. Otherwise it multiplies a *k*{sub}`cat` by `foldChange` (Python `fold_change`), by default 10, in each step until the growth rate reaches the target, so the growth rate after tuning is often above the target.
3. When the growth rate is above the target, fit $\sigma$. `sigmaFitter` (Python `fit_sigma`) selects a $\sigma$ lower than the adapter value at which the growth rate is closest to the target (see [Lower sigma after the tuning](standard-tuning.md#lower-sigma-after-the-tuning)).

With evotune, $\sigma$ is not fitted: the pool is set with the adapter values, and evotune raises and lowers *k*{sub}`cat` values to fit the measured growth rates and exchange fluxes with that pool (see [The protein pool and sigma](evotune.md#the-protein-pool-and-sigma)).

Whether the pool limits growth shows when its bound is removed: the growth rate then rises. The minimal protein pool usage at the target growth rate (see [Minimise protein pool usage at fixed growth](analysis.md#minimise-protein-pool-usage-at-fixed-growth)) shows how much enzyme mass the current *k*{sub}`cat` values need. A pool of that size would let the ecModel reach the target, but it does not follow from $P_{tot}$, $f$ and $\sigma$ and it hides the *k*{sub}`cat` values that are too low, so it is a diagnostic and not a way to set the pool.

A fitted $\sigma$ close to 1 means that the enzymes work at their maximum rate on average; check the *k*{sub}`cat` values that limit growth in that case.

## Troubleshooting

| Problem | Possible reason | Solution |
|---|---|---|
| Error `setProtPoolSize:noPoolExchange` (Python: `ValueError`) that the model has no `prot_pool_exchange` | the model is a conventional GEM, or the reaction was removed after `makeEcModel` (Python: `make_ec_model`) | build the ecModel with `makeEcModel` (Python: `make_ec_model`) |
| `calculateFfactor` (Python: `calculate_f_factor`) gives a warning and returns 0.5 | there is no `data/paxDB.tsv` and no `protData` (Python: `prot_data`) was given | add the file, give `protData` (Python: `prot_data`), or keep the adapter value of $f$ |
| $f$ is 0 or close to 0 | the protein identifiers of the data do not match `ec.enzymes` | map the identifiers of the data to UniProt identifiers |
| Error `sigmaFitter:growthRate` (Python: `ValueError`) | the target growth rate, given or read from `gr_exp`, is not above 0 | set `gr_exp`, or give the growth rate |
| Error `gr_exp is not set in model_adapter.toml` (MATLAB identifier `GECKO:grExpNotSet`, Python `ValueError`) | no growth rate is given, and `model_adapter.toml` does not set `gr_exp` | set `gr_exp`, or give the growth rate |
| Python: `fit_sigma` raises a `ValueError` that `model.adapter` is None | the ecModel has no adapter attached, and `growth_rate`, `p_tot` or `f` is not given | attach the adapter, or give `growth_rate`, `p_tot` and `f` |
| The fitted $\sigma$ is 1 and the growth rate is below the target | the *k*{sub}`cat` values are too low, or $P_{tot}$ or $f$ is too small | check $P_{tot}$ and $f$, then tune the *k*{sub}`cat` values (see [Sigma and *k*{sub}`cat` tuning](#sigma-and-kcat-tuning)) |
| The fitted $\sigma$ is below 1 and the growth rate is far below the target | a nutrient bound, the network of the GEM or the bounds from measured enzyme concentrations limit growth | open the uptake of the carbon source, and check the growth rate of the conventional GEM with the same exchange bounds |
| The growth rate is free after `sigmaFitter` (Python: `fit_sigma`), although its bounds were fixed before | the function sets the bounds of the objective reaction to 0 and 1000, and the resulting ecModel keeps them | set the bounds of the growth reaction again |
| In Python, `fit_sigma` and the MATLAB function `sigmaFitter` give different $\sigma$ values for the same ecModel | on a growth plateau, `fit_sigma` with `method="grid"` has no tolerance for rounding errors of the solver | in Python, use `method="bisect"`, or compare the growth rates in `fit.growth_grid` |

## See also

- [Introduction to ecModels](introduction.md), for the enzyme constraint and the role of the protein pool.
- [Choose a *k*{sub}`cat` tuning](kcat-tuning.md), when the growth rate stays below the target.
- [Constrain enzymes with proteomics](proteomics.md), for $P_{tot}$ and $f$ of a condition with measured enzyme levels.
