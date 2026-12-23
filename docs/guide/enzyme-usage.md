# Enzyme usage and bottlenecks

A flux distribution of a full ecModel gives the amount of each enzyme that it uses. GECKO computes the usage of each enzyme in a solution, the enzymes that run at their limit, the enzymes that limit the objective, and the flux distribution that uses the least enzyme mass. These functions need a full ecModel: a light ecModel has no `usage_prot_<id>` reactions, and the functions raise an error on it ([Choose the ecModel structure](ecmodel-structure.md)).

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
  PV(["Start: a full ecModel"]):::ctx
  ME{"Measure"}
  US["getEnzymeUsage<br/>reportEnzymeUsage<br/>(of a solution)"]
  BN["getEnzymeBottlenecks"]
  CC["getConcControlCoeffs"]
  PF["getPfbaEnzymes"]
  PV --> ME
  ME -->|absolute or capacity usage| US
  ME -->|enzymes that limit the objective| BN
  ME -->|rise per added enzyme| CC
  ME -->|least enzyme mass| PF
  PF -.->|its solution| US
  click PV href "first-ecmodel.html"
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
  PV(["Start: a full ecModel"]):::ctx
  ME{"Measure"}
  US["enzyme_usage<br/>report_enzyme_usage<br/>(of a solution)"]
  BN["get_enzyme_bottlenecks"]
  CC["get_conc_control_coeffs"]
  PF["pfba_enzymes"]
  PV --> ME
  ME -->|absolute or capacity usage| US
  ME -->|enzymes that limit the objective| BN
  ME -->|rise per added enzyme| CC
  ME -->|least enzyme mass| PF
  PF -.->|its solution| US
  click PV href "first-ecmodel.html"
```
:::
::::
:::::

## Functions

| MATLAB | Python | Note |
| --- | --- | --- |
| `getEnzymeUsage` | `enzyme_usage` | absolute and capacity usage of each enzyme in a flux distribution |
| `reportEnzymeUsage` | `report_enzyme_usage` | tables of the enzymes with the highest absolute usage and with a high capacity usage |
| `getEnzymeBottlenecks` | `get_enzyme_bottlenecks` | rank the enzymes by the rise of the objective when their usage bound is raised |
| `getConcControlCoeffs` | `get_conc_control_coeffs` | rise of the objective per mg/gDCW of added enzyme |
| `getPfbaEnzymes` | `pfba_enzymes` | the flux distribution with the smallest total enzyme usage at the optimum |

## Setup

The examples use a full ecModel `ecModel` (Python `ec_model`) and the model adapter parameters `params`, loaded as in the setup of [Analyse an ecModel](analysis.md#setup). `growthRate` (Python `growth_rate`) is a growth rate in /hour at which the model is feasible, for example a measured growth rate or 99 % of the maximum. The examples take 99 % of the maximum growth rate of the ecModel of the `full_ecModel` tutorial:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
adapter  = ModelAdapterManager.setDefault('ecMyModel');
params   = adapter.getParameters();
ecModel  = loadEcModel();        % models/ecModel.yml
ecModel  = setParam(ecModel, 'obj', params.bioRxn, 1);
sol      = solveLP(ecModel);
growthRate = 0.99 * sol.f;
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import ModelAdapter, load_ec_model

adapter = ModelAdapter.from_folder("ecMyModel")
params = adapter.params
ec_model = load_ec_model("ecModel.yml", adapter=adapter)
ec_model.objective = params.bio_rxn
growth_rate = 0.99 * ec_model.slim_optimize()
```
:::
::::

## Choose a measure

Each enzyme draws its protein from the shared protein pool (`prot_pool_exchange`) through a usage reaction `usage_prot_<id>`, which runs forward. Its flux is the usage of the enzyme in mg/gDCW. After `makeEcModel` (Python `make_ec_model`), every usage reaction has an upper bound of 1000 mg/gDCW, so the pool is the one enzyme constraint that can bind. `constrainEnzConcs` (Python `constrain_enz_concs`) sets the upper bound of the usage reaction of each enzyme with a measured concentration to that concentration; the enzyme still draws from the pool ([Constrain enzymes with proteomics](proteomics.md)).

| Question | Analysis | Condition |
| --- | --- | --- |
| Which enzymes take most of the protein pool? | absolute usage (`getEnzymeUsage` / `enzyme_usage`, `reportEnzymeUsage` / `report_enzyme_usage`) | any solution; the ranking shows the allocation of the pool when the pool limits the solution |
| Which enzymes run at their measured concentration? | capacity usage (`getEnzymeUsage` / `enzyme_usage`, `reportEnzymeUsage` / `report_enzyme_usage`) | enzymes have measured concentrations as upper bounds |
| Which enzymes limit the objective, and by how much? | bottleneck ranking (`getEnzymeBottlenecks` / `get_enzyme_bottlenecks`) | enzymes have upper bounds that bind |
| How much does the objective rise per unit of added enzyme? | control coefficients (`getConcControlCoeffs` / `get_conc_control_coeffs`) | as for the bottleneck ranking |
| What is the smallest proteome that reaches the optimum? | `getPfbaEnzymes` / `pfba_enzymes` | a flux distribution with the least enzyme mass is wanted |

Usage describes one flux distribution. An LP often has several optimal flux distributions, and their enzyme usage can differ. `getPfbaEnzymes` (Python `pfba_enzymes`) selects one of them by a stated rule (least enzyme mass), so compute the usage from its solution to compare conditions.

An enzyme with a high usage does not have to limit the objective, and an enzyme with a low usage that runs at its bound can. To find the enzymes that limit the objective, the bottleneck ranking raises the bound of one enzyme at a time and solves again. If no enzyme has a bound that binds, which is the normal case without proteomics data, the ranking and the control coefficients are 0 for all enzymes. The objective is then limited by the protein pool or by another bound of the model, such as an uptake rate; the warning of `getEnzymeBottlenecks` (Python `get_enzyme_bottlenecks`) states whether the pool is at its bound.

When the protein pool is the enzyme constraint that limits the objective, `topAbsUsage` (Python `top_abs_usage`) is the ranking to read: the gain from a small increase of the *k*{sub}`cat` values of an enzyme is proportional to its usage. In the `full_ecModel` tutorial at the maximum growth rate (the example of the next section uses a lower growth rate), a 10 % higher *k*{sub}`cat` of enolase (`P00924`, usage 3.07 mg/gDCW) raises the growth rate by 0.00103 1/h, and a 10 % higher *k*{sub}`cat` of glyceraldehyde-3-phosphate dehydrogenase (`P00360`, usage 1.87 mg/gDCW) raises it by 0.00063 1/h.

## Compute the enzyme usage

`getEnzymeUsage` (Python `enzyme_usage`) reads the flux of each usage reaction from a flux distribution. The example fixes the growth rate, minimises the protein pool usage, and reports the enzymes. The output is the first six rows of `topAbsUsage` (Python `top_abs_usage`) for the ecModel of the `full_ecModel` tutorial, without the reaction names. A row marked `===` gives the combined usage of an enzyme with several reactions, which the following rows list:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
ecModel = setParam(ecModel, 'lb', params.bioRxn, growthRate);
ecModel = setParam(ecModel, 'obj', 'prot_pool_exchange', -1);
sol = solveLP(ecModel);
usageData   = getEnzymeUsage(ecModel, sol.x);
usageReport = reportEnzymeUsage(ecModel, usageData);
usageReport.topAbsUsage(1:6, 1:7)
```

```text
ans =
  6x7 table
      protID        geneID       absUsage    percUsage      kcat                           source                               rxnID
    __________    ___________    ________    _________    ________    _________________________________________________    ________________
    {'P00924'}    {'YGR254W'}     3.0376       2.7133          230    {'custom'                                       }    {'r_0366_EXP_2'}
    {'P32476'}    {'YGR175C'}     2.9923       2.6729     0.077155    {'ec_tree'                                      }    {'r_1011'      }
    {'P21147'}    {'YGL055W'}      2.974       2.6566          NaN    {'==='                                          }    {'==='         }
    {'P21147'}    {'YGL055W'}     0.6909      0.61715      0.89116    {'ec_tree | tuned=sensitivity (prior=0.0891156)'}    {'r_2182'      }
    {'P21147'}    {'YGL055W'}     2.2832       2.0395     0.089116    {'ec_tree'                                      }    {'r_2183'      }
    {'P39522'}    {'YJR016C'}     2.7885       2.4909          NaN    {'==='                                          }    {'==='         }
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import enzyme_usage, report_enzyme_usage

ec_model.reactions.get_by_id(params.bio_rxn).lower_bound = growth_rate
ec_model.objective = "prot_pool_exchange"
ec_model.objective_direction = "min"
sol = ec_model.optimize()
usage = enzyme_usage(ec_model, sol.fluxes)
report = report_enzyme_usage(ec_model, usage)
print(report.top_abs_usage.iloc[:6, :7].to_string())
```

```text
  prot_id  gene_id  abs_usage  perc_usage        kcat                                         source        rxn_id
0  P00924  YGR254W   3.037557    2.713343  230.000000                                         custom  r_0366_EXP_2
1  P32476  YGR175C   2.992320    2.672934    0.077155                                        ec_tree        r_1011
2  P21147  YGL055W   2.974050    2.656614         NaN                                            ===           ===
3  P21147  YGL055W   0.690898    0.617155    0.891156  ec_tree | tuned=sensitivity (prior=0.0891156)        r_2182
4  P21147  YGL055W   2.283152    2.039459    0.089116                                        ec_tree        r_2183
5  P39522  YJR016C   2.78849...  2.490865         NaN                                            ===           ===
```
:::
::::

The usage data has one entry per enzyme of `ec.enzymes` that has a usage reaction (an enzyme without one is left out with a warning):

| Field | Content | Unit |
| --- | --- | --- |
| `protID` / `prot_id` | UniProt identifier | (none) |
| `absUsage` / `abs_usage` | absolute usage: the absolute flux of `usage_prot_<id>` | mg/gDCW |
| `UB` / `ub` | upper bound of `usage_prot_<id>`; after a [relaxation](relaxing-proteomics.md) this can be above the measured concentration | mg/gDCW |
| `capUsage` / `cap_usage` | capacity usage: `absUsage / UB` (Python: `abs_usage / ub`), the fraction of the available enzyme that the solution uses | fraction |
| `fluxes` | the flux distribution that was given | units of the reactions |
| `measuredProtein`, `demandedProtein`, `demandRatio` (Python: `measured_protein`, `demanded_protein`, `demand_ratio`) | sum of the measured concentrations in `ec.concs`, sum of the absolute usage of the same enzymes, and their ratio | mg/gDCW; ratio |
| `measuredProteinActive`, `demandRatioActive` (Python: `measured_protein_active`, `demand_ratio_active`) | the same, over the measured enzymes with an absolute usage above 1e-7 mg/gDCW | mg/gDCW; ratio |

The option `zero` (Python `include_zero`) (default true) set to false leaves out the enzymes with zero usage. The demand fields are computed over all enzymes with a usage reaction, whatever its value.

For an enzyme without a measured concentration, `UB` (Python `ub`) is 1000 mg/gDCW, so its capacity usage is close to 0 and has no meaning. Capacity usage applies to enzymes with a measured concentration. When `UB` (Python: `ub`) is 0, the capacity usage is NaN in Python and NaN or Inf in MATLAB.

A `demandRatio` (Python `demand_ratio`) above 1 means that the solution uses more of the measured enzymes than was measured. This happens when the usage bounds are above the measurements, for instance after `relaxEnzConcs` (Python `relax_enz_concs`) ([Relax proteomics constraints](relaxing-proteomics.md)). A ratio at or below 1 does not exclude that one enzyme exceeds its measurement, because the sum is over all measured enzymes. Measured enzymes that carry no flux increase `measuredProtein` (Python `measured_protein`), so `demandRatioActive` (Python `demand_ratio_active`) is the ratio to read for a conflict among the active enzymes. The ratio is NaN when no concentration is measured.

## Read the usage report

`reportEnzymeUsage` (Python `report_enzyme_usage`) returns:

| Field | Content | Option, default |
| --- | --- | --- |
| `topAbsUsage` / `top_abs_usage` | the enzymes with the highest absolute usage, with the usage as a percentage of the upper bound of `prot_pool_exchange`, the *k*{sub}`cat`, its source and the reaction | `topAbsUsage` (Python: `top_abs_usage`), 10; 0 or `Inf` (Python: `inf`) lists all enzymes |
| `highCapUsage` / `high_cap_usage` | the enzymes with a capacity usage above the threshold, with the same columns and the capacity usage | `highCapUsage` (Python: `high_cap_usage`), 0.9 |
| `totalUsageFlux` / `total_usage_flux` | the upper bound of `prot_pool_exchange`, in mg/gDCW | (none) |
| `demandRatio`, `demandRatioActive` (Python: `demand_ratio`, `demand_ratio_active`) | copied from the usage data | (none) |

An enzyme that catalyses several reactions with flux has one row with the combined usage, marked `===` in the text columns, followed by one row per reaction. In `topAbsUsage` (Python `top_abs_usage`), enzymes whose reactions carry no flux are left out after the top N are selected, so the table can have fewer than N enzymes. In `highCapUsage` (Python: `high_cap_usage`), MATLAB lists such an enzyme as a `===` row without reaction rows, and Python leaves it out.

The `source` column shows where the *k*{sub}`cat` of the reaction came from. An enzyme near the top of `topAbsUsage` (Python `top_abs_usage`) with the source `standard` has the standard *k*{sub}`cat`, a value that GECKO gives to reactions without a *k*{sub}`cat` from any source ([Choose the *k*{sub}`cat` sources](kcat-sources.md)). The usage of that enzyme depends on a value that is not specific to it; check the reaction for a measured *k*{sub}`cat` and put it in `data/kcats/custom.tsv` ([Set custom *k*{sub}`cat` values](custom-kcats.md)).

## Rank the enzymes that limit the objective

`getEnzymeBottlenecks` (Python `get_enzyme_bottlenecks`) solves the model with its current objective. For each enzyme whose usage is at its upper bound (upper bound above 0 and capacity usage at least 1 - 1e-6), it multiplies that bound by `foldChange` (Python `fold_change`) (default 2, must be greater than 1), solves again, and records the rise of the objective as `objectiveGain` (Python `objective_gain`). The enzymes are sorted by `objectiveGain` (Python `objective_gain`), highest first. An enzyme that is not at its bound gets 0 without a solve, because raising a bound that does not bind cannot change the optimum. In the `full_ecModel` tutorial at the maximum growth rate, no enzyme is at its usage bound, so the function warns and every `objectiveGain` (Python `objective_gain`) is 0:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
ecModel = setParam(ecModel, 'obj', params.bioRxn, 1);
bottlenecks = getEnzymeBottlenecks(ecModel, 'top', 10)
```

```text
[Warning: getEnzymeBottlenecks: no enzyme is at its usage bound, so no single enzyme limits the objective; the protein pool exchange is at its bound. Every objectiveGain is 0 and the rows are in model order.]
bottlenecks =
  10x8 table
     uniprot         gene        objectiveGain    shadowPrice       flux        capUsage     upperBound    multipleActive
    __________    ___________    _____________    ___________    __________    __________    __________    ______________
    {'P00401'}    {'Q0045'  }          0           -0.003677      0.0014499    1.4499e-06       1000           true
    {'P00856'}    {'Q0080'  }          0           -0.003677      0.0010762    1.0762e-06       1000           true
    {'P00854'}    {'Q0085'  }          0           -0.003677      0.0053789    5.3789e-06       1000           true
    {'P00163'}    {'Q0105'  }          0           -0.003677       0.048719    4.8719e-05       1000           true
    {'P61829'}    {'Q0130'  }          0           -0.003677       0.014342    1.4342e-05       1000           true
    {'P00410'}    {'Q0250'  }          0           -0.003677     0.00070441    7.0441e-07       1000           true
    {'P00420'}    {'Q0275'  }          0           -0.003677     0.00074862    7.4862e-07       1000           true
    {'P31373'}    {'YAL012W'}          0           -0.003677        0.12142    0.00012142       1000           true
    {'P31381'}    {'YAL022C'}          0    ...    0             0       1000           true
    {'P31382'}    {'YAL023C'}          0    ...    0             0       1000           true
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import get_enzyme_bottlenecks

ec_model.objective = params.bio_rxn
ec_model.objective_direction = "max"
bottlenecks = get_enzyme_bottlenecks(ec_model, top=10)
print(bottlenecks.to_string())
```

```text
            gene  objective_gain  shadow_price      flux     cap_usage  upper_bound  multiple_active
uniprot
P00401     Q0045             0.0     -0.003677  0.001450  1.449856e-06       1000.0             True
P00856     Q0080             0.0     -0.003677  0.001076  1.076193e-06       1000.0             True
P00854     Q0085             0.0     -0.003677  0.005379  5.378931e-06       1000.0             True
P00163     Q0105             0.0     -0.003677  0.048719  4.871874e-05       1000.0             True
P61829     Q0130             0.0     -0.003677  0.014342  1.434246e-05       1000.0             True
P00410     Q0250             0.0     -0.003677  0.000704  7.044122e-07       1000.0             True
P00420     Q0275             0.0     -0.003677  0.000749  7.486244e-07       1000.0             True
P31373   YAL012W             0.0     -0.003677  0.121422  1.214223e-04       1000.0             True
P31381   YAL022C             0.0 ...  0.000000  0.000000e+00       1000.0             True
P31382   YAL023C             0.0 ...  0.000000  0.000000e+00       1000.0             True
```
:::
::::

The result is a table (in Python a DataFrame indexed by UniProt identifier) sorted by `objectiveGain` (Python `objective_gain`). `bottlenecks.Properties.UserData.nResolved` (Python `bottlenecks.attrs["n_resolved"]`) is the number of enzymes that were solved again, and `UserData.activeConstraints` (Python `bottlenecks.attrs["active_constraints"]`) the number of active capacity constraints.

| Column | Content |
| --- | --- |
| `uniprot` (Python: the index), `gene` | the enzyme |
| `objectiveGain` / `objective_gain` | objective after raising the bound minus the objective before; 0 for enzymes not at their bound, for gains below 1e-10 and for solves that are not optimal |
| `shadowPrice` / `shadow_price` | the dual value of the `prot_<id>` metabolite, for reference |
| `flux` | flux of the usage reaction, in mg/gDCW |
| `capUsage` / `cap_usage` | flux divided by the upper bound; NaN when the upper bound is 0 |
| `upperBound` / `upper_bound` | upper bound of the usage reaction, in mg/gDCW |
| `multipleActive` / `multiple_active` | true when another capacity constraint is active at the same optimum: another enzyme at its bound, or `prot_pool_exchange` at its upper bound |

The shadow price is not used for the order. Enzyme-constrained models often have a degenerate optimum, where several constraints are active and the solver gives the dual value to one of them; the shadow price then depends on the basis that the solver returns. Where `multipleActive` (Python `multiple_active`) is true, the shadow price does not describe the effect of the single enzyme. `objectiveGain` (Python `objective_gain`) is computed from a new solve, so it does not depend on the dual values.

In MATLAB, `getEnzymeBottlenecks` maximises the objective. In Python, `objective_gain` is the improvement in the direction of the objective, so it is positive for a maximised objective that rises and for a minimised objective that falls.

When no enzyme is at its usage bound, the function gives a warning that no single enzyme limits the objective. In MATLAB, the warning has the identifier `getEnzymeBottlenecks:noEnzymeAtBound`; in Python, it is logged. Every `objectiveGain` (Python `objective_gain`) is then 0, and the warning states whether the protein pool exchange is at its bound.

## Compute control coefficients

`getConcControlCoeffs` (Python `get_conc_control_coeffs`) raises the upper bound of the usage reaction of each enzyme by `foldChange` (Python `fold_change`) (default 2), solves again, and divides the rise of the objective by the rise of the bound. The result is a rise of the objective per mg/gDCW of enzyme (for growth: per hour per mg/gDCW). It is not normalised to a relative (dimensionless) control coefficient. `flexibilizeEnzConcs` (Python `flexibilize_enz_concs`) uses it to select the enzymes to relax ([Relax proteomics constraints](relaxing-proteomics.md)).

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

<!-- run-examples: skip -->

```matlab
[evaluated, controlCoeffs] = getConcControlCoeffs(ecModel);
[evaluated, controlCoeffs] = getConcControlCoeffs(ecModel, 'method', 'shadow_price');
```
:::
:::{tab-item} 🐍 Python
:sync: python

<!-- run-examples: skip -->

```python
from geckopy import get_conc_control_coeffs

evaluated, control_coeffs = get_conc_control_coeffs(ec_model)
evaluated, control_coeffs = get_conc_control_coeffs(ec_model, method="shadow_price")
```
:::
::::

The option `method` selects how the coefficients are computed. The default `'finite_difference'` solves once per evaluated enzyme after raising its bound. `'shadow_price'` reads the reduced cost of each usage reaction from one solve and checks each nonzero value with one extra solve, because a reduced cost can overestimate the effect at a degenerate optimum; when the solver gives no reduced costs, the function uses `'finite_difference'`. The function raises `getConcControlCoeffs:infeasible` (Python `ValueError`) when the first solve of the model is not optimal.

Both outputs follow the order of the option `proteins`, which is `ec.enzymes` by default. The option `limit` (default 0) selects the enzymes whose usage divided by the upper bound is above that value; with 0, every enzyme with usage is evaluated.

The two rankings differ in what they divide by. With the default `foldChange` (Python `fold_change`) of 2, the bound rises by the bound itself, so the control coefficient is `objectiveGain` (Python `objective_gain`) divided by the upper bound. An enzyme with a small measured concentration therefore ranks higher by control coefficient than by `objectiveGain` (Python `objective_gain`). Use `objectiveGain` (Python `objective_gain`) to find the enzyme whose doubling raises the objective most, and the control coefficient to find the enzyme where each added mg/gDCW raises the objective most. `getConcControlCoeffs` (Python `get_conc_control_coeffs`) does not report whether other constraints are active.

## Find the flux distribution with the least enzyme mass

Parsimonious FBA (pFBA) selects, among the optimal flux distributions, the one with the smallest total flux. `getPfbaEnzymes` (Python `pfba_enzymes`) selects the one with the smallest sum of `usage_prot_*` fluxes, which is the total enzyme mass in mg/gDCW. It solves the model for the current objective (or for the reaction given by `rxnId` (Python `objective`)), keeps the objective at that optimum, and then minimises the sum of the usage fluxes.

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
ecModel = setParam(ecModel, 'obj', params.bioRxn, 1);
solution = getPfbaEnzymes(ecModel);
solution = getPfbaEnzymes(ecModel, 'fractionOfOptimum', 0.9);
usageData = getEnzymeUsage(ecModel, solution.x);
```

`solution` is the result of `solveLP` with the added fields `enzymeUsage` (the minimised sum of the usage fluxes, mg/gDCW) and `objectiveValue` (the value of the original objective).
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import enzyme_usage, pfba_enzymes

ec_model.objective = params.bio_rxn
ec_model.objective_direction = "max"
solution = pfba_enzymes(ec_model)
solution = pfba_enzymes(ec_model, fraction_of_optimum=0.9)
usage = enzyme_usage(ec_model, solution.fluxes)
```

`solution` is a `cobra.Solution`.
:::
::::

`fractionOfOptimum` (Python `fraction_of_optimum`) (default 1.0) lets the objective fall from its optimum by `(1 - fractionOfOptimum * 0.999999)` (Python `(1 - fraction_of_optimum * 0.999999)`) times the absolute value of the optimum. This also holds for a negative optimum, such as a maximised uptake flux. A value below 1 accepts a lower objective for a smaller enzyme mass.

The usage reactions must have a lower bound of 0. MATLAB raises an error when a usage reaction allows reverse flux; Python includes the reverse flux in the minimised sum.

## Troubleshooting

| Problem | Possible reason | Solution |
| --- | --- | --- |
| Warning that no enzyme is at its usage bound, and every `objectiveGain` (Python: `objective_gain`) is 0 | no enzyme has a usage bound that binds; the protein pool or another bound of the model limits the objective, and the warning states whether the pool is at its bound | Read `topAbsUsage` (Python: `top_abs_usage`) for the enzymes that take most of the pool, or constrain enzymes with measured concentrations ([Constrain enzymes with proteomics](proteomics.md)) |
| `multipleActive` (Python: `multiple_active`) is true for the top enzymes | several capacity constraints are active at the same optimum | Use `objectiveGain` (Python: `objective_gain`); the shadow price does not describe a single enzyme here |
| `highCapUsage` (Python: `high_cap_usage`) is empty | no enzyme has a measured concentration as its bound, or none is above the threshold | Constrain enzymes with measured concentrations, or lower `highCapUsage` (Python: `high_cap_usage`) |
| `demandRatio` (Python: `demand_ratio`) is NaN | `ec.concs` has no measured concentration | Load proteomics data with `fillEnzConcs` (Python: `fill_enz_concs`) |
| Error that names light ecModels | the ecModel is a light ecModel | Make a full ecModel |
| In MATLAB, `getPfbaEnzymes` raises an error about a negative lower bound | a `usage_prot_<id>` reaction allows reverse flux | Set the lower bound of the usage reactions to 0 |
| The `usage_prot_*` reactions carry negative flux | the model has these reactions in the reverse direction and was not loaded with `loadEcModel` (Python: `load_ec_model`) | Run `upgradeEcModel` (Python: `upgrade_ec_model`) |

## See also

- [Analyse an ecModel](analysis.md): objectives, flux variability and the other analyses of the flux distribution.
- [Constrain enzymes with proteomics](proteomics.md): the measured concentrations that give the enzymes their own bounds.
- [Relax proteomics constraints](relaxing-proteomics.md): the functions that raise the bounds of the enzymes that limit growth.
- [API reference](../api/index.md) and [MATLAB vs Python](../matlab-vs-python.md): the signature of each function in the table.
