# Find engineering targets

Flux scanning with enforced objective function (FSEOF) finds the reactions whose flux changes with the production of a compound. `ecFSEOF` (Python `ec_fseof`) returns reaction and gene targets for the production of a compound by an ecModel, each with a suggested action: over-express, knock down or knock out.

:::{div} page-place

Needs
: an ecModel that reaches the growth rate of the organism, with an exchange reaction for the product.

:::

## Functions

| MATLAB | Python | Note |
| --- | --- | --- |
| `ecFSEOF` | `ec_fseof` | flux scanning with enforced objective function on an ecModel |
| `removeGenes` (RAVEN) | `Gene.knock_out` | remove a gene and block the reactions that need it |
| `addNewRxnsToEC` | `add_new_rxns_to_ec` | add reactions and their enzymes to an ecModel |
| `setKcatForReactions` | `set_kcat_for_reactions` | set `ec.kcat` of named reactions |
| `applyKcatConstraints` | `apply_kcat_constraints` | write `ec.kcat` into the stoichiometry |

## Setup

The examples use the ecModel and the model adapter parameters `params`, loaded as in the setup of [Analyse an ecModel](analysis.md#setup). The biomass reaction is read from the model adapter. Set the bounds of the condition, such as the medium and the uptake rate of the carbon source, before the scan ([Load and simulate an ecModel](basic-model-operations.md)).

The other names in the examples are placeholders for values of the project:

| MATLAB | Python | Value |
| --- | --- | --- |
| `prodTargetRxn` | `prod_target_rxn` | identifier of the production reaction, for example the exchange reaction of the product |
| `csRxn` | `cs_rxn` | identifier of the uptake reaction of the carbon source |

The examples load the ecModel of the `full_ecModel` tutorial and use ethanol (`r_1761`) as the product and glucose (`r_1714`) as the carbon source:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
adapter  = ModelAdapterManager.setDefault('ecMyModel');
params   = adapter.getParameters();
ecModel  = loadEcModel();        % models/ecModel.yml
ecModel  = setParam(ecModel, 'obj', params.bioRxn, 1);
prodTargetRxn = 'r_1761';
csRxn         = 'r_1714';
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
prod_target_rxn = "r_1761"
cs_rxn = "r_1714"
```
:::
::::

## Target selection

`ecFSEOF` (Python `ec_fseof`) first finds the production at maximum growth and the maximum production. It then fixes the production reaction at `nSteps` (Python `n_steps`) evenly spaced values (default 16) from the first to 90 % of the second. At each value it maximises growth and then minimises the total flux. A reaction is a target when the absolute Pearson correlation between its absolute flux and the enforced production is at least `corrThreshold` (Python `correlation_threshold`), by default 0.9. The scan covers the reactions with a gene rule, except those that use the standard enzyme ([Choose the *k*{sub}`cat` sources](kcat-sources.md)). The `usage_prot_*` reactions take part in the scan and are left out of the result.

Each target reaction gets an action from the slope of its absolute flux:

| Slope | Absolute flux at the last step | Action |
| --- | --- | --- |
| positive | any | `OE` (over-express) |
| negative | at most 1e-8 | `KO` (knock out) |
| negative | above 1e-8 | `KD` (knock down) |

A gene gets one action from its target reactions. When these reactions have one action, the gene keeps it, also when the gene is essential. When they have different actions, the gene gets `OE` if one of them is `OE`, otherwise `KO` if the gene is not essential, otherwise `KD`. A gene is essential when growth is infeasible or below 1e-8 without the gene, with the production fixed at the last value of the scan. Removing the gene blocks every reaction whose gene rule is false without it, including the usage reaction of an enzyme that no other gene codes for. A gene is also essential when this blocks a reaction with a positive lower bound. The test is the same for a light ecModel.

When the production at maximum growth is not below 90 % of the maximum production, there is no range to scan, and the function raises an error.

## Run the scan

The output is the first eight gene targets. The MATLAB output is from one run with Gurobi and is [not checked automatically](index.md#executed-examples). The order of genes with the same slope, such as `ENO1` and `GPM1`, depends on the solver, and the Python output shows these two rows as `...`:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

<!-- run-examples: skip -->

```matlab
fseof = ecFSEOF(ecModel, prodTargetRxn, csRxn, 'nSteps', 16, 'outputFile', true);
fseof.geneTargets(1:8, :)
```

```text
WARNING: Carbon source lower bound was set to -1000, but the uptake rate after
model optimization is -28.8003.
ecFSEOF results stored at:
...ecMyModel/output
ans =
  8x5 cell array
    {'YOL086C'}    {'ADH1' }    {[1.0059]}    {'OE'}    {0x0 double }
    {'YLR044C'}    {'PDC1' }    {[0.9970]}    {'OE'}    {'essential'}
    {'YAL038W'}    {'CDC19'}    {[0.9642]}    {'OE'}    {'essential'}
    {'YGR254W'}    {'ENO1' }    {[0.9631]}    {'OE'}    {'essential'}
    {'YKL152C'}    {'GPM1' }    {[0.9631]}    {'OE'}    {'essential'}
    {'YCR012W'}    {'PGK1' }    {[0.9616]}    {'OE'}    {'essential'}
    {'YJL052W'}    {'TDH1' }    {[0.9616]}    {'OE'}    {'essential'}
    {'YDR454C'}    {'GUK1' }    {[0.5930]}    {'OE'}    {'essential'}
```

`rxnTargets` and `transportTargets` list the target reactions with identifier, name, absolute slope, gene rule, equation and action. `fseof.v_matrix` holds the flux of each target reaction at each step. The columns of `geneTargets` are gene, short name, mean absolute slope, action and essentiality. With `outputFile` set to `true`, the function writes `ecFSEOF_genes.tsv`, `ecFSEOF_rxns.tsv` and `ecFSEOF_transporter.tsv` to the `output` folder of the project.
:::
:::{tab-item} 🐍 Python
:sync: python

```python
from geckopy import ec_fseof

result = ec_fseof(ec_model, prod_target_rxn, cs_rxn, n_steps=16)
result.gene_targets.head(8)
```

```text
      gene   name     slope action essentiality     reactions
0  YOL086C   ADH1  1.005894     OE               r_2115_EXP_2
1  YLR044C   PDC1  0.997035     OE    essential  r_0959_EXP_2
2  YAL038W  CDC19  0.964212     OE    essential  r_0962_EXP_1
...
...
5  YCR012W   PGK1  0.961563     OE    essential        r_0892
6  YJL052W   TDH1  0.961563     OE    essential  r_0486_EXP_2
7  YDR454C   GUK1  0.592978     OE    essential        r_0330
```

`result.targets` is one DataFrame with the reaction targets first and the transport targets after them (column `transport`), each group ordered by the column `score`. The column `target_type` holds the action of each reaction. `result.gene_targets` has the columns `gene`, `name`, `slope` (mean absolute slope), `action`, `essentiality` and `reactions`. `result.scan` holds the fluxes at each step. `ec_fseof` writes no files; `result.targets.to_csv(...)` writes the table. The biomass reaction is read from `ec_model.adapter`, or from the argument `bio_rxn`. The argument `cs_rxn` can be left out; the check of the uptake is then not made.
:::
::::

The label `essential` does not show that a gene is essential for growth alone, because the production is fixed in the test. Without the fixed production, the ecModel grows after the knock-out of each of the eight genes in the output except `GUK1`: the growth rate is 0.37 1/h without `PDC1` and 0.07 1/h without `PGK1`, and 0.41 1/h without a knock-out.

Check the mechanism of a target before it is used. `GUK1` is a target of the example because its reaction is part of a cycle that removes ATP: two kinase reactions convert dGMP to dGTP with 2 ATP, dGTP is hydrolysed to dGMP and diphosphate, and diphosphate is hydrolysed to phosphate. The cycle consumes the ATP that the production of ethanol makes in excess of the need of the cell. The glucose uptake is not limited in the example and reaches 129 mmol/gDCW/h at the last step, so the ATP excess and the flux of the cycle are high. For the targets of a measured condition, set the lower bound of `csRxn` (Python `cs_rxn`) to the measured uptake rate before the scan.

The transport reactions are listed apart from the other target reactions, and each of the two groups is ordered by the product of the absolute slope and the absolute correlation. The gene targets have one row per gene of the target reactions, ordered by the mean absolute slope of these reactions. The function warns when the lower bound of `csRxn` (Python `cs_rxn`) is below the uptake at maximum growth, that is, when the uptake does not reach its bound.

## Test a target in the ecModel

A target of the scan is a suggestion. Simulating the change in the ecModel shows what it costs and whether the ecModel still grows.

### Knock out a gene

`removeGenes` (RAVEN) blocks every reaction whose gene rule is false without the gene, and so does `knock_out` in Python. The example removes `YLR044C` (`PDC1`), the first target of the scan that is marked essential, without a fixed production:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
ecModel  = setParam(ecModel, 'obj', params.bioRxn, 1);
sol = solveLP(ecModel);
fprintf('growth: %.4f 1/h\n', sol.f);

knockOut = removeGenes(ecModel, {'YLR044C'});     % PDC1
sol = solveLP(knockOut);
fprintf('growth without PDC1: %.4f 1/h\n', sol.f);
```

```text
growth: 0.4110 1/h
growth without PDC1: 0.3706 1/h
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
ec_model.objective = params.bio_rxn
print(f"growth: {ec_model.slim_optimize():.4f} 1/h")

with ec_model as model:
    model.genes.get_by_id("YLR044C").knock_out()        # PDC1
    print(f"growth without PDC1: {model.slim_optimize():.4f} 1/h")
```

```text
growth: 0.4110 1/h
growth without PDC1: 0.3706 1/h
```
:::
::::

The ecModel grows at 0.3706 1/h without `PDC1`, where it grows at 0.4110 1/h with it, so the gene is not essential for growth. It is marked `essential` in the scan because the production of ethanol is fixed there. In Python the `with` block restores the bounds of the model at its end; `removeGenes` returns a new model and leaves its input unchanged.

### Add an enzyme

`addNewRxnsToEC` (Python `add_new_rxns_to_ec`) adds reactions with their enzymes. A new reaction starts with a *k*{sub}`cat` of 0, which gives it no enzyme coefficient and so no protein cost, and the pathway then looks better than it is. `setKcatForReactions` (Python `set_kcat_for_reactions`) and `applyKcatConstraints` (Python `apply_kcat_constraints`) set and apply the *k*{sub}`cat`; `assignKcats` (Python `assign_kcats`) does the same from a row in `data/kcats/custom.tsv` ([Set custom *k*{sub}`cat` values](custom-kcats.md)).

The example adds the lactate dehydrogenase of *Bos taurus* ([P19858](https://www.uniprot.org/uniprotkb/P19858), 36,598 Da) and a transport reaction that moves (S)-lactate out of the cell, which yeast-GEM does not have. It then maximises the lactate exchange `r_1551` at a glucose uptake of 10 mmol/gDCW/h and a growth rate of at least 0.1 1/h, before and after a *k*{sub}`cat` of 1 1/s. The *k*{sub}`cat` is an example value and not a measurement of this enzyme:

::::{tab-set}
:::{tab-item} Ⓜ️ MATLAB
:sync: matlab

```matlab
newRxns.rxns      = {'LDH'; 'LACtex'};
newRxns.rxnNames  = {'L-lactate dehydrogenase'; '(S)-lactate transport'};
newRxns.equations = {'pyruvate[c] + NADH[c] + H+[c] => (S)-lactate[c] + NAD[c]'; ...
                     '(S)-lactate[c] => (S)-lactate[e]'};
newRxns.grRules   = {'LDHA'; ''};
newEnzymes.enzymes = {'P19858'};
newEnzymes.genes   = {'LDHA'};
newEnzymes.mw      = 36598;

[producer, rxnsAdded, enzAdded] = addNewRxnsToEC(ecModel, newRxns, newEnzymes);
fprintf('added reactions: %s | enzymes: %s\n', ...
    strjoin(rxnsAdded, ', '), strjoin(enzAdded, ', '));

producer = setParam(producer, 'lb', 'r_1714', -10);
producer = setParam(producer, 'lb', params.bioRxn, 0.1);
producer = setParam(producer, 'obj', 'r_1551', 1);
sol = solveLP(producer);
fprintf('lactate, kcat 0:  %.2f mmol/gDCW/h\n', sol.f);

producer = setKcatForReactions(producer, 'LDH', 1);
producer = applyKcatConstraints(producer);
sol = solveLP(producer);
fprintf('lactate, kcat 1:  %.2f mmol/gDCW/h\n', sol.f);
```

```text
added reactions: LDH, LACtex | enzymes: P19858
lactate, kcat 0:  17.92 mmol/gDCW/h
lactate, kcat 1:  7.58 mmol/gDCW/h
```
:::
:::{tab-item} 🐍 Python
:sync: python

```python
import cobra
from geckopy import NewEnzyme, add_new_rxns_to_ec, set_kcat_for_reactions

producer = ec_model.copy()
pyruvate = producer.metabolites.get_by_id("s_1399")
nadh = producer.metabolites.get_by_id("s_1203")
proton = producer.metabolites.get_by_id("s_0794")
nad = producer.metabolites.get_by_id("s_1198")
lactate_c = producer.metabolites.get_by_id("s_0063")
lactate_e = producer.metabolites.get_by_id("s_0064")

ldh = cobra.Reaction("LDH", name="L-lactate dehydrogenase")
ldh.add_metabolites({pyruvate: -1, nadh: -1, proton: -1, lactate_c: 1, nad: 1})
ldh.gene_reaction_rule = "LDHA"
transport = cobra.Reaction("LACtex", name="(S)-lactate transport")
transport.add_metabolites({lactate_c: -1, lactate_e: 1})

added = add_new_rxns_to_ec(producer, [ldh, transport],
                          [NewEnzyme(enzyme="P19858", gene="LDHA", mw=36598)])
print(f"added reactions: {', '.join(added.rxns_added)} | "
      f"enzymes: {', '.join(added.enz_added)}")

producer.reactions.get_by_id("r_1714").lower_bound = -10
producer.reactions.get_by_id(params.bio_rxn).lower_bound = 0.1
producer.objective = "r_1551"
print(f"lactate, kcat 0:  {producer.slim_optimize():.2f} mmol/gDCW/h")

set_kcat_for_reactions(producer, ["LDH"], 1.0, apply=True)
print(f"lactate, kcat 1:  {producer.slim_optimize():.2f} mmol/gDCW/h")
```

```text
added reactions: LDH, LACtex | enzymes: P19858
lactate, kcat 0:  17.92 mmol/gDCW/h
lactate, kcat 1:  7.58 mmol/gDCW/h
```
:::
::::

Without a *k*{sub}`cat`, the lactate production reaches 17.92 mmol/gDCW/h, the limit that the carbon and the redox balance allow. With a *k*{sub}`cat` of 1 1/s, the enzyme takes mass from the protein pool and the production falls to 7.58 mmol/gDCW/h. The enzyme of a new reaction needs its molecular weight; `calculateMW` (Python `calculate_mw`) computes it from the sequence. A new gene whose UniProt accession the ecModel already has joins that enzyme instead of adding one.

Over-expression, the third action of the scan, has no agreed representation in an ecModel: raising the bound of a usage reaction above the measured concentration states an amount that was not measured.

## Troubleshooting

| Problem | Possible reason | Solution |
| --- | --- | --- |
| `ecFSEOF` (Python `ec_fseof`) returns no targets | no reaction reaches `corrThreshold` (Python: `correlation_threshold`) | Lower the threshold, or check the bounds of the production and carbon source reactions |
| Error `ecFSEOF:noRange` (Python `ValueError`): there is no range to scan | the production at maximum growth is not below 90 % of the maximum production | Check the bounds of the production reaction and of the carbon source reaction |
| In MATLAB, `ecFSEOF` does not finish with the solver GLPK | GLPK does not end the linear problem of a gene knock-out with which the ecModel does not grow | Select Gurobi with `setRavenSolver('gurobi')`, or HiGHS with `setRavenSolver('highs')`, which took 23 minutes on the tuned ecModel of the `full_ecModel` tutorial |
| Warning about the lower bound of the carbon source | the uptake at maximum growth does not reach the lower bound of the carbon source reaction | Set the lower bound to the uptake rate of the condition |

## See also

- [Objectives, flux ranges and sampling](analysis.md): the other analyses of an ecModel and the shared setup.
- [Enzyme usage and bottlenecks](enzyme-usage.md): the enzymes that a flux distribution uses and the enzymes that limit the objective.
- [API reference](../api/index.md): the signature of each function in the table.
