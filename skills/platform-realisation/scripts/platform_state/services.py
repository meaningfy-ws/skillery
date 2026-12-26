"""The use cases on a target: `capture`, `drift` and `load` (D-3, D-7, D-8, INV-2).

`tools` maps a platform's name, which is also its folder under `platform/`, to its adapter.
Two files are shared (D-12 of the delivery):

- `connections.md`: a `| platform | name | type |` table. Each adapter's export holds its own rows,
  the services merge them, and every adapter is given the merged file.
- `n8n/active.json`: the sorted list of the active workflows' names, written by the n8n adapter.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from collections.abc import Set as AbstractSet
from dataclasses import dataclass
from urllib.parse import unquote

import tomllib

from .adapters.repository import Repository
from .models import (
    PlatformError,
    Refused,
    Report,
    Snapshot,
    Target,
    read_connections,
    write_connections,
)
from .port import PlatformTool
from .secrets import EXCEPTIONS, Gate, drop_data

Tools = Mapping[str, PlatformTool]

_CONNECTIONS = "connections.md"
_ACTIVE = "n8n/active.json"
_SEEN = "seen.toml"
_WORKFLOWS = "n8n/workflows/"
_OBJECTS = ("appsmith/", "nocodb/", _WORKFLOWS)
# NocoDB gives the ids the others refer to; Appsmith's screens call both (D-4a).
_LOAD_ORDER = ("nocodb", "n8n", "appsmith")
_BEHIND = 3
_SEPARATOR = "/"
_TEST_KIND = "test"
_SPACE = " "


@dataclass(frozen=True)
class Loaded:
    """What a `load` did; `not_kept` paths or `deactivated` workflows mean it did not all hold."""

    applied: tuple[str, ...] = ()
    not_kept: tuple[str, ...] = ()
    deactivated: tuple[str, ...] = ()
    notes: tuple[str, ...] = ()


@dataclass(frozen=True)
class Drift:
    """`code`: 0 the target equals `HEAD`; 1 the platform changed; 3 the target only lags behind."""

    code: int
    paths: tuple[str, ...] = ()
    notes: tuple[str, ...] = ()


@dataclass(frozen=True)
class _Request:
    """What one `load` is asked to apply: the committed files and the person's flags."""

    committed: Mapping[str, bytes]
    yes_live: str | None
    destroy: AbstractSet[str]
    activate: AbstractSet[str]


def drift(repo: Repository, tools: Tools, target: Target) -> Drift:
    """Compare the target and `platform/` at `HEAD` with what was last seen; write nothing."""
    notes = _version_notes(tools, target)
    repo.head()
    export = _export(tools, target)
    code, paths = _compare(repo, target, export)
    return Drift(code, paths, notes)


def capture(
    repo: Repository,
    tools: Tools,
    target: Target,
    gate: Gate,
    allow_removal: AbstractSet[str] = frozenset(),
) -> Report:
    """Write the target's state to `platform/`: all of it, or nothing."""
    gate.require()
    head = repo.head()
    dirty = repo.uncommitted()
    if dirty:
        raise Refused(
            f"uncommitted changes in platform/: {', '.join(dirty)}; commit or discard them first"
        )
    notes = _version_notes(tools, target)
    export = _export(tools, target)
    # Before the first capture `HEAD` holds nothing a target could be behind, or a load could apply.
    if _compare(repo, target, export)[0] == _BEHIND and repo.committed_files():
        raise Refused(
            f"the target {target.name} is only behind HEAD; run load, there is nothing to capture"
        )
    before = repo.working_files()
    removed = sorted(set(before) - set(export) - allow_removal)
    if removed:
        flags = " ".join(f"--allow-removal {path}" for path in removed)
        raise Refused(
            f"the capture would remove files; after the person confirms, name each: {flags}"
        )
    gate.check(export, repo.read(EXCEPTIONS))
    repo.write(export, {_SEEN: _seen_with(repo, target, export, head)})
    return Report(_differing(export, before), notes)


def load(
    repo: Repository,
    tools: Tools,
    target: Target,
    gate: Gate,
    yes_live: str | None = None,
    destroy: AbstractSet[str] = frozenset(),
    activate: AbstractSet[str] = frozenset(),
) -> Loaded:
    """Make the target equal to the committed files, then capture it (D-7).

    Every refusal of D-7 comes before the first change to the target.
    """
    gate.require()
    head = repo.head()
    versions = _version_notes(tools, target)
    if versions:
        raise Refused(f"{'; '.join(versions)}; load needs the declared version")
    export = _export(tools, target)
    committed = repo.committed_files()
    request = _Request(committed, yes_live, destroy, activate)
    _refuse_load(repo, tools, target, export, request)
    reports = _apply(repo, tools, target, request, head)

    applied = tuple(item for report in reports for item in report.applied)
    notes = [note for report in reports for note in report.notes]
    try:
        after = _export(tools, target)
    except PlatformError as error:
        said = "; ".join([f"applied: {', '.join(applied) or 'nothing'}", *notes])
        message = f"{said}; the target could not be read back: {error}; capture before loading"
        raise PlatformError(message, applied) from error
    # Neither is a setting a platform can lose: connections are the person's, activity is judged below.
    apart = {_CONNECTIONS, _ACTIVE}
    missing = sorted(set(committed) - set(after) - apart)
    try:
        if missing:
            raise Refused(
                f"applied, but the target lacks {', '.join(missing)}; no file was changed"
            )
        gate.check(after, repo.read(EXCEPTIONS))
    except Refused:
        repo.write(None, {_SEEN: _seen_with(repo, target, after, head)})
        raise
    repo.write(after, {_SEEN: _seen_with(repo, target, after, head)})

    active = set(_active_names(after))
    wanted = _workflows(committed)
    deactivated = tuple(sorted(set(_active_names(export)) & wanted - active))
    if _is_empty(export):
        listed = sorted(set(_active_names(committed)) - active)
        if listed:
            notes.append(
                f"active elsewhere; after the person confirms, --activate each: {', '.join(listed)}"
            )
    else:
        notes.extend(
            f"new workflow {name} is not active; --activate {name} starts it"
            for name in sorted(wanted - _workflows(export) - active)
        )
    not_kept = tuple(path for path in _differing(after, committed) if path not in apart)
    return Loaded(applied, not_kept, deactivated, tuple(notes))


def _refuse_load(
    repo: Repository,
    tools: Tools,
    target: Target,
    export: Mapping[str, bytes],
    request: _Request,
) -> None:
    """A setup the load cannot work with, then the refusals of D-7 in its order."""
    committed = request.committed
    unmanaged = sorted(
        {path.split("/")[0] for path in committed if _SEPARATOR in path} - set(tools)
    )
    if unmanaged:
        raise PlatformError(f"platform.toml names no {', '.join(unmanaged)} for {target.name}")
    seen = _seen(repo).get(target.name)
    if not _is_empty(export) and (seen is None or seen["digest"] != Snapshot(export).digest):
        raise Refused(
            f"the target {target.name} holds changes git has not captured; capture and commit first"
        )
    dirty = [path for path in repo.uncommitted((".",)) if path != _SEEN]
    if dirty:
        raise Refused(f"uncommitted changes in platform/: {', '.join(dirty)}; commit first")
    if target.kind != _TEST_KIND and request.yes_live != target.name:
        raise Refused(
            f"{target.name} is live; after the person's yes, repeat with --yes-live {target.name}"
        )
    gone = set()
    for name, tool in tools.items():
        gone |= tool.destructive(target, _part(committed, name))
    unnamed = sorted(gone - request.destroy)
    if unnamed:
        flags = " ".join(
            f"--destroy {item!r}" if _SPACE in item else f"--destroy {item}" for item in unnamed
        )
        raise Refused(f"the load removes structure; after the person confirms, name each: {flags}")
    absent = _absent_connections(export, committed)
    if absent:
        raise Refused(f"create these connections on {target.name} first: {', '.join(absent)}")
    # Here and not only in n8n's `apply`, which runs after NocoDB was written.
    if unknown := sorted(request.activate - _workflows(committed)):
        raise Refused(f"--activate names no workflow of platform/: {', '.join(unknown)}")


def _apply(
    repo: Repository,
    tools: Tools,
    target: Target,
    request: _Request,
    head: str,
) -> list[Report]:
    """Apply each platform's files; on a failure record the target as it now is and say what was done."""
    reports: list[Report] = []
    for name in sorted(tools, key=_LOAD_ORDER.index):
        try:
            reports.append(
                tools[name].apply(
                    target, _part(request.committed, name), request.destroy, request.activate
                )
            )
        except (Refused, PlatformError) as error:
            applied = tuple(item for report in reports for item in report.applied)
            applied += getattr(error, "applied", ())
            done = ", ".join(applied) or "nothing"
            said = "; ".join(
                [f"already applied: {done}", *(note for report in reports for note in report.notes)]
            )
            message = f"{name}: {error}; {said}; the files are unchanged, run the same load again"
            try:
                repo.write(None, {_SEEN: _seen_with(repo, target, _export(tools, target), head)})
            except PlatformError as unread:
                message = f"{message} (the target could not be read back: {unread}; capture before loading)"
            if isinstance(error, Refused):
                raise Refused(message) from error
            raise PlatformError(message, applied) from error
    return reports


def _part(files: Mapping[str, bytes], platform: str) -> Snapshot:
    """What one adapter is given: its own folder and the connections, of which it reads its rows."""
    return Snapshot(
        {
            path: data
            for path, data in files.items()
            if path.startswith(f"{platform}/") or path == _CONNECTIONS
        }
    )


def _workflows(files: Mapping[str, bytes]) -> set[str]:
    """The names of the workflows of the files; a file name writes some characters as %XX."""
    return {
        unquote(path.removeprefix(_WORKFLOWS).removesuffix(".json"))
        for path in files
        if path.startswith(_WORKFLOWS)
    }


def _absent_connections(export: Mapping[str, bytes], committed: Mapping[str, bytes]) -> list[str]:
    """What the person must create before the load, each as `name (type, platform)`.

    Every listed row but Appsmith's, whose data sources the import creates by name, and n8n's, whose
    export lists only the credentials in use: its adapter refuses a missing one in `destructive`.
    """
    present = {
        (platform, name) for platform, name, _ in read_connections(export.get(_CONNECTIONS, b""))
    }
    return sorted(
        f"{name} ({kind}, {platform})"
        for platform, name, kind in read_connections(committed.get(_CONNECTIONS, b""))
        if platform not in ("appsmith", "n8n") and (platform, name) not in present
    )


def _version_notes(tools: Tools, target: Target) -> tuple[str, ...]:
    """The first call to each platform; a version other than the declared one is a warning."""
    notes = []
    for name, tool in tools.items():
        running = tool.version(target)
        declared = target.platforms[name].version if name in target.platforms else None
        if declared and running != declared:
            notes.append(f"{name} on {target.name} runs {running}, platform.toml says {declared}")
    return tuple(notes)


def _export(tools: Tools, target: Target) -> dict[str, bytes]:
    """The target's whole state as files; any failing platform fails all of them."""
    files: dict[str, bytes] = {}
    tables: list[bytes] = []
    for tool in tools.values():
        for path, content in tool.export(target).files.items():
            if path == _CONNECTIONS:
                tables.append(content)
            elif path in files:
                raise PlatformError(f"two platforms wrote {path}")
            else:
                files[path] = content
    if tables:
        files[_CONNECTIONS] = write_connections(set().union(*map(read_connections, tables)))
    return drop_data(files)


def _active_names(files: Mapping[str, bytes]) -> list[str]:
    if _ACTIVE not in files:
        return []
    try:
        names = json.loads(files[_ACTIVE])
    except ValueError as error:
        raise PlatformError(f"platform/{_ACTIVE} is not JSON: {error}") from None
    if not isinstance(names, list):
        raise PlatformError(f"platform/{_ACTIVE} must be a list of the active workflows' names")
    return names


def _is_empty(export: Mapping[str, bytes]) -> bool:
    """No NocoDB base, no application and no workflow (D-8)."""
    return not any(path.startswith(_OBJECTS) for path in export)


def _differing(one: Mapping[str, bytes], other: Mapping[str, bytes]) -> tuple[str, ...]:
    return tuple(
        sorted(path for path in one.keys() | other.keys() if one.get(path) != other.get(path))
    )


def _compare(
    repo: Repository, target: Target, export: Mapping[str, bytes]
) -> tuple[int, tuple[str, ...]]:
    paths = _differing(export, repo.committed_files())
    if not paths:
        return 0, ()
    seen = _seen(repo).get(target.name)
    behind = _is_empty(export) if seen is None else seen["digest"] == Snapshot(export).digest
    return (3 if behind else 1), paths


def _seen(repo: Repository) -> dict[str, dict[str, str]]:
    content = repo.read(_SEEN)
    if content is None:
        return {}
    try:
        seen = tomllib.loads(content.decode())
        return {
            name: {"digest": entry["digest"], "commit": entry["commit"]}
            for name, entry in seen.items()
        }
    except (ValueError, KeyError, TypeError) as error:
        raise PlatformError(
            f"platform/{_SEEN} is not readable: {error!r}; restore it from git"
        ) from None


def _seen_with(repo: Repository, target: Target, export: Mapping[str, bytes], head: str) -> bytes:
    seen = _seen(repo)
    seen[target.name] = {"digest": Snapshot(export).digest, "commit": head}
    # A JSON string is a valid TOML basic string.
    tables = (
        f"[{json.dumps(name)}]\ndigest = {json.dumps(entry['digest'])}\ncommit = {json.dumps(entry['commit'])}\n"
        for name, entry in sorted(seen.items())
    )
    return "\n".join(tables).encode()
