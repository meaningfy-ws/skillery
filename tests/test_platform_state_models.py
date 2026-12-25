"""`platform_state` models and port: normalised snapshots and placeholders (D-3, D-4, D-4a)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/platform-realisation/scripts"))

from platform_state import models, port  # noqa: E402

VALUES = {
    "nocodb.url": "http://nocodb-a:8080",
    "nocodb.base:equipment": "piwjwi0ahfl3syz",
    "nocodb.table:equipment/Loans": "m1oanstable0001",
    "nocodb.view:equipment/Loans/Open loans": "vw0openloans001",
    "connection:nocodb": "1hIWgMpARyTrsCRc",
}


def test_normalise_gives_the_same_bytes_for_reordered_keys():
    one = {"name": "record-loan", "nodes": [{"type": "webhook", "position": [0, 0]}]}
    other = {"nodes": [{"position": [0, 0], "type": "webhook"}], "name": "record-loan"}

    assert models.normalise(one) == models.normalise(other)


def test_normalise_writes_sorted_two_space_utf8_json_with_a_final_newline():
    assert (
        models.normalise({"b": "Ană", "a": [1]})
        == '{\n  "a": [\n    1\n  ],\n  "b": "Ană"\n}\n'.encode()
    )


def test_digest_ignores_the_order_files_were_added_in():
    one = models.Snapshot({"n8n/a.json": b"1", "n8n/b.json": b"2"})
    other = models.Snapshot({"n8n/b.json": b"2", "n8n/a.json": b"1"})

    assert one.digest == other.digest
    assert len(one.digest) == 64


@pytest.mark.parametrize(
    "files",
    [
        {"a.json": b"12"},
        {"b.json": b"1"},
        {"a.json": b"1", "b.json": b""},
        {},
    ],
)
def test_digest_changes_with_any_path_or_byte(files):
    assert models.Snapshot(files).digest != models.Snapshot({"a.json": b"1"}).digest


def test_digest_keeps_paths_and_contents_apart():
    assert models.Snapshot({"ab": b"c"}).digest != models.Snapshot({"a": b"bc"}).digest


@pytest.mark.parametrize(
    "path", ["/etc/passwd", "n8n/../../x.json", "", "n8n\\x.json", "n8n//x.json", "./x.json"]
)
def test_snapshot_refuses_a_path_that_is_not_plain_and_relative(path):
    with pytest.raises(models.PlatformError, match="path"):
        models.Snapshot({path: b"{}"})


def test_two_objects_of_one_kind_with_one_name_are_refused_and_both_named():
    with pytest.raises(models.PlatformError) as refused:
        models.require_unique_names(
            "workflow", [("record-loan", "id1"), ("other", "id2"), ("record-loan", "id3")]
        )

    message = str(refused.value)
    assert all(part in message for part in ("workflow", "record-loan", "id1", "id3"))


def test_distinct_names_pass():
    models.require_unique_names("workflow", [("a", "id1"), ("b", "id2")])


def test_placeholders_are_written_for_whole_and_embedded_ids_and_addresses():
    captured = {
        "projectId": {"value": "piwjwi0ahfl3syz"},
        "path": "/api/v2/tables/m1oanstable0001/records",
        "queryParameters": [{"key": "viewId", "value": "vw0openloans001"}],
        "url": "http://nocodb-a:8080/api",
        "credentials": {"id": "1hIWgMpARyTrsCRc"},
        "position": [240, 0],
        "active": True,
        "description": None,
    }

    assert models.to_placeholders(captured, VALUES) == {
        "projectId": {"value": "${nocodb.base:equipment}"},
        "path": "/api/v2/tables/${nocodb.table:equipment/Loans}/records",
        "queryParameters": [
            {"key": "viewId", "value": "${nocodb.view:equipment/Loans/Open loans}"}
        ],
        "url": "${nocodb.url}/api",
        "credentials": {"id": "${connection:nocodb}"},
        "position": [240, 0],
        "active": True,
        "description": None,
    }


def test_placeholders_are_filled_with_the_ids_of_another_target():
    files = {
        "path": "${nocodb.url}/t/${nocodb.table:equipment/Loans}",
        "ids": ["${connection:nocodb}"],
    }
    other = {
        "nocodb.url": "http://nocodb-b:8080",
        "nocodb.table:equipment/Loans": "mB",
        "connection:nocodb": "cB",
    }

    assert models.fill_placeholders(files, other) == {
        "path": "http://nocodb-b:8080/t/mB",
        "ids": ["cB"],
    }


def test_other_dollar_braces_in_code_are_left_alone():
    code = {"jsCode": "return `${name} at ${n8n.host}`"}

    assert models.fill_placeholders(code, VALUES) == code


def test_an_unresolved_placeholder_is_refused_and_every_one_named():
    files = {"a": "${connection:smtp}", "b": ["${n8n.url}/webhook", "${nocodb.url}"]}

    with pytest.raises(models.Refused) as refused:
        models.fill_placeholders(files, VALUES)

    assert "${connection:smtp}" in str(refused.value)
    assert "${n8n.url}" in str(refused.value)
    assert "${nocodb.url}" not in str(refused.value)


def test_one_id_under_two_names_cannot_be_written_as_a_placeholder():
    values = {"connection:a": "same", "connection:b": "same"}

    with pytest.raises(models.PlatformError, match="connection:a.*connection:b"):
        models.to_placeholders({"id": "same"}, values)


@pytest.mark.parametrize(
    "values", [{"connection:a}b": "x1"}, {"connection:a": ""}, {"nocodb.bases:a": "x1"}]
)
def test_a_reference_that_could_not_be_filled_back_is_refused(values):
    with pytest.raises(models.PlatformError):
        models.to_placeholders({"id": "x1"}, values)


def test_a_target_with_no_kind_is_live():
    assert models.Target("main").kind == "live"


class _Tool(port.PlatformTool):
    def export(self, target):
        return models.Snapshot({})


@pytest.mark.parametrize("method", ["apply", "destructive", "version"])
def test_a_tool_missing_a_port_method_cannot_be_built(method):
    with pytest.raises(TypeError, match=method):
        _Tool()


@pytest.mark.parametrize(
    ("interface", "method"), [("ReferenceSource", "references"), ("RowStore", "insert_missing")]
)
def test_a_narrow_port_cannot_be_built_without_its_method(interface, method):
    with pytest.raises(TypeError, match=method):
        getattr(port, interface)()


def test_a_platform_holds_the_connection_settings_of_the_template():
    appsmith = models.Platform(
        url="http://127.0.0.1:8080",
        key_env="APPSMITH_PASSWORD",
        internal_url="http://appsmith",
        user_env="APPSMITH_EMAIL",
        workspace="My workspace",
    )

    assert (appsmith.internal_url, appsmith.user_env, appsmith.workspace) == (
        "http://appsmith",
        "APPSMITH_EMAIL",
        "My workspace",
    )


def test_the_settings_only_some_platforms_need_are_optional():
    nocodb = models.Platform(url="http://127.0.0.1:8081", key_env="NOCODB_TOKEN")

    assert (nocodb.internal_url, nocodb.user_env, nocodb.workspace) == (None, None, None)


def test_connections_are_written_and_read_back_with_a_bar_in_a_name():
    rows = {("n8n", "mail|out", "smtp"), ("appsmith", "crm", "restapi-plugin")}

    written = models.write_connections(rows)

    assert written.startswith(
        b"# Connections\n\n| platform | name | type |\n| --- | --- | --- |\n| appsmith |"
    )
    assert models.read_connections(written) == rows


@pytest.mark.parametrize("content", [b"| n8n | a |\n", b"| n8n | a | b | c |\n"])
def test_a_connections_row_of_another_shape_is_refused(content):
    with pytest.raises(models.PlatformError, match="connections.md"):
        models.read_connections(content)


@pytest.mark.parametrize("name", ["a\nb", "a\n", "a\r"])
def test_a_connection_name_with_a_line_end_is_refused(name):
    with pytest.raises(models.PlatformError, match="rename"):
        models.write_connections({("n8n", name, "smtp")})
