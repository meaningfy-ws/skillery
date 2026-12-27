"""The contract suites of the `platform_state` ports (own-code-shipped-scripts D-6, INV-4).

One plain class per port of `platform_state/port.py`, and one for the `Scanner` protocol of
`platform_state/secrets.py`. A test class inherits a suite and overrides
its fixtures with one implementation; the suite then holds that implementation to what the port's
docstrings promise. No test here is collected by itself: the classes do not start with `Test`.
"""

import json
import re
import sys
from collections.abc import Mapping
from collections.abc import Set as AbstractSet
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/platform-realisation/scripts"))

from platform_state.models import (
    PlatformError,
    Refused,
    Report,
    Snapshot,
    fill_placeholders,
    normalise,
    to_placeholders,
)

REMOVAL = re.compile(r"[a-z]+/.+")  # `<kind>/<logical name>`
REFERENCE = re.compile(r"nocodb\.(base|table|view):.+")


class PlatformToolContract:
    """`PlatformTool`. Two lines of the port are left to each adapter's own tests: `activate`
    (only n8n has workflows to start) and "the first call made to a target", which is a promise of
    the caller."""

    @pytest.fixture
    def tool(self):
        """A tool whose `target` holds at least two objects."""
        raise NotImplementedError

    @pytest.fixture
    def target(self):
        """The target `tool` reads and writes."""
        raise NotImplementedError

    @pytest.fixture
    def smaller(self, tool, target):
        """The snapshot of `target` with one of its objects left out."""
        raise NotImplementedError

    @pytest.fixture
    def ids(self):
        """Every id and address of `target` that a file must hold as a placeholder."""
        raise NotImplementedError

    @pytest.fixture
    def broken_tool(self):
        """A tool whose platform is unreachable or whose key is bad, for the same `target`."""
        raise NotImplementedError

    # --- export

    def test_export_returns_a_snapshot(self, tool, target):
        found = tool.export(target)
        assert isinstance(found, Snapshot)
        assert found.files

    def test_export_is_normalised(self, tool, target):
        files = tool.export(target).files
        documents = {path: content for path, content in files.items() if path.endswith(".json")}
        assert documents
        for content in documents.values():
            assert content == normalise(json.loads(content))

    def test_export_holds_no_id_and_no_address_of_the_target(self, tool, target, ids):
        assert ids
        for content in tool.export(target).files.values():
            text = content.decode()
            assert not [value for value in ids if value in text]

    # --- apply

    def test_apply_returns_a_report(self, tool, target):
        found = tool.apply(target, tool.export(target), set(), set())
        assert isinstance(found, Report)

    def test_apply_makes_the_target_equal_to_the_snapshot(self, tool, target, smaller):
        assert tool.export(target) != smaller
        tool.apply(target, smaller, tool.destructive(target, smaller), set())
        assert tool.export(target) == smaller

    def test_apply_matches_objects_by_logical_name(self, tool, target):
        before = tool.export(target)
        tool.apply(target, before, set(), set())
        assert tool.export(target) == before

    # --- destructive

    def test_destructive_returns_a_set_of_text(self, tool, target, smaller):
        found = tool.destructive(target, smaller)
        assert isinstance(found, AbstractSet)
        assert found
        assert all(isinstance(item, str) for item in found)

    def test_destructive_is_empty_when_the_snapshot_holds_everything(self, tool, target):
        assert tool.destructive(target, tool.export(target)) == set()

    def test_destructive_writes_nothing(self, tool, target, smaller):
        before = tool.export(target)
        tool.destructive(target, smaller)
        assert tool.export(target) == before

    def test_destructive_items_are_kind_then_logical_name(self, tool, target, smaller):
        assert all(REMOVAL.fullmatch(item) for item in tool.destructive(target, smaller))

    # --- version

    def test_version_returns_text(self, tool, target):
        found = tool.version(target)
        assert isinstance(found, str)
        assert found

    def test_version_is_one_bare_line(self, tool, target):
        found = tool.version(target)
        assert found == found.strip()
        assert len(found.splitlines()) == 1

    def test_version_writes_nothing(self, tool, target):
        before = tool.export(target)
        tool.version(target)
        assert tool.export(target) == before

    def test_version_of_a_platform_that_refuses_raises_platform_error(self, broken_tool, target):
        with pytest.raises(PlatformError):
            broken_tool.version(target)


class ReferenceSourceContract:
    """`ReferenceSource`. The port names no exception."""

    @pytest.fixture
    def source(self):
        """A source whose `target` holds at least one base, table or view."""
        raise NotImplementedError

    @pytest.fixture
    def target(self):
        """The target `source` reads."""
        raise NotImplementedError

    @pytest.fixture
    def added(self, source):
        """The name of one more reference, put on the target after `source` was built."""
        raise NotImplementedError

    def test_references_returns_a_mapping_of_text_to_text(self, source, target):
        found = source.references(target)
        assert isinstance(found, Mapping)
        assert found
        assert all(isinstance(item, str) for pair in found.items() for item in pair)

    def test_references_hold_the_address_the_other_platforms_use(self, source, target):
        assert "nocodb.url" in source.references(target)

    def test_every_other_reference_is_a_base_a_table_or_a_view(self, source, target):
        others = set(source.references(target)) - {"nocodb.url"}
        assert others
        assert all(REFERENCE.fullmatch(name) for name in others)

    def test_references_are_in_the_form_the_placeholder_functions_take(self, source, target):
        found = source.references(target)
        values = sorted(found.values())
        assert fill_placeholders(to_placeholders(values, found), found) == values

    def test_references_are_read_at_the_time_of_the_call(self, source, target, added):
        assert added in source.references(target)

    def test_references_writes_nothing(self, source, target):
        before = dict(source.references(target))
        assert source.references(target) == before


class RowStoreContract:
    """`RowStore`. The port names no exception."""

    @pytest.fixture
    def store(self):
        """A store whose `target` holds a table `Items` with a text column `Name` and no row."""
        raise NotImplementedError

    @pytest.fixture
    def target(self):
        """The target `store` writes."""
        raise NotImplementedError

    def test_insert_missing_returns_a_number(self, store, target):
        assert isinstance(store.insert_missing(target, "Items", "Name", [{"Name": "L-01"}]), int)

    def test_insert_missing_counts_the_rows_it_inserts(self, store, target):
        rows = [{"Name": "L-01"}, {"Name": "L-02"}]
        assert store.insert_missing(target, "Items", "Name", rows) == len(rows)

    def test_insert_missing_inserts_no_row_whose_key_value_is_there(self, store, target):
        rows = [{"Name": "L-01"}, {"Name": "L-02"}]
        store.insert_missing(target, "Items", "Name", rows)
        assert store.insert_missing(target, "Items", "Name", rows) == 0
        assert store.insert_missing(target, "Items", "Name", [*rows, {"Name": "L-03"}]) == 1


class ScannerContract:
    """`Scanner`, the protocol of the secret gate."""

    @pytest.fixture
    def scanner(self):
        """A scanner that can run."""
        raise NotImplementedError

    @pytest.fixture
    def unable(self):
        """A scanner whose scan cannot run."""
        raise NotImplementedError

    @pytest.fixture
    def secret(self):
        """Text that holds a secret."""
        raise NotImplementedError

    @pytest.fixture
    def finding(self, scanner):
        """The scanner that is given `leaking`: `scanner`, unless a test tells it what to find."""
        return scanner

    @pytest.fixture
    def clean(self, tmp_path):
        """A folder whose one file holds no secret."""
        folder = tmp_path / "clean"
        folder.mkdir()
        (folder / "a.json").write_bytes(normalise({"name": "record-loan"}))
        return folder

    @pytest.fixture
    def leaking(self, tmp_path, secret):
        """A folder whose one file holds `secret`."""
        folder = tmp_path / "leaking"
        folder.mkdir()
        (folder / "a.json").write_bytes(normalise({"name": "record-loan", "jsCode": secret}))
        return folder

    # --- require

    def test_require_returns_nothing_when_the_scan_can_run(self, scanner):
        assert scanner.require() is None

    def test_require_raises_platform_error_when_the_scan_cannot_run(self, unable):
        with pytest.raises(PlatformError):
            unable.require()

    # --- scan

    def test_scan_of_a_clean_folder_returns_nothing(self, scanner, clean):
        assert scanner.scan(clean) is None

    def test_scan_of_a_folder_that_holds_a_secret_raises_refused(self, finding, leaking):
        with pytest.raises(Refused):
            finding.scan(leaking)
