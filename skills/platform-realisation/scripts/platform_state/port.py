"""The interfaces the services depend on; one adapter per platform implements them (D-3)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping, Sequence
from collections.abc import Set as AbstractSet

from .models import Report, Snapshot, Target


class PlatformTool(ABC):
    @abstractmethod
    def export(self, target: Target) -> Snapshot:
        """The target's state, normalised, with placeholders for ids and addresses (D-4, D-4a)."""

    @abstractmethod
    def apply(
        self, target: Target, snapshot: Snapshot, destroy: AbstractSet[str], activate: AbstractSet[str]
    ) -> Report:
        """Make the target equal to the snapshot, matching objects by logical name.

        `destroy` holds the `<kind>/<logical name>` removals and type changes the person named,
        `activate` the new workflows to start.
        """


class RowStore(ABC):
    """NocoDB only: demo rows."""

    @abstractmethod
    def insert_missing(self, target: Target, table: str, key: str, rows: Sequence[Mapping[str, object]]) -> int:
        """Insert the rows whose `key` value is not there yet; return how many."""
