import shutil
import sys
from pathlib import Path

import pytest
from hypothesis import settings

# The tester's profile (`epic-delivery` team-and-briefs), as the scaffold's conftest defines it.
settings.register_profile("tester", max_examples=1000, deadline=None)

# Make the repo root importable so `import tools.repo_lint` works from anywhere.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# A scenario input with its own `tests` package is another project's suite, and its name shadows ours.
collect_ignore = ["scenarios/meaningfy-building/epic-delivery/tester-survivor-rows/input"]


@pytest.fixture(scope="session")
def roadmap_site(tmp_path_factory):
    """A folder with `skillery_roadmap` laid out as the wheel does (CI installs no wheel)."""
    root = Path(__file__).resolve().parents[1]
    site = tmp_path_factory.mktemp("site")
    shutil.copytree(
        root / "tools" / "roadmap",
        site / "skillery_roadmap",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    shutil.copytree(root / "openspec" / "schemas", site / "skillery_roadmap" / "schemas")
    return site
