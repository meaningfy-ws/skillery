"""Targets, snapshots and the rules that normalise them (D-3, D-4, D-4a). No I/O."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field

_PLACEHOLDER = re.compile(
    r"\$\{((?:n8n\.url|nocodb\.url)|(?:nocodb\.(?:base|table|view)|connection):[^}]+)\}"
)
_CONNECTIONS_COLUMNS = ("platform", "name", "type")
_CONNECTIONS_HEADER = "# Connections\n\n| platform | name | type |\n| --- | --- | --- |\n"
_CELL_BORDER = re.compile(r"(?<!\\)\|")
_BACKSLASH = "\\"


class RefusedError(Exception):
    """The tool refuses to go on; the message says what to do (exit 1)."""


Refused = RefusedError


class PlatformError(Exception):
    """A setup or platform error (exit 2). `applied` names what a load had already applied."""

    def __init__(self, message: str, applied: tuple[str, ...] = ()) -> None:
        super().__init__(message)
        self.applied = applied


@dataclass(frozen=True)
class Platform:
    """One platform of a target; a `*_env` field names the variable holding a value, never the value."""

    url: str  # the address this machine uses
    key_env: str  # the API key; for Appsmith, the password
    version: str | None = None
    cli: tuple[str, ...] = ()  # n8n: the command prefix
    internal_url: str | None = (
        None  # the address the other platforms use, only when it differs from `url`
    )
    user_env: str | None = None  # Appsmith: the account to sign in with
    workspace: str | None = None  # Appsmith: where an application is imported the first time


@dataclass(frozen=True)
class Target:
    name: str
    kind: str = "live"
    platforms: Mapping[str, Platform] = field(default_factory=dict)


@dataclass(frozen=True)
class Snapshot:
    """The state of a target as the files of `platform/`: relative path to bytes."""

    files: Mapping[str, bytes]

    def __post_init__(self) -> None:
        for path in self.files:
            # A path comes from a name typed on a platform: it must not leave the folder.
            if _BACKSLASH in path or any(part in ("", ".", "..") for part in path.split("/")):
                raise PlatformError(f"not a plain relative path: {path!r}")

    @property
    def digest(self) -> str:
        """SHA-256 over the sorted paths and bytes, each preceded by its length."""
        digest = hashlib.sha256()
        for path, content in sorted(self.files.items()):
            for part in (path.encode(), content):
                digest.update(len(part).to_bytes(8, "big") + part)
        return digest.hexdigest()


@dataclass(frozen=True)
class Report:
    """What an `apply` did: the objects applied, and the lines the person must be told."""

    applied: tuple[str, ...] = ()
    notes: tuple[str, ...] = ()


def normalise(data: object) -> bytes:
    """The one byte form of an object: sorted keys, two-space indent, UTF-8."""
    return (json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()


def write_connections(rows: Iterable[tuple[str, str, str]]) -> bytes:
    """`connections.md` from (platform, name, type) rows, sorted; a bar in a cell is escaped."""
    lines = []
    for row in sorted(rows):
        if any(cell.splitlines() not in ([], [cell]) for cell in row):
            raise PlatformError(
                f"the connection name {row[1]!r} holds a line end: rename it on the platform"
            )
        lines.append("| " + " | ".join(cell.replace("|", r"\|") for cell in row) + " |\n")
    return (_CONNECTIONS_HEADER + "".join(lines)).encode()


def read_connections(content: bytes) -> set[tuple[str, str, str]]:
    """The (platform, name, type) rows of a `connections.md`."""
    rows = set()
    for line in content.decode().splitlines():
        if not line.startswith("|"):
            continue
        cells = tuple(
            cell.strip().replace(r"\|", "|") for cell in _CELL_BORDER.split(line.strip())[1:-1]
        )
        if cells == _CONNECTIONS_COLUMNS or all(cell and set(cell) <= set("-:") for cell in cells):
            continue
        if len(cells) != len(_CONNECTIONS_COLUMNS):
            raise PlatformError(f"connections.md: not a `| platform | name | type |` row: {line!r}")
        rows.add(cells)
    return rows


def require_unique_names(kind: str, named: Iterable[tuple[str, str]]) -> None:
    """Refuse two objects of one kind with one name; `named` holds (name, id on the platform)."""
    seen: dict[str, str] = {}
    for name, ident in named:
        if name in seen:
            raise PlatformError(
                f"two {kind} objects are named {name!r} (ids {seen[name]} and {ident}); rename one on the platform"
            )
        seen[name] = ident


def to_placeholders(data: object, values: Mapping[str, str]) -> object:
    """`data` with every id or address of `values` (reference to value) written as `${reference}`."""
    references: dict[str, str] = {}
    for reference, value in values.items():
        if not value or not _PLACEHOLDER.fullmatch(f"${{{reference}}}"):
            raise PlatformError(f"not a reference that can be filled again: {reference!r}")
        if value in references:
            raise PlatformError(
                f"{references[value]} and {reference} have the same value on the target"
            )
        references[value] = reference
    if not references:
        return data
    # One pass, longest first, so an id is never replaced inside another id or an inserted placeholder.
    pattern = re.compile("|".join(map(re.escape, sorted(references, key=len, reverse=True))))
    return _map_strings(
        data, lambda text: pattern.sub(lambda found: f"${{{references[found[0]]}}}", text)
    )


def fill_placeholders(data: object, values: Mapping[str, str]) -> object:
    """`data` with every placeholder replaced by the target's value; all unresolved ones are refused."""
    unresolved: set[str] = set()

    def value_of(found: re.Match[str]) -> str:
        if found[1] not in values:
            unresolved.add(found[0])
            return found[0]
        return values[found[1]]

    filled = _map_strings(data, lambda text: _PLACEHOLDER.sub(value_of, text))
    if unresolved:
        raise Refused(
            f"nothing on the target resolves {', '.join(sorted(unresolved))}; create it there, then load again"
        )
    return filled


def _map_strings(data: object, change) -> object:
    if isinstance(data, str):
        return change(data)
    if isinstance(data, dict):
        return {key: _map_strings(item, change) for key, item in data.items()}
    if isinstance(data, list):
        return [_map_strings(item, change) for item in data]
    return data
