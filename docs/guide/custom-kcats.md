# Set custom *k*{sub}`cat` values

<!-- run-examples: skip-file -->

`data/kcats/custom.tsv` holds the curated *k*{sub}`cat` values of a project, for example a value from the literature or a value kept after [*k*{sub}`cat` tuning](kcat-tuning.md). The result is a `custom.tsv` that `assignKcats` (Python `assign_kcats`) reads before all other sources, and an ecModel with the custom *k*{sub}`cat` values applied.

:::{div} page-place

Needs
: an ecModel without *k*{sub}`cat` values ([Choose the ecModel structure](ecmodel-structure.md)), or a tuned *k*{sub}`cat` to keep ([Choose a *k*{sub}`cat` tuning](kcat-tuning.md)).

Default
: no custom *k*{sub}`cat` values; the page is optional.

Next
: [Set the protein pool](protein-pool.md).

:::

## Functions

| MATLAB | Python | Note |
| --- | --- | --- |
| `assignKcats` | `assign_kcats` | determine the *k*{sub}`cat` values, with the custom *k*{sub}`cat` values first, and apply them; the report lists the rows that were not applied |
| `convertCustomKcats` | `convert_custom_kcats` | convert `data/customKcats.tsv` of a GECKO 3 project into `data/kcats/custom.tsv` |
| `setKcatForReactions` | `set_kcat_for_reactions` | change `ec.kcat` of named reactions in the model |
| `applyKcatConstraints` | `apply_kcat_constraints` | apply `ec.kcat` to the stoichiometry |

## Setup

The examples start from an ecModel made with `makeEcModel` (Python: `make_ec_model`), full or light. In MATLAB, the project is the default model adapter (`ModelAdapterManager.setDefault`); in Python, `ec_model.adapter` holds the project. The other source files of the preset are in `data/kcats` ([Choose the *k*{sub}`cat` sources](kcat-sources.md#gather-the-source-files)); `assignKcats` (Python `assign_kcats`) leaves a missing source file out.

## Select the *k*{sub}`cat` values to curate

An ecModel holds one *k*{sub}`cat` per reaction and enzyme set: the tuned ecModel of the `full_ecModel` tutorial has 4,998 of them. Five signs select the values to read first, the values that the fluxes of the model depend on and the values that come from a prediction, from another enzyme or from the standard *k*{sub}`cat`.

| Sign | Where it is visible | What it leaves out |
| --- | --- | --- |
| The tuning raised the *k*{sub}`cat` to more than ten times the highest value of any source file and of the BRENDA measurements of its EC number | `tunedKcats.flags` (Python: `result.flags`), the table of `flagTunedKcats` (Python `flag_tuned_kcats`) that `sensitivityTuning` (Python `sensitivity_tuning`) returns; see [Check a tuned *k*{sub}`cat` against its source](kcat-tuning.md#check-a-tuned-kcat-against-its-source) | a value that was already too high before the tuning, and a single tuning step from the highest known value, which is exactly ten times the reference and is not flagged |
| The enzyme is among the ten enzymes with the highest usage of the protein pool | `topAbsUsage` (Python `top_abs_usage`) of the usage report; see [Enzyme usage and bottlenecks](enzyme-usage.md#read-the-usage-report) | an enzyme whose *k*{sub}`cat` is too high: it uses little of the pool and stays out of the ranking |
| The value is the highest of the *k*{sub}`cat` values measured for its EC number and more than three times their median, or it lies outside 0.01 to 10000 per s | `reviewKcatAssignment` (Python `review_assignment`); see [Review the assignments of the top *k*{sub}`cat` values](evotune.md#review-the-assignments-of-the-top-kcat-values). `plotKcatDistribution` (Python `plot_kcat_distribution`) draws one reaction against the measurements of its EC number | a value that is wrong for the enzyme and lies inside the range of its EC number |
| The value is the standard *k*{sub}`cat`, or comes from another substrate or another organism | `ec.source` of the reaction; see [Choose the *k*{sub}`cat` sources](kcat-sources.md) and [Look up the *k*{sub}`cat` of a reaction](kcat-evidence.md) | how well the value fits the reaction: the source states where the value comes from |
| The concentration of the enzyme has to be raised before the ecModel reaches the measured growth rate | `flexEnz` (Python: `FlexEnzResult`); see [Check the *k*{sub}`cat` values of the relaxed enzymes](relaxing-proteomics.md#check-the-kcat-values-of-the-relaxed-enzymes) | every reaction whose enzymes have no measured concentration, which the relaxation does not reach |

A *k*{sub}`cat` that is too high is harder to find than one that is too low: it makes its enzyme cheap, so the enzyme stays out of the usage ranking. `sensitivityTuning` (Python `sensitivity_tuning`) only raises values. `reviewKcatAssignment` (Python `review_assignment`) reports the extremes: a value outside 0.01 to 10000 per s, and a value that is the highest measurement of its EC number while that highest measurement is more than three times the median. `cmaesKcatTuning` (Python `cmaes_kcat_tuning`) fits the values to measured fluxes within a window of 0.01 to 10000 per s, widened to a hundredfold on either side of the value before the tuning, so it lowers a value as well as raises it ([Tune *k*{sub}`cat` values with evotune](evotune.md)).

### Example: a value that was too high

An ecModel of *Escherichia coli*, built with GECKO 3, produced less acetate than the measurements over a series of growth rates ([Huang et al. 2027](https://doi.org/10.1007/978-1-0716-5583-2_7)). The authors raised the *k*{sub}`cat` of the acetate transporter `ACt2rpp_REV` from 5.5174 to 551.74 per s, which resolved an abnormal pyruvate overflow, and then lowered the values of the respiratory chain and the citric acid cycle to values from the literature: ATP synthase (`ATPS4rpp_EXP_1` and `ATPS4rpp_EXP_2`) from 395.4866 to 82 per s, and the two aconitase steps from 53.0481 (`ACONTa_EXP_1`, `ACONTa_EXP_2`) and 44.3822 (`ACONTb_EXP_1`, `ACONTb_EXP_2`) to 2.961 per s in the first copy of each and 3.093 per s in the second. The acetate secretion then followed the measurements. The changes were made with `setKcatForReactions` and `applyKcatConstraints` ([Change *k*{sub}`cat` values by hand](#change-kcat-values-by-hand)); `custom.tsv` keeps such a value for the next build.

## Write custom.tsv

Every preset reads `custom.tsv` in its first stage ([Choose the *k*{sub}`cat` sources](kcat-sources.md)), so a custom *k*{sub}`cat` is used before all other sources. `updateKcatSources` (Python `update_kcat_sources`) and `saveKcatSource` (Python `save_kcat_source`) do not write this file.

The file is tab-separated. It needs the columns `kcat` and `source`, and `rxn`, `enzymes` or both. The other columns of a *k*{sub}`cat` source file (`substrate`, `log10_sd`, `detail`, `ec_code`, `note`) are optional. Lines that start with `#` before the column header are header lines.

| Column | Content |
| --- | --- |
| `rxn` | the identifier of the reaction in the conventional GEM, with `_REV` for the reverse direction. Without `enzymes`, the row applies to every isozyme of the reaction |
| `enzymes` | the UniProt accessions of the enzyme, joined by ` + ` in any order. Without `rxn`, the row applies to every reaction whose enzyme set is this set |
| `kcat` | the *k*{sub}`cat` in s^-1 |
| `source` | where the value comes from, for example `custom` or `literature`. Every row of the file is a custom *k*{sub}`cat`, whatever its label. `ec.source` holds `custom` for the label `custom` or an empty label, and `custom (source=<label>)` for another one |
| `note` | free text, for example the reference |

```text
rxn	enzymes	kcat	source	note
R1	P12345	120	custom	measured value of the organism
R2_REV		35	custom	value for all isozymes
```

`R1`, `R2` and `P12345` stand for reactions of the GEM and a UniProt accession of the organism. The rows are keyed by the conventional reaction and the enzyme set, which do not depend on how the ecModel is built. The file therefore stays valid when the ecModel is rebuilt, and it applies to full and light ecModels. [Project folder and data files](data-folder-files.md#kcat-source-files) describes the format of all *k*{sub}`cat` source files.

## Apply the custom *k*{sub}`cat` values

`assignKcats` (Python `assign_kcats`) reads `custom.tsv` with the other source files. A row whose *k*{sub}`cat` is empty, is text other than a number, or is 0 or below is not applied. A row that matches no reaction of the ecModel, or that matches part of an enzyme set, is not applied either. The report lists these rows per source file. In the `full_ecModel` tutorial project of GECKO, every row of `custom.tsv` is applied, so the three tables are empty (from one run with Gurobi, [not checked automatically](index.md#executed-examples)):

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
[ecModel, decisions, report] = assignKcats(ecModel);
report.sources.custom.invalid
report.sources.custom.unmatched
report.sources.custom.partial
```

```text
Kcats decided for 4998 of 4998 reactions.
ans =
  0x4 empty table
    line    rxn    enzymes    kcat
    ____    ___    _______    ____
ans =
  0x4 empty table
    line    rxn    enzymes    kcat
    ____    ___    _______    ____
ans =
  0x5 empty table
    line    rxn    enzymes    ecRxn    ecEnzymes
    ____    ___    _______    _____    _________
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import assign_kcats

decisions, report = assign_kcats(ec_model)
custom = report["sources"]["custom"]
print(custom["invalid"])
print(custom["unmatched"])
print(custom["partial"])
```

```text
Empty DataFrame
Columns: [line, rxn, enzymes, kcat]
Index: []
Empty DataFrame
Columns: [line, rxn, enzymes, kcat]
Index: []
Empty DataFrame
Columns: [line, rxn, enzymes, ec_rxn, ec_enzymes]
Index: []
```
:::
::::

A row in `partial` shares at least half of its enzymes with a reaction of the ecModel. The table names that reaction and its enzymes, so the row can be corrected to the enzyme set of the model.

## Convert the custom *k*{sub}`cat` values of a GECKO 3 project

`convertCustomKcats` (Python: `convert_custom_kcats`) writes the custom *k*{sub}`cat` values of `data/customKcats.tsv` as `data/kcats/custom.tsv`; it needs the full ecModel and does not overwrite an existing `custom.tsv`. [Upgrade a GECKO 3 project](../gecko3-upgrade-project.md) describes this conversion with the other steps of an upgrade.

## Change *k*{sub}`cat` values by hand

`setKcatForReactions` (Python `set_kcat_for_reactions`) changes `ec.kcat` of the named reactions, and `applyKcatConstraints` (Python `apply_kcat_constraints`) applies the change to the stoichiometry. In a full ecModel, a reaction name without `_EXP_<n>` changes all isozymes of the reaction. In a light ecModel, the names in `ec.rxns` have a number prefix (`001_R1`), and the name is given with this prefix. A name that matches no entry of `ec.rxns` is ignored without a message. `ec.source` of a changed reaction reads `manual`.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
ecModel = setKcatForReactions(ecModel, {'R1'}, 120);
ecModel = applyKcatConstraints(ecModel);
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import apply_kcat_constraints, set_kcat_for_reactions

set_kcat_for_reactions(ec_model, ["R1"], 120)
apply_kcat_constraints(ec_model)
```
:::
::::

:::{warning}
`assignKcats` (Python `assign_kcats`) replaces all *k*{sub}`cat` values of the model with the values from the source files. A *k*{sub}`cat` set with `setKcatForReactions` (Python `set_kcat_for_reactions`) is lost when `assignKcats` (Python `assign_kcats`) runs again. Write a *k*{sub}`cat` that must stay in the model to `data/kcats/custom.tsv`.
:::

## Troubleshooting

| Problem | Possible reason | Solution |
| --- | --- | --- |
| A custom *k*{sub}`cat` is not used | the row matches no reaction, or part of an enzyme set | Read `report.sources.custom` (Python: `report["sources"]["custom"]`), an output of `assignKcats` (Python: `assign_kcats`), and correct `rxn` or `enzymes` |
| A custom row is listed as invalid | the *k*{sub}`cat` is empty, 0, or not a plain number (for example `5,5` with a decimal comma) | Write the *k*{sub}`cat` as a number with a decimal point |
| Error `loadKcatSource:columns` (Python: `ValueError` with `needs the columns kcat and source`) | the file lacks `kcat`, `source`, or both `rxn` and `enzymes` | Add the columns to the header line |
| Error `collectKcats:legacyCustomKcats` (Python: `ValueError`) | the project has the GECKO 3 file `data/customKcats.tsv` and no `data/kcats/custom.tsv` | Run `convertCustomKcats` (Python: `convert_custom_kcats`) |
| *K*{sub}`cat` values set by hand are gone | `assignKcats` (Python: `assign_kcats`) replaced them | Write them to `data/kcats/custom.tsv` |
| Error `convertCustomKcats:exists` (Python: `FileExistsError`) | the function does not overwrite the file | Remove the file, or give another `outFile` (Python: `out_file`) |
| Error `convertCustomKcats:light` (Python: `ValueError`) | the conversion needs the full ecModel | Convert with the full ecModel; the `custom.tsv` written also applies to the light ecModel |

## See also

- [Choose the *k*{sub}`cat` sources](kcat-sources.md): the presets and the order of the sources.
- [Look up the *k*{sub}`cat` of a reaction](kcat-evidence.md): the values of all sources for selected reactions in one table.
- [Choose a *k*{sub}`cat` tuning](kcat-tuning.md): tuned *k*{sub}`cat` values to check and keep in `custom.tsv`.
- [Project folder and data files](data-folder-files.md): the layout of `data/kcats` and of the *k*{sub}`cat` source files.
