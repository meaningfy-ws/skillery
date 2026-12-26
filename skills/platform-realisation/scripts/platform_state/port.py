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
        self,
        target: Target,
        snapshot: Snapshot,
        destroy: AbstractSet[str],
        activate: AbstractSet[str],
    ) -> Report:
        """Make the target equal to the snapshot, matching objects by logical name.

        `destroy` holds the `<kind>/<logical name>` removals the person named,
        `activate` the new workflows to start.
        """

    @abstractmethod
    def destructive(self, target: Target, snapshot: Snapshot) -> AbstractSet[str]:
        """What `apply` of this snapshot would remove or replace; writes nothing.

        Each item is a `<kind>/<logical name>`, as `apply` takes it in `destroy` (D-7 rule 4).
        """

    @abstractmethod
    def version(self, target: Target) -> str:
        """The version the target runs, written as `platform.toml` writes it; writes nothing.

        The first call made to a target: an unreachable platform or a bad key is a `PlatformError`.
        """


class ReferenceSource(ABC):
    """NocoDB only: its ids, which the n8n and Appsmith adapters receive to use placeholders (D-4a)."""

    @abstractmethod
    def references(self, target: Target) -> Mapping[str, str]:
        """Reference to value on this target, read at the time of the call; writes nothing.

        `nocodb.url` (the address the other platforms use) and every `nocodb.base:`, `nocodb.table:`
        and `nocodb.view:` reference, in the form `to_placeholders` and `fill_placeholders` take.
        """


class RowStore(ABC):
    """NocoDB only: demo rows."""

    @abstractmethod
    def insert_missing(
        self, target: Target, table: str, key: str, rows: Sequence[Mapping[str, object]]
    ) -> int:
        """Insert the rows whose `key` value is not there yet; return how many."""
