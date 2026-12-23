# GECKO

<div class="site-hero">
  <p class="site-tagline">Reconstruction, simulation and analysis of enzyme-constrained metabolic models (ecModels), available for MATLAB and Python.</p>
</div>

## Installation

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

GECKO 4 needs [RAVEN](https://raven-docs.readthedocs.io/en/latest/) 3.0.0b3 or later. Clone the latest release:

```bash
git clone --depth=1 https://github.com/CompMetEng/GECKO
```

Then run the installer in the GECKO folder in MATLAB:

```matlab
GECKOInstaller.install
```

The Add-Ons manager installs GECKO 3 and not the documented release.
:::
:::{tab-item} 🐍 Python
:sync: python

```bash
pip install "geckopy>=4.0.0b1"
```

The version specifier selects the GECKO 4 releases of geckopy, which are pre-releases, and the matching release of raven-toolbox. Without it, pip installs geckopy 2.0.2, the Python package of GECKO 2.
:::
::::

[Install and upgrade](installation/index.md) describes the requirements, the other installation methods, the checks and the solvers.

## Where to start

- New to ecModels: [What is an ecModel?](guide/introduction.md), then [Build an ecModel with the default settings](guide/first-ecmodel.md)
- You have an ecModel that somebody else built: [Load and simulate an ecModel](guide/basic-model-operations.md)
- Your ecModel grows too slowly: [Choose a *k*{sub}`cat` tuning](guide/kcat-tuning.md)
- Coming from GECKO 3: [GECKO 3 to GECKO 4](gecko3-to-gecko4.md) and [Find a function](find-a-function.md)
- Checking a value or a result: [Parameters of model_adapter.toml](guide/model-adapter-parameters.md), [*K*{sub}`cat` stages and ec.source](gecko4-kcat-assignment.md), [Differences between GECKO and geckopy](gecko-to-geckopy.md#differences-in-behaviour) and [Citations](references.md)

## All tasks

```{task-list} guide/index
```

## Help

- Ask a usage question: discussions of [GECKO (MATLAB)](https://github.com/CompMetEng/GECKO/discussions) and [geckopy (Python)](https://github.com/CompMetEng/geckopy/discussions)
- Report a bug or request a feature: issues of [GECKO (MATLAB)](https://github.com/CompMetEng/GECKO/issues) and [geckopy (Python)](https://github.com/CompMetEng/geckopy/issues)

```{toctree}
:hidden:

installation/index
guide/index
api/index
```
