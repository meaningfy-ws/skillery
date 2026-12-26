"""Every parallel test lane distributes with `--dist loadgroup` and leaves quarantined tests out.

Written by `scaffold.sh --test-queue`, next to test-control.mk, which sets the two rules (PARALLEL and
NOT_QUARANTINE). The check reads each lane as `make -n` prints it, so a lane added to the Makefile
is held to the rules without editing this file. A failure names the lane.
`test` has no `-m` selection (it is the full run) and so is not asked to exclude `quarantine`.
A selection must end in ` and not quarantine`, and one that holds ` or ` must start with `(`:
`unit and not quarantine or feature` still selects quarantined feature tests.
The check needs the profile: without test-control.mk it is skipped.
"""

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.skipif(
    not (ROOT / "test-control.mk").exists(),
    reason="no test-control.mk: the test-queue profile is not in use",
)

MODULE_RUN = re.compile(r"python3? -m \S+")
TARGET = re.compile(r"^([\w-]+):.*\n((?:\t.*\n)+)", re.M)
SELECTION = re.compile(r"""-m\s+(?:"([^"]*)"|'([^']*)'|(\S+))""")
WORKERS = re.compile(r"\s-n\s")
SUFFIX = " and not quarantine"
OR = " or "
PYTEST_VARIABLE, SEED_RUN_VARIABLE = "$(PYTEST)", "$(SEED_RUN)"
PYTEST = "pytest"
LOADGROUP = "--dist loadgroup"


def _lanes() -> list[str]:
    """Targets of the Makefile and test-control.mk whose recipe runs pytest ($(PYTEST) or $(SEED_RUN))."""
    text = "".join(
        p.read_text(encoding="utf-8")
        for p in (ROOT / "Makefile", ROOT / "test-control.mk")
        if p.exists()
    )
    return sorted(
        {
            name
            for name, recipe in TARGET.findall(text)
            if PYTEST_VARIABLE in recipe or SEED_RUN_VARIABLE in recipe
        }
    )


def _selections(cmd: str) -> list[str]:
    return [
        next(g for g in m.groups() if g is not None)
        for m in SELECTION.finditer(MODULE_RUN.sub("", cmd))
    ]


def _leaves_quarantine_out(selection: str) -> bool:
    return selection.endswith(SUFFIX) and (OR not in selection or selection.startswith("("))


def _commands(lane: str) -> list[str]:
    dry = subprocess.run(["make", "-n", lane], cwd=ROOT, capture_output=True, text=True, check=True)
    return [
        line for line in dry.stdout.splitlines() if PYTEST in line and not line.startswith("echo")
    ]


def test_every_parallel_lane_distributes_by_loadgroup() -> None:
    bad = sorted(
        {
            lane
            for lane in _lanes()
            for cmd in _commands(lane)
            if WORKERS.search(cmd) and LOADGROUP not in cmd
        }
    )
    assert not bad, f"lane {', lane '.join(bad)}: parallel (-n) without --dist loadgroup"


def test_every_lane_leaves_quarantined_tests_out() -> None:
    bad = sorted(
        {
            lane
            for lane in _lanes()
            for cmd in _commands(lane)
            if not all(_leaves_quarantine_out(s) for s in _selections(cmd))
        }
    )
    assert not bad, (
        f"lane {', lane '.join(bad)}: selects quarantined tests "
        f"(end -m with $(NOT_QUARANTINE); parenthesise an `or`)"
    )
