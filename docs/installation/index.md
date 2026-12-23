# Install and upgrade

GECKO is available as a MATLAB toolbox and as the Python package geckopy. Both implement the same procedure and reconstruct, simulate and analyse the same ecModels (see [GECKO and geckopy](../gecko-to-geckopy.md)). GECKO 4 and geckopy 4 are pre-releases.

## Requirements

A computer running macOS, Windows or Linux, with an internet connection to reach [KEGG](https://www.genome.jp/kegg/), [UniProt](https://www.uniprot.org/), [PubChem](https://pubchem.ncbi.nlm.nih.gov/) and [GitHub](https://github.com/CompMetEng/GECKO/). Data from these sources can also be downloaded or reconstructed manually elsewhere; GECKO functions download them directly.

The starting point is a conventional constraint-based metabolic model, at genome scale or smaller, in SBML format (L3V1 with FBC version 2) or in YAML format. The procedure works on any valid model, whether or not it belongs to a model organism.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

- **MATLAB**. The test workflow of GECKO runs MATLAB R2024b; the repository states no minimum version
  ([MathWorks](https://mathworks.com/products/matlab.html)). No additional MathWorks toolboxes are required.
- **RAVEN toolbox** version 3.0.0b3 or later ([repository](https://github.com/CompMetEng/RAVEN)), which provides the reconstruction functions GECKO builds on, and some of the functions used to simulate and analyse ecModels. GECKO 4 does not support RAVEN 2.
:::
:::{tab-item} 🐍 Python
:sync: python

- **Python** 3.11 or above.
- **geckopy** ([repository](https://github.com/CompMetEng/geckopy)), built on [cobrapy](https://github.com/opencobra/cobrapy) for the constraint-based modelling layer and [raven-toolbox](https://github.com/CompMetEng/raven-toolbox) (the Python port of RAVEN) for model-manipulation primitives and ecModel YAML input and output. Installing geckopy installs both dependencies.
:::
::::

Both toolboxes also need a linear-programming solver (see [Solver](#solver)). Predicted *k*{sub}`cat` values come from the hosted [OpenKineticsPredictor](#openkineticspredictor) service.

## Install

### RAVEN toolbox

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

Installation instructions are in the [RAVEN documentation](inv:raven:std:doc#installation/raven): the repository is downloaded with `git clone` or as a ZIP archive from GitHub. The MATLAB Add-On installs RAVEN 2, which GECKO 4 does not support. Instructions for installing the solver Gurobi are in the same page, under the section "Solver".
:::
:::{tab-item} 🐍 Python
:sync: python

raven-toolbox is a dependency of geckopy and is installed with it (see [GECKO and geckopy](#install-gecko-geckopy)); it has no separate installation step.
:::
::::

(install-gecko-geckopy)=
### GECKO and geckopy

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

GECKO 4 is a pre-release. It is installed with `git` or from a ZIP archive of a release tag:

```bash
git clone --depth=1 https://github.com/CompMetEng/GECKO
```

The clone is the latest release, the `main` branch. `--branch develop` selects the development version, and `--branch <tag>` selects a release tag. The tags and their ZIP archives are on the [tags page](https://github.com/CompMetEng/GECKO/tags) of the repository; a ZIP archive is extracted to a location with read and write access.

The [MATLAB Add-On](https://mathworks.com/help/matlab/matlab_env/get-add-ons.html) (Home → Add-Ons → Get Add-Ons → search "GECKO Toolbox") installs a GitHub release; the latest, v3.2.5, is GECKO 3 (see [GECKO 3 to GECKO 4](../gecko3-to-gecko4.md#staying-on-gecko-3)).

After cloning or extracting, navigate to the GECKO folder in MATLAB and install it, which adds the GECKO subfolders to the MATLAB path:

```matlab
cd('path/to/GECKO')
GECKOInstaller.install
```
:::
:::{tab-item} 🐍 Python
:sync: python

The GECKO 4 releases of geckopy are pre-releases on PyPI. The version specifier in the command selects them, together with the matching release of raven-toolbox. Without it, pip installs geckopy 2.0.2, the Python package of GECKO 2:

```bash
pip install "geckopy>=4.0.0b1"
```

The option `--pre` is not needed, and it also installs pre-releases of other dependencies, for example numpy and scipy. A version of geckopy is pinned with `==` and the version number from the [PyPI release history](https://pypi.org/project/geckopy/):

```bash
pip install geckopy==<version>
```

For the development version, ahead of the latest PyPI release, install the `develop` branch from GitHub instead. The tags pages of [raven-toolbox](https://github.com/CompMetEng/raven-toolbox/tags) and [geckopy](https://github.com/CompMetEng/geckopy/tags) list the releases, and `@<tag>` in place of `@develop` selects one:

```bash
pip install \
    git+https://github.com/CompMetEng/raven-toolbox.git@develop \
    git+https://github.com/CompMetEng/geckopy.git@develop
```

The extra `geckopy[tutorial]` adds matplotlib for the plots of the tutorial.

```bash
pip install "geckopy[tutorial]>=4.0.0b1"
```

geckopy installs the command-line tool `geckopy` with the subcommands `init` (new ecModel project), `upgrade` (GECKO 3 project to the GECKO 4 layout), `brenda-refresh`, `uniprot-download`, `kegg-download` and `adapter` (`adapter show` prints the parameters of a project).
:::
::::

## Verify

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

`GECKOInstaller.install` stops with an error when RAVEN 3 is not on the MATLAB path. It runs `checkRaven`, which downloads the binaries of RAVEN that are missing and tests the import of models and the solvers. `checkRaven` can be run again at any time.

`GECKOInstaller.install` prints the version of a GECKO release. For a clone of the `develop` branch it prints `unknown version`, and `git log -1` shows the commit.
:::
:::{tab-item} 🐍 Python
:sync: python

```bash
python -c "from importlib.metadata import version; print(version('geckopy'))"
```
:::
::::

## Upgrade

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

Upgrading with any install method: run `GECKOInstaller.uninstall` first, regardless of how GECKO was installed: it clears the old GECKO folder from the MATLAB path so a later session does not warn about paths that no longer exist. Then update (the Add-On manager's Check for Updates, a fresh ZIP extract, or `git pull`) and run `GECKOInstaller.install` again.
:::
:::{tab-item} 🐍 Python
:sync: python

```bash
pip install --upgrade "geckopy>=4.0.0b1"
```
:::
::::

A GECKO 3 project is converted to GECKO 4 with the steps of [Upgrade a GECKO 3 project](../gecko3-upgrade-project.md).

## Remove

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
GECKOInstaller.uninstall
```

The command removes the GECKO folders from the MATLAB path. Then delete the GECKO folder, or remove the Add-On in the Add-On Manager.
:::
:::{tab-item} 🐍 Python
:sync: python

```bash
pip uninstall geckopy raven-toolbox
```
:::
::::

## Solver

| Solver | Licence | Good for |
|---|---|---|
| Gurobi | Free academic | Genome-scale models and large ecModels (recommended) |
| HiGHS | Open source | The default of both toolboxes when Gurobi does not work |
| SCIP | Open source | In MATLAB, an alternative to HiGHS (`setRavenSolver('scip')`) |

MATLAB reaches the solvers through RAVEN, Python through cobrapy. In MATLAB, `checkRaven` stores Gurobi as the solver when it works and HiGHS otherwise, unless another solver that works was stored before. `setRavenSolver('gurobi')` selects Gurobi. In Python, geckopy uses Gurobi when it is installed with a valid licence and HiGHS otherwise. The [RAVEN documentation](inv:raven:std:doc#installation/index) describes the solvers and their installation.

The releases RAVEN 3.0.0b3 and geckopy 4.0.0b3 use GLPK when Gurobi does not work. In Python, `cobra.Configuration().solver = "scipy"` then selects HiGHS. RAVEN 3.0.0b3 does not support HiGHS, and it provides the SCIP interface for Windows only.

:::{admonition} Avoid GLPK
:class: tip

GLPK can fail or give wrong results on a genome-scale ecModel. It is also many times slower than Gurobi, which lengthens the flux variability analysis and the *k*{sub}`cat` tuning. The functions for these two tasks give a warning when they run on GLPK.
:::

## OpenKineticsPredictor

`kcatsFromOKP` (Python: `kcats_from_okp`) and `kcatsFromDLKcat` (Python: `kcats_from_dlkcat`) predict *k*{sub}`cat` values with the hosted [OpenKineticsPredictor](https://predictor.openkinetics.org/) service. The service needs an API key, which GECKO reads from the environment variable `OKP_API_KEY` or from `data/okpApiKey.txt` in the project folder. A project made with `createGECKOproject` (Python: `geckopy init`) has a `.gitignore` that keeps that file out of git. [Choose the *k*{sub}`cat` sources](../guide/kcat-sources.md) describes the method and the job.

:::{admonition} DLKcat on the local computer
:class: note

`kcatsFromDLKcat(ecModel, 'via', 'docker')` (Python: `kcats_from_dlkcat(ec_model, via="docker")`) runs DLKcat on the local computer in a Docker container from the image `ghcr.io/sysbiochalmers/dlkcat-gecko:0.1`. This is the older method; it needs [Docker](https://docs.docker.com/get-started/get-docker/) and no API key.
:::

## Tutorial code

The `full_ecModel` tutorial builds and analyses an ecModel of *Saccharomyces cerevisiae* in both languages. The *k*{sub}`cat` sources and the protein pool differ between the two. In MATLAB, the tutorial uses the default *k*{sub}`cat` preset, calculates $f$ from PAXdb data and fits $\sigma$. In Python, it uses BRENDA and DLKcat values, takes $f$ from `model_adapter.toml` and does not fit $\sigma$.

:::{difference} the `light_ecModel` tutorials start from different models
In MATLAB, the tutorial builds the light ecModel from Human-GEM. In Python, it builds the light ecModel from a demo model with 5 reactions.
:::

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

In `GECKO/tutorials`:

- `full_ecModel/protocol.m` reconstructs and analyses the tutorial ecModel.
- `light_ecModel/protocol.m` builds a light ecModel of the generic human-GEM.
:::
:::{tab-item} 🐍 Python
:sync: python

The pip package does not contain the tutorials. They are in the folder `tutorials` of the [geckopy repository](https://github.com/CompMetEng/geckopy/tree/main/tutorials):

- `full_ecModel/protocol.py` covers the full pipeline, from the reconstruction to the analysis of the tutorial ecModel.
- `light_ecModel/protocol.py` builds a light ecModel from a small 5-reaction demo model (`geckopy/examples/ecTestGEM`) without external data.
:::
::::

The ecModels that the tutorials generate are for use within the tutorials; they may need additional curation before other use.

```{toctree}
:hidden:

../gecko3-to-gecko4
../gecko3-upgrade-project
```
