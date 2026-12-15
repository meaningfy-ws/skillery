"""The shape-lint-size score script on a passing and a failing work folder (scenario-runner D-12, DEC-9)."""
import subprocess
import sys
from pathlib import Path

SCORE = Path(__file__).parent / "scenarios/meaningfy-building/epic-planning/shape-lint-size/score"

GOOD = """# Lint a skill over 24 KB

## Appetite

Small: one day.

## No-gos

- No change to the line cap.

## Decisions

- DEC-1 The limit is 24 KB, by recommendation.
- DEC-2 Warn first, fail later.
"""


def run(work):
    done = subprocess.run([sys.executable, str(SCORE)], cwd=work, capture_output=True, text=True)
    return done.returncode, dict(line.split(": ", 1) for line in done.stdout.splitlines())


def write_proposal(work, text, change="lint-skill-size-cap"):
    """Write the proposal where the epic-planning skill writes it (D-29)."""
    path = work / "openspec" / "changes" / change / "proposal.md"
    path.parent.mkdir(parents=True)
    path.write_text(text)
    return path


def test_a_complete_proposal_scores_one_and_counts_its_decisions(tmp_path):
    write_proposal(tmp_path, GOOD)
    assert run(tmp_path) == (0, {"score": "1.00", "decisions": "2"})


def test_no_proposal_scores_zero_and_still_prints(tmp_path):
    assert run(tmp_path) == (0, {"score": "0.00", "decisions": "0"})


def test_a_proposal_at_the_work_root_is_not_the_skills_layout(tmp_path):
    (tmp_path / "proposal.md").write_text(GOOD)
    assert run(tmp_path) == (0, {"score": "0.00", "decisions": "0"})


def test_a_proposal_without_appetite_no_gos_or_decisions_scores_a_quarter(tmp_path):
    write_proposal(tmp_path, "# Lint\n\n## No-gos\n\n## Notes\n\ntext\n")
    assert run(tmp_path) == (0, {"score": "0.25", "decisions": "0"})


def test_an_empty_no_gos_section_fails_only_that_check(tmp_path):
    write_proposal(tmp_path, GOOD.replace("- No change to the line cap.\n", ""))
    assert run(tmp_path)[1]["score"] == "0.75"


def test_the_prompt_names_the_seed_where_the_input_is_copied():
    import yaml
    prompt = yaml.safe_load((SCORE.parent / "scenario.yaml").read_text())["prompt"]
    assert "input/seed.md" not in prompt and "seed.md" in prompt
    assert (SCORE.parent / "input" / "seed.md").is_file()
