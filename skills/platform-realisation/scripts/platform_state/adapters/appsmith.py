"""Appsmith over the instance's own HTTP export and import of an application (D-5).

One application is one file, `appsmith/<name>.json`, holding the allow-listed fields of the edit copy
(D-6): no data source setting, no published copy. Objects are matched by name, so the applications of
every workspace the account sees are read; a new one is imported into the target's `workspace`.
"""

from __future__ import annotations

import http.cookiejar
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Mapping
from collections.abc import Set as AbstractSet
from dataclasses import dataclass

from ..models import (
    PlatformError,
    Refused,
    Report,
    Snapshot,
    Target,
    fill_placeholders,
    normalise,
    require_unique_names,
    to_placeholders,
    write_connections,
)
from ..port import PlatformTool, ReferenceSource

_FOLDER = "appsmith/"
_TIMEOUT = 120
_BOUNDARY = "platform-state-application"
_FOUND = 302  # the redirect a sign-in answers with
_SIGN_IN_ERROR = "error"  # in the query of the address a refused sign-in points to
_XSRF_COOKIE = "XSRF-TOKEN"
_SLASH = "/"
_BACKSLASH = "\\"
_NOCODB = "nocodb"

_APPLICATION = (
    "name",
    "slug",
    "icon",
    "color",
    "pages",
    "applicationVersion",
    "evaluationVersion",
    "appLayout",
    "unpublishedAppLayout",
    "unpublishedApplicationDetail",
    "unpublishedCustomJSLibs",
    "collapseInvisibleWidgets",
    "embedSetting",
)
_PAGE = ("name", "slug", "customSlug", "icon", "isHidden", "layouts")
_LAYOUT = ("id", "dsl", "layoutOnLoadActions")
_ACTION = (
    "name",
    "pageId",
    "collectionId",
    "fullyQualifiedName",
    "actionConfiguration",
    "runBehaviour",
    "userSetOnLoad",
    "confirmBeforeExecute",
    "dynamicBindingPathList",
    "jsonPathKeys",
    "datasource",
)
_COLLECTION = ("name", "pageId", "pluginId", "pluginType", "body", "variables")
_SOURCE_REFERENCE = ("id", "name", "pluginId")


@dataclass(frozen=True)
class _Import:
    """One application to import: its name, its document and where it goes."""

    name: str
    document: object
    existing: Mapping | None
    new_workspace: str | None


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """A redirect is never followed: it could carry the password or the session elsewhere."""

    def redirect_request(self, *args, **kwargs):
        return None


def _opener(url: str, jar: http.cookiejar.CookieJar):
    handlers = [_NoRedirect(), urllib.request.HTTPCookieProcessor(jar)]
    if urllib.parse.urlsplit(url).hostname in ("127.0.0.1", "localhost", "::1"):
        handlers.append(
            urllib.request.ProxyHandler({})
        )  # a local password never goes through a proxy
    return urllib.request.build_opener(*handlers)


class _Session:
    """One signed-in conversation with one instance."""

    def __init__(
        self, target: Target, environ: Mapping[str, str], opener_factory: Callable
    ) -> None:
        platform = target.platforms.get("appsmith")
        if platform is None:
            raise PlatformError(f"target {target.name!r} has no [target.appsmith] in platform.toml")
        self.url = platform.url.rstrip("/")
        self.workspace = platform.workspace
        self._jar = http.cookiejar.CookieJar()
        self._opener = opener_factory(self.url, self._jar)
        self._sign_in(platform.user_env, platform.key_env, environ)

    def _sign_in(self, user_env: str | None, key_env: str, environ: Mapping[str, str]) -> None:
        if not user_env:
            raise PlatformError("set user_env under [target.appsmith] in platform.toml")
        for variable in (user_env, key_env):
            if not environ.get(variable):
                raise PlatformError(f"set the environment variable {variable}")
        self._send("GET", "/api/v1/users/me")  # sets the XSRF cookie the login needs
        form = urllib.parse.urlencode(
            {"username": environ[user_env], "password": environ[key_env]}
        ).encode()
        location = self._send(
            "POST", "/api/v1/login", form, "application/x-www-form-urlencoded", redirect=True
        )
        if not location or _SIGN_IN_ERROR in urllib.parse.urlsplit(location).query:
            raise PlatformError(f"Appsmith refused the sign-in: check {user_env} and {key_env}")

    def _send(
        self,
        method: str,
        path: str,
        body: bytes | None = None,
        content_type: str | None = None,
        *,
        redirect: bool = False,
    ):
        """The answer's bytes; with `redirect`, the address the expected 302 points to."""
        headers = {"X-Requested-By": "Appsmith", "Origin": self.url}
        for cookie in self._jar:
            if cookie.name == _XSRF_COOKIE:
                headers["X-XSRF-TOKEN"] = cookie.value
        if content_type:
            headers["Content-Type"] = content_type
        request = urllib.request.Request(self.url + path, data=body, headers=headers, method=method)
        try:
            with self._opener.open(request, timeout=_TIMEOUT) as answer:
                raw = answer.read()
        except urllib.error.HTTPError as error:
            if redirect and error.code == _FOUND:
                return error.headers.get("Location")
            # The answer's text is left out: it may repeat what was sent.
            raise PlatformError(f"Appsmith {method} {path}: HTTP {error.code}") from None
        except OSError as error:
            raise PlatformError(f"Appsmith {method} {path} at {self.url}: {error}") from None
        return None if redirect else raw

    def document(
        self, method: str, path: str, body: bytes | None = None, content_type: str | None = None
    ) -> dict:
        try:
            document = json.loads(self._send(method, path, body, content_type))
        except (ValueError, TypeError):
            document = None
        if not isinstance(document, dict):
            raise PlatformError(f"Appsmith {method} {path}: the answer is not a JSON object")
        return document

    def data(
        self, method: str, path: str, body: bytes | None = None, content_type: str | None = None
    ):
        document = self.document(method, path, body, content_type)
        if not document.get("responseMeta", {}).get("success"):
            raise PlatformError(f"Appsmith {method} {path}: the call did not succeed")
        return document.get("data")

    def workspaces(self) -> list[dict]:
        return self.data("GET", "/api/v1/workspaces/home")

    def applications(self) -> dict[str, dict]:
        """Name to `{id, workspaceId}`, over every workspace the account sees."""
        found = [
            {**application, "workspaceId": workspace["id"]}
            for workspace in self.workspaces()
            for application in self.data(
                "GET", f"/api/v1/applications/home?workspaceId={workspace['id']}"
            )
        ]
        require_unique_names("Appsmith application", [(app["name"], app["id"]) for app in found])
        return {app["name"]: app for app in found}

    def export(self, application: Mapping[str, str]) -> dict:
        return self.document("GET", f"/api/v1/applications/export/{application['id']}")

    def new_application_workspace(self) -> str:
        workspaces = self.workspaces()
        if self.workspace is None and len(workspaces) == 1:
            return workspaces[0]["id"]
        for workspace in workspaces:
            if workspace["name"] == self.workspace:
                return workspace["id"]
        names = ", ".join(sorted(workspace["name"] for workspace in workspaces))
        raise PlatformError(f"set workspace under [target.appsmith] to one of: {names}")


def _keep(data: Mapping, fields: tuple[str, ...]) -> dict:
    return {name: data[name] for name in fields if name in data}


def _live(items: list, copy: str) -> list:
    """The items of the edit copy; one deleted there waits for a publish and is left out."""
    return [item for item in items if item.get(copy) and not item[copy].get("deletedAt")]


def _page(page: Mapping) -> dict:
    edit = _keep(page["unpublishedPage"], _PAGE)
    edit["layouts"] = [_keep(layout, _LAYOUT) for layout in edit.get("layouts", [])]
    for layout in edit["layouts"]:
        if not layout.get("layoutOnLoadActions"):
            layout.pop(
                "layoutOnLoadActions", None
            )  # an import writes [] where the source had nothing
    return {**_keep(page, ("gitSyncId",)), "unpublishedPage": edit}


def _action(action: Mapping) -> dict:
    edit = _keep(action["unpublishedAction"], _ACTION)
    source = edit.get("datasource") or {}
    if (source.get("datasourceConfiguration") or {}).get("url"):
        raise Refused(
            f"the query {edit.get('name')!r} holds its own address: save it as a named data source in Appsmith"
        )
    edit["datasource"] = _keep(source, _SOURCE_REFERENCE)
    return {
        **_keep(action, ("id", "pluginId", "pluginType", "gitSyncId")),
        "unpublishedAction": edit,
    }


def _collection(collection: Mapping) -> dict:
    return {
        **_keep(collection, ("id", "gitSyncId")),
        "unpublishedCollection": _keep(collection["unpublishedCollection"], _COLLECTION),
    }


def _allowed(exported: Mapping) -> dict:
    """The allow-list of D-6 over an exported application."""
    return {
        **_keep(
            exported,
            ("artifactJsonType", "clientSchemaVersion", "serverSchemaVersion", "editModeTheme"),
        ),
        "exportedApplication": _keep(exported["exportedApplication"], _APPLICATION),
        "customJSLibList": sorted(
            exported.get("customJSLibList") or [], key=lambda item: str(item.get("uidString"))
        ),
        "datasourceList": sorted(
            (
                _keep(source, ("name", "pluginId"))
                for source in exported.get("datasourceList") or []
            ),
            key=lambda source: source["name"],
        ),
        "pageList": [
            _page(page) for page in _live(exported.get("pageList") or [], "unpublishedPage")
        ],
        "actionList": sorted(
            (
                _action(item)
                for item in _live(exported.get("actionList") or [], "unpublishedAction")
            ),
            key=lambda item: item["id"],
        ),
        "actionCollectionList": sorted(
            (
                _collection(item)
                for item in _live(
                    exported.get("actionCollectionList") or [], "unpublishedCollection"
                )
            ),
            key=lambda item: item["id"],
        ),
    }


def _page_names(document: Mapping) -> set[str]:
    return {
        page["unpublishedPage"]["name"]
        for page in _live(document.get("pageList") or [], "unpublishedPage")
    }


def _applications_of(snapshot: Snapshot) -> dict[str, dict]:
    documents = {}
    for path, content in sorted(snapshot.files.items()):
        if not path.startswith(_FOLDER):
            continue
        try:
            document = json.loads(content)
            name = document["exportedApplication"]["name"]
        except (ValueError, KeyError, TypeError):
            raise PlatformError(f"{path} is not an Appsmith application file") from None
        if path != f"{_FOLDER}{name}.json":
            raise PlatformError(f"{path} holds the application {name!r}: name the file after it")
        documents[name] = document
    return documents


def _removals(
    session: _Session, current: Mapping[str, dict], wanted: Mapping[str, dict]
) -> set[str]:
    found = {f"application/{name}" for name in current.keys() - wanted.keys()}
    for name in current.keys() & wanted.keys():
        gone = _page_names(session.export(current[name])) - _page_names(wanted[name])
        found |= {f"page/{name}/{page}" for page in gone}
    return found


class AppsmithTool(PlatformTool):
    def __init__(
        self,
        references: ReferenceSource,
        environ: Mapping[str, str] = os.environ,
        opener_factory: Callable = _opener,
    ) -> None:
        self._references = references  # NocoDB's ids (D-4a)
        self._environ = environ
        self._opener_factory = opener_factory

    def version(self, target: Target) -> str:
        return self._session(target).document("GET", "/info")["version"]

    def export(self, target: Target) -> Snapshot:
        session = self._session(target)
        applications = session.applications()
        values = self._values(target) if applications else {}
        files: dict[str, bytes] = {}
        connections: set[tuple[str, str]] = set()  # (name, type)
        for name, application in applications.items():
            if _SLASH in name or _BACKSLASH in name:
                raise PlatformError(
                    f"the application name {name!r} cannot be a file name: rename it in Appsmith"
                )
            document = _allowed(session.export(application))
            connections |= {
                (source["name"], source["pluginId"]) for source in document["datasourceList"]
            }
            files[f"{_FOLDER}{name}.json"] = normalise(to_placeholders(document, values))
        if connections:
            files["connections.md"] = write_connections(
                ("appsmith", name, kind) for name, kind in connections
            )
        return Snapshot(files)

    def destructive(self, target: Target, snapshot: Snapshot) -> AbstractSet[str]:
        session = self._session(target)
        return _removals(session, session.applications(), _applications_of(snapshot))

    def apply(
        self,
        target: Target,
        snapshot: Snapshot,
        destroy: AbstractSet[str],
        activate: AbstractSet[str],
    ) -> Report:
        """Import and publish every application file, then remove what `destroy` names.

        `activate` is for workflows and is ignored. Every refusal comes before the first write.
        """
        session = self._session(target)
        wanted = _applications_of(snapshot)
        values = self._values(target) if wanted else {}
        filled = {name: fill_placeholders(document, values) for name, document in wanted.items()}
        current = session.applications()
        removals = _removals(session, current, wanted)
        if unnamed := removals - destroy:
            raise Refused(
                f"this removes what was not named: add --destroy {' --destroy '.join(sorted(unnamed))}"
            )
        new_workspace = (
            session.new_application_workspace() if wanted.keys() - current.keys() else None
        )

        applied: list[str] = []
        try:
            for name, document in filled.items():
                wanted_one = _Import(name, document, current.get(name), new_workspace)
                self._import(session, wanted_one, applied)
            for name in sorted(current.keys() - wanted.keys()):
                session.data("DELETE", f"/api/v1/applications/{current[name]['id']}")
                applied.append(f"removed application/{name}")
            notes = self._unset_sources(session, filled, current, new_workspace)
        except PlatformError as error:
            raise PlatformError(str(error), tuple(applied)) from None
        applied += sorted(item for item in removals if item.startswith("page/"))
        return Report(tuple(applied), notes)

    def _session(self, target: Target) -> _Session:
        return _Session(target, self._environ, self._opener_factory)

    def _values(self, target: Target) -> dict[str, str]:
        values = dict(self._references.references(target)) if _NOCODB in target.platforms else {}
        if n8n := target.platforms.get("n8n"):
            values["n8n.url"] = (n8n.internal_url or n8n.url).rstrip("/")
        return values

    @staticmethod
    def _import(session: _Session, wanted: _Import, applied: list[str]) -> None:
        name, document, existing, new_workspace = (
            wanted.name,
            wanted.document,
            wanted.existing,
            wanted.new_workspace,
        )
        workspace = existing["workspaceId"] if existing else new_workspace
        # Without the id, an application of the same name is imported beside the old one.
        query = f"?applicationId={existing['id']}" if existing else ""
        body = (
            (
                f'--{_BOUNDARY}\r\nContent-Disposition: form-data; name="file"; filename="application.json"\r\n'
                "Content-Type: application/json\r\n\r\n"
            ).encode()
            + normalise(document)
            + f"\r\n--{_BOUNDARY}--\r\n".encode()
        )
        imported = session.data(
            "POST",
            f"/api/v1/applications/import/{workspace}{query}",
            body,
            f"multipart/form-data; boundary={_BOUNDARY}",
        )["application"]
        applied.append(f"application/{name}")
        if imported["name"] != name:
            raise PlatformError(
                f"Appsmith imported {name!r} as {imported['name']!r}: remove that one, then load again"
            )
        session.data(
            "POST", f"/api/v1/applications/publish/{imported['id']}", b"{}", "application/json"
        )

    @staticmethod
    def _unset_sources(
        session: _Session,
        documents: Mapping[str, dict],
        current: Mapping[str, dict],
        new_workspace: str | None,
    ) -> tuple[str, ...]:
        """A line for each data source of the loaded applications that has no setting on the target."""
        used: dict[str, set[str]] = {}
        for name, document in documents.items():
            workspace = current[name]["workspaceId"] if name in current else new_workspace
            used.setdefault(workspace, set()).update(
                source["name"] for source in document["datasourceList"]
            )
        unset: set[str] = set()
        for workspace, names in used.items():
            for source in session.data("GET", f"/api/v1/datasources?workspaceId={workspace}"):
                storages = (source.get("datasourceStorages") or {}).values()
                if source["name"] in names and not any(
                    s.get("datasourceConfiguration") for s in storages
                ):
                    unset.add(source["name"])
        return tuple(
            f"set the URL and secret of the data source {name!r} in Appsmith"
            for name in sorted(unset)
        )
