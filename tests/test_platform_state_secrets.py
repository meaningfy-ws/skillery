"""The secret gate (D-6, DEC-5). The `gitleaks` run itself is not covered: see `secrets.Gitleaks`."""

import json

import pytest
from platform_fake import FakeGate, commit, files_of, make_repository

from platform_state import models, secrets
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
        self.seen = {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()}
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
    ["password", "passwd", "clientSecret", "token", "apiKey", "api-key", "api_key", "Authorization", "Cookie"],
)
def test_a_literal_string_under_a_secret_name_is_refused(name):
    message = refusal({"name": "record-loan", "options": {name: SECRET}})

    assert all(part in message for part in (WORKFLOW, "record-loan", "options." + name, "secret-like name"))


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
    check({"credentials": {"nocoDbApiToken": {"id": "${connection:nocodb}", "name": "nocodb"}}, "key": "viewId"})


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
    "exceptions", [exceptions_for("other"), exceptions_for("token", file="n8n/workflows/other.json")]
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


@pytest.mark.parametrize("url", ["http://nocodb:8080/api", "mailto:a@example.org", "https://host:443/a@b"])
def test_a_url_without_a_password_is_allowed(url):
    check({"url": url})


def test_every_finding_is_named_at_once():
    message = refusal({"token": SECRET, "password": SECRET})

    assert "token" in message and "password" in message


def test_data_carried_inside_a_workflow_is_dropped():
    workflow = {"name": "record-loan", "pinData": {"a": [SECRET]}, "staticData": {"last": SECRET}, "nodes": []}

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
        check({"token": "x"}, exceptions=exceptions_for("token"), scanner=Scanner(models.Refused("gitleaks: a.json")))


def test_gitleaks_absent_is_a_setup_error(monkeypatch, tmp_path):
    monkeypatch.setenv("PATH", str(tmp_path))

    with pytest.raises(models.PlatformError, match="install"):
        secrets.Gitleaks().require()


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
    world.n8n.on("main").objects["workflows/record-loan.json"] = {"token": "column", "pinData": {"a": 1}}

    world.capture()

    assert json.loads(files_of(world.root)[WORKFLOW]) == {"token": "column"}
    commit(world.root)
    assert world.drift().code == 0


def test_capture_stops_before_the_platforms_when_the_gate_cannot_run(tmp_path):
    world = World(tmp_path / "repo")
    world.n8n.export_error = AssertionError("the platform was called")

    with pytest.raises(models.PlatformError, match="gitleaks"):
        world.capture(gate=FakeGate(models.PlatformError("gitleaks is not installed")))


def test_an_empty_repository_has_nothing_to_scan(tmp_path):
    make_repository(tmp_path / "repo")
    secrets.Gate(Scanner()).check({}, None)
