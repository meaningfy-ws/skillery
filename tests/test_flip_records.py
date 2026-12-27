"""flip_records.py (the template): the archive step, on copies of the sample project (design D-4, D-9).

The properties are the invariants INV-1 and INV-2 of the change `source-changes`.
"""

import contextlib
import csv
import importlib.util
import io
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from hypothesis import given, settings
from hypothesis import strategies as st

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/project-setup/assets/templates/quality/flip_records.py"
FIXTURE = ROOT / "tests/fixtures/sample-project"
EXAMPLES = "architecture/modules/architecture/examples"
CHANGES = "openspec/changes"
ARCHIVED = "2026-12-22-add-cache"


def project(tmp_path: Path, archived: bool = True) -> Path:
    """A copy of the sample project that holds the change add-cache, archived or still open."""
    root = tmp_path / "project"
    shutil.copytree(FIXTURE, root)
    folder = f"archive/{ARCHIVED}" if archived else "add-cache"
    (root / CHANGES / folder).mkdir(parents=True)
    return root


def run(root: Path, change: str = "add-cache") -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), change, str(root / EXAMPLES), str(root / CHANGES)],
        capture_output=True,
        text=True,
        check=False,
    )


def table(root: Path, name: str) -> Path:
    return root / EXAMPLES / name


def append(root: Path, name: str, *lines: str) -> None:
    with table(root, name).open("ab") as handle:
        handle.write("".join(f"{line}\n" for line in lines).encode())


def snapshot(root: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in (root / EXAMPLES).iterdir()}


PRESENT_DR3 = b"DR-3,Every request is logged with its id,present,,Maria Ionescu,2026-12-21,checked,make test-request-log,Audit,,,\n"
PLANNED_DR3 = "DR-3,Every request is logged,planned,add-cache,Maria Ionescu,2026-12-22,checked,make test-log,Audit,"
PLANNED_DR8 = "DR-8,Answers are cached,planned,add-cache,Maria Ionescu,2026-12-22,checked,make test-cache,Operations,"


def test_flip_worked_example(tmp_path):
    root = project(tmp_path)
    append(
        root,
        "decisions.csv",
        "ADR-0002,Cache answers,present,,Maria Ionescu,2026-12-22,reviewed,Why,,,ADR-0001",
    )
    append(root, "drivers.csv", PLANNED_DR3, PLANNED_DR8)
    table(root, "drivers.csv").chmod(0o644)
    before = snapshot(root)

    result = run(root)

    assert (result.returncode, result.stderr) == (0, "")
    assert result.stdout.splitlines() == [
        "drivers.csv: DR-3: planned -> present, replaces present",
        "drivers.csv: DR-8: planned -> present",
    ]
    expected = before["drivers.csv"].replace(f"{PLANNED_DR3}\n".encode(), b"")
    expected = expected.replace(
        PRESENT_DR3, f"{PLANNED_DR3}\n".replace(",planned,", ",present,").encode()
    )
    expected = expected.replace(
        PLANNED_DR8.encode(), PLANNED_DR8.replace(",planned,", ",present,").encode()
    )
    assert snapshot(root) == {
        **before,
        "drivers.csv": expected,
    }  # DR-2, ADR-0001 and ADR-0002 untouched
    assert table(root, "drivers.csv").stat().st_mode & 0o777 == 0o644


def assert_refused(root: Path, message: str, change: str = "add-cache") -> None:
    before = snapshot(root)
    result = run(root, change)
    assert (result.returncode, result.stdout) == (2, "")
    assert result.stderr.strip() == message
    assert snapshot(root) == before


def test_flip_refuses(tmp_path):
    root = project(tmp_path)
    append(root, "drivers.csv", PLANNED_DR8)
    for bad in ("", "Add-Cache", "add_cache", "../add-cache", "add-cache\n"):
        assert_refused(root, "records-flip: CHANGE=<id> is required", bad)
    assert_refused(root, "records-flip: cache is not archived", "cache")

    (root / CHANGES / "add-cache").mkdir()
    assert_refused(root, "records-flip: add-cache is not archived")
    (root / CHANGES / "add-cache").rmdir()

    last = table(root, "zz.csv")
    last.write_bytes(b"id,status,realised_by\nZ-1,planned,x\nZ-1,draft,\n")
    assert_refused(root, "zz.csv: Z-1: duplicate id")
    last.write_bytes(b"id,status,realised_by\nZ-1,present,\nZ-1,present,\n")
    assert_refused(root, "zz.csv: Z-1: duplicate id")
    last.write_bytes(b"id,status,realised_by\nZ-1,caf\xe9,\n")
    assert_refused(root, f"{last}: cannot parse")


def test_flip_refuses_a_repeated_header_cell(tmp_path):
    root = project(tmp_path)
    append(root, "drivers.csv", PLANNED_DR8)
    table(root, "zz.csv").write_bytes(
        b"id,status,realised_by,status\nZ-1,draft,add-cache,planned\n"
    )
    assert_refused(root, "zz.csv: status: repeated header cell")


def test_flip_names_the_table_it_cannot_write(tmp_path, monkeypatch, capsys):
    root = project(tmp_path)
    append(root, "drivers.csv", PLANNED_DR8)
    last = table(root, "zz.csv")
    last.write_bytes(b"id,status,realised_by\nZ-1,planned,add-cache\n")
    module = load()
    replace = module.os.replace

    def full_disk(source, target):
        if Path(target) == last:
            raise OSError(28, "No space left on device")
        replace(source, target)

    arguments = ["flip", "add-cache", str(root / EXAMPLES), str(root / CHANGES)]
    with monkeypatch.context() as patched:
        patched.setattr(module.os, "replace", full_disk)
        assert module.main(arguments) == 2
    out, err = capsys.readouterr()
    assert out == "drivers.csv: DR-8: planned -> present\n"
    assert err == f"{last}: cannot write: No space left on device; running it again is safe\n"
    assert not list((root / EXAMPLES).glob("*.tmp"))

    assert module.main(arguments) == 0
    assert capsys.readouterr().out == "zz.csv: Z-1: planned -> present\n"


def test_flip_skips_a_table_without_the_three_columns(tmp_path):
    root = project(tmp_path)
    table(root, "notes.csv").write_bytes(b"id,status\nN-1,planned\nN-1,planned\n")
    before = snapshot(root)
    result = run(root)
    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")
    assert snapshot(root) == before


def test_flip_without_a_tables_folder_does_nothing(tmp_path):
    root = project(tmp_path)
    shutil.rmtree(root / "architecture")
    result = run(root)
    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")


def test_flip_reads_every_table(tmp_path):
    root = project(tmp_path)
    table(root, "nodes.csv").write_bytes(b"id,status,realised_by\nDN-2,planned,add-cache\n")
    result = run(root)
    assert (result.returncode, result.stdout) == (0, "nodes.csv: DN-2: planned -> present\n")
    assert (
        table(root, "nodes.csv").read_bytes() == b"id,status,realised_by\nDN-2,present,add-cache\n"
    )


# --- INV-1 and INV-2 -----------------------------------------------------------------------------

HEADER = ["id", "title", "status", "realised_by"]
TITLES = st.text(alphabet=["a", "Z", " ", ",", '"', "\n", "\r", "\x0c", "\u2028", "é"], max_size=8)
ENDS = st.sampled_from(["\n", "\r\n", "\r"])


def render(cells: list[str], quote_all: bool = False) -> str:
    buffer = io.StringIO()
    csv.writer(
        buffer, lineterminator="\r\n", quoting=csv.QUOTE_ALL if quote_all else csv.QUOTE_MINIMAL
    ).writerow(cells)
    return buffer.getvalue()[:-2]


@st.composite
def tables(draw) -> tuple[bytes, bytes, list[str]]:
    """One table: (bytes before the step, bytes expected after it, ids the step reports)."""
    records = [(HEADER, draw(st.booleans()), None)]  # (cells, quoted, kind of the record)
    for number in range(draw(st.integers(0, 4))):
        record = f"R-{number}"
        kind = draw(st.sampled_from(["keep", "new", "replace", "other"]))
        if kind in ("keep", "replace"):
            records.append(([record, draw(TITLES), "present", ""], draw(st.booleans()), "present"))
        if kind in ("new", "replace", "other"):
            owner = "add-rate-limit" if kind == "other" else "add-cache"
            records.append(([record, draw(TITLES), "planned", owner], draw(st.booleans()), kind))
    records = [records[0], *draw(st.permutations(records[1:]))]
    ends = [draw(ENDS) for _ in records]
    if draw(st.booleans()):
        ends[-1] = ""
    mark = "\ufeff" if draw(st.booleans()) else ""

    replacing = {cells[0]: cells for cells, _, kind in records if kind == "replace"}
    after, reported = [], []
    for (cells, quoted, kind), end in zip(records, ends, strict=False):
        text = render(cells, quoted)
        if kind in ("new", "replace"):
            reported.append(cells[0])
        if kind == "replace":
            continue
        if kind == "new":
            text = render([*cells[:2], "present", cells[3]])
        if kind == "present" and cells[0] in replacing:
            planned = replacing[cells[0]]
            text = render([*planned[:2], "present", planned[3]])
        after.append(text + end)
    before = [
        render(cells, quoted) + end for (cells, quoted, _), end in zip(records, ends, strict=False)
    ]
    return (mark + "".join(before)).encode(), (mark + "".join(after)).encode(), reported


TABLE_SETS = st.dictionaries(st.sampled_from(["a.csv", "b.csv", "c.csv"]), tables(), min_size=1)


def load():
    spec = importlib.util.spec_from_file_location("flip_records", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@contextlib.contextmanager
def flipper(table_set: dict):
    """Write the tables and an archived add-cache; yield (tables folder, step returning its lines)."""
    module = load()
    with tempfile.TemporaryDirectory() as folder:
        examples = Path(folder) / "examples"
        changes = Path(folder) / "changes"
        examples.mkdir()
        (changes / "archive" / ARCHIVED).mkdir(parents=True)
        for name, (before, _, _) in table_set.items():
            (examples / name).write_bytes(before)

        def step() -> list[str]:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                assert module.main(["flip", "add-cache", str(examples), str(changes)]) == 0
            return out.getvalue().split("\n")[:-1]

        yield examples, step


@settings(deadline=None)
@given(TABLE_SETS)
def test_flip_changes_only_its_rows(table_set):
    with flipper(table_set) as (examples, step):
        printed = step()
        for name, (_, after, _) in table_set.items():
            assert (examples / name).read_bytes() == after
    assert [line.split(": ")[:2] for line in printed] == [
        [name, record] for name in sorted(table_set) for record in table_set[name][2]
    ]


@settings(deadline=None)
@given(TABLE_SETS)
def test_flip_twice_is_flip_once(table_set):
    with flipper(table_set) as (examples, step):
        step()
        once = {path.name: (path.read_bytes(), path.stat().st_ino) for path in examples.iterdir()}
        assert step() == []
        assert {
            path.name: (path.read_bytes(), path.stat().st_ino) for path in examples.iterdir()
        } == once
