"""`stage-feed.py` as it behaves today, for the lines that `own-code-shipped-scripts` task 9.2 changes (D-3).

Each test kills a mutant of those lines that `tests/test_stage_feed.py` left alive; the script runs as
that file runs it, by its helper.
"""

import pytest
from test_stage_feed import NOTE, SLUG, run, scenario

USAGE = "stage-feed: usage: stage-feed.py --repo <owner/name>\n"


def test_an_empty_required_section_keeps_its_heading(tmp_path):
    """Only `Held until` is left out when empty: an empty `Open` is still told, as a bare heading."""
    done, _ = run(tmp_path, scenario(note=NOTE.replace("OPEN-TEXT", "")))
    assert "## Next\nStage 2, task 2.1. Read first: design.md D-1.\n## Open\n" in done.stdout
    assert "## Held until" not in done.stdout


@pytest.mark.parametrize(
    "args",
    [["--rep", SLUG], ["--repo", SLUG, "extra"]],
    ids=["two arguments, the first not --repo", "three arguments, the first --repo"],
)
def test_a_wrong_command_line_prints_the_usage_and_nothing_else(tmp_path, args):
    done, fake = run(tmp_path, scenario(), args=args)
    assert done.stdout == ""
    assert done.stderr == USAGE
    assert fake.calls() == []
