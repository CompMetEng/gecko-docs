# Tune *k*{sub}`cat` values with sensitivityTuning

<!-- run-examples: skip-file -->

`sensitivityTuning` (Python `sensitivity_tuning`) raises the *k*{sub}`cat` values that limit growth, one at a time, until the ecModel reaches one target growth rate, the maximum growth rate of the organism. When the growth rate then ends above the target, `sigmaFitter` (Python `fit_sigma`) lowers the saturation factor $\sigma$ of the protein pool to match it. The result is a tuned ecModel and a list of the changed *k*{sub}`cat` values. [Choose a *k*{sub}`cat` tuning](kcat-tuning.md) compares this tuning with evotune, and describes how to check a tuned *k*{sub}`cat` against its source.

:::{div} page-place

Needs
: an ecModel with a protein pool ([Set the protein pool](protein-pool.md)) and the maximum growth rate of the organism, `gr_exp`.

Default
: steps that multiply one *k*{sub}`cat` by 10, until the ecModel reaches `gr_exp`.

Next
: [Check a tuned *k*{sub}`cat` against its source](kcat-tuning.md#check-a-tuned-kcat-against-its-source), then [Constrain enzymes with proteomics](proteomics.md) or [Objectives, flux ranges and sampling](analysis.md).

:::

## Functions

| MATLAB | Python | Note |
| --- | --- | --- |
| `sensitivityTuning` | `sensitivity_tuning` | raises the *k*{sub}`cat` that limits growth most, one at a time, until the model reaches a growth rate |
| `sigmaFitter` | `fit_sigma` | fits $\sigma$ so that the model reaches the target growth rate, and sets the protein pool with it; after the tuning, it lowers $\sigma$ when the growth rate is above the target |

## Setup

The examples need an ecModel with assigned *k*{sub}`cat` values (`assignKcats`, see [Choose the *k*{sub}`cat` sources](kcat-sources.md)) and a set protein pool (`setProtPoolSize`, see [Set the protein pool](protein-pool.md)), in the variable `ecModel` (MATLAB) or `ec_model` (Python). The model adapter of the project defines `bio_rxn` and `gR_exp` (Python `gr_exp`); in MATLAB it is the default adapter (`ModelAdapterManager.setDefault`), and in Python it is attached to the model by `load_ec_model(adapter=...)`. The uptake of the carbon source is unconstrained.

## Run sensitivityTuning

`sensitivityTuning` reads the target growth rate and the biomass reaction from the model adapter, and sets growth as the objective. The protein pool must already be set (`setProtPoolSize`, see [Set the protein pool](protein-pool.md)), and the uptake of the carbon source unconstrained. The output on this page is from one run with Gurobi and is [not checked automatically](index.md#executed-examples).

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
[ecModel, tunedKcats] = sensitivityTuning(ecModel);
head(struct2table(rmfield(tunedKcats, 'flags')), 5)
```

The output in the `full_ecModel` tutorial has one line for each iteration (`...` stands for iterations 4 to 24), the tuned *k*{sub}`cat` values that are far above every known value, and the first five tuned reactions:

```text
Iteration 1: Growth: 0.1156
Iteration 2: Growth: 0.14016
Iteration 3: Growth: 0.17473
...
Iteration 25: Growth: 0.41199
2 of 22 tuned kcats are more than 10 times the highest kcat of any source or of 
the BRENDA measurements of their EC number, and need a closer look:
  r_1166_EXP_9: tuned 565, highest known 5.32 (106-fold)
  r_1194: tuned 18.7, highest known 1.79 (10.4-fold)
          rxns                        rxnNames                       enzymes         oldKcat    newKcat      source
    ________________    ____________________________________    _________________    _______    _______    ___________
    {'r_0005_EXP_3'}    {'1,3-beta-glucan synthase'        }    {'Q04952;P06780'}     3.3451    33.451     {'ec_tree'}
    {'r_0109'      }    {'acetyl-CoA carboxylase, reaction'}    {'P48445;Q00955'}    0.55125    55.125     {'ec_tree'}
    {'r_0157'      }    {'alanyl-tRNA synthetase'          }    {'P40825'       }    0.54102    5.4102     {'ec_tree'}
    {'r_0209'      }    {'arginyl-tRNA synthetase'         }    {'Q05506'       }    0.39054    3.9054     {'ec_tree'}
    {'r_0220'      }    {'Aspartyl-tRNA synthetase'        }    {'P04802'       }     0.2657     2.657     {'ec_tree'}
```

The options are name-value pairs (`sensitivityTuning(ecModel, 'foldChange', 5)`) or positional in the order `desiredGrowthRate, modelAdapter, foldChange, protToIgnore, verbose`.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
import logging

import pandas as pd
from geckopy import sensitivity_tuning

logging.basicConfig(level=logging.INFO)  # shows the growth rate of each iteration

tuned = sensitivity_tuning(ec_model)
pd.DataFrame({"rxn": tuned.rxns, "enzymes": tuned.enzymes,
              "old_kcat": tuned.old_kcat, "new_kcat": tuned.new_kcat,
              "source": tuned.source}).head(5)
```

The output in the `full_ecModel` tutorial has one line for each iteration (`...` stands for iterations 4 to 24), the tuned *k*{sub}`cat` values that are far above every known value, and the first five tuned reactions:

```text
INFO:geckopy.kcat_tuning.sensitivity_tuning:sensitivity_tuning: iteration 1, growth = 0.115604
INFO:geckopy.kcat_tuning.sensitivity_tuning:sensitivity_tuning: iteration 2, growth = 0.140157
INFO:geckopy.kcat_tuning.sensitivity_tuning:sensitivity_tuning: iteration 3, growth = 0.174728
...
INFO:geckopy.kcat_tuning.sensitivity_tuning:sensitivity_tuning: iteration 25, growth = 0.411992
WARNING:geckopy.kcat_tuning.sensitivity_tuning:2 of 22 tuned kcats are more than 10 times the highest kcat of any source or of the BRENDA measurements of their EC number, and need a closer look:
  r_1166_EXP_9: tuned 565, highest known 5.32 (106-fold)
  r_1194: tuned 18.7, highest known 1.79 (10.4-fold)
            rxn        enzymes  old_kcat   new_kcat   source
0  r_0005_EXP_3  Q04952;P06780  3.345061  33.450611  ec_tree
1        r_0109  P48445;Q00955  0.551250  55.124986  ec_tree
2        r_0157         P40825  0.541024   5.410244  ec_tree
3        r_0209         Q05506  0.390542   3.905418  ec_tree
4        r_0220         P04802  0.265703   2.657027  ec_tree
```

`sensitivity_tuning` changes `ec_model` in place and returns a `TunedKcatsResult`. It reads the target growth rate from `ec_model.adapter`. The options are keyword arguments.
:::
::::

| MATLAB | Python | Default | Meaning |
| --- | --- | --- | --- |
| `desiredGrowthRate` | `desired_growth_rate` | `gR_exp` of the model adapter (Python `gr_exp`) | growth rate at which the tuning stops |
| `foldChange` | `fold_change` | `10` | factor by which a selected *k*{sub}`cat` is multiplied |
| `protToIgnore` | `prot_to_ignore` | none | UniProt IDs of enzymes that are never selected |
| `condition` | `condition` | none | tunes to the growth rate of one row of `fluxData.tsv`, with its measured exchange fluxes as upper bounds; without it, the maximum growth rate is the target |
| `zeroFlux` | `zero_flux` | none | reactions that carry no flux during the tuning, for example `r_1761` for no ethanol production |
| `maxFlux` | `max_flux` | none | upper bounds of fluxes during the tuning |
| `flag`, `flagFold` | `flag`, `flag_fold` | `true`, `10` | reports the tuned *k*{sub}`cat` values that are more than `flagFold` (Python `flag_fold`) times the highest known *k*{sub}`cat` of the reaction, and returns the comparison in `flags` |
| `evidence` | `evidence` | `false` | adds the *k*{sub}`cat` of every source for the tuned reactions ([Look up the *k*{sub}`cat` of a reaction](kcat-evidence.md)) |
| `verbose` | `verbose` | `true` | prints (Python: logs at `INFO`) the growth rate of each iteration |
| `modelAdapter` | | default model adapter | model adapter with the parameters; Python reads `ec_model.adapter` |
| | `max_iterations` | none | maximum number of iterations; MATLAB has no maximum |
| | `bio_rxn` | `bio_rxn` of the model adapter | biomass reaction that is set as the objective |

The output (`tunedKcats`, Python `TunedKcatsResult`) has one entry per tuned reaction: `rxns`, `rxnNames` (Python `rxn_names`), `enzymes` (joined by `;`), `oldKcat` and `newKcat` (Python `old_kcat`, `new_kcat`), and `source`, the *k*{sub}`cat` source before tuning. `ec.source` of a tuned reaction keeps its origin and detail and gets the tuning status, for example `brenda (wc=0, origin=1) | tuned=sensitivity (prior=0.05)`, where the prior is the *k*{sub}`cat` before the first tuning (see [Provenance of a *k*{sub}`cat`](../gecko4-kcat-assignment.md#provenance-of-a-kcat)). A reaction that an earlier run already tuned keeps the prior of that run. In a light ecModel, every ec row of the tuned reaction gets the status. `ec.notes` does not change. In Python, `tuned.corrections()` returns the changes as a list of `Correction` rows, ordered by fold change.

When two enzymes, or two reactions of the selected enzyme, have equal values (within a relative $10^{-9}$), the one that is first in the model is selected, so MATLAB and Python select the same *k*{sub}`cat` values.

## Lower sigma after the tuning

`sensitivityTuning` multiplies a *k*{sub}`cat` by `foldChange` in each step, so the growth rate after tuning is often above the target. This tuning only raises *k*{sub}`cat` values, so it cannot correct this; `sigmaFitter` (Python `fit_sigma`) then selects a $\sigma$ lower than the adapter value at which the growth rate matches the target, and sets the protein pool with that value. Fit $\sigma$ only when the growth rate is above the target: when the tuning stopped below the target (see [Troubleshooting](#troubleshooting)), `sigmaFitter` would raise $\sigma$ and make the pool compensate for *k*{sub}`cat` values that are too low ([Sigma and *k*{sub}`cat` tuning](protein-pool.md#sigma-and-kcat-tuning)).

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
params = ModelAdapterManager.getDefault().getParameters();
[ecModel, tunedKcats] = sensitivityTuning(ecModel);
ecModel = setParam(ecModel, 'obj', params.bioRxn, 1);
sol = solveLP(ecModel);
if sol.x(strcmp(ecModel.rxns, params.bioRxn)) > params.gR_exp
    ecModel = sigmaFitter(ecModel, 'makePlot', false);
end
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import fit_sigma, sensitivity_tuning

params = ec_model.adapter.params
tuned = sensitivity_tuning(ec_model)
ec_model.objective = params.bio_rxn
if ec_model.slim_optimize() > params.gr_exp:
    fit_sigma(ec_model)
```
:::
::::

[Set the protein pool](protein-pool.md#fit-sigma-to-a-growth-rate) describes the options of `sigmaFitter`.

## Troubleshooting

| Problem | Possible reason | Solution |
| --- | --- | --- |
| Error that the FBA of the input model gives no valid result (MATLAB), or `ValueError` that the FBA of the input model is not optimal (Python) | The protein pool or the exchange bounds make the model infeasible | Check the exchange bounds and the protein pool (`setProtPoolSize`) |
| Warning that growth does not increase from increased *k*{sub}`cat` values | An exchange bound or the protein pool limits growth | Check the bounds of the uptake reactions; check Ptot, f and sigma |
| Warning that no protein usage reaction carries flux, or that no reaction draws on the protein pool | The protein pool does not limit growth | Check the nutrient bounds and the stoichiometry of the GEM |
| Many *k*{sub}`cat` values are tuned, or one *k*{sub}`cat` is raised several times | The target growth rate is too high, a nutrient uptake is constrained, or the GEM cannot reach the growth rate | Check `gR_exp`, the uptake bounds and the growth rate of the conventional GEM |
| Python `sensitivity_tuning` stops at the `max_iterations` that was given | Raising *k*{sub}`cat` values alone does not reach the target growth rate | Check the target growth rate and the bounds |
| `ValueError` that `prot_to_ignore` has no usage reaction for a protein (Python, full ecModel) | The model has no usage reaction for this UniProt ID | Correct the ID |
| Error `sigmaFitter:growthRate` (Python: `ValueError`) | The target growth rate is not above 0 | Set `gR_exp` (Python `gr_exp`) in the model adapter, or give the growth rate |
| Error `GECKO:grExpNotSet`: `gr_exp is not set in model_adapter.toml` | No growth rate is given, and `model_adapter.toml` does not set `gr_exp` | Set `gr_exp`, or give the growth rate |

## See also

- [Choose a *k*{sub}`cat` tuning](kcat-tuning.md), the choice between this tuning and evotune, and the check of a tuned *k*{sub}`cat` against its source.
- [Tune *k*{sub}`cat` values with evotune](evotune.md), the tuning against measured growth rates and fluxes of several conditions.
- [Set the protein pool](protein-pool.md), Ptot, f, sigma and `sigmaFitter`.
- [Set custom *k*{sub}`cat` values](custom-kcats.md), to keep a curated *k*{sub}`cat`.
- [API reference](../api/index.md), every function in both toolboxes.
