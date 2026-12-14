"""Every parallel test lane distributes with `--dist loadgroup` and leaves quarantined tests out.

Written by `scaffold.sh --test-queue`, next to test-control.mk, which sets the two rules (PARALLEL and
NOT_QUARANTINE). The check reads each lane as `make -n` prints it, so a lane added to the Makefile
is held to the rules without editing this file. A failure names the lane.
`test` has no `-m` selection (it is the full run) and so is not asked to exclude `quarantine`.
"""

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TARGET = re.compile(r"^([\w-]+):.*\n((?:\t.*\n)+)", re.M)
SELECTION = re.compile(r'-m "([^"]+)"')
WORKERS = re.compile(r"\s-n\s")


def _lanes() -> list[str]:
    """Targets of the Makefile and test-control.mk whose recipe runs pytest through $(PYTEST)."""
    text = "".join(p.read_text(encoding="utf-8") for p in (ROOT / "Makefile", ROOT / "test-control.mk") if p.exists())
    return sorted({name for name, recipe in TARGET.findall(text) if "$(PYTEST)" in recipe})


def _commands(lane: str) -> list[str]:
    dry = subprocess.run(["make", "-n", lane], cwd=ROOT, capture_output=True, text=True, check=True)
    return [line for line in dry.stdout.splitlines() if "pytest" in line and not line.startswith("echo")]


def test_every_parallel_lane_distributes_by_loadgroup() -> None:
    bad = [lane for lane in _lanes() for cmd in _commands(lane) if WORKERS.search(cmd) and "--dist loadgroup" not in cmd]
    assert not bad, f"lane {', lane '.join(bad)}: parallel (-n) without --dist loadgroup"


def test_every_lane_leaves_quarantined_tests_out() -> None:
    bad = [lane for lane in _lanes() for cmd in _commands(lane)
           if (m := SELECTION.search(cmd)) and "not quarantine" not in m.group(1)]
    assert not bad, f"lane {', lane '.join(bad)}: selects quarantined tests (add $(NOT_QUARANTINE) to -m)"
