"""validate.yml: the advisory nightly run opens or comments on one issue (stage-sessions D-5, DEC-12).

The workflow is parsed as data; no network and no `gh` are involved.
"""

import pathlib

import pytest
import yaml

WORKFLOW = pathlib.Path(__file__).resolve().parent.parent / ".github" / "workflows" / "validate.yml"
TITLE = "nightly validate red"
LABEL = "nightly"


@pytest.fixture(scope="module")
def wf():
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def job(wf):
    return wf["jobs"]["nightly-issue"]


def _script(job):
    return "\n".join(s["run"] for s in job["steps"] if "run" in s)


def test_trigger_has_the_nightly_cron_and_keeps_push_and_pr(wf):
    on = wf.get("on", wf.get(True))  # YAML 1.1 reads a bare `on` as True
    assert on["schedule"] == [{"cron": "0 3 * * *"}]
    assert "push" in on
    assert "pull_request" in on


def test_job_needs_every_validation_job_which_exists(wf, job):
    assert set(job["needs"]) == {"validate", "validate-spine", "prototype-e2e"}
    assert set(job["needs"]) <= set(wf["jobs"])


def test_job_runs_only_on_a_red_scheduled_run(job):
    cond = " ".join(str(job["if"]).split())
    assert "failure()" in cond
    assert "github.event_name == 'schedule'" in cond


def test_issues_write_is_job_level_only(wf, job):
    assert job["permissions"] == {"issues": "write"}
    assert "permissions" not in wf
    declared = {
        name: other["permissions"] for name, other in wf["jobs"].items() if "permissions" in other
    }
    assert declared == {"nightly-issue": {"issues": "write"}, "prototype-e2e": {"contents": "read"}}


def test_script_searches_the_open_labelled_issue_before_creating(job):
    s = _script(job)
    assert TITLE in s
    assert LABEL in s
    assert "gh issue list" in s
    assert "--state open" in s
    assert "--label nightly" in s
    assert "gh issue comment" in s
    assert "gh issue create" in s
    assert s.index("gh issue list") < s.index("gh issue create")
    assert s.index("gh issue list") < s.index("gh issue comment")


def test_create_carries_label_and_title(job):
    s = _script(job)
    create = s[s.index("gh issue create") :]
    assert f"--label {LABEL}" in create
    assert '--title "$title"' in create
    assert f'title="{TITLE}"' in s


def test_existing_jobs_have_no_schedule_condition(wf):
    # a red push build keeps today's behaviour: only the issue job is gated on the schedule
    for name in ("validate", "validate-spine", "prototype-e2e"):
        assert "if" not in wf["jobs"][name]
