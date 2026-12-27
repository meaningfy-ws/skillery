"""The NocoDB adapter against an in-memory meta API that behaves as NocoDB 2026.12.0 did on real instances."""

import io
import itertools
import json
import sys
import urllib.error
import urllib.parse
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/platform-realisation/scripts"))

from platform_state import cli, models, port
from platform_state.adapters.nocodb import NocodbTool

ROOT = Path(__file__).resolve().parents[1]

FILE = "nocodb/schema.json"
ENV = {"NOCODB_TOKEN": "s3cret-token"}
SAVED = ROOT / "openspec/changes/archive/2026-12-24-low-code-realisation/evidence/saved/nocodb"
_SYSTEM = (("Id", "ID", 0), ("CreatedAt", "CreatedTime", 1), ("nc_order", "Order", 1))


class Answer(io.BytesIO):
    def __enter__(self):
        return self


class FakeNocoDB:
    """Bases, tables, columns, views and rows; `writes` records every call that changes something."""

    def __init__(self, ids="a", sample=True):
        self._numbers = itertools.count(1)
        self._ids = ids
        self.bases, self.tables, self.columns, self.views = {}, {}, {}, {}
        self.writes, self.requests = [], []
        self.fail_on = None
        if sample:  # every fresh instance has this base
            base = self.add_base("Getting Started")
            self.add_table(
                base, "Features", "features", [{"title": "Note", "uidt": "SingleLineText"}]
            )
        self.writes.clear()

    def ident(self, kind):
        return f"{kind}{self._ids}{next(self._numbers)}"

    # -- state -------------------------------------------------------------------------------
    def add_base(self, title):
        ident = self.ident("p")
        self.bases[ident] = {
            "id": ident,
            "title": title,
            "prefix": f"nc_{self._ids}{len(self.bases)}xx__",
        }
        return ident

    def add_table(self, base, title, table_name, columns):
        ident = self.ident("m")
        prefix = self.bases[base]["prefix"]
        self.tables[ident] = {
            "id": ident,
            "base": base,
            "title": title,
            "table_name": prefix + "_" + table_name,
        }
        self.views_of_new_table = ident
        primary = [c for c in columns if c.get("pv")][:1]
        for column in primary:
            self.add_column(ident, column)
        for name, uidt, system in _SYSTEM:
            self.add_column(ident, {"title": name, "uidt": uidt, "system": system})
        for column in columns:
            if column not in primary:
                self.add_column(ident, column)
        self.add_view(ident, title, "grids")
        return ident

    def add_column(self, table, spec):
        ident = self.ident("c")
        order = 1 + len(self.columns_of(table))
        column = {
            "id": ident,
            "table": table,
            "system": 0,
            "meta": {"defaultViewColOrder": order},
            **spec,
        }
        if "colOptions" in spec:
            options = (
                [
                    {
                        "id": option.get("id") or self.ident("s"),
                        "color": option.get("color", "#eee"),
                        "order": option.get("order", number),
                        "title": option["title"],
                    }
                    for number, option in enumerate(spec["colOptions"]["options"], 1)
                ]
                if "options" in spec["colOptions"]
                else None
            )
            if options is not None:
                column["colOptions"] = {"options": options}
        self.columns[ident] = column
        for view in self.views.values():
            if view["table"] == table:
                self._show(view, ident)
        return ident

    def columns_of(self, table):
        return [c for c in self.columns.values() if c["table"] == table]

    def column(self, table_title, title):
        return next(
            c
            for c in self.columns.values()
            if c["title"] == title and self.tables[c["table"]]["title"] == table_title
        )

    def table(self, title):
        return next(t for t in self.tables.values() if t["title"] == title)

    def view(self, table_title, title):
        table = self.table(table_title)["id"]
        return next(v for v in self.views.values() if v["table"] == table and v["title"] == title)

    def add_view(self, table, title, kind):
        ident = self.ident("v")
        view = {
            "id": ident,
            "table": table,
            "title": title,
            "type": {"grids": 3, "forms": 1}[kind],
            "columns": [],
            "filters": [],
            "sorts": [],
        }
        self.views[ident] = view
        for column in self.columns_of(table):
            self._show(view, column["id"])
        return view

    def _show(self, view, column):
        entry = {
            "id": self.ident("n"),
            "fk_column_id": column,
            "show": 1,
            "order": len(view["columns"]) + 1,
        }
        if view["type"] == 3:
            entry["width"] = "200px"
        view["columns"].append(entry)

    def link(self, table, other, title, kind):
        """One call makes both columns of a link; the platform names the back one."""
        prefix = self.bases[self.tables[table]["base"]]["prefix"]
        name = self.tables[table]["title"]
        taken = {c["title"] for c in self.columns_of(other)} | {title}
        back = next(
            n
            for n in itertools.chain([name], (f"{name}{i}" for i in itertools.count(1)))
            if n not in taken
        )
        shared = self.ident("k")
        if kind == "hm":
            ends = (
                {"type": "hm", "fk_child_column_id": shared, "fk_parent_column_id": "p" + shared},
                {"type": "bt", "fk_child_column_id": shared, "fk_parent_column_id": "p" + shared},
            )
        else:
            ends = (
                {
                    "type": "mm",
                    "fk_mm_model_id": shared,
                    "fk_mm_child_column_id": "l" + shared,
                    "fk_mm_parent_column_id": "r" + shared,
                },
                {
                    "type": "mm",
                    "fk_mm_model_id": shared,
                    "fk_mm_child_column_id": "r" + shared,
                    "fk_mm_parent_column_id": "l" + shared,
                },
            )
        first = self.add_column(
            table,
            {
                "title": title,
                "uidt": "Links",
                "colOptions": {**ends[0], "fk_related_model_id": other},
            },
        )
        if kind == "hm":
            self.add_column(other, {"title": f"{prefix}_{name.lower()}_id", "uidt": "ForeignKey"})
        else:
            self.add_column(
                table,
                {
                    "title": f"{prefix}_nc_m2m_{name.lower()}",
                    "uidt": "LinkToAnotherRecord",
                    "system": 1,
                    "colOptions": {"type": "hm", "fk_related_model_id": "junction"},
                },
            )
        second = self.add_column(
            other,
            {
                "title": back,
                "uidt": "LinkToAnotherRecord" if kind == "hm" else "Links",
                "colOptions": {**ends[1], "fk_related_model_id": table},
            },
        )
        self.columns[first]["partner"] = second
        self.columns[second]["partner"] = first

    def delete_column(self, ident):
        for gone in (ident, self.columns[ident].get("partner")):
            if gone in self.columns:
                del self.columns[gone]
                for view in self.views.values():
                    for part in ("columns", "filters", "sorts"):
                        view[part] = [e for e in view[part] if e["fk_column_id"] != gone]

    def delete_table(self, ident):
        for column in self.columns_of(ident):
            partner = self.columns.get(column.get("partner"))
            if partner and partner["table"] != ident:  # NocoDB leaves the other side behind as text
                partner.update(uidt="SingleLineText")
                partner.pop("colOptions")
                partner.pop("partner")
            del self.columns[column["id"]]
        self.views = {key: v for key, v in self.views.items() if v["table"] != ident}
        del self.tables[ident]

    # -- HTTP --------------------------------------------------------------------------------
    def open(self, request, timeout=None):
        address = urllib.parse.urlsplit(request.full_url)
        method, path = request.get_method(), address.path
        query = dict(urllib.parse.parse_qsl(address.query))
        self.requests.append((method, path))
        if request.headers.get("Xc-token") != ENV["NOCODB_TOKEN"]:
            raise urllib.error.HTTPError(
                request.full_url, 401, "no", {}, io.BytesIO(b"s3cret-token")
            )
        body = json.loads(request.data) if request.data else None
        if method != "GET":
            if self.fail_on and self.fail_on(method, path, body):
                raise urllib.error.HTTPError(request.full_url, 500, "no", {}, io.BytesIO(b""))
            self.writes.append((method, path, body))
        return Answer(
            json.dumps(self.route(method, path.strip("/").split("/"), query, body)).encode()
        )

    @staticmethod
    def listed(items):
        return {"list": items, "pageInfo": {"totalRows": len(items), "isLastPage": True}}

    def route(self, method, parts, query, body):
        if parts == ["api", "v1", "version"]:
            return {"currentVersion": "2026.12.0"}
        if parts[2] == "tables":
            return self.records(method, parts[3], query, body)
        kind, rest = parts[3], parts[4:]
        if kind == "bases":
            return self._bases(method, rest, body)
        if kind == "tables":
            return self._tables(method, rest, body)
        if kind == "columns":
            return self._columns(method, rest, body)
        if kind in ("filters", "sorts"):
            for view in self.views.values():
                view[kind] = [e for e in view[kind] if e["id"] != rest[0]]
            return True
        return self._view(method, rest, body)

    def _bases(self, method, rest, body):
        if not rest:
            return (
                self.listed(list(self.bases.values()))
                if method == "GET"
                else {"id": self.add_base(body["title"])}
            )
        if method == "DELETE":
            for table in [t["id"] for t in self.tables.values() if t["base"] == rest[0]]:
                self.delete_table(table)
            del self.bases[rest[0]]
            return True
        if method == "GET":
            return self.listed([t for t in self.tables.values() if t["base"] == rest[0]])
        names = [c["title"] for c in body["columns"]]
        assert len(names) == len(set(names))
        return {"id": self.add_table(rest[0], body["title"], body["table_name"], body["columns"])}

    def _tables(self, method, rest, body):
        table = rest[0]
        if len(rest) == 1:
            if method == "DELETE":
                self.delete_table(table)
                return True
            return {**self.tables[table], "columns": self.columns_of(table)}
        if rest[1] == "columns":
            if body.get("uidt") == "Links":
                self.link(body["parentId"], body["childId"], body["title"], body["type"])
            else:
                assert body["title"] not in {c["title"] for c in self.columns_of(table)}
                self.add_column(table, body)
            return True
        if rest[1] == "views":
            return self.listed([v for v in self.views.values() if v["table"] == table])
        return self.add_view(table, body["title"], rest[1])

    def _columns(self, method, rest, body):
        if method == "DELETE":
            self.delete_column(rest[0])
            return True
        column = self.columns[rest[0]]
        column.update({k: v for k, v in body.items() if k != "colOptions"})
        if "colOptions" in body:
            column["colOptions"] = body["colOptions"]
        return True

    def _view(self, method, rest, body):
        view = self.views[rest[0]]
        if len(rest) == 1:
            del self.views[rest[0]]
            return True
        part = rest[1]
        if method == "GET":
            return self.listed(view[part])
        if method == "PATCH":
            next(e for e in view[part] if e["id"] == rest[2]).update(body)
            return True
        view[part].append({"id": self.ident("f"), **body})
        return True

    def records(self, method, table, query, body):
        rows = self.tables[table].setdefault("rows", [])
        if method == "POST":
            rows.extend(body)
            return True
        offset = int(query.get("offset", 0))
        page = [
            {query["fields"]: row.get(query["fields"])} for row in rows[offset : offset + 2]
        ]  # small pages
        return {
            "list": page,
            "pageInfo": {"totalRows": len(rows), "isLastPage": offset + 2 >= len(rows)},
        }


def select(title, *options):
    return {
        "title": title,
        "column_name": title.lower(),
        "uidt": "SingleSelect",
        "colOptions": {"options": [{"title": option} for option in options]},
    }


def text(title, **more):
    return {"title": title, "column_name": title.lower(), "uidt": "SingleLineText", **more}


def fixture(ids="a"):
    """The trial's fixture: two tables, a select, a has-many and a many-to-many link, views."""
    fake = FakeNocoDB(ids)
    base = fake.add_base("equipment")
    items = fake.add_table(
        base, "Items", "items", [text("Name", pv=True), select("Category", "laptop", "camera")]
    )
    loans = fake.add_table(base, "Loans", "loans", [text("Borrower", pv=True)])
    fake.link(items, loans, "Loans", "hm")
    fake.link(items, loans, "Also lent with", "mm")
    fake.add_column(
        loans, {"title": "Due", "column_name": "due", "uidt": "Date", "description": "return by"}
    )
    view = fake.add_view(loans, "Open loans", "grids")
    borrower = fake.column("Loans", "Borrower")["id"]
    view["filters"].append(
        {"id": "f1", "fk_column_id": borrower, "comparison_op": "notblank", "logical_op": "and"}
    )
    view["sorts"].append({"id": "o1", "fk_column_id": borrower, "direction": "asc"})
    view["columns"][1].update(show=0, width="90px")
    fake.add_view(loans, "New loan", "forms")
    fake.writes.clear()
    return fake


def target(**more):
    platform = models.Platform(url="http://127.0.0.1:8081", key_env="NOCODB_TOKEN", **more)
    return models.Target("test", "test", {"nocodb": platform})


def tool(fake, environ=ENV):
    return NocodbTool(environ, opener_factory=lambda url: fake)


def test_the_command_line_builds_this_adapter_with_no_arguments():
    assert isinstance(cli.build_tools(target())["nocodb"], NocodbTool)


def schema(snapshot):
    return json.loads(snapshot.files[FILE])


def edited(snapshot, change):
    document = schema(snapshot)
    change(document["bases"]["equipment"]["tables"])
    return models.Snapshot({**snapshot.files, FILE: models.normalise(document)})


def column_of(tables, table, title):
    return next(c for c in tables[table]["columns"] if c["title"] == title)


def apply(fake, snapshot, destroy=frozenset()):
    return tool(fake).apply(target(), snapshot, set(destroy), set())


# -- version and access ------------------------------------------------------------------------
def test_the_tool_is_a_platform_tool_a_reference_source_and_a_row_store():
    built = tool(FakeNocoDB())
    assert isinstance(built, port.PlatformTool)
    assert isinstance(built, port.ReferenceSource)
    assert isinstance(built, port.RowStore)


def test_version_is_the_one_the_instance_reports():
    assert tool(FakeNocoDB()).version(target()) == "2026.12.0"


def test_a_bad_token_is_a_platform_error_that_shows_no_value():
    with pytest.raises(models.PlatformError) as refused:
        tool(FakeNocoDB(), {"NOCODB_TOKEN": "wrong"}).version(target())
    assert "wrong" not in str(refused.value)
    assert "s3cret" not in str(refused.value)


@pytest.mark.parametrize("key", ["SECRETKEY\r", "SECRET\nKEY", "SECRETKEY’"])
def test_a_token_no_header_can_hold_is_refused_without_showing_it(key):
    # The real opener: its own error quotes the header's value.
    with pytest.raises(models.PlatformError, match="NOCODB_TOKEN") as refused:
        NocodbTool({"NOCODB_TOKEN": key}).version(target())
    assert "SECRET" not in str(refused.value)
    assert "’" not in str(refused.value)


def test_an_unset_variable_and_a_missing_platform_are_named():
    with pytest.raises(models.PlatformError, match="NOCODB_TOKEN"):
        tool(FakeNocoDB(), {}).version(target())
    with pytest.raises(models.PlatformError, match="target.nocodb"):
        tool(FakeNocoDB()).version(models.Target("test"))


def test_a_short_list_is_a_platform_error():
    fake = fixture()
    fake.listed = lambda items: {
        "list": items[:-1],
        "pageInfo": {"totalRows": len(items), "isLastPage": False},
    }
    with pytest.raises(models.PlatformError, match="only part"):
        tool(fake).export(target())


# -- capture -----------------------------------------------------------------------------------
def test_export_writes_the_schema_and_connections_with_no_rows():
    snapshot = tool(fixture()).export(target())
    assert set(snapshot.files) == {FILE, "connections.md"}
    assert (
        snapshot.files["connections.md"]
        == b"# Connections\n\n| platform | name | type |\n| --- | --- | --- |\n"
    )


def test_export_of_a_fresh_instance_holds_no_schema_because_the_sample_base_is_left_out():
    assert set(tool(FakeNocoDB()).export(target()).files) == {"connections.md"}


def test_the_sample_base_is_captured_once_it_holds_work():
    fake = FakeNocoDB()
    base = next(iter(fake.bases))
    fake.add_table(base, "Mine", "mine", [text("Name", pv=True)])
    assert set(schema(tool(fake).export(target()))["bases"]) == {"Getting Started"}


@pytest.mark.parametrize("prefix", ["nc__ly9___", "nc_fys____"])
def test_a_prefix_holding_an_underscore_is_left_out_of_a_table_name(prefix):
    fake = fixture()
    for table in fake.tables.values():
        table["table_name"] = prefix + table["table_name"].rpartition("___")[2]

    tables = schema(tool(fake).export(target()))["bases"]["equipment"]["tables"]

    assert {name: table["table_name"] for name, table in tables.items()} == {
        "Items": "items",
        "Loans": "loans",
    }


def test_export_names_everything_and_holds_no_id_and_no_record():
    fake = fixture()
    content = tool(fake).export(target()).files[FILE].decode()
    for ident in [*fake.bases, *fake.tables, *fake.columns, *fake.views]:
        assert f'"{ident}"' not in content
    assert "nc_a1xx" not in content
    assert not [path for _, path in fake.requests if "/records" in path]
    assert not fake.writes


def test_export_records_columns_in_order_with_options_and_link_partners():
    tables = schema(tool(fixture()).export(target()))["bases"]["equipment"]["tables"]
    assert [c["title"] for c in tables["Loans"]["columns"]] == [
        "Borrower",
        "Items",
        "Items1",
        "Due",
    ]
    assert column_of(tables, "Items", "Loans")["link"] == {
        "type": "hm",
        "to": "Loans",
        "other": "Items",
    }
    assert column_of(tables, "Loans", "Items1")["link"] == {
        "type": "mm",
        "to": "Items",
        "other": "Also lent with",
    }
    assert [o["title"] for o in column_of(tables, "Items", "Category")["options"]] == [
        "laptop",
        "camera",
    ]
    assert column_of(tables, "Loans", "Due")["description"] == "return by"
    assert tables["Loans"]["table_name"] == "loans"


def test_export_records_views_by_column_name_without_the_junction_columns():
    views = schema(tool(fixture()).export(target()))["bases"]["equipment"]["tables"]["Loans"][
        "views"
    ]
    assert set(views) == {"Loans", "Open loans", "New loan"}
    open_loans = views["Open loans"]
    assert open_loans["type"] == "grids"
    assert views["New loan"]["type"] == "forms"
    assert open_loans["filters"] == [
        {"column": "Borrower", "comparison_op": "notblank", "logical_op": "and"}
    ]
    assert open_loans["sorts"] == [{"column": "Borrower", "direction": "asc"}]
    assert open_loans["columns"][1] == {"column": "Id", "show": False, "width": "90px"}
    assert not [
        c for c in open_loans["columns"] if "m2m" in c["column"] or c["column"].endswith("_id")
    ]


def test_export_is_the_same_on_an_instance_with_other_ids():
    assert tool(fixture("a")).export(target()) == tool(fixture("b")).export(target())


def test_a_column_the_tool_does_not_carry_is_left_out():
    fake = fixture()
    fake.add_column(fake.table("Loans")["id"], {"title": "Total", "uidt": "Formula"})
    assert b"Total" not in tool(fake).export(target()).files[FILE]


def test_a_filter_group_is_refused_rather_than_widened():
    fake = fixture()
    fake.view("Loans", "Open loans")["filters"][0]["is_group"] = 1
    with pytest.raises(models.PlatformError, match="filter group"):
        tool(fake).export(target())


def test_two_tables_with_one_name_are_refused():
    fake = fixture()
    base = fake.table("Items")["base"]
    fake.add_table(base, "Items", "items2", [])
    with pytest.raises(models.PlatformError, match="two NocoDB table"):
        tool(fake).export(target())


def test_a_saved_real_answer_maps_to_the_plain_columns_only():
    """The answer of the trial's `GET /meta/tables/{id}`: system columns and ids stay out."""
    answer = json.loads((SAVED / "meta-get-table-loans.json").read_text())
    fake = FakeNocoDB(sample=False)
    base = fake.add_base("equipment")
    loans = fake.add_table(base, "Loans", "loans", [])
    items = fake.add_table(base, "Items", "items", [])
    for key in [k for k, c in fake.columns.items() if c["table"] in (loans, items)]:
        del fake.columns[key]
    for column in answer["columns"]:
        fake.columns[column["id"]] = {**column, "table": loans}
        options = column.get("colOptions") or {}
        if options.get("type") in ("bt", "mm") and not column.get("system"):
            options["fk_related_model_id"] = items
            mirrored = {
                **options,
                "fk_related_model_id": loans,
                "type": "hm" if options["type"] == "bt" else "mm",
            }
            if options["type"] == "mm":
                mirrored["fk_mm_child_column_id"] = options["fk_mm_parent_column_id"]
                mirrored["fk_mm_parent_column_id"] = options["fk_mm_child_column_id"]
            fake.columns["x" + column["id"]] = {
                "id": "x" + column["id"],
                "table": items,
                "title": "back" + column["title"],
                "uidt": "Links",
                "system": 0,
                "colOptions": mirrored,
            }
    for view in fake.views.values():
        view["columns"] = []
    columns = schema(tool(fake).export(target()))["bases"]["equipment"]["tables"]["Loans"][
        "columns"
    ]
    assert [c["title"] for c in columns] == ["Borrower", "Items", "Items1", "Due"]


# -- references --------------------------------------------------------------------------------
def test_references_name_the_address_the_others_use_and_every_id():
    fake = fixture()
    references = tool(fake).references(target(internal_url="http://nocodb:8080"))
    base = next(key for key, value in fake.bases.items() if value["title"] == "equipment")
    assert references["nocodb.url"] == "http://nocodb:8080"
    assert references["nocodb.base:equipment"] == base
    assert references["nocodb.table:equipment/Loans"] == fake.table("Loans")["id"]
    assert (
        references["nocodb.view:equipment/Loans/Open loans"]
        == fake.view("Loans", "Open loans")["id"]
    )
    assert not fake.writes
    assert tool(fake).references(target())["nocodb.url"] == "http://127.0.0.1:8081"


def test_a_name_that_would_make_a_reference_ambiguous_is_refused():
    fake = fixture()
    fake.table("Loans")["title"] = "a/b"
    with pytest.raises(models.PlatformError, match="a/b"):
        tool(fake).references(target())


# -- load --------------------------------------------------------------------------------------
def test_load_into_an_empty_instance_captures_back_equal():
    captured = tool(fixture("a")).export(target())
    empty = FakeNocoDB("b")
    report = apply(empty, captured)
    assert tool(empty).export(target()) == captured
    assert "base/equipment" in report.applied
    assert tool(empty).destructive(target(), captured) == set()


def test_load_again_writes_nothing():
    fake = fixture()
    captured = tool(fake).export(target())
    assert apply(fake, captured).applied == ()
    assert not fake.writes


def test_load_adds_a_column_and_a_select_option_in_place():
    fake = fixture()

    def change(tables):
        tables["Loans"]["columns"].append(text("Note"))
        column_of(tables, "Items", "Category")["options"].append(
            {"title": "phone", "color": "#fff", "order": 3}
        )

    wanted = edited(tool(fake).export(target()), change)
    kept = fake.column("Items", "Category")["colOptions"]["options"][0]["id"]
    apply(fake, wanted)
    options = fake.column("Items", "Category")["colOptions"]["options"]
    assert [o["title"] for o in options] == ["laptop", "camera", "phone"]
    assert options[0]["id"] == kept
    assert fake.column("Loans", "Note")
    assert not [w for w in fake.writes if w[0] == "DELETE"]


def test_load_removes_a_filter_and_sets_the_columns_of_a_view():
    fake = fixture()

    def change(tables):
        view = tables["Loans"]["views"]["Open loans"]
        view["filters"] = []
        view["columns"][1]["show"] = True
        view["columns"].insert(0, view["columns"].pop(1))

    wanted = edited(tool(fake).export(target()), change)
    apply(fake, wanted)
    assert tool(fake).export(target()) == wanted


def removed_column(tables):
    tables["Loans"]["columns"] = [c for c in tables["Loans"]["columns"] if c["title"] != "Due"]
    for view in tables["Loans"]["views"].values():
        view["columns"] = [c for c in view["columns"] if c["column"] != "Due"]


def test_a_removal_is_reported_as_destructive_and_refused_until_named():
    fake = fixture()
    wanted = edited(tool(fake).export(target()), removed_column)
    assert tool(fake).destructive(target(), wanted) == {"field/equipment/Loans/Due"}
    with pytest.raises(models.Refused, match="--destroy field/equipment/Loans/Due"):
        apply(fake, wanted)
    assert not fake.writes
    apply(fake, wanted, {"field/equipment/Loans/Due"})
    assert tool(fake).export(target()) == wanted


def link_as_text(tables):
    for table, title in (("Items", "Loans"), ("Loans", "Items")):
        column = column_of(tables, table, title)
        del column["link"]
        column.update(text(title))


def text_as_link(tables):
    column = column_of(tables, "Items", "Category")
    del column["options"]
    column.update(uidt="Links", link={"type": "hm", "to": "Loans", "other": "Lent"})
    tables["Loans"]["columns"].append(
        {
            "title": "Lent",
            "uidt": "LinkToAnotherRecord",
            "link": {"type": "bt", "to": "Items", "other": "Category"},
        }
    )


def link_of_another_kind(tables):
    column_of(tables, "Items", "Loans")["link"]["type"] = "mm"
    column_of(tables, "Loans", "Items")["link"]["type"] = "mm"


def link_to_another_table(tables):
    column_of(tables, "Items", "Loans")["link"].update(to="Items", other="Lent by")
    tables["Items"]["columns"].append(
        {
            "title": "Lent by",
            "uidt": "LinkToAnotherRecord",
            "link": {"type": "bt", "to": "Items", "other": "Loans"},
        }
    )
    tables["Loans"]["columns"] = [c for c in tables["Loans"]["columns"] if c["title"] != "Items"]


@pytest.mark.parametrize(
    ("change", "fields"),
    [
        (lambda t: column_of(t, "Loans", "Due").update(uidt="LongText"), ["equipment/Loans/Due"]),
        (link_as_text, ["equipment/Items/Loans", "equipment/Loans/Items"]),
        (text_as_link, ["equipment/Items/Category"]),
        (link_of_another_kind, ["equipment/Items/Loans", "equipment/Loans/Items"]),
        (link_to_another_table, ["equipment/Items/Loans"]),
    ],
    ids=["plain", "link-as-text", "text-as-link", "link-kind", "link-table"],
)
def test_a_column_type_change_is_refused_before_any_write_also_when_named(change, fields):
    fake = fixture()
    wanted = edited(tool(fake).export(target()), change)

    with pytest.raises(models.Refused, match="on screen") as refused:
        tool(fake).destructive(target(), wanted)
    assert all(field in str(refused.value) for field in fields)
    with pytest.raises(models.Refused, match="on screen"):
        apply(fake, wanted, {f"field/{field}" for field in fields})
    assert not fake.writes


def test_the_internal_address_is_referenced_without_a_trailing_slash():
    references = tool(fixture()).references(target(internal_url="http://nocodb:8080/"))

    assert references["nocodb.url"] == "http://nocodb:8080"


def without_items_table(tables):
    del tables["Items"]
    tables["Loans"]["columns"] = [c for c in tables["Loans"]["columns"] if "link" not in c]


def without_one_link(tables):
    for table, title in (("Items", "Loans"), ("Loans", "Items")):
        tables[table]["columns"].remove(column_of(tables, table, title))


@pytest.mark.parametrize(
    ("change", "named", "shown"),
    [
        (
            without_items_table,
            {
                "table/equipment/Items",
                "field/equipment/Loans/Items",
                "field/equipment/Loans/Items1",
            },
            [
                "the table equipment/Items",
                "the link equipment/Loans/Items",
                "the link equipment/Loans/Items1",
            ],
        ),
        (
            without_one_link,
            {"field/equipment/Items/Loans", "field/equipment/Loans/Items"},
            ["the link equipment/Items/Loans", "the link equipment/Loans/Items"],
        ),
        (None, {"base/equipment"}, ["the table equipment/Items", "the table equipment/Loans"]),
    ],
    ids=["table", "link", "base-with-tables"],
)
def test_a_table_or_link_removal_is_refused_before_any_write_also_when_named(change, named, shown):
    fake = fixture()
    wanted = edited(tool(fake).export(target()), change) if change else models.Snapshot({})

    with pytest.raises(models.Refused, match="on screen") as refused:
        tool(fake).destructive(target(), wanted)
    assert all(item in str(refused.value) for item in shown)
    with pytest.raises(models.Refused, match="on screen"):
        apply(fake, wanted, named)
    assert not fake.writes


def test_views_and_empty_bases_missing_from_the_files_are_destructive():
    fake = fixture()
    captured = tool(fake).export(target())
    wanted = edited(captured, lambda t: t["Loans"]["views"].pop("New loan"))
    assert tool(fake).destructive(target(), wanted) == {"view/equipment/Loans/New loan"}
    fake.add_base("spare")
    assert tool(fake).destructive(target(), captured) == {"base/spare"}
    apply(fake, captured, {"base/spare"})
    assert "spare" not in [b["title"] for b in fake.bases.values()]


@pytest.mark.parametrize("gone", ["base", "field", "view"])
def test_a_removal_whose_name_holds_a_slash_is_refused_so_that_no_other_object_goes(gone):
    # "<kind>/<logical name>" is split on "/": `base/equipment/old` would delete the base `equipment`.
    fake = fixture()
    loans = fake.table("Loans")["id"]
    wanted = tool(fake).export(target())
    if gone == "base":
        fake.add_base("equipment/old")
    elif gone == "field":
        fake.add_column(loans, text("Due/old"))
    else:
        fake.add_view(loans, "New loan/old", "grids")
    fake.writes.clear()

    with pytest.raises(models.Refused, match="on screen"):
        tool(fake).destructive(target(), wanted)
    name = {
        "base": "equipment/old",
        "field": "equipment/Loans/Due/old",
        "view": "equipment/Loans/New loan/old",
    }[gone]
    with pytest.raises(models.Refused, match="on screen"):
        apply(fake, wanted, {f"{gone}/{name}"})
    assert not fake.writes


@pytest.mark.parametrize(
    "change",
    [
        lambda t: column_of(t, "Items", "Category")["options"].pop(),
        lambda t: column_of(t, "Items", "Category")["options"][0].update(title="notebook"),
        lambda t: column_of(t, "Loans", "Due").update(description="other"),
        lambda t: t["Loans"].update(table_name="lendings"),
    ],
)
def test_a_change_not_proven_as_a_file_edit_is_refused_before_any_write(change):
    fake = fixture()
    captured = tool(fake).export(target())
    wanted = edited(captured, lambda t: (t["Loans"]["columns"].append(text("Note")), change(t)))
    with pytest.raises(models.Refused, match="on screen"):
        apply(fake, wanted)
    assert not fake.writes


@pytest.mark.parametrize(
    "content",
    [b"not json", b'{"bases": []}', b'{"bases": {"b": {"tables": {"T": {"columns": [{}]}}}}}'],
)
def test_a_file_that_is_not_a_schema_is_a_platform_error_before_any_write(content):
    fake = fixture()
    with pytest.raises(models.PlatformError, match="nocodb/schema.json"):
        apply(fake, models.Snapshot({FILE: content}), {"base/equipment"})
    assert not fake.writes


def test_one_side_of_a_link_alone_is_refused():
    fake = fixture()

    def change(tables):
        tables["Loans"]["columns"] = [
            c for c in tables["Loans"]["columns"] if c["title"] != "Items1"
        ]

    with pytest.raises(models.PlatformError, match="Also lent with"):
        apply(fake, edited(tool(fake).export(target()), change))
    assert not fake.writes


def test_a_link_column_that_says_no_link_is_refused():
    fake = fixture()

    def change(tables):
        del column_of(tables, "Items", "Loans")["link"]
        del column_of(tables, "Loans", "Items")["link"]

    with pytest.raises(
        models.PlatformError, match="the link column 'Loans' of 'Items' has no 'link'"
    ):
        apply(fake, edited(tool(fake).export(target()), change))
    assert not fake.writes


def test_a_failure_part_way_names_what_was_applied():
    captured = tool(fixture("a")).export(target())
    empty = FakeNocoDB("b")
    empty.fail_on = lambda method, path, body: path.endswith("/grids")
    with pytest.raises(models.PlatformError) as failed:
        apply(empty, captured)
    assert "table/equipment/Items" in failed.value.applied
    empty.fail_on = None
    apply(empty, captured)  # the same load run again completes
    assert tool(empty).export(target()) == captured


# -- demo rows ---------------------------------------------------------------------------------
def test_insert_missing_adds_only_the_keys_not_there_over_every_page():
    fake = fixture()
    rows = [{"Name": name} for name in ("L-01", "L-02", "L-03")]
    assert tool(fake).insert_missing(target(), "Items", "Name", rows) == 3
    assert (
        tool(fake).insert_missing(
            target(), "Items", "Name", [*rows, {"Name": "L-04"}, {"Name": "L-04"}]
        )
        == 1
    )
    assert [row["Name"] for row in fake.table("Items")["rows"]] == ["L-01", "L-02", "L-03", "L-04"]


@pytest.mark.parametrize(
    "table, key, rows, message",
    [
        ("Ghosts", "Name", [{"Name": "x"}], "Ghosts"),
        ("Items", "Code", [{"Code": "x"}], "Code"),
        ("Items", "Name", [{"Name": "x"}, {"Category": "camera"}], "Name"),
    ],
)
def test_insert_missing_refuses_before_writing(table, key, rows, message):
    fake = fixture()
    with pytest.raises(models.PlatformError, match=message):
        tool(fake).insert_missing(target(), table, key, rows)
    assert not fake.writes
