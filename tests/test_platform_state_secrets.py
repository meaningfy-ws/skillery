"""The secret gate (D-6, DEC-5). The tests of the `gitleaks` run are skipped where it is not installed."""

import hashlib
import json
import shutil

import pytest
from platform_fake import commit, fake_gate, files_of, make_repository
from platform_state import models, secrets, services
from test_platform_state_capture import WORKFLOW, World

SECRET = "s3cr3t-value-0001"


class Scanner:
    """Stands where `gitleaks` is called, and keeps what it was given."""

    def __init__(self, error=None):
        self.error = error
        self.seen = {}
        self.folder = None

    def require(self):
        pass

    def scan(self, folder):
        self.folder = folder
        self.seen = {
            p.relative_to(folder).as_posix(): p.read_bytes()
            for p in folder.rglob("*")
            if p.is_file()
        }
        if self.error:
            raise self.error


def check(data, path=WORKFLOW, exceptions=None, scanner=None):
    content = data if isinstance(data, bytes) else models.normalise(data)
    return secrets.Gate(scanner or Scanner()).check({path: content}, exceptions)


def refusal(data, path=WORKFLOW, exceptions=None):
    with pytest.raises(models.Refused) as refused:
        check(data, path, exceptions)
    message = str(refused.value)
    assert SECRET not in message
    return message


@pytest.mark.parametrize(
    "name",
    [
        "password",
        "passwd",
        "clientSecret",
        "token",
        "apiKey",
        "api-key",
        "api_key",
        "Authorization",
        "Cookie",
    ],
)
def test_a_literal_string_under_a_secret_name_is_refused(name):
    message = refusal({"name": "record-loan", "options": {name: SECRET}})

    assert all(
        part in message for part in (WORKFLOW, "record-loan", "options." + name, "secret-like name")
    )


@pytest.mark.parametrize(
    "header",
    [{"name": "Authorization", "value": SECRET}, {"key": "xc-token", "value": SECRET}],
)
def test_a_header_or_parameter_is_named_by_its_name_or_key(header):
    assert "headers.0.value" in refusal({"headers": [header]})


def test_strings_listed_under_a_secret_name_are_refused():
    assert "tokens.0" in refusal({"tokens": [SECRET]})


@pytest.mark.parametrize(
    "value",
    [
        42,
        True,
        None,
        "",
        "={{ $env.TOKEN }}",
        "{{ this.params.token }}",
        "Bearer {{ appsmith.store.token }}",
        "${connection:nocodb}",
    ],
)
def test_a_number_an_expression_or_a_placeholder_is_allowed(value):
    check({"token": value, "headers": [{"key": "Authorization", "value": value}]})


def test_other_names_and_nested_objects_are_allowed():
    check(
        {
            "credentials": {"nocoDbApiToken": {"id": "${connection:nocodb}", "name": "nocodb"}},
            "key": "viewId",
        }
    )


def test_a_leading_equals_sign_is_an_expression_only_in_n8n():
    check({"password": "=abc"})

    refusal({"password": "=abc"}, "appsmith/equipment.json")


def exceptions_for(key, file=WORKFLOW, reason="a column name, the owner said so"):
    lines = ["[[exception]]", f"file = {json.dumps(file)}", f"key = {json.dumps(key)}"]
    if reason is not None:
        lines.append(f"reason = {json.dumps(reason)}")
    return "\n".join(lines).encode()


def test_a_listed_exception_is_allowed():
    check({"token": "tokenColumn"}, exceptions=exceptions_for("token"))


@pytest.mark.parametrize(
    "exceptions",
    [exceptions_for("other"), exceptions_for("token", file="n8n/workflows/other.json")],
)
def test_an_exception_holds_for_its_own_file_and_key_only(exceptions):
    refusal({"token": SECRET}, exceptions=exceptions)


@pytest.mark.parametrize(
    "exceptions", [exceptions_for("token", reason=None), exceptions_for("token", reason=" "), b"["]
)
def test_an_exception_without_a_reason_or_a_broken_file_is_a_setup_error(exceptions):
    with pytest.raises(models.PlatformError, match="secret-exceptions.toml"):
        check({"token": "x"}, exceptions=exceptions)


@pytest.mark.parametrize(
    ("data", "path"),
    [
        ({"url": f"postgres://app:{SECRET}@db:5432/x"}, WORKFLOW),
        ({"jsCode": f"fetch('https://me:{SECRET}@host/x')"}, WORKFLOW),
        (f"- db: https://me:{SECRET}@host\n".encode(), "connections.md"),
    ],
)
def test_a_url_with_a_password_is_refused_and_no_exception_lifts_it(data, path):
    assert "URL" in refusal(data, path, exceptions_for("url", path))


@pytest.mark.parametrize(
    "url", ["http://nocodb:8080/api", "mailto:a@example.org", "https://host:443/a@b"]
)
def test_a_url_without_a_password_is_allowed(url):
    check({"url": url})


def test_every_finding_is_named_at_once():
    message = refusal({"token": SECRET, "password": SECRET})

    assert "token" in message
    assert "password" in message


def test_data_carried_inside_a_workflow_is_dropped():
    workflow = {
        "name": "record-loan",
        "pinData": {"a": [SECRET]},
        "staticData": {"last": SECRET},
        "nodes": [],
    }

    files = secrets.drop_data({WORKFLOW: models.normalise(workflow), "nocodb/schema.json": b"{}"})

    assert files == {
        WORKFLOW: models.normalise({"name": "record-loan", "nodes": []}),
        "nocodb/schema.json": b"{}",
    }


def test_the_scanner_reads_a_copy_outside_the_repository():
    scanner = Scanner()

    check({"name": "a"}, scanner=scanner)

    assert list(scanner.seen) == [WORKFLOW]
    assert not scanner.folder.exists()


def test_a_finding_of_the_scanner_refuses_whatever_the_exceptions():
    with pytest.raises(models.Refused):
        check(
            {"token": "x"},
            exceptions=exceptions_for("token"),
            scanner=Scanner(models.Refused("gitleaks: a.json")),
        )


def test_gitleaks_absent_is_a_setup_error(monkeypatch, tmp_path):
    monkeypatch.setenv("PATH", str(tmp_path))

    with pytest.raises(models.PlatformError, match="install"):
        secrets.Gitleaks().require()


needs_gitleaks = pytest.mark.skipif(
    shutil.which("gitleaks") is None, reason="gitleaks is not installed"
)

# Shaped like a GitHub token, under a name the name rule does not know; assembled so git holds none.
TOKEN = "ghp_" + hashlib.sha256(b"fixture").hexdigest()[:36]


def real_gate():
    return secrets.Gate(secrets.Gitleaks())


@needs_gitleaks
def test_gitleaks_passes_a_clean_folder():
    real_gate().check({WORKFLOW: models.normalise({"name": "record-loan", "nodes": []})}, None)


@needs_gitleaks
@pytest.mark.parametrize("note", ["", " # gitleaks:allow"])
def test_gitleaks_refuses_and_names_file_object_and_rule_but_not_the_value(note):
    files = {
        WORKFLOW: models.normalise({"name": "record-loan", "jsCode": f"const a = '{TOKEN}'{note}"})
    }

    with pytest.raises(models.Refused) as refused:
        real_gate().check(files, exceptions_for("jsCode"))

    message = str(refused.value)
    assert all(part in message for part in (WORKFLOW, "record-loan", "github-pat"))
    assert TOKEN not in message


@needs_gitleaks
@pytest.mark.parametrize(
    "path",
    [
        "n8n/workflows/package-lock.json",
        "appsmith/node_modules/page.json",
        "appsmith/vendor/logo.png",
    ],
)
def test_gitleaks_skips_no_file_for_the_name_of_its_object(path):
    with pytest.raises(models.Refused) as refused:
        real_gate().check({path: models.normalise({"name": "Orders", "jsCode": TOKEN})}, None)

    assert all(part in str(refused.value) for part in (path, "Orders", "github-pat"))


@needs_gitleaks
def test_no_ignore_file_or_setting_of_the_machine_lifts_a_gitleaks_finding(monkeypatch, tmp_path):
    allow_all = "[extend]\nuseDefault = false\n[[rules]]\nid = 'none'\nregex = 'matches-nothing'\n"
    (tmp_path / ".gitleaksignore").write_text(f"{WORKFLOW}:github-pat:2\n")
    (tmp_path / "allow.toml").write_text(allow_all)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GITLEAKS_CONFIG", str(tmp_path / "allow.toml"))
    monkeypatch.setenv("GITLEAKS_CONFIG_TOML", allow_all)

    with pytest.raises(models.Refused, match="github-pat"):
        real_gate().check({WORKFLOW: models.normalise({"a": TOKEN})}, None)


@needs_gitleaks
def test_a_gitleaks_run_that_fails_is_a_setup_error_not_a_pass(tmp_path):
    with pytest.raises(models.PlatformError, match="gitleaks failed"):
        secrets.Gitleaks().scan(tmp_path / "missing")


@needs_gitleaks
def test_capture_and_load_run_through_gitleaks(tmp_path):
    world = World(tmp_path / "repo")
    world.capture(gate=real_gate())
    commit(world.root)

    services.load(world.repo, world.tools, world.target, real_gate(), yes_live="main")
    commit(world.root)
    before = files_of(world.root)
    world.n8n.on("main").objects["workflows/record-loan.json"] = {
        "name": "record-loan",
        "jsCode": TOKEN,
    }

    with pytest.raises(models.Refused, match="github-pat"):
        world.capture(gate=real_gate())

    assert files_of(world.root) == before


def test_a_refused_capture_leaves_platform_unchanged(tmp_path):
    world = World(tmp_path / "repo").captured()
    before = files_of(world.root)
    world.n8n.on("main").objects["workflows/record-loan.json"] = {
        "name": "record-loan",
        "headers": [{"name": "Authorization", "value": SECRET}],
    }

    with pytest.raises(models.Refused, match="record-loan") as refused:
        world.capture()

    assert SECRET not in str(refused.value)
    assert files_of(world.root) == before


def test_capture_takes_the_exceptions_of_the_repository_and_drops_data(tmp_path):
    world = World(tmp_path / "repo")
    (world.root / "platform").mkdir()
    (world.root / "platform/secret-exceptions.toml").write_bytes(exceptions_for("token"))
    commit(world.root)
    world.n8n.on("main").objects["workflows/record-loan.json"] = {
        "token": "column",
        "pinData": {"a": 1},
    }

    world.capture()

    assert json.loads(files_of(world.root)[WORKFLOW]) == {"token": "column"}
    commit(world.root)
    assert world.drift().code == 0


def test_capture_stops_before_the_platforms_when_the_gate_cannot_run(tmp_path):
    world = World(tmp_path / "repo")
    world.n8n.export_error = AssertionError("the platform was called")

    with pytest.raises(models.PlatformError, match="gitleaks"):
        world.capture(gate=fake_gate(models.PlatformError("gitleaks is not installed")))


def test_an_empty_repository_has_nothing_to_scan(tmp_path):
    make_repository(tmp_path / "repo")
    secrets.Gate(Scanner()).check({}, None)


@pytest.mark.parametrize(
    "value", [f"{SECRET}{{{{ x }}}}", f"{{{{ x }}}}-{SECRET}", f"={SECRET} {{{{ x }}}}"]
)
def test_a_literal_beside_an_expression_is_refused(value):
    refusal({"token": value})


@pytest.mark.parametrize(
    "value", ["Bearer {{ appsmith.store.token }}", "=Basic {{ $env.AUTH }}", "{{a}}:{{b}}"]
)
def test_an_authorisation_scheme_beside_an_expression_is_allowed(value):
    check({"token": value})


def test_a_literal_in_an_object_under_a_secret_name_is_refused():
    assert "token.nested.value" in refusal({"token": {"nested": {"value": SECRET}}})


def test_a_credential_reference_of_a_node_is_allowed():
    check(
        {
            "nodes": [
                {
                    "credentials": {
                        "nocoDbApiToken": {"id": "${connection:nocodb}", "name": "nocodb"}
                    }
                }
            ]
        }
    )


@pytest.mark.parametrize(
    ("path", "data"),
    [
        (
            WORKFLOW,
            {
                "connections": {
                    "Get token": {"main": [[{"node": "Save", "type": "main", "index": 0}]]}
                }
            },
        ),
        (
            "nocodb/schema.json",
            {
                "bases": {
                    "Secret Santa": {
                        "tables": {
                            "Tokens": {
                                "table_name": "Tokens",
                                "columns": [{"title": "Owner", "uidt": "SingleLineText"}],
                                "views": {
                                    "Password resets": {
                                        "type": "grid",
                                        "columns": [{"column": "Owner"}],
                                    }
                                },
                            }
                        }
                    }
                }
            },
        ),
        (
            "appsmith/equipment.json",
            {"schema": {"__root_schema__": {"children": {"password": {"label": "Password"}}}}},
        ),
    ],
)
def test_a_name_a_person_gave_an_object_is_not_a_secret_name(path, data):
    check(data, path)


def widget(**properties):
    """An application file holding one widget with `properties`."""
    canvas = {"children": [{"widgetName": "Table1", **properties}]}
    return {"pageList": [{"unpublishedPage": {"layouts": [{"dsl": canvas}]}}]}


@pytest.mark.parametrize(
    "properties",
    [
        {"primaryColumns": {"token": {"id": "token", "label": "token", "columnType": "text"}}},
        {"columnNameMap": {"token": "Token"}},
        {"columnTypeMap": {"password": {"type": "text", "format": ""}}},
        {"template": {"passwordInput": {"widgetName": "passwordInput", "type": "INPUT_WIDGET_V2"}}},
    ],
    ids=lambda properties: next(iter(properties)),
)
def test_a_name_a_person_gave_inside_a_widget_is_not_a_secret_name(properties):
    check(widget(**properties), "appsmith/equipment.json")


@pytest.mark.parametrize("name", ["primaryColumns", "columnTypeMap", "template"])
@pytest.mark.parametrize("value", [SECRET, [SECRET]], ids=["string", "list"])
def test_a_literal_where_a_widget_map_holds_objects_is_refused(name, value):
    data = widget(**{name: {"token": value}})

    assert f"{name}.token" in refusal(data, "appsmith/equipment.json")


def test_a_secret_name_inside_a_column_of_a_widget_is_still_refused():
    data = widget(primaryColumns={"token": {"menuItems": {"apiKey": SECRET}}})

    assert "primaryColumns.token.menuItems.apiKey" in refusal(data, "appsmith/equipment.json")


@pytest.mark.parametrize(
    ("path", "data"),
    [
        (
            WORKFLOW,
            {"nodes": [{"name": "Get token", "parameters": {"url": "https://example.org"}}]},
        ),
        ("n8n/active.json", ["Get token"]),
        (
            "nocodb/schema.json",
            {
                "bases": {
                    "b": {
                        "tables": {
                            "t": {
                                "columns": [
                                    {
                                        "title": "token",
                                        "uidt": "SingleSelect",
                                        "options": [{"title": "password"}],
                                    },
                                ]
                            }
                        }
                    }
                }
            },
        ),
        (
            "appsmith/equipment.json",
            {
                "datasourceList": [{"name": "token service", "pluginId": "restapi-plugin"}],
                "actionList": [
                    {
                        "unpublishedAction": {
                            "name": "getToken",
                            "actionConfiguration": {"body": "{}"},
                        }
                    }
                ],
            },
        ),
    ],
)
def test_a_typed_name_held_as_a_value_or_a_list_entry_is_not_a_secret_name(path, data):
    check(data, path)


def test_a_secret_name_inside_a_named_object_is_still_refused():
    data = {"bases": {"Tokens": {"tables": {"Keys": {"meta": {"apiKey": SECRET}}}}}}

    assert "bases.Tokens.tables.Keys.meta.apiKey" in refusal(data, "nocodb/schema.json")
