# API reference

GECKO ships as two implementations that build the **same** enzyme-constrained
metabolic models with the same algorithms:

- **GECKO**: the **MATLAB** toolbox, built on RAVEN.
  Functions use `camelCase` names.
- **geckopy**: the **Python** implementation, built on cobrapy. Functions use
  `snake_case` names.

The function help on these pages is extracted directly from the source of each
toolbox on the branch tracked by this site, so it stays in sync with the code.

## How these pages are organised

The reference is split into **two parallel trees**, one per language, each
organised by the toolbox's own module layout and each function shown with its
full help text:

- **MATLAB API (GECKO)**: one page per `src` category (`Build & edit ecModel`,
  `Gather kcats`, `Limit proteins`, …).
- **Python API (geckopy)**: one page per package, mirroring the same
  categories.
- **[MATLAB vs Python](../matlab-vs-python.md)**: a third page pairing every
  function that exists in both, generated at build time from both toolboxes'
  sources.

Every page opens with a *Functions* table you can scan, followed by the full
help for each function.

To move between the two implementations, use the
**[MATLAB vs Python](../matlab-vs-python.md)** table, which pairs every
function that exists in both (`camelCase` ↔ `snake_case`) and links to both
references.

## How the two compare

GECKO and geckopy build the same models with the same algorithms, and the two
implementations are developed together. Most GECKO functions have a counterpart
in geckopy. The [MATLAB vs Python](../matlab-vs-python.md) page lists the
counterpart, the reason why there is none, or the function as not yet mapped.
It does not list the functions that only geckopy has; those are in the Python
API pages. A few pairs differ in what they return, as
described in [Differences in behaviour](../gecko-to-geckopy.md#differences-in-behaviour).
The two implementations also differ in calling convention:

| | GECKO (MATLAB) | geckopy (Python) |
|---|---|---|
| Naming | `camelCase` (`makeEcModel`) | `snake_case` (`make_ec_model`) |
| Returns | multiple outputs `[a,b] = f(...)` | one return value; the model is often mutated in place |
| Indexing | 1-based | 0-based |
| Missing data | often a silent default | usually raises |

Use the navigation to browse either tree, or start from the
[MATLAB vs Python](../matlab-vs-python.md) table.

```{toctree}
:hidden:

matlab/index
python/index
../matlab-vs-python
```
