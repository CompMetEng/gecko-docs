# GECKO documentation: design and content guide

This document is the source of intent. It describes how the site should be designed and what it should contain, not the current state of `develop`. When the site and this document disagree, the site is brought in line, or the decision is recorded here first. New decisions go in the decisions log; resolved items leave "Open questions".

The site follows the `docs-site` standard of [CompMetEng/skills](https://github.com/CompMetEng/skills). Differences from the standard are listed in section 6.

Before any work in this repository, fetch all remotes of the repository and of every submodule. The submodules are updated often and automatically, so a local checkout becomes stale quickly:

```bash
git fetch --all --prune
git checkout develop && git pull --ff-only
git submodule sync --recursive
git submodule update --init --recursive
```

## 1. Purpose

One documentation site for **GECKO**, the MATLAB toolbox, and **geckopy**, its Python port, for reconstructing, simulating and analyzing enzyme-constrained genome-scale metabolic models (ecModels). A user learns a task once and applies it in either language. Readers are researchers who build ecModels from a genome-scale model, and many of them are not native English speakers.

## 2. Principles

- **Both languages together.** MATLAB and Python are presented side by side: paired API entries, and examples in both languages with one switch in the header.
- **Single source of truth.** The API reference is generated from the function help in the toolbox sources, which are git submodules tracking the branches in `.gitmodules`.
- **Low maintenance.** What can be generated is generated at build time. Prose pages are short and have one job.
- **Curated content.** A small set of correct pages is preferred to a large set of stale ones.
- **Literal prose.** The writing rules of `CONTRIBUTING.md` apply to every page, because many readers are not native English speakers.

## 3. Technical foundation

- Sphinx, MyST Markdown, PyData theme, `sphinx-design`, `sphinx-copybutton`. Read the Docs builds with warnings as errors.
- Submodules: `GECKO` (branch `develop`) and `geckopy` (branch `develop`).
- The API reference is generated at build time by `scripts/gen_api_pages.py`, called from `docs/conf.py`. The scripts in `scripts/` are copies of `docs-site/scripts` in CompMetEng/skills; what is specific to this site is in `scripts/project.yml`, `scripts/curated_pairs.yml`, `scripts/known_names.txt` and `scripts/check_parameters.py`, which compares the parameter tables of `docs/guide/model-adapter-parameters.md` with the `adapterParameters.tsv` of both toolboxes. A change to a script that comes from the plugin is made in the plugin first.
- `.github/workflows/docs-build.yml` runs `scripts/check_site.py`, the name check, the parameter check, the build with `-W` and the link check.

## 4. Site structure

- **Menu**: Install and upgrade, Guide, Reference. A fourth entry, Defaults and evidence, is added when the first study is public. The pages that the menu does not hold (release notes, Citations) are in the footer.
- **Home** (`docs/index.md`), in this order, as on raven-docs:
  - a tagline, and the banner above the page, which names the documented version, says that it is a pre-release, names the stable version with the way to install it, and links the upgrade page and the release notes;
  - *Installation*: one way per language, in the tabs MATLAB and Python. The Python tab says why `pip install` needs the version specifier. The MATLAB tab says that GECKO needs RAVEN 3 and that the Add-On installs GECKO 3. One link leads to the page Install and upgrade, which has the other ways;
  - *Where to start*: one line per kind of reader, with links;
  - *All tasks*: every guide page by group, from the toctrees of `docs/guide/index.md` (`docs/_ext/task_list.py`);
  - *Help*: the discussions and the issues of both repositories.

  The home page holds no paper, no licence text and no DOI: the papers and the way to cite are on the page Citations.
- **Footer** of every page: the release notes of both toolboxes, their repositories, Citations, the link to the Kerkhoven lab (<https://www.kerkhovenlab.eu>) with the mark of the lab, and a link to raven-docs with its icon.
- **Install and upgrade** (`docs/installation/`): the sub-headings are Requirements, Install, Verify, Upgrade, Remove and Solver, in the order that the reader needs them. The solver section says why GLPK is not recommended for ecModels. The pages *GECKO 3 to GECKO 4* and *Upgrade a GECKO 3 project* are below it in the menu.
- **Guide** (`docs/guide/`), in five groups: *Foundations*; *Build an ecModel, step by step* and *Tune when growth is too low*, which are one path in the order of the work, with a default for each step; *Adapt to a condition, tissue or strain* and *Use the ecModel*, whose pages start from a finished ecModel. The groups are the captions of the toctrees in the guide index, which lists the pages with one sentence each, then says how the examples are checked, then has the notes. A decision page sets out the options (what each needs and changes), gives a recommendation where a source supports one, and then the procedure of each option. The guide describes GECKO 4 only; the two upgrade pages describe the changes against GECKO 3. Below its first paragraph, a page has the lines *Needs*, *Default* and *Next* (`page-place`); *Default* stands only where the code has a default, and *Next* can name a condition. The Introduction and the YAML, project folder, model adapter and kcat assignment pages explain a concept or a format and are marked `<!-- docs-site: concept-page -->`, so they need no function table.
- **Workflow** (`docs/guide/workflow.md`): the order of the guide pages as one Mermaid diagram per language, with a PDF of each diagram (`docs/_static/workflow-matlab.pdf`, `workflow-python.pdf`).
- **Reference** (`docs/api/`): the index, then two groups. *Functions* has *Find a function* (`docs/find-a-function.md`, with every function name of GECKO and geckopy and the names of GECKO 3 that changed, from `scripts/former_names.yml`), the generated MATLAB pages by folder and Python pages by package, and *GECKO and geckopy*. The entry of a function links to its counterpart, to the guide pages that use it and to its source file. *Project and model files* has the pages on the project folder, the parameters, the kcat stages and the YAML format.
- **Release notes** (`docs/release-notes/`): the notes of GECKO and of geckopy, reached from the footer and the banner.
- **Citations** (`docs/references.md`), reached from the footer: how to cite the software, then the papers.
- **Moved pages**: a page that is renamed, merged or removed gets an entry in `redirects` in `docs/conf.py`, so that its address keeps working.
- **Links to raven-docs** use the intersphinx inventory of that site. The inventory is optional: a build that cannot fetch it warns and does not fail.

## 5. Conventions

- In the source, a pair of examples is a `sphinx-design` tab set with the labels "MATLAB" and "Python", MATLAB first. `docs/_ext/site_language.py` builds it as two named blocks. Tab sets with other labels, such as the install tabs, stay tabs and follow the language. The install tabs are labelled `MATLAB (git)`, `MATLAB (Add-Ons)`, `Python (pip)` and `Python (git)`, with MATLAB first.
- In text, the Python name follows the MATLAB name as "`name` (Python `name`)", in which only the name of the chosen language is shown after a choice. In a table cell or another bracket the form is `name` / `name`, which is shown as one name in the same way. A list of names has one bracket with the same number of names, "`a`, `b` and `c` (Python `a`, `b` and `c`)". A longer note is written as "(Python: ...)" or "(MATLAB: ...)" and is hidden when the other language is chosen, so the sentence is complete without it.
- A fact that holds for one language stays in the shared text and names the language ("In MATLAB, ..."). `:::{difference} SUMMARY` explains a difference that needs more than a sentence. `:::{matlab} SENTENCE` and `:::{python} SENTENCE` hold a part of a page that exists in one language; the sentence tells the reader of the other language what to use.
- On the API pages and the installation pages of one toolbox, the switch links to the page of the other language.
- A troubleshooting row names the error identifier when one exists, so that a search for the identifier finds the row. There is no page of common errors.
- MATLAB `camelCase` and Python `snake_case` are paired by normalised name; pairs that differ are in `scripts/curated_pairs.yml`.
- Functions that resolve to cobrapy are marked with the cobrapy badge.
- Prose follows `CONTRIBUTING.md`. No mention of AI tools.

## 6. Differences from the standard

| Difference | Reason |
| --- | --- |
| `sphinx.ext.mathjax` in `extensions` | the Introduction contains equations |
| `sphinxcontrib.mermaid` in `extensions`, with `mermaid-zoom.js` | the workflow overview is a Mermaid diagram |
| `custom.css` has rules for the workflow diagrams, and `conf.py` sets the grey Mermaid theme | raven-docs has no diagrams; all other rules are the same in both sites |
| The Functions table calls its last column "Note" and the troubleshooting section is a table (Problem, Possible reason, Solution) | raven-docs uses "Purpose" and a warning admonition; each site keeps one form |

## 7. Open questions

- **Most examples are not run by the workflow.** `.github/workflows/examples.yml` runs four guide pages. The other pages need the database files of the tutorial or a long tuning; their output is from one run by hand, which each page states.

## 8. Decisions log

- 2026-10-24: the site follows the `docs-site` standard. `requirements-sphinx.txt` is `requirements.txt` and `gen_api_pages_sphinx.py` is `gen_api_pages.py`. The brand colours are `#43684B` for tabs and borders and `#2D6E3B` for links, with `#5F936A` and `#87d398` in dark mode, set as `--pst-color-primary`, `--pst-color-link` and `--site-accent`. Logos and the favicon are in `docs/_static` only, with a white logo for dark mode. The API pages use the numpydoc rendering and show signatures.
- 2026-10-24: Read the Docs and CI build with `-W`. The submodule update opens a pull request against `develop` instead of pushing to it.
- 2026-10-24: `docs/_static/gecko-logo-white.png`, the logo for dark mode, was made from `gecko-logo.png` by making every pixel white and keeping the alpha channel, the way `gecko-icon-white.png` was made. The maintainer accepted it. The unused `gecko-icon-color.png` and `gecko-icon-white.png` of the former `docs/assets` folder were removed and are in the history.
- **Broken links and code owner:** `.github/workflows/link-issue.yml` checks the external links every Wednesday and keeps one open issue labelled `broken-links` with the broken ones; it closes the issue when none is broken. `.github/CODEOWNERS` names `@edkerk` as the owner of the repository, who is asked to review every pull request.
- **Rules for every session:** `CLAUDE.md` holds the baseline rules of the `craft` plugin, `.claude/settings.json` enables the `craft` and `docs-site` plugins and turns on the hooks in `.githooks`, and `.github/workflows/repo-hygiene.yml` runs `.github/scripts/repo_hygiene.py` on every pull request. They refuse a tool author, trailer, mention, branch name or pull request footer.
- 2026-11-11: the guide no longer follows the order of the GECKO 3 Nature Protocols pipeline. GECKO 4 is configured by `model_adapter.toml`, and `assignKcats` replaces the manual steps of gathering, merging and applying kcats, so most of the work is choosing settings. The guide has one quick-path page and one page per decision; each page was written from the code, not edited from the earlier pages.
- 2026-11-11: the table of approximate timings is dropped, because it had no source. The workflow diagrams of the GECKO 3 protocol are dropped as well; on 2026-11-13 the page `guide/workflow.md` was written again with diagrams in the order of the guide pages, with `docs/_static/workflow-matlab.pdf`, `workflow-python.pdf` and `workflow-overview.png`. The page stays.
- 2026-11-11: the guide calls `sensitivityTuning` the standard kcat tuning (it needs one maximum growth rate) and `cmaesKcatTuning` the advanced kcat tuning (it fits maximum growth rates and exchange fluxes of one or more conditions). They are alternatives; neither is called legacy. The API category of `src/kcat_tuning` is named kcat tuning.
- 2026-11-11: DLKcat predictions are described as coming from the DLKcat method of OpenKineticsPredictor, which `kcatsFromDLKcat` uses when `data/DLKcat.tsv` does not exist; the local Docker run is described as the older method in one admonition.
- 2026-11-11: the guide describes KinForm-H as the default OpenKineticsPredictor method, which the presets' `okp` stage uses, as GECKO and geckopy set it. Where the guide cites the measured comparison of the presets, it states that KinForm-H was not compared separately. Functions that GECKO deprecates (`updateProtPool`, `mergeDLKcatAndFuzzyKcats`, adapter classes) appear on guide pages only in troubleshooting, and on the migration page.
- 2026-11-23: landing page and navigation. The home page holds no paper, no licence text and no source-code section; the papers and a "How to cite" paragraph are on the references page. The home sections are Installation, Features, Quick start, Documentation and Help, in this order, with the install tabs and the Documentation cards of section 4. A banner names the stable version and links the upgrade page and the release notes. The footer holds the link to the lab and the link to raven-docs. Installation is at the root of the sidebar before the guide, and the navbar label of the migration pages is "Migration". The quick start links out for the model it loads. Links to raven-docs use its intersphinx inventory, and a missing inventory is a warning. The troubleshooting form (table), the Functions table header ("Note") and the `(Python: name)` parentheticals stay as they are. The guide pages do not get a page of common errors. The licence of GECKO and geckopy is the GNU General Public License v3. The pages of this repository carry no cluster commands.
- 2026-12-22: site style. The text is set in STIX Two Text; menus, tables and the function entries are set in Source Sans 3, and code in Inconsolata. The fonts are stored in `docs/_static/fonts`. The header is `#25502F` in light mode and `#1B3F25` in dark mode with white text. Links and the current entry are `#2D6E3B` (dark mode `#87D398`), and strings in code have the colour of the other site. All other text is black or grey, and warnings have an amber line and a triangle. A linked function name is a link in the code font; code without a link has no colour and no box. Tables have three rules and columns that follow their content. A long line of code continues on the next line with an arrow in the margin, and a printed table scrolls. An output block that follows a code block has the label "Output". The banner is one line. The header has the search field, the colour mode and the two repositories by name. Between 960 and 1079 px of window width it leaves out the repositories, because the menu takes the room. The footer shows the icon of the other site in white in dark mode. `custom.css` is the same in raven-docs and gecko-docs except for the block of project colours and the workflow diagrams, which gecko-docs adds, and `docs/_ext/site_style.py` is the same in both. The brand colour for tabs and borders is no longer separate from the link colour.
- 2026-12-22: switch between MATLAB and Python. The header has one button with the names MATLAB and Python. Both names are highlighted when the page shows both languages, and a click changes from both to MATLAB, to Python and to both again. Both are shown until the reader chooses. After a choice, the example in the other language is one closed line below the shown example, and a name written as "`name` (Python `name`)" is shown as one name. `docs/_static/language-sync.js` stores the choice in `localStorage` under `docs-language`, so it holds on the next pages, in other browser tabs and on later visits; `?lang=matlab`, `?lang=python` or `?lang=both` in an address shows a page in that language and does not change the stored choice. This replaces the tabs at each example.
- 2026-12-23: function reference. *Find a function* replaces the page *MATLAB vs Python*, as in raven-docs. It adds the functions that only geckopy has and the names of GECKO 3, and has a field that filters its tables. The former address redirects.
- 2026-12-23: project files. *Project folder and data files* describes the folder of a project and every file in it; the page *GECKO 4 project format* is merged into it, and the sections of `model_adapter.toml` are on *Model adapter parameters*. The page *Executed examples* is a section of the guide index, and an output that the workflow does not check says so where it is shown. The former addresses of the guide and of the first site redirect.
- 2026-12-23: organisation. The menu has three entries in place of six, the guide has five groups in place of five sections with one group of 14 decisions, and the home page lists all tasks in place of 12 cards, as on raven-docs. Pages have titles that name the task. The page *Migration* and the index of the release notes redirect. The addresses of all other pages are the same.
- 2026-12-23: the lines *Needs*, *Default* and *Next* replace the closed box with a diagram on 14 guide pages. *The workflow as a diagram* keeps the full diagram.
- 2026-12-25: closed boxes. Two passages with background measurements are in a closed box: the comparison of the four samplers (*Objectives, flux ranges and sampling*) and the BRENDA median and maximum (*Choose the kcat sources*). The open text above the box states the result that the reader needs. The BRENDA section now starts with the size of the difference.
