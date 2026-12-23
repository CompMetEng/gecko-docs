# Compare an ecModel with measured conditions

<!-- docs-site: concept-page -->

Measured growth rates and exchange fluxes of growth conditions constrain an ecModel and test it. A project keeps them in three files of the `data` folder: `fluxData.tsv` with the flux conditions, `maxGrowth.tsv` with the maximum-growth conditions and `zeroFlux.tsv` with the reactions that carry no flux. In a **flux condition** the uptake of the carbon source is limited to its measured rate, and the growth rate and the measured exchange fluxes of the model are compared with the measurements. In a **maximum-growth condition** the uptake of the carbon source is unlimited, and only the maximal growth rate of the model is compared. GECKO (MATLAB) and geckopy (Python) read the same files. The functions that read the files, set the conditions in a model and score a model against the measurements need no enzymes, so they are part of RAVEN (MATLAB, folder `src/experiments`) and raven-toolbox (Python, package `raven_toolbox.experiments`).

## Functions

| MATLAB | Python | Note |
| --- | --- | --- |
| `loadFluxData` | `load_flux_data` | read one flux file into a structure (Python: `FluxData`) |
| `loadExperimentData` | `load_experiment_data` | read the three files of a folder |
| `loadEvotuneData` | `load_experiment_data` | read the three files of the `data` folder of the model adapter; Python takes the folder, `params.path / "data"` |
| `constrainFluxData` | `apply_flux_data_constraints` | constrain the exchange reactions and the growth rate of a model with one condition |
| `simulateConditions` | `simulate_conditions` | simulate the flux conditions or the maximum-growth conditions of one file in a model |
| `computeCarbonWeights` | `compute_carbon_weights` | weight of each exchange reaction in the score |
| `datasetRmse`, `experimentDistance` | `dataset_rmse`, `experiment_distance` | distance between the simulation and the measurements, for one kind of condition and for both kinds combined |

`constrainFluxData` (Python `apply_flux_data_constraints`) takes the biomass reaction and the preferred carbon source from the model adapter. It passes them on to `applyFluxDataConstraints` of RAVEN in MATLAB and to `apply_flux_data_constraints` of raven-toolbox in Python. The tuning functions of [Tune *k*{sub}`cat` values with evotune](evotune.md) call the loaders and the scoring functions.

## Files

The files are read from `<project>/data/`. Each file is optional, and a missing file is skipped. [Project folder and data files](data-folder-files.md#columns-of-the-flux-files) describes their columns.

| File | Used by |
| --- | --- |
| `fluxData.tsv` | the constraints of [Constrain enzymes with proteomics](proteomics.md), and the *k*{sub}`cat` tuning |
| `maxGrowth.tsv`, `zeroFlux.tsv` | the *k*{sub}`cat` tuning |

## Growth at the measured uptake rate

An ecModel that reaches one measured growth rate can be wrong in other conditions. The example limits the glucose uptake to the measured rate of ten glucose-limited chemostats of yeast ([van Hoek et al. 1998](https://doi.org/10.1128/AEM.64.11.4226-4233.1998), rows of `fluxData.tsv` in the project folder of the [guide examples](index.md#executed-examples)) and maximises growth, in the conventional GEM and in the ecModel. The uptake is in mmol/gDCW/h and the growth rates are in 1/h:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
adapter  = ModelAdapterManager.setDefault('ecMyModel');
params   = adapter.getParameters();
model    = loadConventionalGEM();
ecModel  = loadEcModel();        % models/ecModel.yml
fluxData = loadFluxData(fullfile(params.path, 'data', 'fluxData.tsv'));

glucose  = strcmp(fluxData.exchRxnIDs, params.c_source);
rows     = find(endsWith(fluxData.source, 'AEM.64.11.4226-4233.1998'))';
models   = {setParam(model, 'obj', params.bioRxn, 1), setParam(ecModel, 'obj', params.bioRxn, 1)};
errors   = zeros(numel(rows), 2);
fprintf('uptake  measured  GEM    ecModel\n');
for i = 1:numel(rows)
    uptake   = fluxData.exchFluxes(rows(i), glucose);
    measured = fluxData.grRate(rows(i));
    growth   = zeros(1, 2);
    for j = 1:2
        sol       = solveLP(setParam(models{j}, 'lb', params.c_source, uptake));
        growth(j) = sol.f;
    end
    errors(i, :) = abs(growth - measured) / measured;
    fprintf('%6.1f %8.3f %7.3f %7.3f\n', -uptake, measured, growth);
end
fprintf('mean error: GEM %.1f %%, ecModel %.1f %%\n', 100 * mean(errors));
```

```text
uptake  measured  GEM    ecModel
   0.3    0.025   0.023   0.023
   0.6    0.050   0.048   0.048
   1.1    0.100   0.091   0.091
   1.7    0.150   0.143   0.109
   2.3    0.200   0.195   0.120
   2.8    0.250   0.238   0.129
   3.4    0.280   0.289   0.139
   4.5    0.300   0.384   0.158
   8.6    0.350   0.736   0.226
  11.1    0.400   0.951   0.262
mean error: GEM 31.3 %, ecModel 30.5 %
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

glucose = list(flux_data.exch_rxn_ids).index(params.c_source)
rows = [i for i, s in enumerate(flux_data.source) if s.endswith("AEM.64.11.4226-4233.1998")]
errors = []
print("uptake  measured  GEM    ecModel")
for i in rows:
    uptake = flux_data.exch_fluxes[i, glucose]
    growth = []
    for m in (model, ec_model):
        m.objective = params.bio_rxn
        m.reactions.get_by_id(params.c_source).lower_bound = uptake
        growth.append(m.slim_optimize())
    measured = flux_data.gr_rate[i]
    errors.append([abs(g - measured) / measured for g in growth])
    print(f"{-uptake:6.1f} {measured:8.3f} {growth[0]:7.3f} {growth[1]:7.3f}")
mean_error = [100 * sum(e) / len(e) for e in zip(*errors)]
print(f"mean error: GEM {mean_error[0]:.1f} %, ecModel {mean_error[1]:.1f} %")
```

```text
uptake  measured  GEM    ecModel
   0.3    0.025   0.023   0.023
   0.6    0.050   0.048   0.048
   1.1    0.100   0.091   0.091
   1.7    0.150   0.143   0.109
   2.3    0.200   0.195   0.120
   2.8    0.250   0.238   0.129
   3.4    0.280   0.289   0.139
   4.5    0.300   0.384   0.158
   8.6    0.350   0.736   0.226
  11.1    0.400   0.951   0.262
mean error: GEM 31.3 %, ecModel 30.5 %
```
:::
::::

The conventional GEM has no limit on its enzymes, so its growth rate rises with the uptake to more than twice the measured value. This ecModel was tuned with `sensitivityTuning` (Python `sensitivity_tuning`) to one maximum growth rate, 0.41 1/h with unlimited glucose. It follows the measurements up to an uptake of 1.1. From 1.7 on, its protein pool limits growth and it grows more slowly than measured; the GEM is closer up to an uptake of 4.5 and the ecModel above it.

The same comparison with two ecModels of yeast shows what tuning on more conditions changes. [ecYeastGEM](https://github.com/CompMetEng/ecModels/tree/main/ecYeastGEM) was tuned with evotune on flux conditions that include these chemostats and on eight maximum growth rates, so its values show the quality of a fit and are no independent test:

| | Conventional GEM | Example ecModel | ecYeastGEM |
| --- | --- | --- | --- |
| Mean error of the growth rate in the ten chemostats | 31.3 % | 30.5 % | 6.4 % |
| Lowest growth rate with ethanol excretion, at the lowest glucose uptake (measured: 0.28 1/h) | none up to 0.40 1/h | 0.14 1/h | 0.32 1/h |
| Maximum growth rate with fructose, galactose, mannose or maltose | not simulated | 39 to 59 % too low | within 1 % |
| Maximum growth rate with sucrose | not simulated | 5 % too high | 5 % too high |
| Maximum growth rate with ethanol | not simulated | 54 % too low | 30 % too high |
| Maximum growth rate with acetate | not simulated | 93 % too low | 70 % too low |

The growth rates were simulated in steps of 0.01 1/h. The two ecModels also differ in the version of yeast-GEM and in the sources of their *k*{sub}`cat` values. The table is from one run with Gurobi, with the same values in MATLAB and Python, and is [not checked automatically](index.md#executed-examples).

Conditions that were not used for the tuning give a test of an ecModel. When such conditions fail and the maximum growth rate is right, measured growth rates and exchange fluxes of several conditions can be used in the tuning ([Tune *k*{sub}`cat` values with evotune](evotune.md)).

## Constraining a model with one condition

`constrainFluxData` (Python `apply_flux_data_constraints`) sets the growth rate and the exchange fluxes of one condition, chosen by its index or its name, as bounds. The loose setting keeps one bound at zero, and a percentage sets both bounds around the measured value. [Constrain enzymes with proteomics](proteomics.md#constrain-the-exchange-fluxes-and-the-growth-rate) shows the call and the choice of settings. The preferred carbon source of the model adapter is blocked before the data are applied, so that the data alone determine the carbon source.

## Scoring a model against all conditions

The *k*{sub}`cat` tuning simulates every row of `fluxData.tsv` and `maxGrowth.tsv` whose `weight` is not `0`.

1. For a flux condition (a row of `fluxData.tsv`), the uptake of the carbon source is limited to the measured value. The uptake of the carbon sources of the other rows is blocked, and their excretion remains possible. The growth rate and the measured exchange fluxes are compared with the simulation, and so is the flux of each reaction of `zeroFlux.tsv`, which adds a term only when its simulated flux is not zero.
2. For a maximum-growth condition (a row of `maxGrowth.tsv`), the uptake of the carbon source is opened to `-1000`, and only the growth rate is compared.
3. Each difference is multiplied by the carbon weight of its reaction: the carbon number of the exchanged metabolite, with `1` for a metabolite without carbon, without a formula or with a formula that cannot be read, and `41` for the growth rate. A formula is read as element symbols with an optional integer or decimal count (`C6H12O6`, `C2.5H5`); a charge sign and a `*` between parts of the formula are ignored, and a formula with parentheses (`C6H12O6(H2O)2`) or an unknown element symbol cannot be read. The error of a condition is the root mean square of its weighted differences, and it is `99` when the model is infeasible in that condition.
4. The error of a dataset is the mean, over its conditions with a `weight` other than `0`, of the error of each condition multiplied by its `weight`. A condition with the weight `0` is not simulated, has no error (`NaN` in the per-condition errors) and does not count in the mean. A dataset in which every condition has the weight `0` is left out of the score. The score is `(rmse_flux + w * rmse_max_growth) / (w + 1)`, where `w` is `max_growth_weight` of the `[evotune]` table.

Two steps depend on the organism and are passed as functions: an anaerobic switch, which runs for a row whose `oxygen` column is exactly `0`, and a change of the protein content, which runs for a row with a `Ptot` value. Without the function, the row is simulated without that step.

Each condition is solved by maximising the growth. The scoring of the tuning sets the biomass reaction `bioRxn` (Python `bio_rxn`) of the model adapter as the objective for the simulations, whatever objective the model has, and leaves the objective of the model as it was. The growth rate is the flux of `bioRxn` (Python `bio_rxn`) in that solution. When the experiment functions of RAVEN or raven-toolbox are called directly, the objective of the model is used as it is: a warning (`simulateConditions:objectiveNotGrowth` in MATLAB, a `UserWarning` in Python) is issued once per call when it is not the maximisation of the biomass reaction alone, and a maximum-growth condition then compares a flux that is not the maximal growth rate with the measurement.

## Load the three files

The tutorial `full_ecModel` has the three files in its `data` folder. The examples load them and print the number of conditions and reactions in each file. The output is from one run and is [not checked automatically](index.md#executed-examples).

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

<!-- run-examples: skip -->

```matlab
experimentData = loadExperimentData(fullfile('tutorials', 'full_ecModel', 'data'));
fprintf('%d flux conditions, %d max-growth conditions, %d zero-flux reactions\n', ...
    numel(experimentData.fluxData.conds), numel(experimentData.maxGrowth.conds), ...
    numel(experimentData.zeroFlux))
```

```
34 flux conditions, 8 max-growth conditions, 219 zero-flux reactions
```

`experimentData` is a structure with the fields `fluxData`, `maxGrowth` and `zeroFlux`. The two flux structures have the fields `conds`, `Ptot`, `grRate`, `exchFluxes`, `exchMets`, `exchRxnIDs` and, when the file has the columns, `weight` and `source`.
:::
:::{tab-item} 🐍 Python
:sync: python

<!-- run-examples: skip -->

```python
from raven_toolbox.experiments import load_experiment_data

experiment_data = load_experiment_data("tutorials/full_ecModel/data")
print(
    len(experiment_data.flux_data.conds), "flux conditions,",
    len(experiment_data.max_growth.conds), "max-growth conditions,",
    len(experiment_data.zero_flux), "zero-flux reactions",
)
```

```
34 flux conditions, 8 max-growth conditions, 219 zero-flux reactions
```

`experiment_data` is an `ExperimentData` with the attributes `flux_data`, `max_growth` and `zero_flux`. `flux_data` and `max_growth` are `FluxData` objects with the attributes `conds`, `p_tot`, `gr_rate`, `exch_fluxes`, `exch_mets`, `exch_rxn_ids`, `weight` and `source`.
:::
::::

## Troubleshooting

| Problem | Possible reason | Solution |
| --- | --- | --- |
| Error that a carbon source in the provided flux data or max-growth data cannot be matched by name with an exchange reaction | The `Condition` of a row with a `weight` other than `0` is not the metabolite name of an exchange column | Rename the condition to the metabolite name of the column of its carbon source, or set its `weight` to `0` if the row is not for the tuning |
| Error that the header has fewer than three columns, or that a row has a different number of cells than the header | The file is not tab-separated, or a line is incomplete | Correct the line that the message names |
| Error `loadEvotuneData:legacyWeightColumn` (Python: `ValueError`) from the tuning functions (in MATLAB also from `loadEvotuneData`), which names the column `weight` | `fluxData.tsv` or `maxGrowth.tsv` has the column `evotuneRMSEweight` | Rename the column to `weight` |
| Error that there are no exchange-flux columns | No column other than `weight` and `source` follows `grRate` | Add a column for each measured exchange flux |
| Warning that a header lacks the form `<met> (<rxn>)` (`loadFluxData:headerForm` in MATLAB) | A column is not headed `<metabolite> (<reaction ID>)`, so its whole header is used as metabolite name and reaction ID | Head the column in that form |
| Error `evotune:noData` (Python: `ValueError`) that the experimental data have neither flux data nor max-growth data | `fluxData.tsv` and `maxGrowth.tsv` are missing from `<project>/data/` | Add one of the files, or pass the loaded data |
| A condition scores `99` | The model is infeasible in that condition | Check the carbon source, the oxygen flux and the bounds of the measured fluxes |

## See also

- [Tune *k*{sub}`cat` values with evotune](evotune.md), the *k*{sub}`cat` tuning that scores a model against these files.
- [Constrain enzymes with proteomics](proteomics.md), where `fluxData.tsv` constrains the ecModel.
- [Project folder and data files](data-folder-files.md), every file of a project.
- [API reference](../api/index.md), every function in both toolboxes.
