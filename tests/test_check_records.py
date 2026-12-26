"""check_records.py (the template, run as a script) on copies of the sample project's records.

Design D-1 to D-5, D-9; tests assert table, record, field and exit code, never message text.
No skip marker: LinkML is a dependency of the repository's tests (D-10).
"""

import csv
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/project-setup/assets/templates/quality/check_records.py"
SCHEMA = ROOT / "quality/architecture-records/records.yaml"
FIXTURE = ROOT / "tests/fixtures/sample-project/architecture"
EXAMPLES = "modules/architecture/examples"


def run(arch: Path, schema: Path = SCHEMA, python_args: tuple = ()) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, *python_args, str(SCRIPT), str(arch), str(schema)],
        capture_output=True,
        text=True,
    )


def lines(result: subprocess.CompletedProcess) -> list[tuple[str, str, str]]:
    """Each output line as (table, record, field)."""
    out = []
    for line in result.stdout.splitlines():
        table, record, field, *_ = line.split(": ", 3)
        out.append((table, record, field))
    return out


def copy_set(tmp_path: Path) -> Path:
    """The sample's records and the files its rows name, outside architecture/ too."""
    arch = tmp_path / "architecture"
    shutil.copytree(FIXTURE, arch)
    shutil.copytree(FIXTURE.parent / "contracts", tmp_path / "contracts")
    return arch


def table(arch: Path, name: str) -> Path:
    return arch / EXAMPLES / name


def read_table(arch: Path, name: str) -> tuple[list[str], list[dict]]:
    with table(arch, name).open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader.fieldnames), list(reader)


def write_table(arch: Path, name: str, header: list[str], rows: list[dict]) -> None:
    with table(arch, name).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=header, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def change(arch: Path, name: str, record: str, **cells) -> None:
    """Set cells on the first row with this id (a value None adds nothing: use '')."""
    header, rows = read_table(arch, name)
    header += [column for column in cells if column not in header]
    for row in rows:
        if row["id"] == record:
            row.update(cells)
            break
    else:
        raise AssertionError(f"no row {record} in {name}")
    write_table(arch, name, header, rows)


def append(arch: Path, name: str, **cells) -> None:
    header, rows = read_table(arch, name)
    rows.append({column: cells.get(column, "") for column in header})
    write_table(arch, name, header, rows)


def new_driver(**cells) -> dict:
    base = {
        "title": "A new driver",
        "status": "draft",
        "confirmation_strength": "checked",
        "confirmation": "make test-new",
    }
    return {**base, **cells}


def test_valid_set_passes():
    result = run(FIXTURE)
    assert (result.stdout, result.stderr, result.returncode) == ("", "", 0)
    _, rows = read_table(FIXTURE, "drivers.csv")
    assert [r["status"] for r in rows if r["id"] == "DR-7"] == ["present", "planned"]


# (table, the columns the sample fills in at least one row)
NEW_COLUMNS = [
    ("risks.csv", ("kind", "priority", "measure", "concerns", "mitigated_by")),
    ("components.csv", ("runs_on",)),
    ("stakeholders.csv", ("expectation",)),
    ("contracts.csv", ("guarded_by",)),
    ("drivers.csv", ("owned_by", "priority")),
]


@pytest.mark.parametrize(("name", "columns"), NEW_COLUMNS, ids=[case[0] for case in NEW_COLUMNS])
def test_sample_fills_each_new_column(name, columns):
    _, rows = read_table(FIXTURE, name)
    assert [column for column in columns if not any(row.get(column) for row in rows)] == []


def test_no_folder_passes(tmp_path):
    result = run(tmp_path / "absent")
    assert (result.stdout, result.returncode) == ("", 0)


def test_no_examples_folder_passes(tmp_path):
    (tmp_path / "architecture").mkdir()
    assert run(tmp_path / "architecture").returncode == 0


def test_header_only_table_passes(tmp_path):
    arch = copy_set(tmp_path)
    header, _ = read_table(arch, "drivers.csv")
    write_table(arch, "drivers.csv", header, [])
    result = run(arch)
    assert (result.stdout, result.returncode) == ("", 0)


def test_missing_title_fails(tmp_path):
    arch = copy_set(tmp_path)
    change(arch, "drivers.csv", "DR-3", title="")
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("drivers.csv", "DR-3", "title")]


def test_wrong_status_fails(tmp_path):
    arch = copy_set(tmp_path)
    change(arch, "drivers.csv", "DR-4", status="done")
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("drivers.csv", "DR-4", "status")]


def test_planned_without_change_fails(tmp_path):
    arch = copy_set(tmp_path)
    change(arch, "drivers.csv", "DR-2", realised_by="")
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("drivers.csv", "DR-2", "realised_by")]


def test_missing_confirmation_fails(tmp_path):
    arch = copy_set(tmp_path)
    change(arch, "drivers.csv", "DR-6", confirmation="")
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("drivers.csv", "DR-6", "confirmation")]


def test_use_case_file_outside_architecture_fails(tmp_path):
    arch = copy_set(tmp_path)
    change(arch, "use-cases.csv", "UC-W1", file="docs/use-cases/x.md")
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("use-cases.csv", "UC-W1", "file")]


def test_extra_cell_fails(tmp_path):
    arch = copy_set(tmp_path)
    with table(arch, "rules.csv").open("a", encoding="utf-8") as f:
        f.write("XC-2,t,present,,Maria Ionescu,2026-12-21,reviewed,why,surplus\n")
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("rules.csv", "row 2", "cells")]


def test_unknown_column_fails(tmp_path):
    arch = copy_set(tmp_path)
    header, rows = read_table(arch, "drivers.csv")
    rows[2]["colour"] = "red"
    write_table(arch, "drivers.csv", [*header, "colour"], rows)
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("drivers.csv", "DR-3", "colour")]


def test_empty_header_cell_fails(tmp_path):
    arch = copy_set(tmp_path)
    path = table(arch, "risks.csv")
    path.write_text(
        path.read_text(encoding="utf-8").replace("id,title", "id,,title", 1), encoding="utf-8"
    )
    result = run(arch)
    assert result.returncode == 1
    assert [(t, r) for t, r, _ in lines(result)] == [("risks.csv", "header")]


def test_repeated_header_cell_fails(tmp_path):
    arch = copy_set(tmp_path)
    path = table(arch, "risks.csv")
    path.write_text(
        path.read_text(encoding="utf-8").replace("id,title", "id,title,title", 1), encoding="utf-8"
    )
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("risks.csv", "header", "title")]


def test_present_without_reader_fails(tmp_path):
    arch = copy_set(tmp_path)
    change(arch, "drivers.csv", "DR-3", read_by="")
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("drivers.csv", "DR-3", "read_by")]


def test_appended_planned_without_change_fails(tmp_path):
    arch = copy_set(tmp_path)
    append(
        arch,
        "drivers.csv",
        id="DR-8",
        **new_driver(status="planned", read_by="Maria Ionescu", read_on="2026-12-21"),
    )
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("drivers.csv", "DR-8", "realised_by")]


def new_use_case(**cells) -> dict:
    base = {
        "title": "A new use case",
        "status": "draft",
        "confirmation_strength": "checked",
        "confirmation": "make test-new",
        "file": "architecture/use-cases/process-request/spec.md",
    }
    return {**base, **cells}


def test_duplicate_id_fails(tmp_path):
    arch = copy_set(tmp_path)
    append(arch, "drivers.csv", id="DR-1", **new_driver())
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("drivers.csv", "DR-1", "id")]


def test_white_row_refines_fails(tmp_path):
    arch = copy_set(tmp_path)
    append(arch, "use-cases.csv", id="UC-W2", refines="UC-W1", **new_use_case())
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("use-cases.csv", "UC-W2", "refines")]


def test_refines_blue_target_fails(tmp_path):
    arch = copy_set(tmp_path)
    change(arch, "use-cases.csv", "UC-B1.1", refines="UC-W1 UC-B1.1")
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("use-cases.csv", "UC-B1.1", "refines")]


def test_second_present_row_fails(tmp_path):
    arch = copy_set(tmp_path)
    append(
        arch,
        "drivers.csv",
        id="DR-7",
        **new_driver(status="present", read_by="Maria Ionescu", read_on="2026-12-21"),
    )
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("drivers.csv", "DR-7", "id")]


def test_status_flip_duplicate_fails(tmp_path):
    arch = copy_set(tmp_path)
    header, rows = read_table(arch, "drivers.csv")
    planned = [r for r in rows if r["id"] == "DR-7" and r["status"] == "planned"][0]
    planned["status"] = "present"
    write_table(arch, "drivers.csv", header, rows)
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("drivers.csv", "DR-7", "id")]


def test_dangling_reference_fails(tmp_path):
    arch = copy_set(tmp_path)
    append(arch, "drivers.csv", id="DR-9", shapes="ADR-0099", **new_driver())
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("drivers.csv", "DR-9", "shapes")]


def test_deleted_target_fails(tmp_path):
    arch = copy_set(tmp_path)
    header, _ = read_table(arch, "decisions.csv")
    write_table(arch, "decisions.csv", header, [])
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("drivers.csv", "DR-2", "shapes")]


def test_missing_target_table_fails(tmp_path):
    arch = copy_set(tmp_path)
    table(arch, "decisions.csv").unlink()
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("drivers.csv", "DR-2", "shapes")]


def test_wrong_target_kind_fails(tmp_path):
    arch = copy_set(tmp_path)
    change(arch, "drivers.csv", "DR-2", shapes="C-1")
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("drivers.csv", "DR-2", "shapes")]


def test_one_schema_file():
    listed = subprocess.run(
        ["git", "ls-files", "*records.yaml"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.split()
    assert listed == ["quality/architecture-records/records.yaml"]


def test_reader_not_on_list_fails(tmp_path):
    arch = copy_set(tmp_path)
    change(arch, "drivers.csv", "DR-3", read_by="epic-planner")
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("drivers.csv", "DR-3", "read_by")]


def test_appended_row_unknown_reader_fails(tmp_path):
    arch = copy_set(tmp_path)
    append(
        arch,
        "drivers.csv",
        id="DR-8",
        **new_driver(status="present", read_by="Nobody Listed", read_on="2026-12-21"),
    )
    result = run(arch)
    assert result.returncode == 1
    assert lines(result) == [("drivers.csv", "DR-8", "read_by")]


def test_reader_removed_from_list_fails(tmp_path):
    arch = copy_set(tmp_path)
    (arch / "readers.txt").write_text("Someone Else\n", encoding="utf-8")
    result = run(arch)
    assert result.returncode == 1
    found = lines(result)
    assert ("drivers.csv", "DR-3", "read_by") in found
    assert {field for _, _, field in found} == {"read_by"}


def test_no_readers_list_fails(tmp_path):
    arch = copy_set(tmp_path)
    (arch / "readers.txt").unlink()
    result = run(arch)
    assert result.returncode == 1
    found = lines(result)
    assert found
    assert {field for _, _, field in found} == {"read_by"}
    rows_with_reader = sum(
        1
        for path in (arch / EXAMPLES).glob("*.csv")
        for row in read_table(arch, path.name)[1]
        if row.get("read_by")
    )
    assert len(found) == rows_with_reader


def test_unreadable_readers_list_exits_2(tmp_path):
    arch = copy_set(tmp_path)
    (arch / "readers.txt").write_bytes(b"Mar\xe9a\n")
    result = run(arch)
    assert result.returncode == 2
    assert len(result.stderr.strip().splitlines()) == 1


def test_schema_without_class_is_setup_error(tmp_path):
    data = yaml.safe_load(SCHEMA.read_text(encoding="utf-8"))
    del data["classes"]["Risk"], data["classes"]["Records"]["attributes"]["risks"]
    schema = tmp_path / "records.yaml"
    schema.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    result = run(FIXTURE, schema=schema)
    assert result.returncode == 2
    assert result.stdout == ""
    assert len(result.stderr.strip().splitlines()) == 1


def test_missing_schema_exits_2(tmp_path):
    result = run(FIXTURE, schema=tmp_path / "none.yaml")
    assert result.returncode == 2
    assert result.stdout == ""
    assert len(result.stderr.strip().splitlines()) == 1


def test_non_utf8_table_exits_2(tmp_path):
    arch = copy_set(tmp_path)
    table(arch, "drivers.csv").write_bytes(b"id,title\nDR-1,caf\xe9\n")
    result = run(arch)
    assert result.returncode == 2
    assert len(result.stderr.strip().splitlines()) == 1


def test_missing_linkml_exits_2():
    result = run(FIXTURE, python_args=("-S",))
    assert result.returncode == 2
    assert len(result.stderr.strip().splitlines()) == 1


TEMPLATE = ROOT / "skills/project-setup/assets/templates/architecture"
SHIPPED = (
    "drivers.csv",
    "decisions.csv",
    "nodes.csv",
    "components.csv",
    "stakeholders.csv",
    "contracts.csv",
    "risks.csv",
    "rules.csv",
)


def test_template_headers_match_schema():
    """Each shipped table has the columns of the schema-valid sample's table of the same name."""
    shipped = sorted(p.name for p in (TEMPLATE / EXAMPLES).glob("*"))
    # no other table, no readers.txt; artefacts.csv is the registry, not a record table
    assert shipped == sorted((*SHIPPED, "artefacts.csv"))
    for name in SHIPPED:
        want, _ = read_table(FIXTURE, name)
        got, _ = read_table(TEMPLATE, name)
        assert got == want, name


def test_standard_scaffold_architecture_passes_the_check(tmp_path):
    subprocess.run(
        [
            "bash",
            str(ROOT / "skills/project-setup/scripts/scaffold.sh"),
            "-p",
            "orders",
            "-n",
            "Orders",
            "-a",
            "product",
            "--no-lock",
            "--no-infra",
            "--no-docs",
            "--target",
            str(tmp_path),
            "--skip-existing",
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    result = run(tmp_path / "architecture")
    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")


# --- a planned row names an open change (source-changes D-5, INV-3) ------------------------------

FLIP = SCRIPT.parent / "flip_records.py"


def open_project(tmp_path: Path) -> tuple[Path, Path]:
    """A copy of the sample project: (architecture folder, changes folder)."""
    root = tmp_path / "project"
    shutil.copytree(FIXTURE.parent, root)
    return root / "architecture", root / "openspec/changes"


def run_claimed(arch: Path, changes: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(arch), str(SCHEMA), str(changes)],
        capture_output=True,
        text=True,
        check=False,
    )


def unclaimed(*records: tuple[str, str]) -> list[str]:
    return [f"{name}: {record}: realised_by: names no open change" for name, record in records]


def all_of_add_rate_limit() -> list[str]:
    return unclaimed(
        ("drivers.csv", "DR-2"),
        ("drivers.csv", "DR-7"),
        ("use-cases.csv", "UC-B1.2"),
        ("screens.csv", "SC-2"),
    )


def archive(changes: Path, name: str) -> None:
    (changes / "archive").mkdir(exist_ok=True)
    (changes / name).rename(changes / "archive" / f"2026-12-22-{name}")


def assert_claimed_failures(arch: Path, changes: Path, expected: list[str]) -> None:
    result = run_claimed(arch, changes)
    assert (result.stdout.splitlines(), result.stderr, result.returncode) == (
        expected,
        "",
        1 if expected else 0,
    )


def test_planned_row_without_open_change_fails(tmp_path):
    arch, changes = open_project(tmp_path)
    assert_claimed_failures(arch, changes, [])
    planned = new_driver(status="planned", read_by="Maria Ionescu", read_on="2026-12-21")
    append(arch, "drivers.csv", id="DR-8", realised_by="old-idea", **planned)
    append(arch, "drivers.csv", id="DR-9", realised_by="archive", **planned)
    (changes / "archive").mkdir()
    assert_claimed_failures(
        arch, changes, unclaimed(("drivers.csv", "DR-8"), ("drivers.csv", "DR-9"))
    )


def test_reclaimed_row_fails(tmp_path):
    arch, changes = open_project(tmp_path)
    change(arch, "drivers.csv", "DR-2", realised_by="old-idea")
    assert_claimed_failures(arch, changes, unclaimed(("drivers.csv", "DR-2")))


def test_replaced_table_fails(tmp_path):
    arch, changes = open_project(tmp_path)
    header, rows = read_table(arch, "drivers.csv")
    pasted = [
        {**row, "realised_by": "old-idea"} if row["status"] == "planned" else row for row in rows
    ]
    write_table(arch, "drivers.csv", header, pasted)
    assert_claimed_failures(
        arch, changes, unclaimed(("drivers.csv", "DR-2"), ("drivers.csv", "DR-7"))
    )


def test_cut_change_fails(tmp_path):
    arch, changes = open_project(tmp_path)
    shutil.rmtree(changes / "add-rate-limit")
    assert_claimed_failures(arch, changes, all_of_add_rate_limit())


def test_archived_without_flip_fails(tmp_path):
    arch, changes = open_project(tmp_path)
    archive(changes, "add-rate-limit")
    assert_claimed_failures(arch, changes, all_of_add_rate_limit())


def test_flip_then_check_passes(tmp_path):
    arch, changes = open_project(tmp_path)
    archive(changes, "add-rate-limit")
    subprocess.run(
        [sys.executable, str(FLIP), "add-rate-limit", str(arch / EXAMPLES), str(changes)],
        check=True,
        capture_output=True,
        text=True,
    )
    assert_claimed_failures(arch, changes, [])


def test_claimed_rule_needs_the_folder(tmp_path):
    arch, changes = open_project(tmp_path)
    shutil.rmtree(changes)
    for result in (run(arch), run_claimed(arch, changes)):
        assert (result.stdout, result.stderr, result.returncode) == ("", "", 0)


# --- screen rows (product-discovery D-1, INV-3) --------------------------------------------------


def screen(record: str = "SC-1", **cells) -> dict:
    return {
        "id": record,
        "title": "The request list",
        "status": "draft",
        "realised_by": "",
        "read_by": "",
        "read_on": "",
        "confirmation_strength": "reviewed",
        "confirmation": "The user read the screen.",
        "serves": "UC-W1",
        **cells,
    }


def with_screens(tmp_path: Path, *rows: dict) -> Path:
    """A copy of the sample whose screen table holds exactly these rows."""
    arch = copy_set(tmp_path)
    write_rows(arch, "screens.csv", *rows)
    return arch


def test_screen_passes(tmp_path):
    assert_passes(with_screens(tmp_path, screen(serves="UC-W1 UC-B1.1")))


def test_screen_wrong_id_fails(tmp_path):
    assert_fails(with_screens(tmp_path, screen("S-1")), ("screens.csv", "S-1", "id"))


def test_screen_unknown_use_case_fails(tmp_path):
    arch = with_screens(tmp_path, screen(), screen("SC-2", serves="UC-W9"))
    assert_fails(arch, ("screens.csv", "SC-2", "serves"))


@pytest.mark.parametrize("cell", ["", "   "], ids=["empty", "spaces"])
def test_screen_without_use_case_fails(tmp_path, cell):
    assert_fails(
        with_screens(tmp_path, screen("SC-3", serves=cell)), ("screens.csv", "SC-3", "serves")
    )


def test_screen_scenario_id_fails(tmp_path):
    assert_fails(
        with_screens(tmp_path, screen(serves="UC-W1.S2")), ("screens.csv", "SC-1", "serves")
    )


def test_screen_missing_use_case_table_fails(tmp_path):
    arch = with_screens(tmp_path, screen())
    table(arch, "use-cases.csv").unlink()
    assert ("screens.csv", "SC-1", "serves") in lines(run(arch))


def test_screen_deleted_use_case_fails(tmp_path):
    arch = with_screens(tmp_path, screen(serves="UC-B1.1"))
    header, rows = read_table(arch, "use-cases.csv")
    write_table(arch, "use-cases.csv", header, [row for row in rows if row["id"] != "UC-B1.1"])
    assert_fails(arch, ("screens.csv", "SC-1", "serves"))


# --- new record kinds and relations (architecture-coverage) --------------------------------------


def new_row(record: str, **cells) -> dict:
    base = {
        "id": record,
        "title": "A new row",
        "status": "draft",
        "confirmation_strength": "checked",
        "confirmation": "make test-new",
    }
    return {**base, **cells}


def write_rows(arch: Path, name: str, *rows: dict) -> None:
    write_table(arch, name, list(rows[0]), list(rows))


def with_targets(tmp_path: Path) -> Path:
    """A copy of the sample with one row in each new table."""
    arch = copy_set(tmp_path)
    write_rows(arch, "nodes.csv", new_row("DN-1", environment="production"))
    write_rows(arch, "stakeholders.csv", new_row("SH-1"))
    return arch


def assert_fails(arch: Path, *expected: tuple[str, str, str]) -> None:
    result = run(arch)
    assert (lines(result), result.returncode) == (list(expected), 1)


def assert_passes(arch: Path) -> None:
    result = run(arch)
    assert (result.stdout, result.stderr, result.returncode) == ("", "", 0)


# (table, record, relation slot, an id a row carries, an id no row carries)
NEW_RELATIONS = [
    ("components.csv", "C-1", "runs_on", "DN-1", "DN-9"),
    ("drivers.csv", "DR-3", "owned_by", "SH-1", "SH-9"),
    ("contracts.csv", "CT-1", "guarded_by", "XC-1", "XC-9"),
    ("risks.csv", "RK-1", "concerns", "C-1", "C-9"),
    ("risks.csv", "RK-1", "mitigated_by", "XC-1", "CT-9"),
]


@pytest.mark.parametrize(
    ("name", "record", "slot", "carried", "missing"),
    NEW_RELATIONS,
    ids=[case[2] for case in NEW_RELATIONS],
)
def test_new_relation_dangling_fails(tmp_path, name, record, slot, carried, missing):
    arch = with_targets(tmp_path)
    change(arch, name, record, **{slot: carried})
    assert_passes(arch)
    change(arch, name, record, **{slot: f"{carried} {missing}"})
    assert_fails(arch, (name, record, slot))


def test_empty_relation_cells_pass(tmp_path):
    arch = with_targets(tmp_path)
    for name, record, slot, _, _ in NEW_RELATIONS:
        change(arch, name, record, **{slot: ""})
    assert_passes(arch)


def test_node_without_environment_fails(tmp_path):
    arch = copy_set(tmp_path)
    write_rows(arch, "nodes.csv", new_row("DN-1"))
    assert_fails(arch, ("nodes.csv", "DN-1", "environment"))


# (table, a row with one blank cell, that cell's field)
BLANK_CELLS = [
    ("nodes.csv", new_row("DN-1"), "environment"),
    ("risks.csv", new_row("RK-1", kind="risk"), "measure"),
]


@pytest.mark.parametrize(
    ("name", "row", "field"), BLANK_CELLS, ids=[case[2] for case in BLANK_CELLS]
)
def test_blank_cell_fails(tmp_path, name, row, field):
    arch = copy_set(tmp_path)
    write_rows(arch, name, {**row, field: "filled"})
    assert_passes(arch)
    write_rows(arch, name, {**row, field: " "})
    assert_fails(arch, (name, row["id"], field))


def test_risk_kind_fails(tmp_path):
    arch = copy_set(tmp_path)
    change(arch, "risks.csv", "RK-1", kind="debt")
    assert_passes(arch)
    change(arch, "risks.csv", "RK-1", kind="issue")
    assert_fails(arch, ("risks.csv", "RK-1", "kind"))
    change(arch, "risks.csv", "RK-1", kind="")
    assert_fails(arch, ("risks.csv", "RK-1", "kind"))


# cells that put a row at each status the risk rule binds
BOUND_STATUS = {
    "present": {"status": "present", "read_by": "Maria Ionescu", "read_on": "2026-12-21"}
}
BOUND_STATUS["planned"] = {
    **BOUND_STATUS["present"],
    "status": "planned",
    "realised_by": "add-rate-limit",
}


@pytest.mark.parametrize("status", BOUND_STATUS)
@pytest.mark.parametrize("field", ["priority", "measure"])
def test_present_risk_needs_priority_and_measure(tmp_path, status, field):
    arch = copy_set(tmp_path)
    change(arch, "risks.csv", "RK-1", **BOUND_STATUS[status])
    assert_passes(arch)
    change(arch, "risks.csv", "RK-1", **{field: ""})
    assert_fails(arch, ("risks.csv", "RK-1", field))


def test_draft_risk_needs_neither(tmp_path):
    arch = copy_set(tmp_path)
    change(arch, "risks.csv", "RK-1", status="draft", priority="", measure="")
    assert_passes(arch)


def test_appended_risk_without_priority_fails(tmp_path):
    arch = copy_set(tmp_path)
    append(
        arch,
        "risks.csv",
        **new_row("RK-2", kind="debt", measure="Accepted", **BOUND_STATUS["present"]),
    )
    assert_fails(arch, ("risks.csv", "RK-2", "priority"))


def test_appended_risks_without_priority_fail(tmp_path):
    arch = copy_set(tmp_path)
    append(
        arch,
        "risks.csv",
        **new_row("RK-2", kind="debt", measure="Accepted", **BOUND_STATUS["present"]),
    )
    append(
        arch,
        "risks.csv",
        **new_row("RK-3", kind="threat", measure="Accepted", **BOUND_STATUS["planned"]),
    )
    assert_fails(arch, ("risks.csv", "RK-2", "priority"), ("risks.csv", "RK-3", "priority"))


@pytest.mark.parametrize(
    ("status", "fields"), [("present", ["kind", "measure", "priority"]), ("draft", ["kind"])]
)
def test_old_risk_table_fails(tmp_path, status, fields):
    arch = copy_set(tmp_path)
    write_rows(arch, "risks.csv", new_row("RK-1", **{**BOUND_STATUS["present"], "status": status}))
    result = run(arch)
    assert result.returncode == 1
    assert sorted(lines(result)) == [("risks.csv", "RK-1", field) for field in fields]


@pytest.mark.parametrize(("name", "record"), [("risks.csv", "RK-1"), ("drivers.csv", "DR-5")])
def test_priority_form_fails(tmp_path, name, record):
    arch = copy_set(tmp_path)
    change(arch, name, record, priority="12")
    assert_passes(arch)
    change(arch, name, record, priority="0")
    assert_fails(arch, (name, record, "priority"))


def test_stakeholder_needs_no_expectation(tmp_path):
    arch = copy_set(tmp_path)
    write_rows(arch, "stakeholders.csv", new_row("SH-1", expectation=""))
    assert_passes(arch)
    write_rows(arch, "stakeholders.csv", new_row("SH-1", expectation="", title=""))
    assert_fails(arch, ("stakeholders.csv", "SH-1", "title"))


BAD_IDS = [
    ("nodes.csv", new_row("N-1", environment="production")),
    ("stakeholders.csv", new_row("S-1")),
]


@pytest.mark.parametrize(("name", "row"), BAD_IDS, ids=[case[1]["id"] for case in BAD_IDS])
def test_new_kind_id_form_fails(tmp_path, name, row):
    arch = copy_set(tmp_path)
    carried = read_table(arch, name)[1] if table(arch, name).is_file() else []
    write_rows(arch, name, *({**row, **kept} for kept in carried), row)
    assert_fails(arch, (name, row["id"], "id"))


def test_deleted_node_fails(tmp_path):
    arch = with_targets(tmp_path)
    change(arch, "components.csv", "C-1", runs_on="DN-1")
    assert_passes(arch)
    write_table(arch, "nodes.csv", read_table(arch, "nodes.csv")[0], [])
    assert_fails(arch, ("components.csv", "C-1", "runs_on"))


# (slot, one id of each allowed kind, an id that a row carries but whose kind the slot refuses)
RISK_LINKS = [
    ("concerns", "C-1 ADR-0001", "XC-1"),
    ("mitigated_by", "XC-1 ADR-0001 CT-1", "C-1"),
]


@pytest.mark.parametrize(
    ("slot", "allowed", "refused"), RISK_LINKS, ids=[case[0] for case in RISK_LINKS]
)
def test_risk_link_to_wrong_kind_fails(tmp_path, slot, allowed, refused):
    arch = copy_set(tmp_path)
    change(arch, "risks.csv", "RK-1", **{slot: allowed})
    assert_passes(arch)
    change(arch, "risks.csv", "RK-1", **{slot: refused})
    assert_fails(arch, ("risks.csv", "RK-1", slot))


def with_risk_links(tmp_path: Path) -> Path:
    """A passing copy of the sample whose risk table has the two link columns."""
    arch = copy_set(tmp_path)
    change(arch, "risks.csv", "RK-1", concerns="C-1", mitigated_by="XC-1")
    assert_passes(arch)
    return arch


def test_appended_risk_dangling_fails(tmp_path):
    arch = with_risk_links(tmp_path)
    append(arch, "risks.csv", **new_row("RK-2", kind="risk", concerns="C-9"))
    assert_fails(arch, ("risks.csv", "RK-2", "concerns"))


def test_appended_risks_dangling_fail(tmp_path):
    arch = with_risk_links(tmp_path)
    append(arch, "risks.csv", **new_row("RK-2", kind="debt", concerns="C-1 ADR-0099"))
    append(arch, "risks.csv", **new_row("RK-3", kind="threat", mitigated_by="CT-9"))
    assert_fails(arch, ("risks.csv", "RK-2", "concerns"), ("risks.csv", "RK-3", "mitigated_by"))


def test_replaced_node_table_fails(tmp_path):
    arch = with_targets(tmp_path)
    change(arch, "components.csv", "C-1", runs_on="DN-1")
    assert_passes(arch)
    write_rows(arch, "nodes.csv", new_row("DN-2", environment="production"))
    assert_fails(arch, ("components.csv", "C-1", "runs_on"))


# --- the file a row names exists (artefact-governance D-4, INV-4) --------------------------------

ADR_PAGE = "modules/architecture/pages/decisions/adr-0001-record-architecture-decisions.adoc"


def append_row(arch: Path, name: str, record: str, file: str, **cells) -> None:
    """Append a row naming `file`, present unless `cells` say otherwise."""
    row = {**new_row(record, **BOUND_STATUS["present"]), "file": file, **cells}
    append(arch, name, **row)


def planned(**cells) -> dict:
    return {**BOUND_STATUS["planned"], **cells}


def test_new_row_missing_file(tmp_path):
    arch = copy_set(tmp_path)
    append_row(arch, "contracts.csv", "CT-2", "contracts/new-api.yaml")
    assert_fails(arch, ("contracts.csv", "CT-2", "file"))


def test_changed_file_cell(tmp_path):
    arch = copy_set(tmp_path)
    change(arch, "contracts.csv", "CT-1", file="contracts/other.yaml")
    assert_fails(arch, ("contracts.csv", "CT-1", "file"))


def test_draft_made_present(tmp_path):
    arch = copy_set(tmp_path)
    append_row(arch, "contracts.csv", "CT-2", "contracts/new-api.yaml", status="draft")
    assert_passes(arch)
    change(arch, "contracts.csv", "CT-2", status="present")
    assert_fails(arch, ("contracts.csv", "CT-2", "file"))


def test_deleted_page(tmp_path):
    arch = copy_set(tmp_path)
    (arch / ADR_PAGE).unlink()
    assert_fails(arch, ("decisions.csv", "ADR-0001", "file"))


def test_flip_without_file(tmp_path):
    arch, changes = open_project(tmp_path)
    append_row(arch, "contracts.csv", "CT-2", "contracts/new-api.yaml", **planned())
    assert_claimed_failures(arch, changes, [])
    archive(changes, "add-rate-limit")
    subprocess.run(
        [sys.executable, str(FLIP), "add-rate-limit", str(arch / EXAMPLES), str(changes)],
        check=True,
        capture_output=True,
        text=True,
    )
    result = run_claimed(arch, changes)
    assert (lines(result), result.returncode) == ([("contracts.csv", "CT-2", "file")], 1)


def planned_contract_unbuilt(arch: Path) -> None:
    append_row(arch, "contracts.csv", "CT-2", "contracts/new-api.yaml", **planned())


def planned_use_case_unbuilt(arch: Path) -> None:
    append_row(arch, "use-cases.csv", "UC-W2", "architecture/use-cases/refund/spec.md", **planned())


def planned_decision_unwritten(arch: Path) -> None:
    append_row(arch, "decisions.csv", "ADR-0002", "decisions/adr-0002-next.adoc", **planned())


def contract_being_moved(arch: Path) -> None:
    (arch.parent / "contracts/request-api.yaml").rename(arch.parent / "contracts/v2.yaml")
    append_row(arch, "contracts.csv", "CT-1", "contracts/v2.yaml", **planned())


def contract_absolute(arch: Path) -> None:
    change(arch, "contracts.csv", "CT-1", file="/etc/hostname")


def contract_above_the_project(arch: Path) -> None:
    (arch.parent.parent / "x.yaml").write_text("a: 1\n", encoding="utf-8")
    change(arch, "contracts.csv", "CT-1", file="../x.yaml")


def contract_on_the_web(arch: Path) -> None:
    change(arch, "contracts.csv", "CT-1", file="https://example.org/api.yaml")


def decision_on_the_web(arch: Path) -> None:
    change(arch, "decisions.csv", "ADR-0001", file="https://example.org/adr-0001.adoc")


# case -> the rows that then fail
FILE_CASES = {
    planned_contract_unbuilt: [],
    planned_use_case_unbuilt: [],
    planned_decision_unwritten: [("decisions.csv", "ADR-0002", "file")],
    contract_being_moved: [],
    contract_absolute: [("contracts.csv", "CT-1", "file")],
    contract_above_the_project: [("contracts.csv", "CT-1", "file")],
    contract_on_the_web: [],
    decision_on_the_web: [("decisions.csv", "ADR-0001", "file")],
}


@pytest.mark.parametrize("case", FILE_CASES, ids=[case.__name__ for case in FILE_CASES])
def test_file_cases(tmp_path, case):
    arch = copy_set(tmp_path / "project")
    case(arch)
    result = run(arch)
    assert (lines(result), result.returncode) == (FILE_CASES[case], 1 if FILE_CASES[case] else 0)


def test_rejected_file_cell_gives_one_line(tmp_path):
    arch = copy_set(tmp_path)
    change(arch, "use-cases.csv", "UC-W1", file="/tmp/gone/spec.md")
    assert_fails(arch, ("use-cases.csv", "UC-W1", "file"))
