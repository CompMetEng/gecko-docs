# API reference

The help of every function of GECKO (MATLAB) and geckopy (Python), generated from the source of each toolbox on the branch that this site tracks.

| Page | Content |
|---|---|
| [Find a function](../find-a-function.md) | Every function name with its counterpart in the other language, and the names of GECKO 3 that changed |
| [MATLAB API (GECKO)](matlab/index.md) | One page per folder of `src`, such as the *k*{sub}`cat` sources, the *k*{sub}`cat` tuning and the protein limits |
| [Python API (geckopy)](python/index.md) | One page per package, with the same categories |

Each page of the two APIs starts with a table of its functions. The entry of a function has its call, its summary, links and its help. The links lead to the counterpart in the other language, to the guide pages that use the function and to its source file.

## How the two compare

| | GECKO (MATLAB) | geckopy (Python) |
|---|---|---|
| Naming | `camelCase` (`makeEcModel`) | `snake_case` (`make_ec_model`) |
| Returns | multiple outputs `[a,b] = f(...)` | one return value; the model is often changed in place |
| Indexing | 1-based | 0-based |

A few pairs differ in what they return, see [Differences in behaviour](../gecko-to-geckopy.md#differences-in-behaviour).

```{toctree}
:hidden:

../find-a-function
matlab/index
python/index
```
