# Guide

The guide has two parts. The groups *Build an ecModel, step by step* and *Tune when growth is too low* are one path: the pages are in the order of the work, and each step has a default. The pages of the other groups start from a finished ecModel, also one that somebody else built; [Load and simulate an ecModel](basic-model-operations.md) is the first of them. [About the examples](#about-the-examples) describes which examples are run again on every change.

## Pages

### Foundations

- [What is an ecModel?](introduction.md): the enzyme constraint, the protein pool, and what they add to a conventional GEM.
- [Load and simulate an ecModel](basic-model-operations.md): bounds, objectives, flux balance analysis, flux inspection and export.

### Build an ecModel, step by step

1. [Build an ecModel with the default settings](first-ecmodel.md): all steps once, from a new project to a saved ecModel.
2. [The workflow as a diagram](workflow.md): the order of the pages, the optional paths and the functions of each page.
3. [Choose the ecModel structure](ecmodel-structure.md): full or light ecModel, matching of genes to UniProt and KEGG, enzyme complexes.
4. [Choose the *k*{sub}`cat` sources](kcat-sources.md): the preset that selects the *k*{sub}`cat` values, isozymes, and reactions without a *k*{sub}`cat`.
5. [Set custom *k*{sub}`cat` values](custom-kcats.md): curated *k*{sub}`cat` values that take precedence over the other sources.
6. [Set the protein pool](protein-pool.md): the total protein content, the enzyme fraction $f$ and the saturation factor $\sigma$.

### Tune when growth is too low

7. [Choose a *k*{sub}`cat` tuning](kcat-tuning.md): `sensitivityTuning` or evotune, and the check of a tuned *k*{sub}`cat`.
8. [Tune *k*{sub}`cat` values with sensitivityTuning](standard-tuning.md): the tuning to one maximum growth rate, and the fit of $\sigma$ after it.
9. [Tune *k*{sub}`cat` values with evotune](evotune.md): the tuning to measured growth rates and exchange fluxes.
10. [Look up the *k*{sub}`cat` of a reaction](kcat-evidence.md): the *k*{sub}`cat` of every source file next to the value in the ecModel, and predictions for a few reactions.

### Adapt to a condition, tissue or strain

- [Compare an ecModel with measured conditions](experimental-data.md): growth rates and exchange fluxes that constrain and test an ecModel.
- [Constrain enzymes with proteomics](proteomics.md): measured enzyme concentrations as bounds.
- [Relax proteomics constraints](relaxing-proteomics.md): when the measured concentrations do not allow the growth rate.
- [Make a context-specific ecModel](context-ecmodel.md): an ecModel of a tissue, cell line or strain, trimmed from a generic ecModel.

### Use the ecModel

- [Objectives, flux ranges and sampling](analysis.md): the objective, flux variability, sampling, and the mapping of fluxes to the conventional GEM.
- [Enzyme usage and bottlenecks](enzyme-usage.md): which enzymes a solution uses and which enzymes limit the objective.
- [Find engineering targets](engineering-targets.md): the reactions and genes to change for the production of a compound.

## About the examples

(executed-examples)=
A workflow runs the examples of five pages after each change of a page and once a week, with the latest development versions of GECKO, geckopy and RAVEN, MATLAB and Python separately ([Guide examples](https://github.com/CompMetEng/gecko-docs/actions/workflows/examples.yml)): [Load and simulate an ecModel](basic-model-operations.md), [Objectives, flux ranges and sampling](analysis.md), [Enzyme usage and bottlenecks](enzyme-usage.md), [Find engineering targets](engineering-targets.md) and [Compare an ecModel with measured conditions](experimental-data.md). A run fails when a block raises an error or prints another output than the page. The blocks of a page run in order in one session, so a page is read from its Setup section.

These pages load the tuned ecModel of the `full_ecModel` tutorial, its conventional GEM and its flux data from the folder [`docs/data/ecMyModel`](https://github.com/CompMetEng/gecko-docs/tree/develop/docs/data/ecMyModel). The workflow solves with HiGHS, the solver that both toolboxes select without Gurobi, and Gurobi gives the same numbers to the digits shown. In an output, `...` stands for digits or lines that depend on the solver or the computer. Four analyses on these pages are not run, because they take long: the flux variability analysis, the sampling, the control coefficients and, in MATLAB, `ecFSEOF`.

The other pages are not run. They need the database files of the tutorial, a tuning of up to several hours, or files that the tutorial does not have. Their output is from one run with the tutorial project and Gurobi.

## Notes

:::{admonition} MATLAB and Python
:class: note
The task pages have MATLAB examples for GECKO, which is built on RAVEN, and Python examples for geckopy, which is built on cobrapy. The switch in the header shows one language or both. Function names differ in case (`camelCase` and `snake_case`), and some differ in the word as well; [Find a function](../find-a-function.md) lists the name of each function in both languages, and the [API reference](../api/index.md) lists the signatures.

The text of a page is the same for both languages. Where it refers to the enzyme data of a model, `ec.kcat` stands for `ecModel.ec.kcat` in MATLAB and `ec_model.ec.kcat` in Python. The field names are identical in both languages except `ec.rxnEnzMat` (Python: `ec.rxn_enz_mat`) and `ec.geckoLight` (Python: `ec.gecko_light`).
:::

```{toctree}
:hidden:
:caption: Foundations

introduction
basic-model-operations
```

```{toctree}
:hidden:
:caption: Build an ecModel, step by step

first-ecmodel
workflow
ecmodel-structure
kcat-sources
custom-kcats
protein-pool
```

```{toctree}
:hidden:
:caption: Tune when growth is too low

kcat-tuning
standard-tuning
evotune
kcat-evidence
```

```{toctree}
:hidden:
:caption: Adapt to a condition, tissue or strain

experimental-data
proteomics
relaxing-proteomics
context-ecmodel
```

```{toctree}
:hidden:
:caption: Use the ecModel

analysis
enzyme-usage
engineering-targets
```
