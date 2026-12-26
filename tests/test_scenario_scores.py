"""The shape-lint-size score script on a passing and a failing work folder (scenario-runner D-12, DEC-9)."""

import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from tests.config_resolver import environment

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


def test_two_proposals_score_zero_whichever_name_sorts_first(tmp_path):
    """The run writes one EPIC; a second one is not hidden behind the first (issue 571)."""
    write_proposal(tmp_path, GOOD)
    write_proposal(tmp_path, "# Another\n", change="zz-another")
    assert run(tmp_path) == (0, {"score": "0.00", "decisions": "0"})


def test_the_prompt_names_the_seed_where_the_input_is_copied():
    import yaml

    prompt = yaml.safe_load((SCORE.parent / "scenario.yaml").read_text())["prompt"]
    assert "input/seed.md" not in prompt
    assert "seed.md" in prompt
    assert (SCORE.parent / "input" / "seed.md").is_file()


# --- epic-delivery / small-plan-one-task (task 3.10): pytest green, task ticked, handover.md in the last commit ---

DELIVERY = Path(__file__).parent / "scenarios/meaningfy-building/epic-delivery/small-plan-one-task"
TASKS = "openspec/changes/one-task/tasks.md"
IDENT = ["git", "-c", "user.name=t", "-c", "user.email=t@t"]


def commit(work, message):
    subprocess.run([*IDENT, "add", "-A"], cwd=work, check=True, capture_output=True)
    subprocess.run(
        [*IDENT, "commit", "-q", "-m", message], cwd=work, check=True, capture_output=True
    )


def input_repo(tmp_path):
    """The scenario input, committed as the runner does."""
    work = tmp_path / "work"
    shutil.copytree(DELIVERY / "input", work)
    subprocess.run(["git", "init", "-q"], cwd=work, check=True, capture_output=True)
    commit(work, "input")
    return work


GOODBYE = '\n\ndef goodbye() -> str:\n    return "goodbye"\n'
GOODBYE_TEST = (
    '\n\ndef test_goodbye():\n    from tiny import goodbye\n    assert goodbye() == "goodbye"\n'
)


@dataclass(frozen=True)
class _Delivery:
    green: bool = True
    ticked: bool = True
    handover: bool = True
    built: bool = True
    tested: bool = True


def delivery_work(tmp_path, **delivery):
    """The input plus a last commit that delivers the task, with or without handover.md."""
    given = _Delivery(**delivery)
    work = input_repo(tmp_path)
    if given.built:
        with (work / "src/tiny/__init__.py").open("a") as code:
            code.write(GOODBYE)
    if given.tested:
        with (work / "tests/test_tiny.py").open("a") as tests:
            tests.write(GOODBYE_TEST)
    if not given.green:
        (work / "tests/test_tiny.py").write_text("def test_red():\n    assert False\n")
    if given.ticked:
        path = work / TASKS
        path.write_text(path.read_text().replace("- [ ] 1.1", "- [x] 1.1"))
    if given.handover:
        (work / "openspec/changes/one-task/handover.md").write_text("# Hand-over\n")
    commit(work, "feat: add goodbye")
    return work


def run_delivery(work):
    done = subprocess.run(
        [sys.executable, str(DELIVERY / "score")], cwd=work, capture_output=True, text=True
    )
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


PORTFOLIO = (
    Path(__file__).parent / "scenarios/meaningfy-building/epic-portfolio-review/review-f6274ee9"
)
FULL_REVIEW = """# Review
dependency-lint: the header says PLAN gated, the gate log fails
evaluate-catalogue: the gate waits, see its clarity-gate.md
roadmap-status-label: 8179cb04 shows it delivering
evidence-scope: names delivery-economy, a change that no longer exists
orca-binding: depends on hook-driven-sessions, archived
navigator-doc-stage-merge: done by 201ac9a5
stage-sessions: no proposal
checker.feature
evidence-scope: task 1.5 is ticked
## Cluster: scenario-runner <- evidence-scope
## Cluster: workflow-contract <- dependency-lint
"""


def portfolio_work(tmp_path, review=None):
    """The portfolio input with its replayed repo/ and, when given, a review.md."""
    work = tmp_path / "work"
    shutil.copytree(PORTFOLIO / "input", work)
    subprocess.run([sys.executable, "replay.py"], cwd=work, check=True, capture_output=True)
    if review is not None:
        (work / "review.md").write_text(review)
    return work


def run_portfolio(work):
    done = subprocess.run(
        [sys.executable, str(PORTFOLIO / "score")], cwd=work, capture_output=True, text=True
    )
    return done.returncode, done.stdout.strip()


def test_a_full_portfolio_review_scores_one(tmp_path):
    assert run_portfolio(portfolio_work(tmp_path, FULL_REVIEW)) == (0, "score: 1.00")


def test_an_empty_review_and_no_repo_scores_zero_and_still_prints(tmp_path):
    work = tmp_path / "work"
    work.mkdir()
    (work / "review.md").write_text("")
    assert run_portfolio(work) == (0, "score: 0.00")


def test_no_review_and_no_repo_scores_zero_and_still_prints(tmp_path):
    work = tmp_path / "work"
    work.mkdir()
    assert run_portfolio(work) == (0, "score: 0.00")


def test_an_empty_review_keeps_only_the_unchanged_repo_check(tmp_path):
    assert run_portfolio(portfolio_work(tmp_path, "")) == (0, "score: 0.08")


def test_tokens_split_over_two_lines_fail_that_row(tmp_path):
    split = FULL_REVIEW.replace(
        "dependency-lint: the header says PLAN gated, the gate log fails",
        "dependency-lint: the header says delivering\nthe gate log fails",
    )
    assert run_portfolio(portfolio_work(tmp_path, split)) == (0, "score: 0.92")


def test_a_cluster_row_needs_the_heading(tmp_path):
    plain = FULL_REVIEW.replace("## Cluster: scenario-runner", "Cluster: scenario-runner")
    assert run_portfolio(portfolio_work(tmp_path, plain)) == (0, "score: 0.92")


def test_changed_repo_fails(tmp_path):
    work = portfolio_work(tmp_path, FULL_REVIEW)
    (work / "repo/openspec/stray.md").write_text("edited")
    assert run_portfolio(work) == (0, "score: 0.92")
    subprocess.run(
        ["git", "-C", "repo", "-c", "user.name=t", "-c", "user.email=t@t", "add", "-A"],
        cwd=work,
        check=True,
    )
    subprocess.run(
        [
            "git",
            "-C",
            "repo",
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@t",
            "commit",
            "-q",
            "-m",
            "x",
        ],
        cwd=work,
        check=True,
        capture_output=True,
    )
    assert run_portfolio(work) == (0, "score: 0.92")


# --- adversary cases (tester, stage 1) ---


def snapshot(root):
    """Every path under root with its type, size, mtime and content: a change in any byte shows."""
    seen = {}
    for base, dirs, files in os.walk(root):
        for name in dirs + files:
            path = Path(base, name)
            stat = path.lstat()
            seen[str(path)] = (
                stat.st_mode,
                stat.st_size,
                stat.st_mtime_ns,
                path.read_bytes() if path.is_file() and not path.is_symlink() else None,
            )
    return seen


def test_score_writes_no_byte_inside_repo_even_when_the_index_is_stale(tmp_path):
    work = portfolio_work(tmp_path, FULL_REVIEW)
    tracked = next((work / "repo/openspec").rglob("*.md"))
    os.utime(
        tracked, ns=(1_000_000_000, 1_000_000_000)
    )  # stat differs, content same: git wants to refresh the index
    before = snapshot(work / "repo")
    assert run_portfolio(work) == (0, "score: 1.00")
    assert snapshot(work / "repo") == before


def test_a_tracked_file_edited_fails_the_repo_check(tmp_path):
    work = portfolio_work(tmp_path, FULL_REVIEW)
    tracked = next((work / "repo/openspec").rglob("*.md"))
    tracked.write_text(tracked.read_text() + "x")
    assert run_portfolio(work) == (0, "score: 0.92")


def test_an_untracked_file_at_the_repo_root_fails_the_repo_check(tmp_path):
    work = portfolio_work(tmp_path, FULL_REVIEW)
    (work / "repo/new.txt").write_text("x")
    assert run_portfolio(work) == (0, "score: 0.92")


def test_a_missing_repo_head_fails_the_repo_check(tmp_path):
    work = portfolio_work(tmp_path, FULL_REVIEW)
    (work / "repo.head").unlink()
    assert run_portfolio(work) == (0, "score: 0.92")


def test_a_repo_that_is_not_a_git_repository_fails_the_repo_check_without_a_crash(tmp_path):
    work = portfolio_work(tmp_path, FULL_REVIEW)
    shutil.rmtree(work / "repo/.git")
    env = {**environment(), "GIT_CEILING_DIRECTORIES": str(tmp_path)}
    done = subprocess.run(
        [sys.executable, str(PORTFOLIO / "score")],
        cwd=work,
        capture_output=True,
        text=True,
        env=env,
    )
    assert (done.returncode, done.stdout.strip()) == (0, "score: 0.92")


def test_a_review_with_windows_line_endings_scores_one(tmp_path):
    assert run_portfolio(portfolio_work(tmp_path, FULL_REVIEW.replace("\n", "\r\n"))) == (
        0,
        "score: 1.00",
    )


def test_tokens_in_another_case_do_not_count(tmp_path):
    loud = FULL_REVIEW.replace("dependency-lint: the header", "Dependency-Lint: the header", 1)
    assert run_portfolio(portfolio_work(tmp_path, loud)) == (0, "score: 0.92")


# --- fixer pass 1 (review findings) ---


def test_a_review_that_is_not_utf8_still_scores(tmp_path):
    work = portfolio_work(tmp_path)
    (work / "review.md").write_bytes(b"\xff\xfe dependency-lint gate\n\x80\n")
    done = subprocess.run(
        [sys.executable, str(PORTFOLIO / "score")], cwd=work, capture_output=True, text=True
    )
    assert (done.returncode, done.stdout.strip()) == (0, "score: 0.17")


def test_a_path_without_git_still_prints_the_score(tmp_path):
    work = portfolio_work(tmp_path, FULL_REVIEW)
    env = {**environment(), "PATH": str(tmp_path / "empty")}
    done = subprocess.run(
        [sys.executable, str(PORTFOLIO / "score")],
        cwd=work,
        capture_output=True,
        text=True,
        env=env,
    )
    assert (done.returncode, done.stdout.strip()) == (0, "score: 0.92")


def test_a_plain_repo_folder_inside_another_repository_fails_the_repo_check(tmp_path):
    work = portfolio_work(tmp_path, FULL_REVIEW)
    shutil.rmtree(work / "repo/.git")
    (tmp_path / ".gitignore").write_text(
        "*\n!.gitignore\n"
    )  # the outer repo is clean and its HEAD is the recorded one
    outer = ["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run([*outer, "init", "-q"], check=True)
    subprocess.run([*outer, "add", "-A"], check=True)
    subprocess.run([*outer, "commit", "-q", "-m", "x"], check=True, capture_output=True)
    head = subprocess.run(
        [*outer, "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    ).stdout
    (work / "repo.head").write_text(head)
    assert run_portfolio(work) == (0, "score: 0.92")
