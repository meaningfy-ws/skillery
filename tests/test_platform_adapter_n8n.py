"""The n8n adapter against a double of n8n's API and command line, seeded with the answers saved in the trial."""

import copy
import http.server
import json
import sys
import threading
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/platform-realisation/scripts"))

from platform_state import models, port  # noqa: E402
from platform_state.adapters import n8n  # noqa: E402

SAVED = ROOT / "openspec/changes/archive/2026-12-24-low-code-realisation/evidence/saved/n8n"
CLI_EXPORT = json.loads((SAVED / "cli-export-record-loan.json").read_text())
CREDENTIAL = json.loads((SAVED / "api-list-credentials.json").read_text())["data"][0]
WORKFLOW_FILE = "n8n/workflows/record-loan.json"
A_IDS = {"base": "piwjwi0ahfl3syz", "table": "m9lssh4p86ipmfa", "credential": "1hIWgMpARyTrsCRc"}
HEADING = "# Connections\n\n| platform | name | type |\n| --- | --- | --- |\n"


class NocoDB(port.ReferenceSource):
    def __init__(self, base=A_IDS["base"], table=A_IDS["table"]):
        self.values = {
            "nocodb.url": "http://nocodb:8080",
            "nocodb.base:equipment": base,
            "nocodb.table:equipment/Loans": table,
        }

    def references(self, target):
        return self.values


class FakeN8n:
    """Keeps workflows as the CLI exports them; answers the API calls and the commands the adapter makes."""

    def __init__(self, workflows=(), credentials=(CREDENTIAL,), page_size=100):
        self.workflows = {w["id"]: copy.deepcopy(w) for w in workflows}
        self.credentials = [dict(c) for c in credentials]
        self.page_size = page_size
        self.files: dict[str, str] = {}
        self.commands: list[list[str]] = []
        self.writes: list[str] = []
        self.conflicts_on_delete = 0
        self.unactivatable: set[str] = set()
        self.import_fails = False
        self.hidden_from_export: set[str] = set()

    # --- the public API

    def request(self, method, url, headers, body=None):
        if headers.get("X-N8N-API-KEY") != "key-of-the-test":
            return 401, b'{"message": "unauthorized"}'
        parts = urlsplit(url)
        path = parts.path.removeprefix("/api/v1/").split("/")
        if method == "GET":
            items = list(self.workflows.values()) if path == ["workflows"] else self.credentials
            start = int(parse_qs(parts.query).get("cursor", ["0"])[0])
            following = start + self.page_size
            return 200, json.dumps(
                {
                    "data": items[start:following],
                    "nextCursor": str(following) if following < len(items) else None,
                }
            ).encode()
        self.writes.append(f"{method} {'/'.join(path)}")
        workflow = self.workflows[path[1]]
        if method == "DELETE":
            if self.conflicts_on_delete:
                self.conflicts_on_delete -= 1
                return 409, b"{}"
            del self.workflows[path[1]]
        elif path[2] == "archive":
            workflow["isArchived"], workflow["active"] = True, False
        elif path[2] == "activate":
            if workflow["name"] in self.unactivatable:
                return 400, b'{"message": "Credential does not exist"}'
            workflow["active"] = True
        return 200, b"{}"

    # --- the command line, behind the `cli` prefix `docker exec box n8n`

    def run(self, argv):
        self.commands.append(argv)
        assert argv[:3] == ["docker", "exec", "box"]
        program, *args = argv[3:]
        if program == "mktemp":
            return "/tmp/work\n"
        if program == "rm":
            self.files = {p: c for p, c in self.files.items() if not p.startswith(args[1] + "/")}
        elif program == "find":
            return "".join(f"{p}\n" for p in self.files if p.startswith(args[0] + "/"))
        elif program == "cat":
            return self.files[args[0]]
        elif program == "sh":
            _, _, _, chunk, path = args
            assert len(chunk.encode()) < 128 * 1024  # the system's limit for one argument
            self.files[path] = self.files.get(path, "") + chunk
        elif args == ["--version"]:
            return "[license SDK] noise\n3.6.8\n"
        elif args[0] == "export:workflow":
            self._export(args[-1].removeprefix("--output="))
        elif args[0] == "import:workflow":
            self._import(args[-1].removeprefix("--input="))
        return ""

    def _export(self, folder):
        for ident, workflow in self.workflows.items():
            if ident not in self.hidden_from_export:
                self.files[f"{folder}/{ident}.json"] = json.dumps(workflow)

    def _import(self, folder):
        self.writes.append("import")
        for path, content in sorted(self.files.items()):
            if not path.startswith(folder + "/"):
                continue
            workflow = json.loads(content)
            ident = workflow.get("id") or f"new{len(self.workflows)}"
            tags = [{"id": f"tag-{t['name']}", "name": t["name"]} for t in workflow.get("tags", [])]
            self.workflows[ident] = workflow | {"id": ident, "active": False, "tags": tags}
            if self.import_fails:
                raise models.PlatformError("import:workflow failed")


def target(name="test", kind="test", **platform):
    values = {
        "url": "http://127.0.0.1:5678",
        "internal_url": "http://n8n:5678",
        "key_env": "N8N_API_KEY",
    }
    values |= {"cli": ("docker", "exec", "box", "n8n")} | platform
    return models.Target(
        name,
        kind,
        {"n8n": models.Platform(**values), "nocodb": models.Platform("http://nocodb:8080", "T")},
    )


@pytest.fixture(autouse=True)
def api_key(monkeypatch):
    monkeypatch.setenv("N8N_API_KEY", "key-of-the-test")


def tool(fake, nocodb=None):
    return n8n.N8nTool(
        nocodb or NocoDB(), request=fake.request, run=fake.run, wait=lambda seconds: None
    )


def workflow(name, ident, active=False, **changes):
    plain = {
        "name": name,
        "id": ident,
        "active": active,
        "nodes": [],
        "connections": {},
        "settings": {},
    }
    return plain | changes


def read(snapshot, path):
    return json.loads(snapshot.files[path])


def exported(*workflows):
    return tool(FakeN8n(workflows or [CLI_EXPORT])).export(target())


# --- export


def test_export_keeps_only_the_named_fields():
    dirty = copy.deepcopy(CLI_EXPORT) | {
        "pinData": {"Webhook": [{"body": "Ana Pop"}]},
        "staticData": {"last": 1},
    }
    dirty["nodes"][0]["unheardOf"] = "x"

    data = read(exported(dirty), WORKFLOW_FILE)

    assert set(data) == {
        "id",
        "name",
        "description",
        "nodes",
        "connections",
        "settings",
        "tags",
        "nodeGroups",
    }
    assert "unheardOf" not in data["nodes"][0]
    assert data["nodes"][0]["webhookId"] == "record-loan"
    assert b"fixture@example.org" not in exported(dirty).files[WORKFLOW_FILE]


def test_export_writes_ids_and_addresses_as_placeholders():
    source = copy.deepcopy(CLI_EXPORT)
    source["nodes"][0]["parameters"]["callback"] = "http://n8n:5678/webhook/record-loan"

    webhook, nocodb = read(exported(source), WORKFLOW_FILE)["nodes"]

    assert nocodb["parameters"]["projectId"]["value"] == "${nocodb.base:equipment}"
    assert nocodb["parameters"]["table"]["value"] == "${nocodb.table:equipment/Loans}"
    assert nocodb["credentials"]["nocoDbApiToken"] == {
        "id": "${connection:nocodb}",
        "name": "nocodb",
    }
    assert webhook["parameters"]["callback"] == "${n8n.url}/webhook/record-loan"


def test_export_lists_the_active_names_and_the_connections_of_the_workflows():
    snapshot = exported(CLI_EXPORT, workflow("draft", "d1"))

    assert snapshot.files["n8n/active.json"] == models.normalise(["record-loan"])
    assert (
        snapshot.files["connections.md"]
        == (HEADING + "| n8n | nocodb | nocoDbApiToken |\n").encode()
    )


def test_export_reads_every_page():
    fake = FakeN8n([workflow(name, name, active=True) for name in ("a", "b", "c")], page_size=1)

    assert read(tool(fake).export(target()), "n8n/active.json") == ["a", "b", "c"]


def test_export_of_an_empty_instance_runs_no_export_command():
    fake = FakeN8n()

    snapshot = tool(fake).export(target())

    assert dict(snapshot.files) == {
        "n8n/active.json": models.normalise([]),
        "connections.md": HEADING.encode(),
    }
    assert not any("export:workflow" in command for command in fake.commands)


def test_export_leaves_archived_workflows_out():
    snapshot = exported(workflow("kept", "k"), workflow("gone", "g", isArchived=True))

    assert sorted(snapshot.files) == [
        "connections.md",
        "n8n/active.json",
        "n8n/workflows/kept.json",
    ]


def test_a_workflow_name_never_leaves_the_folder():
    snapshot = exported(workflow("loans/in", "1"), workflow("..", "2"))

    assert {"n8n/workflows/loans%2Fin.json", "n8n/workflows/%2E..json"} <= set(snapshot.files)


def test_tags_are_kept_by_name():
    tagged = workflow(
        "t", "1", tags=[{"id": "x2", "name": "b", "createdAt": "now"}, {"id": "x1", "name": "a"}]
    )

    assert read(exported(tagged), "n8n/workflows/t.json")["tags"] == [{"name": "a"}, {"name": "b"}]


def test_export_is_a_short_read_when_the_command_line_gives_fewer_workflows():
    fake = FakeN8n([workflow("a", "1"), workflow("b", "2")])
    fake.hidden_from_export = {"2"}

    with pytest.raises(models.PlatformError, match="b"):
        tool(fake).export(target())


def test_two_workflows_with_one_name_are_refused():
    with pytest.raises(models.PlatformError, match="twin"):
        exported(workflow("twin", "1"), workflow("twin", "2"))


def test_two_connections_with_one_name_and_type_are_refused():
    other = copy.deepcopy(CLI_EXPORT) | {"id": "2", "name": "second"}
    other["nodes"][1]["credentials"]["nocoDbApiToken"]["id"] = "another"

    with pytest.raises(models.PlatformError, match="nocodb"):
        exported(CLI_EXPORT, other)


# --- version and setup errors


def test_version_is_the_one_the_command_line_reports():
    assert tool(FakeN8n()).version(target()) == "3.6.8"


def test_a_bad_key_is_a_platform_error(monkeypatch):
    monkeypatch.setenv("N8N_API_KEY", "wrong")

    with pytest.raises(models.PlatformError, match="401"):
        tool(FakeN8n()).version(target())


def test_a_missing_key_variable_is_named(monkeypatch):
    monkeypatch.delenv("N8N_API_KEY")

    with pytest.raises(models.PlatformError, match="N8N_API_KEY"):
        tool(FakeN8n()).version(target())


@pytest.mark.parametrize("key", ["SECRETKEY\r", "SECRET\nKEY", "SECRETKEY’"])
def test_a_key_no_header_can_hold_is_refused_without_showing_it(monkeypatch, key):
    monkeypatch.setenv("N8N_API_KEY", key)

    # The real request: its own error quotes the header's value.
    with pytest.raises(models.PlatformError, match="N8N_API_KEY") as refused:
        n8n.N8nTool(NocoDB()).version(target(url="http://127.0.0.1:1"))

    assert "SECRET" not in str(refused.value)
    assert "’" not in str(refused.value)


def test_a_redirect_is_not_followed_so_the_key_stays_with_its_host():
    received = []

    class Elsewhere(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            received.append(self.headers.get("X-N8N-API-KEY"))
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"data": []}')

        def log_message(self, *args):
            pass

    class Redirecting(Elsewhere):
        def do_GET(self):
            self.send_response(302)
            self.send_header("Location", f"http://127.0.0.1:{other.server_port}/x")
            self.end_headers()

    servers = [
        http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        for handler in (Elsewhere, Redirecting)
    ]
    other, first = servers
    for server in servers:
        threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with pytest.raises(models.PlatformError, match="302"):
            n8n.N8nTool(NocoDB()).version(target(url=f"http://127.0.0.1:{first.server_port}"))
    finally:
        for server in servers:
            server.shutdown()
            server.server_close()

    assert received == []


def test_a_target_without_cli_says_which_setting_to_add():
    with pytest.raises(models.PlatformError, match="cli"):
        tool(FakeN8n()).export(target(cli=()))


def test_a_missing_command_is_a_platform_error():
    with pytest.raises(models.PlatformError, match="no-such-command"):
        n8n.run_command(["no-such-command-for-n8n"])


def test_an_unreachable_platform_is_a_platform_error():
    with pytest.raises(models.PlatformError, match="not reachable"):
        n8n.N8nTool(NocoDB()).version(target(url="http://127.0.0.1:1"))


# --- destructive


def test_destructive_names_the_removals_and_writes_nothing():
    fake = FakeN8n([CLI_EXPORT, workflow("old", "o"), workflow("shelved", "s", isArchived=True)])

    assert tool(fake).destructive(target(), exported()) == {"workflow/old"}
    assert fake.writes == []


@pytest.mark.parametrize("listed", [True, False], ids=["listed", "only used by a workflow"])
def test_destructive_refuses_a_credential_missing_on_the_target_before_any_write(listed):
    files = dict(exported().files)
    if not listed:
        files["connections.md"] = HEADING.encode()
    fake = FakeN8n(credentials=[])

    with pytest.raises(models.Refused, match=r"then load again: nocodb \(nocoDbApiToken\)$"):
        tool(fake).destructive(target(), models.Snapshot(files))
    assert fake.writes == []


def test_destructive_accepts_a_credential_no_workflow_of_the_target_uses_yet():
    assert tool(empty_instance()).destructive(target(), exported()) == set()


# --- apply


@dataclass(frozen=True)
class _Where:
    nocodb: object = None
    on: object = None


def apply(fake, snapshot, destroy=(), activate=(), **where):
    given = _Where(**where)
    return tool(fake, given.nocodb).apply(
        given.on or target(), snapshot, set(destroy), set(activate)
    )


def empty_instance(**changes):
    return FakeN8n(credentials=[CREDENTIAL | {"id": "credential-of-b"}], **changes)


B = {"base": "base-of-b", "table": "table-of-b"}


def test_loading_into_an_empty_target_fills_its_ids_and_leaves_the_workflow_inactive():
    fake = empty_instance()

    report = apply(fake, exported(), nocodb=NocoDB(**B))

    loaded = fake.workflows[CLI_EXPORT["id"]]
    parameters = loaded["nodes"][1]["parameters"]
    assert (parameters["projectId"]["value"], parameters["table"]["value"]) == (
        "base-of-b",
        "table-of-b",
    )
    assert loaded["nodes"][1]["credentials"]["nocoDbApiToken"]["id"] == "credential-of-b"
    assert loaded["active"] is False
    assert report.applied == ("workflow/record-loan",)
    assert any(
        "record-loan" in note and "--activate" in note and "active.json" in note
        for note in report.notes
    )


def test_a_capture_after_a_load_equals_what_was_loaded():
    snapshot = exported()
    fake = empty_instance()

    apply(fake, snapshot, activate={"record-loan"}, nocodb=NocoDB(**B))

    assert tool(fake, NocoDB(**B)).export(target()).files == snapshot.files


def test_a_workflow_active_before_the_load_is_active_after_it():
    fake = FakeN8n([CLI_EXPORT])

    report = apply(fake, exported())

    assert fake.workflows[CLI_EXPORT["id"]]["active"] is True
    assert report.notes == ()


def test_a_workflow_that_cannot_be_activated_is_named_and_the_load_goes_on():
    fake = FakeN8n([CLI_EXPORT])
    fake.unactivatable = {"record-loan"}

    report = apply(fake, exported())

    assert any("record-loan" in note and "could not" in note for note in report.notes)


def test_activating_an_unknown_name_is_refused_before_any_write():
    fake = empty_instance()

    with pytest.raises(models.Refused, match="nothing-like-it"):
        apply(fake, exported(), activate={"nothing-like-it"})
    assert fake.writes == []


def test_a_missing_connection_is_named_and_nothing_is_written():
    fake = FakeN8n(credentials=[])

    with pytest.raises(models.Refused, match=r"nocodb \(nocoDbApiToken\)"):
        apply(fake, exported())
    assert fake.writes == []


def test_a_connection_of_an_n8n_row_must_exist_and_other_platforms_rows_are_not_read():
    rows = "| appsmith | crm | restapi-plugin |\n| n8n | mail\\|out | smtp |\n"
    files = {**exported().files, "connections.md": (HEADING + rows).encode()}
    fake = empty_instance()

    with pytest.raises(models.Refused, match=r"then load again: mail\|out \(smtp\)$"):
        apply(fake, models.Snapshot(files))
    assert fake.writes == []


def test_a_connection_name_with_a_bar_stays_one_cell():
    piped = copy.deepcopy(CLI_EXPORT)
    piped["nodes"][1]["credentials"]["nocoDbApiToken"]["name"] = "a|b"

    assert b"| n8n | a\\|b | nocoDbApiToken |\n" in exported(piped).files["connections.md"]


def test_an_id_nothing_resolves_is_refused_before_any_write():
    fake = empty_instance()
    nocodb = NocoDB()
    nocodb.values = {"nocodb.url": "http://nocodb:8080"}

    with pytest.raises(models.Refused, match="nocodb.table:equipment/Loans"):
        apply(fake, exported(), nocodb=nocodb)
    assert fake.writes == []


def test_a_removal_that_is_not_named_is_refused():
    fake = FakeN8n([CLI_EXPORT, workflow("old", "o")])

    with pytest.raises(models.Refused, match="--destroy workflow/old"):
        apply(fake, exported())
    assert fake.writes == []


def test_a_named_removal_is_archived_then_deleted_when_the_platform_is_ready():
    fake = FakeN8n([CLI_EXPORT, workflow("old", "o", active=True)])
    fake.conflicts_on_delete = 2

    report = apply(fake, exported(), destroy={"workflow/old"})

    assert "o" not in fake.workflows
    assert fake.writes[:2] == ["POST workflows/o/archive", "DELETE workflows/o"]
    assert "removed workflow/old" in report.applied


def test_a_workflow_is_matched_by_name_not_by_id():
    fake = FakeN8n([copy.deepcopy(CLI_EXPORT) | {"id": "made-by-hand"}])

    apply(fake, exported())

    assert list(fake.workflows) == ["made-by-hand"]


def test_a_copied_file_with_the_same_id_is_refused():
    snapshot = exported()
    second = read(snapshot, WORKFLOW_FILE) | {"name": "copy"}
    files = {**snapshot.files, "n8n/workflows/copy.json": models.normalise(second)}
    fake = empty_instance()

    with pytest.raises(models.Refused, match="copy"):
        apply(fake, models.Snapshot(files))
    assert fake.writes == []


def test_a_file_without_an_id_is_loaded_and_activated_by_name():
    written = workflow("hand-written", None)
    del written["id"], written["active"]
    fake = empty_instance()

    apply(
        fake,
        models.Snapshot({"n8n/workflows/hand-written.json": models.normalise(written)}),
        activate={"hand-written"},
    )

    assert [w["active"] for w in fake.workflows.values()] == [True]


def test_a_large_workflow_is_copied_in_parts():
    large = workflow(
        "large", "1", nodes=[{"name": "Note", "parameters": {"content": "ă" * 200_000}}]
    )
    fake = empty_instance()

    apply(fake, exported(large))

    assert fake.workflows["1"]["nodes"][0]["parameters"]["content"] == "ă" * 200_000


def test_a_failed_import_reports_what_was_applied_and_reactivates():
    fake = FakeN8n([CLI_EXPORT, workflow("old", "o")])
    fake.import_fails = True

    with pytest.raises(models.PlatformError) as failure:
        apply(fake, exported(), destroy={"workflow/old"})

    assert failure.value.applied == ("removed workflow/old",)
    assert fake.workflows[CLI_EXPORT["id"]]["active"] is True
    assert not fake.files


def test_destructive_refuses_two_workflows_with_one_id_before_any_write():
    fake = empty_instance()
    one = exported()
    copy_of = json.loads(one.files[WORKFLOW_FILE]) | {"name": "copy"}
    files = {**one.files, "n8n/workflows/copy.json": models.normalise(copy_of)}

    with pytest.raises(models.Refused, match="carry one id"):
        tool(fake).destructive(target(), models.Snapshot(files))
    assert fake.writes == []


@pytest.mark.parametrize(
    "unreachable", [False, True], ids=["activate fails", "n8n stops answering"]
)
def test_a_failed_reactivation_says_how_to_start_the_workflow_again(unreachable):
    fake = FakeN8n([CLI_EXPORT | {"active": True}])
    fake.import_fails = True
    fake.unactivatable = {CLI_EXPORT["name"]}
    adapter = tool(fake)
    snapshot = exported()
    run = adapter._run

    def down(*args):
        raise OSError("down")

    def deactivating_import(argv):
        if "import:workflow" in argv:
            fake.workflows[CLI_EXPORT["id"]]["active"] = False
            if unreachable:
                adapter._request = down
        return run(argv)

    adapter._run = deactivating_import

    with pytest.raises(models.PlatformError, match=f"--activate {CLI_EXPORT['name']}") as failure:
        adapter.apply(target(), snapshot, set(), set())
    assert "import:workflow failed" in str(failure.value)
