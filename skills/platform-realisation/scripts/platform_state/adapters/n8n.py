"""n8n: workflows through the command line, activity, credentials and removal through the public API (D-5).

`cli` of the target ends with the n8n program; what stands before it reaches the machine n8n runs
on (`docker exec <container>`), and the files are copied in and out through it.
"""

from __future__ import annotations

import json
import os
import shlex
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Mapping, Sequence
from collections.abc import Set as AbstractSet

from ..models import (
    Platform,
    PlatformError,
    Refused,
    Report,
    Snapshot,
    Target,
    fill_placeholders,
    normalise,
    read_connections,
    require_unique_names,
    to_placeholders,
    write_connections,
)
from ..port import PlatformTool, ReferenceSource

_WORKFLOWS = "n8n/workflows/"
_ACTIVE = "n8n/active.json"
_CONNECTIONS = "connections.md"
# The allow-list (D-6): a field not named here never leaves the platform.
_WORKFLOW_FIELDS = ("id", "name", "description", "nodes", "connections", "settings", "nodeGroups")
_NODE_FIELDS = (
    "id", "name", "type", "typeVersion", "position", "parameters", "credentials", "webhookId", "disabled",
    "notes", "notesInFlow", "onError", "continueOnFail", "retryOnFail", "maxTries", "waitBetweenTries",
    "alwaysOutputData", "executeOnce",
)  # fmt: skip
_CHUNK = 30_000  # characters; the system limits one command argument to 128 KiB
_DELETE_TRIES = 30
_FIRST_REFUSAL = 300  # the lowest status that is not an answer to read
_STILL_UNPUBLISHING = 409
_POST = "POST"
_NOCODB = "nocodb"
_N8N = "n8n"

Request = Callable[[str, str, Mapping[str, str], bytes | None], tuple[int, bytes]]
Run = Callable[[Sequence[str]], str]


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """A redirect is never followed: it could carry the key elsewhere."""

    def redirect_request(self, *args, **kwargs):
        return None


def http_request(
    method: str, url: str, headers: Mapping[str, str], body: bytes | None = None
) -> tuple[int, bytes]:
    handlers: list = [_NoRedirect()]
    if urllib.parse.urlsplit(url).hostname in ("127.0.0.1", "localhost", "::1"):
        handlers.append(
            urllib.request.ProxyHandler({})
        )  # a proxy cannot reach this machine's ports
    request = urllib.request.Request(url, data=body, headers=dict(headers), method=method)
    try:
        with urllib.request.build_opener(*handlers).open(request, timeout=60) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as error:
        return error.code, error.read()


def run_command(argv: Sequence[str]) -> str:
    try:
        done = subprocess.run(
            list(argv), capture_output=True, encoding="utf-8", timeout=300, check=False
        )
    except FileNotFoundError:
        raise PlatformError(
            f"{argv[0]} is not installed; set `cli` of n8n in platform.toml"
        ) from None
    except subprocess.TimeoutExpired:
        raise PlatformError(f"the n8n command did not end within 300 s: {argv[0]}") from None
    if done.returncode:
        # The end of stderr only: standard output can hold the content of a file.
        raise PlatformError(
            f"the n8n command failed ({done.returncode}): {done.stderr.strip()[-300:]}"
        )
    return done.stdout


class N8nTool(PlatformTool):
    def __init__(
        self,
        nocodb: ReferenceSource,
        *,
        request: Request = http_request,
        run: Run = run_command,
        wait: Callable[[float], None] = time.sleep,
    ) -> None:
        self._nocodb = nocodb
        self._request = request
        self._run = run
        self._wait = wait

    def version(self, target: Target) -> str:
        self._call(target, "GET", "workflows?limit=1")
        lines = self._cli(target, "--version").strip().splitlines()
        return lines[-1].strip() if lines else ""

    def export(self, target: Target) -> Snapshot:
        live = self._live(target)
        workflows = self._exported(target, live)
        connections: dict[tuple[str, str], set[str]] = {}
        for workflow in workflows.values():
            for kind, credential in _credentials(workflow):
                connections.setdefault((credential["name"], kind), set()).add(credential.get("id"))
                credential["id"] = f"${{connection:{credential['name']}}}"
        for (name, kind), idents in connections.items():
            require_unique_names(f"{kind} connection", ((name, str(ident)) for ident in idents))

        references = self._references(target)
        files = {
            _file_of(name): normalise(to_placeholders(workflow, references))
            for name, workflow in workflows.items()
        }
        files[_ACTIVE] = normalise(sorted(name for name, item in live.items() if item["active"]))
        files[_CONNECTIONS] = write_connections(("n8n", name, kind) for name, kind in connections)
        return Snapshot(files)

    def destructive(self, target: Target, snapshot: Snapshot) -> AbstractSet[str]:
        wanted = _wanted(snapshot)
        # A missing connection is refused here: this runs before a load's first write, and an export
        # cannot show it, since it lists only the credentials a workflow uses (D-7 rule 5).
        self._set_connection_ids(target, wanted, _listed_connections(snapshot))
        live = self._live(target)
        # Two files with one id are refused here too: `apply` runs after NocoDB was written.
        _set_workflow_ids(wanted, live)
        return {f"workflow/{name}" for name in live if name not in wanted}

    def apply(
        self,
        target: Target,
        snapshot: Snapshot,
        destroy: AbstractSet[str],
        activate: AbstractSet[str],
    ) -> Report:
        wanted = _wanted(snapshot)
        live = self._live(target)
        # Everything that can be refused is checked here, before the first write.
        if unknown := sorted(set(activate) - set(wanted)):
            raise Refused(f"--activate names no workflow of platform/: {', '.join(unknown)}")
        removals = sorted(set(live) - set(wanted))
        if unnamed := [
            f"--destroy workflow/{name}" for name in removals if f"workflow/{name}" not in destroy
        ]:
            raise Refused(f"the load removes workflows; to go on, name each: {' '.join(unnamed)}")
        self._set_connection_ids(target, wanted, _listed_connections(snapshot))
        filled = fill_placeholders(wanted, self._references(target))
        _set_workflow_ids(filled, live)

        were_active = {name for name, item in live.items() if item["active"] and name in wanted}
        applied: list[str] = []
        notes: list[str] = []
        try:
            for name in removals:
                self._remove(target, live[name]["id"], name)
                applied.append(f"removed workflow/{name}")
            if filled:
                try:
                    self._import(target, filled)
                except PlatformError:
                    # An import deactivates what it reaches, also when it fails part way.
                    self._activate(target, were_active, notes)
                    raise
                applied.extend(f"workflow/{name}" for name in sorted(filled))
            self._activate(target, were_active | set(activate), notes)
            notes.extend(self._left_inactive(target, snapshot, live))
        except PlatformError as error:
            raise PlatformError("; ".join([str(error), *notes]), applied=tuple(applied)) from None
        return Report(applied=tuple(applied), notes=tuple(notes))

    # --- the public API

    def _call(
        self, target: Target, method: str, path: str, *, allowed: tuple[int, ...] = ()
    ) -> tuple[int, object]:
        platform = _platform(target)
        key = os.environ.get(platform.key_env)
        if not key:
            raise PlatformError(
                f"set the environment variable {platform.key_env} to the n8n API key"
            )
        if not (key.isascii() and key.isprintable()):
            # The request's own error would quote the key.
            raise PlatformError(
                f"{platform.key_env} holds a line end or another character no API key has; set it again"
            )
        url = f"{platform.url.rstrip('/')}/api/v1/{path}"
        headers = {
            "X-N8N-API-KEY": key,
            "Accept": "application/json",
            "Content-Type": "application/json",
        }
        try:
            status, raw = self._request(method, url, headers, b"{}" if method == _POST else None)
        except (OSError, ValueError) as error:
            raise PlatformError(f"n8n is not reachable at {platform.url}: {error}") from None
        if status in allowed:
            return status, None
        # The answer's body is not shown: it can quote a value.
        if status >= _FIRST_REFUSAL:
            raise PlatformError(f"n8n answered {status} to {method} {path.split('?')[0]}")
        try:
            return status, json.loads(raw or b"null")
        except ValueError:
            raise PlatformError(f"n8n at {platform.url} did not answer JSON; check `url`") from None

    def _list(self, target: Target, what: str) -> list[dict]:
        items: list[dict] = []
        cursor, seen = "", set()
        while True:
            _, page = self._call(target, "GET", f"{what}?limit=250{cursor}")
            items.extend(page["data"])
            following = page.get("nextCursor")
            if not following:
                return items
            if following in seen:
                raise PlatformError(f"n8n repeats a page of {what}; the list cannot be read whole")
            seen.add(following)
            cursor = f"&cursor={urllib.parse.quote(following)}"

    def _live(self, target: Target) -> dict[str, dict]:
        """The workflows that are not archived, by name."""
        items = [item for item in self._list(target, "workflows") if not item.get("isArchived")]
        require_unique_names("workflow", ((item["name"], item["id"]) for item in items))
        return {item["name"]: item for item in items}

    def _activate(self, target: Target, names: AbstractSet[str], notes: list[str]) -> None:
        if not names:
            return
        try:
            live, unread = self._live(target), None
        except PlatformError as error:
            live, unread = {}, error
        for name in sorted(names):
            try:
                if unread:
                    raise unread
                if name not in live:
                    raise PlatformError("it is not on the target")
                if not live[name]["active"]:
                    self._call(target, "POST", f"workflows/{live[name]['id']}/activate")
            except PlatformError as error:
                # A later load cannot tell it was active, so the person is told how to ask for it.
                again = f"add --activate {shlex.quote(name)} to the next load"
                notes.append(f"workflow {name} could not be activated: {error}; {again}")

    def _left_inactive(
        self, target: Target, snapshot: Snapshot, before: Mapping[str, dict]
    ) -> list[str]:
        """The workflows the person may want to start: new ones, and those `active.json` names."""
        recorded = json.loads(snapshot.files.get(_ACTIVE, b"[]"))
        notes = []
        for name, item in sorted(self._live(target).items()):
            if item["active"] or (name in before and name not in recorded):
                continue
            was = ", active in active.json" if name in recorded else ""
            notes.append(
                f"workflow {name} is inactive{was}; to start it, load with --activate {name}"
            )
        return notes

    def _remove(self, target: Target, ident: str, name: str) -> None:
        self._call(target, "POST", f"workflows/{ident}/archive")
        for _ in range(_DELETE_TRIES):
            # 409 while the workflow is still being unpublished.
            status, _ = self._call(
                target, "DELETE", f"workflows/{ident}", allowed=(_STILL_UNPUBLISHING,)
            )
            if status != _STILL_UNPUBLISHING:
                return
            self._wait(1)
        raise PlatformError(
            f"n8n did not delete workflow {name}; delete it on screen, then load again"
        )

    def _set_connection_ids(
        self, target: Target, workflows: Mapping[str, dict], listed: AbstractSet[tuple[str, str]]
    ) -> None:
        """Write this target's credential id into each node, found by type and name.

        Every connection a node uses or `connections.md` lists, as (type, name), must be there (D-7 rule 5).
        """
        used = [pair for workflow in workflows.values() for pair in _credentials(workflow)]
        needed = set(listed) | {(kind, credential["name"]) for kind, credential in used}
        if not needed:
            return
        present: dict[tuple[str, str], list[str]] = {}
        for item in self._list(target, "credentials"):
            present.setdefault((item["type"], item["name"]), []).append(item["id"])
        if missing := sorted(f"{name} ({kind})" for kind, name in needed - set(present)):
            raise Refused(
                f"create these connections in n8n on {target.name}, then load again: {', '.join(missing)}"
            )
        for kind, credential in used:
            idents = present[kind, credential["name"]]
            require_unique_names(
                f"{kind} connection", ((credential["name"], ident) for ident in idents)
            )
            credential["id"] = idents[0]

    # --- the command line

    def _cli(self, target: Target, *args: str) -> str:
        return self._run([*_platform(target).cli, *args])

    def _shell(self, target: Target, *argv: str) -> str:
        """A command on the machine n8n runs on."""
        return self._run([*_platform(target).cli[:-1], *argv])

    def _exported(self, target: Target, live: Mapping[str, dict]) -> dict[str, dict]:
        """The allowed fields of every live workflow, by name."""
        if not live:
            return {}  # the command fails when there is nothing to export
        folder = self._shell(target, "mktemp", "-d").strip()
        try:
            self._cli(target, "export:workflow", "--all", "--separate", f"--output={folder}")
            paths = self._shell(target, "find", folder, "-name", "*.json").split("\n")
            raw = [json.loads(self._shell(target, "cat", path)) for path in paths if path]
        finally:
            self._shell(target, "rm", "-rf", folder)
        found = {item["id"]: item for item in raw}
        if unread := sorted(name for name, item in live.items() if item["id"] not in found):
            raise PlatformError(f"the n8n export is short, it misses: {', '.join(unread)}")
        return {name: _allowed(found[item["id"]]) for name, item in live.items()}

    def _import(self, target: Target, workflows: Mapping[str, dict]) -> None:
        folder = self._shell(target, "mktemp", "-d").strip()
        try:
            for number, workflow in enumerate(workflows.values()):
                # `isArchived`: an import over an archived workflow of the same id brings it back.
                content = json.dumps(workflow | {"isArchived": False}, ensure_ascii=False)
                for start in range(0, len(content), _CHUNK):
                    chunk = content[start : start + _CHUNK]
                    self._shell(
                        target,
                        "sh",
                        "-c",
                        'printf %s "$1" >> "$2"',
                        "sh",
                        chunk,
                        f"{folder}/{number}.json",
                    )
            self._cli(target, "import:workflow", "--separate", f"--input={folder}")
        finally:
            self._shell(target, "rm", "-rf", folder)

    def _references(self, target: Target) -> dict[str, str]:
        platform = _platform(target)
        references = dict(self._nocodb.references(target)) if _NOCODB in target.platforms else {}
        references["n8n.url"] = (platform.internal_url or platform.url).rstrip("/")
        return references


def _platform(target: Target) -> Platform:
    platform = target.platforms.get("n8n")
    if platform is None or len(platform.cli) == 0:
        raise PlatformError(
            f'set `url`, `key_env` and `cli` under [target.n8n] of "{target.name}" in platform.toml'
        )
    return platform


def _credentials(workflow: Mapping) -> list[tuple[str, dict]]:
    """(type, credential) of every node; the credential is the object in the workflow itself."""
    return [
        (kind, credential)
        for node in workflow.get("nodes", [])
        for kind, credential in (node.get("credentials") or {}).items()
    ]


def _allowed(workflow: Mapping) -> dict:
    kept = {key: workflow[key] for key in _WORKFLOW_FIELDS if key in workflow}
    kept["nodes"] = [
        {k: node[k] for k in _NODE_FIELDS if k in node} for node in workflow.get("nodes", [])
    ]
    for node in kept["nodes"]:
        if node.get("credentials"):
            node["credentials"] = {
                kind: {"id": item.get("id"), "name": item["name"]}
                for kind, item in node["credentials"].items()
            }
    kept["tags"] = sorted(
        ({"name": tag["name"]} for tag in workflow.get("tags") or []), key=lambda t: t["name"]
    )
    return kept


def _listed_connections(snapshot: Snapshot) -> set[tuple[str, str]]:
    """(type, name) of the n8n rows of `connections.md`; the other platforms' rows are not ours."""
    rows = read_connections(snapshot.files.get(_CONNECTIONS, b""))
    return {(kind, name) for platform, name, kind in rows if platform == _N8N}


def _file_of(name: str) -> str:
    """The file of a workflow: the name, with what would leave the folder written as %XX."""
    safe = name.replace("%", "%25").replace("/", "%2F").replace("\\", "%5C")
    if safe.startswith("."):
        safe = "%2E" + safe[1:]
    return f"{_WORKFLOWS}{safe}.json"


def _wanted(snapshot: Snapshot) -> dict[str, dict]:
    """The workflows of the files, by name."""
    documents = []
    for path, content in sorted(snapshot.files.items()):
        if path.startswith(_WORKFLOWS):
            try:
                document = json.loads(content)
                documents.append((document["name"], path, document))
            except (ValueError, KeyError, TypeError):
                raise PlatformError(f"not a workflow with a name: {path}") from None
    require_unique_names("workflow", ((name, path) for name, path, _ in documents))
    return {name: document for name, _, document in documents}


def _set_workflow_ids(workflows: Mapping[str, dict], live: Mapping[str, dict]) -> None:
    """A workflow already on the target keeps the target's id; a new one brings its file's, if it has one."""
    owners: dict[str, str] = {}
    for name in sorted(workflows, key=lambda name: name not in live):
        if name in live:
            workflows[name]["id"] = live[name]["id"]
        ident = workflows[name].get("id")
        if ident is None:
            continue
        if ident in owners:
            raise Refused(
                f"workflows {owners[ident]} and {name} carry one id; delete `id` from the file of {name}"
            )
        owners[ident] = name
