"""The present behaviour of the upload tools when they are started by their path.

Written before the lines are cleaned (own-code-repository-tools D-4): each test asserts what the
code does today. The child process holds no Langfuse key, so nothing is posted.
"""

import subprocess
import sys
from pathlib import Path

from tools import outcome_upload

REPO = Path(__file__).resolve().parents[1]


def _start(tmp_path, tool, *args):
    return subprocess.run(
        [sys.executable, str(REPO / "tools" / tool), *args],
        cwd=tmp_path,
        env={},
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )


def test_trigger_upload_by_its_path_stops_on_the_first_missing_key(tmp_path):
    (tmp_path / "results.jsonl").write_text("")
    done = _start(tmp_path, "trigger_upload.py", "triggers", "prefix", "results.jsonl")
    assert (done.returncode, done.stdout, done.stderr) == (
        1,
        "",
        "missing Langfuse setting LANGFUSE_BASE_URL\n",
    )


def test_outcome_upload_by_its_path_without_a_command_prints_its_usage(tmp_path):
    done = _start(tmp_path, "outcome_upload.py")
    assert (done.returncode, done.stdout, done.stderr) == (2, f"{outcome_upload.__doc__}\n", "")
