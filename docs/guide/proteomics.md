# Constrain enzymes with proteomics

<!-- run-examples: skip-file -->

Load the absolute proteomics data and the exchange fluxes of one experiment, bound the usage of each measured enzyme by its concentration, set the protein pool for the experiment, and constrain the exchange reactions and the growth rate. At the end, the ecModel describes the experiment, and solving it shows whether the ecModel reaches the measured growth rate. Proteomics data require a full ecModel, which has a usage reaction per enzyme; a light ecModel has none (see [Choose the ecModel structure](ecmodel-structure.md)).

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
  PV(["Previous: a functional full ecModel"]):::ctx
  LD["loadProtData<br/>fillEnzConcs"]
  LV["levelComplexConcs"]:::opt
  CE["constrainEnzConcs"]
  IZ["getIsozymeCoverage<br/>zeroUnmeasuredIsozymes"]:::opt
  FD["loadFluxData<br/>Ptot and fluxes of the condition"]
  PP["calculateFfactor (optional)<br/>setProtPoolSize"]
  FL["constrainFluxData<br/>exchange fluxes and growth rate"]
  GR{"Growth reaches the measured growth rate?"}
  PV --> LD --> LV --> CE --> IZ --> FD --> PP --> FL --> GR
  LD --> CE
  CE --> FD
  NX(["Next: Relax proteomics constraints"]):::ctx
  NA(["Next: Analyse an ecModel"]):::ctx
  GR -->|no| NX
  GR -->|yes| NA
  click PV href "first-ecmodel.html"
  click NX href "relaxing-proteomics.html"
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
  PV(["Previous: a functional full ecModel"]):::ctx
  LD["load_prot_data<br/>fill_enz_concs"]
  LV["level_complex_concs"]:::opt
  CE["constrain_enz_concs"]
  IZ["get_isozyme_coverage<br/>zero_unmeasured_isozymes"]:::opt
  FD["load_flux_data<br/>Ptot and fluxes of the condition"]
  PP["calculate_f_factor (optional)<br/>set_prot_pool_size"]
  FL["apply_flux_data_constraints<br/>exchange fluxes and growth rate"]
  GR{"Growth reaches the measured growth rate?"}
  PV --> LD --> LV --> CE --> IZ --> FD --> PP --> FL --> GR
  LD --> CE
  CE --> FD
  NX(["Next: Relax proteomics constraints"]):::ctx
  NA(["Next: Analyse an ecModel"]):::ctx
  GR -->|no| NX
  GR -->|yes| NA
  click PV href "first-ecmodel.html"
  click NX href "relaxing-proteomics.html"
  click NA href "analysis.html"
```
:::
::::
:::::

## Functions

| MATLAB | Python | Note |
| --- | --- | --- |
| `loadProtData` | `load_prot_data` | reads `proteomics.tsv`, filters it and averages the replicates of each condition |
| `fillEnzConcs` | `fill_enz_concs` | writes the concentrations of one condition to `ec.concs` |
| `levelComplexConcs` | `level_complex_concs` | gives the subunits of each complex one abundance |
| `constrainEnzConcs` | `constrain_enz_concs` | sets the concentrations as upper bounds of the `usage_prot_<id>` reactions |
| `getIsozymeCoverage` | `get_isozyme_coverage` | lists the reactions with a measured and an unmeasured isozyme |
| `zeroUnmeasuredIsozymes` | `zero_unmeasured_isozymes` | lowers the usage bound of the unmeasured isozymes of these reactions |
| `calculateFfactor` | `calculate_f_factor` | calculates f from the proteomics data |
| `setProtPoolSize` | `set_prot_pool_size` | sets the upper bound of `prot_pool_exchange` to $P_{tot} \cdot f \cdot \sigma \cdot 1000$ mg/gDCW |
| `loadFluxData` | `load_flux_data` | reads `fluxData.tsv` |
| `constrainFluxData` | `apply_flux_data_constraints` | sets the bounds of the growth rate and the exchange reactions of one condition |

## Setup

A full ecModel with *k*{sub}`cat` values and a protein pool (see [Build an ecModel with the default settings](first-ecmodel.md)), in the variable `ecModel` (Python `ec_model`), and the files `data/proteomics.tsv` and `data/fluxData.tsv` of the project. In MATLAB, the model adapter of the project is the default adapter, and `params = ModelAdapterManager.getDefault().getParameters();` holds its parameters; in Python, `params = ec_model.adapter.params` holds them. The objective is the biomass reaction, maximised: `ecModel = setParam(ecModel, 'obj', params.bioRxn, 1);` in MATLAB, and `ec_model.objective = params.bio_rxn` with `ec_model.objective_direction = "max"` in Python (see [Load and simulate an ecModel](basic-model-operations.md)). The examples use the `proteomics.tsv` of the tutorial, which has one condition of three replicates, and select the first condition in both files.

## Choose the options

| Choice | Options | Criteria |
| --- | --- | --- |
| Complexes | level with `levelComplexConcs` / `level_complex_concs`, or keep each subunit as measured | Level when the subunits of a complex are measured at different amounts. |
| Unmeasured isozymes | no bound (default), a bound at the detection limit, or a bound of 0 | A protein that is missing from the data can be absent or below the detection limit. |
| f | the value in `model_adapter.toml`, or `calculateFfactor` / `calculate_f_factor` on the proteomics of the condition | f from the same proteomics data describes the same proteome as the concentrations. |
| Exchange fluxes | `'loose'`, or a percentage around the measured value | A percentage forces a flux through each reaction. |
| Growth rate | `'max'` or `'min'` | `'max'` suits growth as objective; `'min'` suits the minimal protein pool usage as objective. |

A complex that is bounded subunit by subunit carries no more flux than its least abundant subunit allows. Levelling uses the subunit copies in `ec.rxnEnzMat` (Python `ec.rxn_enz_mat`), which come from the complex data (`applyComplexData` / `apply_complex_data`); without complex data, every subunit counts as one copy.

An unmeasured isozyme without a bound can carry the flux of a measured one. A bound of 0 treats the protein as absent; a bound at the detection limit treats it as present at a low amount.

The f in `model_adapter.toml` is often calculated from PaxDB data, or is the default 0.5 (see [Set the protein pool](protein-pool.md)).

`'loose'` bounds each exchange reaction between 0 and the measured value. With a percentage, an error in the fluxes or in the enzyme data can make the ecModel infeasible. `'max'` sets the measured growth rate as upper bound and `'min'` as lower bound (see [Objectives, flux ranges and sampling](analysis.md) for the objectives).

Start with `'loose'` and `'max'`. The ecModel then has a solution also when the proteomics limit growth, unless the measured enzymes limit the energy metabolism below a fixed maintenance requirement. This happens in the `full_ecModel` tutorial when the concentrations of the complexes are not levelled. `flexibilizeEnzConcs` (Python `flexibilize_enz_concs`) and `relaxProteomicsGreedy` (Python `relax_proteomics_greedy`) need a solution, and `relaxEnzConcs` (Python `relax_enz_concs`) does not (see [Relax proteomics constraints](relaxing-proteomics.md)). With `'min'`, an ecModel that cannot reach the growth rate is infeasible.

## Prepare the data files

`data/proteomics.tsv` is tab-delimited with one header row. The first column holds the UniProt identifiers, and every following column holds one replicate, in mg/gDCW. The replicates of the first condition come first, then those of the second condition, and so on. The header must have one column more than the total number of replicates; otherwise `loadProtData` (Python `load_prot_data`) raises the error `loadProtData:replicateMismatch` (Python: `ValueError`). A cell with `NA`, `na`, `NaN`, `#VALUE!` or no value is not measured, and a row without an identifier is removed. Any other cell that is not a number, such as a number with a decimal comma, raises the error `loadProtData:invalidCell` (Python: `ValueError`), which names the row and the column. Relative proteomics data cannot be used: a concentration in another unit gives wrong bounds and no error.

`data/fluxData.tsv` is tab-delimited with one header row and one row per condition. The columns are the condition name, the total protein content Ptot (g/gDCW), the growth rate (1/h), and then one column per exchange reaction, in mmol/gDCW/h, negative for uptake and positive for excretion. The header of an exchange column has the form `<metabolite> (<reaction id>)`. Optional columns `weight` and `source` can be at any position. [Compare an ecModel with measured conditions](experimental-data.md) describes the columns. A line with a different number of cells than the header raises an error. The example shows 7 of the 17 columns of `fluxData.tsv` in the `full_ecModel` tutorial of GECKO, which uses yeast-GEM; `r_1714` is the glucose exchange of yeast-GEM:

```text
Condition	Ptot	grRate	glucose (r_1714)	CO2 (r_1672)	oxygen (r_1992)	ethanol (r_1761)
Std	0.4228	0.1	-1.1	2.7	-2.5	1.00E-05
```

The `proteomics.tsv` of the same tutorial has one condition with three replicates, so the examples below load it with `loadProtData(3)` (Python `load_prot_data(..., [3])`). Two conditions of three replicates each are loaded with `loadProtData([3, 3])` (Python `load_prot_data(..., [3, 3])`), which raises `loadProtData:replicateMismatch` (Python: `ValueError`) on the file of the tutorial. See [Project folder and data files](data-folder-files.md) for the other files of the project.

## Load the proteomics data

`loadProtData` (Python `load_prot_data`) takes the number of replicates of each condition, in the order of the columns. It returns one column per condition. With the default settings, it filters each condition in this order:

| MATLAB | Python | Default | Effect |
| --- | --- | --- | --- |
| `maxMissing` | `max_missing` | 2/3 | a protein measured in fewer than this fraction of the replicates is removed; a vector gives one value per condition |
| `maxRSD` | `max_rsd` | 1 | a protein with a higher relative standard deviation over the replicates is removed |
| `addStdevs` | `add_stdevs` | 1 | the concentration is the mean of the replicates plus this number of standard deviations |
| `minVal` | `min_val` | 0 | a protein with a lower concentration is removed |
| `cutLowest` | `cut_lowest` | 5 | this percentage of the lowest concentrations is removed |
| `filterData` | `filter_data` | true | false skips the filters above and returns the mean of the replicates |
| `zerosAsMeasured` | `zeros_as_measured` | false | whether a 0 is a measurement |

A protein that is removed is NaN for that condition, and its enzyme draws from the protein pool without a bound of its own. By default a 0 is read as not measured, because proteomics reports a protein below the detection limit as 0 or as missing. With `zerosAsMeasured` (Python `zeros_as_measured`) true, a 0 counts as a measured replicate, and a protein measured as 0 in every replicate keeps the concentration 0. `constrainEnzConcs` (Python `constrain_enz_concs`) then sets the usage bound of its enzyme to 0, which removes every flux through the enzyme. Set it to true when a 0 means that the protein is absent, for example in a deletion strain.

`fillEnzConcs` (Python `fill_enz_concs`) writes the concentrations of one condition to `ec.concs` and sets every other enzyme to NaN. The condition index starts at 1 in MATLAB and at 0 in Python.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
% one condition with three replicates
protData = loadProtData(3);
ecModel  = fillEnzConcs(ecModel, protData, 'dataCol', 1);
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import fill_enz_concs, load_prot_data

params = ec_model.adapter.params
# one condition with three replicates
prot_data = load_prot_data(params.path / "data" / "proteomics.tsv", [3])
fill_enz_concs(ec_model, prot_data, data_col=0)
```
:::
::::

To check the unit, compare the sum of the concentrations of all proteins in `protData` (Python `prot_data`) with $P_{tot}$, which `fluxData.tsv` gives in g/gDCW. In the `full_ecModel` tutorial, the sum is 220 mg/gDCW with the default filters and 203 mg/gDCW with `filterData` (Python `filter_data`) false, and $P_{tot}$ is 0.4228 g/gDCW, that is 422.8 mg/gDCW. The measured proteins are part of the total protein, so a sum above $P_{tot}$ shows an error in the unit or in the data. The output on this page is from one run with Gurobi and is [not checked automatically](index.md#executed-examples).

## Level the concentrations of complexes

`levelComplexConcs` (Python `level_complex_concs`) runs after `fillEnzConcs` (Python `fill_enz_concs`) and before `constrainEnzConcs` (Python `constrain_enz_concs`). It groups the enzymes of the reactions with several subunits into complexes (`getComplexFamilies` / `complex_families`), converts the concentrations to molar amounts with `ec.mw`, and writes the median over the measured subunits, per copy, back to every subunit of the complex, multiplied by its copies. The option `statistic` selects `'median'` or `'mean'`. Two enzyme sets are one complex when they share at least `minShared` (Python `min_shared`), by default 2, subunits and at least the fraction `minOverlap` (Python `min_overlap`), by default 0.5, of the subunits of the larger set; isozyme variants of a complex and the same complex on several reactions are then one complex. One shared protein, such as cytochrome c, thioredoxin or the E3 subunit of the 2-oxo-acid dehydrogenases, does not join two complexes. The option `families` takes the output of `getComplexFamilies` (Python: `complex_families`), for a grouping with other values of these two limits. With `fillMissing` (Python `fill_missing`) true (default), an unmeasured subunit of a complex receives the concentration of the complex. A subunit in two complexes belongs to the complex whose enzyme sets catalyse more reactions. A subunit in three or more complexes, in two complexes of equal weight, or that also catalyses a reaction alone keeps its measured value, and a subunit measured as 0 stays 0.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
[ecModel, levelResult] = levelComplexConcs(ecModel);
levelResult
```

```text
levelResult =
  struct with fields:

    adjusted: {65x1 cell}
       added: {49x1 cell}
      shared: {25x1 cell}
     skipped: {51x1 cell}
```

`levelResult` is a structure with one field for each list.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import level_complex_concs

level_result = level_complex_concs(ec_model)
print(len(level_result.adjusted), len(level_result.added),
      len(level_result.shared), len(level_result.skipped))
```

```text
65 49 25 51
```

`level_complex_concs` changes `ec_model.ec.concs` and returns a `LevelComplexResult` with one attribute for each list.
:::
::::

The output is from the `full_ecModel` tutorial. It gives the number of entries in each list of the result: `adjusted` (measured subunits that received the concentration of the complex), `added` (unmeasured subunits that received it), `shared` (subunits kept as measured) and `skipped` (complexes without a measured subunit), in this order.

An ecModel with levelled complexes is relaxed per complex (see [Relax proteomics constraints](relaxing-proteomics.md)).

## Apply the concentrations as bounds

`constrainEnzConcs` (Python `constrain_enz_concs`) sets the upper bound of the `usage_prot_<id>` reaction of each enzyme with a concentration to that concentration, and the upper bound of each enzyme with NaN to 1000. Every usage reaction draws from the protein pool, also when it has a measured bound.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
ecModel = constrainEnzConcs(ecModel);
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import constrain_enz_concs

constrain_enz_concs(ec_model)
```
:::
::::

The option `removeConstraints` (Python: `remove_constraints`) resets all usage bounds to 1000 and leaves `ec.concs` unchanged. The option `restrictTo` (Python: `restrict_to`) takes a list of UniProt identifiers; the usage reactions of the other enzymes keep their bounds.

## Limit unmeasured isozymes

A reaction can have a measured isozyme and an unmeasured one. The unmeasured isozyme then draws from the protein pool without a bound, and the ecModel can use it in place of the measured one. `getIsozymeCoverage` (Python `get_isozyme_coverage`) lists these reactions and does not change the ecModel. `zeroUnmeasuredIsozymes` (Python `zero_unmeasured_isozymes`) runs after `constrainEnzConcs` (Python `constrain_enz_concs`), calls `getIsozymeCoverage` (Python `get_isozyme_coverage`), and lowers the usage bound of the enzymes of the unmeasured isozymes. The method `'zero'` (default) sets the bound to 0; `'detectionLimit'` (Python: `"detection_limit"`) sets it to `limit` in mg/gDCW, by default the smallest concentration above 0 in `ec.concs`. An enzyme that also catalyses a reaction without a measured isozyme is not changed. `ec.concs` is not changed, and no other GECKO function calls `zeroUnmeasuredIsozymes` (Python `zero_unmeasured_isozymes`). The examples print the first five rows of `coverage` and of `changed` in the `full_ecModel` tutorial:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
[coverage, zeroable] = getIsozymeCoverage(ecModel);
[ecModel, changed] = zeroUnmeasuredIsozymes(ecModel, 'method', 'detectionLimit');
head(coverage, 5)
head(changed, 5)
```

```text
         rxn          nEntries    nMeasured    nUnmeasured    measuredEnzymes    unmeasuredEnzymes    sharedEnzymes
    ______________    ________    _________    ___________    _______________    _________________    _____________
    {'r_0018'    }       3            2             1           {2x1 cell}          {1x1 cell}         {0x1 cell}
    {'r_0018_REV'}       3            2             1           {2x1 cell}          {1x1 cell}         {0x1 cell}
    {'r_0024'    }       2            1             1           {1x1 cell}          {1x1 cell}         {0x1 cell}
    {'r_0033'    }       2            1             1           {1x1 cell}          {1x1 cell}         {1x1 cell}
    {'r_0062'    }       3            2             1           {2x1 cell}          {1x1 cell}         {0x1 cell}
     uniprot      newUpperBound
    __________    _____________
    {'P80235'}      0.0040388
    {'P32784'}      0.0040388
    {'P18238'}      0.0040388
    {'P38131'}      0.0040388
    {'P38139'}      0.0040388
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import get_isozyme_coverage, zero_unmeasured_isozymes

coverage, zeroable = get_isozyme_coverage(ec_model)
changed = zero_unmeasured_isozymes(ec_model, method="detection_limit")
print(coverage.head())
print(changed.head())
```

```text
          rxn  n_entries  n_measured  n_unmeasured  measured_enzymes unmeasured_enzymes shared_enzymes
0      r_0018          3           2             1  [P53090, P47039]           [P10356]             []
1  r_0018_REV          3           2             1  [P53090, P47039]           [P10356]             []
2      r_0024          2           1             1          [P06208]           [Q12166]             []
3      r_0033          2           1             1          [P22434]           [P06776]       [P06776]
4      r_0062          3           2             1  [P26263, P06169]           [P16467]             []
  uniprot  new_upper_bound
0  P80235         0.004039
1  P32784         0.004039
2  P18238         0.004039
3  P38131         0.004039
4  P38139         0.004039
```
:::
::::

`coverage` has one row per reaction, with its measured and unmeasured enzymes. `changed` has one row per enzyme with its new upper bound.

## Set the protein pool for the condition

The upper bound of the protein pool exchange is $P_{tot} \cdot f \cdot \sigma \cdot 1000$ mg/gDCW (see [Set the protein pool](protein-pool.md)). Use the Ptot of the condition from `fluxData.tsv`. `calculateFfactor` (Python `calculate_f_factor`) divides the summed concentrations of the enzymes of the ecModel by the summed concentrations of all proteins in the data. It uses the proteins that `loadProtData` (Python `load_prot_data`) kept, so the filters change f. To calculate f over all measured proteins of one condition, load the data without filters and select the column of the condition. With several columns, each protein is averaged over the columns in which it is measured. Sigma is read from `model_adapter.toml` when it is not given, also when `sigmaFitter` (Python `fit_sigma`) selected another value before. Give a fitted sigma with the option `sigma`. The examples print the *f* of the first condition in the `full_ecModel` tutorial:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
fluxData = loadFluxData(fullfile(params.path, 'data', 'fluxData.tsv'));
protAll  = loadProtData(3, 'filterData', false);
protAll.abundances = protAll.abundances(:, 1);
f = calculateFfactor(ecModel, 'protData', protAll)
ecModel = setProtPoolSize(ecModel, 'Ptot', fluxData.Ptot(1), 'f', f);
```

```text
f =
    0.5332
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import (
    ProtData, calculate_f_factor, load_flux_data, set_prot_pool_size,
)

flux_data = load_flux_data(params.path / "data" / "fluxData.tsv")
prot_all = load_prot_data(
    params.path / "data" / "proteomics.tsv", [3], filter_data=False,
)
prot_cond = ProtData(
    uniprot_ids=prot_all.uniprot_ids, abundances=prot_all.abundances[:, [0]],
)
f = calculate_f_factor(ec_model, prot_cond)
print(f)
print(set_prot_pool_size(ec_model, p_tot=float(flux_data.p_tot[0]), f=f))
```

The second number is the upper bound of `prot_pool_exchange` (mg/gDCW) that `set_prot_pool_size` returns:

```text
0.5331538851120664
112.70873131269084
```
:::
::::

## Constrain the exchange fluxes and the growth rate

`constrainFluxData` (Python `apply_flux_data_constraints`) sets the bounds of the carbon source uptake reaction of `model_adapter.toml` (`c_source`) to 0, then sets the growth rate and the exchange fluxes of the condition. The condition is an index (from 1 in MATLAB, from 0 in Python) or a name from the first column of `fluxData.tsv`. A name that occurs in several rows selects the first of them, so use the index for the other rows. The proteomics column and the flux condition are selected separately; select the same experiment in both.

- With `'loose'`, a negative flux becomes the lower bound with an upper bound of 0, and a positive flux becomes the upper bound with a lower bound of 0. A flux of 0 blocks the reaction.
- With a percentage `p`, the bounds are the measured value × (1 ± p/200); 10 gives 95 % and 105 % of the measured value.
- A flux of -1000 allows any uptake and 1000 allows any excretion, with both options.
- An empty cell leaves the bounds of the reaction unchanged. The uptake reaction `c_source` was closed before, so it stays closed when its cell is empty.
- An exchange reaction that is not in the ecModel raises an error.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
ecModel = constrainFluxData(ecModel, 'fluxData', fluxData, 'condition', 1, ...
    'maxMinGrowth', 'max', 'looseStrictFlux', 'loose');
sol = solveLP(ecModel);
fprintf('Growth rate: %g /h, measured: %g /h\n', sol.f, fluxData.grRate(1))
```

```text
Growth rate: 0.000546413 /h, measured: 0.1 /h
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import apply_flux_data_constraints

apply_flux_data_constraints(
    ec_model, flux_data, condition=0,
    max_min_growth="max", loose_strict_flux="loose",
)
growth = ec_model.slim_optimize()
print(f"Growth rate: {growth:g} /h, measured: {flux_data.gr_rate[0]:g} /h")
```

```text
Growth rate: 0.000546413 /h, measured: 0.1 /h
```
:::
::::

In the `full_ecModel` tutorial, the enzyme concentrations limit growth far below the measured growth rate.

With `'max'`, the growth rate cannot exceed the measured one. A growth rate below it means that the enzyme concentrations, the *k*{sub}`cat` values, the protein pool or the exchange fluxes limit growth. [Relax proteomics constraints](relaxing-proteomics.md) raises the limiting enzyme bounds and shows how to find which of these limits growth. It starts with the growth rate of the conventional GEM at the same exchange fluxes, which can also be below the measured one.

## Troubleshooting

| Problem | Possible reason | Solution |
| --- | --- | --- |
| `loadProtData:replicateMismatch` (Python: `ValueError` from `load_prot_data`) | the replicate numbers do not add up to the number of replicate columns of `proteomics.tsv` | Correct `replPerCond` (Python: `repl_per_cond`) or the header of the file |
| `fillEnzConcs:negativeAbundance` (Python: `ValueError` from `fill_enz_concs`) | an enzyme of the ecModel has a negative concentration in the selected condition | Correct `proteomics.tsv` |
| Python: `IndexError` from `fill_enz_concs` | `data_col` is outside the conditions of `prot_data`; it counts from 0 | Use a column index from 0 to the number of conditions minus 1 |
| `calculateFfactor` (Python: `calculate_f_factor`) returns 0, in Python with a warning | the identifiers in `proteomics.tsv` do not match `ec.enzymes` | Use UniProt identifiers in `proteomics.tsv`, as in `ec.enzymes` |
| A protein with a replicate of 0 is missing or has a higher mean than expected | a 0 is read as not measured | Set `zerosAsMeasured` (Python: `zeros_as_measured`) to true if the 0 is a measurement |
| The ecModel is infeasible or grows much slower after `constrainEnzConcs` (Python: `constrain_enz_concs`) or `zeroUnmeasuredIsozymes` (Python: `zero_unmeasured_isozymes`) | enzymes with a bound of 0: measured zeros, or isozymes set to 0 | Load with `zerosAsMeasured` (Python: `zeros_as_measured`) false, use `'detectionLimit'` (Python: `"detection_limit"`), or relax with `relaxProteomicsGreedy` (Python: `relax_proteomics_greedy`) |
| A complex is still limited by one subunit after levelling | the subunit is in three or more complexes, in two complexes of equal weight, or catalyses a reaction alone, and keeps its measured value | Check the list `shared` of the result of `levelComplexConcs` (Python: `level_complex_concs`) |
| `applyFluxDataConstraints:missingReaction` (Python: `ValueError`) | a reaction identifier in the header of `fluxData.tsv` is not in the ecModel | Correct the header to `<metabolite> (<reaction id>)` |
| Python: `ValueError` from `constrain_enz_concs` | the ecModel is a light ecModel, or `ec.concs` has a negative value | Use a full ecModel; correct the proteomics data |
| MATLAB: `updateProtPool` raises an error | `updateProtPool` is deprecated and does not accept an ecModel in which measured enzymes draw from the protein pool | Use `setProtPoolSize` (Python `set_prot_pool_size`) with the Ptot and f of the condition |

## See also

- [Relax proteomics constraints](relaxing-proteomics.md), for an ecModel that does not reach the measured growth rate.
- [Set the protein pool](protein-pool.md), for Ptot, f and sigma.
- [Objectives, flux ranges and sampling](analysis.md), for the objectives that go with `'max'` and `'min'`.
- [Project folder and data files](data-folder-files.md).
