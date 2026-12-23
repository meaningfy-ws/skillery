"""The copy step that turns the use case files into Antora pages (generated-views D-6, D-7)."""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

ROOT = Path(__file__).resolve().parents[1]
TPL = ROOT / "skills/project-setup/assets/templates"
SCRIPT = TPL / "docs/stage_use_cases.py"

HEADER = "id,title,status,realised_by,read_by,read_on,confirmation_strength,confirmation,file,refines"
TABLE = "architecture/modules/architecture/examples/use-cases.csv"
NAV = "modules/architecture/nav-use-cases.adoc"
PAGES = "modules/architecture/pages/use-cases"


def row(id_: str, status: str, file: str) -> str:
    return f"{id_},Title,{status},,,,,,{file},"


def spec(folder: str) -> str:
    return f"architecture/use-cases/{folder}/spec.md"


def seed(repo: Path, rows: list[str] | None, folders: tuple[str, ...] = (), *, encoding: str = "utf-8",
         header: str = HEADER) -> None:
    """A repository root with its use case table (none when `rows` is None) and use case files."""
    table = repo / TABLE
    table.parent.mkdir(parents=True, exist_ok=True)
    table.unlink(missing_ok=True)
    if rows is not None:
        table.write_bytes("".join(f"{line}\n" for line in [header, *rows]).encode(encoding))
    for folder in folders:
        path = repo / spec(folder)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(f"# UC-W1 {folder}\n\n## Purpose\nOne line of {folder}.\n".encode())


def run(repo: Path, out: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), str(repo / TABLE), str(repo), str(out)],
                          capture_output=True, text=True, check=False)


def pages(out: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in (out / PAGES).glob("*")}


def test_pages_and_navigation(tmp_path):
    repo, out = tmp_path / "repo", tmp_path / "out"
    seed(repo, [row("UC-W2", "present", spec("ship-order")), row("UC-W1", "present", spec("place-order")),
                row("UC-B1.1", "present", spec("place-order"))], ("place-order", "ship-order"))

    done = run(repo, out)

    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")
    assert pages(out) == {f"{name}.adoc": (repo / spec(name)).read_bytes()
                          for name in ("place-order", "ship-order")}
    assert (out / NAV).read_bytes() == (b"* Use cases\n** xref:use-cases/place-order.adoc[]\n"
                                        b"** xref:use-cases/ship-order.adoc[]\n")
    assert not list(out.rglob("antora.yml"))


@pytest.mark.parametrize("rows", [None, []], ids=["table-absent", "header-only"])
def test_no_rows(tmp_path, rows):
    repo, out = tmp_path / "repo", tmp_path / "out"
    seed(repo, rows)

    done = run(repo, out)

    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")
    assert (out / NAV).read_bytes() == b""
    assert pages(out) == {}


@pytest.mark.parametrize(("rows", "header", "line"), [
    ([row("UC-W1", "present", "openspec/specs/a/spec.md")], HEADER, "use-cases.csv: UC-W1: file: "),
    ([row("UC-W1", "draft", "architecture/use-cases/../spec.md")], HEADER, "use-cases.csv: UC-W1: file: "),
    ([row("UC-W1", "present", "architecture/use-cases/a/../../x/spec.md")], HEADER, "use-cases.csv: UC-W1: file: "),
    ([row("UC-W1", "present", spec("gone"))], HEADER, "use-cases.csv: UC-W1: file: "),
    ([row("UC-W1", "present", spec("a")).replace(",", ";")], HEADER.replace(",", ";"), "use-cases.csv: header: id: "),
], ids=["other-form", "parent-folder", "nested-parent", "missing-present", "semicolons"])
def test_refusals(tmp_path, rows, header, line):
    repo, out = tmp_path / "repo", tmp_path / "out"
    seed(repo, rows, header=header)

    done = run(repo, out)

    assert done.returncode == 1, done.stderr
    assert done.stderr.startswith(line), done.stderr
    assert len(done.stderr.splitlines()) == 1
    assert not out.exists()


def test_refusals_not_utf8(tmp_path):
    repo, out = tmp_path / "repo", tmp_path / "out"
    seed(repo, ["UC-W1,café,present,,,,,,,"], encoding="latin-1")

    done = run(repo, out)

    assert done.returncode == 2
    assert done.stderr == f"stage-use-cases: cannot read {repo / TABLE}\n"
    assert not out.exists()


def test_byte_order_mark_is_read(tmp_path):
    repo, out = tmp_path / "repo", tmp_path / "out"
    seed(repo, [row("UC-W1", "present", spec("a"))], ("a",), encoding="utf-8-sig")

    done = run(repo, out)

    assert done.returncode == 0, done.stderr
    assert set(pages(out)) == {"a.adoc"}


@pytest.mark.parametrize("status", ["planned", "draft"])
def test_planned_file_missing_is_skipped(tmp_path, status):
    repo, out = tmp_path / "repo", tmp_path / "out"
    seed(repo, [row("UC-W1", "present", spec("a")), row("UC-W2", status, spec("later"))], ("a",))

    done = run(repo, out)

    assert (done.returncode, done.stderr) == (0, "")
    assert set(pages(out)) == {"a.adoc"}
    assert b"later" not in (out / NAV).read_bytes()


FOLDERS = ("a", "b-2", "c")
STATE = st.tuples(
    st.lists(st.tuples(st.sampled_from(FOLDERS), st.sampled_from(["present", "planned"])), max_size=5),
    st.sets(st.sampled_from(FOLDERS)),
)


@settings(max_examples=25, deadline=None)
@given(first=STATE, second=STATE)
def test_pages_match_the_table(first, second):
    """INV-3: whatever the last build left, `<out>` holds one page per distinct existing file."""
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder) / "out"
        for number, (rows, present_files) in enumerate((first, second)):
            repo = Path(folder) / f"repo{number}"
            # a present row always has its file: a missing one is a refusal, tested above
            files = present_files | {name for name, status in rows if status == "present"}
            seed(repo, [row(f"UC-W{i}", status, spec(name)) for i, (name, status) in enumerate(rows)],
                 tuple(files))

            done = run(repo, out)

            assert done.returncode == 0, done.stderr
            expected = sorted({name for name, _ in rows if name in files})
            assert sorted(pages(out)) == [f"{name}.adoc" for name in expected]
