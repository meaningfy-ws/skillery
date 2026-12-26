"""`demo`: the rows of `platform/demo/` into a test target's NocoDB (D-2, D-3, DEC-2)."""

import json
import sys
from pathlib import Path

import pytest
from platform_fake import commit, make_repository

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/platform-realisation/scripts"))

from platform_state import cli, port

CONFIG = """
[[target]]
name = "test"
kind = "test"

[target.nocodb]
url = "http://127.0.0.1:8081"
key_env = "NOCODB_TOKEN"
version = "2"

[[target]]
name = "main"
kind = "live"

[target.nocodb]
url = "http://127.0.0.1:8082"
key_env = "NOCODB_TOKEN"

[[target]]
name = "unmarked"

[target.nocodb]
url = "http://127.0.0.1:8083"
key_env = "NOCODB_TOKEN"

[[target]]
name = "screens"
kind = "test"

[target.appsmith]
url = "http://127.0.0.1:8080"
key_env = "APPSMITH_PASSWORD"
"""


class FakeRows(port.RowStore):
    def __init__(self):
        self.tables, self.calls, self.running = {}, [], "2"

    def version(self, target):
        self.calls.append("version")
        return self.running

    def insert_missing(self, target, table, key, rows):
        self.calls.append(table)
        present = self.tables.setdefault(table, {})
        missing = {row[key]: row for row in rows if row[key] not in present}
        present.update(missing)
        return len(missing)


@pytest.fixture
def repo(tmp_path, monkeypatch):
    root = make_repository(tmp_path / "repo")
    (root / "platform/demo").mkdir(parents=True)
    (root / "platform/platform.toml").write_text(CONFIG)
    write(root, "Loans", {"key": "Borrower", "rows": [{"Borrower": "Ana"}]})
    write(root, "Items", {"key": "Name", "rows": [{"Name": "L-01"}, {"Name": "C-01"}]})
    commit(root)
    monkeypatch.chdir(root)
    return root


def write(root, table, document):
    content = document if isinstance(document, str) else json.dumps(document)
    (root / f"platform/demo/{table}.json").write_text(content)


def run(capsys, store, target="test"):
    code = cli.main(["demo", "--target", target], build=lambda _: {"nocodb": store})
    out, err = capsys.readouterr()
    return code, out, err


def test_the_rows_are_inserted_and_a_second_run_adds_none(repo, capsys):
    store = FakeRows()

    first = run(capsys, store)
    second = run(capsys, store)

    assert (first[0], first[1].splitlines()) == (0, ["Items: 2 rows added", "Loans: 1 rows added"])
    assert (second[0], second[1].splitlines()) == (
        0,
        ["Items: 0 rows added", "Loans: 0 rows added"],
    )
    assert sorted(store.tables["Items"]) == ["C-01", "L-01"]


@pytest.mark.parametrize("target", ["main", "unmarked"])
def test_a_live_target_is_refused_before_it_is_called(repo, capsys, target):
    store = FakeRows()

    code, _, err = run(capsys, store, target)

    assert code == 1
    assert "test target" in err
    assert store.calls == []


def test_another_version_is_a_warning_and_the_rows_are_inserted(repo, capsys):
    store = FakeRows()
    store.running = "3"

    code, out, _ = run(capsys, store)

    assert code == 0
    assert "runs 3" in out
    assert "Items: 2 rows added" in out


@pytest.mark.parametrize(
    "document", ["not json", [], {"rows": []}, {"key": "Name"}, {"key": "Name", "rows": [1]}]
)
def test_a_file_that_is_not_demo_rows_is_a_setup_error_before_any_insert(repo, capsys, document):
    write(repo, "Zones", document)
    store = FakeRows()

    code, _, err = run(capsys, store)

    assert code == 2
    assert "demo/Zones.json" in err
    assert store.tables == {}


def test_no_demo_file_says_so(repo, capsys):
    for file in (repo / "platform/demo").iterdir():
        file.unlink()

    code, out, _ = run(capsys, FakeRows())

    assert code == 0
    assert "no demo rows" in out


def test_a_target_without_nocodb_is_a_setup_error(repo, capsys):
    code = cli.main(["demo", "--target", "screens"], build=lambda _: {})

    assert code == 2
    assert "NocoDB" in capsys.readouterr().err
