"""Sphinx configuration for the GECKO documentation.

`.readthedocs.yaml` builds from this file; requirements.txt lists the Python
dependencies this build needs. The standard is the `docs-site` plugin of
CompMetEng/skills; a difference from the template is listed in DESIGN.md.
"""

from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "_ext"))

project = "GECKO"
copyright = "CompMetEng"
author = "Chen, Gustafsson, Tafur Rangel et al."

extensions = [
    "myst_parser",
    "sphinx_design",
    "sphinx_copybutton",
    # For a Python side that builds on cobrapy: scripts/autolink.py links
    # cobrapy names through this inventory.
    "sphinx.ext.intersphinx",
    "site_style",  # _ext/site_style.py: tab labels, long names and code lines
    "site_language",  # _ext/site_language.py: the examples in MATLAB and Python and the switch in the header
    "task_list",  # _ext/task_list.py: the list of all guide pages on the home page
    "redirects",  # _ext/redirects.py: the former address of a page that was moved
    # The GECKO introduction has equations ($$ ... $$): dollarmath below parses
    # them into math nodes and this extension renders them with MathJax.
    "sphinx.ext.mathjax",
    # The workflow diagrams of the guide are Mermaid flowcharts.
    "sphinxcontrib.mermaid",
]

# Former page: the page that has its content now.
redirects = {
    "matlab-vs-python": "find-a-function",
    "gecko4-project-format": "guide/data-folder-files",
    "migrate": "gecko3-to-gecko4",
    "release-notes/index": "release-notes/gecko",
    "guide/executed-examples": "guide/index#about-the-examples",
    # The guide before November 2026.
    "guide/getting-started": "guide/first-ecmodel",
    "guide/building-ec-model": "guide/ecmodel-structure#build-the-ecmodel",
    "guide/gecko-light": "guide/ecmodel-structure#full-or-light-ecmodel",
    "guide/gathering-kcats": "guide/kcat-sources#gather-the-source-files",
    "guide/applying-kcats": "guide/kcat-sources#assign-the-kcat-values",
    "guide/growth-rate-tuning": "guide/standard-tuning",
    "guide/tuning-against-experimental-data": "guide/evotune",
    "guide/advanced-tuning": "guide/evotune",
    "guide/proteomics-integration": "guide/proteomics",
    "guide/relaxing-constraints": "guide/relaxing-proteomics",
    "guide/simulation-and-analysis": "guide/analysis",
    "guide/enzyme-usage-and-bottlenecks": "guide/enzyme-usage",
    # The first site, whose addresses ended in a slash.
    "introduction/index": "guide/introduction",
    "migration/index": "gecko3-to-gecko4",
    "troubleshooting/index": "guide/index",
    "anticipated-results/index": "guide/first-ecmodel",
    "stage0-preparation/index": "guide/first-ecmodel",
    "stage1-structure-expansion/index": "guide/ecmodel-structure",
    "stage2-kcat-integration/index": "guide/kcat-sources",
    "stage3-model-tuning/index": "guide/kcat-tuning",
    "stage4-proteomics/index": "guide/proteomics",
    "stage5-simulation-analysis/index": "guide/analysis",
}

# Diagram height follows the content (the default of 500 px would shrink a tall flowchart).
mermaid_height = "auto"
# Scroll-wheel zoom and drag-to-pan in the page and in the full-screen view
# (static/mermaid-zoom.js limits the wheel in the page to Ctrl or Cmd).
mermaid_d3_zoom = True
# Grey diagrams; custom.css sets the colours of the site.
mermaid_light_theme = "neutral"

intersphinx_mapping = {"cobra": ("https://cobrapy.readthedocs.io/en/latest/", None)}


def _inventory_reachable(base: str) -> bool:
    """True when base + objects.inv can be fetched; a miss prints a note only."""
    try:
        # Read the Docs answers the default Python user agent with 403.
        request = urllib.request.Request(base + "objects.inv", headers={"User-Agent": "sphinx"})
        urllib.request.urlopen(request, timeout=10).close()
    except OSError as err:
        print(f"note: inventory {base} unreachable ({err}); links to it stay plain text", file=sys.stderr)
        return False
    return True


# raven-docs is the sibling site: guide pages link to its pages through its
# inventory. Sphinx fails a strict build on an unreachable inventory and the
# warning has no name to suppress, so the inventory is added only when it can
# be fetched. A link of the form inv:raven:... to a missing inventory then
# stays plain text.
if _inventory_reachable("https://raven-docs.readthedocs.io/en/latest/"):
    intersphinx_mapping["raven"] = ("https://raven-docs.readthedocs.io/en/latest/", None)
suppress_warnings = ["intersphinx.external"]

source_suffix = {".md": "markdown"}
root_doc = "index"

myst_enable_extensions = [
    "colon_fence",  # the ::: directive spelling used throughout the site
    "deflist",
    "attrs_inline",
    "dollarmath",
]
myst_heading_anchors = 4
# Straight quotes stay straight: the API pages quote MATLAB and Python
# literals such as 'rxns', which must paste back into code unchanged.
smartquotes = False

exclude_patterns = [
    "_build",
    "conf.py",
]

# External links that reject crawlers go here, each with the reason.
linkcheck_ignore: list[str] = [
    # The API pages link every function to its source file. The generator takes the
    # files from the submodules, so the weekly check does not request them.
    r"https://github\.com/CompMetEng/[\w-]+/blob/",
    # These sites answer the link checker with 403 but open in a browser.
    r"https://doi\.org/10\.1128/spectrum\.01705-23",  # ASM journals
    r"https://doi\.org/10\.3390/biom12010065",  # MDPI
    r"https://doi\.org/10\.1021/bi00432a017",  # ACS journals
    r"https://doi\.org/10\.1093/nar/gkaa1025",  # Oxford University Press
    r"https://doi\.org/10\.1128/AEM\.64\.11\.4226-4233\.1998",  # ASM journals
    r"https://mathworks\.com/.*",  # MathWorks
]
linkcheck_timeout = 20
linkcheck_retries = 2

html_theme = "pydata_sphinx_theme"
# pydata-sphinx-theme's own template appends "-- {{ project }}" to whatever
# html_title is, so the project name must not be repeated here.
html_title = "GECKO documentation"
html_favicon = "_static/gecko-icon.png"
html_static_path = ["_static"]
# site-footer.html is the footer of every page.
templates_path = ["_templates"]
html_css_files = ["custom.css"]
# language-sync.js changes and remembers the language of the examples.
html_js_files = [
    "language-sync.js",
    "mermaid-zoom.js",
    # Page-view statistics of GoatCounter, which sets no cookies.
    (
        "https://gc.zgo.at/count.js",
        {"async": "async", "data-goatcounter": "https://gecko-docs.goatcounter.com/count"},
    ),
]
# The source pages are generated MyST files, not something a reader can edit.
html_show_sourcelink = False

# The switch links these pages to each other. The API pages are paired by function.
language_partners = {
    "api/matlab/index": "api/python/index",
    "api/python/index": "api/matlab/index",
}

html_theme_options = {
    # language-switch.html is the switch between MATLAB and Python.
    "navbar_start": ["navbar-logo", "language-switch"],
    "show_nav_level": 1,
    "navigation_depth": 4,
    # Only the active path expands.
    "collapse_navigation": True,
    "show_toc_level": 2,
    "use_edit_page_button": False,
    "icon_links": [
        {
            "name": "GECKO (MATLAB) on GitHub",
            "url": "https://github.com/CompMetEng/GECKO",
            "icon": "fa-brands fa-github",
            "type": "fontawesome",
        },
        {
            "name": "geckopy (Python) on GitHub",
            "url": "https://github.com/CompMetEng/geckopy",
            "icon": "fa-brands fa-github",
            "type": "fontawesome",
        },
    ],
    "navbar_align": "left",
    "header_links_before_dropdown": 4,
    # repositories.html names the two repositories of icon_links in the header.
    "navbar_end": ["theme-switcher", "repositories"],
    # The header and both lists stay in view while the page scrolls.
    "back_to_top_button": False,
    # One footer: the pages that the menu does not hold, the lab and the sibling site. The theme's copyright and
    # Sphinx version lines are left out.
    "footer_start": ["site-footer"],
    "footer_center": [],
    "footer_end": [],
    # The wordmark carries the project name, so there is no navbar logo text.
    # custom.css shows both in white, because the header is dark in both modes.
    "logo": {
        "image_light": "_static/gecko-logo.png",
        "image_dark": "_static/gecko-logo-white.png",
    },
    "announcement": (
        "Pre-release GECKO <strong>4.0.0b3</strong>: the API may change before 4.0.0. "
        "Stable: GECKO <strong>3.2.5</strong>, a MATLAB Add-On. "
        '<a href="{upgrade}">Upgrade a GECKO 3 project</a> '
        '<a href="{release_notes}">Release notes</a>'
    ),
}

# The left column holds the list of pages only; the home page has none.
html_sidebars = {"index": [], "**": ["sidebar-nav-bs.html"]}

html_context = {
    "default_mode": "auto",
}


def setup(app):
    """Generate the API reference and link the guide pages to it.

    The generator collects from the tracked submodules and writes static pages
    before Sphinx's own file discovery runs; scripts/autolink.py then links
    function names on the guide pages.
    """
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
    import autolink
    import gen_api_pages

    gen_api_pages.generate(Path(__file__).resolve().parent)

    def link_announcement(app, pagename, templatename, context, doctree):
        """Point the announcement to the upgrade page and the release notes from every page."""
        announcement = context.get("theme_announcement")
        if announcement:
            for key, target in (
                ("{upgrade}", "gecko3-upgrade-project"),
                ("{release_notes}", "release-notes/gecko"),
            ):
                announcement = announcement.replace(key, context["pathto"](target))
            context["theme_announcement"] = announcement

    def add_filter(app, pagename, templatename, context, doctree):
        """Load the filter of the tables on the page Find a function."""
        if pagename == "find-a-function":
            app.add_js_file("find-a-function.js")

    app.connect("html-page-context", link_announcement)
    app.connect("html-page-context", add_filter)
    return autolink.setup(app)
