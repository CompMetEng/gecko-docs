"""Report differences between the parameter tables of the guide and of the code.

`docs/guide/model-adapter-parameters.md` documents every key of
`model_adapter.toml` in tables with the columns TOML key, MATLAB parameter,
Default and Description. The toolboxes hold the same three facts in
`adapterParameters.tsv`, which `loadAdapterParams` and geckopy's adapter read,
and each toolbox ships its own copy of that file. A key that is added, renamed
or given another default in a toolbox leaves the page behind, and the page is
where a reader looks for the default.

The script compares three things and lists every difference:

* the copy of `adapterParameters.tsv` in GECKO against the copy in geckopy;
* the keys of the file against the keys on the page;
* the MATLAB name and the default of each key against the row on the page.

A placeholder name of the page, such as `kcat_sources.<name>`, stands for the key
of the file that it names in `ALIASES`.

A page cell gives the default as its first inline code span, so the cell
`` `""` (KEGG is not used) `` has the default `""`. A cell without a leading
code span, such as `none`, means that the key has no default. The two defaults
must then agree: a default in the file that the page does not state, and a
default on the page that the file no longer has, are both reported. The keys of
`PAGE_DEFAULT_ONLY` are exempt, because their default follows from other keys
and the file leaves its column empty.

The alias is applied to the TOML key and to the MATLAB name, so a row that
documents `kcat_sources.<name>` matches the key `kcat_sources` of the file.

A difference in the files or on the page gives exit code 1. Input that cannot
be read, such as a file that does not exist or a line with fewer than three
columns, gives exit code 2.

Usage: python scripts/check_parameters.py [gecko.tsv [geckopy.tsv]]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "docs" / "guide" / "model-adapter-parameters.md"
GECKO_TSV = ROOT / "GECKO" / "src" / "model_adapter" / "adapterParameters.tsv"
GECKOPY_TSV = ROOT / "geckopy" / "src" / "geckopy" / "adapter" / "adapterParameters.tsv"

# The page documents the settings of one source file under a placeholder name.
ALIASES = {"kcat_sources.<name>": "kcat_sources"}

# Keys that the page documents and the file does not hold, with the reason.
PAGE_ONLY = {
    "matlab.params": "the section itself, whose keys are the MATLAB names of parameters that geckopy does not use",
}

# Keys whose default the page states and the file leaves empty, with the reason.
PAGE_DEFAULT_ONLY = {
    "kcat_assignment.preset": "the preset applies when the file gives neither a preset nor stages",
}

CODE = re.compile(r"`([^`]*)`")


class DataError(Exception):
    """Input that cannot be read."""


def read_tsv(path: Path) -> dict[str, tuple[str, str]]:
    """Return {toml_key: (matlab_field, default)} of an adapterParameters.tsv."""
    rows: dict[str, tuple[str, str]] = {}
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        cells = line.split("\t")
        if len(cells) < 3:
            raise DataError(f"{path}:{line_no}: fewer than three columns")
        key = cells[0].strip()
        if line_no == 1:
            if key != "toml_key":
                raise DataError(f"{path}:1: the first line is not the header of the table")
            continue
        if key in rows:
            raise DataError(f"{path}:{line_no}: the key {key} stands twice in the file")
        rows[key] = (cells[1].strip(), cells[2].strip())
    return rows


def read_page(path: Path) -> tuple[dict[str, tuple[str, str, int]], list[str]]:
    """Return {toml_key: (matlab cell, default cell, line number)} and the problems.

    Only tables whose header starts with "TOML key" are read.
    """
    rows: dict[str, tuple[str, str, int]] = {}
    problems: list[str] = []
    in_table = False
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.startswith("|"):
            in_table = False
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells[0] == "TOML key":
            in_table = True
            continue
        if not in_table or set(cells[0]) <= {"-", ":"}:
            continue
        key = CODE.match(cells[0])
        if not key:
            continue
        if len(cells) < 3:
            problems.append(f"{path.name}:{line_no}: the row has fewer than three cells")
            continue
        name = ALIASES.get(key.group(1), key.group(1))
        if name in rows:
            problems.append(
                f"{path.name}:{line_no}: the key {name} is documented twice, "
                f"also on line {rows[name][2]}"
            )
            continue
        rows[name] = (cells[1], cells[2], line_no)
    return rows, problems


def first_code(cell: str) -> str | None:
    """The first inline code span of a cell, if the cell starts with one."""
    match = CODE.match(cell)
    return match.group(1) if match else None


def main(argv: list[str]) -> int:
    gecko = Path(argv[1]) if len(argv) > 1 else GECKO_TSV
    geckopy = Path(argv[2]) if len(argv) > 2 else GECKOPY_TSV
    for path in (PAGE, gecko, geckopy):
        if not path.is_file():
            print(f"{path} does not exist", file=sys.stderr)
            return 2

    problems: list[str] = []
    try:
        code = read_tsv(gecko)
        other = read_tsv(geckopy)
        page, page_problems = read_page(PAGE)
    except DataError as exc:
        print(exc, file=sys.stderr)
        return 2
    problems.extend(page_problems)
    for key in sorted(set(code) | set(other)):
        if key not in other:
            problems.append(f"{geckopy}: the key {key} of {gecko.name} in GECKO is missing")
        elif key not in code:
            problems.append(f"{gecko}: the key {key} of {geckopy.name} in geckopy is missing")
        else:
            for field, mine, theirs in zip(("MATLAB name", "default"), code[key], other[key]):
                if mine != theirs:
                    problems.append(
                        f"{key}: the {field} is {mine!r} in GECKO and {theirs!r} in geckopy"
                    )

    for key, (matlab, default) in sorted(code.items()):
        if key not in page:
            problems.append(f"{PAGE.name}: the key {key} is not documented")
            continue
        page_matlab, page_default, line_no = page[key]
        expected_matlab = matlab or key
        page_matlab_name = first_code(page_matlab)
        page_matlab_name = ALIASES.get(page_matlab_name, page_matlab_name)
        if page_matlab_name != expected_matlab:
            problems.append(
                f"{PAGE.name}:{line_no}: {key} has the MATLAB name {expected_matlab}, "
                f"and the page says {page_matlab}"
            )
        page_value = first_code(page_default)
        if default and page_value != default:
            problems.append(
                f"{PAGE.name}:{line_no}: {key} has the default {default}, "
                f"and the page says {page_default}"
            )
        elif not default and page_value is not None and key not in PAGE_DEFAULT_ONLY:
            problems.append(
                f"{PAGE.name}:{line_no}: {key} has no default in the file, "
                f"and the page says {page_default}"
            )
    for key, (_, _, line_no) in sorted(page.items(), key=lambda item: item[1][2]):
        if key in code or key in PAGE_ONLY:
            continue
        problems.append(f"{PAGE.name}:{line_no}: the key {key} is in no adapterParameters.tsv")

    for problem in problems:
        print(problem)
    print(f"\n{len(problems)} problem(s); {len(code)} keys in the code, {len(page)} on the page.")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
