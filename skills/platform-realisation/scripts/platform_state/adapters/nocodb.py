"""NocoDB over its meta API (D-5). It has no schema export, so the tool writes its own file.

`nocodb/schema.json` names bases, tables, columns and views, never ids, and keeps columns in their
order: that order is the one links are made in. No record is read except the key column of a demo load.
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Mapping, Sequence
from collections.abc import Set as AbstractSet

from ..models import (
    PlatformError,
    Refused,
    Report,
    Snapshot,
    Target,
    normalise,
    require_unique_names,
    write_connections,
)
from ..port import PlatformTool, ReferenceSource, RowStore

_FILE = "nocodb/schema.json"
# NocoDB has no connections of its own: its part of `connections.md` is the header only (D-12).
_CONNECTIONS = write_connections(())
_TIMEOUT = 120
_PAGE_ROWS = 1000
# Every fresh instance holds this base with this one table: it is nobody's work until it holds more.
_SAMPLE = ("Getting Started", ["Features"])
# Not carried (references/nocodb.md, `platform/limits.md`): left alone in the files and on the target.
_NOT_CARRIED = {"Formula", "Lookup", "Rollup", "QrCode", "Barcode", "Button"}
_LINKS = {"Links", "LinkToAnotherRecord"}
_PREFIX = re.compile(r"^nc_[a-z0-9_]{4}___")  # the per-base prefix of physical and system names
_VIEW_TYPES = {3: "grids", 1: "forms"}
_PLAIN = ("column_name", "uidt", "pv", "rqd", "unique", "cdf", "description")
_FLAGS = ("pv", "rqd", "unique")
_FILTER = ("comparison_op", "comparison_sub_op", "logical_op", "value")
# Keys of a column or of a view's entry in the schema file.
_LINK_KEY = "link"
_OPTIONS_KEY = "options"
_COLUMN_KEY = "column"
_WIDTH_KEY = "width"
# Link types.
_MANY_TO_MANY = "mm"
_BELONGS_TO = "bt"
# Kinds of a removal's logical name, and what parts its path.
_BASE_KIND = "base"
_VIEW_KIND = "view"
_PATH_SEPARATOR = "/"
_PLACEHOLDER_END = "}"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """A redirect is never followed: it could carry the token elsewhere."""

    def redirect_request(self, *args, **kwargs):
        return None


def _opener(url: str):
    handlers: list = [_NoRedirect()]
    if urllib.parse.urlsplit(url).hostname in ("127.0.0.1", "localhost", "::1"):
        handlers.append(urllib.request.ProxyHandler({}))  # a local token never goes through a proxy
    return urllib.request.build_opener(*handlers)


class _Client:
    """The API of one instance."""

    def __init__(
        self, target: Target, environ: Mapping[str, str], opener_factory: Callable
    ) -> None:
        platform = target.platforms.get("nocodb")
        if platform is None:
            raise PlatformError(f"target {target.name!r} has no [target.nocodb] in platform.toml")
        if not environ.get(platform.key_env):
            raise PlatformError(f"set the environment variable {platform.key_env}")
        self.url = platform.url.rstrip("/")
        self.internal_url = (platform.internal_url or platform.url).rstrip("/")
        self._key = environ[platform.key_env]
        if not (self._key.isascii() and self._key.isprintable()):
            # The request's own error would quote the token.
            raise PlatformError(
                f"{platform.key_env} holds a line end or another character no token has; set it again"
            )
        self._opener = opener_factory(self.url)

    def call(self, method: str, path: str, body: object = None):
        headers = {"xc-token": self._key, "Content-Type": "application/json"}
        data = None if body is None else json.dumps(body).encode()
        request = urllib.request.Request(self.url + path, data=data, headers=headers, method=method)
        try:
            with self._opener.open(request, timeout=_TIMEOUT) as answer:
                raw = answer.read()
        except urllib.error.HTTPError as error:
            # The answer's text is left out: it may repeat what was sent.
            raise PlatformError(f"NocoDB {method} {path}: HTTP {error.code}") from None
        except OSError as error:
            raise PlatformError(f"NocoDB {method} {path} at {self.url}: {error}") from None
        try:
            return json.loads(raw) if raw else None
        except ValueError:
            raise PlatformError(f"NocoDB {method} {path}: the answer is not JSON") from None

    def meta(self, method: str, path: str, body: object = None):
        return self.call(method, f"/api/v2/meta/{path}", body)

    def listed(self, path: str) -> list[dict]:
        answer = self.meta("GET", path)
        items = answer.get("list") if isinstance(answer, dict) else None
        if items is None:
            raise PlatformError(f"NocoDB GET {path}: the answer is not a list")
        page = answer.get("pageInfo") or {}
        if page.get("totalRows", len(items)) != len(items) or page.get("isLastPage") is False:
            raise PlatformError(f"NocoDB GET {path}: only part of the list came back")
        return items


# -- reading -------------------------------------------------------------------------------------
# What is read is `{base: {"id", "tables": {table: {"id", "table_name", "columns": [column],
# "ids": {title: id}, "views": {view: {"id", "doc"}}}}}}`, a column as the file writes it.


def _named(kind: str, items: Sequence[Mapping]) -> dict[str, Mapping]:
    require_unique_names(f"NocoDB {kind}", [(item["title"], item["id"]) for item in items])
    return {item["title"]: item for item in items}


def _bases(client: _Client) -> dict[str, tuple[str, dict[str, Mapping]]]:
    """Base name to its id and its tables, without the untouched sample base."""
    found = {}
    for name, base in _named("base", client.listed("bases/")).items():
        tables = _named("table", client.listed(f"bases/{base['id']}/tables"))
        if (name, sorted(tables)) != _SAMPLE:
            found[name] = (base["id"], tables)
    return found


def _position(column: Mapping) -> float:
    return (column.get("meta") or {}).get("defaultViewColOrder") or column.get("order") or 0


def _carried(column: Mapping) -> bool:
    """A column of the file: not the platform's own, not a helper of a link, not an uncarried type."""
    return not column.get("system") and column["uidt"] not in _NOT_CARRIED | {"ID", "ForeignKey"}


def _in_views(column: Mapping) -> bool:
    """Views also place the platform's own columns, but not the link helpers, whose names vary."""
    if column.get("system"):
        return column["uidt"] not in _LINKS
    return column["uidt"] not in _NOT_CARRIED | {"ForeignKey"}


def _partner(column: Mapping, related: Sequence[Mapping]) -> Mapping:
    """The other column of a link, on the related table."""
    mine = column["colOptions"]
    for other in related:
        theirs = other.get("colOptions") or {}
        if other["id"] == column["id"] or not _carried(other) or other["uidt"] not in _LINKS:
            continue
        if mine["type"] == _MANY_TO_MANY:
            if (
                theirs.get("fk_mm_model_id") == mine["fk_mm_model_id"]
                and theirs.get("fk_mm_child_column_id") == mine["fk_mm_parent_column_id"]
            ):
                return other
        elif all(
            theirs.get(key) == mine[key] for key in ("fk_child_column_id", "fk_parent_column_id")
        ):
            return other
    raise PlatformError(f"the other side of the link {column['title']!r} is not in the same base")


def _column(
    column: Mapping, columns_of: Mapping[str, Sequence[Mapping]], names: Mapping[str, str]
) -> dict:
    if column["uidt"] in _LINKS:
        options = column.get("colOptions") or {}
        if (
            options.get("type") not in ("hm", "bt", "mm")
            or options.get("fk_related_model_id") not in names
        ):
            raise PlatformError(
                f"the link {column['title']!r} is of a kind the tool does not carry"
            )
        other = _partner(column, columns_of[options["fk_related_model_id"]])
        link = {
            "type": options["type"],
            "to": names[options["fk_related_model_id"]],
            "other": other["title"],
        }
        return {"title": column["title"], "uidt": column["uidt"], "link": link}
    found = {"title": column["title"]}
    for key in _PLAIN:
        value = bool(column.get(key)) if key in _FLAGS else column.get(key)
        if value not in (None, False, ""):
            found[key] = value
    if column["uidt"] in ("SingleSelect", "MultiSelect"):
        options = (column.get("colOptions") or {}).get("options") or []
        found["options"] = [
            {key: option[key] for key in ("title", "color", "order") if option.get(key) is not None}
            for option in sorted(options, key=lambda option: option.get("order") or 0)
        ]
    return found


def _view(client: _Client, view: Mapping, titles: Mapping[str, str]) -> dict:
    """`titles` maps a column id to its name, for the columns views may place."""
    ident = view["id"]
    filters = client.listed(f"views/{ident}/filters")
    if any(item.get("is_group") or item.get("fk_parent_id") for item in filters):
        raise PlatformError(
            f"the view {view['title']!r} has a filter group, which the tool does not carry"
        )
    doc: dict = {"type": _VIEW_TYPES[view["type"]], "filters": [], "sorts": [], "columns": []}
    for item in sorted(filters, key=lambda item: item.get("order") or 0):
        entry = {"column": titles.get(item.get("fk_column_id"))}
        entry.update({key: item[key] for key in _FILTER if item.get(key) not in (None, "")})
        doc["filters"].append(entry)
    for item in sorted(
        client.listed(f"views/{ident}/sorts"), key=lambda item: item.get("order") or 0
    ):
        doc["sorts"].append(
            {"column": titles.get(item["fk_column_id"]), "direction": item["direction"]}
        )
    for item in sorted(
        client.listed(f"views/{ident}/columns"), key=lambda item: item.get("order") or 0
    ):
        if item["fk_column_id"] in titles:
            entry = {"column": titles[item["fk_column_id"]], "show": bool(item.get("show"))}
            if item.get("width"):
                entry["width"] = item["width"]
            doc["columns"].append(entry)
    return doc


def _read(client: _Client) -> dict:
    state = {}
    for base, (base_id, tables) in _bases(client).items():
        details = {
            table["id"]: client.meta("GET", f"tables/{table['id']}") for table in tables.values()
        }
        columns_of = {ident: detail["columns"] for ident, detail in details.items()}
        names = {table["id"]: name for name, table in tables.items()}
        found = {}
        for name, table in tables.items():
            columns = sorted(columns_of[table["id"]], key=_position)
            titles = {c["id"]: _PREFIX.sub("", c["title"]) for c in columns if _in_views(c)}
            carried = [c for c in columns if _carried(c)]
            require_unique_names("NocoDB column", [(c["title"], c["id"]) for c in carried])
            views = _named("view", client.listed(f"tables/{table['id']}/views"))
            found[name] = {
                "id": table["id"],
                "table_name": _PREFIX.sub("", details[table["id"]]["table_name"]),
                "columns": [_column(c, columns_of, names) for c in carried],
                "ids": {c["title"]: c["id"] for c in carried}
                | {title: ident for ident, title in titles.items()},
                "views": {
                    title: {"id": view["id"], "doc": _view(client, view, titles)}
                    for title, view in views.items()
                    if view["type"] in _VIEW_TYPES
                },
            }
        state[base] = {"id": base_id, "tables": found}
    return state


def _document(state: Mapping) -> dict:
    return {
        "bases": {
            base: {
                "tables": {
                    name: {
                        "table_name": table["table_name"],
                        "columns": table["columns"],
                        "views": {title: view["doc"] for title, view in table["views"].items()},
                    }
                    for name, table in found["tables"].items()
                }
            }
            for base, found in state.items()
        }
    }


# -- the files -----------------------------------------------------------------------------------


def _wanted(snapshot: Snapshot) -> dict[str, dict]:
    """Base name to its tables as the file writes them; checked whole before anything is written."""
    if _FILE not in snapshot.files:
        return {}
    try:
        document = json.loads(snapshot.files[_FILE])
        wanted = {
            base: {
                name: {
                    "table_name": table["table_name"],
                    "columns": [dict(column) for column in table["columns"]],
                    "views": {
                        title: {
                            "type": view["type"],
                            "filters": list(view.get("filters", [])),
                            "sorts": list(view.get("sorts", [])),
                            "columns": list(view.get("columns", [])),
                        }
                        for title, view in table.get("views", {}).items()
                    },
                }
                for name, table in found["tables"].items()
            }
            for base, found in document["bases"].items()
        }
        for tables in wanted.values():
            _check(tables)
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise PlatformError(f"{_FILE} is not a schema file: {error!r}") from None
    return wanted


def _check(tables: Mapping[str, dict]) -> None:
    for name, table in tables.items():
        titles = [column["title"] for column in table["columns"]]
        if len(titles) != len(set(titles)):
            raise PlatformError(f"{_FILE}: the table {name!r} names a column twice")
        for column in table["columns"]:
            link = column.get("link")
            if link is None:
                if column["uidt"] in _LINKS:  # a column with no type is not one: KeyError
                    raise PlatformError(
                        f"{_FILE}: the link column {column['title']!r} of {name!r} has no 'link'"
                    )
                continue
            partner = _by_title(tables.get(link["to"], {}).get("columns", []), link["other"])
            back = (partner or {}).get("link") or {}
            types = {"hm": "bt", "bt": "hm", "mm": "mm"}
            if (back.get("to"), back.get("other"), back.get("type")) != (
                name,
                column["title"],
                types[link["type"]],
            ):
                raise PlatformError(
                    f"{_FILE}: the link {column['title']!r} of {name!r} has no matching other side"
                )
        for view in table["views"].values():
            if view["type"] not in _VIEW_TYPES.values():
                raise PlatformError(f"{_FILE}: a view is of an unknown type {view['type']!r}")


def _by_title(columns: Sequence[dict], title: str) -> dict | None:
    return next((column for column in columns if column["title"] == title), None)


# -- what differs --------------------------------------------------------------------------------


def _retyped(old: Mapping, new: Mapping) -> bool:
    return old["uidt"] != new["uidt"] or (
        _LINK_KEY in old
        and (old["link"]["type"], old["link"]["to"]) != (new["link"]["type"], new["link"]["to"])
    )


def _removals(state: Mapping, wanted: Mapping) -> set[str]:
    """Every object a load removes, as `<kind>/<logical name>` (D-7 rule 4); a view of another type is replaced.

    A column of another type, a removed table (also with its base) and a removed link are refused, also
    when named: what becomes of the data is not proven.
    """
    found = [("base", base) for base in state.keys() - wanted.keys()]
    retyped = []
    unproven = [
        f"the table {base}/{name}"
        for base, held in state.items()
        for name in held["tables"].keys() - wanted.get(base, {}).keys()
    ]
    for base in state.keys() & wanted.keys():
        tables, files = state[base]["tables"], wanted[base]
        for name in tables.keys() & files.keys():
            for column in tables[name]["columns"]:
                new = _by_title(files[name]["columns"], column["title"])
                if new is None and _LINK_KEY in column:
                    unproven.append(f"the link {base}/{name}/{column['title']}")
                elif new is None:
                    found.append(("field", base, name, column["title"]))
                elif _retyped(column, new):
                    retyped.append(f"{base}/{name}/{column['title']}")
            for title, view in tables[name]["views"].items():
                new = files[name]["views"].get(title)
                if new is None or new["type"] != view["doc"]["type"]:
                    found.append(("view", base, name, title))
    _refuse_removals(retyped, unproven, found)
    return {"/".join(item) for item in found}


def _refuse_removals(
    retyped: Sequence[str], unproven: Sequence[str], found: Sequence[tuple]
) -> None:
    """Refuse a removal whose effect on the data is not proven, or whose path cannot be told apart."""
    if retyped:
        raise Refused(
            f"the tool cannot change the type of the column {', '.join(sorted(retyped))}, it could lose the "
            "column's data: change it on screen, then capture"
        )
    if unproven:
        raise Refused(
            f"the tool cannot remove {', '.join(sorted(unproven))}, it could lose data: "
            "remove it on screen, then capture"
        )
    # The text is split on "/" again to remove: with one in a name it would reach another object.
    if unclear := sorted(
        f"the {item[0]} {item[-1]!r}"
        for item in found
        if any(_PATH_SEPARATOR in part for part in item[1:])
    ):
        raise Refused(
            f"the tool cannot remove or replace {', '.join(unclear)}, a name on its path holds '/': "
            "change it on screen, then capture"
        )


def _refuse_unproven(state: Mapping, wanted: Mapping) -> None:
    """A change to an existing object that the trial did not prove as a file edit is made on screen."""
    unproven = []
    for base in state.keys() & wanted.keys():
        for name in state[base]["tables"].keys() & wanted[base].keys():
            old_table, new_table = state[base]["tables"][name], wanted[base][name]
            if old_table["table_name"] != new_table["table_name"]:
                unproven.append(f"the table name of {base}/{name}")
            for old in old_table["columns"]:
                new = _by_title(new_table["columns"], old["title"])
                if new is None or _LINK_KEY in old:
                    continue
                if any(old.get(key) != new.get(key) for key in _PLAIN):
                    unproven.append(f"a setting of the column {base}/{name}/{old['title']}")
                if any(option not in new.get("options", []) for option in old.get("options", [])):
                    unproven.append(f"the options of {base}/{name}/{old['title']}")
    if unproven:
        raise Refused(
            f"the tool cannot change {', '.join(sorted(unproven))}: change it on screen, then capture"
        )


# -- writing -------------------------------------------------------------------------------------


def _column_body(column: Mapping) -> dict:
    body = {
        "title": column["title"],
        "column_name": column.get("column_name", column["title"]),
        "uidt": column["uidt"],
    }
    body.update(
        {key: column[key] for key in ("pv", "rqd", "unique", "cdf", "description") if key in column}
    )
    if _OPTIONS_KEY in column:
        body["colOptions"] = {"options": [dict(option) for option in column["options"]]}
    return body


class _Load:
    """One load: removals first, then what is missing, then what differs. `applied` grows as it goes."""

    def __init__(self, client: _Client, state: dict, wanted: Mapping) -> None:
        self.client = client
        self.state = state
        self.wanted = wanted
        self.applied: list[str] = []

    def remove(self, removals: AbstractSet[str]) -> None:
        for item in sorted(removals, reverse=True):  # a view goes before the columns it shows
            kind, base, *rest = item.split("/")
            if kind == _BASE_KIND:
                self.client.meta("DELETE", f"bases/{self.state[base]['id']}")
            else:
                table = self.state[base]["tables"][rest[0]]
                if kind == _VIEW_KIND:
                    self.client.meta("DELETE", f"views/{table['views'][rest[1]]['id']}")
                else:
                    self.client.meta("DELETE", f"columns/{table['ids'][rest[1]]}")
            self.applied.append(f"removed {item}")

    def add_options(self) -> None:
        for base, tables in self.wanted.items():
            for name, table in tables.items():
                old_table = self.state.get(base, {}).get("tables", {}).get(name)
                for column in table["columns"] if old_table else []:
                    old = _by_title(old_table["columns"], column["title"])
                    if old is None or old.get("options") == column.get("options"):
                        continue
                    ident = old_table["ids"][column["title"]]
                    # The options there keep their ids, so the rows that use them keep their value.
                    detail = self.client.meta("GET", f"tables/{old_table['id']}")
                    present = next(c for c in detail["columns"] if c["id"] == ident)["colOptions"][
                        "options"
                    ]
                    known = {option["title"] for option in present}
                    body = _column_body(column)
                    body["colOptions"] = {
                        "options": present
                        + [o for o in column["options"] if o["title"] not in known]
                    }
                    self.client.meta("PATCH", f"columns/{ident}", body)
                    self.applied.append(f"field/{base}/{name}/{column['title']}")

    def create_tables_and_columns(self) -> None:
        for base, tables in self.wanted.items():
            if base not in self.state:
                created = self.client.meta("POST", "bases/", {"title": base})
                self.state[base] = {"id": created["id"], "tables": {}}
                self.applied.append(f"base/{base}")
            self._fill(base, self.state[base], tables)

    def _fill(self, base: str, found: Mapping, tables: Mapping[str, dict]) -> None:
        """Make the missing columns, keeping each table's order, which the views and links follow."""
        ids, queues = {}, {}
        for name, table in sorted(tables.items()):
            old = found["tables"].get(name)
            columns = list(table["columns"])
            if old:
                ids[name] = old["id"]
                queues[name] = [c for c in columns if _by_title(old["columns"], c["title"]) is None]
                continue
            first_link = next(
                (i for i, column in enumerate(columns) if _LINK_KEY in column), len(columns)
            )
            body = {
                "title": name,
                "table_name": table["table_name"],
                "columns": [_column_body(column) for column in columns[:first_link]],
            }
            ids[name] = self.client.meta("POST", f"bases/{found['id']}/tables", body)["id"]
            queues[name] = columns[first_link:]
            self.applied.append(f"table/{base}/{name}")

        while any(queues.values()):
            progressed = False
            for name, queue in queues.items():
                while queue:
                    column = queue[0]
                    if _LINK_KEY not in column:
                        self.client.meta(
                            "POST", f"tables/{ids[name]}/columns", _column_body(column)
                        )
                        self.applied.append(f"field/{base}/{name}/{column['title']}")
                        queue.pop(0)
                    elif self._is_next(queues, name, column):
                        self._link(base, ids, queues, name, column)
                    else:
                        break
                    progressed = True
            if not progressed:  # no order fits both sides: make the first link all the same
                name = next(name for name, queue in queues.items() if queue)
                self._link(base, ids, queues, name, queues[name][0])

    @staticmethod
    def _is_next(queues: Mapping, name: str, column: Mapping) -> bool:
        link = column["link"]
        other = queues[link["to"]]
        place = 1 if link["to"] == name else 0
        return len(other) > place and other[place]["title"] == link["other"]

    def _link(self, base: str, ids: Mapping, queues: Mapping, name: str, column: Mapping) -> None:
        """One call makes both columns; the platform names the back one, which is then renamed."""
        link = column["link"]
        table, title, to, other = name, column["title"], link["to"], link["other"]
        if link["type"] == _BELONGS_TO:  # made from the has-many side
            table, title, to, other = to, other, table, title
        kind = "mm" if link["type"] == _MANY_TO_MANY else "hm"
        present = {c["id"] for c in self._columns(ids[to])}
        self.client.meta(
            "POST",
            f"tables/{ids[table]}/columns",
            {
                "title": title,
                "uidt": "Links",
                "parentId": ids[table],
                "childId": ids[to],
                "type": kind,
            },
        )
        self.applied += [f"field/{base}/{table}/{title}", f"field/{base}/{to}/{other}"]
        back = next(
            c
            for c in self._columns(ids[to])
            if c["id"] not in present
            and _carried(c)
            and c["uidt"] in _LINKS
            and (table != to or c["title"] != title)
        )
        if back["title"] != other:
            self.client.meta(
                "PATCH",
                f"columns/{back['id']}",
                {"title": other, "column_name": other, "uidt": back["uidt"]},
            )
        for queue_name, made in ((name, column["title"]), (link["to"], link["other"])):
            queues[queue_name][:] = [c for c in queues[queue_name] if c["title"] != made]

    def _columns(self, table: str) -> list[dict]:
        return self.client.meta("GET", f"tables/{table}")["columns"]

    def views(self) -> None:
        """Run on a fresh read: creating a table and its columns also changed its views."""
        for base, tables in self.wanted.items():
            for name, table in tables.items():
                found = self.state[base]["tables"][name]
                for title, view in table["views"].items():
                    old = found["views"].get(title)
                    if old is None:
                        created = self.client.meta(
                            "POST", f"tables/{found['id']}/{view['type']}", {"title": title}
                        )
                        self.applied.append(f"view/{base}/{name}/{title}")
                        titles = {ident: column for column, ident in found["ids"].items()}
                        old = {
                            "id": created["id"],
                            "doc": _view(self.client, {**created, "title": title}, titles),
                        }
                    if (
                        self._view(found["ids"], old, view)
                        and f"view/{base}/{name}/{title}" not in self.applied
                    ):
                        self.applied.append(f"view/{base}/{name}/{title}")

    def _view(self, ids: Mapping[str, str], old: Mapping, wanted: Mapping) -> bool:
        ident, doc, changed = old["id"], old["doc"], False

        def column_id(name: str) -> str:
            if name not in ids:
                raise PlatformError(
                    f"{_FILE}: a view names the column {name!r}, which the table does not have"
                )
            return ids[name]

        for part, path in (("filters", "filters"), ("sorts", "sorts")):
            if doc[part] == wanted[part]:
                continue
            bodies = [
                {
                    **{k: v for k, v in item.items() if k != _COLUMN_KEY},
                    "fk_column_id": column_id(item["column"]),
                }
                for item in wanted[part]
            ]
            for item in self.client.listed(f"views/{ident}/{part}"):
                self.client.meta("DELETE", f"{path}/{item['id']}")
            for body in bodies:
                self.client.meta("POST", f"views/{ident}/{part}", body)
            changed = True
        if wanted["columns"] and doc["columns"] != wanted["columns"]:
            placed = {
                item["fk_column_id"]: item["id"]
                for item in self.client.listed(f"views/{ident}/columns")
            }
            for order, item in enumerate(wanted["columns"], 1):
                body = {"show": item["show"], "order": order}
                if _WIDTH_KEY in item:
                    body["width"] = item["width"]
                self.client.meta(
                    "PATCH", f"views/{ident}/columns/{placed[column_id(item['column'])]}", body
                )
            changed = True
        return changed


class NocodbTool(PlatformTool, ReferenceSource, RowStore):
    def __init__(
        self, environ: Mapping[str, str] = os.environ, opener_factory: Callable = _opener
    ) -> None:
        self._environ = environ
        self._opener_factory = opener_factory

    def _client(self, target: Target) -> _Client:
        return _Client(target, self._environ, self._opener_factory)

    def version(self, target: Target) -> str:
        client = self._client(target)
        client.listed("bases/")  # the version is public: only this call proves the token
        return client.call("GET", "/api/v1/version")["currentVersion"]

    def export(self, target: Target) -> Snapshot:
        state = _read(self._client(target))
        files = {"connections.md": _CONNECTIONS}
        if state:
            files[_FILE] = normalise(_document(state))
        return Snapshot(files)

    def references(self, target: Target) -> Mapping[str, str]:
        client = self._client(target)
        found = {"nocodb.url": client.internal_url}

        def add(reference: str, names: Sequence[str], ident: str) -> None:
            for name in names:
                if _PATH_SEPARATOR in name or _PLACEHOLDER_END in name:
                    raise PlatformError(f"the name {name!r} holds '/' or '}}': rename it in NocoDB")
            found[f"{reference}:{'/'.join(names)}"] = ident

        for base, (base_id, tables) in _bases(client).items():
            add("nocodb.base", [base], base_id)
            for name, table in tables.items():
                add("nocodb.table", [base, name], table["id"])
                for title, view in _named(
                    "view", client.listed(f"tables/{table['id']}/views")
                ).items():
                    add("nocodb.view", [base, name, title], view["id"])
        return found

    def destructive(self, target: Target, snapshot: Snapshot) -> AbstractSet[str]:
        wanted = _wanted(snapshot)
        return _removals(_read(self._client(target)), wanted)

    def apply(
        self,
        target: Target,
        snapshot: Snapshot,
        destroy: AbstractSet[str],
        activate: AbstractSet[str],
    ) -> Report:
        """Make the schema equal to the file; `activate` is for workflows and is ignored.

        Every refusal comes before the first write.
        """
        wanted = _wanted(snapshot)
        client = self._client(target)
        state = _read(client)
        removals = _removals(state, wanted)
        if unnamed := removals - destroy:
            raise Refused(
                f"this removes what was not named: add --destroy {' --destroy '.join(sorted(unnamed))}"
            )
        _refuse_unproven(state, wanted)

        load = _Load(client, state, wanted)
        try:
            load.remove(removals)
            load.state = _read(client) if removals else state
            load.add_options()
            load.create_tables_and_columns()
            load.state = _read(client) if load.applied else load.state
            load.views()
        except PlatformError as error:
            raise PlatformError(str(error), tuple(load.applied)) from None
        return Report(tuple(load.applied))

    def insert_missing(
        self, target: Target, table: str, key: str, rows: Sequence[Mapping[str, object]]
    ) -> int:
        client = self._client(target)
        found = [
            (base, tables[table]["id"])
            for base, (_, tables) in _bases(client).items()
            if table in tables
        ]
        if len(found) != 1:
            raise PlatformError(
                f"{len(found)} bases hold a table {table!r}: demo rows need exactly one"
            )
        ident = found[0][1]
        if key not in {
            column["title"] for column in client.meta("GET", f"tables/{ident}")["columns"]
        }:
            raise PlatformError(f"the table {table!r} has no column {key!r}")
        if any(row.get(key) in (None, "") for row in rows):
            raise PlatformError(f"a demo row of {table!r} has no value for its key {key!r}")

        present: set[str] = set()
        read, last = 0, False
        while not last:
            query = urllib.parse.urlencode({"fields": key, "limit": _PAGE_ROWS, "offset": read})
            answer = client.call("GET", f"/api/v2/tables/{ident}/records?{query}")
            read += len(answer["list"])
            present |= {str(row.get(key)) for row in answer["list"]}
            last = answer["pageInfo"]["isLastPage"]
            if (not answer["list"] or last) and read != answer["pageInfo"]["totalRows"]:
                raise PlatformError(f"NocoDB gave only part of the rows of {table!r}")

        missing = {}
        for row in rows:
            if str(row[key]) not in present:
                missing.setdefault(str(row[key]), dict(row))
        if missing:
            client.call("POST", f"/api/v2/tables/{ident}/records", list(missing.values()))
        return len(missing)
