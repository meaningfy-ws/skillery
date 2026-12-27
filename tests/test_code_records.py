"""The component rows are held to the code (change own-code-architecture, D-1, DEC-4).

`problems(root)` returns one line per fault between the Python files under `tools/` and `skills/`
and the rows of `components.csv` and `nodes.csv`. Each fault is named on a temporary tree, which
takes the tables' headers from the repository, so the test holds no second copy of the schema.
"""

import csv
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = "architecture/modules/architecture/examples"
CODE_ROOTS = ("tools", "skills")
PATH_ROOTS = (*CODE_ROOTS, "mods")

# the temporary tree with no fault: one script, a row without paths (as a bundle row), a row whose
# two paths hold the same file (one with a trailing slash), and the node that row names
SCRIPT = "tools/thing/run.py"
BUNDLE = ("C-91", "", "")
HOLDER = ("C-92", "tools/thing/ tools/thing/run.py", "DN-91")
NODE = "DN-91"


def read(root: Path, table: str) -> list[dict]:
    with (root / EXAMPLES / table).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _held(root: Path, row: dict, paths: list[str], lines: list[str]) -> list[Path]:
    held = []
    for path in paths:
        parts = Path(path).parts
        if len(parts) < 2 or parts[0] not in PATH_ROOTS:
            lines.append(f"{row['id']}: package: {path} is not inside tools/, skills/ or mods/")
        elif not (root / path).exists():
            lines.append(f"{row['id']}: package: {path} does not exist")
        else:
            held.append(Path(path))
    return held


def _unheld(root: Path, holders: list, lines: list[str]) -> None:
    for code_root in CODE_ROOTS:
        for found in (root / code_root).rglob("*.py"):
            file = found.relative_to(root)
            above = (file, *file.parents)
            ids = [row_id for row_id, held in holders if any(path in above for path in held)]
            if not ids:
                lines.append(f"{file.as_posix()}: no component row names it")
            elif len(ids) > 1:
                lines.append(f"{file.as_posix()}: named by {' and '.join(ids)}")


def problems(root: Path) -> list[str]:
    """One line per fault of design.md D-1, sorted; an empty list when the rows cover the code."""
    lines = []
    holders = []
    named = set()
    for row in read(root, "components.csv"):
        paths = [path.rstrip("/") for path in row["package"].split()]
        nodes = row["runs_on"].split()
        named.update(nodes)
        if not paths:
            continue
        if not nodes:
            lines.append(f"{row['id']}: runs_on: names no node")
        holders.append((row["id"], _held(root, row, paths, lines)))
    _unheld(root, holders, lines)
    for node in read(root, "nodes.csv"):
        if node["id"] not in named:
            lines.append(f"{node['id']}: no component runs on it")
    return sorted(lines)


def write_table(tree: Path, table: str, rows: list[dict]) -> None:
    with (ROOT / EXAMPLES / table).open(encoding="utf-8", newline="") as handle:
        header = next(csv.reader(handle))
    target = tree / EXAMPLES / table
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=header, restval="")
        writer.writeheader()
        writer.writerows(rows)


def test_records_cover_the_code():
    assert problems(ROOT) == []


@pytest.mark.parametrize(
    ("files", "components", "nodes", "line"),
    [
        pytest.param(
            [SCRIPT, "tools/newthing/run.py"],
            [BUNDLE, HOLDER],
            [NODE],
            "tools/newthing/run.py: no component row names it",
            id="no-row",
        ),
        pytest.param(
            [SCRIPT],
            [BUNDLE, HOLDER, ("C-93", "tools/thing", NODE)],
            [NODE],
            "tools/thing/run.py: named by C-92 and C-93",
            id="two-rows",
        ),
        pytest.param(
            [SCRIPT],
            [BUNDLE, HOLDER, ("C-93", "tools/gone", NODE)],
            [NODE],
            "C-93: package: tools/gone does not exist",
            id="path-gone",
        ),
        pytest.param(
            [SCRIPT],
            [BUNDLE, HOLDER, ("C-93", "tools", NODE)],
            [NODE],
            "C-93: package: tools is not inside tools/, skills/ or mods/",
            id="whole-root",
        ),
        pytest.param(
            [SCRIPT],
            [BUNDLE, (HOLDER[0], HOLDER[1], "")],
            [],
            "C-92: runs_on: names no node",
            id="no-node",
        ),
        pytest.param(
            [SCRIPT],
            [BUNDLE, HOLDER],
            [NODE, "DN-92"],
            "DN-92: no component runs on it",
            id="unnamed-node",
        ),
    ],
)
def test_each_fault_is_named(tmp_path, files, components, nodes, line):
    for file in files:
        (tmp_path / file).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / file).write_text("", encoding="utf-8")
    (tmp_path / "skills").mkdir()
    write_table(
        tmp_path,
        "components.csv",
        [
            {"id": row_id, "package": package, "runs_on": runs_on}
            for row_id, package, runs_on in components
        ],
    )
    write_table(tmp_path, "nodes.csv", [{"id": node} for node in nodes])

    assert problems(tmp_path) == [line]
