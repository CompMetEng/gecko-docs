# Load and simulate an ecModel

Load an ecModel, also one that somebody else built, change its bounds and its objective, compute and inspect a flux distribution, and export the ecModel. The other pages of the guide assume these operations. They work on conventional GEMs and ecModels in both languages, with functions of RAVEN in MATLAB and of cobrapy in Python.

## Functions

| MATLAB | Python | Note |
| --- | --- | --- |
| `loadEcModel`, `readYAMLmodel` (RAVEN) | `load_ec_model` | load an ecModel from a project folder or from a file |
| `mergeSharedEnzymes` | (not needed) | join the entries of enzymes that share a UniProt accession |
| `getExchangeRxns` (RAVEN) | `Model.exchanges` | the exchange reactions of the model |
| `setParam` | `Reaction.upper_bound`, `Reaction.lower_bound`, `Model.objective` | sets bounds and the objective |
| `solveLP` | `Model.optimize` | runs FBA, or parsimonious FBA with the argument `1` in MATLAB |
| `getPfbaEnzymes` | `pfba_enzymes` | minimises the total enzyme usage |
| `printFluxes` | `Solution.fluxes` | prints the nonzero fluxes |
| `exportToExcelFormat` | `Series.to_excel` | MATLAB writes the model to a spreadsheet, and Python writes the fluxes |
| `exportModel` | `cobra.io.write_sbml_model` | writes an SBML file |

## Setup

The examples use the ecModel of the `full_ecModel` tutorial (`ecModel` in MATLAB, `ec_model` in Python) and, for the objective, the model adapter parameters `params`. The project folder is `ecMyModel`. An ecModel in another project folder is loaded in the same way: the tutorial project [`tutorials/full_ecModel`](https://github.com/CompMetEng/GECKO/tree/main/tutorials/full_ecModel) of the GECKO repository has the ecModel in `models/ecYeastGEM.yml`, and `loadEcModel('ecYeastGEM.yml')` (Python `load_ec_model("ecYeastGEM.yml", adapter)`) loads it.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
adapter  = ModelAdapterManager.setDefault('ecMyModel');
params   = adapter.getParameters();
ecModel  = loadEcModel();        % models/ecModel.yml
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import ModelAdapter, load_ec_model

adapter = ModelAdapter.from_folder("ecMyModel")
params = adapter.params
ec_model = load_ec_model("ecModel.yml", adapter=adapter)
```
:::
::::

## Load an ecModel from a file

An ecModel that somebody else built is often a single YAML file without a project folder. `loadEcModel` (Python `load_ec_model`) reads the file of the project, so this file is read with the readers below. The model has one enzyme per UniProt accession; a file that names an accession in several enzymes needs `mergeSharedEnzymes` in MATLAB, which `loadEcModel` calls itself. In Python, `load_ec_model` does this for a file as well, and it takes a path without a model adapter when the path is absolute. The example prints the size of the ecModel of the guide examples:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
fromFile = readYAMLmodel('ecMyModel/models/ecModel.yml');
fromFile = mergeSharedEnzymes(fromFile);
fprintf('%d reactions, %d enzymes\n', numel(fromFile.rxns), numel(fromFile.ec.enzymes));
```

```text
8207 reactions, 1147 enzymes
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from pathlib import Path

from_file = load_ec_model(Path("ecMyModel/models/ecModel.yml").resolve())
print(f"{len(from_file.reactions)} reactions, {len(from_file.ec.enzymes)} enzymes")
```

```text
8207 reactions, 1147 enzymes
```
:::
::::

Without a model adapter, the parameters of the project are not available, so the biomass reaction, the carbon source and the protein pool parameters are given by their identifiers. The functions that read these parameters, such as `setProtPoolSize` (Python `set_prot_pool_size`) and the *k*{sub}`cat` tuning, need an adapter or the values as arguments.

## Check a loaded ecModel

A saved ecModel keeps the bounds of its last use, so the medium of the file is not always the medium of the next simulation. These three checks show what the file holds: how many exchange reactions are open for uptake, the growth rate, how much of the protein pool the solution uses, and the uptake of the carbon source.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
[~, exchIdx] = getExchangeRxns(ecModel);
openUptake = exchIdx(ecModel.lb(exchIdx) < 0);
fprintf('%d exchange reactions are open for uptake\n', numel(openUptake));

sol  = solveLP(ecModel);
pool = strcmp(ecModel.rxns, 'prot_pool_exchange');
fprintf('growth: %.4f 1/h\n', sol.f);
fprintf('protein pool: %.1f of %.1f mg/gDCW\n', sol.x(pool), ecModel.ub(pool));
fprintf('%s uptake: %.3f mmol/gDCW/h\n', params.c_source, ...
    -sol.x(strcmp(ecModel.rxns, params.c_source)));
```

```text
16 exchange reactions are open for uptake
growth: 0.4110 1/h
protein pool: 111.9 of 111.9 mg/gDCW
r_1714 uptake: 28.800 mmol/gDCW/h
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
open_uptake = [r.id for r in ec_model.exchanges if r.lower_bound < 0]
print(f"{len(open_uptake)} exchange reactions are open for uptake")

sol = ec_model.optimize()
pool = ec_model.reactions.get_by_id("prot_pool_exchange")
print(f"growth: {sol.objective_value:.4f} 1/h")
print(f"protein pool: {sol.fluxes[pool.id]:.1f} of {pool.upper_bound:.1f} mg/gDCW")
print(f"{params.c_source} uptake: "
      f"{-sol.fluxes[params.c_source]:.3f} mmol/gDCW/h")
```

```text
16 exchange reactions are open for uptake
growth: 0.4110 1/h
protein pool: 111.9 of 111.9 mg/gDCW
r_1714 uptake: 28.800 mmol/gDCW/h
```
:::
::::

The sixteen open uptake reactions are the minimal medium of yeast-GEM: glucose, ammonium, phosphate, sulphate, oxygen, water, protons and eight ions. The protein pool usage equals its upper bound, so the enzymes limit growth here; a usage below the bound means that a bound of the model limits the solution. The uptake of the carbon source is unlimited in this file, and a measured condition is set before the simulation ([Compare an ecModel with measured conditions](experimental-data.md)).

The three checks show that the ecModel was loaded and constrained as intended. They do not show that its predictions are right: for that, compare it with measured conditions.

## Set bounds and the objective

Set the upper bound of a reaction to ten:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
ecModel = setParam(ecModel, 'ub', 'r_0003', 10);
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
ec_model.reactions.get_by_id("r_0003").upper_bound = 10
```
:::
::::

Set the lower bound of a reaction to zero:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
ecModel = setParam(ecModel, 'lb', 'r_0003', 0);
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
ec_model.reactions.get_by_id("r_0003").lower_bound = 0
```
:::
::::

Set the objective to maximise flux through the biomass reaction:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
ecModel = setParam(ecModel, 'obj', params.bioRxn, 1);
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
ec_model.objective = params.bio_rxn
```
:::
::::

## Run flux balance analysis

Perform FBA, optimising the objective. The output is the growth rate (1/h) of the ecModel of the `full_ecModel` tutorial, with the bounds set above:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
sol = solveLP(ecModel);
sol.f
```

```text
ans =
    0.4110
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
sol = ec_model.optimize()
sol.objective_value
```

```text
0.4109957...
```
:::
::::

Perform parsimonious FBA, optimising the objective and minimising the total sum of flux:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
sol = solveLP(ecModel, 1);
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from cobra.flux_analysis import pfba

sol = pfba(ec_model)
```
:::
::::

:::::{admonition} Enzyme-aware pFBA
:class: tip

`getPfbaEnzymes` (Python: `pfba_enzymes`) minimises the total enzyme usage, the L1 norm of the `usage_prot_*` fluxes, in place of the total flux of all reactions. [Enzyme usage and bottlenecks](enzyme-usage.md) uses it to find the flux distribution with the least enzyme mass. It is not available for light ecModels, which have no `usage_prot_*` reactions to minimise.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
sol = getPfbaEnzymes(ecModel);
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import pfba_enzymes

sol = pfba_enzymes(ec_model)
```
:::
::::
:::::

## Inspect fluxes

Inspect the nonzero fluxes, through the exchange reactions or through all reactions. The output lists the exchange fluxes of the solution of `getPfbaEnzymes` (Python `pfba_enzymes`) for the ecModel of the `full_ecModel` tutorial, in mmol per gDCW and hour:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

Through exchange reactions (reactions without substrates or without products, as `getExchangeRxns` defines them; the `usage_prot_<id>` reactions have the protein pool as substrate and the enzyme pseudometabolite as product, so the list contains `prot_pool_exchange` and no usage reaction). The flux of `prot_pool_exchange` is in mg/gDCW, and the flux of `r_2111` is the growth rate in 1/h:

```matlab
printFluxes(ecModel, sol.x)
```

```text
EXCHANGE FLUXES:
r_1654	(ammonium exchange):	-2.7054
r_1672	(carbon dioxide exchange):	43.9075
r_1714	(D-glucose exchange):	-28.8003
r_1761	(ethanol exchange):	45.3836
r_1810	(L-glycine exchange):	0.033244
r_1814	(glycolaldehyde exchange):	2.6057e-05
r_1832	(H+ exchange):	12.9508
r_1861	(iron(2+) exchange):	-1.2905e-05
r_1992	(oxygen exchange):	-0.25942
r_2005	(phosphate exchange):	-0.11473
r_2020	(potassium exchange):	-0.0014919
r_2049	(sodium exchange):	-0.0016317
r_2056	(succinate exchange):	5.2911
r_2060	(sulphate exchange):	-0.057231
r_2100	(water exchange):	11.138
r_2111	(growth):	0.411
r_4593	(chloride exchange):	-0.00053018
r_4594	(Cu2(+) exchange):	-0.00027085
r_4595	(Mn(2+) exchange):	-0.001122
r_4596	(Zn(2+) exchange):	-0.00030742
r_4597	(Mg(2+) exchange):	-0.00051068
r_4600	(Ca(2+) exchange):	-8.9186e-05
r_4788	((2S)-2-amino-5-hydroxy-4-oxopentanoate sink):	4.9319e-07
prot_pool_exchange	(prot_pool_exchange):	111.9488
```

Through all reactions:

```matlab
printFluxes(ecModel, sol.x, false)
```
:::
:::{tab-item} 🐍 Python
:sync: python

`sol.fluxes` is a pandas Series indexed by reaction id, so this is ordinary pandas filtering. Through all reactions:

```python
print(sol.fluxes[sol.fluxes != 0])
```

Restricted to exchange reactions, whose output is shown:

```python
exchange_ids = [r.id for r in ec_model.exchanges]
print(sol.fluxes[exchange_ids][sol.fluxes[exchange_ids] != 0])
```

```text
r_1654    -2.705358
r_1672    43.907509
r_1714   -28.800315
r_1761    45.383617
r_1810     0.033244
r_1814     0.000026
r_1832    12.950825
r_1861    -0.000013
r_1992    -0.259418
r_2005    -0.114728
r_2020    -0.001492
r_2049    -0.001632
r_2056     5.291082
r_2060    -0.057231
r_2100    11.137998
r_4593    -0.000530
r_4594    -0.000271
r_4595    -0.001122
r_4596    -0.000307
r_4597    -0.000511
r_4600    -0.000089
Name: fluxes, dtype: float64
```
:::
::::

:::{difference} MATLAB also lists `r_2111` (growth) and `prot_pool_exchange`
`printFluxes` counts every reaction without substrates or without products as an exchange reaction. `ec_model.exchanges` holds the exchange reactions of the extracellular compartment, and the metabolites of `r_2111` and `prot_pool_exchange` are in the cytoplasm.
:::

## Change the carbon source

An ecModel takes up every carbon source whose exchange reaction is open. To simulate another one, close the uptake of the current carbon source and open the other, in a copy of the ecModel. The example grows the ecModel on ethanol (`r_1761`), whose maximum growth rate in `maxGrowth.tsv` of the `full_ecModel` tutorial is 0.12 1/h:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
ethanol = setParam(ecModel, 'lb', 'r_1714', 0);       % glucose
ethanol = setParam(ethanol, 'lb', 'r_1761', -1000);   % ethanol
sol = solveLP(ethanol);
fprintf('growth on ethanol: %.4f 1/h\n', sol.f);
```

```text
growth on ethanol: 0.0548 1/h
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
ethanol = ec_model.copy()
ethanol.reactions.get_by_id("r_1714").lower_bound = 0       # glucose
ethanol.reactions.get_by_id("r_1761").lower_bound = -1000   # ethanol
print(f"growth on ethanol: {ethanol.slim_optimize():.4f} 1/h")
```

```text
growth on ethanol: 0.0548 1/h
```
:::
::::

This ecModel grows at less than half the measured rate on ethanol. It was tuned to the maximum growth rate on glucose alone, so the *k*{sub}`cat` values of the reactions that another carbon source needs were never corrected ([Compare an ecModel with measured conditions](experimental-data.md)).

`setExchangeBounds` (Python `set_exchange_bounds`) sets a medium of several metabolites at once. Its option `closeOthers` closes the uptake of the metabolites that are not named, but on an ecModel `prot_pool_exchange` runs in the opposite direction to the other exchange reactions, so the function warns that it sets `closeOthers` to false and the other uptake reactions stay open. Close them before the call when only the named metabolites may be taken up.

Growth without oxygen needs more than closing the oxygen uptake: the biomass composition and the uptake of sterols and fatty acids change as well, and these changes differ per organism. The `full_ecModel` tutorial of GECKO shows them for yeast.

## Export results and models

Export to a spreadsheet, for example to look up reaction identifiers:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
exportToExcelFormat(ecModel, 'filename.xlsx');
```
:::
:::{tab-item} 🐍 Python
:sync: python

Write the solution directly with pandas:

```python
sol.fluxes.to_excel("filename.xlsx")
```
:::
::::

:::{difference} MATLAB writes the model and Python writes the fluxes
`exportToExcelFormat` writes the reactions, metabolites, compartments and genes of the model, without a flux distribution. The sheets `ENZYMES` and `ENZRXNS` hold the enzymes and the enzyme-constrained reactions of `ecModel.ec`. geckopy has no dedicated spreadsheet exporter, so the Python example writes the fluxes of the solution.
:::

Export the ecModel to an SBML file for use in other constraint-based modelling software:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
exportModel(ecModel, 'filename.xml');
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
import cobra

cobra.io.write_sbml_model(ec_model, "filename.xml")
```
:::
::::

As on [Build an ecModel](first-ecmodel.md#7-save-the-ecmodel), the SBML file does not retain the fields of `ecModel.ec` (Python `ec_model.ec`).

## Troubleshooting

| Problem | Possible reason | Solution |
|---|---|---|
| Warning `Reactions not present in model, will be ignored` from `setParam` (Python: `KeyError` from `get_by_id`) | no reaction of the ecModel has this identifier; `makeEcModel` (Python: `make_ec_model`) adds the suffixes `_REV` and `_EXP_<n>` to split reactions | use the identifier of the ecModel, for example `r_0003_REV` for the reverse direction |
| Error `Invalid set of bounds for reaction(s)` from `setParam` (Python: `ValueError` from the bound setter) | the new lower bound is above the upper bound, or the reverse | change the other bound first: to raise both bounds, set the upper bound before the lower bound, and to lower both, the lower bound first (Python: set both at once with `Reaction.bounds = (lb, ub)`) |
| `sol.stat` is -1 and `sol.x` is empty (Python: `sol.status` is `infeasible`) | the bounds cannot be met together, for example a fixed growth rate above the growth that the protein pool allows | relax the fixed bounds one at a time to find the bound that makes the problem infeasible |
| In MATLAB, `solveLP(ecModel, 1)` does not finish within ten minutes | the solver is GLPK | Select HiGHS with `setRavenSolver('highs')`, which solved this problem in 4 s on the tuned ecModel of the `full_ecModel` tutorial, or Gurobi with `setRavenSolver('gurobi')` |
| `getPfbaEnzymes` (Python `pfba_enzymes`) raises an error that a full ecModel is required | the ecModel is light and has no `usage_prot_<id>` reactions | use `solveLP(ecModel, 1)` (Python: `pfba`), or build a full ecModel |
| An ecModel read from an SBML file has no `ec` structure | `exportModel` (Python `cobra.io.write_sbml_model`) does not write the `ec` fields | save the ecModel with `saveEcModel` (Python: `save_ec_model`) as YAML for further GECKO work |

## See also

- [Choose a *k*{sub}`cat` tuning](kcat-tuning.md)
- [Objectives, flux ranges and sampling](analysis.md)
- [Enzyme usage and bottlenecks](enzyme-usage.md)
