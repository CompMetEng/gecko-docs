# Choose the *k*{sub}`cat` sources

<!-- run-examples: skip-file -->

GECKO selects one *k*{sub}`cat` per enzymatic reaction from the *k*{sub}`cat` source files in `data/kcats`, in the order that `[kcat_assignment]` of `model_adapter.toml` defines. The result is a project with a preset (or its own stages) and the source files that the preset reads, and an ecModel with the assigned *k*{sub}`cat` values applied as enzyme constraints.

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
  PV(["Previous: Choose the ecModel structure"]):::ctx
  PR["preset or stages<br/>[kcat_assignment] in model_adapter.toml"]
  EC["EC numbers<br/>getECfromGEM, then getECfromDatabase"]
  SM["metabolite SMILES<br/>findMetSmiles"]
  US["updateKcatSources<br/>one file per source in data/kcats"]
  CO["collectKcats<br/>compare presets"]:::opt
  AS["assignKcats"]
  CU(["Set custom kcats"]):::ctx
  PV --> PR
  PR --> EC --> US
  PR --> SM --> US
  US --> CO --> AS
  US --> AS
  CU -.-> AS
  NX(["Next: Set the protein pool"]):::ctx
  AS --> NX
  click PV href "ecmodel-structure.html"
  click CU href "custom-kcats.html"
  click NX href "protein-pool.html"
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
  PV(["Previous: Choose the ecModel structure"]):::ctx
  PR["preset or stages<br/>[kcat_assignment] in model_adapter.toml"]
  EC["EC numbers<br/>fill_eccodes_from_gem, then fill_eccodes_from_database"]
  SM["metabolite SMILES<br/>find_met_smiles"]
  US["update_kcat_sources<br/>one file per source in data/kcats"]
  CO["collect_kcats<br/>compare presets"]:::opt
  AS["assign_kcats"]
  CU(["Set custom kcats"]):::ctx
  PV --> PR
  PR --> EC --> US
  PR --> SM --> US
  US --> CO --> AS
  US --> AS
  CU -.-> AS
  NX(["Next: Set the protein pool"]):::ctx
  AS --> NX
  click PV href "ecmodel-structure.html"
  click CU href "custom-kcats.html"
  click NX href "protein-pool.html"
```
:::
::::
:::::

## Functions

| MATLAB | Python | Note |
| --- | --- | --- |
| `getECfromGEM` / `getECfromDatabase` | `fill_eccodes_from_gem` / `fill_eccodes_from_database` | fill the EC numbers of `ec.eccodes` |
| `findMetSmiles` | `find_met_smiles` | find the SMILES of the metabolites, for the prediction methods |
| `updateKcatSources` | `update_kcat_sources` | gather the source files that the preset reads and that are missing or outdated |
| `collectKcats` | `collect_kcats` | determine the *k*{sub}`cat` values without changing the model |
| `assignKcats` | `assign_kcats` | determine the *k*{sub}`cat` values and apply them as enzyme constraints |

## Setup

The examples start from an ecModel made with `makeEcModel` (Python: `make_ec_model`), full or light ([Choose the ecModel structure](ecmodel-structure.md)). In MATLAB, the project is the default model adapter (`ModelAdapterManager.setDefault`); in Python, `ec_model.adapter` holds the project. The project folder has `data/uniprot.tsv` and `data/kegg.tsv` from making the ecModel. The OpenKineticsPredictor (OKP) method and DLKcat without `data/DLKcat.tsv` need an OKP API key ([Prepare the inputs](#prepare-the-inputs)). The BRENDA download, the PubChem queries and OpenKineticsPredictor need internet access.

## Presets

`[kcat_assignment] preset` selects one of six presets. Each preset is a list of stages, and a stage gives a *k*{sub}`cat` to the reactions that the earlier stages left without one. Every preset starts with the custom *k*{sub}`cat` values of the project. In the table, "the OKP predictions" are those of the OKP method of `[kcat_sources.okp] method`; the default is KinForm-H, and a stage uses its prediction with the bias correction of that method.

| Preset | *K*{sub}`cat` of a reaction, in this order | Needs |
| --- | --- | --- |
| `brenda_ec_tree` (default) | BRENDA median of measurements of the organism on the substrate of the reaction; the EC tree; the OKP predictions | EC numbers, BRENDA files, SMILES, OKP API key |
| `ec_tree_homologs` | BRENDA value of the organism; the EC tree and the measured homologs combined; the OKP predictions | as `brenda_ec_tree`, plus DIAMOND |
| `ec_tree_okp` | BRENDA value of the organism; the EC tree, the homologs and the OKP predictions combined; the OKP predictions | as `ec_tree_homologs` |
| `okp` | the OKP predictions | SMILES, OKP API key |
| `gecko_median` | BRENDA median of matches without EC wildcards (origin 1 to 4); DLKcat; the other BRENDA matches | EC numbers, BRENDA files, SMILES, OKP API key or `data/DLKcat.tsv` |
| `gecko_classic` | the order of the GECKO 3 tutorial: as `gecko_median` with the BRENDA maximum, and with the matches from specific activities (origin 5 and 6) before DLKcat | as `gecko_median` |

A "combined" value is the mean of the values of several sources in log10 units, each corrected for the bias of its source and weighted by the precision of the source for that reaction. The origin levels of BRENDA matches are explained in [BRENDA origin and wildcard levels](#brenda-origin-and-wildcard-levels). [*K*{sub}`cat` stages and ec.source](../gecko4-kcat-assignment.md) describes each source and the exact stages of each preset.

A project can list its own stages in `[[kcat_assignment.stage]]` tables in place of a preset. [*K*{sub}`cat` assignment](../gecko4-kcat-assignment.md#presets) gives the TOML syntax and the stage options.

### Preset to start with

Against measured *k*{sub}`cat` values hidden from the search, the EC tree was as close as or closer than the BRENDA median at origins 1 to 4 and with EC wildcards, and the EC tree combined with OKP predictions was slightly closer than the EC tree; in ecModels, however, values combined with predictions set high-turnover enzymes such as ATP synthase too low ([*K*{sub}`cat` assignment](../gecko4-kcat-assignment.md#presets)). No other comparison of the presets has been measured, and KinForm-H, the default OKP method, was not compared separately. `brenda_ec_tree`, the default, uses predictions for the reactions without a value from measurements, and is the preset to start with.

### BRENDA median and maximum

`kcat.tsv` of the BRENDA release has one entry per EC number, substrate and organism, with the maximum and the median of the measured *k*{sub}`cat` values of that entry. When several entries match a reaction, for example with an EC wildcard or on any substrate, `fuzzyKcatMatching` (Python: `fuzzy_kcat_matching`) takes the maximum or the median of the matched values as well, with the same setting. The presets `brenda_ec_tree`, `ec_tree_homologs`, `ec_tree_okp` and `gecko_median` use the median, because the maximum is often far above a typical measurement; `gecko_classic` uses the maximum. In `kcat.tsv` of the release `brenda-2026.1-1`, with trypsin (EC 3.4.21.4) left out of the analysis:

- 9,549 of the 39,053 entries (24 %) hold more than one measurement. In these entries, the median of log10(maximum/median) was 0.16 and the mean 0.26 (a factor of 1.5 and 1.8). The maximum was at least 10 times the median in 4.8 % of these entries, and at least 100 times in 1.2 %.
- For the 1,722 EC numbers with at least five entries, the maximum over all entries of the EC number was at least 10 times the median of the entry medians for 59.5 % of the EC numbers, at least 100 times for 24.2 % and at least 1,000 times for 8.6 %. The mean log10 ratio was 1.45. Of this, 1.38 came from taking the maximum over the entries and 0.06 from taking the maximum within an entry.
- For esterase (EC 3.1.1.1, 355 entries), the maximum was 431,000 s⁻¹ and the median of the entry medians 24 s⁻¹.

These numbers compare the BRENDA values with each other. They do not compare the predictions of ecModels made with the maximum and with the median.

## BRENDA origin and wildcard levels

A BRENDA match records how specific it is in two numbers, which `ec.source` shows as `brenda (wc=<wildcard level>, origin=<origin>)` and which the presets use to rank BRENDA values.

| Origin | BRENDA value |
| --- | --- |
| 1 | *k*{sub}`cat` of the organism, on the substrate of the reaction |
| 2 | *k*{sub}`cat` of the closest related organism (by KEGG phylogeny), on the substrate |
| 3 | *k*{sub}`cat` of the organism, on any substrate |
| 4 | *k*{sub}`cat` of the closest related organism, on any substrate |
| 5 | specific activity of the organism, converted with the molecular weight |
| 6 | specific activity of the closest related organism |

| Wildcard level | EC number used |
| --- | --- |
| 0 | `w.x.y.z` |
| 1 | `w.x.y.-` |
| 2 | `w.x.-.-` |
| 3 | `w.-.-.-` |
| 4 | `-.-.-.-` (every EC number in BRENDA) |

Matches at wildcard level 4 are kept in `brenda.tsv`, and no stage uses them: the `wildcard_limit` of a stage is at most 3.

For each EC number, the origins are tried in the order 1, 2, 3, 5, 4, 6, so a specific activity of the organism is used before a *k*{sub}`cat` of another organism on another substrate. When no origin gives a value, the rightmost level of the EC number that is not yet a wildcard is replaced by `-`, and the origins are tried again. With a wildcard, origins 1 and 2 are skipped, because the last levels of an EC number define the substrate specificity. When a reaction has several EC numbers, the match with the fewest wildcards, then the earliest tried origin, then the highest *k*{sub}`cat` is used.

## Prepare the inputs

The sources read different parts of the ecModel and of the project:

| Input | Read by | How to get it |
| --- | --- | --- |
| EC numbers in `ec.eccodes` | BRENDA, EC tree | `getECfromGEM` / `fill_eccodes_from_gem` (from the GEM), `getECfromDatabase` / `fill_eccodes_from_database` (from UniProt and KEGG) |
| SMILES of the metabolites | OKP, DLKcat | `findMetSmiles` / `find_met_smiles`; substrates without a SMILES are left out of a prediction |
| enzyme sequences in `ec.sequence` | OKP, DLKcat, homologs | `makeEcModel` / `make_ec_model` fills them from UniProt ([Choose the ecModel structure](ecmodel-structure.md)) |
| BRENDA files | BRENDA, EC tree, homologs, combined stages | `fetchBrendaAsset` / `fetch_brenda_asset` downloads the release `brenda-2026.1-1` on first use. A project folder `data/brenda` takes precedence. MATLAB needs RAVEN 3 for the download |
| DIAMOND | homologs | the DIAMOND executable of RAVEN (MATLAB) or raven-toolbox (Python) |
| OpenKineticsPredictor API key | OKP, DLKcat without `data/DLKcat.tsv` | generate a key at [predictor.openkinetics.org](https://predictor.openkinetics.org/) |

GECKO looks for the API key in the environment variable `OKP_API_KEY` and then in the file `data/okpApiKey.txt` of the project. The key is never read from `model_adapter.toml`. Do not commit `data/okpApiKey.txt` to a public repository.

`getECfromDatabase` (Python `fill_eccodes_from_database`) replaces the EC numbers of the reactions it is given, so the reactions that still have no EC number after `getECfromGEM` (Python `fill_eccodes_from_gem`) are selected. In MATLAB, the function reads both UniProt and KEGG from the project. In Python, KEGG fills the reactions without a UniProt EC number when `kegg_db` is given:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
ecModel = getECfromGEM(ecModel);
noEC = cellfun(@isempty, ecModel.ec.eccodes);
ecModel = getECfromDatabase(ecModel, 'ecRxns', noEC);
[ecModel, noSMILES] = findMetSmiles(ecModel);
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import fill_eccodes_from_database, fill_eccodes_from_gem, find_met_smiles, load_uniprot_tsv
from geckopy.databases import load_kegg_tsv

data = ec_model.adapter.params.path / "data"
fill_eccodes_from_gem(ec_model)
no_ec = [rxn for rxn, ec in zip(ec_model.ec.rxns, ec_model.ec.eccodes) if not ec]
uniprot_db = load_uniprot_tsv(data / "uniprot.tsv")
kegg_db = load_kegg_tsv(data / "kegg.tsv")
fill_eccodes_from_database(ec_model, uniprot_db, kegg_db=kegg_db, ec_rxns=no_ec)
find_met_smiles(ec_model, cache_path=data / "smilesDB.tsv")
```
:::
::::

When the EC numbers of the GEM are not reliable, skip `getECfromGEM` (Python `fill_eccodes_from_gem`) and fill all reactions from the databases: `ecModel = getECfromDatabase(ecModel);` (Python: `fill_eccodes_from_database(ec_model, uniprot_db, kegg_db=kegg_db)`).

`findMetSmiles` (Python `find_met_smiles`) queries PubChem by metabolite name and keeps the results in `data/smilesDB.tsv`. In Python, `cache_path` gives this file. A metabolite name that PubChem does not find gets no SMILES; correct the name in the model or add the SMILES to `data/smilesDB.tsv`.

## Gather the source files

`updateKcatSources` (Python `update_kcat_sources`) lists the source files that the preset reads and gathers each file that is missing or outdated. A file is outdated when the settings in its header differ from the settings of the preset and `[kcat_sources.<name>]`, when it was made from other EC numbers, enzymes, sequences or SMILES than those of the ecModel, or when it was made from another BRENDA release than the BRENDA files in use. The header line `# inputs:` of a source file records the data of the ecModel that the file was made from. A file without this line is not compared with the ecModel, and the report then has the note `no record of its inputs` (not for `dlkcat`, which can be made from a stored `data/DLKcat.tsv`). `custom.tsv` is never gathered or changed. The option `dryRun` (Python `dry_run`) reports the status of each file without gathering, and does not check the API key that the OKP sources need.

After a change of the genes, the sequences or the SMILES, the OKP predictions need a new job, because `updateKcatSources` (Python `update_kcat_sources`) fetches the result of the earlier job. Enzymes and substrates that are new in the ecModel have no prediction in that result. The file stays `outdated` until a new job is submitted, and the note in the report gives the call. `kcatsFromOKP(ecModel, 'resubmit', true, 'wait', true)` (Python `kcats_from_okp(ec_model, resubmit=True, wait=True)`) submits the job, waits until it is finished and replaces the file.

The output below the code is the status of the source files before and after `updateKcatSources` (Python `update_kcat_sources`) in the `full_ecModel` tutorial project of GECKO, whose source files are current. The output on this page is from one run with Gurobi and is [not checked automatically](index.md#executed-examples).

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
report = updateKcatSources(ecModel, 'dryRun', true);
report = updateKcatSources(ecModel);
```

```text
         source            status                                    note
    _________________    ___________    _______________________________________________________________
    {'custom'       }    {'skipped'}    {'curated by hand'                                            }
    {'brenda'       }    {'current'}    {0x0 char                                                     }
    {'ec_tree'      }    {'current'}    {0x0 char                                                     }
    {'okp_kinform_h'}    {'current'}    {'no record of its inputs; delete the file to gather it again'}
         source            status                                    note
    _________________    ___________    _______________________________________________________________
    {'custom'       }    {'skipped'}    {'curated by hand'                                            }
    {'brenda'       }    {'current'}    {0x0 char                                                     }
    {'ec_tree'      }    {'current'}    {0x0 char                                                     }
    {'okp_kinform_h'}    {'current'}    {'no record of its inputs; delete the file to gather it again'}
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import update_kcat_sources

report = update_kcat_sources(ec_model, dry_run=True)
print(report)
report = update_kcat_sources(ec_model)
print(report)
```

```text
          source   status                                               note
0         custom  skipped                                    curated by hand
1         brenda  current
2        ec_tree  current
3  okp_kinform_h  current  no record of its inputs; delete the file to ga...
          source   status                                               note
0         custom  skipped                                    curated by hand
1         brenda  current
2        ec_tree  current
3  okp_kinform_h  current  no record of its inputs; delete the file to ga...
```
:::
::::

`report` has one row per source file, with the columns `source`, `status` and `note`. The status is `current`, `gathered`, `pending`, `outdated`, `missing`, `failed` or `skipped`. OpenKineticsPredictor is a web service with a job queue: the first call submits the job and reports the source as `pending`, and a later call fetches the result and writes the file. Call `updateKcatSources` (Python `update_kcat_sources`) again until no source is `pending`. A source that is `failed` has the reason in `note`, for example a missing API key.

`[kcat_sources.<name>]` of `model_adapter.toml` holds the settings with which `updateKcatSources` (Python `update_kcat_sources`) gathers a source file. A preset sets `aggregation` of `brenda` and `k` of `ec_tree`. A `[kcat_sources.<name>]` table in `model_adapter.toml` overrides the keys that it sets and keeps the other settings of the preset. A source file gathered before a change of these settings is then reported as `outdated`.

| Table | Key | Default |
| --- | --- | --- |
| `[kcat_sources.brenda]` | `aggregation`: `max` or `median` of the BRENDA values per EC number, substrate and organism | set by the preset (`median` for `brenda_ec_tree`, `ec_tree_homologs`, `ec_tree_okp` and `gecko_median`, `max` for `gecko_classic`); `max` for the preset `okp` and for stages |
| `[kcat_sources.brenda]` | `force_wildcard_level`: number of EC levels replaced by a wildcard in every EC number | 0 |
| `[kcat_sources.ec_tree]` | `k`: shrinkage constant | 5 |
| `[kcat_sources.homologs]` | `k`: number of homologs | 10 |
| `[kcat_sources.homologs]` | `min_identity`: minimum sequence identity, as a fraction | 0.4 |
| `[kcat_sources.homologs]` | `coverage`: minimum coverage of both sequences, as a fraction | 0.8 |
| `[kcat_sources.okp]` | `method`: the OpenKineticsPredictor method whose file `okp_<method>.tsv` `okp` stands for in a stage. CatRange works in a `select` stage only: the presets combine the OKP predictions, and the combination has no parameters for CatRange | `"KinForm-H"` |

The tables of `custom`, `dlkcat` and `okp_<method>` take no keys; the method of an `okp_<method>` file is the method whose name gives the file name. Any other key is an error when `model_adapter.toml` is read (see [Model adapter parameters](model-adapter-parameters.md#kcat-source-settings)). The BRENDA aggregation also applies to `kcatsFromBrenda` (Python `kcats_from_brenda`) and to `fuzzyKcatMatching` (Python `fuzzy_kcat_matching`) called without an aggregation ([BRENDA aggregation](model-adapter-parameters.md#brenda-aggregation)).

The source `dlkcat` (presets `gecko_median` and `gecko_classic`) reads `data/DLKcat.tsv` when the file exists. Without it, `dlkcat` is predicted with the DLKcat method of OpenKineticsPredictor.

:::{admonition} DLKcat in Docker
:class: note

DLKcat can also run on the local computer, in the Docker image `ghcr.io/sysbiochalmers/dlkcat-gecko:0.1`. This is the older method and needs Docker installed and running. `kcatsFromDLKcat(ecModel, 'via', 'docker')` (Python: `kcats_from_dlkcat(ec_model, via="docker")`) runs it and writes `data/kcats/dlkcat.tsv`; `updateKcatSources` (Python: `update_kcat_sources`) then finds the file current.
:::

## Compare presets before applying

`collectKcats` (Python `collect_kcats`) determines the *k*{sub}`cat` values as `assignKcats` (Python `assign_kcats`) does and does not change the model. It writes the result to `output/<model id>_kcatDecisions.tsv` unless `writeReport` (Python: `write_report`) is false. The file has one row per reaction of `ec.rxns` with these columns; the table that MATLAB returns has the names in parentheses:

| Column | Content |
| --- | --- |
| `ec_rxn` (`ecRxn`) | the reaction of `ec.rxns` |
| `stage` | the number of the stage that gave the *k*{sub}`cat`, `isozymes` or `standard`; empty when the reaction has no *k*{sub}`cat`. One stage can have several sources, which the column `source` tells apart |
| `source` | the source as written to `ec.source` |
| `kcat` | the *k*{sub}`cat` in s^-1 |
| `candidates` | the number of values that the selected source had for the reaction, or the number of sources combined |
| `spread_log10` (`spreadLog10`) | the range of these values in log10 units |
| `sd_log10` (`sdLog10`) | the uncertainty of a combined value in log10 units |

To compare two presets, change the preset of a copy of the adapter, gather its sources, and collect the decisions of both. The output below the code is the number of reactions per stage, first for the default preset and then for `ec_tree_okp`.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
adapter = ModelAdapterManager.getDefault();
other = adapter;
other.params.kcat_assignment.preset = 'ec_tree_okp';
updateKcatSources(ecModel, 'modelAdapter', other);
a = collectKcats(ecModel, 'writeReport', false);
b = collectKcats(ecModel, 'modelAdapter', other, 'writeReport', false);
groupcounts(a, 'stage')
groupcounts(b, 'stage')
```

The two tables follow the messages of `updateKcatSources` and `collectKcats`:

```text
Homolog kcats for 341 reactions written to /tmp/ecMyModel/data/kcats/homologs.tsv
         source             status                                    note
    _________________    ____________    _______________________________________________________________
    {'custom'       }    {'skipped' }    {'curated by hand'                                            }
    {'brenda'       }    {'current' }    {0x0 char                                                     }
    {'ec_tree'      }    {'current' }    {0x0 char                                                     }
    {'homologs'     }    {'gathered'}    {0x0 char                                                     }
    {'okp_kinform_h'}    {'current' }    {'no record of its inputs; delete the file to gather it again'}
Kcats decided for 4998 of 4998 reactions.
Kcats decided for 4998 of 4998 reactions.
ans =
  4x3 table
       stage        GroupCount    Percent
    ____________    __________    ________
    {'1'       }       4018         80.392
    {'2'       }        708         14.166
    {'isozymes'}          3       0.060024
    {'standard'}        269         5.3822
ans =
  4x3 table
       stage        GroupCount    Percent
    ____________    __________    ________
    {'1'       }        431         8.6234
    {'2'       }       4295         85.934
    {'isozymes'}          3       0.060024
    {'standard'}        269         5.3822
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import collect_kcats, update_kcat_sources

settings = ec_model.adapter.params.kcat_assignment
a, _, _ = collect_kcats(ec_model, write_report=False)
default_preset = settings.preset
settings.preset = "ec_tree_okp"
update_kcat_sources(ec_model)
b, _, _ = collect_kcats(ec_model, write_report=False)
settings.preset = default_preset
print(a["stage"].value_counts())
print(b["stage"].value_counts())
```

```text
stage
1           4018
2            708
standard     269
isozymes       3
Name: count, dtype: int64
stage
2           4295
1            431
standard     269
isozymes       3
Name: count, dtype: int64
```
:::
::::

The same stage number stands for different sources in the two presets. Stage 1 of the default preset gave 3587 values of the EC tree, 220 custom values and 211 BRENDA values. Stage 1 of `ec_tree_okp` has the custom and the BRENDA values only (431), and its stage 2 combines the EC tree, the homologs and the OKP predictions.

In MATLAB, the adapter is a value object, so `other` is a copy and the default adapter keeps its preset. In Python, the preset is changed on the adapter of the model and set back afterwards. To keep the other preset, write it in `model_adapter.toml`.

Presets with other source settings share the source files: `gecko_classic` gathers `brenda.tsv` with the BRENDA maximum and the other presets with the median. Gathering the sources of one preset then makes the file outdated for the other. Compare such presets in a copy of the project folder, or run `updateKcatSources` (Python `update_kcat_sources`) with the preset of the project again before `assignKcats` (Python `assign_kcats`).

## Assign the *k*{sub}`cat` values

`assignKcats` (Python `assign_kcats`) determines the *k*{sub}`cat` values, writes `ec.kcat` and `ec.source` (see [Provenance of a *k*{sub}`cat`](../gecko4-kcat-assignment.md#provenance-of-a-kcat)), applies the enzyme constraints and writes the decisions file. The *k*{sub}`cat` values that the model had before are replaced.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
[ecModel, decisions, report] = assignKcats(ecModel);
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import assign_kcats

decisions, report = assign_kcats(ec_model)  # changes ec_model in place
```
:::
::::

`report` lists the source files that a stage names and that do not exist (`missing`), and per source file the rows that were not applied. A missing source file is left out with a message, and the other stages still give *k*{sub}`cat` values.

After the stages, two settings of `[kcat_assignment]` fill the reactions that are still without a *k*{sub}`cat`:

- `isozymes` (default true): in a full ecModel, a reaction without a *k*{sub}`cat` gets the mean *k*{sub}`cat` of its isozymes. An isozyme reaction with a *k*{sub}`cat` of 0 has no enzyme cost after `applyKcatConstraints` (Python `apply_kcat_constraints`), so an optimisation uses it in place of the isozymes that have a *k*{sub}`cat`. A light ecModel uses the most efficient isozyme and skips this step.
- `standard` (default true): the remaining reactions get a standard *k*{sub}`cat`. A reaction with an enzyme gets the median of all *k*{sub}`cat` values of the model. A reaction without an enzyme, because it has no gene association or because none of its genes matches an enzyme ([Choose the ecModel structure](ecmodel-structure.md)), gets the pseudo-enzyme `prot_standard`, with the median molecular weight of the proteins in `data/uniprot.tsv`. Its *k*{sub}`cat` is the median of its subsystem when at least 10 reactions of the subsystem have a *k*{sub}`cat`, and the median of all *k*{sub}`cat` values otherwise. Exchange, transport, spontaneous and pseudo-reactions without an enzyme get no standard *k*{sub}`cat`; list other reactions to leave out in `data/pseudoRxns.tsv` ([Project folder and data files](data-folder-files.md)).

## Add custom *k*{sub}`cat` values

`data/kcats/custom.tsv` holds the curated *k*{sub}`cat` values of the project. Every preset reads it in its first stage, so a custom *k*{sub}`cat` is used before all other sources. [Set custom *k*{sub}`cat` values](custom-kcats.md) describes the file, the conversion of `data/customKcats.tsv` of a GECKO 3 project, and how to change a *k*{sub}`cat` by hand.

## Troubleshooting

| Problem | Possible reason | Solution |
| --- | --- | --- |
| OKP sources stay `pending` | the OpenKineticsPredictor job is still running | Call `updateKcatSources` (Python: `update_kcat_sources`) again later |
| OKP sources are `failed` with `No OpenKineticsPredictor API key found` | no key in `OKP_API_KEY` or in `data/okpApiKey.txt` | Generate a key and store it in one of the two places |
| `No kcat source file <file>; it is left out` | a stage names a source that has no file in `data/kcats` | Run `updateKcatSources` (Python: `update_kcat_sources`), or remove the source from the stages |
| BRENDA and the EC tree give *k*{sub}`cat` values for few reactions | many reactions have no EC number | Fill `ec.eccodes` (section [Prepare the inputs](#prepare-the-inputs)) and gather the sources again |
| Few reactions get a predicted *k*{sub}`cat` | many metabolites have no SMILES | Read `noSMILES` of `findMetSmiles` (Python: the log of `find_met_smiles`, with the number at INFO level and the names at DEBUG level) and correct the metabolite names or `data/smilesDB.tsv`; run `findMetSmiles` (Python: `find_met_smiles`) again and submit a new OKP job (section [Gather the source files](#gather-the-source-files)) |
| Error `kcatAssignment:config` (Python: a validation error of the adapter) | an unknown preset, a preset and stages together, a stage with a wrong value, or an unknown OKP method in `[kcat_sources.okp] method` | Correct `[kcat_assignment]` or `[kcat_sources.okp]` |
| *K*{sub}`cat` values set by hand are gone | `assignKcats` (Python: `assign_kcats`) replaced them | Write them to `data/kcats/custom.tsv` ([Set custom *k*{sub}`cat` values](custom-kcats.md)) |

## See also

- [*K*{sub}`cat` stages and ec.source](../gecko4-kcat-assignment.md): the sources, the stages and the presets in detail.
- [Project folder and data files](data-folder-files.md): the layout of `data/kcats` and of the *k*{sub}`cat` source files.
- [Parameters of model_adapter.toml](model-adapter-parameters.md): `[kcat_assignment]` and `[kcat_sources]`.
- [Set custom *k*{sub}`cat` values](custom-kcats.md): the curated *k*{sub}`cat` values of the project.
- [Look up the *k*{sub}`cat` of a reaction](kcat-evidence.md): the values of all sources for selected reactions in one table.
- [Set the protein pool](protein-pool.md): the next step after the *k*{sub}`cat` values.
- [Choose a *k*{sub}`cat` tuning](kcat-tuning.md): when the model grows too slowly with the assigned *k*{sub}`cat` values.
