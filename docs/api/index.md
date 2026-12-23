# Reference

The names of GECKO (MATLAB) and geckopy (Python): the functions, the files of a project, the parameters and the fields of an ecModel.

| Page | Content |
|---|---|
| [Find a function](../find-a-function.md) | Every function name with its counterpart in the other language, and the names of GECKO 3 that changed |
| [MATLAB functions](matlab/index.md) | The help of GECKO, one page per folder of `src` |
| [Python functions](python/index.md) | The help of geckopy, one page per package, with the same categories |
| [GECKO and geckopy](../gecko-to-geckopy.md) | What each toolbox has, and where the two give different results |
| [Project folder and data files](../guide/data-folder-files.md) | The layout of a project, and the content and columns of each file |
| [Parameters of model_adapter.toml](../guide/model-adapter-parameters.md) | Every parameter with its default |
| [*K*{sub}`cat` stages and ec.source](../gecko4-kcat-assignment.md) | The presets and their stages, and how to read where a *k*{sub}`cat` comes from |
| [ecModel YAML format](../guide/yaml-format.md) | The model file that both toolboxes read and write |

## Function pages

The help is generated from the source of each toolbox on the branch that this site tracks. Each page starts with a table of its functions. The entry of a function has its call, its summary, links and its help. The links lead to the counterpart in the other language, to the guide pages that use the function and to its source file.

## How the two compare

| | GECKO (MATLAB) | geckopy (Python) |
|---|---|---|
| Naming | `camelCase` (`makeEcModel`) | `snake_case` (`make_ec_model`) |
| Returns | multiple outputs `[a,b] = f(...)` | one return value; the model is often changed in place |
| Indexing | 1-based | 0-based |

A few pairs differ in what they return, see [Differences in behaviour](../gecko-to-geckopy.md#differences-in-behaviour).

```{toctree}
:hidden:
:caption: Functions

../find-a-function
MATLAB functions <matlab/index>
Python functions <python/index>
../gecko-to-geckopy
```

```{toctree}
:hidden:
:caption: Project and model files

../guide/data-folder-files
../guide/model-adapter-parameters
../gecko4-kcat-assignment
../guide/yaml-format
```
