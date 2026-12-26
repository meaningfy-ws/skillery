"""tools/langfuse_route.py: the Langfuse post and attribute helpers moved out of trigger_upload.py (scenario-runner D-11).

No network: urlopen is stubbed."""

import base64
import json
import runpy
import urllib.error

import pytest

from tools import langfuse_route


def test_attr_encodes_string_list_and_other_values():
    assert langfuse_route.attr("k", "v") == {"key": "k", "value": {"stringValue": "v"}}
    assert langfuse_route.attr("k", ["a", "b"]) == {
        "key": "k",
        "value": {"arrayValue": {"values": [{"stringValue": "a"}, {"stringValue": "b"}]}},
    }
    assert langfuse_route.attr("k", {"a": 1}) == {"key": "k", "value": {"stringValue": '{"a": 1}'}}


def test_import_needs_no_keys(monkeypatch):
    for k in ("LANGFUSE_BASE_URL", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY"):
        monkeypatch.delenv(k, raising=False)
    # Must not raise. A fresh copy: a reload would replace the shared PostRefused, which upload.py catches.
    runpy.run_path(langfuse_route.__file__)


def test_post_without_keys_refuses(monkeypatch):
    for k in ("LANGFUSE_BASE_URL", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY"):
        monkeypatch.delenv(k, raising=False)
    with pytest.raises(SystemExit):
        langfuse_route.post("/x", {})


class _Resp:
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self):
        return b'{"id": "1"}'


def test_post_sends_basic_auth_and_json(monkeypatch):
    monkeypatch.setenv("LANGFUSE_BASE_URL", "https://lf.example/")
    monkeypatch.setenv("LANGFUSE_PUBLIC_KEY", "pk")
    monkeypatch.setenv("LANGFUSE_SECRET_KEY", "sk")
    seen = {}

    def fake(req, timeout):
        seen["url"], seen["auth"], seen["body"] = (
            req.full_url,
            req.get_header("Authorization"),
            req.data,
        )
        return _Resp()

    monkeypatch.setattr(langfuse_route.urllib.request, "urlopen", fake)
    assert langfuse_route.post("/api/p", {"a": 1}) == (200, '{"id": "1"}')
    assert seen["url"] == "https://lf.example/api/p"
    assert seen["auth"] == "Basic " + base64.b64encode(b"pk:sk").decode()
    assert json.loads(seen["body"]) == {"a": 1}


def test_post_http_error_exits_with_code_and_body(monkeypatch):
    monkeypatch.setenv("LANGFUSE_BASE_URL", "https://lf.example")
    monkeypatch.setenv("LANGFUSE_PUBLIC_KEY", "pk")
    monkeypatch.setenv("LANGFUSE_SECRET_KEY", "sk")

    def boom(req, timeout):
        raise urllib.error.HTTPError(
            req.full_url, 401, "no", {}, __import__("io").BytesIO(b"denied")
        )

    monkeypatch.setattr(langfuse_route.urllib.request, "urlopen", boom)
    with pytest.raises(SystemExit) as e:
        langfuse_route.post("/api/p", {})
    assert "401" in str(e.value)
    assert "denied" in str(e.value)


def test_trigger_upload_imports_without_keys_and_uses_the_shared_helpers(monkeypatch):
    for k in ("LANGFUSE_BASE_URL", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY"):
        monkeypatch.delenv(k, raising=False)
    from tools import trigger_upload

    assert trigger_upload.post is langfuse_route.post
    assert trigger_upload.attr is langfuse_route.attr
    assert callable(trigger_upload.main)


def test_trigger_upload_main_uploads_through_post(monkeypatch, tmp_path):
    from tools import trigger_upload

    row = {
        "set": "s",
        "idx": 0,
        "run": 0,
        "side": "full",
        "query": "q",
        "should_trigger": True,
        "fired": True,
        "skills": ["s"],
        "cost": 0.1,
        "first_tool": "Skill",
    }
    f = tmp_path / "r.jsonl"
    f.write_text(json.dumps(row) + "\n")
    calls = []

    def fake_post(path, body):
        calls.append(path)
        return 200, '{"id": "ds1"}'

    monkeypatch.setattr(trigger_upload, "post", fake_post)
    trigger_upload.main(["ds", "pre", str(f)])
    assert calls[0] == "/api/public/datasets"
    assert "/api/public/otel/v1/traces" in calls
    assert calls.count("/api/public/scores") == 2
