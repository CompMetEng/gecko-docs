# Tune kcats with sensitivityTuning

`sensitivityTuning` (Python `sensitivity_tuning`) raises the kcats that limit growth, one at a time, until the ecModel reaches one target growth rate, the maximum growth rate of the organism or the growth rate of one measured condition. When the growth rate then ends above the target, `sigmaFitter` (Python `fit_sigma`) lowers the saturation factor $\sigma$ of the protein pool to match it. The result is a tuned ecModel and a list of the changed kcats. [Choose a kcat tuning](kcat-tuning.md) compares this tuning with evotune, and describes how to check a tuned kcat against its source.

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
  PV(["Previous: Choose a kcat tuning"]):::ctx
  ST["sensitivityTuning<br/>no change when growth reaches the target"]
  SF["sigmaFitter<br/>lowers sigma when growth is above the target"]:::opt
  CK(["Choose a kcat tuning:<br/>check a tuned kcat"]):::ctx
  PV --> ST -.-> SF
  ST -.-> CK
  NP(["Next: Constrain enzymes with proteomics (optional)"]):::ctx
  NA(["Next: Analyse an ecModel"]):::ctx
  ST --> NP
  ST --> NA
  SF --> NP
  SF --> NA
  click PV href "kcat-tuning.html"
  click CK href "kcat-tuning.html"
  click NP href "proteomics.html"
  click NA href "analysis.html"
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
  PV(["Previous: Choose a kcat tuning"]):::ctx
  ST["sensitivity_tuning<br/>no change when growth reaches the target"]
  SF["fit_sigma<br/>lowers sigma when growth is above the target"]:::opt
  CK(["Choose a kcat tuning:<br/>check a tuned kcat"]):::ctx
  PV --> ST -.-> SF
  ST -.-> CK
  NP(["Next: Constrain enzymes with proteomics (optional)"]):::ctx
  NA(["Next: Analyse an ecModel"]):::ctx
  ST --> NP
  ST --> NA
  SF --> NP
  SF --> NA
  click PV href "kcat-tuning.html"
  click CK href "kcat-tuning.html"
  click NP href "proteomics.html"
  click NA href "analysis.html"
```
:::
::::
:::::

## Functions

| MATLAB | Python | Note |
| --- | --- | --- |
| `sensitivityTuning` | `sensitivity_tuning` | raises the kcat that limits growth most, one at a time, until the model reaches a growth rate |
| `flagTunedKcats` | `flag_tuned_kcats` | flags the tuned kcats that are far above all known kcats of their reaction |
| `sigmaFitter` | `fit_sigma` | fits $\sigma$ so that the model reaches the target growth rate, and sets the protein pool with it; after the tuning, it lowers $\sigma$ when the growth rate is above the target |

## Setup

The examples need an ecModel with assigned kcats (`assignKcats`, see [Choose the kcat sources](kcat-sources.md)) and a set protein pool (`setProtPoolSize`, see [Set the protein pool](protein-pool.md)), in the variable `ecModel` (MATLAB) or `ec_model` (Python). The model adapter of the project defines `bio_rxn` and `gR_exp` (Python `gr_exp`); in MATLAB it is the default adapter (`ModelAdapterManager.setDefault`), and in Python it is attached to the model by `load_ec_model(adapter=...)`. The uptake of the carbon source is unconstrained.

## Run sensitivityTuning

`sensitivityTuning` reads the target growth rate and the biomass reaction from the model adapter, and sets growth as the objective. The protein pool must already be set (`setProtPoolSize`, see [Set the protein pool](protein-pool.md)), and the uptake of the carbon source unconstrained.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
[ecModel, tunedKcats] = sensitivityTuning(ecModel);
head(struct2table(rmfield(tunedKcats, 'flags')), 5)
```

```text
Iteration 28: Growth: 0.39603
Iteration 29: Growth: 0.41416
2 of 26 tuned kcats are more than 10 times the highest kcat of any source or of the BRENDA measurements of their EC number, and need a closer look:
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

The tuning raised 26 kcats in 29 iterations. The growth rate rose from 0.105 to 0.414 for a target of 0.41. `tunedKcats` has one field per column of the table, plus the field `flags` (see [Check tuned kcats that are far above known kcats](#check-tuned-kcats-that-are-far-above-known-kcats)).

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
              "source": tuned.source}).head()
```

```text
sensitivity_tuning: iteration 29, growth = 0.414162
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
| `desiredGrowthRate` | `desired_growth_rate` | the growth rate of `condition` if it has one, otherwise `gR_exp` of the model adapter (Python `gr_exp`) | growth rate at which the tuning stops |
| `foldChange` | `fold_change` | `10` | factor by which a selected kcat is multiplied |
| `protToIgnore` | `prot_to_ignore` | none | UniProt IDs of enzymes that are never selected |
| `verbose` | `verbose` | `true` | prints (Python: logs at `INFO`) the growth rate of each iteration |
| `zeroFlux` | `zero_flux` | none | reactions whose flux is bound to zero while tuning (see [Tune under flux constraints](#tune-under-flux-constraints)) |
| `maxFlux` | `max_flux` | none | upper bounds of fluxes while tuning |
| `condition` | `condition` | none | a condition of `fluxData.tsv` that constrains the model while tuning |
| `experimentData` | `experiment_data` | read from the `data` folder of the model adapter | the measured conditions that `condition` selects from |
| `boundTolerance` | `bound_tolerance` | `0` | fraction by which the measured fluxes that become upper bounds are increased |
| | `make_anaerobic`, `change_protein_biomass` | none | functions that a `condition` applies to the model (MATLAB uses the functions of the model adapter) |
| `flag` | `flag` | `true` | compares each tuned kcat with the known kcats (see [Check tuned kcats that are far above known kcats](#check-tuned-kcats-that-are-far-above-known-kcats)) |
| `flagFold` | `flag_fold` | `10` | factor of the highest known kcat above which a tuned kcat is flagged |
| `evidence` | `evidence` | `false` | adds the kcats of every source file for the tuned reactions (see [Compare kcat sources](kcat-evidence.md)) |
| `modelAdapter` | | default model adapter | model adapter with the parameters; Python reads `ec_model.adapter` |
| | `max_iterations` | `1000` | maximum number of iterations |
| | `bio_rxn` | `bio_rxn` of the model adapter | biomass reaction that is set as the objective |

The output (`tunedKcats`, Python `TunedKcatsResult`) has one entry per tuned reaction: `rxns`, `rxnNames` (Python `rxn_names`), `enzymes` (joined by `;`), `oldKcat` and `newKcat` (Python `old_kcat`, `new_kcat`), and `source`, the kcat source before tuning. `ec.source` of a tuned reaction keeps its origin and detail and gets the tuning status, for example `brenda (wc=0, origin=1) | tuned=sensitivity (prior=0.05)`, where the prior is the kcat before the first tuning (see [Provenance of a kcat](../gecko4-kcat-assignment.md#provenance-of-a-kcat)). A reaction that an earlier run already tuned keeps the prior of that run. In a light ecModel, every ec row of the tuned reaction gets the status. `ec.notes` does not change. In Python, `tuned.corrections()` returns the changes as a list of `Correction` rows, ordered by fold change.

When two enzymes, or two reactions of the selected enzyme, have equal values (within a relative $10^{-9}$), the one that is first in the model is selected, so MATLAB and Python select the same kcats.

## Tune under flux constraints

The options `zeroFlux`, `maxFlux` and `condition` (Python `zero_flux`, `max_flux` and `condition`) bound fluxes while the tuning runs. The tuning raises kcats until the model reaches the target growth rate under these bounds. The returned model has the tuned kcats and the bounds of the input model.

A higher kcat can increase the possible flux and cannot decrease it, so the bounds must be ones that higher kcats can satisfy. An example is overflow metabolism: an ecModel with a low kcat in respiration reaches the target growth rate by fermentation, and the tuning then raises no kcat. With the ethanol production bound to zero, the model reaches the target growth rate through respiration, and the tuning raises the kcats of the respiratory enzymes.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
% no ethanol production while tuning
[ecModel, tunedKcats] = sensitivityTuning(ecModel, 'zeroFlux', {'r_1761'});
tunedKcats.constraints
tunedKcats.growth
tunedKcats.reached
```

```text
Tuning with 1 constrained reaction(s) to a growth rate of 0.41
2 of 31 tuned kcats are more than 10 times the highest kcat of any source or of the BRENDA measurements of their EC number, and need a closer look:
  r_1166_EXP_9: tuned 565, highest known 5.32 (106-fold)
  r_1194: tuned 18.7, highest known 1.79 (10.4-fold)

ans = 

  struct with fields:

    rxns: {'r_1761'}
      lb: 0
      ub: 0

ans =

    0.4179

ans =

  logical

   1
```

```matlab
% an upper bound of 1 mmol per gDW and hour for ethanol production while tuning
maxFlux = struct('rxns', {{'r_1761'}}, 'ub', 1);
[ecModel, tunedKcats] = sensitivityTuning(ecModel, 'maxFlux', maxFlux);
tunedKcats.constraints
tunedKcats.growth
tunedKcats.reached
```

```text
Tuning with 1 constrained reaction(s) to a growth rate of 0.41
2 of 30 tuned kcats are more than 10 times the highest kcat of any source or of the BRENDA measurements of their EC number, and need a closer look:
  r_1166_EXP_9: tuned 565, highest known 5.32 (106-fold)
  r_1194: tuned 18.7, highest known 1.79 (10.4-fold)

ans = 

  struct with fields:

    rxns: {'r_1761'}
      lb: 0
      ub: 1

ans =

    0.4100

ans =

  logical

   1
```

Each example starts from the untuned ecModel.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import sensitivity_tuning

# no ethanol production while tuning
tuned = sensitivity_tuning(ec_model, zero_flux=["r_1761"])
tuned.constraints
tuned.growth
tuned.reached
```

```text
      rxn   lb   ub
0  r_1761  0.0  0.0
0.4179239495961175
True
```

```python
# an upper bound of 1 mmol per gDW and hour for ethanol production while tuning
tuned = sensitivity_tuning(ec_model, max_flux={"r_1761": 1.0})
tuned.constraints
tuned.growth
tuned.reached
```

```text
      rxn   lb   ub
0  r_1761  0.0  1.0
0.4100023268463717
True
```

Each example starts from the untuned ecModel. The tuning logs the flag messages as in the first example.
:::
::::

| Option | Content |
| --- | --- |
| `zeroFlux` | reaction IDs; the flux of each is bound to 0 in both directions, in all reactions that the ecModel split from it (`_REV`, `_EXP_<n>`) |
| `maxFlux` | MATLAB: a struct with the fields `rxns` and `ub`; Python: a mapping of reaction ID to upper bound |

A reaction that the ecModel holds only as split reactions has no single flux to bound. `maxFlux` stops with the error `sensitivityTuning:maxFluxSplitReaction` (Python `ValueError`) for such a reaction.

### Use a measured condition

The option `condition` selects one condition of `fluxData.tsv` (see [Data folder files](data-folder-files.md)). The conditions are read from the `data` folder of the model adapter, or from the option `experimentData`. The condition constrains the model as the simulation of evotune does:

- The uptake of the carbon source of the condition is limited to its measured flux.
- The uptake reactions of the carbon sources of the other conditions with a weight other than 0 are closed.
- The model is made anaerobic when the measured oxygen flux is 0, and the protein content is set when `Ptot` is measured. MATLAB calls `makeModelAnaerobic` and `changeProteinBiomass` of the model adapter. Python calls the arguments `make_anaerobic` and `change_protein_biomass`, and skips a step whose argument is not given.
- Each other measured exchange flux from 0 up to, but not including, 1000 becomes an upper bound, multiplied by `1 + boundTolerance`.
- The reactions of the option `zeroFlux` are bound to 0. The reactions of `zeroFlux.tsv` are not bound unless they are passed as `zeroFlux`, because a model can need flux through some of them to grow.

A condition with weight 0, or without a measured flux of its carbon source, gives an error. The target growth rate is `desiredGrowthRate` when given, otherwise the growth rate of the condition, otherwise `gR_exp` of the model adapter (Python `gr_exp`).

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
% condition 3 of fluxData.tsv, with a tolerance of 10 % on its measured fluxes
[ecModel, tunedKcats] = sensitivityTuning(ecModel, 'condition', 3, 'boundTolerance', 0.1);
tunedKcats.growth
tunedKcats.reached
```

```text
Tuning with 8 constrained reaction(s) to a growth rate of 0.39
3 of 30 tuned kcats are more than 10 times the highest kcat of any source or of the BRENDA measurements of their EC number, and need a closer look:
  r_1166_EXP_9: tuned 565, highest known 5.32 (106-fold)
  r_1110_EXP_2: tuned 184, highest known 1.86 (99.3-fold)
  r_1194: tuned 18.7, highest known 1.79 (10.4-fold)

ans =

    0.4211

ans =

  logical

   1
```

Conditions are numbered from 1.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
# condition 3 of fluxData.tsv, with a tolerance of 10 % on its measured fluxes
tuned = sensitivity_tuning(
    ec_model, condition=2, bound_tolerance=0.1,
    make_anaerobic=make_anaerobic, change_protein_biomass=change_protein_biomass,
)
tuned.growth
tuned.reached
```

```text
0.42106220141367157
True
```

Conditions are numbered from 0.
:::
::::

A measured flux is an upper bound, and the tuning does not check that the model reaches the measured value. [Evotune](evotune.md) scores simulated against measured growth rates and fluxes, and fits several conditions together.

### Output with constraints

When the options set at least one bound, the output has three more fields (MATLAB: when a bound changes):

| Field | Content |
| --- | --- |
| `constraints` | the reactions whose bounds were set, with `lb` and `ub`; Python: a table with the columns `rxn`, `lb` and `ub` |
| `growth` | the growth rate of the model with the tuned kcats under the bounds |
| `reached` | `true` when `growth` reaches the target growth rate |

When the model does not reach the target growth rate under the bounds, `reached` is `false` and the tuning issues a warning.

## Check tuned kcats that are far above known kcats

The option `flag` (default `true`) compares each tuned kcat with the known kcats of its reaction. A tuned kcat above every known value can indicate a wrong EC number, substrate or enzyme.

The reference kcat of a reaction is the larger of two values:

- the highest kcat of any source file of the project (see [Compare kcat sources](kcat-evidence.md));
- the highest BRENDA measurement of the EC number: of the full EC number when it has at least 5 measurements, otherwise of its 3-digit class.

A tuned kcat is flagged when it is more than `flagFold` (default 10) times the reference kcat, with a relative tolerance of $10^{-9}$. A kcat that the tuning raised once by the default `foldChange` of 10, from the highest known kcat, is 10 times the reference and is not flagged. A kcat raised twice is flagged.

The BRENDA measurements are read from `measurements.tsv` in `data/brenda` of the project, or from the BRENDA release of the toolbox when the project has no `data/brenda` folder (see [Data folder files](data-folder-files.md)). When MATLAB finds a `data/brenda` folder without `measurements.tsv`, the reference is the highest source kcat. A reaction without a known kcat has `NaN` in `reference` and `fold` and is not flagged.

The tuning prints up to 10 flagged reactions, with the largest fold first (Python: logs them as a warning), and returns the table in `tunedKcats.flags` (Python `TunedKcatsResult.flags`):

```text
2 of 26 tuned kcats are more than 10 times the highest kcat of any source or of the BRENDA measurements of their EC number, and need a closer look:
  r_1166_EXP_9: tuned 565, highest known 5.32 (106-fold)
  r_1194: tuned 18.7, highest known 1.79 (10.4-fold)
```

`flags` has one row per `ec.rxns` row of the tuned reactions, sorted by decreasing `fold`:

| Column | Content |
| --- | --- |
| `ecRxn` (Python `ec_rxn`) | the row of `ec.rxns` |
| `kcat`, `prior` | the tuned kcat and the kcat before tuning |
| `maxSource` (`max_source`), `maxMeasured` (`max_measured`) | the highest source kcat and the highest BRENDA measurement |
| `measuredLevel` (`measured_level`), `nMeasured` (`n_measured`) | the EC level of the measurements (4, 3, or 0 without measurements) and their number |
| `reference`, `fold`, `flagged` | the larger of the two highest values, `kcat / reference`, and whether `fold` exceeds `flagFold` |

`flagTunedKcats` (Python `flag_tuned_kcats`) makes the table for an ecModel and the output of a tuning. Its options are `foldAbove` (Python `fold_above`, default 10), `minMeasurements` (`min_measurements`, default 5) and `sources`, the names of the source files for the source reference. A source file that holds the tuned kcat itself, for example one written from an earlier tuning, raises the reference to the tuned kcat; `sources` leaves such a file out.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
flags = flagTunedKcats(ecModel, tunedKcats, 'foldAbove', 20);
flags(flags.flagged, :)
```

```text
ans =

  1x10 table

         ecRxn           kcat     prior     maxSource    maxMeasured    measuredLevel    nMeasured    reference     fold     flagged
    ________________    ______    ______    _________    ___________    _____________    _________    _________    ______    _______

    {'r_1166_EXP_9'}    565.39    5.6539     5.3155          NaN              0              0         5.3155      106.37     true  
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy.kcat_tuning import flag_tuned_kcats

flags = flag_tuned_kcats(ec_model, tuned, fold_above=20)
flags[flags["flagged"]]
```

```text
         ec_rxn        kcat    prior  max_source  max_measured  measured_level  n_measured  reference        fold  flagged
0  r_1166_EXP_9  565.386592  5.65387    5.315529           NaN               0           0   5.315529  106.365063     True
```
:::
::::

[Compare the selected BRENDA kcat with the EC tree](kcat-evidence.md#compare-the-selected-brenda-kcat-with-the-ec-tree) places a flagged kcat among the measurements of its EC number.

## Lower sigma after the tuning

`sensitivityTuning` multiplies a kcat by `foldChange` in each step, so the growth rate after tuning is often above the target. A kcat tuning only raises kcats, so it cannot correct this; `sigmaFitter` (Python `fit_sigma`) then selects a $\sigma$ lower than the adapter value at which the growth rate matches the target, and sets the protein pool with that value. Fit $\sigma$ only when the growth rate is above the target: when the tuning stopped below the target (see [Troubleshooting](#troubleshooting)), `sigmaFitter` would raise $\sigma$ and make the pool compensate for kcats that are too low ([Sigma and kcat tuning](protein-pool.md#sigma-and-kcat-tuning)).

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
| --- | --- | --- |
| Error that the FBA of the input model gives no valid result (MATLAB), or `ValueError` that the FBA of the input model is not optimal (Python) | The protein pool or the exchange bounds make the model infeasible | Check the exchange bounds and the protein pool (`setProtPoolSize`) |
| Error `sensitivityTuning:infeasibleConstraints` (Python: `ValueError` that the FBA with the constraints is not optimal) | The bounds of `zeroFlux`, `maxFlux` or `condition` make the model infeasible, and higher kcats cannot change that | Check the bounds, the measured uptake of the condition and the zero flux reactions |
| Warning that, with the constraints, the model reaches a growth rate below the target | An upper bound or a zero flux limits growth, and higher kcats do not raise it | Check the bounds, for example the measured fluxes of the condition, or lower the target growth rate |
| Error `sensitivityTuning:missingReaction` (Python: `ValueError` that a reaction is not in the model) | A reaction of `zeroFlux`, `maxFlux` or the condition is not in the ecModel | Correct the reaction ID |
| Warning that the tuned kcats were not compared with the known kcats | The source files or the BRENDA measurement table could not be read, for example because the download of the table failed | Gather the source files (see [Choose the kcat sources](kcat-sources.md)); the tuning itself is complete, and `flagTunedKcats` can be called later |
| Warning that growth does not increase from increased kcats | An exchange bound or the protein pool limits growth | Check the bounds of the uptake reactions; check Ptot, f and sigma |
| Warning that no protein usage reaction carries flux, or that no reaction draws on the protein pool | The protein pool does not limit growth | Check the nutrient bounds and the stoichiometry of the GEM |
| Many kcats are tuned, or one kcat is raised several times | The target growth rate is too high, a nutrient uptake is constrained, or the GEM cannot reach the growth rate | Check `gR_exp`, the uptake bounds and the growth rate of the conventional GEM |
| Python `sensitivity_tuning` stops at `max_iterations` | Raising kcats alone does not reach the target growth rate | Check the target growth rate and the bounds |
| `ValueError` that `prot_to_ignore` has no usage reaction for a protein (Python, full ecModel) | The model has no usage reaction for this UniProt ID | Correct the ID |
| Error `sigmaFitter:growthRate` (Python: `ValueError`) | The target growth rate is not above 0 | Set `gR_exp` (Python `gr_exp`) in the model adapter, or give the growth rate |
| Error `gr_exp is not set in model_adapter.toml` | No growth rate is given, and `model_adapter.toml` does not set `gr_exp` | Set `gr_exp`, or give the growth rate |

## See also

- [Choose a kcat tuning](kcat-tuning.md), the choice between this tuning and evotune, and the check of a tuned kcat against its source.
- [Tune kcats with evotune](evotune.md), the tuning against measured growth rates and fluxes of several conditions.
- [Set the protein pool](protein-pool.md), Ptot, f, sigma and `sigmaFitter`.
- [Set custom kcats](custom-kcats.md), to keep a curated kcat.
- [API reference](../api/index.md), every function in both toolboxes.
