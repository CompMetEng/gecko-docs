# GECKO

<div class="site-hero">
  <p class="site-tagline">Reconstruction, simulation and analysis of enzyme-constrained metabolic models (ecModels), available for MATLAB and Python.</p>
</div>

## Installation

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

1. In MATLAB, open the **Home** tab and click **Add-Ons**. The Add-On Explorer opens.
2. Install the [`RAVEN Toolbox`](https://www.mathworks.com/matlabcentral/fileexchange/185617) (RAVEN 3) and the [`GECKO Toolbox`](https://www.mathworks.com/matlabcentral/fileexchange/185629) (GECKO 4): search for the name, open the page and click **Add** or **Install**.
3. In the MATLAB command window, run:

   ```matlab
   GECKOInstaller.install
   ```

`GECKOInstaller.install` tests RAVEN and the solvers, and prints the version of GECKO.
:::
:::{tab-item} 🐍 Python
:sync: python

```bash
pip install geckopy
```

The command also installs raven-toolbox, the Python counterpart of RAVEN.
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
