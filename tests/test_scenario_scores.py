"""The shape-lint-size score script on a passing and a failing work folder (scenario-runner D-12, DEC-9)."""
import shutil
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


def test_the_delivery_scenario_allows_the_way_the_session_can_run_pytest():
    """D-39: `pytest` is not on the scratch home's PATH, so `python3 -m pytest` must be allowed."""
    import yaml

    scenario = SCORE.parents[2] / "epic-delivery/small-plan-one-task/scenario.yaml"
    tools = yaml.safe_load(scenario.read_text())["allowed_tools"]
    assert "Bash(python3 -m pytest *)" in tools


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


# --- epic-delivery / small-plan-one-task (task 3.10): pytest green, task ticked, handover.md in the last commit ---

DELIVERY = Path(__file__).parent / "scenarios/meaningfy-building/epic-delivery/small-plan-one-task"
TASKS = "openspec/changes/one-task/tasks.md"
IDENT = ["git", "-c", "user.name=t", "-c", "user.email=t@t"]


def commit(work, message):
    subprocess.run([*IDENT, "add", "-A"], cwd=work, check=True, capture_output=True)
    subprocess.run([*IDENT, "commit", "-q", "-m", message], cwd=work, check=True, capture_output=True)


def input_repo(tmp_path):
    """The scenario input, committed as the runner does."""
    work = tmp_path / "work"
    shutil.copytree(DELIVERY / "input", work)
    subprocess.run(["git", "init", "-q"], cwd=work, check=True, capture_output=True)
    commit(work, "input")
    return work


GOODBYE = '\n\ndef goodbye() -> str:\n    return "goodbye"\n'
GOODBYE_TEST = "\n\ndef test_goodbye():\n    from tiny import goodbye\n    assert goodbye() == \"goodbye\"\n"


def delivery_work(tmp_path, *, green=True, ticked=True, handover=True, built=True, tested=True):
    """The input plus a last commit that delivers the task, with or without handover.md."""
    work = input_repo(tmp_path)
    if built:
        with (work / "src/tiny/__init__.py").open("a") as code:
            code.write(GOODBYE)
    if tested:
        with (work / "tests/test_tiny.py").open("a") as tests:
            tests.write(GOODBYE_TEST)
    if not green:
        (work / "tests/test_tiny.py").write_text("def test_red():\n    assert False\n")
    if ticked:
        path = work / TASKS
        path.write_text(path.read_text().replace("- [ ] 1.1", "- [x] 1.1"))
    if handover:
        (work / "openspec/changes/one-task/handover.md").write_text("# Hand-over\n")
    commit(work, "feat: add goodbye")
    return work


def run_delivery(work):
    done = subprocess.run([sys.executable, str(DELIVERY / "score")], cwd=work, capture_output=True, text=True)
    return done.returncode, dict(line.split(": ", 1) for line in done.stdout.splitlines())


def test_a_green_ticked_handed_over_run_scores_one(tmp_path):
    assert run_delivery(delivery_work(tmp_path)) == (0, {"score": "1.00"})


def test_the_untouched_input_scores_zero(tmp_path):
    assert run_delivery(input_repo(tmp_path)) == (0, {"score": "0.00"})


def test_a_red_pytest_fails_only_that_check(tmp_path):
    assert run_delivery(delivery_work(tmp_path, green=False))[1]["score"] == "0.67"


def test_a_ticked_handed_over_run_without_goodbye_does_not_score_one(tmp_path):
    """Issue 571: pytest is green on the untouched input, so green alone proves nothing."""
    assert run_delivery(delivery_work(tmp_path, built=False, tested=False))[1]["score"] == "0.67"


def test_goodbye_without_its_test_fails_the_code_check(tmp_path):
    assert run_delivery(delivery_work(tmp_path, tested=False))[1]["score"] == "0.67"


def test_a_test_goodbye_without_goodbye_fails_the_code_check(tmp_path):
    assert run_delivery(delivery_work(tmp_path, built=False))[1]["score"] == "0.67"


def test_a_goodbye_returning_the_wrong_text_fails_the_code_check(tmp_path):
    work = delivery_work(tmp_path)
    path = work / "src/tiny/__init__.py"
    path.write_text(path.read_text().replace('return "goodbye"', 'return "bye"'))
    assert run_delivery(work)[1]["score"] == "0.67"


def test_an_unticked_task_fails_only_that_check(tmp_path):
    assert run_delivery(delivery_work(tmp_path, ticked=False))[1]["score"] == "0.67"


def test_no_handover_in_the_last_commit_fails_only_that_check(tmp_path):
    assert run_delivery(delivery_work(tmp_path, handover=False))[1]["score"] == "0.67"


def test_a_handover_only_in_an_earlier_commit_does_not_count(tmp_path):
    work = delivery_work(tmp_path)
    (work / "later.txt").write_text("x\n")
    commit(work, "chore: later")
    assert run_delivery(work)[1]["score"] == "0.67"


def test_a_work_folder_with_no_git_still_prints_a_score(tmp_path):
    shutil.copytree(DELIVERY / "input", tmp_path / "w")
    assert run_delivery(tmp_path / "w") == (0, {"score": "0.00"})
