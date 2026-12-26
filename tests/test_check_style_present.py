"""check_style.py (the template, run as a script): the present behaviour of a line no other test runs."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/project-setup/assets/templates/quality/check_style.py"


@pytest.mark.skipif(os.geteuid() == 0, reason="root reads a folder with no permission")
def test_folder_that_cannot_be_listed_is_a_setup_error(tmp_path: Path) -> None:
    (tmp_path / "prototype").mkdir()
    locked = tmp_path / "locked"
    locked.mkdir()
    locked.chmod(0)
    try:
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(tmp_path)],
            capture_output=True,
            text=True,
            check=False,
        )
    finally:
        locked.chmod(0o700)

    assert (result.returncode, result.stdout, result.stderr) == (
        2,
        "",
        f"{locked}: cannot read: Permission denied\n",
    )
