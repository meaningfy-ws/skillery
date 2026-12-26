"""The Appsmith adapter against a fake instance that answers as v2.8.3 does (D-4, D-4a, D-5, D-6).

The application is the export saved by the round-trip trial; the fake stands in for the HTTP server.
"""

import copy
import email.message
import io
import json
import sys
import urllib.error
import urllib.parse
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/platform-realisation/scripts"))

from platform_state import models, port  # noqa: E402
from platform_state.adapters.appsmith import AppsmithTool  # noqa: E402

SAVED = (
    ROOT
    / "openspec/changes/archive/2026-12-24-low-code-realisation/evidence/saved/appsmith/export-equipment.json"
)
ENV = {"APPSMITH_EMAIL": "person@example.org", "APPSMITH_PASSWORD": "not-a-real-password"}
TABLE, VIEW = "m9lssh4p86ipmfa", "vwfa6fv7gr6dkwlu"
A_IDS = {
    "nocodb.url": "http://nocodb-a:8080",
    "nocodb.table:equipment/Loans": TABLE,
    "nocodb.view:equipment/Loans/Open loans": VIEW,
}
B_IDS = {
    "nocodb.url": "http://nocodb-b:8080",
    "nocodb.table:equipment/Loans": "tblOnB000000001",
    "nocodb.view:equipment/Loans/Open loans": "vwOnB0000000001",
}
FILE = "appsmith/equipment.json"


def saved() -> dict:
    return json.loads(SAVED.read_text())


class Answer(io.BytesIO):
    pass


class FakeAppsmith:
    """One instance: workspaces, applications (name to exported document) and data sources."""

    def __init__(self, *documents, workspaces=("My workspace",)):
        self.workspaces = {f"ws{n}": name for n, name in enumerate(workspaces)}
        self.apps = {}  # id -> (workspace id, document)
        self.datasources = []
        self.writes = []  # (method, path) of every call that changes the instance
        self.fail_on = None  # a path fragment that answers 500
        self.rename_on_import = False
        self.signed_in = False
        for document in documents:
            self.add(document)

    def add(self, document, workspace="ws0"):
        ident = f"app{len(self.apps) + 1}"
        self.apps[ident] = (workspace, copy.deepcopy(document))
        return ident

    def opener(self, url, jar):
        return self

    def open(self, request, timeout=None):
        parsed = urllib.parse.urlsplit(request.full_url)
        method, path, query = (
            request.get_method(),
            parsed.path,
            dict(urllib.parse.parse_qsl(parsed.query)),
        )
        if self.fail_on and self.fail_on in path:
            raise urllib.error.HTTPError(
                request.full_url, 500, "boom", email.message.Message(), io.BytesIO(b"{}")
            )
        if path == "/api/v1/login":
            form = dict(urllib.parse.parse_qsl(request.data.decode()))
            good = form == {"username": ENV["APPSMITH_EMAIL"], "password": ENV["APPSMITH_PASSWORD"]}
            self.signed_in = good
            headers = email.message.Message()
            headers["Location"] = "/applications" if good else "/user/login?error=true"
            raise urllib.error.HTTPError(request.full_url, 302, "Found", headers, io.BytesIO(b""))
        if path == "/api/v1/users/me":
            return self.data({})
        assert self.signed_in, f"{method} {path} before signing in"
        return self._signed_in(request, parsed, query)

    def _signed_in(self, request, parsed, query):
        method, path = request.get_method(), parsed.path
        if path == "/info":
            return Answer(json.dumps({"version": "v2.8.3"}).encode())
        if path == "/api/v1/workspaces/home":
            return self.data(
                [{"id": ident, "name": name} for ident, name in self.workspaces.items()]
            )
        if path == "/api/v1/applications/home":
            return self.data(
                [
                    {"id": ident, "name": doc["exportedApplication"]["name"], "workspaceId": ws}
                    for ident, (ws, doc) in self.apps.items()
                    if ws == query["workspaceId"]
                ]
            )
        if path.startswith("/api/v1/applications/export/"):
            return Answer(json.dumps(self.apps[path.rsplit("/", 1)[1]][1]).encode())
        if path == "/api/v1/datasources":
            return self.data(self.datasources)
        self.writes.append((method, path + (f"?{parsed.query}" if parsed.query else "")))
        return self._write(request, parsed, query)

    def _write(self, request, parsed, query):
        method, path = request.get_method(), parsed.path
        if path.startswith("/api/v1/applications/import/"):
            workspace = path.rsplit("/", 1)[1]
            body = request.data
            start, end = body.index(b"\r\n\r\n") + 4, body.rindex(b"\r\n--")
            document = json.loads(body[start:end])
            ident = query.get("applicationId")
            if ident:
                self.apps[ident] = (workspace, document)
            else:
                ident = self.add(document, workspace)
            name = document["exportedApplication"]["name"] + (
                " (1)" if self.rename_on_import else ""
            )
            return self.data({"application": {"id": ident, "name": name}})
        if path.startswith("/api/v1/applications/publish/"):
            return self.data(True)
        if method == "DELETE":
            del self.apps[path.rsplit("/", 1)[1]]
            return self.data(True)
        raise AssertionError(f"unexpected call {method} {path}")

    @staticmethod
    def data(value):
        return Answer(
            json.dumps({"responseMeta": {"status": 200, "success": True}, "data": value}).encode()
        )


class Ids(port.ReferenceSource):
    def __init__(self, values):
        self.values = values

    def references(self, target):
        return self.values


def target(**appsmith):
    settings = {
        "url": "http://127.0.0.1:8080",
        "key_env": "APPSMITH_PASSWORD",
        "user_env": "APPSMITH_EMAIL",
        "workspace": "My workspace",
        **appsmith,
    }
    return models.Target(
        "test",
        "test",
        {
            "appsmith": models.Platform(**settings),
            "nocodb": models.Platform(url="http://127.0.0.1:8081", key_env="NOCODB_TOKEN"),
            "n8n": models.Platform(
                url="http://127.0.0.1:5678", key_env="N8N_API_KEY", internal_url="http://n8n-a:5678"
            ),
        },
    )


def tool(fake, ids=A_IDS, environ=ENV):
    return AppsmithTool(Ids(ids), environ=environ, opener_factory=fake.opener)


def exported(fake, ids=A_IDS):
    return tool(fake, ids).export(target())


def document_of(snapshot, path=FILE) -> dict:
    return json.loads(snapshot.files[path])


def with_page(document, name):
    page = copy.deepcopy(document["pageList"][0])
    page["unpublishedPage"]["name"] = name
    document["pageList"].append(page)
    document["exportedApplication"]["pages"].append({"id": name, "isDefault": False})
    return document


def named(name):
    document = saved()
    document["exportedApplication"]["name"] = name
    return document


# --- signing in and version


def test_version_is_the_one_the_instance_reports():
    assert tool(FakeAppsmith()).version(target()) == "v2.8.3"


def test_a_wrong_password_is_a_platform_error_that_does_not_show_it():
    wrong = {**ENV, "APPSMITH_PASSWORD": "guess-1234"}

    with pytest.raises(models.PlatformError, match="APPSMITH_PASSWORD") as error:
        tool(FakeAppsmith(), environ=wrong).version(target())

    assert "guess-1234" not in str(error.value)


@pytest.mark.parametrize("missing", sorted(ENV))
def test_an_unset_variable_is_named(missing):
    environ = {name: value for name, value in ENV.items() if name != missing}

    with pytest.raises(models.PlatformError, match=missing):
        tool(FakeAppsmith(), environ=environ).version(target())


def test_an_unreachable_instance_is_a_platform_error():
    class Down:
        def open(self, request, timeout=None):
            raise urllib.error.URLError("connection refused")

    with pytest.raises(models.PlatformError, match="connection refused"):
        AppsmithTool(Ids({}), environ=ENV, opener_factory=lambda url, jar: Down()).version(target())


def test_a_failed_call_is_a_platform_error_naming_the_call():
    fake = FakeAppsmith(saved())
    fake.fail_on = "/applications/export/"

    with pytest.raises(models.PlatformError, match="GET /api/v1/applications/export/app1.*500"):
        exported(fake)


# --- export


def test_export_writes_one_file_per_application_and_the_connections():
    snapshot = exported(FakeAppsmith(saved(), named("stock")))

    assert sorted(snapshot.files) == [
        "appsmith/equipment.json",
        "appsmith/stock.json",
        "connections.md",
    ]
    assert snapshot.files["connections.md"].decode() == (
        "# Connections\n\n"
        "| platform | name | type |\n"
        "| --- | --- | --- |\n"
        "| appsmith | n8n | restapi-plugin |\n"
        "| appsmith | nocodb | restapi-plugin |\n"
    )


def test_a_data_source_name_that_would_break_the_table_is_refused():
    document = saved()
    document["datasourceList"][0]["name"] = "a\nb"

    with pytest.raises(models.PlatformError, match="rename"):
        exported(FakeAppsmith(document))


def test_export_of_an_instance_without_applications_is_empty():
    assert exported(FakeAppsmith()).files == {}


def test_export_keeps_no_data_source_setting_and_no_published_copy():
    content = exported(FakeAppsmith(saved())).files[FILE].decode()

    for key in (
        "datasourceConfiguration",
        "publishedPage",
        "publishedAction",
        "publishedPages",
        "publishedTheme",
        "createdAt",
        "userPermissions",
        "policyMap",
    ):
        assert f'"{key}' not in content, key
    for value in ("xc-token", "<redacted>", "nocodb-a:8080"):
        assert value not in content, value


def test_export_drops_a_field_it_does_not_know():
    document = saved()
    for part in (
        document,
        document["exportedApplication"],
        document["datasourceList"][0],
        document["pageList"][0]["unpublishedPage"],
        document["actionList"][0]["unpublishedAction"],
    ):
        part["somethingNew"] = "a value nobody allowed"

    assert "somethingNew" not in exported(FakeAppsmith(document)).files[FILE].decode()


def test_export_keeps_what_recreates_the_screen():
    document = document_of(exported(FakeAppsmith(saved())))

    widgets = document["pageList"][0]["unpublishedPage"]["layouts"][0]["dsl"]["children"]
    assert [widget["widgetName"] for widget in widgets] == ["Record", "Loans"]
    assert [
        action["unpublishedAction"]["datasource"]["name"] for action in document["actionList"]
    ] == ["nocodb", "n8n"]


def test_export_writes_ids_as_placeholders():
    content = exported(FakeAppsmith(saved())).files[FILE].decode()

    assert TABLE not in content
    assert VIEW not in content
    assert "/api/v2/tables/${nocodb.table:equipment/Loans}/records" in content
    assert "${nocodb.view:equipment/Loans/Open loans}" in content


def test_export_writes_the_n8n_address_the_platforms_use_as_a_placeholder():
    document = saved()
    document["actionList"][1]["unpublishedAction"]["actionConfiguration"]["path"] = (
        "http://n8n-a:5678/webhook/x"
    )

    assert "${n8n.url}/webhook/x" in exported(FakeAppsmith(document)).files[FILE].decode()


def test_the_n8n_address_is_a_placeholder_when_it_ends_in_a_slash():
    document = saved()
    document["actionList"][1]["unpublishedAction"]["actionConfiguration"]["path"] = (
        "http://n8n-a:5678/webhook/x"
    )
    slashed = target()
    slashed.platforms["n8n"] = models.Platform(url="http://n8n-a:5678/", key_env="N8N_API_KEY")

    snapshot = tool(FakeAppsmith(document)).export(slashed)

    assert "${n8n.url}/webhook/x" in snapshot.files[FILE].decode()


def test_export_is_the_same_whatever_the_instance_orders_and_numbers():
    other = saved()
    other["actionList"].reverse()
    other["datasourceList"].reverse()
    for source in other["datasourceList"]:
        source["gitSyncId"] = "another-workspace_" + source["name"]

    assert exported(FakeAppsmith(other)).files == exported(FakeAppsmith(saved())).files


def test_a_page_with_nothing_to_run_on_load_is_the_same_with_or_without_the_empty_list():
    # v2.8.3 leaves the list out of a page never edited and writes [] once the application is imported.
    without, empty = saved(), saved()
    del without["pageList"][0]["unpublishedPage"]["layouts"][0]["layoutOnLoadActions"]
    empty["pageList"][0]["unpublishedPage"]["layouts"][0]["layoutOnLoadActions"] = []

    assert exported(FakeAppsmith(without)).files == exported(FakeAppsmith(empty)).files


def test_export_leaves_out_what_was_deleted_and_not_yet_published():
    document = with_page(saved(), "Gone")
    document["pageList"][1]["unpublishedPage"]["deletedAt"] = "2026-12-24T10:00:00Z"
    del document["actionList"][0]["unpublishedAction"]

    kept = document_of(exported(FakeAppsmith(document)))

    assert [page["unpublishedPage"]["name"] for page in kept["pageList"]] == ["Page1"]
    assert [action["unpublishedAction"]["name"] for action in kept["actionList"]] == ["recordLoan"]


def test_export_reads_every_workspace_the_account_sees():
    fake = FakeAppsmith(saved(), workspaces=("My workspace", "Other"))
    fake.add(named("stock"), "ws1")

    assert "appsmith/stock.json" in exported(fake).files


def test_two_applications_with_one_name_are_refused():
    with pytest.raises(models.PlatformError, match="app1 and app2"):
        exported(FakeAppsmith(saved(), saved()))


def test_an_application_name_that_cannot_be_a_file_name_is_refused():
    with pytest.raises(models.PlatformError, match="rename"):
        exported(FakeAppsmith(named("stock/old")))


def test_a_query_with_an_address_of_its_own_is_refused_and_named():
    document = saved()
    document["actionList"][0]["unpublishedAction"]["datasource"] = {
        "name": "DEFAULT_REST_DATASOURCE",
        "pluginId": "restapi-plugin",
        "datasourceConfiguration": {"url": "https://example.org"},
    }

    with pytest.raises(models.Refused, match="getLoans"):
        exported(FakeAppsmith(document))


# --- apply


def snapshot_of_a(**changes):
    return exported(FakeAppsmith(saved(), **changes))


def apply(fake, snapshot, destroy=frozenset(), ids=B_IDS):
    return tool(fake, ids).apply(target(), snapshot, destroy, frozenset())


def test_apply_imports_into_the_named_workspace_with_the_targets_ids_and_publishes():
    fake = FakeAppsmith(workspaces=("Other", "My workspace"))

    report = apply(fake, snapshot_of_a())

    assert fake.writes == [
        ("POST", "/api/v1/applications/import/ws1"),
        ("POST", "/api/v1/applications/publish/app1"),
    ]
    sent = json.dumps(fake.apps["app1"][1])
    assert "/api/v2/tables/tblOnB000000001/records" in sent
    assert "vwOnB0000000001" in sent
    assert "${" not in sent
    assert report.applied == ("application/equipment",)


def test_apply_on_an_empty_instance_then_export_gives_the_same_files():
    snapshot, fake = snapshot_of_a(), FakeAppsmith()

    apply(fake, snapshot)

    assert exported(fake, B_IDS).files == snapshot.files


def test_apply_changes_an_existing_application_in_place_where_it_is():
    fake = FakeAppsmith(workspaces=("My workspace", "Other"))
    fake.add(saved(), "ws1")

    apply(fake, snapshot_of_a())

    assert fake.writes[0] == ("POST", "/api/v1/applications/import/ws1?applicationId=app1")
    assert len(fake.apps) == 1


def test_apply_says_which_data_sources_the_person_must_set():
    fake = FakeAppsmith()
    fake.datasources = [
        {"name": "nocodb", "datasourceStorages": {"env": {"isConfigured": False}}},
        {
            "name": "n8n",
            "datasourceStorages": {
                "env": {"datasourceConfiguration": {"url": "http://n8n-b:5678"}}
            },
        },
    ]

    notes = apply(fake, snapshot_of_a()).notes

    assert len(notes) == 1
    assert "'nocodb'" in notes[0]
    assert "URL" in notes[0]


def test_apply_reads_only_its_own_files():
    snapshot = models.Snapshot({**snapshot_of_a().files, "n8n/workflows/x.json": b"not json"})

    assert apply(FakeAppsmith(), snapshot).applied == ("application/equipment",)


def test_apply_refuses_an_unresolved_reference_before_writing_anything():
    fake = FakeAppsmith()

    with pytest.raises(models.Refused, match="nocodb.table:equipment/Loans"):
        apply(fake, snapshot_of_a(), ids={})

    assert fake.writes == []


def test_apply_refuses_to_import_under_another_name():
    fake = FakeAppsmith()
    fake.rename_on_import = True

    with pytest.raises(models.PlatformError, match=r"equipment \(1\)"):
        apply(fake, snapshot_of_a())


def test_a_failure_part_way_names_what_was_applied():
    fake = FakeAppsmith()
    fake.fail_on = "/applications/publish/"

    with pytest.raises(models.PlatformError) as error:
        apply(fake, snapshot_of_a())

    assert error.value.applied == ("application/equipment",)


# --- removals


def test_an_application_without_a_file_and_a_missing_page_are_destructive():
    fake = FakeAppsmith(with_page(saved(), "Report"), named("stock"))

    found = tool(fake).destructive(target(), snapshot_of_a())

    assert found == {"application/stock", "page/equipment/Report"}
    assert fake.writes == []


def test_nothing_is_destructive_when_the_files_hold_everything():
    assert tool(FakeAppsmith(saved())).destructive(target(), snapshot_of_a()) == set()


def test_apply_refuses_a_removal_that_was_not_named_and_writes_nothing():
    fake = FakeAppsmith(with_page(saved(), "Report"), named("stock"))

    with pytest.raises(models.Refused, match="page/equipment/Report"):
        apply(fake, snapshot_of_a(), destroy={"application/stock"})

    assert fake.writes == []


def test_apply_removes_what_was_named():
    fake = FakeAppsmith(saved(), named("stock"))

    report = apply(fake, snapshot_of_a(), destroy={"application/stock"})

    assert ("DELETE", "/api/v1/applications/app2") in fake.writes
    assert [doc["exportedApplication"]["name"] for _, doc in fake.apps.values()] == ["equipment"]
    assert "removed application/stock" in report.applied
