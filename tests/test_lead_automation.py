"""`skills/epic-delivery/scripts/lead-automation.py` (roadmap-lead D-7, task 7.1; DEC-6, DEC-11, DEC-14).

The renderer prints one `orca automations create` per trigger and runs none. The argv of each command
is pinned whole, in the form spike L-2 (an hourly `--trigger`) and L-3 (a `--precheck`) recorded; L-4
refuted a base filter on `pr_merged`, so the rule carries none.
"""

import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "epic-delivery" / "scripts" / "lead-automation.py"

PROMPT = ("Act as the roadmap lead for meaningfy-ws/skillery (checkout /work/skillery): "
          "follow skills/epic-delivery/references/roadmap-lead.md; unattended run.")
BASE = ["--repo-path", "/work/skillery"]


def render(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)


def commands(out: str) -> list[list[str]]:
    """One argv per line that starts a command; a trailing backslash joins the next line."""
    return [shlex.split(block, posix=True) for block in out.replace("\\\n", " ").strip().split("\n\n")]


def option(argv: list[str], flag: str) -> str:
    return argv[argv.index(flag) + 1]


def precheck(argv: list[str]) -> str:
    return option(argv, "--precheck")


def test_the_two_argvs_are_pinned_whole():
    """Scenario: The renderer prints both triggers (same name stem, prompt and precheck)."""
    res = render(*BASE)
    assert res.returncode == 0, res.stderr
    merged, tick = commands(res.stdout)
    shared_tail = ["--prompt", PROMPT]
    head = ["orca", "automations", "create", "--bot", "skillery-lead", "--agent", "claude",
            "--model", "claude-sonnet-5-5", "--runs-in", "new", "--results-to", "chat"]
    assert merged[: len(head) + 2] == head + ["--name", "Roadmap lead skillery: merge"]
    assert tick[: len(head) + 2] == head + ["--name", "Roadmap lead skillery: tick"]
    assert merged[len(head) + 2 : len(head) + 4] == ["--on", "github.pr_merged in=meaningfy-ws/skillery"]
    assert tick[len(head) + 2 : len(head) + 4] == ["--trigger", "hourly"]
    pre = precheck(merged)
    assert merged[len(head) + 4 :] == ["--precheck", pre, *shared_tail]
    assert tick[len(head) + 4 :] == ["--precheck", pre, *shared_tail]


def test_two_repos_get_distinct_names_and_prompts():
    """S-8: one bot serves several repos; each automation names its repo, so none collides."""
    a = commands(render(*BASE, "--github", "acme/alpha").stdout)
    b = commands(render("--repo-path", "/work/beta", "--github", "acme/beta").stdout)
    for first, second in zip(a, b):
        assert option(first, "--name") != option(second, "--name")
        assert option(first, "--prompt") != option(second, "--prompt")
    assert option(a[0], "--name") == "Roadmap lead alpha: merge"
    assert option(a[1], "--name") == "Roadmap lead alpha: tick"
    assert "acme/alpha" in option(a[0], "--prompt") and "/work/skillery" in option(a[0], "--prompt")


def test_roadmap_cmd_is_rendered_into_the_precheck_only_when_given():
    """S-7: `--roadmap-cmd` reaches the precheck, quoted whole, in both automations."""
    for argv in commands(render(*BASE).stdout):
        assert "--roadmap-cmd" not in precheck(argv)
    for argv in commands(render(*BASE, "--roadmap-cmd", "uvx skillery-roadmap").stdout):
        inner = shlex.split(precheck(argv))[2]
        assert shlex.split(inner)[-2:] == ["--roadmap-cmd", "uvx skillery-roadmap"]


def test_the_merge_rule_has_no_base_filter():
    """Scenario: The base filter depends on L-4 (refuted: the precheck alone guards the base)."""
    merged, _ = commands(render(*BASE).stdout)
    on = option(merged, "--on")
    assert "base=" not in on and "contains=" not in on


def test_the_prompt_names_the_skill_page_and_states_no_branch_rule():
    """Scenario: The prompt text."""
    for argv in commands(render(*BASE).stdout):
        prompt = option(argv, "--prompt")
        assert "roadmap-lead.md" in prompt
        for word in ("prefix", "branch", "worktree", "delete", "queue"):
            assert word not in prompt.lower()


def test_the_precheck_resolves_both_plugins_and_passes_the_caps():
    merged, _ = commands(render(*BASE).stdout)
    pre = precheck(merged)
    assert pre.startswith("sh -c ")
    assert "meaningfy-building" in pre and "meaningfy-core" in pre
    assert "skills/epic-delivery/scripts/lead-precheck.py" in pre
    assert "skills/meaningfy-git-workflow/scripts/worktree_claim.py" in pre
    assert "--repo /work/skillery" in pre
    assert "--max-per-day 3" in pre and "--max-live 2" in pre
    assert "--peek" not in pre  # the automation's precheck counts the attempt (D-4 step 6)


def test_a_missing_plugin_skips_the_run():
    """The precheck exits 1 (a skipped run) when either plugin is not installed."""
    merged, _ = commands(render(*BASE).stdout)
    inner = shlex.split(precheck(merged))[2]
    done = subprocess.run(["sh", "-c", inner], env={"HOME": "/nonexistent", "PATH": "/usr/bin:/bin"})
    assert done.returncode == 1


def test_no_workspace_is_printed_with_a_bot():
    """Orca 1.4.312 refuses `--workspace` with `--bot`; a bot's automation takes the bot's folder."""
    for argv in commands(render(*BASE).stdout):
        assert "--workspace" not in argv


def _plugins(home: Path, body: str) -> None:
    for plugin, rel in (("meaningfy-building", "skills/epic-delivery/scripts/lead-precheck.py"),
                        ("meaningfy-core", "skills/meaningfy-git-workflow/scripts/worktree_claim.py")):
        path = home / ".claude/plugins/cache/meaningfy-skillery" / plugin / "4.2.1" / rel
        path.parent.mkdir(parents=True)
        path.write_text(body)


def _run_precheck(tmp_path: Path, with_venv: bool) -> str:
    home, repo = tmp_path / "home", tmp_path / "repo"
    _plugins(home, "import sys; print('ran')\n")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (bin_dir / "python3").write_text('#!/bin/sh\necho system\n')
    (bin_dir / "python3").chmod(0o755)
    if with_venv:
        venv = repo / ".venv" / "bin"
        venv.mkdir(parents=True)
        (venv / "python").write_text('#!/bin/sh\necho venv\n')
        (venv / "python").chmod(0o755)
    merged, _ = commands(render("--repo-path", str(repo)).stdout)
    inner = shlex.split(precheck(merged))[2]
    env = {"HOME": str(home), "PATH": f"{bin_dir}:/usr/bin:/bin"}
    return subprocess.run(["sh", "-c", inner], env=env, capture_output=True, text=True).stdout.strip()


def test_the_precheck_runs_with_the_repos_own_python(tmp_path):
    """The checkout's `.venv` has the roadmap's dependencies (PyYAML); a bare `python3` may not."""
    assert _run_precheck(tmp_path, with_venv=True) == "venv"


def test_without_a_venv_the_precheck_falls_back_to_python3(tmp_path):
    assert _run_precheck(tmp_path, with_venv=False) == "system"


def test_the_cap_flags_are_carried_into_the_precheck():
    res = render(*BASE, "--max-per-day", "5", "--max-live", "1")
    pre = precheck(commands(res.stdout)[0])
    assert "--max-per-day 5" in pre and "--max-live 1" in pre


def test_the_bot_model_and_github_repository_can_be_set():
    res = render(*BASE, "--bot", "other", "--model", "m-1", "--github", "acme/repo")
    merged, tick = commands(res.stdout)
    assert option(merged, "--bot") == "other" and option(merged, "--model") == "m-1"
    assert option(merged, "--on") == "github.pr_merged in=acme/repo"
    assert option(tick, "--bot") == "other"


def test_a_usage_error_exits_2_with_one_line_and_prints_no_command():
    for args in ([], [*BASE, "--max-live", "0"], [*BASE, "--max-per-day", "x"],
                 ["--repo-path", "relative/path"], [*BASE, "--workspace", "w"]):
        res = render(*args)
        assert res.returncode == 2, args
        assert res.stdout == ""
        assert len(res.stderr.strip().splitlines()) >= 1


def test_it_prints_and_never_runs():
    """The script has no subprocess call: running it changes nothing outside stdout."""
    text = SCRIPT.read_text()
    assert "subprocess" not in text and "os.system" not in text
