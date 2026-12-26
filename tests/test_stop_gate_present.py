"""`stop-gate.py` as it behaves today, for the lines that `own-code-shipped-scripts` task 9.2 changes (D-3).

Each test kills a mutant of those lines that `tests/test_stop_gate.py` left alive; the script runs as
that file runs it, by its helpers.
"""

import json
import os
import stat

import pytest
from test_stop_gate import MERGE, Gate, bash_line, load_gate, stage

posix = pytest.mark.skipif(os.name == "nt", reason="POSIX modes and the POSIX owner check")
BROKEN = {"last_commit_files": ["a.py"]}  # a hand-over that blocks once the gate is armed


def test_a_call_with_an_escaped_script_name_does_not_arm_the_gate(tmp_path):
    """The transcript line is searched as text before it is parsed: `merge-ready\\u002esh` is not seen."""
    line = bash_line(f"{MERGE} ci 540").replace("merge-ready.sh", "merge-ready\\u002esh")
    assert json.loads(line)["message"]["content"][1]["input"]["command"] == f"{MERGE} ci 540"
    gate = Gate(tmp_path, stage(**BROKEN), commands=(), junk=[line])
    assert gate.stop() == {}
    assert not gate.marker_dir.exists()
    assert gate.fake.calls() == []


def test_a_call_by_another_tool_does_not_arm_the_gate(tmp_path):
    """Only a `Bash` tool call counts, whatever command another tool's input holds."""
    item = {"type": "tool_use", "name": "Terminal", "input": {"command": f"{MERGE} ci 540"}}
    line = json.dumps({"type": "assistant", "message": {"content": [item]}})
    gate = Gate(tmp_path, stage(**BROKEN), commands=(), junk=[line])
    assert gate.stop() == {}
    assert not gate.marker_dir.exists()
    assert gate.fake.calls() == []


@posix
def test_the_marker_folder_is_made_private_whatever_the_umask(tmp_path):
    """The folder is made with mode 0o700; its parents take the default mode."""
    gate = Gate(tmp_path, stage(**BROKEN))
    before = os.umask(0)
    try:
        out = gate.stop()
    finally:
        os.umask(before)
    assert out["decision"] == "block"
    assert stat.S_IMODE(gate.marker_dir.stat().st_mode) == 0o700
    assert stat.S_IMODE(gate.state.stat().st_mode) == 0o777


@posix
def test_the_owner_check_takes_the_windows_path_by_the_name_nt(tmp_path, monkeypatch):
    """With `os.name` set to `nt` the POSIX uid is not read: here the Windows call fails, having no `WinDLL`."""
    gate = load_gate()
    assert gate.owned_by_user(tmp_path) is True
    import ctypes  # loaded before the name changes: its import reads `os.name`

    assert not hasattr(ctypes, "WinDLL")
    with monkeypatch.context() as patch:
        patch.setattr(gate.os, "name", "nt")
        with pytest.raises(AttributeError, match="WinDLL"):
            gate.owned_by_user(tmp_path)
