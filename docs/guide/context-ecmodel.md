# Make a context-specific ecModel

<!-- run-examples: skip-file -->

A context-specific GEM describes the metabolism of one tissue, cell line or strain. It is made from a generic GEM with a method such as ftINIT (`ftINIT` in RAVEN, `ftinit` in raven-toolbox). `getSubsetEcModel` (Python `get_subset_ec_model`) trims a generic ecModel to the reactions and genes of a context-specific GEM, and `setProtPoolSize` (Python `set_prot_pool_size`) sets the protein pool of the context.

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
  PV(["Start: a generic ecModel without proteomics constraints"]):::ctx
  OR{"Order"}
  BE(["Build an ecModel<br/>with the context-specific GEM"]):::ctx
  GS["getSubsetEcModel<br/>with the context-specific GEM"]
  SP["setProtPoolSize<br/>protein content of the context"]:::opt
  PV --> OR
  OR -->|context-specific GEM first| BE
  OR -->|generic ecModel first| GS --> SP
  NX(["Next: Constrain enzymes with proteomics of the context (optional)"]):::ctx
  GS --> NX
  SP --> NX
  click PV href "first-ecmodel.html"
  click BE href "first-ecmodel.html"
  click NX href "proteomics.html"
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
  PV(["Start: a generic ecModel without proteomics constraints"]):::ctx
  OR{"Order"}
  BE(["Build an ecModel<br/>with the context-specific GEM"]):::ctx
  GS["get_subset_ec_model<br/>with the context-specific GEM"]
  SP["set_prot_pool_size<br/>protein content of the context"]:::opt
  PV --> OR
  OR -->|context-specific GEM first| BE
  OR -->|generic ecModel first| GS --> SP
  NX(["Next: Constrain enzymes with proteomics of the context (optional)"]):::ctx
  GS --> NX
  SP --> NX
  click PV href "first-ecmodel.html"
  click BE href "first-ecmodel.html"
  click NX href "proteomics.html"
```
:::
::::
:::::

## Functions

| MATLAB | Python | Note |
| --- | --- | --- |
| `getSubsetEcModel` | `get_subset_ec_model` | trim a generic ecModel to the reactions and genes of a context-specific GEM |
| `setProtPoolSize` | `set_prot_pool_size` | set the upper bound of the protein pool exchange |

## Setup

The examples use the generic ecModel and the model adapter parameters `params`, loaded as in the setup of [Analyse an ecModel](analysis.md#setup). The other names in the examples are placeholders for values of the project:

| MATLAB | Python | Value |
| --- | --- | --- |
| `contextGEM` | `context_gem` | a context-specific GEM, made from the same GEM (and the same version) as the ecModel |
| `PtotContext` | `p_tot_context` | total protein content of the context, in g/gDCW |

## Choose the order

There are two ways to get an ecModel of a context:

| Order | What it needs | Result |
| --- | --- | --- |
| make the context-specific GEM, then build an ecModel from it | the full ecModel workflow per context | each context has its own *k*{sub}`cat` assignment |
| build one generic ecModel, then trim it with `getSubsetEcModel` / `get_subset_ec_model` | the generic ecModel and the context-specific GEM | all contexts have the *k*{sub}`cat` values of the generic ecModel |

The second way builds the enzyme data once, which saves time when many contexts are made from one generic model, and gives all contexts the same *k*{sub}`cat` values. The first way fits when a context has its own data to tune the *k*{sub}`cat` values against.

## Build from the context-specific GEM

On this way, the context-specific GEM is the GEM of a project, and every step of [Build an ecModel](first-ecmodel.md) runs for each context. Compared with the trimmed generic ecModel:

- The *k*{sub}`cat` assignment and the *k*{sub}`cat` tuning run on the reactions of the context. A *k*{sub}`cat` tuning fits the *k*{sub}`cat` values to the growth rate or the data of that context, so a *k*{sub}`cat` can differ between contexts.
- Ptot, f and sigma in `model_adapter.toml` are the values of the context (see [Set the protein pool](protein-pool.md)).
- Each context is its own build, so the time of a build is spent once per context. A project folder with its own `model_adapter.toml` per context keeps the values of each context apart.

## Trim the generic ecModel

`getSubsetEcModel` (Python `get_subset_ec_model`) removes the genes that the context-specific GEM does not have, with the enzymes and reactions that depend on them, and then the reactions whose identifier (without `_REV` and `_EXP_<n>`) is not in the context-specific GEM. An enzyme that several genes code for stays, with the remaining genes, until all its genes are removed. In a light ecModel, the row of `ec.rxns` of an isozyme that needs a removed gene is removed. The `usage_prot_*` reactions of the remaining enzymes and `prot_pool_exchange` are kept, with their bounds. Both models must come from the same GEM: a reaction of the context-specific GEM that the ecModel does not have raises an error. The function warns when a `usage_prot_*` reaction of the generic ecModel has an upper bound other than 1000, because enzyme concentrations of the generic model may not apply to the context.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
ecContext = getSubsetEcModel(ecModel, contextGEM);
ecContext = setProtPoolSize(ecContext, PtotContext);
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import get_subset_ec_model, set_prot_pool_size

ec_context = get_subset_ec_model(ec_model, context_gem)
set_prot_pool_size(ec_context, p_tot=p_tot_context)
```

`get_subset_ec_model` returns a new `EcModel`; `ec_model` is not changed.
:::
::::

The upper bound of `prot_pool_exchange` is copied from the generic ecModel. Call `setProtPoolSize` (Python `set_prot_pool_size`) with the total protein content of the context when it is different ([Set the protein pool](protein-pool.md)). Without the values `f` and `sigma`, `setProtPoolSize` (Python `set_prot_pool_size`) reads them from the model adapter. The value of `f` depends on the enzymes of the ecModel, so calculate it again for the trimmed ecModel with `calculateFfactor` (Python `calculate_f_factor`) when proteomics data are available, and give it to `setProtPoolSize` ([Set the protein pool for the condition](proteomics.md#set-the-protein-pool-for-the-condition)).

The reaction bounds are also those of the generic ecModel. The bounds of the context-specific GEM, such as its medium, are not transferred; set them on the trimmed ecModel.

## Troubleshooting

| Problem | Possible reason | Solution |
| --- | --- | --- |
| `getSubsetEcModel` (Python: `get_subset_ec_model`) raises an error that lists reactions | the context-specific GEM was made from another GEM or another version of it | Make the context-specific GEM from the GEM of the ecModel |
| Warning that the ecModel is constrained by protein concentrations | the generic ecModel has measured enzyme concentrations as usage bounds | Trim an ecModel without proteomics constraints, and add the proteomics data of the context afterwards ([Constrain enzymes with proteomics](proteomics.md)) |

## See also

- [Analyse an ecModel](analysis.md): the analyses to run on the context-specific ecModel, and the shared setup.
- [Set the protein pool](protein-pool.md): `Ptot`, `f` and `sigma` of the protein pool.
- [API reference](../api/index.md) and [MATLAB vs Python](../matlab-vs-python.md): the signature of each function in the table.
