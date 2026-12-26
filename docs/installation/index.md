# Install and upgrade

GECKO is available as a MATLAB toolbox and as the Python package geckopy. Both implement the same procedure and reconstruct, simulate and analyse the same ecModels (see [GECKO and geckopy](../gecko-to-geckopy.md)).

## Requirements

A computer running macOS, Windows or Linux, with an internet connection to reach [KEGG](https://www.genome.jp/kegg/), [UniProt](https://www.uniprot.org/), [PubChem](https://pubchem.ncbi.nlm.nih.gov/) and [GitHub](https://github.com/CompMetEng/GECKO/). Data from these sources can also be downloaded or reconstructed manually elsewhere; GECKO functions download them directly.

The starting point is a conventional constraint-based metabolic model, at genome scale or smaller, in SBML format (L3V1 with FBC version 2) or in YAML format. The procedure works on any valid model, whether or not it belongs to a model organism.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

- **MATLAB**. The test workflow of GECKO runs MATLAB R2024b; the repository states no minimum version
  ([MathWorks](https://mathworks.com/products/matlab.html)). No additional MathWorks toolboxes are required.
- **RAVEN toolbox** version 3.0.0 or later ([repository](https://github.com/CompMetEng/RAVEN)), which provides the reconstruction functions GECKO builds on, and some of the functions used to simulate and analyse ecModels. GECKO 4 does not support RAVEN 2.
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

Installation instructions are in the [RAVEN documentation](inv:raven:std:doc#installation/raven). The Add-On [`RAVEN Toolbox`](https://www.mathworks.com/matlabcentral/fileexchange/185617) installs RAVEN 3. The Add-On of [RAVEN 2](https://www.mathworks.com/matlabcentral/fileexchange/112330) is another entry, and GECKO 4 does not support RAVEN 2. Instructions for installing the solver Gurobi are in the same page, under the section "Solver".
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

**Add-Ons manager.** In MATLAB, open the **Home** tab, click **Add-Ons**, search for [`GECKO Toolbox`](https://www.mathworks.com/matlabcentral/fileexchange/185629), open its page and click **Add** or **Install**. The Add-On holds the BRENDA files, and MATLAB adds its folders to the path. GECKO 3 is [another entry](https://www.mathworks.com/matlabcentral/fileexchange/125960) with the same name, and MATLAB does not update it to GECKO 4. The Add-On of GECKO 3 is uninstalled first.

**Git clone.**

```bash
git clone --depth=1 https://github.com/CompMetEng/GECKO
```

The clone is the latest release, the `main` branch. `--branch develop` selects the development version, and `--branch <tag>` selects a release tag. The tags are on the [tags page](https://github.com/CompMetEng/GECKO/tags) of the repository.

**Full package.** `GECKO-<version>-full.zip` on the [releases page](https://github.com/CompMetEng/GECKO/releases) holds GECKO and the BRENDA files, which a clone downloads at first use. It is extracted to a location with read and write access.

After any of the three, run the installer. For a clone or an extracted package, navigate to the GECKO folder first; the installer then also adds the GECKO subfolders to the MATLAB path:

```matlab
cd('path/to/GECKO')
GECKOInstaller.install
```
:::
:::{tab-item} 🐍 Python
:sync: python

```bash
pip install geckopy
```

The command also installs raven-toolbox. A version of geckopy is pinned with `==` and the version number from the [PyPI release history](https://pypi.org/project/geckopy/):

```bash
pip install geckopy==<version>
```

For the development version, ahead of the latest PyPI release, install the `develop` branch from GitHub instead. The tags pages of [raven-toolbox](https://github.com/CompMetEng/raven-toolbox/tags) and [geckopy](https://github.com/CompMetEng/geckopy/tags) list the releases, and `@<tag>` in place of `@develop` selects one:

```bash
pip install \
    git+https://github.com/CompMetEng/raven-toolbox.git@develop \
    git+https://github.com/CompMetEng/geckopy.git@develop
```

`geckopy-<version>-full.zip` on the [releases page](https://github.com/CompMetEng/geckopy/releases) holds the package and the BRENDA files, which geckopy otherwise downloads at first use; its `README.txt` describes the installation. The Python dependencies are not included.

The extra `geckopy[tutorial]` adds matplotlib for the plots of the tutorial.

```bash
pip install "geckopy[tutorial]"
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

An Add-On is updated with **Check for Updates** in the Add-On Manager.

For a clone or an extracted package, run `GECKOInstaller.uninstall` first, which removes the GECKO folders from the MATLAB path, so that a later session does not warn about folders that no longer exist. Then update with `git pull` or extract the new package, and run `GECKOInstaller.install` again.

GECKO 3 is removed before GECKO 4 is installed, because the two have functions with the same names.
:::
:::{tab-item} 🐍 Python
:sync: python

```bash
pip install --upgrade geckopy
```
:::
::::

A GECKO 3 project is converted to GECKO 4 with the steps of [Upgrade a GECKO 3 project](../gecko3-upgrade-project.md).

## Remove

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

An Add-On is uninstalled in the Add-On Manager. For a clone or an extracted package, run:

```matlab
GECKOInstaller.uninstall
```

The command removes the GECKO folders from the MATLAB path. Then delete the GECKO folder.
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
