# GECKO 3 to GECKO 4

GECKO 4 keeps the ecModel structure of GECKO 3 (`ecModel.ec`, the `MW/kcat` coefficient) and changes the direction of the protein reactions, how a project is configured, and how *k*{sub}`cat` values are gathered and assigned. GECKO 3.0 is the version described in the published Nature Protocols pipeline (see [Citations](references.md)). The sections below follow the risk of a wrong result for a GECKO 3 script or project. geckopy implements the GECKO 4 behaviour described here.

:::{admonition} Changes that pass without an error
:class: important

A GECKO 3 script keeps running after each change in this box and returns a different result. The first table lists these and further changes.

- The protein pool exchange and the enzyme usage reactions run forward, so bounds, fluxes and objective coefficients of `prot_pool_exchange` and `usage_prot_*` have the opposite sign ([PR #419](https://github.com/SysBioChalmers/GECKO/pull/419)).
- `fuzzyKcatMatching` divides a BRENDA *k*{sub}`cat` by the coefficient of the substrate the *k*{sub}`cat` was measured on. GECKO 3 divided by the smallest coefficient in the reaction.
- `fuzzyKcatMatching` and `loadBRENDAdata` read the BRENDA median *k*{sub}`cat` by default, as `kcatsFromBrenda` does. GECKO 3 read the maximum.
- `calculateFfactor` averages each protein over the samples in which it is measured.
- `sigmaFitter` returns the smallest sigma within a tolerance of the smallest error, and the returned ecModel has the protein pool of that sigma (see below the first table).
- `flexibilizeEnzConcs` does not lower an upper bound while it raises the bounds, and stops after a total number of iterations.

:::

## Changes by consequence

### Results that change without an error

| Change | GECKO 3 | GECKO 4 | Action |
| --- | --- | --- | --- |
| Direction of protein reactions | `usage_prot_<id>` and `prot_pool_exchange` run in reverse and carry negative flux | both run forward, and the usage of an enzyme is the positive flux of its usage reaction | Reverse the sign of the bounds, fluxes and objective coefficients of these reactions (see below the table). `upgradeEcModel` turns a GECKO 3 ecModel (see [Upgrade a GECKO 3 project](gecko3-upgrade-project.md)) |
| Substrate of a BRENDA *k*{sub}`cat` | the *k*{sub}`cat` is divided by the smallest coefficient in the reaction | the *k*{sub}`cat` is divided by the coefficient of the substrate that matched | Rebuild the *k*{sub}`cat` list. Reactions that are not written per the measured substrate get a lower *k*{sub}`cat` |
| BRENDA data | the files `max_KCAT.txt`, `max_SA.txt` and `max_MW.txt` in `databases/` | BRENDA 2026.1. `loadBRENDAdata` leaves out a *k*{sub}`cat` that is more than four orders of magnitude below the median for its EC number (`'filterOutlierKcats', true`) | Rebuild the *k*{sub}`cat` list. Values can differ where the match is the same |
| Wildcard EC numbers | a wildcard EC number of `fuzzyKcatMatching` also matches EC numbers that contain its levels at another position, for example `4.2.1.1` for `1.-.-.-` | it matches EC numbers that start with its levels | Rebuild the *k*{sub}`cat` list |
| BRENDA value of direct calls | `fuzzyKcatMatching` and `loadBRENDAdata` read the maximum per EC number, substrate and organism | `fuzzyKcatMatching`, `kcatsFromBrenda` and `loadBRENDAdata` called without an aggregation read `[kcat_sources.brenda] aggregation` as the *k*{sub}`cat` assignment resolves it: the median for the default preset `brenda_ec_tree`, the maximum for `gecko_classic` (see [BRENDA aggregation](guide/model-adapter-parameters.md#brenda-aggregation)) | Set `aggregation = "max"` in `[kcat_sources.brenda]`, or give `'kcatAggregation', 'max'` in the call |
| BRENDA values from specific activities | `mergeDLKcatAndFuzzyKcats` ranks them before the DLKcat values (`topOriginLimit` 6) | it ranks them after the DLKcat values (`topOriginLimit` 4) | Give `'topOriginLimit', 6` |
| Standard *k*{sub}`cat` | in a model with several subsystems, `getStandardKcat` gives each reaction without an enzyme the median *k*{sub}`cat` of the model | it gives the median of the subsystem of the reaction when at least 10 reactions of the subsystem have a *k*{sub}`cat`, and otherwise the median of the model | Compare the *k*{sub}`cat` values with the source `standard` |
| Enzymes of a full ecModel | `makeEcModel` gives a reaction no enzyme when one gene of its rule has no UniProt entry | it looks up such a gene in the KEGG data, and keeps the other subunits when the gene is not found there either | Compare `ec.rxnEnzMat` of the rebuilt ecModel |
| Isozymes of a light ecModel | `makeEcModel` removes the brackets of a gene rule and splits it at `or`: `G1 and (G2 or G3)` gives `G1 and G2`, and `G3` | the same rule gives `G1 and G2`, and `G1 and G3` | Rebuild a light ecModel that has nested gene rules |
| Subunit counts | `applyComplexData` assigns the counts of a complex in the order of its Complex Portal entry, which can differ from the order of the enzymes in the ecModel | each count is assigned to its own enzyme | Rebuild the ecModel |
| Abundance of 0 | `loadProtData` includes a 0 in the mean of the replicates | a 0 counts as not measured and is left out of the mean | Give `'zerosAsMeasured', true` when a 0 in the file is a measurement |
| Filter `maxRSD` of `loadProtData` | for a protein above the limit, the value of the first replicate is removed and the mean of the others is kept | the protein is removed in that condition | Compare the proteins that have a concentration |
| Protein fraction `f` | `calculateFfactor` averages over all samples, so a protein missing in one sample is left out of both totals | the average is over the samples in which the protein is measured | Recalculate `f` when the proteomics file has missing values |
| Enzyme bounds of `flexibilizeEnzConcs` | the new upper bound of an enzyme replaces the old bound, also when the old bound is higher; the iterations have no total limit | a higher old bound is kept while the bounds are raised, and the iterations have a total limit (see below the table) | Check the warnings and `flexEnz` |
| File name of `loadConventionalGEM` | `.xml` is appended to every name | a name ending in `.yml` is loaded as YAML; `.xml` is appended to a name without `.xml` or `.yml` | none |
| Sigma fit | `sigmaFitter` returns the sigma with the smallest error, and an ecModel whose protein pool is set for sigma 1 | it returns the smallest sigma within a tolerance of the smallest error (see below the table), and an ecModel whose protein pool is set for that sigma | Refit when the growth rate is flat over a range of sigma; a script that called `setProtPoolSize` after `sigmaFitter` gets the same pool |
| Flux ranges of `ecFVA` | the range of a reaction combines the extremes of its ecModel reactions over all solutions, which can come from different solutions | the minimum and the maximum of the net flux of a reaction each come from one solution | Run `ecFVA` again before a comparison |
| Targets of `ecFSEOF` | reactions whose flux rises or falls at every step, with a slope in the top quartile | reactions whose flux has an absolute correlation of at least 0.9 (`corrThreshold`) with the production flux | Run `ecFSEOF` again |

To minimise the protein use, give `prot_pool_exchange` the objective coefficient -1, where GECKO 3 used 1. With the coefficient 1, the same line of a GECKO 3 script maximises the protein use in GECKO 4.

`flexibilizeEnzConcs` stops and prints a message after a total of (`iterPerEnzyme` + 1) × (number of measured enzymes) iterations, with 1000 for `iterPerEnzyme` when it is 0. When the growth rate is reached, the bound of each raised enzyme is set to the higher of its measured concentration and its usage at the lowest protein use. This bound can be lower than the bound before the call. On an infeasible input model, `flexibilizeEnzConcs` warns with the identifier `flexibilizeEnzConcs:infeasible` and returns `flexEnz` with empty fields. `sigmaFitter` returns the smallest sigma whose growth rate differs from the target by at most the smallest difference plus 1e-9 times the growth rate at the smallest difference; geckopy `fit_sigma` has no tolerance in its default grid.

### Changes that raise an error

The changes in this table, and calls of removed functions (see [Removed](#removed)), stop a GECKO 3 script.

| Change | Condition | Action |
| --- | --- | --- |
| `loadProtData` checks the replicate count | the sum of `replPerCond` differs from the number of replicate columns of the file | Correct `replPerCond` |
| `getEnzymeUsage` returns the field `UB` | the script reads the field `LB` of the output of `enzymeUsage` | Read `UB`, which is positive |
| `getECfromDatabase` raises `getECfromDatabase:unsupportedAction` | the call has the action `add` | Use `ignore`, which gives the EC numbers that `add` gave in GECKO 3 |
| `fillEnzConcs` raises `fillEnzConcs:negativeAbundance`, and `constrainEnzConcs` raises `constrainEnzConcs:negativeConcentration` | a protein has a negative abundance or concentration | Correct the proteomics data |
| `loadFluxData` takes a file path | the call has no file path (`loadFluxData()` read `data/fluxData.tsv` of the model adapter) or has a `modelAdapter` argument | Pass the path: `loadFluxData(fullfile(params.path, 'data', 'fluxData.tsv'))`, or read the whole folder with `loadEvotuneData` |
| `runDLKcat`, `writeDLKcatInput` | every call in MATLAB: the functions are deprecated and raise an error | Use `kcatsFromDLKcat(ecModel, 'via', 'docker')` |
| `sigmaFitter` raises `sigmaFitter:growthRate` | the target growth rate is not above 0 | Give a growth rate above 0 |
| `setProtPoolSize` raises `setProtPoolSize:noPoolExchange` | the model has no `prot_pool_exchange` (GECKO 3 left the model unchanged) | Give an ecModel made by `makeEcModel` |
| `getConcControlCoeffs` raises `getConcControlCoeffs:infeasible` | the model has no optimal solution | Make the model feasible first |

### Changes of the project

A GECKO 3 project is configured by an adapter class and keeps its *k*{sub}`cat` values in `data/DLKcat.tsv`, `data/customKcats.tsv` and in the variables of the script. A GECKO 4 project is configured by `model_adapter.toml`, keeps each *k*{sub}`cat` source in its own file in `data/kcats`, and records the ecModel format in the saved model. `assignKcats` writes its decisions to `output/<model id>_kcatDecisions.tsv`, with column names in `snake_case` (`ec_rxn`, `spread_log10`, `sd_log10`); the table that `collectKcats` returns keeps `camelCase` names. [Project folder and data files](guide/data-folder-files.md) describes the files, and [Upgrade a GECKO 3 project](gecko3-upgrade-project.md) the steps that convert a project.

In a GECKO 4 project, `updateKcatSources` gathers the *k*{sub}`cat` source files, and `assignKcats` determines the *k*{sub}`cat` values from them with the preset `brenda_ec_tree`, unless `[kcat_assignment]` sets another. With `preset = "gecko_classic"`, it keeps the order of GECKO 3, in which `selectKcatValue` (`assignKcatValues` in GECKO 4) takes a merged list of BRENDA and DLKcat values (see [*K*{sub}`cat` stages and ec.source](gecko4-kcat-assignment.md)).

Functions with name-value arguments also take them positionally, in the GECKO 3 order: `loadEcModel(filename, modelAdapter)` and `loadEcModel('filename', filename)` are equivalent. A call uses one of the two forms for all its optional arguments.

### Adapter classes

A GECKO 3 adapter class keeps working. It sets `obj.params` with the MATLAB names of [Parameters of model_adapter.toml](guide/model-adapter-parameters.md), and `ModelAdapterManager.setDefault` takes the path of its `.m` file. `convertAdapterToToml` writes the parameters of a class as `model_adapter.toml` and lists the methods that the class overrides and the file cannot express. The option `'adapterFormat','class'` of `createGECKOproject` creates a project with a class; both the option and adapter classes as project format are deprecated (see [Deprecated](#deprecated)).

GECKO 4 does not read the fields `kcatAggregation`, `evotune.kcatSources` and `evotune.sigma0logSource`, which an adapter class of an earlier GECKO 4 release can have, and `convertAdapterToToml` does not convert them: it prints them as not carried over and returns them in `notCarried` of its report. An adapter class gets the same BRENDA default as `model_adapter.toml`, the median for the default preset. For the maximum, a class sets `obj.params.kcat_sources.brenda.aggregation = 'max'`, and `model_adapter.toml` sets:

```toml
[kcat_sources.brenda]
aggregation = "max"
```

The evotune source groups are tables of `[evotune.source_groups]` (see [Source groups](guide/model-adapter-parameters.md#source-groups)). A class that sets its parameters in code has no source groups, and the evotune functions raise `No evotune source groups: set [evotune.source_groups] in model_adapter.toml`.

A class that needs code beyond the file can read its parameters from the file in the constructor:

```matlab
obj.params = loadAdapterParams(fullfile(projectPath, 'model_adapter.toml'));
```

In geckopy, a subclass of `ModelAdapter` overrides `get_spontaneous_reactions`, `get_uniprot_compatible_genes`, `get_uniprot_ids_from_table`, `get_kegg_compatible_genes`, `get_brenda_db_folder` or `get_phyl_dist_path`. It is instantiated explicitly; `from_folder` does not discover it.

## New functions

The table lists a selection.

| Group | Functions |
| --- | --- |
| *K*{sub}`cat` sources | `kcatsFromBrenda`, `kcatsFromECTree`, `kcatsFromHomologs`, `kcatsFromDLKcat`, `kcatsFromOKP`, `saveKcatSource`, `loadKcatSource`, `getEcRxnKeys` |
| *K*{sub}`cat` assignment | `collectKcats`, `assignKcats`, `updateKcatSources`, `kcatAssignmentConfig`, `convertCustomKcats` |
| Databases | `fetchBrendaAsset`, `loadBrendaMeasurements`, `resolveKcatAggregation` |
| Project and model upgrade | `upgradeGECKOproject`, `upgradeEcModel`, `convertAdapterToToml` |
| Adapter | `TomlAdapter`, `readAdapterToml`, `writeAdapterToml`, `loadAdapterParams` |
| *K*{sub}`cat` tuning | `cmaesKcatTuning`, `screenKcatLeverage`, `selectTunableMask`, `reviewKcatAssignment`, `tunePriorPenaltyWeight`, `loadEvotuneData` |
| Proteomics | `levelComplexConcs`, `getComplexFamilies`, and the option `perComplex` of `flexibilizeEnzConcs` |
| Analysis | `getEnzymeBottlenecks`, `relaxProteomicsGreedy`, `relaxEnzConcs`, and the option `method` of `getConcControlCoeffs` |

`getEnzymeBottlenecks` solves the model again after raising the usage bound of each enzyme that runs at its bound, and ranks the enzymes by the rise of the objective. The shadow price is reported and does not enter the order.

`relaxProteomicsGreedy` returns `[result, model]`, with the relaxed model as second output. `relaxEnzConcs` raises the enzyme bounds with the least total fold increase in one linear program.

`levelComplexConcs` gives the subunits of a multi-subunit complex one abundance. The complex is then not capped by its least abundant subunit. It runs after `fillEnzConcs` and before `constrainEnzConcs`.

*k*{sub}`cat` prediction goes through the hosted OpenKineticsPredictor (OKP) service, through `kcatsFromOKP`. `[kcat_sources.okp] method` names the OKP method, by default KinForm-H: the `okp` stage of the presets reads the file of this method, and `kcatsFromOKP` without a method uses it. `kcatsFromDLKcat` uses its DLKcat method unless `data/DLKcat.tsv` exists, or the option `'via', 'docker'` selects a local run in the Docker image. The DLKcat Docker context is not part of the GECKO repository (`src/dlkcat-gecko` is removed).

## Removed

| Removed | Replacement |
| --- | --- |
| BRENDA files in `databases/` | `fetchBrendaAsset` downloads the files of the toolbox-assets release `brenda-2026.1-1` into `databases/brenda-2026.1-1` on first use, or into another folder when that one is not writable (see [BRENDA data](guide/data-folder-files.md#brenda-data)). A project keeps its own files in `data/brenda` |
| `truncateValues` | `round(x, 6, 'significant')` |
| `findMaxValue` | `kcatsFromBrenda` or `kcatsFromECTree` |
| `bayesianSensitivityTuning` and its helpers `abc_max`, `getrSample`, `updateprior` (Bayesian ABC-SMC tuning of light ecModels) | `cmaesKcatTuning`, the evotune *k*{sub}`cat` tuning, with the data files `data/fluxData.tsv`, `data/maxGrowth.tsv` and `data/zeroFlux.tsv` (see [Compare an ecModel with measured conditions](guide/experimental-data.md) and [Tune *k*{sub}`cat` values with evotune](guide/evotune.md)) |
| `addCarbonNum`, `getcarbonnum` | both raise `GECKO:removedFunction`. RAVEN's `computeCarbonWeights` returns the carbon weight of each exchange reaction, as a map keyed by reaction ID, without a field in the model |
| `anaerobicModel_GECKO`, `changeMedia` | copies in `tutorials/full_ecModel/code`, for *Saccharomyces cerevisiae* |

The removed functions in the table, except `truncateValues`, `anaerobicModel_GECKO` and `changeMedia`, have a stub in `src/deprecated` that raises an error naming the replacement. `upgradeGECKOproject` lists the lines of a project's scripts that call them.

## Deprecated

`updateProtPool`, `applyCustomKcats`, `runDLKcat`, `writeDLKcatInput`, `readDLKcatOutput` and the option `'adapterFormat', 'class'` of `createGECKOproject` print a deprecation warning, and so does the first adapter class loaded in a MATLAB session, unless it subclasses `TomlAdapter`. Everything in the table is removed in a future release.

| Deprecated | Replacement |
| --- | --- |
| `updateProtPool` | `setProtPoolSize` with the protein content of the condition. From GECKO 3.2.0 measured enzymes draw from the protein pool, and `updateProtPool` raises an error on such an ecModel |
| `applyCustomKcats` | `convertCustomKcats` writes `data/customKcats.tsv` as `data/kcats/custom.tsv`, which `collectKcats` and `assignKcats` read |
| `runDLKcat`, `writeDLKcatInput` (raise an error), `readDLKcatOutput` (still reads the file) | `kcatsFromDLKcat` with `'via', 'docker'` or `'via', 'file'` |
| Adapter classes as project format: `createGECKOproject(..., 'adapterFormat', 'class')` and `adapterTemplate.m` | `model_adapter.toml`. Existing adapter classes still load with a deprecation warning, and `convertAdapterToToml` converts them |

## Renamed functions

The old name of each function in the table calls the new function and prints a deprecation warning. The old names are in `src/deprecated` and are removed in a future release.

| GECKO 3 name | GECKO 4 name | Reason |
| --- | --- | --- |
| `startGECKOproject` | `createGECKOproject` | |
| `copyECtoGEM` | `applyECcodes` | |
| `enzymeUsage` | `getEnzymeUsage` | |
| `updateGECKOdoc` | `buildGECKOdoc` | |
| `getKcatAcrossIsozymes` | `fillKcatsFromIsozymes` | |
| `selectKcatValue` | `assignKcatValues` | the function writes `ecModel.ec.kcat` |
| `pfbaEnzymes` | `getPfbaEnzymes` | |
| `mergeDLKcatAndFuzzyKcats` | `mergeKcats` | merges *k*{sub}`cat` lists of any number of sources |

geckopy names a counterpart in `snake_case`; the prefix `get` is dropped for some (`enzyme_usage` for `getEnzymeUsage`, `pfba_enzymes` for `getPfbaEnzymes`) and kept by others (`merge_kcats` for `mergeKcats`). The counterpart of `createGECKOproject` is the command `geckopy init`, and the counterpart of `upgradeGECKOproject` is `geckopy upgrade`. [Find a function](find-a-function.md) lists the full mapping, and every name of GECKO 3 that changed.

## Staying on GECKO 3

The last GECKO 3 release is v3.2.5.

::::{tab-set}
:::{tab-item} MATLAB (git)

```bash
git clone https://github.com/SysBioChalmers/GECKO
cd GECKO
git checkout v3.2.5
```

Run `GECKOInstaller.install` in MATLAB.
:::
:::{tab-item} MATLAB (ZIP)

Download the v3.2.5 archive from the [GitHub releases page](https://github.com/SysBioChalmers/GECKO/releases/tag/v3.2.5), extract it and run `GECKOInstaller.install`.
:::
:::{tab-item} MATLAB (Add-On)

The [Add-On of GECKO 3](https://www.mathworks.com/matlabcentral/fileexchange/125960) installs v3.2.5. The Add-On of [GECKO 4](https://www.mathworks.com/matlabcentral/fileexchange/185629) is another entry with the same name.
:::
::::

[Install and upgrade](installation/index.md) describes the installation methods.

## Earlier versions

GECKO 1 ([Sánchez et al., 2017](references.md#gecko-1)) and GECKO 2 ([Domenzain et al., 2022](references.md#gecko-2)) share one ecModel structure, which differs from GECKO 3 and GECKO 4:

- Enzyme and *k*{sub}`cat` information is spread over several model fields. From GECKO 3, `ecModel.ec` (Python: `ec_model.ec`) collects it.
- Enzymes enter the S-matrix as `1/kcat`, with the molecular weight in the protein exchange reactions. From GECKO 3 the coefficient is `MW/kcat` (see [Choose the ecModel structure](guide/ecmodel-structure.md)).
- The YAML format of GECKO 3 and GECKO 4 retains the full model content. GECKO 1 and GECKO 2 have no such format.

Functions of GECKO 3 and GECKO 4 do not work on a GECKO 1 or GECKO 2 ecModel, and the reverse. geckopy supports GECKO 4 ecModels.

The last GECKO 2 release is [2.0.3](https://github.com/SysBioChalmers/GECKO/releases/tag/v2.0.3), and the [`gecko2` branch](https://github.com/SysBioChalmers/GECKO/tree/gecko2) takes fixes for it. The GECKO 1 release is cited in [Citations](references.md#gecko-1).

## Troubleshooting

| Problem | Possible reason | Solution |
| --- | --- | --- |
| Deprecation warning | the script calls a GECKO 3 name | Use the GECKO 4 name from Renamed functions |
| Error `GECKO:removedFunction`, or `GECKO:deprecatedFunction` from `runDLKcat` and `writeDLKcatInput` | the script calls a function that GECKO 4 removed or replaced | Use the function that the message names |
| Warning when `loadEcModel` loads a model | the ecModel was saved by GECKO 3 and its protein reactions run in reverse | `loadEcModel` upgrades the loaded model. Run `saveEcModel` to store the upgraded model |
| An enzyme usage flux is negative | the model was not upgraded | Run `upgradeEcModel` |
| Error `GECKO:loadAdapterParams` that names a key of `model_adapter.toml` | the key is not in `adapterParameters.tsv` | Place a key that GECKO uses and geckopy does not use under `[matlab.params]` |
| A rebuilt ecModel has other *k*{sub}`cat` values than the GECKO 3 model | the default preset and the substrate of BRENDA *k*{sub}`cat` values changed | Use `preset = "gecko_classic"` and compare the output of `collectKcats` |

## See also

- [Project folder and data files](guide/data-folder-files.md)
- [Upgrade a GECKO 3 project](gecko3-upgrade-project.md)
- [*K*{sub}`cat` stages and ec.source](gecko4-kcat-assignment.md)
- [GECKO and geckopy](gecko-to-geckopy.md)
