"""pr-trace.yml: a pull request into main comes from a release or hotfix branch of this repository."""

import pathlib
import subprocess

import pytest
import yaml

WORKFLOW = pathlib.Path(__file__).resolve().parent.parent / ".github" / "workflows" / "pr-trace.yml"
REPOSITORY = "meaningfy-ws/skillery"


@pytest.fixture(scope="module")
def step():
    steps = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]["pr-trace"]["steps"]
    return next(s for s in steps if s.get("if") == "github.base_ref == 'main'")


def test_the_head_names_its_repository_and_branch(step):
    repo, branch = "github.event.pull_request.head.repo.full_name", "github.head_ref"
    assert step["env"]["HEAD"] == f"${{{{ {repo} }}}}:${{{{ {branch} }}}}"


@pytest.mark.parametrize(
    ("head", "allowed"),
    [
        (f"{REPOSITORY}:release/6.0.1", True),
        (f"{REPOSITORY}:hotfix/6.0.2", True),
        (f"{REPOSITORY}:feature/x", False),
        (f"{REPOSITORY}:develop", False),
        (f"{REPOSITORY}:feature/release/1", False),
        ("someone/skillery:release/6.0.1", False),
    ],
)
def test_only_a_release_or_a_hotfix_goes_into_main(step, head, allowed):
    env = {"HEAD": head, "GITHUB_REPOSITORY": REPOSITORY}
    done = subprocess.run(
        ["bash", "-e", "-c", step["run"]], env=env, capture_output=True, text=True
    )
    assert (done.returncode == 0) is allowed
    assert len(done.stdout.splitlines()) == (0 if allowed else 1)
    assert allowed or "develop" in done.stdout
