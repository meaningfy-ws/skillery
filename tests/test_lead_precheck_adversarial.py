"""Adversarial tests for `skills/epic-delivery/scripts/lead-precheck.py`.

Untrusted PR bodies, heads, roadmap files and claim output reach git and subprocess. Each test asserts the
safe outcome: exit 1 or 2, at most one stderr line, no traceback, and no plan item for an ineligible PR.
"""

import json
import re
import subprocess
import sys

import pytest
import stubs
from test_lead_precheck import (  # noqa: F401
    CLAIM,
    SCRIPT,
    World,
    epic_files,
    git,
    plan_files,
    pr,
    world_fixture,  # the fixture
    write,
)


def assert_safe(code, out, err, *, printed_ok=False):
    assert "Traceback" not in err, err
    lines = [
        ln for ln in err.splitlines() if not re.match(r"^[a-z0-9-]+ live: ", ln)
    ]  # `<id> live: <reason>` lines name a stall
    assert len(lines) <= 1, err
    assert code in ((0, 1, 2) if printed_ok else (1, 2)), (code, out, err)
    if code == 2:
        assert err.startswith("lead-precheck:"), err
    assert len(out.splitlines()) <= 1, out


def refused(world, prs, files=None, **pull_kw):
    """Run with a plan PR 5 for `p` built from `files`; the PR must not be printed as a plan item."""
    world.base(["a"], {})
    if files is not None:
        world.pull(5, "p", files, **pull_kw)
    world.set_gh(prs=prs)
    code, out, err = world.run("--peek")
    assert_safe(code, out, err)
    assert " plan " not in out
    return code, out, err


# --- the PR body and head ------------------------------------------------------------------------


@pytest.mark.parametrize(
    "head",
    [
        "feature/../x",
        "feature/p;touch${IFS}/tmp/pwn",
        "feature/p\nfeature/q",
        "feature/$(id)",
        "feature/P",
        "feature/p/q",
        "feature/-p",
        "feature/" + "a" * 100000,
        "feature/",
        "feature/p\x00",
        "feature/`id`",
    ],
)
def test_a_hostile_head_is_not_eligible(world, head):
    body = f"openspec/changes/{head[len('feature/') :]}"
    refused(world, [pr(5, "p", head=head, body=body)], plan_files())


@pytest.mark.parametrize(
    "body,names_p",
    [
        pytest.param("openspec/changes/P", False, id="upper"),
        pytest.param("openspec/changes/" + "q" * 200000, False, id="huge"),
        pytest.param("`id` openspec/changes/$(id)", False, id="subshell"),
        pytest.param("", False, id="empty"),
        pytest.param("openspec/changes/p/../../x", True, id="dotdot"),
        pytest.param("openspec/changes/p; rm -rf /", True, id="semicolon"),
        pytest.param("openspec/changes/p\nopenspec/changes/q", True, id="two-ids"),
    ],
)
def test_a_hostile_body_prints_at_most_the_plan_it_names(world, body, names_p):
    world.base(["a"], {})
    world.pull(5, "p", plan_files())
    world.set_gh(prs=[pr(5, "p", body=body)])
    code, out, err = world.run("--peek")
    assert_safe(code, out, err, printed_ok=True)
    assert out in (("", "p plan 5 plan") if names_p else ("",)), out


def test_a_huge_pr_number_does_not_reach_a_shell(world):
    entry = pr(5, "p")
    entry["number"] = "5; touch /tmp/lead-precheck-pwn"
    world.base(["a"], {})
    world.pull(5, "p", plan_files())
    world.set_gh(prs=[entry])
    code, out, err = world.run("--peek")
    assert_safe(code, out, err)
    assert not (world.tmp / "pwn").exists()


def test_a_body_naming_two_ids_makes_the_other_one_live_and_prints_only_one_line(world):
    world.base(["a", "b"], {**epic_files("a"), **epic_files("b")})
    world.set_gh(
        prs=[pr(7, "a", head="feature/a-stage-1", body="openspec/changes/a and openspec/changes/b")]
    )
    code, out, err = world.run("--peek")
    assert_safe(code, out, err)
    assert out == ""  # both are held by the PR


def test_a_plan_body_naming_a_second_change_is_still_one_line(world):
    world.base(["a"], epic_files("a"))
    world.pull(5, "p", plan_files(), ids=["a", "p"])
    world.set_gh(prs=[pr(5, "p", body="openspec/changes/p openspec/changes/a")])
    code, out, err = world.run("--peek")
    assert_safe(code, out, err, printed_ok=True)
    assert out in ("", "p plan 5 plan")
    assert not out.startswith("a ") or out == "a 1 1.1 ready"


def test_two_prs_naming_the_same_plan_id_hold_it_back(world):
    world.base(["a"], {})
    world.pull(5, "p", plan_files())
    world.set_gh(prs=[pr(5, "p"), pr(6, "p", head="feature/p-other")])
    code, out, err = world.run("--peek")
    assert_safe(code, out, err)


@pytest.mark.parametrize(
    "field,value",
    [
        ("headRefName", None),
        ("body", 5),
        ("number", None),
    ],
)
def test_a_malformed_gh_entry_exits_two_not_a_traceback(world, field, value):
    entry = pr(5, "p")
    entry[field] = value
    world.base(["a"], {})
    world.pull(5, "p", plan_files())
    world.set_gh(prs=[entry])
    code, out, err = world.run("--peek")
    assert_safe(code, out, err, printed_ok=False)


def test_a_gh_answer_that_is_not_a_list_exits_two(world):
    world.base(["a"], epic_files("a"))
    world.state_file.write_text(json.dumps({"runs": [], "prs": {"number": 1}, "gh_fails": False}))
    code, out, err = world.run("--peek")
    assert_safe(code, out, err)


# --- the roadmap.yaml on the PR head --------------------------------------------------------------


def head_roadmap(world, text):
    files = plan_files()
    world.base(["a"], {})
    world.pull(5, "p", {**files, "openspec/roadmap.yaml": text})
    world.set_gh(prs=[pr(5, "p")])
    code, out, err = world.run("--peek")
    assert_safe(code, out, err)
    assert " plan " not in out


@pytest.mark.parametrize(
    "text",
    [
        "initiatives: [broken",
        "",
        "- just\n- a list\n",
        "initiatives: 5\n",
        "initiatives: [5, null]\n",
        "initiatives:\n  - id: i\n    epics: 5\n",
        "initiatives:\n  - id: i\n    epics: [[1, 2]]\n",
        "initiatives:\n  - id: i\n    epics: {p: 1}\n",
        "initiatives:\n  - id: i\n    epics:\n      - id: [p]\n",
        "initiatives:\n  - [x]\n",
        "!!python/object/apply:os.system ['touch /tmp/lead-precheck-pwn']\n",
        "a: &a [*a]\n",
        "\x00\x01\x02",
        "initiatives:\n  - id: i\n    epics:\n      - id: p\n        group: [1]\n    group: {}\n",
    ],
)
def test_a_malformed_head_roadmap_is_not_eligible(world, text):
    head_roadmap(world, text)
    assert not (world.tmp / "pwn").exists()


def test_a_huge_head_roadmap_is_refused_or_finishes_without_listing_the_id(world):
    epics = "".join(f"      - {{id: e{n}, summary: S, starts_after: []}}\n" for n in range(60000))
    head_roadmap(world, "initiatives:\n  - id: i\n    title: I\n    epics:\n" + epics)


def test_a_head_roadmap_listing_the_id_twice_both_deferred_is_not_eligible(world):
    text = (
        "initiatives:\n  - id: i\n    title: I\n    epics:\n"
        "      - {id: p, summary: S, starts_after: [], group: deferred-epics}\n"
        "      - {id: p, summary: S, starts_after: [], group: deferred-epics}\n"
    )
    head_roadmap(world, text)


def test_a_head_roadmap_listing_the_id_twice_one_normal_is_decided_without_a_traceback(world):
    text = (
        "initiatives:\n  - id: i\n    title: I\n    epics:\n"
        "      - {id: p, summary: S, starts_after: [], group: deferred-epics}\n"
        "      - {id: p, summary: S, starts_after: [], group: normal}\n"
    )
    world.base(["a"], {})
    world.pull(5, "p", {**plan_files(), "openspec/roadmap.yaml": text})
    world.set_gh(prs=[pr(5, "p")])
    code, out, err = world.run("--peek")
    assert_safe(code, out, err, printed_ok=True)


def test_a_design_that_is_a_symlink_on_the_head_is_not_eligible(world):
    world.base(["a"], {})
    files = plan_files()
    del files["openspec/changes/p/design.md"]
    world.pull(5, "p", files)
    git(world.repo, "checkout", "-q", "pr5")
    (world.tmp / "target").write_text("/etc/passwd", newline="")
    blob = git(
        world.repo, "hash-object", "-w", str(world.tmp / "target")
    )  # a tree entry needs no right to make symlinks
    git(
        world.repo,
        "update-index",
        "--add",
        "--cacheinfo",
        f"120000,{blob},openspec/changes/p/design.md",
    )
    git(world.repo, "commit", "-qm", "symlink")
    assert git(world.repo, "ls-tree", "HEAD", "openspec/changes/p/design.md").startswith("120000 ")
    git(world.repo, "push", "-q", "-f", "origin", "HEAD:refs/pull/5/head")
    git(world.repo, "checkout", "-q", "-f", "develop")
    world.set_gh(prs=[pr(5, "p")])
    code, out, err = world.run("--peek")
    assert_safe(code, out, err)
    assert " plan " not in out


# --- the attempts log -----------------------------------------------------------------------------


def test_an_attempts_log_that_is_a_directory_exits_two_with_one_line(world):
    world.base(["a"], epic_files("a"))
    world.log.mkdir()
    code, out, err = world.run()
    assert (code, out) == (2, "")
    assert_safe(code, out, err)


def test_an_attempts_log_whose_parent_is_a_file_exits_two_with_one_line(world):
    world.base(["a"], epic_files("a"))
    blocker = world.tmp / "blocker"
    blocker.write_text("x")
    world.log = blocker / "attempts"
    code, out, err = world.run()
    assert_safe(code, out, err)


def test_an_attempts_log_in_an_uncreatable_directory_exits_two_with_one_line(world):
    world.base(["a"], epic_files("a"))
    world.log = world.tmp / "nope" / "deeper" / "attempts"
    (world.tmp / "nope").mkdir()
    stubs.deny_writes(world.tmp / "nope")
    try:
        code, out, err = world.run()
    finally:
        stubs.allow_writes(world.tmp / "nope")
    assert_safe(code, out, err)


def test_an_unwritable_attempts_log_prints_no_item_it_could_not_record(world):
    """A line printed but not logged would let the daily cap be bypassed: nothing may be printed on exit 2."""
    world.base(["a"], epic_files("a"))
    world.log.write_text("")
    world.log.chmod(0o400)
    code, out, err = world.run()
    assert_safe(code, out, err)
    assert code == 2
    assert out == ""


def test_an_attempts_log_with_binary_garbage_does_not_traceback(world):
    world.base(["a"], epic_files("a"))
    world.log.write_bytes(b"\xff\xfe\x00garbage\n")
    code, out, err = world.run()
    assert_safe(code, out, err, printed_ok=True)


# --- the claim script ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    "printed", ["garbage", "", "[1]", '"live"', "5", "[]", "{", '{"host": 5, "pid": "x"}']
)
def test_a_claim_script_printing_garbage_exits_two_or_reads_the_claim_safely(
    world, tmp_path, printed
):
    world.base(["a"], epic_files("a"))
    world.worktree("a")
    script = tmp_path / "claim.py"
    script.write_text(f"import sys\nsys.stdout.write({printed!r})\n")
    cmd = [
        sys.executable,
        str(SCRIPT),
        "--repo",
        str(world.repo),
        "--claim-script",
        str(script),
        "--attempts-log",
        str(world.log),
        "--peek",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, env=world.env)
    out, err = proc.stdout.strip(), proc.stderr.strip()
    assert "Traceback" not in err, err
    assert len(err.splitlines()) <= 1
    assert len(out.splitlines()) <= 1
    assert proc.returncode in (0, 1, 2)
    if proc.returncode == 2:
        assert err.startswith("lead-precheck:")


def test_a_claim_script_that_exits_nonzero_exits_two(world, tmp_path):
    world.base(["a"], epic_files("a"))
    world.worktree("a")
    script = tmp_path / "claim.py"
    script.write_text("import sys\nsys.stderr.write('boom\\nsecond line')\nsys.exit(3)\n")
    cmd = [
        sys.executable,
        str(SCRIPT),
        "--repo",
        str(world.repo),
        "--claim-script",
        str(script),
        "--attempts-log",
        str(world.log),
        "--peek",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, env=world.env)
    assert proc.returncode == 2
    assert proc.stdout == ""
    assert len(proc.stderr.strip().splitlines()) == 1


# --- the printed line stays one line -------------------------------------------------------------


@pytest.mark.parametrize("bad_id", ["a\nb", "a b", "a\rb", "A", "a;b", "a/b"])
def test_an_id_with_a_newline_or_odd_characters_cannot_split_the_printed_line(world, bad_id):
    """The base roadmap is trusted, but the printed line is parsed by a shell wrapper: it must stay one line."""
    world.base(["a"], epic_files("a"))
    write(world.repo, "openspec/roadmap.yaml", __import__("test_lead_precheck").roadmap([bad_id]))
    write(
        world.repo,
        f"openspec/changes/{bad_id.splitlines()[0] if bad_id else 'x'}/tasks.md",
        "## 1. S\n\n- [ ] 1.1 a\n",
    )
    git(world.repo, "add", "-A")
    git(world.repo, "commit", "-qm", "odd")
    git(world.repo, "push", "-q", "origin", "develop")
    code, out, err = world.run("--peek")
    assert "Traceback" not in err, err
    assert len(out.splitlines()) <= 1
    if code == 0:
        assert out.split(" ")[0] == bad_id, out
        assert len(out.split(" ")) == 4, out
