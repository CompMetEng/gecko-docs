---
orphan: true
---

# Citations

## Citing the software

Publications that use GECKO or geckopy cite the paper of the GECKO 3 protocol below, which describes GECKO 3; the changes in GECKO 4 are in [GECKO 3 to GECKO 4](gecko3-to-gecko4.md). A publication also names the version that it used: the version of a GECKO release is in the file `version.txt` of the toolbox, a clone of the `develop` branch is identified by its commit, and the versions of the Python packages geckopy and raven-toolbox are printed by `pip show geckopy raven-toolbox`.

## GECKO 3 protocol

> Chen, Y., Gustafsson, J., Tafur Rangel, A., Anton, M., Domenzain, I.,
> Kittikunapong, C., Li, F., Yuan, L., Nielsen, J. & Kerkhoven, E. J. (2024).
> **Reconstruction, simulation and analysis of enzyme-constrained metabolic
> models using GECKO Toolbox 3.0.** *Nature Protocols* 19: 629-667.
> <https://doi.org/10.1038/s41596-023-00931-7>

## Sources of the *k*{sub}`cat` values

A publication also cites the sources of its *k*{sub}`cat` values. `ec.source` names the source of each value. The default preset uses BRENDA and the predictions of KinForm-H.

### BRENDA

> Chang, A. et al. (2021). **BRENDA, the ELIXIR core data resource in 2021:
> new developments and updates.** *Nucleic Acids Research* 49: D498-D508.
> <https://doi.org/10.1093/nar/gkaa1025>

### KinForm

> Alwer, S. & Fleming, R. M. T. (2026). **KinForm: kinetics-informed feature
> optimised representation models for enzyme *k*{sub}`cat` and *K*{sub}`M`
> prediction.** *npj Systems Biology and Applications* 12: 71.
> <https://doi.org/10.1038/s41540-026-00692-5>

### DLKcat

> Li, F. et al. (2022). **Deep learning-based *k*{sub}`cat` prediction enables
> improved enzyme-constrained model reconstruction.** *Nature Catalysis* 5:
> 662-672.
> <https://doi.org/10.1038/s41929-022-00798-z>

## GECKO 2

> Domenzain, I. et al. (2022). **Reconstruction of a catalogue of
> genome-scale metabolic models with enzymatic constraints using GECKO
> 2.0.** *Nature Communications* 13: 3766.
> <https://doi.org/10.1038/s41467-022-31421-1>

## GECKO 1

> Sánchez, B. J. et al. (2017). **Improving the phenotype predictions of a
> yeast genome-scale metabolic model by incorporating enzymatic
> constraints.** *Molecular Systems Biology* 13: 935.
> <https://doi.org/10.15252/msb.20167411>

## Source code and licence

The source code of the GECKO toolbox is released under the GNU General Public License v3 at [github.com/CompMetEng/GECKO](https://github.com/CompMetEng/GECKO) and archived at [doi.org/10.5281/zenodo.7699818](https://doi.org/10.5281/zenodo.7699818). geckopy, the Python package, is released under the same licence at [github.com/CompMetEng/geckopy](https://github.com/CompMetEng/geckopy). The data of the tutorials are distributed with the code.
