"""The contract suites of the `platform_state` ports (own-code-shipped-scripts D-6, INV-4).

One plain class per port of `platform_state/port.py`. A test class inherits a suite and overrides
its fixtures with one implementation; the suite then holds that implementation to what the port's
docstrings promise. No test here is collected by itself: the classes do not start with `Test`.
"""

import json
import re
import sys
from collections.abc import Set as AbstractSet
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/platform-realisation/scripts"))

from platform_state.models import PlatformError, Report, Snapshot, normalise

REMOVAL = re.compile(r"[a-z]+/.+")  # `<kind>/<logical name>`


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
