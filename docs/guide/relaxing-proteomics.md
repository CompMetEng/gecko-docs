# Relax proteomics constraints

<!-- run-examples: skip-file -->

Raise the usage bounds of the enzymes that keep an ecModel constrained with proteomics below the measured growth rate, until it reaches a target growth rate. The target is the measured growth rate, or 99 % of the growth rate of the conventional genome-scale metabolic model (GEM) when the GEM does not reach the measured one. The result is an ecModel that reaches this target, a list of the enzymes whose bounds were raised and by how much, and an indication of whether the shortfall comes from the proteomics data, the *k*{sub}`cat` values, the protein pool or the metabolic network.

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
  PV(["Previous: Constrain enzymes with proteomics"]):::ctx
  GR{"Growth reaches the measured growth rate?"}
  GM["constrainFluxData on the conventional GEM<br/>gives the target growth rate"]
  RE["relaxEnzConcs (recommended)<br/>perComplex after levelling"]
  FX["flexibilizeEnzConcs<br/>compare with relaxEnzConcs"]:::opt
  RG["relaxProteomicsGreedy"]:::opt
  IN["inspect the result"]
  PV --> GR
  GR -->|no| GM --> RE --> IN
  GM -.->|raise in steps| FX -.-> IN
  GM -.->|unmeasured enzymes with a lowered bound limit growth| RG -.-> IN
  NX(["Next: Analyse an ecModel"]):::ctx
  GR -->|yes| NX
  IN --> NX
  click PV href "proteomics.html"
  click NX href "analysis.html"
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
  PV(["Previous: Constrain enzymes with proteomics"]):::ctx
  GR{"Growth reaches the measured growth rate?"}
  GM["apply_flux_data_constraints on the conventional GEM<br/>gives the target growth rate"]
  RE["relax_enz_concs (recommended)<br/>per_complex after levelling"]
  FX["flexibilize_enz_concs<br/>compare with relax_enz_concs"]:::opt
  RG["relax_proteomics_greedy"]:::opt
  IN["inspect the result"]
  PV --> GR
  GR -->|no| GM --> RE --> IN
  GM -.->|raise in steps| FX -.-> IN
  GM -.->|unmeasured enzymes with a lowered bound limit growth| RG -.-> IN
  NX(["Next: Analyse an ecModel"]):::ctx
  GR -->|yes| NX
  IN --> NX
  click PV href "proteomics.html"
  click NX href "analysis.html"
```
:::
::::
:::::

## Functions

| MATLAB | Python | Note |
| --- | --- | --- |
| `constrainFluxData` | `apply_flux_data_constraints` | applies the same exchange fluxes to the conventional GEM, whose growth rate gives the target |
| `relaxEnzConcs` | `relax_enz_concs` | finds the smallest total relaxation in one linear program |
| `flexibilizeEnzConcs` | `flexibilize_enz_concs` | raises the bound of the most limiting enzyme step by step, then lowers the bounds that the target does not need |
| `relaxProteomicsGreedy` | `relax_proteomics_greedy` | removes the bound of the enzyme with the largest shadow price, one enzyme at a time |

## Setup

An ecModel with concentrations applied as bounds and the exchange fluxes of the same condition, as made in [Constrain enzymes with proteomics](proteomics.md), in the variable `ecModel` (Python `ec_model`), with `fluxData` (Python `flux_data`) and `params` of that page. `relaxEnzConcs` (Python `relax_enz_concs`) also accepts an ecModel without a solution. `flexibilizeEnzConcs` (Python `flexibilize_enz_concs`) and `relaxProteomicsGreedy` (Python `relax_proteomics_greedy`) start from a solution of the ecModel, so for these two the ecModel must be feasible: apply the growth rate with `'max'`, and use `relaxEnzConcs` (Python `relax_enz_concs`) when the ecModel is still infeasible.

The output is from the `full_ecModel` tutorial of GECKO with yeast-GEM 9.2.0 and Gurobi, and is [not checked automatically](index.md#executed-examples). The ecModel has the concentrations of the first condition, with levelled complexes and with the detection limit as bound of the unmeasured isozymes.

## Find a target that the metabolic network reaches

The target is the measured growth rate of the condition, when the conventional GEM reaches it with the same exchange fluxes. A relaxation raises enzyme bounds only, so the ecModel cannot grow faster than the conventional GEM. When the GEM stays below the measured growth rate, use 99 % of the growth rate of the GEM as the target, and check the exchange fluxes of `fluxData.tsv` and the network:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
model = loadConventionalGEM();
model = constrainFluxData(model, 'fluxData', fluxData, 'condition', 1);
sol = solveLP(model);
target = fluxData.grRate(1);
if sol.f < 0.999 * target
    target = 0.99 * sol.f;
end
fprintf('Growth rate of the GEM: %.4f /h, target: %.4f /h\n', sol.f, target)
```

```text
Growth rate of the GEM: 0.0876 /h, target: 0.0867 /h
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import apply_flux_data_constraints, load_conventional_gem

model = load_conventional_gem(ec_model.adapter)
apply_flux_data_constraints(
    model, flux_data, condition=0, bio_rxn=params.bio_rxn, c_source=params.c_source,
)
gem_growth = model.slim_optimize()
target = float(flux_data.gr_rate[0])
if gem_growth < 0.999 * target:
    target = 0.99 * gem_growth
print(f"Growth rate of the GEM: {gem_growth:.4f} /h, target: {target:.4f} /h")
```

```text
Growth rate of the GEM: 0.0876 /h, target: 0.0867 /h
```
:::
::::

The factor 0.999 allows for the numerical tolerance of the solver. In the tutorial, the measured growth rate is 0.1 per hour. The GEM does not reach it with the measured exchange fluxes, so the target is 99 % of the growth rate of the GEM.

Pass the target explicitly. By default, `relaxEnzConcs` and `flexibilizeEnzConcs` (Python `relax_enz_concs` and `flexibilize_enz_concs`) read `gr_exp` from `model_adapter.toml`, which is the maximum growth rate and can differ from the growth rate of the condition.

## Choose a method

| Method | Change to a bound | Enzymes it can raise | Solves | Returns |
| --- | --- | --- | --- | --- |
| `relaxEnzConcs` / `relax_enz_concs` | raised by the smallest sum of folds, in one linear program | enzymes with a concentration, including 0 | one | the ecModel and `flexEnz` / `FlexEnzResult` |
| `flexibilizeEnzConcs` / `flexibilize_enz_concs` | raised in steps, then lowered to the usage that the target needs | enzymes with a concentration above 0 | one per candidate enzyme on every iteration | the ecModel and `flexEnz` / `FlexEnzResult` |
| `flexibilizeEnzConcs` / `flexibilize_enz_concs` with `perComplex` / `per_complex` | as above, with one factor per complex | as above | one per iteration; one per candidate complex when the solver gives no reduced costs | the ecModel and `flexEnz` / `FlexEnzResult` |
| `relaxProteomicsGreedy` / `relax_proteomics_greedy` | set to 1000, one enzyme per step | every enzyme with a usage bound below 1000 | one per relaxed enzyme | `result` and the ecModel |

The MATLAB functions return the relaxed ecModel, and the Python functions change the ecModel in place.

`flexibilizeEnzConcs` (Python `flexibilize_enz_concs`) raises a bound as a factor of the concentration, so an enzyme measured as 0 stays at 0; the function warns and lists these enzymes. An isozyme lowered by `zeroUnmeasuredIsozymes` (Python `zero_unmeasured_isozymes`) has no concentration in `ec.concs`, and `relaxProteomicsGreedy` (Python `relax_proteomics_greedy`) is the method that raises it. `flexibilizeEnzConcs` (Python `flexibilize_enz_concs`) can raise the protein pool when enzymes do not suffice, and so can `relaxEnzConcs` (Python `relax_enz_concs`); `relaxProteomicsGreedy` (Python `relax_proteomics_greedy`) leaves the pool unchanged.

Use `relaxEnzConcs` (Python `relax_enz_concs`) first, with `perComplex` (Python `per_complex`) when the concentrations were levelled with `levelComplexConcs` (Python `level_complex_concs`). It solves one linear program, its result does not depend on the order in which enzymes become limiting, and its error states whether protein limits growth at all.

`flexibilizeEnzConcs` (Python `flexibilize_enz_concs`) selects one enzyme or complex at a time; compare its result with that of `relaxEnzConcs` (Python `relax_enz_concs`). An enzyme that both methods raise limits growth in this ecModel, through its concentration or its *k*{sub}`cat`. A conclusion that depends on an enzyme that one method raises and the other does not is uncertain.

Use `relaxProteomicsGreedy` (Python `relax_proteomics_greedy`) when unmeasured enzymes with a lowered bound limit growth; each enzyme that it relaxes has no bound of its own afterwards. It also relaxes an enzyme measured as 0.

Run each method on the same constrained ecModel: the examples keep `ecModel` (Python: `ec_model`) unchanged and relax a copy.

## Minimise the sum of the relaxations

`relaxEnzConcs` (Python `relax_enz_concs`) writes the bound of every enzyme with a concentration as b × (1 + x), where b is the current upper bound (the concentration, or a higher bound from an earlier relaxation), and minimises the sum of the x values under growth ≥ target, in one linear program. A bound raised earlier is therefore never lowered.

- The protein pool can be raised too, at `poolWeight` (Python `pool_weight`) times the price of an enzyme (default 1000).
- `weight` `'absolute'` minimises the mg/gDCW added; the default `'relative'` minimises the sum of the folds.
- `perComplex` (Python: `per_complex`) gives the measured subunits that a complex owns one x (`getComplexFamilies` / `complex_families` groups them). A subunit with a bound of 0 has its own x.
- An enzyme measured as 0 can be raised: its x is scaled by `floor` (default 1e-9 mg/gDCW), which makes it expensive with `'relative'`.
- When no relaxation reaches the target, the function raises the error `relaxEnzConcs:infeasible` (Python: `ValueError`), and the bounds of the enzymes and of the protein pool are unchanged.

The function changes the usage bounds and `prot_pool_exchange`, raises the upper bound of the biomass reaction to the target when it is lower, leaves `ec.concs` unchanged, and returns `flexEnz` (Python: `FlexEnzResult`) with `frequence` 1 for every enzyme.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
[relaxedModel, flexEnz] = relaxEnzConcs(ecModel, 'expGrowth', target, 'perComplex', true);
sol = solveLP(relaxedModel);
fprintf('Growth rate: %.4f /h, relaxed enzymes: %d\n', sol.f, numel(flexEnz.uniprotIDs))
```

```text
65 enzymes relaxed.
Growth rate: 0.0867 /h, relaxed enzymes: 65
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import relax_enz_concs

relaxed_model = ec_model.copy()
flex_result = relax_enz_concs(relaxed_model, exp_growth=target, per_complex=True)
print(f"Growth rate: {relaxed_model.slim_optimize():.4f} /h, "
      f"relaxed enzymes: {len(flex_result.uniprot_ids)}")
```

```text
Growth rate: 0.0867 /h, relaxed enzymes: 65
```
:::
::::

## Raise the bounds of the limiting enzymes in steps

On each iteration, `flexibilizeEnzConcs` (Python `flexibilize_enz_concs`) computes the control coefficient (growth gained per mg/gDCW added) of every measured enzyme whose usage is above 75 % of its bound. It raises the bound of the enzyme with the largest coefficient to concentration × (1 + F × k) on its k-th selection, where F is the option `foldChange` (Python `fold_change`), or keeps the current bound when that is higher. With the default F of 2, the bound is 3, 5, 7, 9 and 11 times the concentration on the first to fifth selection.

The loop stops in one of four cases:

- The target growth rate is reached.
- No single enzyme limits growth, or no single complex with `perComplex` (Python `per_complex`). The function then solves the ecModel with an upper bound of 1000 for `prot_pool_exchange`. When the growth rate rises by more than 0.001 per hour, the function sets this upper bound to the pool usage that the new growth rate needs. Otherwise the pool is unchanged. The growth rate that was reached becomes the target of the final pass.
- An enzyme is selected more often than the option `iterPerEnzyme` (Python `iter_per_enzyme`) allows (default 5; 0 removes the limit). The loop stops and prints a message (MATLAB: a printed line that starts with `WARNING:`, not a MATLAB warning; Python: a logged warning), and the target is not reached.
- The total number of iterations exceeds (n + 1) times the number of measured enzymes, where n is `iterPerEnzyme` (Python `iter_per_enzyme`), or 1000 when that option is 0. The loop stops and prints such a message, and the target is not reached.

In the first two cases, a final pass minimises the protein pool usage at the target growth rate (± 0.25 %), sets each raised bound to the usage in that solution, and restores the measured concentration where the usage is lower. The function also raises the upper bound of the biomass reaction to the target when it is lower. `ec.concs` keeps the measured values.

With `perComplex` (Python `per_complex`), the measured subunits of a complex (as `getComplexFamilies` / `complex_families` groups them, see [Level the concentrations of complexes](proteomics.md#level-the-concentrations-of-complexes)) form one unit. A unit is ranked by the growth gained when all its bounds are raised together: the sum, over the subunits whose usage is above 75 % of the bound, of the reduced cost of the usage reaction times its upper bound. The reduced cost does not include the price of the protein pool, which the shadow price of each `prot_<id>` metabolite includes. When no unit has a score above 0, for example when the solver gives no reduced costs, each candidate unit is tested with its bounds raised by `foldChange` (Python `fold_change`) and the protein pool open. The subunits of a unit are raised and lowered by the same factor, so levelled concentrations stay levelled. In a complex that was not levelled, the factor is the one that the most limiting subunit needs, and the bounds of the other subunits are raised by the same factor. The limit of `iterPerEnzyme` (Python `iter_per_enzyme`) counts per complex.

When the ecModel has no solution before the relaxation, the function warns (MATLAB: `flexibilizeEnzConcs:infeasible`) and returns an empty result (MATLAB: a `flexEnz` structure with empty fields).

In the tutorial, `flexibilizeEnzConcs` (Python `flexibilize_enz_concs`) with `perComplex` (Python `per_complex`) and the default options stops at a growth rate of 0.036 per hour, because `P18239` reaches the limit of 5 selections. The example therefore removes the limit. Omit `perComplex` (Python `per_complex`) when the complexes are not levelled:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
[stepModel, stepEnz] = flexibilizeEnzConcs(ecModel, 'expGrowth', target, ...
    'perComplex', true, 'iterPerEnzyme', 0, 'verbose', false);
sol = solveLP(stepModel);
fprintf('Growth rate: %.4f /h, relaxed enzymes: %d\n', sol.f, numel(stepEnz.uniprotIDs))
```

```text
Growth rate: 0.0865 /h, relaxed enzymes: 63
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import flexibilize_enz_concs

step_model = ec_model.copy()
step_result = flexibilize_enz_concs(
    step_model, exp_growth=target, per_complex=True, iter_per_enzyme=0,
)
print(f"Growth rate: {step_model.slim_optimize():.4f} /h, "
      f"relaxed enzymes: {len(step_result.uniprot_ids)}")
```

```text
Growth rate: 0.0865 /h, relaxed enzymes: 63
```

The progress messages are logged at the level INFO; `logging.basicConfig(level=logging.INFO)` shows them.
:::
::::

## Remove the bounds of the limiting enzymes

`relaxProteomicsGreedy` (Python `relax_proteomics_greedy`) is the relaxation of the earlier geckopy package ([Carrasco et al. 2023](https://doi.org/10.1128/spectrum.01705-23)). It solves the ecModel, takes the enzyme with the largest absolute shadow price of its `prot_<id>` metabolite among the enzymes with a usage bound below 1000, sets that bound to 1000, and solves again. It stops in one of three cases:

- The target is reached: `converged` is true.
- No candidate is left: a warning, and `converged` is false.
- The number of relaxations reaches `maxIterations` (Python `max_iterations`), by default 100, the target is not reached and candidates are left: an error.

`enzymeSet` (Python: `enzyme_set`) limits the candidates to a list of UniProt identifiers. The MATLAB function returns `result` and the relaxed ecModel; the Python function changes the ecModel in place and returns `result`.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
[result, greedyModel] = relaxProteomicsGreedy(ecModel, 'minimalGrowth', target, ...
    'maxIterations', 200);
fprintf('Growth rate: %.4f /h, relaxed enzymes: %d\n', result.finalGrowth, numel(result.trace))
```

```text
Growth rate: 0.0868 /h, relaxed enzymes: 117
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import relax_proteomics_greedy

greedy_model = ec_model.copy()
result = relax_proteomics_greedy(greedy_model, minimal_growth=target, max_iterations=200)
print(f"Growth rate: {result.final_growth:.4f} /h, relaxed enzymes: {len(result.trace)}")
```

```text
Growth rate: 0.0868 /h, relaxed enzymes: 102
```
:::
::::

Before the target is reached, several enzymes limit growth together and their shadow prices are not unique, so the order of the enzymes, and with it the number of relaxed enzymes, depends on the solution that the solver returns. In the tutorial, two runs in MATLAB relaxed 117 and 122 enzymes, and the run in Python 102. The default of 100 steps does not suffice, so the example sets `maxIterations` (Python `max_iterations`) to 200.

## Inspect the result

`flexEnz` (Python: `FlexEnzResult`) lists the relaxed enzymes, sorted by the ratio of the new bound to the old one, largest first. Its fields are `uniprotIDs` (Python `uniprot_ids`), `oldConcs` (Python `old_concs`), `flexConcs` (Python `flex_concs`), `ratioIncr` (Python `ratio_incr`) and `frequence` (the number of times the enzyme was selected). An entry `prot_pool` is the protein pool exchange, with its old and new upper bound. `relaxEnzConcs` and `flexibilizeEnzConcs` (Python `relax_enz_concs` and `flexibilize_enz_concs`) return the same fields.

The `result` of `relaxProteomicsGreedy` (Python `relax_proteomics_greedy`) has these fields:

- `trace`, with one step per relaxed enzyme. A step has `relaxedUniprot` (Python `relaxed_uniprot`), `growthBefore` (Python `growth_before`), `growthAfter` (Python `growth_after`) and `shadowPrice` (Python `shadow_price`).
- `relaxed`, which maps each relaxed enzyme to its value in `ec.concs`.
- `finalGrowth` (Python `final_growth`) and `converged`.

The examples print the first six enzymes that `relaxEnzConcs` (Python `relax_enz_concs`) relaxed, and then the first three steps of the greedy relaxation:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
disp(head(struct2table(flexEnz), 6))
```

```text
    uniprotIDs    oldConcs     flexConcs    frequence    ratioIncr
    __________    _________    _________    _________    _________
    {'P18239'}      0.95661      35.868         1         37.495
    {'P23641'}      0.43773      15.967         1         36.477
    {'P08456'}    0.0083724     0.17921         1         21.405
    {'P00163'}      0.19572      3.5582         1          18.18
    {'P07256'}      0.22518      4.0939         1          18.18
    {'P00128'}     0.065298      1.1871         1          18.18
```

```matlab
disp(head(struct2table(result.trace), 3))
```

```text
    iteration    relaxedUniprot    growthBefore    growthAfter    shadowPrice
    _________    ______________    ____________    ___________    ___________
        0          {'Q08911'}       0.00054641     0.00054641        4.0965
        1          {'P38986'}       0.00054641     0.00054641       0.70225
        2          {'P00817'}       0.00054641     0.00054641       0.31621
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
import pandas as pd

print(pd.DataFrame({
    "uniprot": flex_result.uniprot_ids,
    "old": flex_result.old_concs,
    "new": flex_result.flex_concs,
    "ratio": flex_result.ratio_incr,
    "selected": flex_result.frequence,
}).head(6))
```

```text
  uniprot       old        new      ratio  selected
0  P18239  0.956605  35.868062  37.495162         1
1  P23641  0.437735  15.967175  36.476808         1
2  P08456  0.008372   0.179212  21.405234         1
3  P08067  0.104750   1.904396  18.180419         1
4  P07256  0.225182   4.093901  18.180419         1
5  P07143  0.152675   2.775699  18.180419         1
```

```python
print(pd.DataFrame([vars(step) for step in result.trace]).head(3))
```

```text
   iteration relaxed_uniprot  growth_before  growth_after  shadow_price
0          0          P00128       0.000546      0.000546     -0.089392
1          1          Q12031       0.000546      0.000546      0.055863
2          2          P07256       0.000546      0.000546     -0.025922
```
:::
::::

The column `ratioIncr` (Python `ratio`) has the bound of the enzyme as ratio to its measured concentration. The order of enzymes with the same ratio is not fixed, so the last rows can name other enzymes.

## Interpret a large relaxation

A relaxation raises bounds and does not identify the cause of the limitation. The enzymes that are relaxed, and how much, show where to look:

- **Many enzymes relaxed.** Uncertain concentrations, a wrong unit in `proteomics.tsv` or low *k*{sub}`cat` values of many enzymes can be the cause. Check the unit first, and compare the *k*{sub}`cat` values of the relaxed enzymes with their sources. Stricter filters in `loadProtData` (Python `load_prot_data`), for example a lower `maxRSD` (Python `max_rsd`), remove the uncertain concentrations, and their enzymes then draw from the protein pool without a bound of their own.
- **One enzyme selected many times**, or `flexibilizeEnzConcs` (Python `flexibilize_enz_concs`) stops at the limit of selections of the enzyme. The message is that the enzyme "seems to be problematic" in MATLAB, and "iter limit reached" in Python. With the default options, 5 selections raise a bound to at most 11 times the concentration, so the target can still be within reach. A higher `foldChange` (Python `fold_change`), or an `iterPerEnzyme` (Python `iter_per_enzyme`) of 0, continues the relaxation. The *k*{sub}`cat` of the enzyme can also be too low for this condition. Check the *k*{sub}`cat` against its source (see [Check a tuned *k*{sub}`cat` against its source](kcat-tuning.md#check-a-tuned-kcat-against-its-source) and [Choose the *k*{sub}`cat` sources](kcat-sources.md)).
- **The protein pool is raised.** The pool from $P_{tot}$, $f$ and $\sigma$ is smaller than the protein that the condition needs, for example when sigma was fitted to another condition (see [Set the protein pool](protein-pool.md)).
- **`relaxEnzConcs` (Python `relax_enz_concs`) does not reach the target.** It raises all measured bounds and the protein pool together, so its error `relaxEnzConcs:infeasible` (Python: a `ValueError`) means that no such relaxation reaches the target. The message names the unmeasured enzymes with a lowered bound when these limit growth, because this function does not raise them. Otherwise it states that the target is not limited by protein, and the cause is the metabolic network or the exchange fluxes. In that case, compare the target with the growth rate of the conventional GEM (see [Find a target that the metabolic network reaches](#find-a-target-that-the-metabolic-network-reaches)).
- **`flexibilizeEnzConcs` (Python `flexibilize_enz_concs`) does not reach the target.** The enzyme constraints can still be the cause. Without `perComplex` (Python `per_complex`), the function tests one enzyme at a time, so it can find no limiting enzyme when several enzymes limit growth together. It then solves the ecModel with the bounds of all measured enzymes and of the protein pool raised together, and after that with the bounds of all enzymes raised. The message states which of the two increases the growth rate, or that the growth rate is not related to enzyme constraints.
- **`relaxProteomicsGreedy` (Python `relax_proteomics_greedy`) does not reach the target.** It does not raise the protein pool, so the pool can still limit growth when `converged` is false.

With the measured growth rate of 0.1 per hour as target, no method reaches the target in the tutorial, because the conventional GEM does not reach it. `relaxEnzConcs` (Python `relax_enz_concs`) raises `relaxEnzConcs:infeasible` (Python: a `ValueError`), whose message gives the maximum growth rate without protein limits, 0.0875691 per hour. `relaxProteomicsGreedy` (Python `relax_proteomics_greedy`) stops with the error that it did not converge in 100 iterations (Python: a `RuntimeError`).

## Check the *k*{sub}`cat` values of the relaxed enzymes

A *k*{sub}`cat` that is too low makes an enzyme limit growth, and the relaxation then raises the bound of that enzyme. `kcatEvidence` (Python `kcat_evidence`) lists, for the reactions of the relaxed enzymes, the *k*{sub}`cat` of the ecModel next to the *k*{sub}`cat` of every source file (see [Look up the *k*{sub}`cat` of a reaction](kcat-evidence.md)):

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
enzymes = setdiff(flexEnz.uniprotIDs, 'prot_pool', 'stable');
[evidence, summary] = kcatEvidence(ecModel, 'enzymes', enzymes);
summary(1:6, [1:6 9:end])
```

```text
ans =
  6x10 table
         ecRxn           kcat      tuned    fold    prior      origin       src_brenda    src_custom    src_ec_tree    src_okp_kinform_h
    ________________    _______    _____    ____    _____    ___________    __________    __________    ___________    _________________
    {'r_0069'      }    0.42053    false    NaN      NaN     {'ec_tree'}        2.4          NaN          0.42053             3.726
    {'r_0091_EXP_1'}         10    false    NaN      NaN     {'custom' }       31.8           10           16.199            10.804
    {'r_0151'      }     1.3258    false    NaN      NaN     {'ec_tree'}        2.9          NaN           1.3258            0.6294
    {'r_0152'      }     1.3258    false    NaN      NaN     {'ec_tree'}        2.9          NaN           1.3258           0.61798
    {'r_0152_REV'  }     1.3258    false    NaN      NaN     {'ec_tree'}        2.9          NaN           1.3258           0.97892
    {'r_0226'      }        120    false    NaN      NaN     {'custom' }       16.5          120           19.527            1.3436
```

:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import kcat_evidence

enzymes = [u for u in flex_result.uniprot_ids if u != "prot_pool"]
evidence = kcat_evidence(ec_model, enzymes=enzymes)
evidence.summary.drop(columns=["enzymes", "eccodes"]).head(6)
```

```text
         ec_rxn        kcat  tuned  fold  prior   origin  src_brenda  src_custom  src_ec_tree  src_okp_kinform_h
0        r_0069    0.420531  False   NaN    NaN  ec_tree         2.4         NaN     0.420531           3.725972
1  r_0091_EXP_1   10.000000  False   NaN    NaN   custom        31.8        10.0    16.198521          10.803754
2        r_0151    1.325842  False   NaN    NaN  ec_tree         2.9         NaN     1.325842           0.629403
3        r_0152    1.325842  False   NaN    NaN  ec_tree         2.9         NaN     1.325842           0.617976
4    r_0152_REV    1.325842  False   NaN    NaN  ec_tree         2.9         NaN     1.325842           0.978922
5        r_0226  120.000000  False   NaN    NaN   custom        16.5       120.0    19.526532           1.343644
```

:::
::::

`summary` has one row per reaction of these enzymes, and the output shows its first six rows without the columns `enzymes` and `eccodes`. `tuned` is false in these rows: `sensitivityTuning` (Python `sensitivity_tuning`) did not raise the *k*{sub}`cat` of these reactions.

A *k*{sub}`cat` that is lower than the values of the other sources can be replaced by one of them in `custom.tsv` (see [Set custom *k*{sub}`cat` values](custom-kcats.md)), which removes the cause of the relaxation. A *k*{sub}`cat` within the range of the sources does not explain the relaxation, and the protein pool, the exchange fluxes and the measured concentrations remain to be checked. `flexEnz.uniprotIDs` (Python `flex_result.uniprot_ids`) also lists `prot_pool` when the relaxation raised the protein pool exchange. The examples remove it before the call, because `kcatEvidence` (Python `kcat_evidence`) raises an error for an identifier that `ec.enzymes` does not list.

## Troubleshooting

| Problem | Possible reason | Solution |
| --- | --- | --- |
| `relaxEnzConcs:infeasible` (Python: `ValueError` from `relax_enz_concs`) | the metabolic network, the exchange fluxes or an unmeasured enzyme with a lowered bound limits growth below the target | Read the message, and see [Find a target that the metabolic network reaches](#find-a-target-that-the-metabolic-network-reaches) |
| `relaxEnzConcs:noMeasured` (Python: `ValueError` from `relax_enz_concs`) | no enzyme has a concentration | Run `fillEnzConcs` and `constrainEnzConcs` (Python: `fill_enz_concs` and `constrain_enz_concs`) |
| `flexibilizeEnzConcs` (Python: `flexibilize_enz_concs`) warns about enzymes with a concentration of 0 and does not reach the target | a bound of 0 cannot be raised by a factor | Use `relaxEnzConcs` (Python: `relax_enz_concs`) or `relaxProteomicsGreedy` (Python: `relax_proteomics_greedy`), or load the data with `zerosAsMeasured` (Python: `zeros_as_measured`) false |
| `flexibilizeEnzConcs:infeasible` (Python: a logged warning) and an empty result | the ecModel has no solution before the relaxation | Use `relaxEnzConcs` (Python: `relax_enz_concs`), or apply the growth rate with `'max'`; check the exchange fluxes |
| Python: `flexibilize_enz_concs` raises `ValueError` | no enzyme has a concentration, or `exp_growth` is not given and `gr_exp` is not set | Run `fill_enz_concs` and `constrain_enz_concs`; pass `exp_growth` |
| `relaxProteomicsGreedy` (Python: `relax_proteomics_greedy`) raises an error (Python: a `RuntimeError`) | the number of relaxations reached `maxIterations` (Python: `max_iterations`) without reaching the target, and candidates are left | Check that the conventional GEM reaches the target, raise `maxIterations` (Python: `max_iterations`), or use `relaxEnzConcs` (Python: `relax_enz_concs`) |
| The growth rate after `flexibilizeEnzConcs` (Python: `flexibilize_enz_concs`) is slightly below the target | the final pass minimises the pool usage within 0.25 % of the target growth rate | The difference is within 0.25 % of the target |
| The relaxed ecModel is much less constrained than the data | `relaxProteomicsGreedy` (Python: `relax_proteomics_greedy`) sets each relaxed bound to 1000 | Use `relaxEnzConcs` or `flexibilizeEnzConcs` (Python: `relax_enz_concs` or `flexibilize_enz_concs`) |

## See also

- [Constrain enzymes with proteomics](proteomics.md), where the bounds come from.
- [Enzyme usage and bottlenecks](enzyme-usage.md), to find the enzymes that limit growth without changing the bounds.
- [Choose a *k*{sub}`cat` tuning](kcat-tuning.md), for an enzyme whose *k*{sub}`cat` is too low.
- [Look up the *k*{sub}`cat` of a reaction](kcat-evidence.md), the *k*{sub}`cat` values of every source for the reactions of the relaxed enzymes.
