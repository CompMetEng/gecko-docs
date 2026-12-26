# Upgrade a GECKO 3 project

An existing GECKO 3 project is converted to [project format 4](guide/data-folder-files.md) in one call that first lists its steps and then performs them. The function is `upgradeGECKOproject` in MATLAB and `geckopy upgrade` (`upgrade_project`) in Python.

## Functions

| MATLAB | Python | Note |
| --- | --- | --- |
| `upgradeGECKOproject` | `geckopy upgrade`, `upgrade_project` | converts a project folder |
| `upgradeEcModel` | `upgrade_ec_model` | turns the protein reactions of one ecModel forward |
| `convertAdapterToToml` | | writes an adapter class as `model_adapter.toml`. `geckopy upgrade` lists the adapter class for conversion by hand |
| `convertCustomKcats` | `convert_custom_kcats` | writes `data/customKcats.tsv` as `data/kcats/custom.tsv` |

## Steps of the upgrade

`upgradeGECKOproject` (Python `upgrade_project`) performs these steps for a project made with GECKO 3 or with an earlier GECKO 4:

1. Adapter: in MATLAB, an adapter class without `model_adapter.toml` gets one (`convertAdapterToToml`), and the methods that the class overrides are listed, because they need to be converted by hand. The fields `kcatAggregation`, `evotune.kcatSources` and `evotune.sigma0logSource` are listed as not carried over; their settings are `[kcat_sources.brenda] aggregation` and `[evotune.source_groups]` (see [Adapter classes](gecko3-to-gecko4.md#adapter-classes)). The class stays. `geckopy upgrade` lists the adapter as a step to do by hand and skips steps 2 and 3 for such a project.
2. Custom *k*{sub}`cat` values: `data/customKcats.tsv` becomes `data/kcats/custom.tsv` (`convertCustomKcats` (Python `convert_custom_kcats`)). The *k*{sub}`cat` values are those that `applyCustomKcats` gives the ecModel, including which of two entries for the same reaction applies. The column `stoicho` is not copied, because the complex stoichiometry comes from `applyComplexData` (Python `apply_complex_data`).
3. Stored predictions: `data/DLKcat.tsv` and stored OpenKineticsPredictor results become *k*{sub}`cat` source files (`kcatsFromDLKcat`, and `kcatsFromOKP` (Python `kcats_from_dlkcat`, and `kcats_from_okp`) with the option for stored results). The job, input and result files of an OpenKineticsPredictor job (`data/OKP*`) are moved to `legacy/<yyyy-mm-dd>/` once the source file exists. No prediction is run.
4. Saved ecModels: The ecModels in `models/*.yml` made with GECKO 3 get their protein usage and pool reactions turned forward, and the entries of an enzyme that is listed once for each of its genes are merged (`upgradeEcModel` (Python `upgrade_ec_model`)).
5. Project format: `project_format = 4` is written to `model_adapter.toml`.
6. Scripts: the lines of the `.m` files of the project (in Python, the `.py` files) that call renamed or replaced functions are listed and not changed.

Steps 2 and 3 need the full ecModel that the custom *k*{sub}`cat` values and the predictions are for. Without it they are listed and skipped.

The originals of `data/customKcats.tsv`, of the ecModel files that are turned forward and of the converted OpenKineticsPredictor files are moved to `legacy/<yyyy-mm-dd>/`, at their place in the folder tree. `model_adapter.toml` is changed in place, and `data/DLKcat.tsv` stays where it is. A step that is done is left out, so the function can run again.

## Run the upgrade

The default of `upgradeGECKOproject` (Python `upgrade_project`) is a dry run. The report has one row per step, with the status `to do`, `done`, `skipped`, `failed` or `by hand`, and one row per script line.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
upgradeGECKOproject(projectPath)                % list the steps
ModelAdapterManager.setDefault(adapterClass);   % path of the .m file of the GECKO 3 adapter
ecModel = loadEcModel('ecModel.yml');           % the full ecModel in models/
upgradeGECKOproject(projectPath, 'dryRun', false, 'ecModel', ecModel)
```
:::
:::{tab-item} 🐍 Python
:sync: python

```bash
geckopy upgrade myproject                                    # list the steps
geckopy upgrade myproject --apply --ec-model models/ecModel.yml
```
:::
::::

`ecModel` (Python `--ec-model`) is the full ecModel for steps 2 and 3. In MATLAB, `ModelAdapterManager.setDefault` takes the path of the adapter class, or the project folder when it has a `model_adapter.toml`. `loadEcModel` turns the protein reactions of a GECKO 3 ecModel forward in the loaded model and gives a warning. In MATLAB, only the call with `dryRun` false lists the methods that the adapter class overrides.

## Upgrade one ecModel

`upgradeEcModel` (Python `upgrade_ec_model`) turns each protein usage reaction (`usage_prot_<id>`) and the pool exchange (`prot_pool_exchange`) that still runs in the GECKO 3 direction. The column of the S-matrix, the bounds and the objective coefficient of the reaction change sign. A reaction that is forward is left as it is, so a second call changes nothing. The ecModel format becomes 4. Flux values of the usage reactions and the pool exchange of an earlier solution have the opposite sign in the upgraded model.

`loadEcModel` (Python `load_ec_model`) calls `upgradeEcModel` (Python `upgrade_ec_model`) on a GECKO 3 ecModel in the loaded model and prints a warning. `saveEcModel` (Python `save_ec_model`) stores the upgraded model.

## Troubleshooting

| Problem | Possible reason | Solution |
| --- | --- | --- |
| Steps 2 and 3 are `skipped` | no ecModel was given, or in Python the project has an adapter class and no `model_adapter.toml` | Give the full ecModel the custom *k*{sub}`cat` values and predictions are for, and in Python convert the adapter by hand |
| Step 1 lists methods | the adapter class overrides methods that the TOML file cannot hold | Keep the adapter class, or move the code to a subclass of `TomlAdapter`. The `[matlab]` section holds only `make_model_anaerobic` and `change_protein_biomass` |
| Script lines are listed | the script calls renamed functions | Change the lines by hand, with [Renamed functions](gecko3-to-gecko4.md#renamed-functions) |
| A *k*{sub}`cat` differs from the GECKO 3 model | the default *k*{sub}`cat` preset changed | Set `preset = "gecko_classic"` (see [*K*{sub}`cat` stages and ec.source](gecko4-kcat-assignment.md)) |

## See also

- [GECKO 3 to GECKO 4](gecko3-to-gecko4.md)
- [Project folder and data files](guide/data-folder-files.md)
