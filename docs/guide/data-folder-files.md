# Project folder and data files

<!-- docs-site: concept-page -->

A GECKO 4 project is a folder with a configuration file, input data, *k*{sub}`cat` source files, saved models and output. GECKO (MATLAB) and geckopy (Python) read and write the same folder, so a project made with one toolbox is used by the other. The key `project_format = 4` in `model_adapter.toml` marks the layout described here. [Upgrade a GECKO 3 project](../gecko3-upgrade-project.md) converts a project made with GECKO 3.

## Folder layout

| Path | Content |
| --- | --- |
| `model_adapter.toml` | the parameters of the project, read by both toolboxes |
| `data/` | input data, listed in the sections below |
| `data/kcats/<source>.tsv` | one *k*{sub}`cat` source file per source: `custom`, `brenda`, `ec_tree`, `homologs`, `dlkcat`, `okp_<method>` |
| `data/brenda/` | optional BRENDA files of the project. Without this folder, `fetchBrendaAsset` (Python `fetch_brenda_asset`) supplies the files of the toolbox-assets release `brenda-2026.1-1` |
| `models/` | conventional GEM and saved ecModels |
| `code/` | functions of the project, for example the MATLAB functions that `[matlab]` names. `createGECKOproject` creates this folder, and GECKO adds it to the MATLAB path |
| `output/` | results, including `<model id>_kcatDecisions.tsv` written by `assignKcats` (Python `assign_kcats`) |
| `legacy/<yyyy-mm-dd>/` | the originals of `data/customKcats.tsv`, of the ecModel files and of the OpenKineticsPredictor files (`data/OKP*`) that `upgradeGECKOproject` (Python `upgrade_project`) converted |

`createGECKOproject` (MATLAB) and `geckopy init` (Python) create the project with `model_adapter.toml`. `createGECKOproject` writes an adapter class instead with the option `'adapterFormat','class'`.

The parameters of `model_adapter.toml` are on [Parameters of model_adapter.toml](model-adapter-parameters.md), and the format of a saved ecModel on [ecModel YAML format](yaml-format.md).

## Databases and gene identifiers

| File | Content | Functions | Page |
|---|---|---|---|
| `uniprot.tsv` | UniProt data for the organism: protein identifier, gene identifier, EC number, MW and sequence. Downloaded when it is missing | `loadDatabases` (Python `load_uniprot_tsv`) writes; `makeEcModel`, `getStandardKcat` and `calculateFfactor` (Python `make_ec_model`, `assign_standard_kcat` and `calculate_f_factor`) read | [Build an ecModel with the default settings](first-ecmodel.md), [Choose the ecModel structure](ecmodel-structure.md) |
| `kegg.tsv` | KEGG data for the organism: UniProt protein ID, gene, KEGG gene ID, EC number, MW, pathway and sequence. Downloaded when it is missing | `loadDatabases` (Python `load_kegg_tsv`) writes; `makeEcModel` (Python `make_ec_model`) reads | [Build an ecModel with the default settings](first-ecmodel.md), [Choose the *k*{sub}`cat` sources](kcat-sources.md) |
| `uniprotConversion.tsv` | Conversion table for models whose gene identifiers match no UniProt field. A header row, then the gene identifier and the UniProt identifier. A gene that is not listed keeps its identifier in geckopy and gets an empty UniProt identifier in MATLAB. Written by the user | `ModelAdapter.getUniprotIDsFromTable` (Python: `get_uniprot_ids_from_table`) | [Build an ecModel with the default settings](first-ecmodel.md) |
| `pseudoRxns.tsv` | Optional. Reaction identifiers in the first column and reaction names, for reference, in the second. These reactions lose their gene association when the ecModel is made and receive no standard *k*{sub}`cat`. Written by the user | `makeEcModel`, `getStandardKcat` | [Choose the ecModel structure](ecmodel-structure.md), [Choose the *k*{sub}`cat` sources](kcat-sources.md) |
| `ComplexPortal.json` | Enzyme complex information from the Complex Portal | `getComplexData` (Python: `get_complex_data`) writes; `applyComplexData` (Python `apply_complex_data`) reads | [Choose the ecModel structure](ecmodel-structure.md) |
| `smilesDB.tsv` | SMILES for the metabolites of the ecModel, a cache of the PubChem queries | `findMetSmiles` (Python: `find_met_smiles`) | [Choose the *k*{sub}`cat` sources](kcat-sources.md) |

## *K*{sub}`cat` source files

A *k*{sub}`cat` source file stores the *k*{sub}`cat` values of one source. Each row is keyed by the conventional reaction and the enzyme set, which do not depend on the index in `model.ec.rxns`. A file stays valid when the ecModel is rebuilt and applies to full and light ecModels. GECKO and geckopy read and write the same files.

`loadKcatSource` (Python `load_kcat_source`) maps a file to a model and reports the rows with an invalid *k*{sub}`cat`, the rows that fit no reaction, and the rows that match part of an enzyme set. `saveKcatSource` (Python `save_kcat_source`) writes a *k*{sub}`cat` list as a source file. `getEcRxnKeys` (Python `ec_rxn_keys`) returns the conventional reaction and the enzyme set of every reaction in `model.ec`.

| Source file | Function that writes it |
| --- | --- |
| `custom.tsv` | `convertCustomKcats` (Python `convert_custom_kcats`), or written by hand |
| `brenda.tsv` | `kcatsFromBrenda` (Python `kcats_from_brenda`) |
| `ec_tree.tsv` | `kcatsFromECTree` (Python `kcats_from_ec_tree`) |
| `homologs.tsv` | `kcatsFromHomologs` (Python `kcats_from_homologs`) |
| `dlkcat.tsv` | `kcatsFromDLKcat` (Python `kcats_from_dlkcat`) |
| `okp_<method>.tsv` | `kcatsFromOKP` (Python `kcats_from_okp`) |

`updateKcatSources` (Python `update_kcat_sources`) gathers the files that the settings of the project need, and `collectKcats` (Python `collect_kcats`) reads them ([Choose the *k*{sub}`cat` sources](kcat-sources.md)).

A GECKO 3 project has its curated *k*{sub}`cat` values in `data/customKcats.tsv` (columns `proteins`, `genes`, `gene_name`, `kcat`, `rxns`, `notes`, `stoicho`). `convertCustomKcats` (Python: `convert_custom_kcats`) converts it into `kcats/custom.tsv`. Without `kcats/custom.tsv`, `collectKcats` (Python `collect_kcats`) raises an error for such a project.

## BRENDA data

GECKO does not include BRENDA data. `fetchBrendaAsset` downloads the files `kcat.tsv`, `sa.tsv`, `mw.tsv` and `measurements.tsv` of the toolbox-assets release `brenda-2026.1-1` (BRENDA 2026.1, CC BY 4.0) on first use, checks them against the checksums of the toolbox-assets manifest, and unpacks them into `databases/brenda-2026.1-1` in the GECKO folder. When that folder is not writable, the files go to the folder `GECKO/brenda-2026.1-1` in the MATLAB preferences folder, or in the temporary folder. The release also holds `sequences.fasta`, `substrates.tsv` and `kcatCombineParams.tsv`. geckopy reads the same release (`fetch_brenda_asset`).

`kcat.tsv` and `sa.tsv` record a maximum and a median per EC number, substrate and organism. `[kcat_sources.brenda] aggregation` (`"max"` or `"median"`) selects the value for `kcatsFromBrenda`, `fuzzyKcatMatching` and `loadBRENDAdata` (Python `kcats_from_brenda`, `fuzzy_kcat_matching` and `load_brenda_data`); without it, the value is the one of the *k*{sub}`cat` assignment preset, `median` for the default preset `brenda_ec_tree` (see [BRENDA aggregation](model-adapter-parameters.md#brenda-aggregation)). The option `aggregation` of `kcatsFromBrenda` (Python `kcats_from_brenda`) and the option `kcatAggregation` of `fuzzyKcatMatching` and `loadBRENDAdata` (Python `fuzzy_kcat_matching` and `load_brenda_data`) set it for one call.

| Path | Content | Functions | Page |
|---|---|---|---|
| `brenda/` | Optional. The BRENDA files of the project: `kcat.tsv`, `sa.tsv`, `mw.tsv`, `measurements.tsv` and the other files of the BRENDA release. Without the folder, the files of the toolbox-assets release are downloaded once | `ModelAdapter.getBrendaDBFolder` (Python: `get_brenda_db_folder`); `geckopy brenda-refresh` writes `kcat.tsv`, `sa.tsv` and `mw.tsv` to the folder, by default `data/brenda` of the current directory; it does not produce `measurements.tsv`, `sequences.fasta` or `substrates.tsv`, and `kcats_from_ec_tree` then falls back to the asset | [Choose the *k*{sub}`cat` sources](kcat-sources.md) |
| `PhylDist.mat` | KEGG phylogenetic distances, which geckopy uses to match *k*{sub}`cat` values of other organisms. Downloaded when it is missing. GECKO reads the corresponding file of RAVEN | `fuzzyKcatMatching` (Python `kcats_from_brenda`) | [Choose the *k*{sub}`cat` sources](kcat-sources.md) |

## Predictor files

| File | Content | Functions | Page |
|---|---|---|---|
| `DLKcat.tsv` | Input of a local DLKcat run in Docker and, after the run, its output | `kcatsFromDLKcat` (Python: `kcats_from_dlkcat`) with `via` `docker` writes, and with `via` `file` reads | [Choose the *k*{sub}`cat` sources](kcat-sources.md) |
| `DLKcat_run.txt` | The number of reactions that the last DLKcat run covered, when it covered a subset of the reactions | `kcatsFromDLKcat` (Python: `kcats_from_dlkcat`) | [Choose the *k*{sub}`cat` sources](kcat-sources.md) |
| `DLKcatIgnoreMets.tsv`, `DLKcatCurrencyMets.tsv` | Optional project copies of the metabolites left out of the DLKcat and OKP input and the homolog search (names with SMILES; pairs of currency metabolites). Default: the toolbox files | `kcatsFromOKP`, `kcatsFromDLKcat`, `kcatsFromHomologs` (Python `kcats_from_okp`, `kcats_from_dlkcat`, `kcats_from_homologs`) | [Choose the *k*{sub}`cat` sources](kcat-sources.md) |
| `OKP.csv` | Input of the last OpenKineticsPredictor job; deleted with the job file | `kcatsFromOKP` (Python: `kcats_from_okp`) | [Choose the *k*{sub}`cat` sources](kcat-sources.md) |
| `OKP_job_<method>.txt` | The submitted job of the OKP method; deleted when its result is written to `data/kcats/okp_<method>.tsv` | `kcatsFromOKP` (Python: `kcats_from_okp`) | [Choose the *k*{sub}`cat` sources](kcat-sources.md) |
| `OKP_output_<method>.csv`, `OKP_job.txt`, `OKP_output.csv` | The result of a job, and the job and result without a method in the name, written by the beta versions of GECKO 4. `upgradeGECKOproject` (Python `upgrade_project`) writes the source file from them and moves them to `legacy` | `kcatsFromOKP` (Python: `kcats_from_okp`) | [Choose the *k*{sub}`cat` sources](kcat-sources.md) |
| `okpApiKey.txt` | The API key of OpenKineticsPredictor, read when the environment variable `OKP_API_KEY` is not set | `kcatsFromOKP`, `kcatsFromDLKcat` (Python: `kcats_from_okp`, `kcats_from_dlkcat`) | [Choose the *k*{sub}`cat` sources](kcat-sources.md) |

## Proteomics, flux data and tuning data

| File | Content | Functions | Page |
|---|---|---|---|
| `paxDB.tsv` | Protein abundance data from [PaxDB](https://pax-db.org) for the f factor (the mass fraction of proteins accounted for in the ecModel). Header lines start with `#`, followed by three tab-separated columns: an internal identifier, the gene and the abundance. Without the file, the f factor is 0.5 | `calculateFfactor` (Python: `load_pax_db`, `calculate_f_factor`) | [Set the protein pool](protein-pool.md) |
| `proteomics.tsv` | Measured protein levels (mg protein/gDCW) from one or more experiments: UniProt identifiers in the first column, protein levels from individual replicates in each subsequent column | `loadProtData` (Python: `load_prot_data`) | [Constrain enzymes with proteomics](proteomics.md) |
| `fluxData.tsv` | Flux conditions: growth rate, protein content and measured exchange fluxes, one row per condition ([columns](#columns-of-the-flux-files)). They constrain an ecModel, and the *k*{sub}`cat` tuning scores a model against them. Not required for the reconstruction | `loadFluxData` (Python: `load_flux_data`), `constrainFluxData` (Python `apply_flux_data_constraints`) | [Compare an ecModel with measured conditions](experimental-data.md), [Constrain enzymes with proteomics](proteomics.md), [Objectives, flux ranges and sampling](analysis.md) |
| `maxGrowth.tsv`, `zeroFlux.tsv` | Optional data of evotune. `maxGrowth.tsv` has the maximum growth rate with each carbon source, one carbon source per row, at an uptake of `-1000` (unconstrained; [columns](#columns-of-the-flux-files)). `zeroFlux.tsv` has the header `Rxns` and one reaction identifier per line, for reactions that carry no flux in any condition | `loadEvotuneData` (Python: `load_experiment_data`) | [Compare an ecModel with measured conditions](experimental-data.md), [Tune *k*{sub}`cat` values with evotune](evotune.md) |

## Columns of the flux files

`fluxData.tsv` and `maxGrowth.tsv` are tab-separated and share one layout:

```
Condition   Ptot   grRate   glucose (r_1714)   fructose (r_1709)   ...   weight   source
glucose     NaN    0.41     -1000              NaN                 ...   1        DLKcat
fructose    NaN    0.338    NaN                -1000               ...   1        DLKcat
```

- `Condition` names the row. In the files of the *k*{sub}`cat` tuning, the name is the name of the carbon source of the row and equals the metabolite name of one exchange column, for example `glucose` for `glucose (r_1714)`. A name that matches no exchange column raises an error, except in a row with the `weight` 0.
- `Ptot` is the measured protein content in g/gDCW, and `NaN` when it is not measured.
- `grRate` is the measured growth rate in 1/h.
- Each exchange column is headed `<metabolite> (<reaction ID>)` and holds the flux of that reaction in mmol/gDCW/h. Uptake is negative and excretion is positive. The header is split at the parenthesis that closes it, so a reaction ID may contain parentheses (`X (EX_a(e))` is the metabolite `X` and the reaction `EX_a(e)`). A flux of `-1000` or `1000` leaves uptake or excretion unconstrained, and an empty or non-numeric cell is read as `NaN`, which means not measured.
- `weight` is optional and scales the error of the row in the score of the *k*{sub}`cat` tuning. A row with the weight `0` is left out of the simulation and of the score, and its `Condition` need not match an exchange column. Without the column every row has the weight 1. When the tuning functions load a file with the column `evotuneRMSEweight`, they raise an error that names `weight`.
- `source` is optional free text that names where the data come from. The columns `weight` and `source` may stand in any position after `grRate`.

A row with the weight `0` can hold a condition that the tuning does not use but another step reads. The first row of `fluxData.tsv` in the `full_ecModel` tutorial is `Std`, with `Ptot` 0.4228, the growth rate 0.1 and the glucose uptake -1.1. Its weight is `0`, so the tuning leaves it out, and the protein-constraint step of the tutorial reads it as the first condition (`condition=0` in Python, `'condition',1` in MATLAB).

## Missing files and values

| Missing | What the build does |
| --- | --- |
| complex data, because `complex.taxonomic_id` is not set or the Complex Portal holds no complex of the enzymes | the stoichiometry of `makeEcModel` (Python `make_ec_model`) stays: each subunit counts once, or as many times as the reaction has genes of its UniProt accession ([Add the stoichiometry of enzyme complexes](ecmodel-structure.md#add-the-stoichiometry-of-enzyme-complexes)) |
| `[kegg] id`, with no `data/kegg.tsv` in the project | `loadDatabases` (Python `load_kegg_tsv`) warns that no KEGG code is given and returns no KEGG data; the genes then match through `data/uniprot.tsv` alone ([Match genes to UniProt and KEGG](ecmodel-structure.md#match-genes-to-uniprot-and-kegg)) |
| a *k*{sub}`cat` for a reaction | the reaction gets the standard *k*{sub}`cat`, unless it is one of the reactions that get none ([Assign the *k*{sub}`cat` values](kcat-sources.md#assign-the-kcat-values)) |
| `gr_exp`, when the call gives no growth rate | `sensitivityTuning`, `sigmaFitter`, `flexibilizeEnzConcs` and `relaxEnzConcs` (Python `sensitivity_tuning`, `fit_sigma`, `flexibilize_enz_concs` and `relax_enz_concs`) raise the error `gr_exp is not set in model_adapter.toml` ([Model and protein pool](model-adapter-parameters.md#model-and-protein-pool)) |
| `p_tot`, `f` or `sigma` | the default 0.5 of `adapterParameters.tsv` is used ([Set the protein pool](protein-pool.md#the-three-parameters)) |

## Spontaneous reactions

The file that `[spontaneous] file` in `model_adapter.toml` names is a TSV with a header row. It lists reaction identifiers in the first column and, optionally, a second column in which `1` or `true` marks the spontaneous reactions. The path is relative to the project folder and the file name is free. See [Model adapter parameters](model-adapter-parameters.md#spontaneous-reactions).

## See also

- [Build an ecModel with the default settings](first-ecmodel.md), where a project is created.
- [*K*{sub}`cat` stages and ec.source](../gecko4-kcat-assignment.md), the order in which the *k*{sub}`cat` source files are used.
- [Compare an ecModel with measured conditions](experimental-data.md), how an ecModel is constrained and scored with the flux files.
