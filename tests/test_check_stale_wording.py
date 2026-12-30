"""check-stale-wording.py: a change whose delta holds an older wording of a rule is not archived.

Every example runs the script in a real temporary repository; no git is mocked.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/epic-delivery/scripts/check-stale-wording.py"
SPEC = "openspec/specs/pay/spec.md"
CHANGE = "openspec/changes/second"
DELTA = f"{CHANGE}/specs/pay/spec.md"
OLD = "The system SHALL ask for payment within 30 days."
NEW = "The system SHALL ask for payment within 14 days."
BANK = "it names the term and the bank account"


class Repo:
    def __init__(self, root: Path):
        self.root = root
        self.git("init", "-q", "-b", "main")

    def git(self, *args: str, day: int = 1) -> str:
        date = f"2026-03-{day:02}T12:00:00+0000"
        env = {
            "PATH": os.defpath,
            "GIT_AUTHOR_DATE": date,
            "GIT_COMMITTER_DATE": date,
            "GIT_CONFIG_GLOBAL": os.devnull,
        }
        identity = ["-c", "user.name=t", "-c", "user.email=t@t"]
        return subprocess.run(
            ["git", *identity, *args],
            cwd=self.root,
            env=env,
            capture_output=True,
            text=True,
            check=True,
        ).stdout

    def write(self, path: str, text: str) -> None:
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")

    def commit(self, day: int) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", f"day {day}", day=day)

    def living(self, rule: str, then: str = "it names the term", name: str = "Term") -> None:
        self.write(SPEC, "# pay\n\n## Requirements\n\n" + block(name, rule, then))

    def delta(self, rule: str, then: str = BANK, created: int | None = 2) -> None:
        self.write(DELTA, "## MODIFIED Requirements\n\n" + block("Term", rule, then))
        if created:
            self.write(f"{CHANGE}/.openspec.yaml", f"created: 2026-03-{created:02}\n")

    def check(self, change: str = "second") -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPT), change], cwd=self.root, capture_output=True, text=True
        )


def block(name: str, rule: str, then: str) -> str:
    return f"### Requirement: {name}\n{rule}\n\n#### Scenario: Sent\n- **WHEN** sent\n- **THEN** {then}\n"


@pytest.fixture
def repo(tmp_path):
    made = Repo(tmp_path)
    made.living(OLD)
    made.commit(1)
    return made


def assert_stops(result):
    assert result.returncode == 1, result.stderr
    assert "pay: Term" in result.stdout
    assert "update the delta" in result.stdout


def assert_passes(result):
    assert (result.returncode, result.stdout) == (0, ""), result.stderr


def test_older_wording_stops(repo):
    repo.delta(OLD)
    repo.commit(2)
    repo.living(NEW)
    repo.commit(3)
    assert_stops(repo.check())


def test_unchanged_requirement_passes(repo):
    repo.delta(OLD)
    repo.commit(2)
    assert_passes(repo.check())


def test_delta_updated_to_the_new_wording_passes(repo):
    repo.delta(OLD)
    repo.commit(2)
    repo.living(NEW)
    repo.commit(3)
    repo.delta("The system SHALL ask in writing for payment within 14 calendar days.")
    assert_passes(repo.check())


def test_delta_edited_later_without_the_new_wording_stops(repo):
    repo.delta(OLD)
    repo.commit(2)
    repo.living(NEW)
    repo.commit(3)
    repo.delta(OLD, "it names the term, the bank and the account")
    repo.commit(4)
    assert_stops(repo.check())


def test_added_words_the_delta_lacks_stop(repo):
    repo.delta(OLD)
    repo.commit(2)
    repo.living(OLD + "\nIt SHALL NOT ask twice.")
    repo.commit(3)
    assert_stops(repo.check())


def test_removed_words_the_delta_keeps_stop(repo):
    repo.living(OLD + "\nIt SHALL NOT ask twice.")
    repo.commit(1)
    repo.delta(OLD + "\nIt SHALL NOT ask twice.")
    repo.commit(2)
    repo.living(OLD)
    repo.commit(3)
    assert_stops(repo.check())


def test_change_squashed_after_the_rule_changed_stops(repo):
    repo.living(NEW)
    repo.commit(3)
    repo.delta(OLD, created=2)
    repo.commit(4)
    assert_stops(repo.check())


def test_change_written_on_an_older_branch_stops(repo):
    repo.git("checkout", "-q", "-b", "side")
    repo.git("checkout", "-q", "main")
    repo.living(NEW)
    repo.commit(3)
    repo.git("checkout", "-q", "side")
    repo.delta(OLD, created=5)
    repo.commit(5)
    repo.git("merge", "-q", "main", "-m", "merge", day=6)
    assert_stops(repo.check())


def test_rule_merged_after_the_change_was_written_stops(repo):
    repo.git("checkout", "-q", "-b", "side")
    repo.living(NEW)
    repo.commit(2)
    repo.git("checkout", "-q", "main")
    repo.git("merge", "-q", "--no-ff", "side", "-m", "merge", day=5)
    repo.delta(OLD, created=4)
    repo.commit(6)
    assert_stops(repo.check())


def test_rule_reworded_before_the_change_was_written_passes(repo):
    repo.living(NEW)
    repo.commit(3)
    repo.delta("The system SHALL ask for payment within 7 days.", created=6)
    repo.commit(6)
    assert_passes(repo.check())


def test_undated_change_that_may_be_a_squash_stops(repo):
    repo.living(NEW)
    repo.commit(3)
    repo.delta(OLD, created=None)
    repo.commit(6)
    assert_stops(repo.check())


@pytest.mark.parametrize("rule_day", [3, 8])
def test_undated_change_that_was_merged_is_dated_by_its_first_commit(repo, rule_day):
    if rule_day == 3:
        repo.living(NEW)
        repo.commit(3)
    repo.git("checkout", "-q", "-b", "side")
    repo.delta("The system SHALL ask for payment within 7 days.", created=None)
    repo.commit(6)
    repo.git("checkout", "-q", "main")
    if rule_day == 8:
        repo.living(NEW)
        repo.commit(8)
    repo.git("merge", "-q", "--no-ff", "side", "-m", "merge", day=9)
    assert repo.check().returncode == (rule_day == 8)


def test_requirement_written_from_another_open_change_stops_when_that_one_moved_on(repo):
    added = "## ADDED Requirements\n\n" + block("Fee", OLD, "it names the term")
    repo.write("openspec/changes/first/specs/pay/spec.md", added)
    repo.write(DELTA, "## MODIFIED Requirements\n\n" + block("Fee", OLD, BANK))
    repo.commit(2)
    repo.living(NEW, name="Fee")
    repo.commit(3)
    result = repo.check()
    assert result.returncode == 1
    assert "pay: Fee" in result.stdout


def test_rule_changed_and_changed_back_stops_the_wording_between(repo):
    repo.delta(OLD)
    repo.living(NEW)
    repo.commit(3)
    repo.living(OLD)
    repo.commit(4)
    repo.delta(NEW)
    assert_stops(repo.check())


def test_specification_moved_here_since_stops(repo):
    repo.git("mv", "openspec/specs/pay", "openspec/specs/billing")
    repo.commit(1)
    repo.delta(OLD)
    repo.commit(2)
    repo.living(NEW)
    repo.commit(3)
    assert_stops(repo.check())


def test_renamed_requirement_is_compared_under_its_living_name(repo):
    repo.living(OLD, name="Old term")
    repo.commit(1)
    repo.delta(OLD)
    renamed = (
        "\n## RENAMED Requirements\n\n- FROM: `### Requirement: Old term`\n"
        "- TO: `### Requirement: Term`\n"
    )
    repo.write(DELTA, (repo.root / DELTA).read_text(encoding="utf-8") + renamed)
    repo.commit(2)
    repo.living(NEW, name="Old term")
    repo.commit(3)
    assert_stops(repo.check())


def test_delta_that_only_took_over_the_new_name_stops(repo):
    repo.delta(OLD)
    repo.commit(2)
    repo.living(NEW, name="Payment term")
    repo.commit(3)
    repo.write(DELTA, "## MODIFIED Requirements\n\n" + block("Payment term", OLD, BANK))
    result = repo.check()
    assert result.returncode == 1
    assert "pay: Payment term" in result.stdout


def test_backticks_that_open_no_fence_hide_nothing(repo):
    first = block("Run", "```make pay``` SHALL run.", "it runs")
    repo.write(SPEC, "## Requirements\n\n" + block("Term", OLD, "named") + "\n" + first)
    repo.commit(1)
    repo.write(DELTA, "## MODIFIED Requirements\n\n" + first + "\n" + block("Term", OLD, BANK))
    repo.commit(2)
    repo.write(SPEC, "## Requirements\n\n" + block("Term", NEW, "named") + "\n" + first)
    repo.commit(3)
    assert_stops(repo.check())


def test_removed_rule_the_delta_only_edited_stops(repo):
    repo.living(OLD + "\nIt SHALL NOT ask twice.")
    repo.commit(1)
    repo.delta(OLD + "\nIt SHALL NOT ever ask twice.")
    repo.commit(2)
    repo.living(OLD)
    repo.commit(3)
    assert_stops(repo.check())


def test_updated_delta_may_share_common_words_with_removed_text(repo):
    late = "\n#### Scenario: Late\n- **WHEN** late\n- **THEN** it reminds\n"
    repo.living(OLD + "\nIt SHALL NOT ask twice.", "it names the term\n" + late)
    repo.commit(1)
    repo.delta(OLD + "\nIt SHALL NOT ask twice.")
    repo.commit(2)
    repo.living(OLD)
    repo.commit(3)
    bank = "\n#### Scenario: Bank\n- **WHEN** paid\n- **THEN** it names the bank\n"
    repo.delta(OLD + "\nIt SHALL name the bank.", "it names the term\n" + bank)
    assert_passes(repo.check())


def test_specification_moved_from_a_folder_git_quotes_stops(repo):
    repo.git("mv", "openspec/specs/pay", "openspec/specs/facturación")
    repo.commit(1)
    repo.delta(OLD)
    repo.commit(2)
    repo.git("mv", "openspec/specs/facturación", "openspec/specs/pay")
    repo.living(NEW)
    repo.commit(3)
    assert_stops(repo.check())


def test_name_the_terminal_cannot_print_is_still_reported(repo, monkeypatch):
    monkeypatch.setenv("PYTHONIOENCODING", "cp1252")
    name = "Term → date"
    repo.living(OLD, name=name)
    repo.commit(1)
    repo.write(DELTA, "## MODIFIED Requirements\n\n" + block(name, OLD, BANK))
    repo.commit(2)
    repo.living(NEW, name=name)
    repo.commit(3)
    result = repo.check()
    assert result.returncode == 1
    assert "pay: Term \\u2192 date" in result.stdout


def test_layout_and_link_depth_are_not_wording(repo):
    repo.delta("The system SHALL ask, see [terms](../../../../../docs/terms.md), in 14 days.")
    repo.commit(2)
    repo.living("The system SHALL ask, see\n[terms](../../../docs/terms.md), in 14 days.")
    repo.commit(3)
    assert_passes(repo.check())


def test_header_in_a_code_fence_is_text(repo):
    fenced = OLD + "\n```\n### Requirement: Example\n```\nIt SHALL NOT ask twice."
    repo.living(fenced)
    repo.commit(1)
    repo.delta(fenced)
    repo.commit(2)
    repo.living(fenced.replace("twice", "again"))
    repo.commit(3)
    assert_stops(repo.check())


def test_unknown_change_cannot_be_checked(repo):
    result = repo.check("third")
    assert result.returncode == 2
    assert "third" in result.stderr


def test_shallow_clone_cannot_be_checked(repo, tmp_path_factory):
    repo.delta(OLD)
    repo.commit(2)
    clone = tmp_path_factory.mktemp("clone") / "r"
    repo.git("clone", "-q", "--depth", "1", f"file://{repo.root}", str(clone))
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "second"], cwd=clone, capture_output=True, text=True
    )
    assert result.returncode == 2
    assert "git fetch --unshallow" in result.stderr
