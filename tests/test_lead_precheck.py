"""`skills/epic-delivery/scripts/lead-precheck.py` (roadmap-lead D-4, D-5; INV-2, INV-3).

A bare remote, a clone with the real `tools/roadmap`, and a stub `gh` that answers from a state file.
One example per INV-2 path (the precheck prints an item only when its EPIC is free and the caps allow it)
and one per D-5 check (a plan PR is eligible only when every check holds on its fetched head).
"""

import json
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
import stubs
import yaml

from tests.config_resolver import environment

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "epic-delivery" / "scripts" / "lead-precheck.py"
CLAIM = ROOT / "skills" / "meaningfy-git-workflow" / "scripts" / "worktree_claim.py"

GROUPS = [
    {"id": "normal", "title": "Normal", "kind": "epics"},
    {"id": "deferred-epics", "title": "Deferred", "kind": "epics"},
]
GATE = "- run 1, 2026-01-01: 9.5/10 pass\n"
TWO_STAGES = "## 1. Stage 1\n\n- [ ] 1.1 a\n\n## 2. Stage 2\n\n- [ ] 2.1 c\n"
STARTED = "## 1. Stage 1\n\n- [x] 1.1 a\n\n## 2. Stage 2\n\n- [ ] 2.1 c\n"
ANSWERED = "2026-01-01 · closing round · answered · the owner answered\n"

STUB = r"""
import json, os, sys
a = sys.argv[1:]; s = json.load(open(os.environ["GH_STATE"]))
if s.get("gh_fails"): sys.exit(1)
if a[:2] == ["run", "list"]: print(json.dumps(s["runs"])); sys.exit(0)
if a[:2] == ["pr", "list"]: print(json.dumps(s["prs"])); sys.exit(0)
sys.exit(9)
"""


def git(cwd, *args):
    cmd = ["git", "-C", str(cwd), "-c", "user.name=t", "-c", "user.email=t@t", *args]
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.strip()


def write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def note(open_text: str = "none", next_text: str = "task 2.1") -> str:
    return f"# Hand-over\n\n## Done\nx\n\n## Open\n{open_text}\n\n## Next\n{next_text}\n\n## Prompt\np\n"


def epic_files(
    id_: str,
    tasks: str = TWO_STAGES,
    gate: str = GATE,
    decisions: str = ANSWERED,
    note_text: str | None = None,
) -> dict[str, str]:
    base = f"openspec/changes/{id_}"
    files = {
        f"{base}/proposal.md": "# P\n",
        f"{base}/design.md": "# D\n",
        f"{base}/tasks.md": tasks,
        f"{base}/evidence/clarity-gate.md": gate,
        f"{base}/evidence/decisions-log.md": decisions,
    }
    if note_text is not None:
        files[f"{base}/handover.md"] = note_text
    return files


def roadmap(ids: list[str], deferred: tuple[str, ...] = ()) -> str:
    epics = [
        {
            "id": i,
            "summary": "S",
            "starts_after": [],
            "group": "deferred-epics" if i in deferred else "normal",
        }
        for i in ids
    ]
    return yaml.safe_dump(
        {
            "schema": "roadmap/1",
            "groups": GROUPS,
            "initiatives": [{"id": "i", "title": "I", "epics": epics}],
        }
    )


class World:
    def __init__(self, tmp: Path, vendored: bool = True):
        self.tmp = tmp
        self.remote = tmp / "origin.git"
        self.repo = tmp / "repo"
        self.log = tmp / "attempts"
        self.state_file = tmp / "gh.json"
        bin_dir = tmp / "bin"
        bin_dir.mkdir()
        stubs.install(bin_dir, "gh", STUB)
        if not stubs.WINDOWS:  # there the script uses its own interpreter
            (bin_dir / "python3").write_text(
                f'#!/bin/sh\nexec "{sys.executable}" "$@"\n'
            )  # a symlink would lose the venv
            (bin_dir / "python3").chmod(0o755)
        self.env = stubs.env(bin_dir, GH_STATE=str(self.state_file))
        subprocess.run(["git", "init", "-q", "--bare", str(self.remote)], check=True)
        subprocess.run(["git", "init", "-q", "-b", "develop", str(self.repo)], check=True)
        git(self.repo, "remote", "add", "origin", str(self.remote))
        if vendored:
            shutil.copytree(
                ROOT / "tools" / "roadmap",
                self.repo / "tools" / "roadmap",
                ignore=shutil.ignore_patterns("__pycache__"),
            )
            (self.repo / "tools" / "__init__.py").write_text("")
        else:  # S-7: the repo has no roadmap code; the package is installed, as the wheel lays it out
            site = tmp / "site"
            shutil.copytree(
                ROOT / "tools" / "roadmap",
                site / "skillery_roadmap",
                ignore=shutil.ignore_patterns("__pycache__"),
            )
            shutil.copytree(ROOT / "openspec" / "schemas", site / "skillery_roadmap" / "schemas")
            self.env["PYTHONPATH"] = str(site)
        shutil.copytree(ROOT / "openspec" / "schemas", self.repo / "openspec" / "schemas")
        self.set_gh()

    def set_gh(self, runs=(), prs=(), gh_fails=False):
        self.state_file.write_text(
            json.dumps({"runs": list(runs), "prs": list(prs), "gh_fails": gh_fails})
        )

    def base(self, ids: list[str], files: dict[str, str] | None = None, deferred=()):
        write(self.repo, "openspec/roadmap.yaml", roadmap(ids, deferred))
        for rel, text in (files or {}).items():
            write(self.repo, rel, text)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")
        git(self.repo, "push", "-q", "origin", "develop")

    def pull(
        self, n: int, id_: str, files: dict[str, str], ids: list[str] | None = None, deferred=()
    ):
        """Push a PR head `refs/pull/<n>/head`: develop plus `files` and a roadmap listing `ids`."""
        git(self.repo, "checkout", "-q", "-B", f"pr{n}", "develop")
        write(
            self.repo, "openspec/roadmap.yaml", roadmap(ids if ids is not None else [id_], deferred)
        )
        for rel, text in files.items():
            write(self.repo, rel, text)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", f"pr {n}")
        git(self.repo, "push", "-q", "origin", f"HEAD:refs/pull/{n}/head")
        git(self.repo, "checkout", "-q", "develop")

    def worktree(self, id_: str) -> Path:
        path = self.tmp / "wt" / id_
        git(self.repo, "worktree", "add", "-q", "-b", f"feature/{id_}", str(path), "develop")
        return path

    def run(self, *extra: str):
        cmd = [
            sys.executable,
            str(SCRIPT),
            "--repo",
            str(self.repo),
            "--claim-script",
            str(CLAIM),
            "--attempts-log",
            str(self.log),
            *extra,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, env=self.env)
        return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


@pytest.fixture(name="world")
def world_fixture(tmp_path):
    return World(tmp_path)


@dataclass(frozen=True)
class _PrFlags:
    draft: bool = False
    fork: bool = False


def pr(n, id_, body=None, head=None, **flags):
    given = _PrFlags(**flags)
    return {
        "number": n,
        "isDraft": given.draft,
        "isCrossRepository": given.fork,
        "headRefName": head or f"feature/{id_}",
        "body": body if body is not None else f"Plan. openspec/changes/{id_}",
    }


# --- S-7: the roadmap code of a repo that does not carry tools/roadmap ----------------------------


def test_an_installed_roadmap_package_serves_a_repo_without_tools_roadmap(tmp_path):
    world = World(tmp_path, vendored=False)
    world.base(["a"], epic_files("a"))
    code, out, err = world.run("--peek")
    assert (code, out) == (0, "a 1 1.1 ready"), err


def test_roadmap_cmd_replaces_the_default_command(tmp_path):
    world = World(tmp_path, vendored=False)
    world.base(["a"], epic_files("a"))
    cmd = f"{sys.executable} -m skillery_roadmap"
    assert world.run("--peek", "--roadmap-cmd", cmd)[:2] == (0, "a 1 1.1 ready")
    code, out, err = world.run("--peek", "--roadmap-cmd", "/nonexistent-roadmap")
    assert (code, out) == (2, "")
    assert err.startswith("lead-precheck:")


# --- INV-2: the base, the caps and the live set -------------------------------------------------


def test_a_ready_item_is_printed_and_logged(world):
    world.base(["a"], epic_files("a"))
    code, out, err = world.run()
    assert (code, out) == (0, "a 1 1.1 ready"), err
    assert " a 1 1.1 ready" in world.log.read_text()


def test_peek_prints_and_logs_nothing(world):
    world.base(["a"], epic_files("a"))
    assert world.run("--peek")[:2] == (0, "a 1 1.1 ready")
    assert not world.log.exists()


@pytest.mark.parametrize(
    "runs,red",
    [
        ([{"conclusion": "failure"}], True),
        ([{"conclusion": "timed_out"}], True),
        ([{"conclusion": ""}], False),
        ([], False),
        ([{"conclusion": "success"}], False),
    ],
)
def test_only_a_failed_base_run_is_red(world, runs, red):
    world.base(["a"], epic_files("a"))
    world.set_gh(runs=runs)
    code, out, _ = world.run()
    assert (code, out) == ((1, "base head is red") if red else (0, "a 1 1.1 ready"))


def test_the_daily_cap_counts_todays_lines_of_this_repo(world):
    world.base(["a"], epic_files("a"))
    today = datetime.now(timezone.utc)
    yesterday = (today - timedelta(days=1)).strftime("%Y-%m-%dT12:00:00Z")
    lines = [f"{yesterday} {world.repo} x"] * 5 + [f"{today:%Y-%m-%dT00:00:00Z} /other/repo x"] * 5
    lines += [f"{today:%Y-%m-%dT00:00:01Z} {world.repo} x"] * 2
    world.log.write_text("\n".join(lines) + "\n")
    assert world.run()[0] == 0  # two today: under the cap of 3
    assert world.run()[0] == 1  # three today now
    assert world.run("--max-per-day", "10")[0] == 0


def test_an_open_pr_naming_the_change_makes_it_live(world):
    world.base(["a", "b"], {**epic_files("a"), **epic_files("b")})
    world.set_gh(prs=[pr(7, "a", head="feature/a-stage-1", body="Stage 1 of openspec/changes/a")])
    assert world.run("--peek")[:2] == (0, "b 1 1.1 ready")


def test_a_dirty_worktree_makes_the_change_live(world):
    world.base(["a", "b"], {**epic_files("a"), **epic_files("b")})
    (world.worktree("a") / "scratch.txt").write_text("x")
    assert world.run("--peek")[:2] == (0, "b 1 1.1 ready")


def test_a_live_claim_makes_the_change_live_and_a_released_one_does_not(world):
    world.base(["a", "b"], {**epic_files("a"), **epic_files("b")})
    wt = world.worktree("a")
    subprocess.run(
        [sys.executable, str(CLAIM), "--worktree", str(wt), "take", "stage"],
        check=True,
        capture_output=True,
    )
    assert world.run("--peek")[:2] == (0, "b 1 1.1 ready")
    subprocess.run(
        [sys.executable, str(CLAIM), "--worktree", str(wt), "release", "--force"],
        check=True,
        capture_output=True,
    )
    assert world.run("--peek")[:2] == (0, "a 1 1.1 ready")


@pytest.mark.skipif(not Path("/proc/self/environ").exists(), reason="reads /proc")
def test_a_handed_off_claim_stays_live_while_a_worker_runs_there(world, tmp_path):
    """#741: the lead that took the claim has ended its turn; its worker still runs in the worktree."""
    world.base(["a", "b"], {**epic_files("a"), **epic_files("b")})
    wt = world.worktree("a")
    lead = subprocess.Popen([sys.executable, "-c", "pass"])
    lead.wait()
    subprocess.run(
        [sys.executable, str(CLAIM), "--worktree", str(wt), "take", "stage"],
        check=True,
        capture_output=True,
        env={**environment(), "WORKTREE_CLAIM_PID": str(lead.pid)},
    )
    assert world.run("--peek")[:2] == (0, "a 1 1.1 ready")
    (tmp_path / "claude").symlink_to(Path(sys.executable).resolve())
    with subprocess.Popen(
        [str(tmp_path / "claude"), "-c", "print(flush=True); import time; time.sleep(120)"],
        cwd=wt,
        stdout=subprocess.PIPE,
    ) as worker:
        worker.stdout.readline()
        try:
            assert world.run("--peek")[:2] == (0, "b 1 1.1 ready")
        finally:
            worker.kill()


@pytest.mark.skipif(stubs.WINDOWS, reason="Windows always asks the claim script")
def test_an_older_claim_script_keeps_the_pid_check(tmp_path):
    """The claim script comes from another plugin, whose version may be behind."""
    old = tmp_path / "worktree_claim.py"
    old.write_text("class Claim: pass\n")
    dead = subprocess.Popen([sys.executable, "-c", "pass"])
    dead.wait()
    claim = {
        "kind": "stage",
        "holder": "h",
        "pid": dead.pid,
        "host": os.uname().nodename,
        "time": 0.0,
        "task": None,
    }
    assert not load_precheck().claim_is_live(claim, str(old), str(tmp_path))


def test_an_open_question_on_the_base_note_makes_the_change_live(world):
    files = {**epic_files("a", STARTED, note_text=note("Which option?")), **epic_files("b")}
    world.base(["a", "b"], files)
    assert world.run("--peek")[:2] == (0, "b 1 1.1 ready")


def held_note(hold: str = "- other archived (DEC-4)") -> str:
    return note().replace("## Next\n", f"## Held until\n{hold}\n\n## Next\n")


def test_a_hold_keeps_the_next_stage_back_until_the_change_is_archived(world):
    """#971: the hold needs nobody and lifts by itself."""
    world.base(
        ["a", "other"], {**epic_files("a", STARTED, note_text=held_note()), **epic_files("other")}
    )
    world.set_gh(prs=[pr(7, "other", head="feature/other-stage-1")])
    assert world.run() == (1, "", "a live: delivering, held\nother live: pr")
    world.set_gh()
    git(world.repo, "rm", "-rq", "openspec/changes/other")
    world.base(["a"], {"openspec/changes/archive/2026-01-02-other/proposal.md": "# P\n"})
    assert world.run("--peek")[:2] == (0, "a 2 2.1 next")


@pytest.mark.parametrize(
    "hold", ["- Waits for a to be archived", "- no-such-change archived", "- a archived"]
)
def test_a_hold_that_could_never_end_is_raised_to_a_person(world, hold):
    world.base(["a"], epic_files("a", STARTED, note_text=held_note(hold)))
    assert world.run()[:2] == (0, "a blocked delivering,open blocked")


@pytest.mark.parametrize("heading", ["## Held Until", "## Held until:"])
def test_a_misspelt_heading_still_holds(world, heading):
    text = held_note().replace("## Held until", heading)
    world.base(["a", "other"], {**epic_files("a", STARTED, note_text=text), **epic_files("other")})
    assert world.run("--peek")[:2] == (0, "other 1 1.1 ready")


def test_a_held_epic_does_not_fill_the_live_cap(world):
    """The change it waits for must be able to start, also at --max-live 1."""
    world.base(
        ["a", "other"], {**epic_files("a", STARTED, note_text=held_note()), **epic_files("other")}
    )
    assert world.run("--peek", "--max-live", "1")[:2] == (0, "other 1 1.1 ready")


def test_a_delivering_epic_with_nothing_else_live_is_next(world):
    world.base(["a"], epic_files("a", STARTED, note_text=note()))
    assert world.run("--peek")[:2] == (0, "a 2 2.1 next")


def test_a_delivering_epic_with_an_open_pr_is_not_next(world):
    world.base(["a"], epic_files("a", STARTED, note_text=note()))
    world.set_gh(prs=[pr(7, "a", head="feature/a-stage-2")])
    assert world.run("--peek")[0] == 1


def test_two_open_stage_one_prs_hold_a_third_ready_epic_back_at_max_live_two(world):
    files = {**epic_files("a"), **epic_files("b"), **epic_files("c")}
    world.base(["a", "b", "c"], files)
    world.set_gh(prs=[pr(7, "a", head="feature/a-stage-1"), pr(8, "b", head="feature/b-stage-1")])
    assert world.run("--peek", "--max-live", "2")[0] == 1
    assert world.run("--peek", "--max-live", "3")[:2] == (0, "c 1 1.1 ready")


def test_an_epic_waiting_only_on_the_owner_does_not_fill_the_live_cap(world):
    """Tick run 79, 2026-12-20: an EPIC parked under ## Open held every ready EPIC back at --max-live 1."""
    files = {**epic_files("a", STARTED, note_text=note("Which option?")), **epic_files("b")}
    world.base(["a", "b"], files)
    assert world.run("--peek", "--max-live", "1")[:2] == (0, "b 1 1.1 ready")


def test_an_epic_waiting_on_the_owner_with_an_open_pr_still_fills_the_live_cap(world):
    files = {**epic_files("a", STARTED, note_text=note("Which option?")), **epic_files("b")}
    world.base(["a", "b"], files)
    world.set_gh(prs=[pr(7, "a", head="feature/a-stage-2")])
    code, out, err = world.run("--peek", "--max-live", "1")
    assert (code, out, err) == (
        1,
        "",
        "a live: delivering, open, pr\nb held: live cap 1 full: a (delivering, open, pr)",
    )


def test_a_pr_of_a_change_not_on_the_roadmap_does_not_fill_the_live_cap(world):
    """Tick run 88, 2026-12-20: a draft PR naming an unlisted change held every ready EPIC back."""
    world.base(["b"], epic_files("b"))  # x lives only on its PR branch
    world.set_gh(prs=[pr(9, "x", draft=True, body="Shaping. openspec/changes/x")])
    assert world.run("--peek", "--max-live", "1")[:2] == (0, "b 1 1.1 ready")


DELIVERED = "## 1. Stage 1\n\n- [x] 1.1 a\n\n## 2. Stage 2\n\n- [x] 2.1 c\n"


def test_a_delivered_epic_is_closed_until_its_close_pr_or_an_open_question_holds_it(world):
    """#750: the close item does not repeat while the close PR is open or the owner is asked."""
    world.base(
        ["a", "b"],
        {
            **epic_files("a", DELIVERED, note_text=note(next_text="The archive follows.")),
            **epic_files("b"),
        },
    )
    assert world.run("--peek")[:2] == (0, "a close - close")
    world.set_gh(prs=[pr(7, "a", head="feature/a-close", body="Close. openspec/changes/a")])
    assert world.run("--peek")[:2] == (0, "b 1 1.1 ready")


def test_a_delivered_epic_stopped_for_the_owner_is_not_offered(world):
    files = {
        **epic_files("a", DELIVERED, note_text=note("Run the trial first?", "The archive.")),
        **epic_files("b"),
    }
    world.base(["a", "b"], files)
    assert world.run("--peek", "--max-live", "1")[:2] == (0, "b 1 1.1 ready")


def test_an_unreadable_base_roadmap_exits_two(world):
    world.base(["a"], epic_files("a"))
    write(world.repo, "openspec/roadmap.yaml", "schema: roadmap/1\ninitiatives: [unclosed\n")
    git(world.repo, "commit", "-qam", "break")
    git(world.repo, "push", "-q", "origin", "develop")
    code, out, err = world.run("--peek")
    assert (code, out) == (2, "")
    assert err.startswith("lead-precheck:")


def test_a_full_live_cap_names_what_holds_it(world):
    world.base(["a", "b"], {**epic_files("a"), **epic_files("b")})
    world.set_gh(prs=[pr(7, "a", head="feature/a-stage-1")])
    code, out, err = world.run("--peek", "--max-live", "1")
    assert (code, out, err) == (1, "", "a live: pr\nb held: live cap 1 full: a (pr)")


def test_nothing_startable_exits_one_and_logs_nothing(world):
    world.base(["a"], {})
    assert world.run()[0] == 1
    assert not world.log.exists()


@pytest.mark.parametrize("what", ["gh", "git", "next"])
def test_a_failing_tool_exits_two_with_one_line(world, what):
    world.base(["a"], epic_files("a"))
    if what == "gh":
        world.set_gh(gh_fails=True)
    elif what == "git":
        git(world.repo, "remote", "set-url", "origin", str(world.tmp / "missing.git"))
    else:
        write(world.repo, "openspec/roadmap.yaml", "initiatives: [broken")
        git(world.repo, "commit", "-qam", "break")
        git(world.repo, "push", "-q", "origin", "develop")
    code, out, err = world.run()
    assert (code, out) == (2, "")
    assert err.startswith("lead-precheck:")
    assert len(err.splitlines()) == 1


def test_a_bad_claim_script_exits_two(world):
    world.base(["a"], epic_files("a"))
    world.worktree("a")
    cmd = [
        sys.executable,
        str(SCRIPT),
        "--repo",
        str(world.repo),
        "--claim-script",
        "/nonexistent.py",
        "--attempts-log",
        str(world.log),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, env=world.env)
    assert proc.returncode == 2
    assert proc.stderr.startswith("lead-precheck:")


def test_a_pruned_worktree_does_not_stop_the_precheck(world):
    world.base(["a"], epic_files("a"))
    wt = world.worktree("a")
    shutil.rmtree(wt)
    assert world.run("--peek")[:2] == (0, "a 1 1.1 ready")


def test_the_roadmap_code_comes_from_the_base_not_the_checkout(world):
    """A checkout left behind (here: no roadmap code at all) still reads the base's roadmap code."""
    world.base(["a"], epic_files("a"))
    shutil.rmtree(world.repo / "tools" / "roadmap")
    (world.repo / "tools" / "roadmap" / "__pycache__").mkdir(parents=True)
    code, out, err = world.run("--peek")
    assert (code, out) == (0, "a 1 1.1 ready"), err


def test_the_precheck_writes_nothing_to_the_repo(world):
    world.base(["a"], epic_files("a"))
    before = git(world.repo, "status", "--porcelain", "--ignored")
    world.run()
    assert git(world.repo, "status", "--porcelain", "--ignored") == before


# --- INV-3: one example per D-5 check, each read on the fetched PR head --------------------------


def plan_files(id_="p", **kw):
    return epic_files(id_, **kw)


def test_an_eligible_plan_pr_is_printed_before_a_ready_item(world):
    world.base(["a"], epic_files("a"))
    world.pull(5, "p", plan_files(), ids=["a", "p"])
    world.set_gh(prs=[pr(5, "p")])
    assert world.run("--peek")[:2] == (0, "p plan 5 plan")


def test_a_plan_pr_gated_by_its_gap_check_is_eligible(world):
    gate = "- run 1, 2026-01-01, 8.7/10, fail\n- run 1, 2026-01-01, gap check of 8.7/10: 4 of 4 gaps closed, pass\n"
    world.base(["a"], {})
    world.pull(5, "p", plan_files(gate=gate), ids=["a", "p"])
    world.set_gh(prs=[pr(5, "p")])
    assert world.run("--peek")[:2] == (0, "p plan 5 plan")


def test_a_plan_pr_is_not_counted_by_max_live(world):
    world.base(["a"], epic_files("a"))
    world.pull(5, "p", plan_files(), ids=["a", "p"])
    world.set_gh(
        prs=[pr(5, "p"), pr(6, "a", head="feature/a-stage-1"), pr(7, "q", head="feature/q-stage-1")]
    )
    assert world.run("--peek", "--max-live", "1")[:2] == (0, "p plan 5 plan")


@pytest.mark.parametrize(
    "name,kw,files",
    [
        ("draft", dict(draft=True), {}),
        ("from a fork", dict(fork=True), {}),
        ("head is not feature/<id>", dict(head="fix/p"), {}),
        ("head names another change", dict(head="feature/other"), {}),
        ("body does not name the change", dict(body="Plan"), {}),
        ("body names a prefix only", dict(body="openspec/changes/pp"), {}),
        ("no design", {}, {"drop": "design.md"}),
        ("no tasks", {}, {"drop": "tasks.md"}),
        ("gate fails", {}, {"gate": "- run 1, 2026-01-01: 6.0/10 fail\n"}),
        (
            "gap check fails",
            {},
            {
                "gate": "- run 1, 2026-01-01, 8.7/10, fail\n"
                "- run 1, 2026-01-01, gap check of 8.7/10: 3 of 4 gaps closed, fail\n"
            },
        ),
        ("no gate log", {}, {"drop": "evidence/clarity-gate.md"}),
        ("no decisions log", {}, {"drop": "evidence/decisions-log.md"}),
        ("closing round not answered", {}, {"decisions": "2026-01-01 · D-1 · x\n"}),
        ("a task is ticked (a stage PR)", {}, {"tasks": STARTED}),
        ("not listed in the head yaml", {}, {"ids": ["a"]}),
        ("listed as deferred", {}, {"deferred": ("p",)}),
    ],
)
def test_a_plan_pr_failing_one_check_is_not_eligible(world, name, kw, files):
    world.base(["a"], {})
    options = {k: v for k, v in files.items() if k in ("gate", "decisions", "tasks")}
    built = plan_files(**options)
    if "drop" in files:
        built.pop(f"openspec/changes/p/{files['drop']}")
    world.pull(5, "p", built, ids=files.get("ids", ["a", "p"]), deferred=files.get("deferred", ()))
    world.set_gh(prs=[pr(5, "p", **kw)])
    assert world.run("--peek")[0] == 1, name


def test_the_check_reads_the_fetched_head_not_the_base(world):
    """The base holds an unanswered log; only the PR head has the answer, so a base read would refuse."""
    world.base(["a"], {})
    world.pull(5, "p", plan_files(decisions=ANSWERED))
    world.set_gh(prs=[pr(5, "p")])
    assert world.run("--peek")[:2] == (0, "p plan 5 plan")


def test_two_plan_prs_one_eligible_prints_the_eligible_one(world):
    world.base(["a"], {})
    world.pull(5, "p", plan_files("p", decisions="nothing\n"), ids=["p", "q"])
    world.pull(6, "q", plan_files("q"), ids=["p", "q"])
    world.set_gh(prs=[pr(5, "p"), pr(6, "q")])
    assert world.run("--peek")[:2] == (0, "q plan 6 plan")


def test_a_plan_pr_with_a_live_claim_is_skipped(world):
    world.base(["a"], {})
    world.pull(5, "p", plan_files())
    wt = world.worktree("p")
    subprocess.run(
        [sys.executable, str(CLAIM), "--worktree", str(wt), "take", "plan"],
        check=True,
        capture_output=True,
    )
    world.set_gh(prs=[pr(5, "p")])
    assert world.run("--peek")[0] == 1


def test_a_stall_names_each_blocked_epic_and_its_live_reason_on_stderr(world):
    world.base(["a"], epic_files("a", STARTED, note_text=note("Which option?")))
    code, out, err = world.run("--peek")
    assert (code, out) == (1, "")
    assert "a live: delivering, open" in err.splitlines()


# --- #708: a stall that needs a person starts a session, once a day per EPIC ---------------------


def test_a_dirty_worktree_nobody_claims_is_printed_as_blocked_once_a_day(world):
    world.base(["a"], epic_files("a", STARTED, note_text=note()))
    (world.worktree("a") / "scratch.txt").write_text("x")
    line = "a blocked delivering,dirty blocked"
    assert world.run()[:2] == (0, line)
    assert world.run("--peek")[:2] == (0, line)  # the session that run started reads the same item
    assert world.run() == (1, "", "a live: delivering, dirty")
    yesterday = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%dT12:00:00Z")
    world.log.write_text(f"{yesterday} {world.repo} {line}\n")
    assert world.run()[:2] == (0, line)


def test_two_blocked_epics_are_printed_one_per_run_and_peek_follows(world):
    world.base(
        ["a", "b"],
        {
            **epic_files("a", STARTED, note_text=note("Which?")),
            **epic_files("b", STARTED, note_text=note("Who?")),
        },
    )
    for id_ in ("a", "b"):
        line = f"{id_} blocked delivering,open blocked"
        assert world.run()[:2] == (0, line)
        assert world.run("--peek")[:2] == (0, line)
    assert world.run()[0] == 1


def test_a_claimed_dirty_worktree_needs_nobody(world):
    world.base(["a"], epic_files("a", STARTED, note_text=note()))
    wt = world.worktree("a")
    subprocess.run(
        [sys.executable, str(CLAIM), "--worktree", str(wt), "take", "stage"],
        check=True,
        capture_output=True,
    )
    (wt / "scratch.txt").write_text("x")
    assert world.run() == (1, "", "a live: claim, delivering, dirty")


def test_a_peek_after_another_item_does_not_tell_a_blocked_epic_again(world):
    world.base(["a"], epic_files("a", STARTED, note_text=note("Which?")))
    assert world.run()[0] == 0
    with open(world.log, "a") as fh:
        fh.write(f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ} {world.repo} b 1 1.1 ready\n")
    assert world.run("--peek")[:2] == (1, "")


def test_a_blocked_epic_whose_next_names_no_task_is_printed(world):
    world.base(["a"], epic_files("a", STARTED, note_text=note("Which?", "Answer the question.")))
    assert world.run()[:2] == (0, "a blocked delivering,open blocked")


def test_the_daily_cap_holds_an_item_back_but_not_a_blocked_epic(world):
    world.base(
        ["a", "b"], {**epic_files("a", STARTED, note_text=note("Which?")), **epic_files("b")}
    )
    assert world.run("--max-per-day", "1")[:2] == (0, "b 1 1.1 ready")
    assert world.run("--max-per-day", "1")[:2] == (1, "")  # b could still start: no stall
    world.set_gh(prs=[pr(7, "b", head="feature/b-stage-1")])
    assert world.run("--max-per-day", "1")[:2] == (0, "a blocked delivering,open blocked")


def test_a_blocked_line_does_not_use_up_the_daily_cap(world):
    world.base(
        ["a", "b"], {**epic_files("a", STARTED, note_text=note("Which?")), **epic_files("b")}
    )
    world.set_gh(prs=[pr(7, "b", head="feature/b-stage-1")])
    assert world.run("--max-per-day", "1")[:2] == (0, "a blocked delivering,open blocked")
    world.set_gh()
    assert world.run("--max-per-day", "1")[:2] == (0, "b 1 1.1 ready")


# --- the daily cap and the session a counted start began -----------------------------------------


@pytest.mark.parametrize("cap", ["1", "2", "3", "4"])
def test_the_session_of_every_permitted_start_finds_its_item(world, cap):
    world.base(["a", "b"], {**epic_files("a"), **epic_files("b")})
    for _ in range(int(cap)):
        assert world.run("--max-per-day", cap)[:2] == (0, "a 1 1.1 ready")
        assert world.run("--peek", "--max-per-day", cap)[:2] == (0, "a 1 1.1 ready")
        assert world.run("--peek")[:2] == (0, "a 1 1.1 ready")  # a session is not told the cap
    assert world.run("--max-per-day", cap) == (1, "", "")
    assert len(world.log.read_text().splitlines()) == int(cap)


@pytest.mark.parametrize("plan", [False, True])
def test_the_last_start_keeps_its_item_when_another_goes_first_before_its_session_looks(
    world, plan
):
    world.base(["a", "b"], {**epic_files("a"), **epic_files("b")})
    world.set_gh(prs=[pr(7, "a", head="feature/a-stage-1")])
    assert world.run("--max-per-day", "1")[:2] == (0, "b 1 1.1 ready")
    if plan:
        world.pull(5, "p", epic_files("p"))
    world.set_gh(prs=[pr(5, "p")] if plan else [])
    assert world.run("--peek")[:2] == (0, "p plan 5 plan" if plan else "a 1 1.1 ready")
    assert world.run("--peek", "--max-per-day", "1")[:2] == (0, "b 1 1.1 ready")


def test_a_session_nobody_counted_gets_no_new_item_once_the_cap_is_reached(world):
    world.base(["a", "b"], {**epic_files("a"), **epic_files("b")})
    assert world.run("--peek", "--max-per-day", "1")[:2] == (0, "a 1 1.1 ready")  # under the cap
    assert world.run("--max-per-day", "1")[:2] == (0, "a 1 1.1 ready")
    world.set_gh(prs=[pr(7, "a", head="feature/a-stage-1")])  # the last start is at work on it
    assert world.run("--peek", "--max-per-day", "1") == (1, "", "a live: pr")


def test_a_blocked_line_after_the_last_start_gives_its_session_no_item(world):
    world.base(["a"], epic_files("a"))
    assert world.run("--max-per-day", "1")[:2] == (0, "a 1 1.1 ready")
    with open(world.log, "a") as fh:
        now = datetime.now(timezone.utc)
        fh.write(f"{now:%Y-%m-%dT%H:%M:%SZ} {world.repo} c blocked open blocked\n")
    assert world.run("--peek", "--max-per-day", "1") == (1, "", "")


def test_two_starts_at_the_same_moment_do_not_share_the_last_place(tmp_path):
    """Both read the log under the cap, so the place is given under the log's lock."""
    pc = load_precheck()
    log = tmp_path / "attempts"
    assert pc.append_attempt(log, tmp_path, "a 1 1.1 ready", 1)
    assert not pc.append_attempt(log, tmp_path, "b 1 1.1 ready", 1)
    assert pc.append_attempt(log, tmp_path, "c blocked open blocked", 1)  # outside the cap
    assert pc.attempts_today(log, tmp_path, "") == ["a 1 1.1 ready", "c blocked open blocked"]


def test_the_start_that_lost_the_last_place_prints_nothing(tmp_path, monkeypatch, capsys):
    pc = load_precheck()
    log = tmp_path / "attempts"

    def choose(*_):  # another start takes the place while this one, which has read the log, chooses
        assert pc.append_attempt(log, tmp_path.resolve(), "a 1 1.1 ready", 1)
        return "b 1 1.1 ready"

    monkeypatch.setattr(pc, "base_is_red", lambda *_: False)
    monkeypatch.setattr(pc, "choose", choose)
    argv = ["--repo", str(tmp_path), "--claim-script", "x", "--attempts-log", str(log)]
    assert pc.main([*argv, "--max-per-day", "1"]) == 1
    assert capsys.readouterr().out == ""
    assert len(log.read_text().splitlines()) == 1


# --- #747: a started EPIC is finished first ------------------------------------------------------


def test_the_epic_whose_stage_merged_last_goes_first(world):
    ids = ["a", "b", "c"]
    world.base(
        ids, {k: v for i in ids for k, v in epic_files(i, STARTED, note_text=note()).items()}
    )
    for id_ in ("c", "b"):  # c's hand-over is written first and merged last: the merge decides
        git(world.repo, "checkout", "-q", "-b", f"stage-{id_}", "develop")
        write(world.repo, f"openspec/changes/{id_}/handover.md", note() + "stage merged\n")
        git(world.repo, "commit", "-qam", "stage")
    git(world.repo, "checkout", "-q", "develop")
    for id_ in ("b", "c"):
        git(world.repo, "merge", "-q", "--no-ff", "-m", f"merge {id_}", f"stage-{id_}")
    git(world.repo, "push", "-q", "origin", "develop")
    assert world.run("--peek")[:2] == (0, "c 2 2.1 next")
    world.set_gh(
        prs=[pr(7, "c", head="feature/c-stage-2")]
    )  # c is in flight: another started EPIC runs beside it
    assert world.run("--peek")[:2] == (0, "b 2 2.1 next")


def test_a_ready_epic_with_a_newer_note_waits_behind_a_started_one(world):
    world.base(["a", "b"], epic_files("b", STARTED, note_text=note()))
    world.base(["a", "b"], epic_files("a", note_text=note(next_text="Stage 1.")))
    assert world.run("--peek")[:2] == (0, "b 2 2.1 next")


# --- #725: an EPIC's progress is read from its pushed feature branch -----------------------------

TASKS, NOTE = "openspec/changes/a/tasks.md", "openspec/changes/a/handover.md"


def tasks_at(done: int) -> str:
    """Two stages of tasks 1.1, 1.2 and 2.1, the first `done` of them ticked."""
    boxes = ["x" if n < done else " " for n in range(3)]
    return "## 1. Stage 1\n\n- [{}] 1.1 a\n- [{}] 1.2 b\n\n## 2. Stage 2\n\n- [{}] 2.1 c\n".format(
        *boxes
    )


def push(world, branch: str, files: dict[str, str], day: int) -> None:
    """Commit `files` on `branch` (off develop when new) on that day of 2030, and push it."""
    exists = git(world.repo, "branch", "--list", branch)
    git(world.repo, "checkout", "-q", *([branch] if exists else ["-b", branch, "develop"]))
    for rel, text in files.items():
        write(world.repo, rel, text)
    git(world.repo, "add", "-A")
    subprocess.run(
        [
            "git",
            "-C",
            str(world.repo),
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@t",
            "commit",
            "-qm",
            "x",
        ],
        check=True,
        env={**environment(), "GIT_COMMITTER_DATE": f"2030-01-{day:02}T00:00:00Z"},
    )
    git(world.repo, "push", "-q", "origin", branch)
    git(world.repo, "checkout", "-q", "develop")


def test_the_next_task_is_the_one_open_on_the_feature_branch(world):
    world.base(["a"], epic_files("a", tasks_at(0)))
    push(world, "feature/a", {TASKS: tasks_at(1)}, 1)
    git(world.repo, "branch", "-qD", "feature/a")  # the pushed branch is read, not a local one
    assert world.run("--peek")[:2] == (0, "a 1 1.2 next")


def test_an_epic_started_on_its_branch_goes_first_and_fills_the_live_cap(world):
    world.base(["a", "b"], {**epic_files("a"), **epic_files("b")})
    push(world, "feature/b", {"openspec/changes/b/tasks.md": STARTED}, 1)
    assert world.run("--peek", "--max-live", "1")[:2] == (0, "b 2 2.1 next")
    world.set_gh(prs=[pr(7, "b", head="feature/b-stage-1")])
    code, out, err = world.run("--peek", "--max-live", "1")
    assert (code, out) == (1, "")
    assert "a held: live cap 1 full: b (delivering, pr)" in err


def test_a_question_open_on_the_feature_branch_blocks_the_epic(world):
    world.base(["a"], epic_files("a", tasks_at(0)))
    push(world, "feature/a", {TASKS: tasks_at(1), NOTE: note("Which option?", "task 1.2")}, 1)
    assert world.run()[:2] == (0, "a blocked delivering,open blocked")


def test_a_feature_branch_without_progress_changes_nothing(world):
    """The branch that a merged plan PR leaves behind."""
    world.base(["a"], epic_files("a", tasks_at(0)))
    push(world, "feature/a", {"x.txt": "x"}, 1)
    assert world.run("--peek")[:2] == (0, "a 1 1.1 ready")


def test_a_branch_left_behind_by_a_squash_merge_adds_nothing_and_its_next_work_counts(world):
    world.base(["a"], epic_files("a", tasks_at(0)))
    push(world, "feature/a", {TASKS: tasks_at(1), NOTE: note(next_text="task 1.2")}, 1)
    push(world, "develop", {TASKS: tasks_at(1), NOTE: note(next_text="task 1.2") + "merged\n"}, 2)
    assert world.run("--peek")[:2] == (0, "a 1 1.2 next")
    push(world, "feature/a", {TASKS: tasks_at(2), NOTE: note()}, 3)
    assert world.run("--peek")[:2] == (0, "a 2 2.1 next")


def test_a_later_base_edit_does_not_hide_the_ticks_of_the_branch(world):
    world.base(["a"], epic_files("a", tasks_at(0)))
    push(world, "feature/a", {TASKS: tasks_at(1)}, 1)
    push(world, "develop", {TASKS: tasks_at(0).replace("1.2 b", "1.2 b, reworded")}, 2)
    assert world.run("--peek")[:2] == (0, "a 1 1.2 next")


def test_a_stage_reverted_on_the_base_is_open_again(world):
    world.base(["a"], epic_files("a", tasks_at(0)))
    push(world, "feature/a", {TASKS: tasks_at(2), NOTE: note()}, 1)
    push(world, "develop", {TASKS: tasks_at(2), NOTE: note()}, 2)
    (world.repo / NOTE).unlink()
    push(world, "develop", {TASKS: tasks_at(0)}, 3)
    assert world.run("--peek")[:2] == (0, "a 1 1.1 ready")


def test_a_stage_merged_with_a_merge_commit_and_reverted_is_open_again(world):
    world.base(["a"], epic_files("a", tasks_at(0)))
    push(world, "feature/a", {TASKS: tasks_at(2)}, 1)
    git(world.repo, "merge", "-q", "--no-ff", "-m", "stage 1", "feature/a")
    push(world, "develop", {TASKS: tasks_at(0)}, 2)
    assert world.run("--peek")[:2] == (0, "a 1 1.1 ready")


def test_a_task_done_in_the_middle_of_a_stage_gives_the_next_open_one(world):
    """The note is written at the end of a stage, so it still names the finished task."""
    world.base(["a"], epic_files("a", tasks_at(0), note_text=note(next_text="task 1.1")))
    push(world, "feature/a", {TASKS: tasks_at(1)}, 1)
    assert world.run("--peek")[:2] == (0, "a 1 1.2 next")


def test_a_build_finished_on_one_branch_does_not_drop_the_open_task_of_another(world):
    """`c` is ready and listed first: the started EPIC still goes first. A Roadmap line is no task."""
    world.base(
        ["c", "a", "b"],
        {
            **epic_files("c"),
            **epic_files("a", tasks_at(0), note_text=note(next_text="the rest of stage 1")),
            **epic_files("b", tasks_at(1), note_text=note(next_text="task 1.2")),
        },
    )
    push(world, "feature/a", {TASKS: "## Roadmap\n\n- [ ] 1.1 -> 1.2\n\n" + tasks_at(1)}, 1)
    push(world, "feature/b", {"openspec/changes/b/tasks.md": tasks_at(3)}, 1)
    world.set_gh(prs=[pr(7, "b", head="feature/b-stage-2")])
    assert world.run("--peek")[:2] == (0, "a 1 1.2 next")


def test_a_build_finished_only_on_the_branch_is_not_closed(world):
    """Its last stage has not merged: the lead gets the base's open task, never the acceptance or silence."""
    world.base(["a"], epic_files("a", tasks_at(1), note_text=note(next_text="task 1.2")))
    push(world, "feature/a", {TASKS: tasks_at(3), NOTE: note(next_text="The archive follows.")}, 1)
    assert world.run("--peek")[:2] == (0, "a 1 1.2 next")


def test_an_unreadable_file_on_one_branch_does_not_stop_another_epic(world):
    world.base(["a", "b"], {**epic_files("a", tasks_at(0)), **epic_files("b")})
    git(world.repo, "checkout", "-q", "-b", "feature/a", "develop")
    (world.repo / NOTE).write_bytes(b"\xff\n")
    git(world.repo, "add", "-A")
    git(world.repo, "commit", "-qm", "bytes")
    git(world.repo, "push", "-q", "origin", "feature/a")
    git(world.repo, "checkout", "-q", "develop")
    push(world, "feature/b", {"openspec/changes/b/tasks.md": STARTED}, 1)
    assert world.run("--peek")[:2] == (0, "b 2 2.1 next")


def test_a_feature_branch_of_unrelated_history_is_not_read(world):
    world.base(["a"], epic_files("a", tasks_at(0)))
    git(world.repo, "checkout", "-q", "--orphan", "other")
    write(world.repo, TASKS, tasks_at(1))
    git(world.repo, "add", "-A")
    git(world.repo, "commit", "-qm", "orphan")
    git(world.repo, "push", "-q", "origin", "other:refs/heads/feature/a")
    git(world.repo, "checkout", "-q", "develop")
    assert world.run("--peek")[:2] == (0, "a 1 1.1 ready")


# --- Windows: no fcntl, no os.uname, no python3; tool output is UTF-8 ----------------------------

windows = pytest.mark.skipif(os.name != "nt", reason="the Windows paths")


def load_precheck():
    import importlib.util

    spec = importlib.util.spec_from_file_location("lead_precheck_script", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_attempts_are_appended_one_line_each(tmp_path):
    pc = load_precheck()
    log = tmp_path / "state" / "attempts"
    pc.append_attempt(log, tmp_path, "a 1 1.1 ready", 3)
    pc.append_attempt(log, tmp_path, "b 1 1.1 ready", 3)
    lines = log.read_text(encoding="utf-8").splitlines()
    assert [ln.split(" ", 1)[1] for ln in lines] == [
        f"{tmp_path} a 1 1.1 ready",
        f"{tmp_path} b 1 1.1 ready",
    ]


def test_tool_output_is_read_as_utf8():
    pc = load_precheck()
    code = "import sys; sys.stdout.buffer.write('closing round \\u00b7 answered'.encode('utf-8'))"
    assert pc.run([sys.executable, "-c", code]) == pc._ANSWERED


@windows
def test_the_windows_log_lock_holds_a_writer_back_and_no_reader(tmp_path):
    import msvcrt
    import threading

    pc = load_precheck()
    log = tmp_path / "attempts"
    log.write_text("first\n")
    writer = threading.Thread(target=pc.append_attempt, args=(log, tmp_path, "a 1 1.1 ready", 3))
    with open(log, "a") as fh:
        os.lseek(fh.fileno(), pc._LOCK_AT, os.SEEK_SET)
        msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        writer.start()
        writer.join(0.5)
        assert writer.is_alive() and log.read_text() == "first\n"
        os.lseek(fh.fileno(), pc._LOCK_AT, os.SEEK_SET)
        msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
    writer.join(10)
    assert len(log.read_text().splitlines()) == 2


@windows
def test_a_claim_is_judged_by_the_claim_scripts_windows_check():
    import socket

    pc = load_precheck()
    live = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    dead = subprocess.Popen([sys.executable, "-c", "pass"])
    dead.wait()
    try:
        claim = {
            "kind": "stage",
            "holder": "h",
            "host": socket.gethostname(),
            "time": 0.0,
            "task": None,
        }
        assert pc.claim_is_live({**claim, "pid": live.pid}, str(CLAIM))
        assert not pc.claim_is_live({**claim, "pid": dead.pid}, str(CLAIM))
        assert not pc.claim_is_live(
            {**claim, "pid": live.pid, "started": 1}, str(CLAIM)
        )  # a reused pid
        assert pc.claim_is_live({**claim, "pid": None}, str(CLAIM))
        assert pc.claim_is_live({**claim, "pid": dead.pid, "host": "elsewhere"}, str(CLAIM))
    finally:
        live.kill()
        live.wait()


@windows
def test_the_roadmap_runs_on_the_venv_or_this_interpreter_never_the_python3_stub(tmp_path):
    pc = load_precheck()
    assert pc.roadmap_python(tmp_path) == sys.executable
    venv = tmp_path / ".venv" / "Scripts" / "python.exe"
    venv.parent.mkdir(parents=True)
    venv.write_bytes(b"")
    assert pc.roadmap_python(tmp_path) == str(venv)
