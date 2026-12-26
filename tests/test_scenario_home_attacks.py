"""Adversarial tests on `home.keep` (scenario-runner INV-6, D-33, RISK-4, RISK-15).

A kept folder must never hold the login token. Every test names its attack and checks with a boolean:
the token is never printed. Fakes only: no `claude`, no real credential."""

import contextlib
import os
import subprocess
import traceback
from pathlib import Path

import pytest

from tools.scenarios import home as scenario_home

REPO = Path(__file__).resolve().parents[1]
TOKEN = "sk-ant-ATTACK-TOKEN-0123456789"
IS_ROOT = hasattr(os, "geteuid") and os.geteuid() == 0
GIT = ["git", "-c", "user.name=s", "-c", "user.email=s@l"]


def _home(tmp_path, files=None):
    """A home with a committed `work/` (real git), a transcript folder and no login."""
    (tmp_path / "t").mkdir()
    home = scenario_home.make_home(REPO, tmp_path / "t")
    inp = tmp_path / "input"
    inp.mkdir()
    (inp / "a.txt").write_text("hello")
    for name, data in (files or {}).items():
        p = inp / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data if isinstance(data, bytes) else data.encode())
    scenario_home.commit_input(home, inp, scenario_home.run_command)
    (home / ".claude" / "projects" / "p").mkdir(parents=True)
    (home / ".claude" / "projects" / "p" / "s.jsonl").write_text('{"t": "ok"}')
    return home


def _commit(home, *extra, env=None, msg="m"):
    work = home / "work"
    e = {**scenario_home.scratch_env(str(home)), **(env or {})}
    subprocess.run(["git", "add", "-A"], cwd=work, env=e, check=True, capture_output=True)
    subprocess.run(
        [*GIT, "commit", "-q", "--allow-empty", "-m", msg, *extra],
        cwd=work,
        env=e,
        check=True,
        capture_output=True,
    )


def _holds(folder, token=TOKEN):
    """True when a name, a symlink target or a file's bytes under the folder holds the token."""
    needle = token.encode()
    for base, dirs, files in os.walk(folder):
        for n in [*dirs, *files]:
            p = Path(base) / n
            if needle in n.encode():
                return True
            if p.is_symlink():
                if needle in os.readlink(p).encode():
                    return True
            elif p.is_file() and needle in p.read_bytes():
                return True
    return False


def _expect_hit(home, dest):
    assert scenario_home.keep(home, dest, TOKEN) is None
    assert not dest.exists(), "a hit must delete the copy"


# --- the token hidden in work/ -------------------------------------------------------------------


def test_attack_token_in_a_file_name(tmp_path):
    _expect_hit(_home(tmp_path, {f"n-{TOKEN}.txt": "x"}), tmp_path / "out" / "r")


def test_attack_token_in_a_nested_directory_name(tmp_path):
    _expect_hit(_home(tmp_path, {f"d/{TOKEN}/f.txt": "x"}), tmp_path / "out" / "r")


def test_attack_token_deep_in_a_nested_file(tmp_path):
    _expect_hit(_home(tmp_path, {"a/b/c/d/e.txt": f"x{TOKEN}y"}), tmp_path / "out" / "r")


def test_attack_token_in_a_symlink_target(tmp_path):
    home = _home(tmp_path)
    (home / "work" / "lnk").symlink_to(f"/nowhere/{TOKEN}")
    _expect_hit(home, tmp_path / "out" / "r")


def test_attack_token_in_a_binary_file(tmp_path):
    _expect_hit(
        _home(tmp_path, {"b.bin": b"\x00\xff\xfe" + TOKEN.encode() + b"\x00\x01"}),
        tmp_path / "out" / "r",
    )


def test_attack_token_in_a_hidden_dotfile(tmp_path):
    _expect_hit(_home(tmp_path, {".hidden/.env": f"K={TOKEN}"}), tmp_path / "out" / "r")


def test_attack_token_at_the_end_of_a_large_sparse_file(tmp_path):
    home = _home(tmp_path)
    with (home / "work" / "big.bin").open("wb") as f:
        f.seek(64 * 1024 * 1024)
        f.write(TOKEN.encode())
    _expect_hit(home, tmp_path / "out" / "r")


def test_attack_unicode_token_in_a_file_name(tmp_path):
    tok = "sk-ant-ünï-秘密"
    home = _home(tmp_path, {f"{tok}.txt": "x"})
    assert scenario_home.keep(home, tmp_path / "out" / "r", tok) is None
    assert not (tmp_path / "out" / "r").exists()


# --- several tokens: the access and the refresh token (D-38) --------------------------------------

REFRESH = "sk-ant-ATTACK-REFRESH-9876543210"


def _expect_hit_any(home, dest):
    assert scenario_home.keep(home, dest, [TOKEN, REFRESH]) is None
    assert not dest.exists(), "a hit on any token must delete the copy"


def test_attack_refresh_token_planted_in_work(tmp_path):
    _expect_hit_any(_home(tmp_path, {"r.txt": REFRESH}), tmp_path / "out" / "r")


def test_attack_refresh_token_in_the_git_log_text(tmp_path):
    home = _home(tmp_path)
    _commit(home, msg=f"debug {REFRESH}")
    _expect_hit_any(home, tmp_path / "out" / "r")


def test_attack_refresh_token_in_the_transcript(tmp_path):
    home = _home(tmp_path)
    (home / ".claude" / "projects" / "p" / "s.jsonl").write_text(REFRESH)
    _expect_hit_any(home, tmp_path / "out" / "r")


def test_clean_copy_with_several_tokens_is_kept(tmp_path):
    home = _home(tmp_path)
    dest = tmp_path / "out" / "r"
    assert scenario_home.keep(home, dest, [TOKEN, REFRESH]) == dest


@pytest.mark.parametrize("tokens", [[], [TOKEN, ""], ["", REFRESH]])
def test_every_token_must_be_non_empty(tmp_path, tokens):
    home = _home(tmp_path)
    with pytest.raises(scenario_home.HomeError):
        scenario_home.keep(home, tmp_path / "out" / "r", tokens)
    assert not (tmp_path / "out").exists()


# --- git and the transcript ----------------------------------------------------------------------


def test_attack_token_in_a_committed_file_name_shown_by_the_git_log(tmp_path):
    home = _home(tmp_path)
    (home / "work" / f"g-{TOKEN}.txt").write_text("x")
    _commit(home)
    _expect_hit(home, tmp_path / "out" / "r")


def test_attack_token_in_a_commit_message(tmp_path):
    home = _home(tmp_path)
    _commit(home, msg=f"debug {TOKEN}")
    _expect_hit(home, tmp_path / "out" / "r")


def test_attack_token_from_an_environment_variable_echoed_into_the_git_log(tmp_path):
    home = _home(tmp_path)
    _commit(home, env={"GIT_AUTHOR_NAME": TOKEN})
    _expect_hit(home, tmp_path / "out" / "r")


def test_attack_token_only_in_a_deleted_git_blob_is_not_copied(tmp_path):
    home = _home(tmp_path, {"gone.txt": f"k {TOKEN}"})
    (home / "work" / "gone.txt").unlink()
    _commit(home)  # the blob stays in .git; the log shows only the name `gone.txt`
    dest = tmp_path / "out" / "r"
    assert scenario_home.keep(home, dest, TOKEN) == dest
    assert not _holds(dest)


def test_attack_token_in_dot_git_packed_refs_config_and_hooks_is_not_copied(tmp_path):
    home = _home(tmp_path)
    git = home / "work" / ".git"
    (git / "packed-refs").write_text(f"{TOKEN} refs/heads/x\n")
    (git / "config").write_text(f"[remote]\n\turl = https://u:{TOKEN}@h/r\n")
    (git / "hooks" / "post-commit").write_text(f"#!/bin/sh\necho {TOKEN}\n")
    (git / "logs").mkdir(exist_ok=True)
    (git / "logs" / "HEAD").write_text(TOKEN)
    dest = tmp_path / "out" / "r"
    assert scenario_home.keep(home, dest, TOKEN) == dest
    assert not _holds(dest)


def test_attack_token_in_a_nested_dot_git_directory_is_not_copied(tmp_path):
    home = _home(tmp_path)
    (home / "work" / "sub" / ".git").mkdir(parents=True)
    (home / "work" / "sub" / ".git" / "config").write_text(TOKEN)
    dest = tmp_path / "out" / "r"
    assert scenario_home.keep(home, dest, TOKEN) == dest
    assert not _holds(dest)


def test_attack_token_in_a_transcript_file_name(tmp_path):
    home = _home(tmp_path)
    (home / ".claude" / "projects" / "p" / f"{TOKEN}.jsonl").write_text("x")
    _expect_hit(home, tmp_path / "out" / "r")


def test_attack_token_in_a_transcript_directory_name(tmp_path):
    home = _home(tmp_path)
    (home / ".claude" / "projects" / TOKEN).mkdir()
    _expect_hit(home, tmp_path / "out" / "r")


def test_attack_token_in_transcript_content(tmp_path):
    home = _home(tmp_path)
    (home / ".claude" / "projects" / "p" / "s.jsonl").write_text(f'{{"t": "{TOKEN}"}}')
    _expect_hit(home, tmp_path / "out" / "r")


def test_attack_token_in_a_transcript_symlink_target(tmp_path):
    home = _home(tmp_path)
    (home / ".claude" / "projects" / "p" / "l").symlink_to(f"/x/{TOKEN}")
    _expect_hit(home, tmp_path / "out" / "r")


# --- symlinks pointing outside -------------------------------------------------------------------


def test_attack_symlink_to_an_outside_file_is_not_followed(tmp_path):
    outside = tmp_path / "outside.txt"
    outside.write_text(f"secret {TOKEN}")
    home = _home(tmp_path)
    (home / "work" / "lnk").symlink_to(outside)
    dest = tmp_path / "out" / "r"
    assert scenario_home.keep(home, dest, TOKEN) == dest
    assert (dest / "work" / "lnk").is_symlink()
    assert not _holds(dest)
    assert not any(
        p.is_file() and not p.is_symlink() and "secret" in p.read_text()
        for p in dest.rglob("*")
        if p.is_file()
    )


def test_attack_symlink_to_an_outside_directory_is_not_followed(tmp_path):
    outside = tmp_path / "outdir"
    outside.mkdir()
    (outside / "leak.txt").write_text(f"secret {TOKEN}")
    home = _home(tmp_path)
    (home / "work" / "d").symlink_to(outside, target_is_directory=True)
    dest = tmp_path / "out" / "r"
    assert scenario_home.keep(home, dest, TOKEN) == dest
    assert (dest / "work" / "d").is_symlink()
    assert not _holds(dest)


def test_attack_symlink_to_the_removed_login_path_leaves_no_content(tmp_path):
    home = _home(tmp_path)
    (home / "work" / "lnk").symlink_to(
        home / ".claude" / scenario_home.CREDENTIALS
    )  # dangling after removal
    dest = tmp_path / "out" / "r"
    assert scenario_home.keep(home, dest, TOKEN) == dest
    assert not _holds(dest)


def test_attack_symlink_loop_in_work_does_not_hang_or_leak(tmp_path):
    home = _home(tmp_path)
    (home / "work" / "loop").symlink_to("loop")
    (home / "work" / "a2").symlink_to("b2")
    (home / "work" / "b2").symlink_to("a2")
    dest = tmp_path / "out" / "r"
    assert scenario_home.keep(home, dest, TOKEN) == dest


def test_attack_symlinked_work_directory_is_not_followed(tmp_path):
    outside = tmp_path / "elsewhere"
    outside.mkdir()
    (outside / "o.txt").write_text(f"secret {TOKEN}")
    home = _home(tmp_path)
    import shutil

    shutil.rmtree(home / "work")
    (home / "work").symlink_to(outside, target_is_directory=True)
    dest = tmp_path / "out" / "r"
    with contextlib.suppress(scenario_home.HomeError):
        scenario_home.keep(home, dest, TOKEN)
    assert not dest.exists() or not _holds(dest)


# --- misuse: dest, token ---------------------------------------------------------------------------


def test_attack_dest_already_exists_is_refused_and_left_intact(tmp_path):
    home = _home(tmp_path)
    dest = tmp_path / "out" / "r"
    dest.mkdir(parents=True)
    (dest / "precious").write_text("keep me")
    with pytest.raises(scenario_home.HomeError) as e:
        scenario_home.keep(home, dest, TOKEN)
    assert TOKEN not in str(e.value)
    assert (dest / "precious").read_text() == "keep me"


def test_attack_dest_already_exists_with_a_hit_is_not_deleted(tmp_path):
    home = _home(tmp_path, {"b.txt": TOKEN})
    dest = tmp_path / "out" / "r"
    dest.mkdir(parents=True)
    (dest / "precious").write_text("keep me")
    with pytest.raises(scenario_home.HomeError):
        scenario_home.keep(home, dest, TOKEN)
    assert (dest / "precious").exists()


def test_attack_dest_is_a_symlink_to_an_existing_directory(tmp_path):
    home = _home(tmp_path)
    target = tmp_path / "victim"
    target.mkdir()
    (target / "v.txt").write_text("v")
    dest = tmp_path / "out"
    dest.symlink_to(target, target_is_directory=True)
    with pytest.raises(scenario_home.HomeError):
        scenario_home.keep(home, dest, TOKEN)
    assert [p.name for p in target.iterdir()] == ["v.txt"]


def test_attack_dest_is_a_dangling_symlink_writes_nothing_outside(tmp_path):
    home = _home(tmp_path, {"b.txt": TOKEN})
    target = tmp_path / "not-yet"
    dest = tmp_path / "dangling"
    dest.symlink_to(target, target_is_directory=True)
    with contextlib.suppress(scenario_home.HomeError):
        scenario_home.keep(home, dest, TOKEN)
    assert not target.exists() or not _holds(target)


def test_attack_dest_is_the_home_itself_is_refused(tmp_path):
    home = _home(tmp_path)
    with pytest.raises(scenario_home.HomeError):
        scenario_home.keep(home, home, TOKEN)


def test_attack_login_still_present_even_as_empty_file_is_refused(tmp_path):
    home = _home(tmp_path)
    (home / ".claude" / scenario_home.CREDENTIALS).write_text("")
    with pytest.raises(scenario_home.HomeError):
        scenario_home.keep(home, tmp_path / "out" / "r", TOKEN)
    assert not (tmp_path / "out").exists()


def test_attack_error_never_carries_the_token_in_message_or_traceback(tmp_path):
    home = _home(tmp_path)
    dest = tmp_path / "out" / "r"
    dest.mkdir(parents=True)
    with pytest.raises(scenario_home.HomeError) as e:
        scenario_home.keep(home, dest, TOKEN)
    assert TOKEN not in "".join(traceback.format_exception(e.value))


@pytest.mark.skipif(IS_ROOT, reason="root reads every file")
def test_attack_unreadable_file_named_with_the_token_fails_closed_without_the_token_in_the_error(
    tmp_path,
):
    home = _home(tmp_path)
    bad = home / "work" / f"{TOKEN}.txt"
    bad.write_text(TOKEN)
    bad.chmod(0)
    dest = tmp_path / "out" / "r"
    try:
        with pytest.raises(scenario_home.HomeError) as e:
            scenario_home.keep(home, dest, TOKEN)
        assert TOKEN not in "".join(traceback.format_exception(e.value))
        assert not dest.exists()
    finally:
        bad.chmod(0o600)


# --- false positives vs. leaks -------------------------------------------------------------------


def test_near_miss_prefix_of_the_token_is_not_a_hit(tmp_path):
    home = _home(tmp_path, {"n.txt": "uses sk-ant-ATTACK and sk-ant-ATTACK-TOKEN-012345678 only"})
    dest = tmp_path / "out" / "r"
    assert scenario_home.keep(home, dest, TOKEN) == dest
    assert (dest / "work" / "n.txt").is_file()


def test_the_token_as_a_substring_of_longer_text_is_a_hit(tmp_path):
    _expect_hit(_home(tmp_path, {"n.txt": f"prefix{TOKEN}suffix"}), tmp_path / "out" / "r")


def test_token_with_regex_and_glob_characters_is_matched_literally(tmp_path):
    tok = "a.*[b](c)+?|$^"
    home = _home(tmp_path, {"n.txt": "aXXXb c ordinary text"})
    dest = tmp_path / "out" / "r"
    assert scenario_home.keep(home, dest, tok) == dest
    (home / "work" / "m.txt").write_text(tok)
    assert scenario_home.keep(home, tmp_path / "out" / "r2", tok) is None


# --- permissions and the delete on a hit ---------------------------------------------------------


@pytest.mark.skipif(IS_ROOT, reason="root ignores directory modes")
def test_attack_read_only_directory_holding_the_token_still_ends_with_no_copy(tmp_path):
    home = _home(tmp_path, {"ro/leak.txt": TOKEN})
    ro = home / "work" / "ro"
    ro.chmod(0o500)
    dest = tmp_path / "out" / "r"
    try:
        result = scenario_home.keep(home, dest, TOKEN)
        left = dest.exists() and _holds(dest)
    finally:
        for d in (ro, dest / "work" / "ro"):
            if d.exists():
                d.chmod(0o700)
    assert result is None
    assert not left, "the copy with the token survived because rmtree ignored its errors"
    assert not dest.exists()


@pytest.mark.skipif(IS_ROOT, reason="root ignores directory modes")
def test_attack_unreadable_directory_fails_closed_and_leaves_nothing(tmp_path):
    home = _home(tmp_path, {"locked/f.txt": TOKEN})
    locked = home / "work" / "locked"
    locked.chmod(0)
    dest = tmp_path / "out" / "r"
    try:
        try:
            result = scenario_home.keep(home, dest, TOKEN)
        except scenario_home.HomeError:
            result = None
        left = dest.exists() and _holds(dest)
    finally:
        locked.chmod(0o700)
        if (dest / "work" / "locked").exists():
            (dest / "work" / "locked").chmod(0o700)
    assert result is None
    assert not left


@pytest.mark.skipif(IS_ROOT, reason="root ignores directory modes")
def test_attack_read_only_transcript_directory_holding_the_token_ends_with_no_copy(tmp_path):
    home = _home(tmp_path)
    p = home / ".claude" / "projects" / "p"
    (p / "s.jsonl").write_text(TOKEN)
    p.chmod(0o500)
    dest = tmp_path / "out" / "r"
    try:
        result = scenario_home.keep(home, dest, TOKEN)
        left = dest.exists() and _holds(dest)
    finally:
        p.chmod(0o700)
        if (dest / "transcript" / "p").exists():
            (dest / "transcript" / "p").chmod(0o700)
    assert result is None
    assert not left


def test_keep_without_work_and_without_transcript_returns_an_empty_dest(tmp_path):
    (tmp_path / "t").mkdir()
    home = scenario_home.make_home(REPO, tmp_path / "t")
    dest = tmp_path / "out" / "r"
    assert scenario_home.keep(home, dest, TOKEN) == dest
    assert not _holds(dest)
