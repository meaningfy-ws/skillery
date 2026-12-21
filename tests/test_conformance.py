"""conformance-and-drift stage 1: the data files and the profile check (check_profile.py)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "skills/assurance-profile/assets"


def _rows(path: Path) -> list[list[str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [line.split("\t") for line in lines if line.strip() and not line.startswith("#")]


def test_limits_rows_are_well_formed() -> None:
    ids = {r[0] for r in _rows(ASSETS / "tiers.tsv")}
    rows = _rows(ASSETS / "limits.tsv")
    assert rows
    for row in rows:
        assert len(row) == 5, row
        id_, file, section, key, floor = row
        assert id_ in ids, row
        assert file in ("mypy.ini", ".coveragerc", ".importlinter", "Makefile"), row
        assert (section == "-") == (file == "Makefile"), row
        assert key and floor, row


def test_profile_row_enforced_everywhere() -> None:
    (row,) = [r for r in _rows(ASSETS / "tiers.tsv") if r[0] == "profile"]
    assert row[1:6] == ["make", "check-profile", "enforced", "enforced", "enforced"]
