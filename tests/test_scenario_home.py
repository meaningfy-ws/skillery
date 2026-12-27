"""The scenario scratch home (tools/scenarios/home.py, scenario-runner D-3, DEC-19, RISK-4).

Every external command is stubbed and every login is a fake file: no `claude`, no real credential."""

import json
import stat
import time
from pathlib import Path

import pytest

from tools.scenarios import home as scenario_home

REPO = Path(__file__).resolve().parents[1]
SECRET = "sk-ant-FAKE-SECRET-TOKEN"


class Recorder:
    """Stub for the command runner: records (args, cwd, env), runs nothing."""

    def __init__(self, fail_on=None):
        self.calls, self.fail_on = [], fail_on

    def __call__(self, args, cwd, env):
        assert isinstance(args, list)
        self.calls.append((list(args), cwd, dict(env)))
        if self.fail_on and self.fail_on in args:
            raise scenario_home.HomeError("stub failure")


def _login(tmp_path, expires_ms=None, name="login.json"):
    oauth = {"accessToken": SECRET, "refreshToken": "r"}
    if expires_ms is not None:
        oauth["expiresAt"] = expires_ms
    p = tmp_path / "owner" / name
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps({"claudeAiOauth": oauth}))
    return p


def _input(tmp_path):
    d = tmp_path / "input"
    d.mkdir()
    (d / "a.txt").write_text("hello")
    return d


def _future():
    return int((time.time() + 3600) * 1000)


def _past():
    return int((time.time() - 3600) * 1000)


def test_sweep_removes_leftover_homes_only(tmp_path):
    (tmp_path / "skillery-scenario-old1").mkdir()
    (tmp_path / "skillery-scenario-old1" / "f").write_text("x")
    (tmp_path / "skillery-scenario-old2").mkdir()
    keep = tmp_path / "other-dir"
    keep.mkdir()
    removed = scenario_home.sweep(tmp_path)
    assert len(removed) == 2
    assert not list(tmp_path.glob("skillery-scenario-*"))
    assert keep.exists()


def test_sweep_does_not_follow_a_symlink(tmp_path):
    target = tmp_path / "precious"
    target.mkdir()
    (target / "f").write_text("x")
    tmp = tmp_path / "t"
    tmp.mkdir()
    (tmp / "skillery-scenario-link").symlink_to(target)
    scenario_home.sweep(tmp)
    assert (target / "f").exists()


def test_make_home_is_outside_the_repository_and_private(tmp_path):
    h = scenario_home.make_home(REPO, tmp_path)
    assert h.parent == tmp_path.resolve()
    assert h.name.startswith("skillery-scenario-")
    assert stat.S_IMODE(h.stat().st_mode) == 0o700


def test_make_home_refuses_a_temp_root_inside_the_repository(tmp_path):
    inside = tmp_path / "repo" / "tmp"
    inside.mkdir(parents=True)
    with pytest.raises(scenario_home.HomeError, match="repository"):
        scenario_home.make_home(tmp_path / "repo", inside)
    link = tmp_path / "link"
    link.symlink_to(inside)
    with pytest.raises(scenario_home.HomeError, match="repository"):
        scenario_home.make_home(tmp_path / "repo", link)


def test_make_home_leaves_nothing_when_the_claude_folder_cannot_be_made(tmp_path, monkeypatch):
    def full(self, *args, **kwargs):
        raise OSError("no space left")

    monkeypatch.setattr(Path, "mkdir", full)
    with pytest.raises(OSError):
        scenario_home.make_home(REPO, tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_install_bundles_refuses_a_name_with_a_trailing_newline(tmp_path):
    with pytest.raises(scenario_home.HomeError, match="bundle name"):
        scenario_home.install_bundles(tmp_path, REPO, ["b\n"], lambda *a: None)


def test_copy_login_copies_with_private_mode(tmp_path):
    h = scenario_home.make_home(REPO, tmp_path)
    dest = scenario_home.copy_login(_login(tmp_path, _future()), h, REPO)
    assert dest == h / ".claude" / ".credentials.json"
    assert SECRET in dest.read_text()
    assert stat.S_IMODE(dest.stat().st_mode) == 0o600


def test_copy_login_refuses_a_missing_login(tmp_path):
    h = scenario_home.make_home(REPO, tmp_path)
    with pytest.raises(scenario_home.LoginMissing):
        scenario_home.copy_login(tmp_path / "nope.json", h, REPO)
    assert not (h / ".claude" / ".credentials.json").exists()


def test_copy_login_refuses_an_expired_login_without_leaking_it(tmp_path):
    h = scenario_home.make_home(REPO, tmp_path)
    with pytest.raises(scenario_home.LoginExpired) as e:
        scenario_home.copy_login(_login(tmp_path, _past()), h, REPO)
    assert SECRET not in str(e.value)
    assert not (h / ".claude" / ".credentials.json").exists()


def test_copy_login_refuses_an_unreadable_login_without_leaking_it(tmp_path):
    p = tmp_path / "bad.json"
    p.write_text("{not json " + SECRET)
    h = scenario_home.make_home(REPO, tmp_path)
    with pytest.raises(scenario_home.HomeError) as e:
        scenario_home.copy_login(p, h, REPO)
    assert SECRET not in str(e.value)


def test_copy_login_without_expiry_field_is_refused(tmp_path):
    h = scenario_home.make_home(REPO, tmp_path)
    with pytest.raises(scenario_home.LoginExpired):
        scenario_home.copy_login(_login(tmp_path), h, REPO)
    assert not (h / ".claude" / scenario_home.CREDENTIALS).exists()


def test_copy_login_refuses_a_login_inside_the_repository(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    p = repo / "cred.json"
    p.write_text("{}")
    (tmp_path / "t").mkdir()
    h = scenario_home.make_home(repo, tmp_path / "t")
    with pytest.raises(scenario_home.HomeError, match="repository"):
        scenario_home.copy_login(p, h, repo)


def test_settings_deny_file_tools_under_the_home_claude_dir(tmp_path):
    h = scenario_home.make_home(REPO, tmp_path)
    p = scenario_home.write_settings(h)
    assert p == h / ".claude" / "settings.json"
    deny = json.loads(p.read_text())["permissions"]["deny"]
    for tool in ("Read", "Edit", "Grep"):
        assert any(d.startswith(f"{tool}(") and f"(/{h}/.claude/" in d for d in deny), tool


def test_install_bundles_uses_argument_lists_and_the_scratch_env(tmp_path):
    h = scenario_home.make_home(REPO, tmp_path)
    rec = Recorder()
    scenario_home.install_bundles(h, REPO, ["meaningfy-core", "meaningfy-building"], rec)
    cmds = [c[0] for c in rec.calls]
    assert cmds[0][:4] == ["claude", "plugin", "marketplace", "add"]
    assert str(REPO) in cmds[0]
    assert ["claude", "plugin", "install", "meaningfy-core@meaningfy-skillery"] in cmds
    assert ["claude", "plugin", "install", "meaningfy-building@meaningfy-skillery"] in cmds
    for _, _, env in rec.calls:
        assert env["HOME"] == str(h)
        assert env["CLAUDE_CONFIG_DIR"] == f"{h}/.claude"


def test_install_bundles_refuses_a_bundle_name_that_is_not_a_plain_name(tmp_path):
    h = scenario_home.make_home(REPO, tmp_path)
    with pytest.raises(scenario_home.HomeError):
        scenario_home.install_bundles(h, REPO, ["x --scope user"], Recorder())


def test_commit_input_copies_into_work_and_commits(tmp_path):
    h = scenario_home.make_home(REPO, tmp_path)
    rec = Recorder()
    work = scenario_home.commit_input(h, _input(tmp_path), rec)
    assert work == h / "work"
    assert (work / "a.txt").read_text() == "hello"
    cmds = [c[0] for c in rec.calls]
    assert cmds[0][:2] == ["git", "init"]
    assert any("commit" in c for c in cmds)
    assert all(c[0] == "git" for c in cmds)
    assert all(str(c[1]) == str(work) for c in rec.calls)


def test_commit_input_does_not_follow_symlinks(tmp_path):
    h = scenario_home.make_home(REPO, tmp_path)
    inp = _input(tmp_path)
    (inp / "lnk").symlink_to(_login(tmp_path, _future()))
    work = scenario_home.commit_input(h, inp, Recorder())
    assert (work / "lnk").is_symlink()


def test_scratch_home_sets_up_in_order_and_removes_everything(tmp_path):
    rec = Recorder()
    tmp = tmp_path / "t"
    tmp.mkdir()
    with scenario_home.scratch_home(
        REPO,
        _login(tmp_path, _future()),
        _input(tmp_path),
        ["meaningfy-core"],
        run=rec,
        tmp_root=tmp,
    ) as h:
        assert (h / ".claude" / ".credentials.json").exists()
        assert (h / ".claude" / "settings.json").exists()
        assert (h / "work" / "a.txt").exists()
        seen = h
    assert not seen.exists()
    assert not list(tmp.glob("skillery-scenario-*"))


def test_scratch_home_removes_the_login_after_an_error_in_the_body(tmp_path):
    tmp = tmp_path / "t"
    tmp.mkdir()
    holder = {}
    with (
        pytest.raises(RuntimeError, match="boom"),
        scenario_home.scratch_home(
            REPO, _login(tmp_path, _future()), _input(tmp_path), [], run=Recorder(), tmp_root=tmp
        ) as h,
    ):
        holder["h"] = h
        raise RuntimeError("boom")
    assert not (holder["h"] / ".claude" / ".credentials.json").exists()
    assert not holder["h"].exists()


def test_scratch_home_removes_the_login_when_setup_fails(tmp_path):
    tmp = tmp_path / "t"
    tmp.mkdir()
    with (
        pytest.raises(scenario_home.HomeError),
        scenario_home.scratch_home(
            REPO,
            _login(tmp_path, _future()),
            _input(tmp_path),
            ["meaningfy-core"],
            run=Recorder(fail_on="install"),
            tmp_root=tmp,
        ),
    ):
        pass
    assert not list(tmp.glob("skillery-scenario-*"))


def test_scratch_home_refusal_leaves_no_home(tmp_path):
    tmp = tmp_path / "t"
    tmp.mkdir()
    with (
        pytest.raises(scenario_home.LoginExpired),
        scenario_home.scratch_home(
            REPO, _login(tmp_path, _past()), _input(tmp_path), [], run=Recorder(), tmp_root=tmp
        ),
    ):
        pass
    assert not list(tmp.glob("skillery-scenario-*"))


def test_scratch_home_sweeps_leftovers_at_start(tmp_path):
    tmp = tmp_path / "t"
    tmp.mkdir()
    old = tmp / "skillery-scenario-killed"
    (old / ".claude").mkdir(parents=True)
    (old / ".claude" / ".credentials.json").write_text(SECRET)
    with scenario_home.scratch_home(
        REPO, _login(tmp_path, _future()), _input(tmp_path), [], run=Recorder(), tmp_root=tmp
    ):
        assert not old.exists()


def test_the_secret_never_reaches_a_command_line_or_the_environment(tmp_path):
    rec = Recorder()
    tmp = tmp_path / "t"
    tmp.mkdir()
    with scenario_home.scratch_home(
        REPO,
        _login(tmp_path, _future()),
        _input(tmp_path),
        ["meaningfy-core"],
        run=rec,
        tmp_root=tmp,
    ):
        pass
    blob = json.dumps([[c[0], c[2]] for c in rec.calls])
    assert SECRET not in blob
    assert "FAKE-SECRET" not in blob


def _kept_home(tmp_path, plant=None):
    """A home with a committed `work/` (real git), a transcript and no login (already removed)."""
    (tmp_path / "t").mkdir()
    home = scenario_home.make_home(REPO, tmp_path / "t")
    inp = _input(tmp_path)
    if plant == "work-file":
        (inp / "b.txt").write_text(f"x {SECRET} y")
    if plant == "work-name":
        (inp / f"n-{SECRET}.txt").write_text("x")
    scenario_home.commit_input(home, inp, scenario_home.run_command)
    work = home / "work"
    env = scenario_home.scratch_env(str(home))
    if (
        plant == "git-object"
    ):  # the token only in a git object: a committed file name, shown by `log --stat`
        (work / f"g-{SECRET}.txt").write_text("x")
        scenario_home.run_command(["git", "add", "-A"], work, env)
        scenario_home.run_command(
            ["git", "-c", "user.name=s", "-c", "user.email=s@l", "commit", "-q", "-m", "m"],
            work,
            env,
        )
    if plant == "git-message":
        scenario_home.run_command(
            [
                "git",
                "-c",
                "user.name=s",
                "-c",
                "user.email=s@l",
                "commit",
                "-q",
                "--allow-empty",
                "-m",
                SECRET,
            ],
            work,
            env,
        )
    if plant == "git-config":  # never copied: `.git` is left out
        with (work / ".git" / "config").open("a") as f:
            f.write(f"[x]\n\ttoken = {SECRET}\n")
    (home / ".claude" / "projects" / "p").mkdir(parents=True)
    (home / ".claude" / "projects" / "p" / "s.jsonl").write_text(
        f'{{"t": "{SECRET}"}}' if plant == "transcript" else '{"t": "ok"}'
    )
    return home


def _holds(folder):
    """True when a file's bytes or a name under the folder holds the token (never prints it)."""
    needle = SECRET.encode()
    for p in folder.rglob("*"):
        if needle in str(p.relative_to(folder)).encode() or (
            p.is_file() and needle in p.read_bytes()
        ):
            return True
    return False


def test_keep_copies_work_without_git_the_log_and_the_transcript(tmp_path):
    home = _kept_home(tmp_path)
    dest = tmp_path / "out" / "run1"
    kept = scenario_home.keep(home, dest, SECRET)
    assert kept == dest
    assert (dest / "work" / "a.txt").read_text() == "hello"
    assert not (dest / "work" / ".git").exists()
    assert "input" in (dest / "git-log.txt").read_text()
    assert (dest / "transcript" / "p" / "s.jsonl").is_file()
    assert not _holds(dest)


@pytest.mark.parametrize(
    "plant", ["work-file", "work-name", "transcript", "git-object", "git-message"]
)
def test_keep_deletes_the_copy_when_the_token_is_found(tmp_path, plant):
    home = _kept_home(tmp_path, plant)
    dest = tmp_path / "out" / "run1"
    assert scenario_home.keep(home, dest, SECRET) is None
    assert not dest.exists()


def test_keep_leaves_no_unscanned_copy_whatever_fails(tmp_path, monkeypatch):
    home = _kept_home(tmp_path, "work-file")
    monkeypatch.setattr(scenario_home, "_git_log", lambda work, env: b"\xff".decode())
    dest = tmp_path / "out" / "run1"
    with pytest.raises(scenario_home.HomeError, match="UnicodeDecodeError"):
        scenario_home.keep(home, dest, SECRET)
    assert not dest.exists()


def test_keep_leaves_out_a_token_in_dot_git_config(tmp_path):
    home = _kept_home(tmp_path, "git-config")
    dest = tmp_path / "out" / "run1"
    assert scenario_home.keep(home, dest, SECRET) == dest
    assert not _holds(dest)


def test_keep_refuses_while_the_login_is_still_in_the_home(tmp_path):
    home = _kept_home(tmp_path)
    scenario_home.copy_login(_login(tmp_path, _future()), home, REPO)
    dest = tmp_path / "out" / "run1"
    with pytest.raises(scenario_home.HomeError) as exc:
        scenario_home.keep(home, dest, SECRET)
    assert SECRET not in str(exc.value)
    assert not dest.exists()


def test_keep_refuses_an_empty_token(tmp_path):
    home = _kept_home(tmp_path)
    with pytest.raises(scenario_home.HomeError):
        scenario_home.keep(home, tmp_path / "out" / "run1", "")
    assert not (tmp_path / "out").exists()


def test_no_shell_is_used():
    src = (REPO / "tools" / "scenarios" / "home.py").read_text()
    assert "shell=True" not in src
    assert "os.system" not in src
