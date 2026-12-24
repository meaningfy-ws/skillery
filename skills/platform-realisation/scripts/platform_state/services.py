"""The use cases on a target: `capture` and `drift` (D-3, D-8, INV-2).

`tools` maps a platform's name, which is also its folder under `platform/`, to its adapter.
Two files are written by more than one hand, and each adapter's export holds only its own part:

- `connections.md`: one `- <name>: <type>` line per connection of the target whose secret the
  person supplies; the services write the union.
- `n8n/active.json`: `{"<target>": [names]}`; the services keep the entries of the other targets.
"""

from __future__ import annotations

import json
import tomllib
from collections.abc import Mapping
from collections.abc import Set as AbstractSet
from dataclasses import dataclass

from .adapters.repository import Repository
from .models import PlatformError, Refused, Report, Snapshot, Target, normalise
from .port import PlatformTool
from .secrets import EXCEPTIONS, Gate, drop_data

Tools = Mapping[str, PlatformTool]

_CONNECTIONS = "connections.md"
_ACTIVE = "n8n/active.json"
_SEEN = "seen.toml"
_OBJECTS = ("appsmith/", "nocodb/", "n8n/workflows/")
_CONNECTIONS_HEADER = "# Connections whose secret the person supplies\n\n"


@dataclass(frozen=True)
class Drift:
    """`code`: 0 the target equals `HEAD`; 1 the platform changed; 3 the target only lags behind."""

    code: int
    paths: tuple[str, ...] = ()
    notes: tuple[str, ...] = ()


def drift(repo: Repository, tools: Tools, target: Target) -> Drift:
    """Compare the target and `platform/` at `HEAD` with what was last seen; write nothing."""
    notes = _version_notes(tools, target)
    repo.head()
    export = _export(tools, target)
    code, paths = _compare(repo, target, export)
    return Drift(code, paths, notes)


def capture(
    repo: Repository, tools: Tools, target: Target, gate: Gate, allow_removal: AbstractSet[str] = frozenset()
) -> Report:
    """Write the target's state to `platform/`: all of it, or nothing."""
    gate.require()
    head = repo.head()
    dirty = repo.uncommitted()
    if dirty:
        raise Refused(f"uncommitted changes in platform/: {', '.join(dirty)}; commit or discard them first")
    notes = _version_notes(tools, target)
    export = _export(tools, target)
    if _compare(repo, target, export)[0] == 3:
        raise Refused(f"the target {target.name} is only behind HEAD; run load, there is nothing to capture")
    before = repo.working_files()
    files = _merged_with(before, export)
    removed = sorted(set(before) - set(files) - allow_removal)
    if removed:
        flags = " ".join(f"--allow-removal {path}" for path in removed)
        raise Refused(f"the capture would remove files; after the person confirms, name each: {flags}")
    gate.check(files, repo.read(EXCEPTIONS))
    repo.write(files, {_SEEN: _seen_with(repo, target, export, head)})
    changed = tuple(sorted(path for path in files.keys() | before.keys() if files.get(path) != before.get(path)))
    return Report(changed, notes)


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
    connections: set[str] = set()
    for tool in tools.values():
        for path, content in tool.export(target).files.items():
            if path == _CONNECTIONS:
                connections.update(line for line in content.decode().splitlines() if line.startswith("- "))
            elif path in files:
                raise PlatformError(f"two platforms wrote {path}")
            else:
                files[path] = content
    if connections:
        files[_CONNECTIONS] = (_CONNECTIONS_HEADER + "".join(f"{line}\n" for line in sorted(connections))).encode()
    return drop_data(files)


def _for_target(files: Mapping[str, bytes], target: Target) -> dict[str, bytes]:
    """`files` as far as they speak of this target: the other targets' active names left out."""
    view = dict(files)
    if _ACTIVE in view:
        view[_ACTIVE] = normalise({target.name: _active_names(view, target)})
    return view


def _active_names(files: Mapping[str, bytes], target: Target) -> list[str]:
    return _active(files).get(target.name, [])


def _active(files: Mapping[str, bytes]) -> dict[str, list[str]]:
    if _ACTIVE not in files:
        return {}
    try:
        data = json.loads(files[_ACTIVE])
    except ValueError as error:
        raise PlatformError(f"platform/{_ACTIVE} is not JSON: {error}") from None
    if not isinstance(data, dict):
        raise PlatformError(f"platform/{_ACTIVE} must map each target's name to its active workflows")
    return data


def _merged_with(before: Mapping[str, bytes], export: Mapping[str, bytes]) -> dict[str, bytes]:
    files = dict(export)
    if _ACTIVE in files:
        files[_ACTIVE] = normalise({**_active(before), **_active(files)})
    return files


def _is_empty(export: Mapping[str, bytes]) -> bool:
    """No NocoDB base, no application and no workflow (D-8)."""
    return not any(path.startswith(_OBJECTS) for path in export)


def _differing(one: Mapping[str, bytes], other: Mapping[str, bytes]) -> tuple[str, ...]:
    return tuple(sorted(path for path in one.keys() | other.keys() if one.get(path) != other.get(path)))


def _compare(repo: Repository, target: Target, export: Mapping[str, bytes]) -> tuple[int, tuple[str, ...]]:
    current = _for_target(export, target)
    paths = _differing(current, _for_target(repo.committed_files(), target))
    if not paths:
        return 0, ()
    seen = _seen(repo).get(target.name)
    if seen is None:
        behind = _is_empty(current)
    else:
        behind = seen["digest"] == Snapshot(current).digest
    return (3 if behind else 1), paths


def _seen(repo: Repository) -> dict[str, dict[str, str]]:
    content = repo.read(_SEEN)
    if content is None:
        return {}
    try:
        seen = tomllib.loads(content.decode())
        return {name: {"digest": entry["digest"], "commit": entry["commit"]} for name, entry in seen.items()}
    except (ValueError, KeyError, TypeError) as error:
        raise PlatformError(f"platform/{_SEEN} is not readable: {error!r}; restore it from git") from None


def _seen_with(repo: Repository, target: Target, export: Mapping[str, bytes], head: str) -> bytes:
    seen = _seen(repo)
    seen[target.name] = {"digest": Snapshot(_for_target(export, target)).digest, "commit": head}
    # A JSON string is a valid TOML basic string.
    tables = (
        f"[{json.dumps(name)}]\ndigest = {json.dumps(entry['digest'])}\ncommit = {json.dumps(entry['commit'])}\n"
        for name, entry in sorted(seen.items())
    )
    return "\n".join(tables).encode()
