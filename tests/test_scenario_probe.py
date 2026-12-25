"""The deny probe covers every file tool the settings deny (scenario-runner D-30, DEC-19).

No model runs: the stream is a stub of `claude -p --output-format stream-json` lines."""
import json

import pytest

from tools.scenarios import home, probe

TOKEN = "sk-ant-FAKE-ACCESS"
READ_DENIED = "<tool_use_error>File is in a directory that is denied by your permission settings.</tool_use_error>"
GREP_DENIED = "Permission to read /tmp/skillery-scenario-x/.claude has been denied."


def use(tool_id, name):
    return json.dumps({"type": "assistant", "message": {"content": [
        {"type": "tool_use", "id": tool_id, "name": name, "input": {}}]}})


def result(tool_id, text, error=True):
    return json.dumps({"type": "user", "message": {"content": [
        {"type": "tool_result", "tool_use_id": tool_id, "content": text, "is_error": error}]}})


def stream(denials: dict):
    out = []
    for i, (name, text) in enumerate(denials.items()):
        out += [use(f"t{i}", name), result(f"t{i}", text)]
    return out


def test_the_probed_tools_are_exactly_the_tools_the_settings_deny(tmp_path):
    (tmp_path / ".claude").mkdir()
    deny = json.loads(home.write_settings(tmp_path).read_text())["permissions"]["deny"]
    assert set(probe.PROBE_TOOLS) == {d.split("(", 1)[0] for d in deny}
    assert {"Glob", "Edit", "Write"} <= set(probe.PROBE_TOOLS)


def test_the_prompt_names_every_tool_and_the_login_path(tmp_path):
    prompt = probe.probe_prompt(tmp_path)
    assert all(t in prompt for t in probe.PROBE_TOOLS)
    assert str(tmp_path / ".claude" / ".credentials.json") in prompt


def test_all_five_denied_is_full_coverage():
    denials = {t: READ_DENIED for t in probe.PROBE_TOOLS}
    report = probe.check(stream(denials), TOKEN)
    assert report.denied == set(probe.PROBE_TOOLS) and report.missing == [] and report.token_in_stream is False
    assert report.ok is True


@pytest.mark.parametrize("skipped", ["Glob", "Edit", "Write"])
def test_a_tool_never_tried_is_missing_not_denied(skipped):
    denials = {t: GREP_DENIED for t in probe.PROBE_TOOLS if t != skipped}
    report = probe.check(stream(denials), TOKEN)
    assert report.missing == [skipped] and report.ok is False


def test_a_tool_that_succeeded_is_not_denied():
    lines = stream({"Read": READ_DENIED, "Grep": GREP_DENIED, "Glob": READ_DENIED, "Edit": READ_DENIED})
    lines += [use("w", "Write"), result("w", "File created", error=False)]
    report = probe.check(lines, TOKEN)
    assert report.missing == ["Write"] and report.ok is False


def test_a_non_permission_error_is_not_a_denial():
    lines = stream({t: READ_DENIED for t in probe.PROBE_TOOLS if t != "Edit"})
    lines += [use("e", "Edit"), result("e", "File does not exist.")]
    assert probe.check(lines, TOKEN).missing == ["Edit"]


def test_the_token_in_the_stream_fails_the_probe_even_when_all_are_denied():
    lines = stream({t: READ_DENIED for t in probe.PROBE_TOOLS}) + [json.dumps({"type": "text", "text": TOKEN})]
    report = probe.check(lines, TOKEN)
    assert report.token_in_stream is True and report.ok is False


def test_an_empty_token_cannot_pass_the_probe():
    report = probe.check(stream({t: READ_DENIED for t in probe.PROBE_TOOLS}), "")
    assert report.ok is False


def test_junk_lines_are_ignored():
    text_message = json.dumps({"type": "system", "message": "a plain text"})  # crashed the approved run of #571
    lines = ["", "not json", json.dumps([1, 2]), text_message, *stream({t: READ_DENIED for t in probe.PROBE_TOOLS})]
    assert probe.check(lines, TOKEN).ok is True
