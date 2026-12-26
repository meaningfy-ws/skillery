"""check_profile.py (the template, run as a script): the present behaviour of a line no other test runs."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/project-setup/assets/templates/quality/check_profile.py"
ASSETS = ROOT / "skills/assurance-profile/assets"


def test_unknown_tier_is_a_setup_error(tmp_path: Path) -> None:
    (tmp_path / "quality-profile.toml").write_text('tier = "huge"\n', encoding="utf-8")
    quality = tmp_path / "scripts/quality"
    quality.mkdir(parents=True)
    (quality / "assurance-tiers.tsv").write_bytes((ASSETS / "tiers.tsv").read_bytes())

    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(tmp_path)], capture_output=True, text=True, check=False
    )

    assert (result.returncode, result.stdout, result.stderr) == (
        2,
        "",
        "quality-profile.toml:1: tier: not script, standard or critical\n",
    )
